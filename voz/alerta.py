"""Cliente ativo com avaliação negativa ou chamado irritado nos 90 dias até a data."""
from functools import lru_cache

import numpy as np
import pandas as pd

from . import dados as D
from . import modelos as M

FOTOS = list(pd.date_range("2023-05-31", "2026-08-31", freq="3ME"))
HOJE = pd.Timestamp("2026-11-30")


NOTA_RUIM = 2   # avaliação com nota 1 ou 2


@lru_cache(maxsize=2)
def sinais(nunca_vista: bool) -> pd.DataFrame:
    """Todo texto de cliente, com ruim = 1 se ele indica insatisfação.

    A avaliação já vem com nota: ela decide, e não o modelo. Com frase nunca vista, o modelo lia como negativas avaliações
    que não eram, e o alerta entre quem escreveu não se separava do acaso (p = 0,28); pela nota, separa (p = 0,02). O
    chamado não tem nota: o modelo decide (experimentos/sinal_do_tom.py).
    """
    av, ch = D.avaliacoes(), D.chamados()
    p = (M.prever_proprio(ch, D.dobras_de_frase(ch, D.FECHOS, 4)) if nunca_vista
         else M.proprio().fit(ch["texto"], ch["rotulo"]).predict(ch["texto"]))
    return pd.concat([av[["account_id", "data"]].assign(ruim=(av["rating"] <= NOTA_RUIM).astype(int), tipo="avaliacao"),
                      ch[["account_id", "data"]].assign(ruim=(np.asarray(p) == "irritado").astype(int), tipo="chamado")],
                     ignore_index=True)


def foto(dia: pd.Timestamp, s: pd.DataFrame) -> pd.DataFrame:
    """Clientes ativos no dia; nada com data depois de `dia` entra no alerta."""
    a = D.base()["subscriptions"]
    a = a[a["start_date"] <= dia]
    # NaT em qualquer contrato quer dizer que o cliente segue ativo
    fim = a.groupby("account_id")["end_date"].agg(lambda x: x.max(skipna=False) if x.notna().all() else pd.NaT)
    x = pd.DataFrame({"fim": fim})
    x = x[~(x["fim"] <= dia)]
    x["mrr"] = a[~(a["end_date"] <= dia)].groupby("account_id")["mrr"].sum()
    jan = s[(s["data"] < dia + pd.Timedelta(days=1)) & (s["data"] >= dia - pd.Timedelta(days=90))]
    x["textos"] = jan.groupby("account_id").size()
    x["ruins"] = jan.groupby("account_id")["ruim"].sum()
    x[["textos", "ruins"]] = x[["textos", "ruins"]].fillna(0).astype(int)
    x["alerta"] = x["ruins"] > 0
    x["cancelou"] = (x["fim"] > dia) & (x["fim"] <= dia + pd.offsets.MonthEnd(3))
    return x


def painel(nunca_vista: bool) -> pd.DataFrame:
    s = sinais(nunca_vista)
    return pd.concat([foto(d, s).assign(dia=d) for d in FOTOS]).reset_index()


def comparar(p: pd.DataFrame, so_quem_escreveu: bool = False, sorteios: int = 2000) -> dict:
    """Diferença de cancelamento com e sem alerta; o acaso embaralha o alerta dentro da mesma foto."""
    if so_quem_escreveu:
        p = p[p["textos"] > 0]
    y, a, dia = p["cancelou"].to_numpy(float), p["alerta"].to_numpy(), p["dia"].astype("int64").to_numpy()
    grupos = [np.flatnonzero(dia == k) for k in np.unique(dia)]
    real = y[a].mean() - y[~a].mean()
    g, acaso = np.random.default_rng(17), np.empty(sorteios)
    for i in range(sorteios):
        b = a.copy()
        for ix in grupos:
            b[ix] = g.permutation(a[ix])
        acaso[i] = y[b].mean() - y[~b].mean()
    return {"fotos_cliente": len(y), "com_alerta": int(a.sum()), "cancelou_com": y[a].mean(),
            "cancelou_sem": y[~a].mean(), "pega": y[a].sum() / y.sum(),
            "p": (1 + (np.abs(acaso) >= abs(real) - 1e-12).sum()) / (sorteios + 1)}


def lista() -> pd.DataFrame:
    s = sinais(False)
    x = foto(HOJE, s)
    x = x[x["alerta"]]
    jan = s[(s["data"] >= HOJE - pd.Timedelta(days=90)) & (s["data"] < HOJE + pd.Timedelta(days=1)) & (s["ruim"] == 1)]
    x["Ultimo_sinal"] = jan.groupby("account_id")["data"].max().dt.strftime("%Y-%m-%d")
    x["Motivo"] = jan.groupby("account_id")["tipo"].agg(lambda t: " e ".join(sorted(set(t))))
    x = x.reset_index().rename(columns={"account_id": "ID_NovaTech__c", "ruins": "Sinais_90d", "mrr": "MRR"})
    return x.sort_values(["MRR", "ID_NovaTech__c"], ascending=[False, True])[
        ["ID_NovaTech__c", "Sinais_90d", "Motivo", "Ultimo_sinal", "MRR"]]
