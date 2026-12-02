"""Textos do gerador com o rótulo e a frase principal, e as dobras de frase nunca vista."""
from functools import lru_cache

import numpy as np
import pandas as pd
from novatech import texts as T
from novatech.config import Config
from novatech.generate import generate

ROTULOS = ["negativo", "neutro", "positivo"]
TONS = ["calmo", "irritado"]
FRASES = {"negativo": T.NEGATIVE, "neutro": T.NEUTRAL, "positivo": T.POSITIVE}
FECHOS = {"irritado": T.ANGRY, "calmo": T.CALM}


@lru_cache(maxsize=1)
def base() -> dict:
    d = generate(Config())
    return {n: d[n] for n in ("reviews", "tickets", "subscriptions", "accounts")}


def _frase(texto: str, frases: list[str]) -> str:
    """A primeira frase do gerador que aparece no texto: a principal vem antes do 'porém'."""
    achadas = [(texto.lower().find(f), f) for f in frases if f in texto.lower()]
    return min(achadas)[1]


@lru_cache(maxsize=1)
def avaliacoes() -> pd.DataFrame:
    d = base()["reviews"][["review_id", "account_id", "review_date", "rating", "text"]].copy()
    d["rotulo"] = np.select([d["rating"] >= 4, d["rating"] <= 2], ["positivo", "negativo"], "neutro")
    d["frase"] = [_frase(t, FRASES[r]) for t, r in zip(d["text"], d["rotulo"])]
    return d.rename(columns={"text": "texto", "review_date": "data", "review_id": "id"})


@lru_cache(maxsize=1)
def chamados() -> pd.DataFrame:
    d = base()["tickets"][["ticket_id", "account_id", "opened_at", "category", "description"]].copy()
    d["frase"] = [next(f for fs in FECHOS.values() for f in fs if t.endswith(f)) for t in d["description"]]
    d["rotulo"] = ["irritado" if f in T.ANGRY else "calmo" for f in d["frase"]]
    d["detalhe"] = [t[: -len(f)].strip() for t, f in zip(d["description"], d["frase"])]
    return d.rename(columns={"description": "texto", "opened_at": "data", "ticket_id": "id"})


def dobras_de_frase(d: pd.DataFrame, grupos: dict, n: int):
    """(treino, teste) por índice. Nenhum texto de treino contém uma frase guardada, em posição nenhuma."""
    minusculo = d["texto"].str.lower()
    for k in range(n):
        guardadas = [fs[k % len(fs)] for fs in grupos.values()]
        contem = np.zeros(len(d), bool)
        for f in guardadas:
            contem |= minusculo.str.contains(f.lower(), regex=False).to_numpy()
        # com 4 frases neutras e 5 dobras, a frase 0 voltaria: ela só é testada uma vez
        novas = [fs[k] for fs in grupos.values() if k < len(fs)]
        yield d.index[~contem], d.index[d["frase"].isin(novas)]


def dobras_comuns(d: pd.DataFrame, n: int = 5, semente: int = 17):
    ordem = np.random.default_rng(semente).permutation(d.index.to_numpy())
    for parte in np.array_split(ordem, n):
        yield d.index.difference(parte), pd.Index(parte)
