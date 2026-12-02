"""Temas dos chamados por NMF, sem o assunto, que entregaria a categoria."""
import pandas as pd
from sklearn.decomposition import NMF
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import adjusted_rand_score

from . import dados as D

VAZIAS = ["de", "do", "da", "no", "na", "um", "uma", "por", "para", "com", "que", "os", "as", "não", "já", "ao", "alguns"]


def temas(n: int = 5) -> tuple[pd.Series, list[list[str]]]:
    d = D.chamados()
    v = TfidfVectorizer(stop_words=VAZIAS, sublinear_tf=True)
    m = NMF(n, init="nndsvda", random_state=17, max_iter=1000)
    pesos = m.fit_transform(v.fit_transform(d["detalhe"]))
    nomes = v.get_feature_names_out()
    return (pd.Series(pesos.argmax(1), index=d.index, name="tema"),
            [[nomes[i] for i in c.argsort()[::-1][:5]] for c in m.components_])


def ari(tema: pd.Series) -> float:
    return adjusted_rand_score(D.chamados()["category"], tema)


def cruzada(tema: pd.Series) -> pd.DataFrame:
    return pd.crosstab(tema, D.chamados()["category"])
