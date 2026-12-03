# PCA defense against label flipping and backdoor attacks: results over 3 seeds

The setup is the backdoor experiment's, made identical:
* **Data:** Hugging Face `flwrlabs/femnist`, with the same writer split and the same 1,000
  images per client.
* **Training:** 10 clients that all train every round, for 70 rounds. Clients 0 and 1 are
  malicious.
* **Model:** the same CNN, with the same training settings.

Three training seeds were run (42, 43 and 44; 42 is the notebook's). Every number below is
mean ± standard deviation over them. Recall and ASR are measured on the full 164,296-image test
split at round 70.

**The defense.** Each round, the server looks at every client's update to one class's output
weights: the attacked letter for label flipping, or 'A' for the backdoor. It projects those
updates onto 2 principal components (Tolpegin et al., Algorithm 1), averages each client over
its rounds, and flags the smaller of two groups when the split is clear. The threshold
(silhouette ≥ 0.90) was set on separate clean runs (seed 7). There are two versions:
* **Per round:** flagged clients are left out of FedAvg for that round only.
* **Sticky:** once flagged, a client is left out for the rest of training.

## Main results

| Split | Attack | No attack | No defense | PCA per round | **PCA sticky** | Attackers first flagged (round) |
|---|---|---|---|---|---|---|
| IID | A→h (easy), 'A' recall | 79.5 ± 0.8 | 69.1 ± 0.9 | 69.1 ± 0.9 | 69.1 ± 0.9 | never |
| IID | D→0 (medium), 'D' recall | 63.2 ± 1.5 | 52.9 ± 2.5 | 52.9 ± 2.5 | 52.9 ± 2.5 | never |
| IID | O→0 (hard), 'O' recall | 68.9 ± 6.1 | 50.3 ± 7.5 | 50.7 ± 7.6 | **71.6 ± 7.0** | 2, 4, 2 |
| IID | Backdoor → 'A', ASR | 0.16 ± 0.01 | 94.48 ± 0.24 | **0.18 ± 0.01** | **0.18 ± 0.01** | 1, 3, 2 |
| Non-IID | A→h (easy), 'A' recall | 81.9 ± 0.3 | 68.2 ± 1.0 | 68.3 ± 0.9 | **76.9 ± 1.0** | 13, 11, 14 |
| Non-IID | D→0 (medium), 'D' recall | 65.8 ± 2.0 | 51.9 ± 4.2 | 51.9 ± 4.2 | 51.9 ± 4.2 | never |
| Non-IID | O→0 (hard), 'O' recall | 73.9 ± 4.4 | 53.8 ± 9.8 | 53.7 ± 9.7 | **71.8 ± 7.3** | 2, 4, 1 |
| Non-IID | Backdoor → 'A', ASR | 0.16 ± 0.01 | 93.95 ± 0.36 | **0.14 ± 0.00** | **0.14 ± 0.00** | 5, 6, 2 |

**No honest client was flagged in any run** (0 honest client-rounds excluded over all 48
defended runs). Clean runs never reached the threshold on any watched letter.

**Global accuracy (full test):**

| Split | Clean | Attack, no defense | Attackers excluded by PCA |
|---|---|---|---|
| IID | 80.02 ± 0.21 | 79.76–80.01 | 79.12–79.18 |
| Non-IID | 80.29 ± 0.15 | 80.06–80.25 | 79.21–79.25 |

Removing the two attackers costs 0.8–1.0 points of accuracy. That is about what losing 2 of the
10 clients' training data costs.

![Label flipping recall](p1_labelflip_recall.png)
![Backdoor ASR](p2_backdoor_asr.png)
![PCA separation (seed 42)](p3_pca_separation.png)

## Findings

1. **PCA stops the backdoor completely, in every seed and both splits.**
   * The attackers stand out within the first 1–6 rounds and are excluded for the rest of
     training.
   * ASR stays at the clean level (0.14–0.18%) instead of reaching 94%.
   * The two versions give the same result, because per-round PCA already flags the attackers
     in nearly every round.
2. **Per-round PCA does not stop label flipping. Sticky PCA does, whenever the attackers stand
   out even once.**
   * O→0 attackers are flagged early (rounds 1–4) but only briefly, so per-round exclusion
     changes nothing.
   * Keeping them out restores 'O' recall to the clean level in both splits: IID 50 → 72
     (clean 69); non-IID 54 → 72 (clean 74).
   * Non-IID A→h attackers are flagged later (rounds 11–14). Sticky PCA recovers 9 of the
     14 lost points (68 → 77, clean 82).
3. **Some label flips are invisible to PCA.** IID A→h and D→0 in both splits are never flagged,
   in any seed. Yet these attacks still cost the letter 10–14 points of recall.
   * The attackers hold only 3–11 images of the attacked letter (out of 1,000), so their
     updates are no different from normal variation between honest clients.
   * The damage comes from both attackers taking part in every round.
4. **Detectability depends on how much each attacker poisons:**
   * a backdoor attacker relabels about 197 images and adds a new feature (the trigger);
   * the O→0 attackers relabel about 40;
   * the A→h and D→0 attackers relabel 3–11.

   The ranking is the same across all three seeds.
5. **Easy / medium / hard ranks attack damage, not detectability.** O→0 does the most damage
   (−19 / −20 points) and is the easiest label flip to detect. D→0 (medium) is never detected.
6. **IID vs non-IID makes little difference to the outcome.** The non-IID attacks do slightly
   more damage. Non-IID A→h is detected (late), while IID A→h is not.
7. **Seed spread:** the O→0 numbers vary most between seeds (std 6–10 points), because 'O' and
   '0' are often confused even without an attack. The conclusions hold in every seed.

## Caveats

* **The server is assumed to know which class to watch:** the source letter, or the backdoor's
  target 'A'. Without that, it would have to watch all 62 output rows, with more chances for
  false alarms.
* **The threshold is fixed at 0.90 from clean calibration runs.** A lower threshold could catch
  the A→h and D→0 attackers, but non-IID clean runs already reach 0.87 on the 'A' row.
* **The sticky rule has no way back.** One false flag would exclude an honest client for good.
  It never happened here, but it is a real risk with more varied clients or a lower threshold.
* **The attacks are fixed.** These are 2 malicious clients out of 10, using the unmodified
  backdoor and full-letter label flips. Attackers who adapt (fewer poisoned images, smaller
  updates) were not tested.
* **Three seeds.** The trends are consistent, but the standard deviations are wide for O→0.

## Reproduce

```bash
python3 pca_study/femnist_hf.py          # download flwrlabs/femnist and build the split (once)
pca_study/run_all.sh                      # all runs; finished runs are skipped, interrupted ones resume
python3 pca_study/analyze_pca.py --seeds 42 43 44 --out writeup/pca_study
```

`summary_mean.md` has the full mean ± std table, including per-round accuracy and ASR for every
run. `summary_table.md` has the per-seed values, and `results_pca/` has every run's history and
PCA log.
