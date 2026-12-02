import sys
from pathlib import Path

from . import alerta, graficos, pronto, relatorio

RAIZ = Path(__file__).parents[1]


def gerar():
    (RAIZ / "docs" / "resultados.md").write_text(relatorio.texto(), encoding="utf-8", newline="\n")
    (RAIZ / "entregas").mkdir(exist_ok=True)
    alerta.lista().to_csv(RAIZ / "entregas" / "alerta_de_insatisfeitos.csv", index=False, lineterminator="\n")
    ps = {t: relatorio.previsoes(t) for t in relatorio.TIPOS}
    im = RAIZ / "imagens"
    graficos.modelos({t: relatorio.f1(p) for t, p in ps.items()}, im / "1-modelos.png")
    graficos.frases(relatorio.por_frase(ps["chamados"]), im / "2-frases.png")
    graficos.alerta(relatorio.alertas(), im / "3-alerta.png")


if __name__ == "__main__":
    acao = sys.argv[1] if len(sys.argv) > 1 else "relatorio"
    if acao == "pronto":
        pronto.rodar().to_csv(pronto.ARQUIVO, index=False, lineterminator="\n")
    else:
        gerar()
