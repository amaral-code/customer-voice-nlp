# Runbook

## Rodar

```bash
pytest -q                               # 18 testes (cerca de 1,5 min)
python -m voz relatorio                 # gráficos, docs/resultados.md e entregas/alerta_de_insatisfeitos.csv
python experimentos/sinal_do_tom.py     # alerta contra a verdade do gerador e placebos (cerca de 10 min)
pip install -r requirements-modelo.txt && python -m voz pronto   # opcional: baixa 541 MB e refaz o modelo pronto
```

## Antes de ligar em texto real

1. Rotule à mão uma amostra de chamados verdadeiros (200 já dão uma ideia) e repita o teste de frase nova.
2. Se o modelo achar menos da metade dos irritados, use só a nota das avaliações e o assunto do chamado.
3. Compare o alerta com o cancelamento por alguns trimestres antes de colocar no CRM.

## Algo mudou

| Sintoma | O que fazer |
| --- | --- |
| `test_numeros_do_readme` falhou | o gerador ou o modelo mudou; confira o F1 por frase antes de atualizar o README |
| O modelo pronto deu outro número | a revisão do Hugging Face está fixada em `voz/pronto.py`; confira se o arquivo salvo é o da revisão |
| A lista cresceu muito | veja se entrou um tipo novo de texto ou se a janela de 90 dias mudou |
