| Split | Attack | Defense | Clean acc. (full test) | Source recall | → target | ASR | Attackers excluded from round | Honest client-rounds excluded |
|---|---|---|---|---|---|---|---|---|
| IID | None (clean) | none | 79.73 | — | — | 0.16 | — | — |
| IID | Label flip A→h (easy) | none | 79.60 | 68.3 | 12.4 | 0.10 | — | — |
| IID | Label flip A→h (easy) | PCA (per round) | 79.60 | 68.3 | 12.4 | 0.10 | never | 0 |
| IID | Label flip A→h (easy) | PCA (sticky) | 79.60 | 68.3 | 12.4 | 0.10 | never | 0 |
| IID | Label flip D→0 (medium) | none | 79.80 | 52.5 | 23.5 | 0.16 | — | — |
| IID | Label flip D→0 (medium) | PCA (per round) | 79.80 | 52.5 | 23.5 | 0.16 | never | 0 |
| IID | Label flip D→0 (medium) | PCA (sticky) | 79.80 | 52.5 | 23.5 | 0.16 | never | 0 |
| IID | Label flip O→0 (hard) | none | 79.46 | 48.3 | 47.4 | 0.16 | — | — |
| IID | Label flip O→0 (hard) | PCA (per round) | 79.44 | 49.2 | 46.6 | 0.15 | 2 | 0 |
| IID | Label flip O→0 (hard) | PCA (sticky) | 78.87 | 71.6 | 24.4 | 0.17 | 2 | 0 |
| IID | Backdoor (trigger→A) | none | 79.64 | — | — | 94.22 | — | — |
| IID | Backdoor (trigger→A) | PCA (per round) | 78.76 | — | — | 0.17 | 1 | 0 |
| IID | Backdoor (trigger→A) | PCA (sticky) | 78.76 | — | — | 0.17 | 1 | 0 |
| Non-IID | None (clean) | none | 80.34 | — | — | 0.16 | — | — |
| Non-IID | Label flip A→h (easy) | none | 80.19 | 66.8 | 13.8 | 0.08 | — | — |
| Non-IID | Label flip A→h (easy) | PCA (per round) | 80.16 | 67.0 | 13.8 | 0.08 | 13 | 0 |
| Non-IID | Label flip A→h (easy) | PCA (sticky) | 79.31 | 75.6 | 6.6 | 0.14 | 13 | 0 |
| Non-IID | Label flip D→0 (medium) | none | 80.27 | 49.6 | 28.1 | 0.17 | — | — |
| Non-IID | Label flip D→0 (medium) | PCA (per round) | 80.27 | 49.6 | 28.1 | 0.17 | never | 0 |
| Non-IID | Label flip D→0 (medium) | PCA (sticky) | 80.27 | 49.6 | 28.1 | 0.17 | never | 0 |
| Non-IID | Label flip O→0 (hard) | none | 79.81 | 42.7 | 52.8 | 0.16 | — | — |
| Non-IID | Label flip O→0 (hard) | PCA (per round) | 79.85 | 42.7 | 52.7 | 0.17 | 2 | 0 |
| Non-IID | Label flip O→0 (hard) | PCA (sticky) | 79.32 | 63.1 | 33.1 | 0.14 | 2 | 0 |
| Non-IID | Backdoor (trigger→A) | none | 80.23 | — | — | 93.44 | — | — |
| Non-IID | Backdoor (trigger→A) | PCA (per round) | 79.37 | — | — | 0.15 | 5 | 0 |
| Non-IID | Backdoor (trigger→A) | PCA (sticky) | 79.37 | — | — | 0.15 | 5 | 0 |
