# Voz do cliente com NLP · NovaTech

[![CI](https://github.com/amaral-code/customer-voice-nlp/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/customer-voice-nlp/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/customer-voice-nlp/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/customer-voice-nlp/actions/workflows/release.yml)

[English below](#english)

Dá para ler 541 avaliações e 2.133 chamados e avisar o CRM de quem está insatisfeito? Sentimento com modelo próprio e com modelo pronto do Hugging Face, temas das reclamações e um alerta testado contra o cancelamento. Os dados são sintéticos, do [gerador](https://github.com/amaral-code/novatech-data-generator) (01); a NovaTech é fictícia. É o projeto 17 da série.

## Problema

Ninguém lê tudo o que o cliente escreve. Um classificador com nota perfeita parece resolver, mas pode só ter decorado as frases.

## Solução

| Etapa | O que foi feito |
| --- | --- |
| Protocolo | testes, modelos e alerta [commitados antes de rodar modelo](docs/protocolo.md) |
| Modelo próprio | TF-IDF de palavras e letras, com regressão logística |
| Modelo pronto | DistilBERT multilíngue do Hugging Face, revisão fixa, sem ajuste |
| Teste | a frase principal sai inteira do treino: o modelo é julgado por frases que nunca viu |
| Temas | NMF na descrição do chamado, sem o assunto |
| Alerta | cliente ativo com texto ruim nos últimos 90 dias, comparado com o cancelamento |

## Resultado

**1. A nota perfeita é memória.** Os textos são montados de frases prontas (173 textos diferentes nas avaliações, 120 nos chamados). Com a frase nova, a nota cai:

| F1 macro | Avaliações | Chamados |
| --- | ---: | ---: |
| próprio, sorteio comum | 1,00 | 1,00 |
| **próprio, frase nunca vista** | **0,61** | **0,56** |
| pronto do Hugging Face | 0,47 | 0,42 |
| classe mais comum | 0,26 | 0,37 |

![Modelos](imagens/1-modelos.png)

Uma lista curta de palavras faz 0,78 e 0,95, mas **não vale como prova**: foi escrita por quem tinha lido as frases do gerador.

**2. Os dois modelos erram de jeitos opostos nos chamados.** O próprio acerta todos os calmos e não vê três das quatro frases irritadas. O pronto vê mais raiva, mas chama de irritados muitos dos calmos (acerta de 19% a 72% deles).

![Frases](imagens/2-frases.png)

**3. Os temas não saem dos textos.** Com 5 temas, o NMF tem ARI de 0,17 contra a categoria real, e o tema 5 junta quatro categorias. Cada descrição é uma frase curta, com poucas palavras em comum com as outras do mesmo assunto.

**4. O alerta depende de conhecer a frase.** Cancelamento nos 3 meses seguintes, em 14 fotos trimestrais:

| Previsão | Clientes | Com alerta | Sem alerta | p |
| --- | --- | ---: | ---: | ---: |
| frase nunca vista | todos | 9,4% | 5,7% | 0,02 |
| frase nunca vista | só quem escreveu | 9,4% | 7,3% | 0,28 |
| treinado com tudo | todos | 11,2% | 4,6% | < 0,001 |
| treinado com tudo | só quem escreveu | 11,2% | 5,2% | < 0,001 |

Com frases novas, a diferença entre quem escreveu **não se separa do acaso**: boa parte do sinal é ter aberto chamado. Com as frases já conhecidas, o alerta alcança 43% dos cancelamentos. Essa ligação entre tom e cancelamento foi posta pelo gerador.

![Alerta](imagens/3-alerta.png)

**5. Lista para o CRM:** 91 de 390 clientes ativos em 30/11/2026, R$ 240 mil de receita mensal, em [`entregas/alerta_de_insatisfeitos.csv`](entregas/alerta_de_insatisfeitos.csv), com `ID_NovaTech__c` para casar com o Salesforce. Não foi carregada.

## Recomendações

1. **Não ligar o alerta em texto real com este modelo.** Antes, rotular à mão uma amostra de chamados verdadeiros e repetir o teste de frase nova.
2. **Usar o assunto do chamado como tema.** Ele já vem preenchido e é melhor que o NMF.
3. **Enquanto isso, a lista serve para ligar, não para prever:** a maioria de quem recebe alerta (89%) não cancela em 3 meses.

## Limites

- **O teste não é cego:** o código que monta os textos foi lido, e os projetos 12 e 15 já tinham ligado chamado a cancelamento.
- **São 14 frases de avaliação e 8 de chamado.** O resultado por frase muda muito de uma para outra.
- **O mesmo cliente aparece em várias fotos**, e a permutação não corrige isso: os p são otimistas.
- **O rótulo dos chamados** é o tom do gerador, não a opinião de uma pessoa.
- Os três desvios do protocolo foram [registrados antes de abrir o alerta](docs/protocolo.md#desvios).

## CI/CD

| Workflow | Quando | O que faz |
| --- | --- | --- |
| CI | push e pull request | ruff, 17 testes e relatório refeito |
| Release | tag `v*` | refaz a lista, confere se é idêntica e publica a release |
| Dependabot | todo mês | pull request de dependências, testado pelo CI |

O CI não baixa o modelo de 541 MB: as previsões dos 293 textos únicos estão em [`dados_modelo`](dados_modelo/previsoes_pronto.csv).

## Como usar

```bash
python -m venv .venv
source .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest -q
python -m voz relatorio              # gráficos, resultados e a lista

# opcional, baixa 541 MB e refaz as previsões do modelo pronto
pip install -r requirements-modelo.txt
python -m voz pronto
```

---

## English

Customer voice NLP for NovaTech, a fictional B2B SaaS: sentiment on 541 reviews and 2,133 support tickets (synthetic, in Portuguese), complaint topics and a dissatisfaction alert tested against churn. Project 17 of a series.

**Result.** The perfect score is memory. On a random split the in-house model (TF-IDF + logistic regression) scores 1.00 macro F1; on phrases it has never seen, 0.61 on reviews and 0.56 on tickets, above an off-the-shelf multilingual DistilBERT (0.47 and 0.42) but missing three of the four angry phrases. Topics barely match the real categories (ARI 0.17). With unseen phrases, customers with an alert churn more (9.4% vs 5.7%, p = 0.02), but among customers who wrote something the gap is not separable from chance (p = 0.28). With phrases it already knows the gap holds (11.2% vs 5.2%), a link the data generator created. **The test was not blind**, and the protocol says so.

## Licença · License

MIT. Modelo pronto · off-the-shelf model: [`lxyuan/distilbert-base-multilingual-cased-sentiments-student`](https://huggingface.co/lxyuan/distilbert-base-multilingual-cased-sentiments-student), Apache 2.0, não redistribuído · not redistributed.
