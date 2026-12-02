# Resultados

Gerado por `python -m voz relatorio`.

## avaliacoes: F1 macro

| modelo | F1 |
| --- | --- |
| proprio_comum | 1,00 |
| proprio | 0,61 |
| pronto | 0,47 |
| palavras | 0,78 |
| maioria | 0,26 |

Acerto por frase (próprio em frase nunca vista):

| rotulo | frase | proprio | pronto | textos |
| --- | --- | --- | --- | --- |
| negativo | a ferramenta é confusa para o time | 1,00 | 1,00 | 12 |
| negativo | a integração quebra toda semana | 0,87 | 0,33 | 15 |
| negativo | o preço não compensa o que entrega | 1,00 | 0,80 | 5 |
| negativo | o sistema vive lento | 1,00 | 0,43 | 14 |
| negativo | o suporte demora demais para responder | 1,00 | 0,17 | 6 |
| neutro | ainda estamos avaliando | 0,48 | 0,00 | 33 |
| neutro | atende o básico | 0,69 | 0,06 | 35 |
| neutro | funciona, mas falta personalização | 0,58 | 0,83 | 36 |
| neutro | é parecido com o que já usávamos | 0,44 | 0,00 | 36 |
| positivo | a equipe adotou muito rápido | 0,89 | 0,90 | 71 |
| positivo | a integração funcionou de primeira | 0,02 | 0,98 | 65 |
| positivo | o funil ficou muito mais claro | 0,94 | 0,72 | 67 |
| positivo | o suporte resolve tudo com agilidade | 0,65 | 0,98 | 66 |
| positivo | os relatórios mudaram nossa rotina | 0,72 | 0,42 | 80 |

## chamados: F1 macro

| modelo | F1 |
| --- | --- |
| proprio_comum | 1,00 |
| proprio | 0,56 |
| pronto | 0,42 |
| palavras | 0,95 |
| maioria | 0,37 |

Acerto por frase (próprio em frase nunca vista):

| rotulo | frase | proprio | pronto | textos |
| --- | --- | --- | --- | --- |
| calmo | Não é urgente, mas gostaria de entender. | 1,00 | 0,24 | 292 |
| calmo | Obrigado desde já. | 1,00 | 0,19 | 311 |
| calmo | Podem me orientar? | 1,00 | 0,27 | 298 |
| calmo | Quando for possível, verifiquem. | 1,00 | 0,72 | 327 |
| irritado | Estamos parados e precisamos de solução hoje. | 0,00 | 0,72 | 202 |
| irritado | Já é a terceira vez que isso acontece. | 0,00 | 0,52 | 222 |
| irritado | Ninguém retornou o contato anterior. | 0,00 | 0,47 | 249 |
| irritado | Se continuar assim vamos rever o contrato. | 0,84 | 0,35 | 232 |

## Temas

ARI contra a categoria: 0,17

| tema | palavras | cobranca | desempenho | erro | integracao | usabilidade |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | preciso, nota, mês, fiscal, deste | 162 | 0 | 0 | 0 | 142 |
| 1 | erro, retorna, api, autenticação, aparece | 0 | 0 | 134 | 136 | 0 |
| 2 | relatório, onde, criar, encontro, antes | 0 | 131 | 0 | 0 | 136 |
| 3 | novo, equipe, entendeu, fluxo, demoram | 0 | 0 | 0 | 0 | 157 |
| 4 | usuário, saiu, cobrado, fui, carregar | 291 | 295 | 275 | 274 | 0 |

## Alerta e cancelamento em 3 meses

| previsao | clientes | fotos_cliente | com_alerta | cancelou_com | cancelou_sem | pega | p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| frase nunca vista | todos | 2472 | 298 | 0,094 | 0,057 | 0,183 | 0,020 |
| frase nunca vista | só quem escreveu | 1384 | 298 | 0,094 | 0,073 | 0,262 | 0,278 |
| treinado com tudo | todos | 2472 | 591 | 0,112 | 0,046 | 0,431 | 0,000 |
| treinado com tudo | só quem escreveu | 1384 | 591 | 0,112 | 0,052 | 0,617 | 0,000 |

## Lista de 30/11/2026

91 de 390 clientes ativos, R$ 239.697 de receita mensal.
