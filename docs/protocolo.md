# Protocolo da avaliação

Commitado **antes** de treinar ou rodar qualquer modelo. O que mudar depois vai para "Desvios", no fim.

## O problema destes textos

As avaliações e os chamados são sintéticos, montados de frases prontas: 541 avaliações têm só 173 textos
diferentes, e 2.133 chamados, 120. Num sorteio comum, as mesmas frases caem no treino e no teste, e a nota
mede memória. Por isso há dois testes, e **o que vale é o segundo**:

1. **Sorteio comum** (5 dobras), só para mostrar o quanto infla.
2. **Frase nunca vista:** em cada dobra, um conjunto de frases principais sai inteiro do treino, inclusive
   quando aparece como segunda parte de outro texto. O teste são os textos cuja frase principal é uma delas.

| Item | Decisão |
| --- | --- |
| Avaliações, rótulo | nota 4 ou 5 positivo, 3 neutro, 1 ou 2 negativo |
| Chamados, rótulo | tom irritado ou calmo, pela frase de fechamento do gerador (não é opinião de pessoa) |
| Dobras de frase | avaliações: 5 (a frase k de cada tom); chamados: 4 (a frase de fechamento k de cada tom) |
| Modelo próprio | TF-IDF de palavras (1 e 2) e de letras (3 a 5), regressão logística com pesos, C = 1; sem busca de parâmetro |
| Modelo pronto | `lxyuan/distilbert-base-multilingual-cased-sentiments-student` (Apache 2.0), revisão cf99110, sem ajuste. Nos chamados: negativo conta como irritado, o resto como calmo |
| Referências | classe mais comum; lista curta de palavras, escrita sem olhar o erro |
| Métrica | F1 macro, com todos os textos das dobras juntos, e o resultado por frase |
| Temas | NMF com 5 temas na descrição do chamado sem o assunto (o assunto entrega a categoria); ARI contra a categoria. O 5 é o número real de categorias, sabido de antemão |
| Alerta | cliente ativo com avaliação negativa ou chamado irritado nos 90 dias até a data, pelo modelo de melhor F1 em frase nunca vista em cada tipo de texto |
| Teste do alerta | fotos trimestrais de mai/2023 a ago/2026: cancelamento nos 3 meses seguintes com e sem alerta; teste por permutação que sorteia o alerta dentro da mesma foto |

## O que já era conhecido

- O código que monta os textos foi lido, então as frases eram conhecidas ao escrever este protocolo, a lista de
  palavras e as dobras. Nenhum resultado aqui vale para texto real.
- Os projetos 12 e 15 já mostraram que chamados acompanham o cancelamento. O teste do alerta não é cego.
- O intervalo sobre as frases é pouco informativo: são 14 frases de avaliação e 8 de chamado.

## Desvios

Escritos depois de comparar os modelos e **antes** de calcular qualquer resultado de tema ou de alerta:

- **Qual previsão alimenta o alerta.** O protocolo não dizia. O modelo próprio venceu nos dois tipos de texto, e a
  previsão dele sobre as mesmas frases do treino é memória. O teste principal usa as previsões de **frase nunca
  vista**. A versão treinada com tudo (o que iria para produção) sai ao lado, e é ela que monta a lista do CRM.
- **Controle a mais:** o mesmo teste só entre clientes que escreveram algo nos 90 dias, porque escrever muito já é
  sinal. Sem isso, o alerta poderia medir a existência do chamado, e não o tom.
- **O gerador sorteia o tom irritado a partir da situação do cliente**, com 10% trocado. A ligação entre tom e
  cancelamento foi posta nos dados; achá-la não é descoberta sobre clientes reais.
