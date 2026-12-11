import numpy as np
import pandas as pd
import pytest

from voz import alerta as A
from voz import dados as D
from voz import modelos as M
from voz import pronto as P
from voz import relatorio as R
from voz import temas as T

CASOS = [(D.avaliacoes, D.FRASES, 5), (D.chamados, D.FECHOS, 4)]


def test_tamanhos_e_textos_repetidos():
    assert (len(D.avaliacoes()), D.avaliacoes()["texto"].nunique()) == (541, 173)
    assert (len(D.chamados()), D.chamados()["texto"].nunique()) == (2133, 120)


@pytest.mark.parametrize("f,grupos,n", CASOS)
def test_frase_guardada_nao_aparece_no_treino_em_posicao_nenhuma(f, grupos, n):
    d = f()
    for tr, te in D.dobras_de_frase(d, grupos, n):
        novas = set(d.loc[te, "frase"])
        assert len(te) and not any(x.lower() in t.lower() for x in novas for t in d.loc[tr, "texto"].unique())


@pytest.mark.parametrize("f,grupos,n", CASOS)
def test_cada_texto_e_testado_uma_vez(f, grupos, n):
    d = f()
    todos = np.concatenate([te for _, te in D.dobras_de_frase(d, grupos, n)])
    assert sorted(todos) == sorted(d.index)


@pytest.mark.parametrize("tipo,nova,pronto", [("avaliacoes", 0.612, 0.474), ("chamados", 0.564, 0.424)])
def test_numeros_do_readme(tipo, nova, pronto):
    n = R.f1(R.previsoes(tipo))
    assert n["proprio_comum"] == pytest.approx(1, abs=0.005)
    assert n["proprio"] == pytest.approx(nova, abs=0.005)
    assert n["pronto"] == pytest.approx(pronto, abs=0.0005)


def test_palavras():
    t = pd.Series(["Gostamos muito", "Infelizmente o sistema vive lento", "atende o básico"])
    assert M.prever_palavras(t, "neutro", "negativo", "positivo").tolist() == ["positivo", "negativo", "neutro"]


def test_previsoes_salvas_cobrem_todo_texto_e_somam_um():
    d = pd.read_csv(P.ARQUIVO)
    assert set(d["texto"]) == set(P.textos()) and d["texto"].is_unique
    assert np.allclose(d[D.ROTULOS].sum(axis=1), 1, atol=0.001)


def test_texto_sem_previsao_salva_falha():
    with pytest.raises(ValueError):
        P.prever_pronto(pd.DataFrame({"texto": ["nunca vi"]}))


def test_tema_nao_ve_o_fecho():
    t = D.chamados()["detalhe"]
    assert not any(t.str.contains(f, regex=False).any() for fs in D.FECHOS.values() for f in fs)
    assert T.ari(T.temas()[0]) == pytest.approx(0.168, abs=0.005)


def test_alerta_nao_olha_o_futuro():
    s, dia = A.sinais(False), A.FOTOS[8]
    f = s.copy()
    f.loc[f["data"] >= dia + pd.Timedelta(days=1), "ruim"] = 1
    pd.testing.assert_frame_equal(A.foto(dia, s), A.foto(dia, f))


def test_janela_de_90_dias():
    s, dia = A.sinais(False), A.FOTOS[8]
    cliente = A.foto(dia, s).index[0]

    def um(d):
        return A.foto(dia, pd.DataFrame({"account_id": [cliente], "data": [d], "ruim": [1]})).loc[cliente, "alerta"]
    assert um(dia - pd.Timedelta(days=90)) and um(dia + pd.Timedelta(hours=23))
    assert not um(dia - pd.Timedelta(days=91)) and not um(dia + pd.Timedelta(days=1))


def test_foto_so_tem_cliente_ativo_e_cancelamento_em_3_meses():
    x = A.foto(A.FOTOS[8], A.sinais(False))
    assert (x["fim"].isna() | (x["fim"] > A.FOTOS[8])).all()
    assert (x.loc[x["cancelou"], "fim"] <= A.FOTOS[8] + pd.offsets.MonthEnd(3)).all()


def test_alerta_do_readme():
    d = R.alertas()
    assert d["com_alerta"].tolist() == [298, 298, 591, 591]
    assert d["fotos_cliente"].tolist() == [2472, 1384, 2472, 1384]
    assert d["p"].tolist() == pytest.approx([0.020, 0.278, 0.0005, 0.0005], abs=0.002)


def test_permutacao_nao_acha_sinal_em_alerta_sorteado():
    p = A.painel(False)
    p["alerta"] = np.random.default_rng(1).random(len(p)) < 0.2
    assert A.comparar(p, sorteios=300)["p"] > 0.05


def test_lista_do_crm():
    x, lista = A.foto(A.HOJE, A.sinais(False)), A.lista()
    assert lista["ID_NovaTech__c"].is_unique and set(lista["ID_NovaTech__c"]) == set(x.index[x["alerta"]])
    assert len(lista) == 91 and lista["MRR"].is_monotonic_decreasing and lista.notna().all().all()


@pytest.mark.xfail(strict=True, reason="achado: entre quem escreveu, o alerta com frase nova não separa o cancelamento")
def test_alerta_com_frase_nova_separa_quem_escreveu():
    # pelo rótulo do gerador, o tom separa: 11,2% contra 5,2% entre quem escreveu (experimentos/sinal_do_tom.py)
    r = A.comparar(A.painel(True), so_quem_escreveu=True)
    assert r["cancelou_com"] - r["cancelou_sem"] > 0.04 and r["p"] < 0.05
