"""Roda o modelo pronto do Hugging Face e versiona as previsões, para o CI não baixar 541 MB."""
from pathlib import Path

import pandas as pd

from . import dados as D

MODELO = "lxyuan/distilbert-base-multilingual-cased-sentiments-student"
REVISAO = "cf991100d706c13c0a080c097134c05b7f436c45"
ARQUIVO = Path(__file__).parents[1] / "dados_modelo" / "previsoes_pronto.csv"
PT = {"negative": "negativo", "neutral": "neutro", "positive": "positivo"}


def textos() -> list[str]:
    return sorted(set(D.avaliacoes()["texto"]) | set(D.chamados()["texto"]))


def rodar(lote: int = 32) -> pd.DataFrame:
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(MODELO, revision=REVISAO)
    m = AutoModelForSequenceClassification.from_pretrained(MODELO, revision=REVISAO, use_safetensors=True).eval()
    nomes = [PT[m.config.id2label[i]] for i in range(3)]
    ts, saida = textos(), []
    for i in range(0, len(ts), lote):
        with torch.no_grad():
            e = tok(ts[i:i + lote], padding=True, truncation=True, return_tensors="pt")
            saida += m(**e).logits.softmax(1).tolist()
    d = pd.DataFrame(saida, columns=nomes).round(4)
    d.insert(0, "texto", ts)
    d["sentimento"] = d[nomes].idxmax(axis=1)
    return d


def salvas() -> pd.Series:
    return pd.read_csv(ARQUIVO).set_index("texto")["sentimento"]


def prever_pronto(d: pd.DataFrame, chamado: bool = False) -> pd.Series:
    p = d["texto"].map(salvas())
    if p.isna().any():
        raise ValueError("há texto sem previsão salva: rode python -m voz pronto")
    return p.map(lambda s: "irritado" if s == "negativo" else "calmo") if chamado else p
