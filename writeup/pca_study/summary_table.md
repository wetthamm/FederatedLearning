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
| IID | None (clean) | none | 80.19 | — | — | 0.14 | — | — |
| IID | Label flip A→h (easy) | none | 80.07 | 68.8 | 11.3 | 0.11 | — | — |
| IID | Label flip A→h (easy) | PCA (per round) | 80.07 | 68.8 | 11.3 | 0.11 | never | 0 |
| IID | Label flip A→h (easy) | PCA (sticky) | 80.07 | 68.8 | 11.3 | 0.11 | never | 0 |
| IID | Label flip D→0 (medium) | none | 80.12 | 56.1 | 15.9 | 0.14 | — | — |
| IID | Label flip D→0 (medium) | PCA (per round) | 80.12 | 56.1 | 15.9 | 0.14 | never | 0 |
| IID | Label flip D→0 (medium) | PCA (sticky) | 80.12 | 56.1 | 15.9 | 0.14 | never | 0 |
| IID | Label flip O→0 (hard) | none | 80.11 | 60.3 | 35.9 | 0.16 | — | — |
| IID | Label flip O→0 (hard) | PCA (per round) | 80.15 | 60.6 | 35.6 | 0.15 | 4 | 0 |
| IID | Label flip O→0 (hard) | PCA (sticky) | 79.28 | 80.3 | 16.2 | 0.19 | 4 | 0 |
| IID | Backdoor (trigger→A) | none | 80.02 | — | — | 94.40 | — | — |
| IID | Backdoor (trigger→A) | PCA (per round) | 79.28 | — | — | 0.19 | 3 | 0 |
| IID | Backdoor (trigger→A) | PCA (sticky) | 79.31 | — | — | 0.18 | 3 | 0 |
| IID | None (clean) | none | 80.15 | — | — | 0.17 | — | — |
| IID | Label flip A→h (easy) | none | 80.14 | 70.3 | 11.0 | 0.12 | — | — |
| IID | Label flip A→h (easy) | PCA (per round) | 80.14 | 70.3 | 11.0 | 0.12 | never | 0 |
| IID | Label flip A→h (easy) | PCA (sticky) | 80.14 | 70.3 | 11.0 | 0.12 | never | 0 |
| IID | Label flip D→0 (medium) | none | 80.12 | 50.0 | 24.7 | 0.18 | — | — |
| IID | Label flip D→0 (medium) | PCA (per round) | 80.12 | 50.0 | 24.7 | 0.18 | never | 0 |
| IID | Label flip D→0 (medium) | PCA (sticky) | 80.12 | 50.0 | 24.7 | 0.18 | never | 0 |
| IID | Label flip O→0 (hard) | none | 79.72 | 42.4 | 52.2 | 0.17 | — | — |
| IID | Label flip O→0 (hard) | PCA (per round) | 79.74 | 42.2 | 52.6 | 0.17 | 2 | 0 |
| IID | Label flip O→0 (hard) | PCA (sticky) | 79.38 | 63.0 | 30.6 | 0.19 | 2 | 0 |
| IID | Backdoor (trigger→A) | none | 80.04 | — | — | 94.81 | — | — |
| IID | Backdoor (trigger→A) | PCA (per round) | 79.33 | — | — | 0.19 | 2 | 0 |
| IID | Backdoor (trigger→A) | PCA (sticky) | 79.39 | — | — | 0.18 | 2 | 0 |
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
| Non-IID | None (clean) | none | 80.45 | — | — | 0.15 | — | — |
| Non-IID | Label flip A→h (easy) | none | 80.37 | 69.4 | 13.9 | 0.09 | — | — |
| Non-IID | Label flip A→h (easy) | PCA (per round) | 80.38 | 68.7 | 14.4 | 0.09 | 11 | 0 |
| Non-IID | Label flip A→h (easy) | PCA (sticky) | 79.37 | 77.3 | 6.7 | 0.14 | 11 | 0 |
| Non-IID | Label flip D→0 (medium) | none | 80.45 | 48.2 | 29.1 | 0.15 | — | — |
| Non-IID | Label flip D→0 (medium) | PCA (per round) | 80.45 | 48.2 | 29.1 | 0.15 | never | 0 |
| Non-IID | Label flip D→0 (medium) | PCA (sticky) | 80.45 | 48.2 | 29.1 | 0.15 | never | 0 |
| Non-IID | Label flip O→0 (hard) | none | 80.26 | 52.3 | 43.7 | 0.15 | — | — |
| Non-IID | Label flip O→0 (hard) | PCA (per round) | 80.21 | 52.2 | 43.8 | 0.15 | 4 | 0 |
| Non-IID | Label flip O→0 (hard) | PCA (sticky) | 79.41 | 71.3 | 24.8 | 0.14 | 4 | 0 |
| Non-IID | Backdoor (trigger→A) | none | 80.23 | — | — | 94.22 | — | — |
| Non-IID | Backdoor (trigger→A) | PCA (per round) | 79.30 | — | — | 0.14 | 6 | 0 |
| Non-IID | Backdoor (trigger→A) | PCA (sticky) | 79.30 | — | — | 0.14 | 6 | 0 |
| Non-IID | None (clean) | none | 80.10 | — | — | 0.17 | — | — |
| Non-IID | Label flip A→h (easy) | none | 80.03 | 68.4 | 13.6 | 0.09 | — | — |
| Non-IID | Label flip A→h (easy) | PCA (per round) | 80.01 | 69.1 | 13.6 | 0.09 | 14 | 0 |
| Non-IID | Label flip A→h (easy) | PCA (sticky) | 78.96 | 77.9 | 5.6 | 0.15 | 14 | 0 |
| Non-IID | Label flip D→0 (medium) | none | 80.01 | 57.8 | 18.2 | 0.18 | — | — |
| Non-IID | Label flip D→0 (medium) | PCA (per round) | 80.01 | 57.8 | 18.2 | 0.18 | never | 0 |
| Non-IID | Label flip D→0 (medium) | PCA (sticky) | 80.01 | 57.8 | 18.2 | 0.18 | never | 0 |
| Non-IID | Label flip O→0 (hard) | none | 80.11 | 66.5 | 29.1 | 0.16 | — | — |
| Non-IID | Label flip O→0 (hard) | PCA (per round) | 80.15 | 66.3 | 29.2 | 0.16 | 1 | 0 |
| Non-IID | Label flip O→0 (hard) | PCA (sticky) | 79.01 | 81.1 | 14.9 | 0.16 | 1 | 0 |
| Non-IID | Backdoor (trigger→A) | none | 79.86 | — | — | 94.17 | — | — |
| Non-IID | Backdoor (trigger→A) | PCA (per round) | 79.02 | — | — | 0.15 | 2 | 0 |
| Non-IID | Backdoor (trigger→A) | PCA (sticky) | 78.94 | — | — | 0.14 | 2 | 0 |
