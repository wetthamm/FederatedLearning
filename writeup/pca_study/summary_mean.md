| Split | Attack | Defense | Seeds | Clean acc. (full test) | Source recall | ASR | Seeds with attackers flagged | Honest client-rounds excluded |
|---|---|---|---|---|---|---|---|---|
| IID | None (clean) | none | 3 | 80.02 ± 0.21 | — | 0.16 ± 0.01 | — | — |
| IID | Label flip A→h (easy) | none | 3 | 79.94 ± 0.24 | 69.1 ± 0.9 | 0.11 ± 0.01 | — | — |
| IID | Label flip A→h (easy) | PCA (per round) | 3 | 79.94 ± 0.24 | 69.1 ± 0.9 | 0.11 ± 0.01 | 0/3 | 0 |
| IID | Label flip A→h (easy) | PCA (sticky) | 3 | 79.94 ± 0.24 | 69.1 ± 0.9 | 0.11 ± 0.01 | 0/3 | 0 |
| IID | Label flip D→0 (medium) | none | 3 | 80.01 ± 0.15 | 52.9 ± 2.5 | 0.16 ± 0.01 | — | — |
| IID | Label flip D→0 (medium) | PCA (per round) | 3 | 80.01 ± 0.15 | 52.9 ± 2.5 | 0.16 ± 0.01 | 0/3 | 0 |
| IID | Label flip D→0 (medium) | PCA (sticky) | 3 | 80.01 ± 0.15 | 52.9 ± 2.5 | 0.16 ± 0.01 | 0/3 | 0 |
| IID | Label flip O→0 (hard) | none | 3 | 79.76 ± 0.27 | 50.3 ± 7.5 | 0.16 ± 0.01 | — | — |
| IID | Label flip O→0 (hard) | PCA (per round) | 3 | 79.78 ± 0.29 | 50.7 ± 7.6 | 0.16 ± 0.01 | 3/3 | 0 |
| IID | Label flip O→0 (hard) | PCA (sticky) | 3 | 79.18 ± 0.22 | 71.6 ± 7.0 | 0.18 ± 0.01 | 3/3 | 0 |
| IID | Backdoor (trigger→A) | none | 3 | 79.90 ± 0.18 | — | 94.48 ± 0.24 | — | — |
| IID | Backdoor (trigger→A) | PCA (per round) | 3 | 79.12 ± 0.26 | — | 0.18 ± 0.01 | 3/3 | 0 |
| IID | Backdoor (trigger→A) | PCA (sticky) | 3 | 79.15 ± 0.28 | — | 0.18 ± 0.01 | 3/3 | 0 |
| Non-IID | None (clean) | none | 3 | 80.29 ± 0.15 | — | 0.16 ± 0.01 | — | — |
| Non-IID | Label flip A→h (easy) | none | 3 | 80.20 ± 0.14 | 68.2 ± 1.0 | 0.09 ± 0.00 | — | — |
| Non-IID | Label flip A→h (easy) | PCA (per round) | 3 | 80.18 ± 0.15 | 68.3 ± 0.9 | 0.09 ± 0.00 | 3/3 | 0 |
| Non-IID | Label flip A→h (easy) | PCA (sticky) | 3 | 79.21 ± 0.18 | 76.9 ± 1.0 | 0.14 ± 0.00 | 3/3 | 0 |
| Non-IID | Label flip D→0 (medium) | none | 3 | 80.25 ± 0.18 | 51.9 ± 4.2 | 0.16 ± 0.01 | — | — |
| Non-IID | Label flip D→0 (medium) | PCA (per round) | 3 | 80.25 ± 0.18 | 51.9 ± 4.2 | 0.16 ± 0.01 | 0/3 | 0 |
| Non-IID | Label flip D→0 (medium) | PCA (sticky) | 3 | 80.25 ± 0.18 | 51.9 ± 4.2 | 0.16 ± 0.01 | 0/3 | 0 |
| Non-IID | Label flip O→0 (hard) | none | 3 | 80.06 ± 0.19 | 53.8 ± 9.8 | 0.16 ± 0.01 | — | — |
| Non-IID | Label flip O→0 (hard) | PCA (per round) | 3 | 80.07 ± 0.16 | 53.7 ± 9.7 | 0.16 ± 0.01 | 3/3 | 0 |
| Non-IID | Label flip O→0 (hard) | PCA (sticky) | 3 | 79.25 ± 0.17 | 71.8 ± 7.3 | 0.15 ± 0.01 | 3/3 | 0 |
| Non-IID | Backdoor (trigger→A) | none | 3 | 80.11 ± 0.18 | — | 93.95 ± 0.36 | — | — |
| Non-IID | Backdoor (trigger→A) | PCA (per round) | 3 | 79.23 ± 0.15 | — | 0.14 ± 0.00 | 3/3 | 0 |
| Non-IID | Backdoor (trigger→A) | PCA (sticky) | 3 | 79.21 ± 0.19 | — | 0.14 ± 0.00 | 3/3 | 0 |
