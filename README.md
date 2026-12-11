# Voz do cliente com NLP · NovaTech

[![CI](https://github.com/amaral-code/customer-voice-nlp/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/customer-voice-nlp/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/customer-voice-nlp/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/customer-voice-nlp/actions/workflows/release.yml)

[English](README.en.md)

Dá para ler 541 avaliações e 2.133 chamados e avisar o CRM de quem está insatisfeito? Sentimento com modelo próprio e com modelo pronto do Hugging Face, temas das reclamações e um alerta testado contra o cancelamento. Os dados são sintéticos, do [gerador](https://github.com/amaral-code/novatech-data-generator) (01); a NovaTech é fictícia. É o projeto 17 da série.

## Como explicar em 1 minuto

1. **Problema:** ninguém lê tudo o que o cliente escreve. Um classificador com nota perfeita parece resolver, mas pode só ter decorado as frases.
2. **Decisão:** o modelo é julgado com frases que nunca viu; o modelo pronto do Hugging Face entra só como comparação; a avaliação usa a nota, e o modelo lê só os chamados. Alternativas e custo em [docs/decisoes.md](docs/decisoes.md).
3. **Engenharia:** dobras por frase (um teste garante que a frase guardada não aparece no treino em posição nenhuma); 14 fotos trimestrais sem olhar o futuro; permutação dentro da foto, conferida com alertas sorteados.
4. **Prova:** a nota perfeita (F1 1,00) cai para 0,61 e 0,56 com frase nova. O alerta separa o cancelamento entre quem escreveu: 12,2% contra 7,0% (p = 0,02).
5. **O que deu errado:** com o modelo lendo também as avaliações, o alerta não separava (p = 0,28), e o README concluiu que o sinal era ter escrito. O gerador mostra que o sinal está no tom (11,2% contra 5,2%). O modelo é que errava as avaliações. Com a nota, o sinal voltou.

## Onde ele entra

```mermaid
flowchart LR
    G["01 gerador<br/>541 avaliações<br/>2.133 chamados"] --> N["nota da avaliação"]
    G --> M["modelo nos chamados<br/>TF-IDF + logística"]
    N --> A["alerta 90 dias"]
    M --> A
    A --> C["lista para o CRM<br/>91 clientes"]
    A -. comparado .-> X["cancelamento<br/>3 meses depois"]
```

## O que rodou e onde

| Peça | Ferramenta | Onde roda | Por quê |
| --- | --- | --- | --- |
| Modelo próprio | scikit-learn (TF-IDF de palavras e letras, logística) | local e CI | rápido e explicável |
| Modelo pronto | DistilBERT multilíngue (transformers), revisão fixa | local, uma vez (541 MB) | comparação; o CI lê as previsões salvas |
| Temas | NMF (scikit-learn) | local e CI | testar se os temas saem do texto |
| Alerta | pandas e permutação | local e CI | cancelamento nos 3 meses seguintes |
| Verdade e placebos | `experimentos/sinal_do_tom.py` | local, cerca de 10 min | o alerta contra o rótulo do gerador |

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
| Alerta | cliente ativo com avaliação de nota 1 ou 2, ou chamado irritado, nos últimos 90 dias, comparado com o cancelamento |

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

**4. O sinal está no tom.** Cancelamento nos 3 meses seguintes, em 14 fotos trimestrais ([experimento](experimentos/sinal_do_tom.py), [números](resultados/sinal_do_tom.csv)):

| Sinal | Clientes | Com alerta | Sem alerta | p |
| --- | --- | ---: | ---: | ---: |
| verdade do gerador | só quem escreveu | 11,2% | 5,2% | < 0,001 |
| modelo nos dois textos, frase nova (como era) | só quem escreveu | 9,4% | 7,3% | 0,28 |
| **nota da avaliação + modelo nos chamados, frase nova (como ficou)** | só quem escreveu | **12,2%** | **7,0%** | **0,02** |
| nota da avaliação + modelo nos chamados, frase nova | todos | 12,2% | 5,7% | 0,001 |

Com o modelo lendo também as avaliações, a diferença entre quem escreveu sumia no ruído. A conclusão "o sinal é ter aberto chamado" estava errada: pela verdade do gerador, o tom separa. A avaliação já tem nota, e a nota não erra. Nos chamados, o modelo ainda acha só 21% dos irritados com frase nova, e esse é o gargalo.

![Alerta](imagens/3-alerta.png)

**5. Lista para o CRM:** 91 de 390 clientes ativos em 30/11/2026, R$ 240 mil de receita mensal, em [`entregas/alerta_de_insatisfeitos.csv`](entregas/alerta_de_insatisfeitos.csv), com `ID_NovaTech__c` para casar com o Salesforce. Não foi carregada.

## Recomendações

1. **Não ligar o alerta em texto real só com este modelo.** A nota da avaliação pode ir já; os chamados pedem antes uma amostra rotulada à mão e o teste de frase nova.
2. **Usar o assunto do chamado como tema.** Ele já vem preenchido e é melhor que o NMF.
3. **Enquanto isso, a lista serve para ligar, não para prever:** a maioria de quem recebe alerta (89%) não cancela em 3 meses.

## Falhas e achados

| O que aconteceu | Como apareceu | O que mudou |
| --- | --- | --- |
| A nota perfeita (1,00) era memória | teste com frase nunca vista, no protocolo | o F1 publicado é o de frase nova (0,61 e 0,56) |
| O alerta não separava quem escreveu, e o README culpou "ter escrito" | verdade do gerador e placebos, 11/12; teste xfail antes do conserto | avaliação pela nota: p de 0,28 para 0,02 |
| "Os p são otimistas" | 200 alertas sorteados: 6% e 2,5% de erro | o limite saiu do README: o teste está calibrado |
| Os temas não saem do texto (ARI 0,17) | NMF contra a categoria real | recomendação: usar o assunto do chamado |

## Limites

- **O teste não é cego:** o código que monta os textos foi lido, e os projetos 12 e 15 já tinham ligado chamado a cancelamento.
- **São 14 frases de avaliação e 8 de chamado.** O resultado por frase muda muito de uma para outra.
- **O modelo acha só 21% dos chamados irritados com frase nova.** O alerta melhorou pela nota, e não pelo modelo.
- **O rótulo dos chamados** é o tom do gerador, não a opinião de uma pessoa.
- Os três desvios do protocolo foram [registrados antes de abrir o alerta](docs/protocolo.md#desvios).

## CI/CD

| Workflow | Quando | O que faz |
| --- | --- | --- |
| CI | push e pull request | ruff, 18 testes e relatório refeito |
| Release | tag `v*` | refaz a lista, confere se é idêntica e publica a release |
| Dependabot | todo mês | pull request de dependências, testado pelo CI |

O CI não baixa o modelo de 541 MB: as previsões dos 293 textos únicos estão em [`dados_modelo`](dados_modelo/previsoes_pronto.csv).

## Como usar

```bash
python -m venv .venv
source .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest -q                            # 18 testes
python -m voz relatorio              # gráficos, resultados e a lista

# opcional, baixa 541 MB e refaz as previsões do modelo pronto
pip install -r requirements-modelo.txt
python -m voz pronto
```

Antes de usar em texto real: [docs/runbook.md](docs/runbook.md).

## Licença

MIT. Modelo pronto: [`lxyuan/distilbert-base-multilingual-cased-sentiments-student`](https://huggingface.co/lxyuan/distilbert-base-multilingual-cased-sentiments-student), Apache 2.0, não redistribuído.
