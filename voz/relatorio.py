"""Tabelas e números do README."""
import pandas as pd
from sklearn.metrics import f1_score

from . import alerta as A
from . import dados as D
from . import modelos as M
from . import pronto as P
from . import temas as T

TIPOS = {"avaliacoes": (D.avaliacoes, D.FRASES, 5, ("neutro", "negativo", "positivo")),
         "chamados": (D.chamados, D.FECHOS, 4, ("calmo", "irritado", "calmo"))}


def previsoes(tipo: str) -> pd.DataFrame:
    f, grupos, n, nomes = TIPOS[tipo]
    d = f()
    return pd.DataFrame({
        "rotulo": d["rotulo"], "frase": d["frase"],
        "proprio_comum": M.prever_proprio(d, D.dobras_comuns(d)),
        "proprio": M.prever_proprio(d, D.dobras_de_frase(d, grupos, n)),
        "pronto": P.prever_pronto(d, tipo == "chamados"),
        "palavras": M.prever_palavras(d["texto"], *nomes),
        "maioria": d["rotulo"].mode()[0]})


def f1(p: pd.DataFrame) -> pd.Series:
    return pd.Series({c: f1_score(p["rotulo"], p[c], average="macro") for c in p.columns[2:]})


def por_frase(p: pd.DataFrame) -> pd.DataFrame:
    g = [p["rotulo"], p["frase"]]
    r = pd.DataFrame({c: (p[c] == p["rotulo"]).groupby(g).mean() for c in ("proprio", "pronto")})
    return r.assign(textos=p.groupby(["rotulo", "frase"]).size())


def alertas() -> pd.DataFrame:
    linhas = []
    for nv, nome in ((True, "frase nunca vista"), (False, "treinado com tudo")):
        p = A.painel(nv)
        for so in (False, True):
            linhas.append({"previsao": nome, "clientes": "só quem escreveu" if so else "todos"} | A.comparar(p, so))
    return pd.DataFrame(linhas)


def _md(d: pd.DataFrame, casas: int = 2) -> str:
    def fmt(v):
        return f"{v:.{casas}f}".replace(".", ",") if isinstance(v, float) else str(v)
    linhas = ["| " + " | ".join(map(str, d.columns)) + " |", "| " + " | ".join("---" for _ in d.columns) + " |"]
    return "\n".join(linhas + ["| " + " | ".join(map(fmt, r)) + " |" for r in d.itertuples(index=False, name=None)])


def texto() -> str:
    s = ["# Resultados\n\nGerado por `python -m voz relatorio`.\n"]
    for tipo in TIPOS:
        p = previsoes(tipo)
        s.append(f"## {tipo}: F1 macro\n\n{_md(f1(p).rename('F1').rename_axis('modelo').reset_index())}\n")
        s.append(f"Acerto por frase (próprio em frase nunca vista):\n\n{_md(por_frase(p).reset_index())}\n")
    t, palavras = T.temas()
    s.append(f"## Temas\n\nARI contra a categoria: {T.ari(t):.2f}".replace(".", ",") + "\n")
    c = T.cruzada(t).reset_index()
    c.insert(1, "palavras", [", ".join(w) for w in palavras])
    s.append(_md(c) + "\n")
    s.append(f"## Alerta e cancelamento em 3 meses\n\n{_md(alertas(), 3)}\n")
    ativos, lista = A.foto(A.HOJE, A.sinais(False)), A.lista()
    mrr = f"{lista['MRR'].sum():,.0f}".replace(",", ".")
    s.append(f"## Lista de {A.HOJE:%d/%m/%Y}\n\n{len(lista)} de {len(ativos)} clientes ativos, R$ {mrr} de receita mensal.\n")
    return "\n".join(s)
