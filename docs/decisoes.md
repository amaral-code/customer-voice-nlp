# Decisões

## O que foi decidido

| Decisão | Motivo |
| --- | --- |
| Protocolo commitado antes do modelo ([protocolo.md](protocolo.md)) | testes, modelos e alerta fixados antes de ver resultado |
| Teste com frase nunca vista | os textos são montados de poucas frases: no sorteio comum, o modelo só decora |
| Modelo próprio (TF-IDF de palavras e letras + logística) | rápido, explicável, roda no CI sem baixar nada |
| Modelo pronto (DistilBERT multilíngue) como comparação, sem ajuste | mostra o que um modelo de prateleira faz em português de suporte |
| **Avaliação pela nota; o modelo só lê os chamados** (desvio 4) | a nota já diz a satisfação, e o modelo errava avaliações com frase nova |
| Alerta testado por permutação dentro da foto | o acaso embaralha o alerta entre clientes do mesmo trimestre |

## Alternativas e custo

| Pergunta | Escolhido | Alternativas | O que custou a escolha |
| --- | --- | --- | --- |
| Classificador | TF-IDF + logística | DistilBERT pronto (F1 0,47 e 0,42); ajustar um BERT nos textos; lista de palavras (0,78 e 0,95, mas escrita por quem leu as frases) | Com frase nova, acha só 21% dos chamados irritados. Ajustar um BERT com 8 frases de chamado decoraria do mesmo jeito |
| Sinal da avaliação | a nota (1 ou 2) | o modelo no texto (como era) | Perde o caso de nota boa com texto ruim, que o gerador não produz. Em dado real, vale medir |
| Temas | não usar o NMF; usar o assunto do chamado | NMF com 5 temas (ARI 0,17); LDA; embeddings com agrupamento | O assunto já vem preenchido. Os temas só valeriam com textos mais longos |
| Teste do alerta | permutação dentro da foto | permutação por cliente; bootstrap por cliente | Repete o mesmo cliente em várias fotos. Medido com 200 alertas sorteados: p < 0,05 em 6% (sorteio por cliente) e 2,5% (por foto), perto dos 5% |

## Desvios

Os desvios 1 a 3 foram [registrados no protocolo](protocolo.md#desvios) antes de abrir o alerta.

4. **O sinal estava no tom, e o modelo não o via.** Com frases nunca vistas, entre clientes que escreveram, o alerta
   separava o cancelamento só por acaso (9,4% contra 7,3%, p = 0,28), e o README concluía que boa parte do sinal era
   ter aberto chamado. Pelo rótulo do gerador, o tom separa: 11,2% contra 5,2% (p = 0,0005)
   ([experimento](../experimentos/sinal_do_tom.py)). A avaliação já vem com nota; usando a nota, e o modelo só nos
   chamados, ficou 12,2% contra 7,0% (p = 0,02). A troca foi feita depois de abrir o alerta e está registrada aqui. O
   achado foi commitado como teste xfail antes do conserto.
5. **"Os p são otimistas" não se confirmou.** O README dizia que repetir o cliente em várias fotos deixava os p
   otimistas. Com 200 alertas sorteados, o teste errou em 6% e 2,5%: está calibrado.
