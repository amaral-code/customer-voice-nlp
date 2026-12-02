"""Modelo próprio, referências e a leitura das previsões do modelo pronto."""
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline, make_union

NEGATIVAS = ("frustrante", "infelizmente", "não recomendo", "lento", "demora", "quebra", "não compensa", "confus",
             "terceira vez", "parados", "rever o contrato", "ninguém retornou")
POSITIVAS = ("gostamos", "ótima", "rápido", "agilidade", "mudaram", "claro", "de primeira", "obrigado")


def proprio():
    return make_pipeline(make_union(TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
                                    TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)),
                         LogisticRegression(C=1.0, class_weight="balanced", max_iter=3000))


def prever_proprio(d: pd.DataFrame, dobras) -> pd.Series:
    partes = []
    for tr, te in dobras:
        if len(te):
            m = proprio().fit(d.loc[tr, "texto"], d.loc[tr, "rotulo"])
            partes.append(pd.Series(m.predict(d.loc[te, "texto"]), index=te))
    return pd.concat(partes).reindex(d.index)


def prever_palavras(textos: pd.Series, neutro: str, negativo: str, positivo: str) -> pd.Series:
    def um(t):
        t = t.lower()
        saldo = sum(p in t for p in POSITIVAS) - sum(p in t for p in NEGATIVAS)
        return positivo if saldo > 0 else negativo if saldo < 0 else neutro
    return textos.map(um)
