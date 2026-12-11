# Customer voice with NLP · NovaTech

[![CI](https://github.com/amaral-code/customer-voice-nlp/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/customer-voice-nlp/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/amaral-code/customer-voice-nlp)](https://github.com/amaral-code/customer-voice-nlp/releases)

[Português](README.md)

Can 541 reviews and 2,133 support tickets be read automatically, and dissatisfied customers flagged in the CRM? This project builds:
- sentiment with an in-house model and with an off-the-shelf Hugging Face model;
- complaint topics;
- an alert tested against churn.

The data is synthetic, in Portuguese, from the [generator](https://github.com/amaral-code/novatech-data-generator) (01), and NovaTech is fictional. This is project 17 of the series.

## Explain it in 1 minute

1. **Problem:** nobody reads everything customers write. A classifier with a perfect score looks like the answer, but it may just have memorized the phrases.
2. **Decision:**
   - the model is judged on phrases it has never seen;
   - the off-the-shelf model is only a comparison;
   - reviews use their star rating, and the model reads only tickets.

   Alternatives and their costs are in [docs/decisoes.md](docs/decisoes.md).
3. **Engineering:**
   - folds by phrase, with a test that a held-out phrase never appears in training;
   - 14 quarterly snapshots that never look ahead;
   - a within-snapshot permutation test, checked on random placebo alerts.
4. **Proof:**
   - The perfect F1 of 1.00 falls to 0.61 and 0.56 on new phrases.
   - Among customers who wrote something, the alert separates churn: 12.2% vs 7.0% (p = 0.02).
5. **What went wrong:**
   - With the model also reading reviews, the alert did not separate those who wrote (p = 0.28). The README blamed "having written".
   - The generator shows the signal is the tone: 11.2% vs 5.2%. The model was misreading reviews.
   - Using the rating brought the signal back.

## Where it fits

```mermaid
flowchart LR
    G["01 generator<br/>reviews, tickets"] --> N["review rating"]
    G --> M["model on tickets"]
    N --> A["90-day alert"]
    M --> A
    A --> C["CRM list<br/>91 customers"]
```

## What ran where

| Piece | Tool | Where | Why |
| --- | --- | --- | --- |
| In-house model | scikit-learn TF-IDF + logistic | local and CI | fast, explainable |
| Off-the-shelf model | multilingual DistilBERT, pinned revision | local, once (541 MB) | comparison; CI reads saved predictions |
| Topics | NMF | local and CI | do topics come out of the text? |
| Ground truth and placebos | `experimentos/sinal_do_tom.py` | local, about 10 min | alert vs generator labels |

## Results

| Macro F1 | Reviews | Tickets |
| --- | ---: | ---: |
| in-house, random split | 1.00 | 1.00 |
| **in-house, unseen phrase** | **0.61** | **0.56** |
| Hugging Face, off the shelf | 0.47 | 0.42 |

| Signal (customers who wrote) | With alert | Without | p |
| --- | ---: | ---: | ---: |
| generator truth | 11.2% | 5.2% | < 0.001 |
| model on both text types (before) | 9.4% | 7.3% | 0.28 |
| **rating + model on tickets (now)** | **12.2%** | **7.0%** | **0.02** |

Topics barely match the real categories (ARI 0.17), so the ticket subject field is the better topic. On new phrases, the model still finds only 21% of angry tickets.

## Failures and findings

| What happened | How it showed | What changed |
| --- | --- | --- |
| The perfect score was memory | unseen-phrase test | reported F1 is the unseen-phrase one |
| The alert did not separate writers; the README blamed "having written" | generator truth and placebos; xfail test before the fix | reviews by rating: p from 0.28 to 0.02 |
| "p-values are optimistic" | 200 random alerts: 6% and 2.5% false positives | removed; the test is calibrated |

## Limits

- **The test was not blind:** the text-building code was read.
- **There are only 14 review phrases and 8 ticket phrases.**
- **Ticket labels are the generator's tone,** not a human's opinion.

## How to use

```bash
pip install -r requirements.txt
pytest -q                            # 18 tests
python -m voz relatorio
python experimentos/sinal_do_tom.py
```

Runbook: [docs/runbook.md](docs/runbook.md).

## License

MIT. Off-the-shelf model: [`lxyuan/distilbert-base-multilingual-cased-sentiments-student`](https://huggingface.co/lxyuan/distilbert-base-multilingual-cased-sentiments-student), Apache 2.0, not redistributed.
