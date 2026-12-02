"""Gráficos do README."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

AZUL, CINZA, VERMELHO = "#2A6FDB", "#9AA5B1", "#C8372D"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 10})


def _salvar(fig, caminho: Path):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=150, bbox_inches="tight")
    plt.close(fig)


def _v(x, casas=2):
    return f"{x:.{casas}f}".replace(".", ",")


def modelos(notas: dict, caminho: Path):
    series = [("proprio_comum", "próprio, sorteio comum (memória)", CINZA), ("proprio", "próprio, frase nunca vista", AZUL),
              ("pronto", "pronto do Hugging Face", VERMELHO)]
    fig, ax = plt.subplots(figsize=(8, 4))
    for i, (c, nome, cor) in enumerate(series):
        b = ax.bar(np.arange(len(notas)) + (i - 1) * 0.26, [n[c] for n in notas.values()], 0.24, color=cor, label=nome)
        ax.bar_label(b, [_v(n[c]) for n in notas.values()], padding=2)
    ax.set_xticks(range(len(notas)), ["avaliações", "chamados"])
    ax.set(ylim=(0, 1.1), ylabel="F1 macro")
    ax.set_title("A nota perfeita some quando a frase é nova", loc="left", weight="bold", pad=34)
    ax.legend(frameon=False, ncols=3, loc="lower left", bbox_to_anchor=(0, 1), fontsize=8)
    _salvar(fig, caminho)


def frases(r, caminho: Path):
    r = r.reset_index().sort_values(["rotulo", "proprio"], ascending=[False, True])
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.barh(r["frase"], r["proprio"], color=[VERMELHO if x == "irritado" else AZUL for x in r["rotulo"]])
    for i, v in enumerate(r["proprio"]):
        ax.text(v + 0.01, i, f"{v:.0%}", va="center")
    ax.set(xlim=(0, 1.1), xlabel="acerto do modelo próprio quando a frase é nova (vermelho: irritada)")
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.set_title("Três das quatro frases irritadas passam sem ser vistas", loc="left", weight="bold")
    _salvar(fig, caminho)


def alerta(d, caminho: Path):
    fig, ax = plt.subplots(figsize=(9, 4))
    for i, (c, nome, cor) in enumerate([("cancelou_sem", "sem alerta", CINZA), ("cancelou_com", "com alerta", AZUL)]):
        b = ax.bar(np.arange(len(d)) + (i - 0.5) * 0.36, d[c] * 100, 0.34, color=cor, label=nome)
        ax.bar_label(b, [_v(v * 100, 1) + "%" for v in d[c]], padding=2)
    rot = [f"{a}\n{b}\np " + ("< 0,001" if p < 0.001 else "= " + _v(p)) for a, b, p in zip(d["previsao"], d["clientes"], d["p"], strict=True)]
    ax.set_xticks(range(len(d)), rot)
    ax.set(ylabel="cancelaram em 3 meses (%)", ylim=(0, 15))
    ax.set_title("O alerta só se sustenta com as frases que o modelo já conhece", loc="left", weight="bold")
    ax.legend(frameon=False, loc="upper left", ncols=2)
    _salvar(fig, caminho)
