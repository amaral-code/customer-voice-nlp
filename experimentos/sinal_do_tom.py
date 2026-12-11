"""O sinal do alerta é o tom do texto, ou só ter escrito?

Com frases nunca vistas, entre clientes que escreveram, a diferença de cancelamento não se separava do acaso
(p = 0,27), e o README concluía que boa parte do sinal era ter aberto chamado. O gerador sabe o tom de cada texto
(nota da avaliação; frase irritada do chamado). Compara, em 14 fotos trimestrais:
- verdade: o rótulo do gerador;
- como o projeto faz (`voz.alerta.sinais(nunca_vista=True)`);
- só o modelo nos dois tipos de texto, frase nunca vista (como era antes do conserto);
e dois placebos (alerta sorteado, sem ligação com o cancelamento) para conferir se o teste de permutação erra 5%.

    python experimentos/sinal_do_tom.py      # grava resultados/sinal_do_tom.csv (cerca de 10 min)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from voz import alerta as AL  # noqa: E402
from voz import dados as D  # noqa: E402
from voz import modelos as M  # noqa: E402


def painel(s: pd.DataFrame) -> pd.DataFrame:
    return pd.concat([AL.foto(d, s).assign(dia=d) for d in AL.FOTOS]).reset_index()


def sinais_verdade() -> pd.DataFrame:
    av, ch = D.avaliacoes(), D.chamados()
    return pd.concat([av[["account_id", "data"]].assign(ruim=(av["rotulo"] == "negativo").astype(int)),
                      ch[["account_id", "data"]].assign(ruim=(ch["rotulo"] == "irritado").astype(int))], ignore_index=True)


def sinais_so_modelo() -> pd.DataFrame:
    partes = []
    for d, grupos, n, ruim in ((D.avaliacoes(), D.FRASES, 5, "negativo"), (D.chamados(), D.FECHOS, 4, "irritado")):
        p = M.prever_proprio(d, D.dobras_de_frase(d, grupos, n))
        partes.append(d[["account_id", "data"]].assign(ruim=(np.asarray(p) == ruim).astype(int)))
    return pd.concat(partes, ignore_index=True)


def placebo(p: pd.DataFrame, por_cliente: bool, vezes: int = 200) -> float:
    rng, cli, erros = np.random.default_rng(0), p["account_id"].unique(), 0
    for _ in range(vezes):
        if por_cliente:
            a = p["account_id"].isin(set(rng.choice(cli, len(cli) // 5, replace=False)))
        else:
            a = pd.Series(rng.random(len(p)) < 0.2, index=p.index)
        erros += AL.comparar(p.assign(alerta=a.to_numpy()), sorteios=200)["p"] < 0.05
    return erros / vezes


if __name__ == "__main__":
    linhas = []
    for nome, s in (("verdade do gerador", sinais_verdade()), ("como o projeto faz", AL.sinais(True)),
                    ("só o modelo, frase nunca vista", sinais_so_modelo())):
        p = painel(s)
        for so in (False, True):
            r = AL.comparar(p, so)
            linhas.append({"sinal": nome, "clientes": "só quem escreveu" if so else "todos", "com_alerta": r["com_alerta"],
                           "cancelou_com": round(r["cancelou_com"], 3), "cancelou_sem": round(r["cancelou_sem"], 3),
                           "p": round(r["p"], 4)})
            print(linhas[-1], flush=True)
    p = painel(AL.sinais(True))
    for nome, por_cliente in (("placebo por cliente", True), ("placebo por foto", False)):
        linhas.append({"sinal": nome, "clientes": "todos", "p": None, "falso_positivo": placebo(p, por_cliente)})
        print(linhas[-1], flush=True)
    (RAIZ / "resultados").mkdir(exist_ok=True)
    pd.DataFrame(linhas).to_csv(RAIZ / "resultados" / "sinal_do_tom.csv", index=False, lineterminator="\n")
