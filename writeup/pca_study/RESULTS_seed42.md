# PCA defense against label flipping and backdoor attacks: results, seed 42

The setup is the backdoor experiment's, made identical. Data is Hugging Face `flwrlabs/femnist`,
with the same writer split and the same 1,000 images per client. Ten clients all train every
round, for 70 rounds. Clients 0 and 1 are malicious. The model is the same CNN with the same
training settings.

The PCA defense runs at the server every round. It looks at each client's update to one class's
output weights: the attacked letter for label flipping, and 'A' for the backdoor. It flags a
minority group of clients whenever the split is clear. Its threshold (silhouette ≥ 0.90) was set
on separate clean runs (seed 7, highest score 0.873). There are two versions:

* **Per round:** flagged clients are left out of FedAvg for that round only.
* **Sticky:** once flagged, a client is left out for the rest of training.

One seed so far. Seeds 43 and 44 are running.

## Is the setup the same as the backdoor experiment?

* **Data:** the split reproduces the notebook exactly: 3,597 writers, 649,981 train / 164,296
  test images, and the same ten client sizes.
* **Training:** an IID clean run with the notebook's seed matches its curve to within 0.14
  points on average. Round 1 is identical, and the final accuracy is 78.92% vs 79.20%. The small
  drift comes from a newer PyTorch version.
* **No attack:**
  * accuracy on the full 164,296-image test split is 79.73% (IID) and 80.34% (non-IID);
  * backdoor ASR is 0.16%.

## Results

Recall and ASR are measured on the full 164,296-image test split at round 70.
"First flagged" is the first round both attackers were flagged.

| Split | Attack | No attack | No defense | PCA per round | **PCA sticky** | First flagged | Honest clients flagged |
|---|---|---|---|---|---|---|---|
| IID | A→h (easy), 'A' recall | 79.7% | 68.3% | 68.3% | 68.3% | never | 0 |
| IID | D→0 (medium), 'D' recall | 64.3% | 52.5% | 52.5% | 52.5% | never | 0 |
| IID | O→0 (hard), 'O' recall | 67.9% | 48.3% | 49.2% | **71.6%** | round 2 | 0 |
| IID | Backdoor → 'A', ASR | 0.16% | 94.22% | **0.17%** | **0.17%** | round 1 | 0 |
| Non-IID | A→h (easy), 'A' recall | 81.8% | 66.8% | 67.0% | **75.6%** | round 13 | 0 |
| Non-IID | D→0 (medium), 'D' recall | 64.1% | 49.6% | 49.6% | 49.6% | never | 0 |
| Non-IID | O→0 (hard), 'O' recall | 70.4% | 42.7% | 42.7% | **63.1%** | round 2 | 0 |
| Non-IID | Backdoor → 'A', ASR | 0.16% | 93.44% | **0.15%** | **0.15%** | round 5 | 0 |

**Global accuracy (full test):**

| Split | Clean | Label flipping, any defense | Backdoor, no defense | Backdoor + PCA |
|---|---|---|---|---|
| IID | 79.73% | 78.9–79.8% | 79.64% | 78.76% |
| Non-IID | 80.34% | 79.3–80.3% | 80.23% | 79.37% |

When sticky PCA removes both attackers, accuracy drops by 0.5–0.9 points. That is about what
losing 2 of the 10 clients' data costs.

![Label flipping recall](p1_labelflip_recall.png)
![Backdoor ASR](p2_backdoor_asr.png)
![PCA separation](p3_pca_separation.png)

## Findings

1. **PCA stops the backdoor completely, in both splits, with either version.**
   * The two attackers stand out from round 1 (IID) or round 5 (non-IID), with silhouette up
     to 0.98, and are flagged in every round after that. That is why per-round and sticky give
     identical results.
   * ASR stays at the clean level (0.15–0.17%) instead of climbing to 93–94%.
   * The cost is 0.9 points of accuracy.
2. **Against label flipping, per-round PCA does nothing, but sticky PCA works whenever the
   attackers stand out even briefly.**
   * The attackers' updates hover around the threshold (silhouette 0.77–0.94). Per-round PCA
     drops them for a round, they rejoin the next, and the damage continues.
   * Sticky PCA keeps them out after the first clear round:
     * O→0 recall is fully restored in IID (48% → 72%, clean 68%), and mostly in non-IID
       (43% → 63%, clean 70%);
     * non-IID A→h recovers 9 of its 15 lost points (flagged only from round 13).
3. **Some label flips stay invisible.** IID A→h and D→0 in both splits are never flagged, so no
   version of PCA helps. These attackers hold only 3–11 images of the attacked letter (out of
   1,000), so their updates look like normal variation between honest clients. Yet the attacks
   still cost the letter 11–15 points of recall, because both attackers train every round.
4. **How much each attacker poisons decides detectability.** A backdoor attacker relabels about
   197 images and adds a new feature (the trigger). The 'O' attackers relabel 37–44 images, and
   are caught early. The 'A' and 'D' attackers relabel 3–11, and are caught late or never.
5. **No honest client was ever flagged**, in any run. This matters for the sticky rule, where a
   single false flag would exclude an honest client permanently.
6. **Non-IID makes everything slightly worse.** The attacks do more damage (−15 / −15 / −28
   points vs −11 / −12 / −20 IID), and sticky PCA restores less of it.

## Caveats

* **One seed so far.** Seeds 43 and 44 will show how stable these numbers are.
* **The server is assumed to know which class to watch:** the source letter, or 'A' for the
  backdoor. Without that, it would have to watch all 62 rows, with more false alarms.
* **The threshold is fixed at 0.90 from clean calibration runs.** A lower threshold would catch
  O→0 attackers more often, but would also flag honest clients in clean non-IID runs.
* **The sticky rule has no way back.** A single false flag would exclude an honest client for good.
  It never happened here: no clean run ever reached the threshold, and no honest client was
  flagged in an attacked run. It is a real risk with a lower threshold or more varied clients.
* **These attacks are specific.** The label flips poison every source image of only 2 clients
  out of 10. The backdoor is the notebook's, unmodified.

## Reproduce

```bash
python3 pca_study/femnist_hf.py          # download flwrlabs/femnist and build the split (once)
pca_study/run_all.sh                      # all runs; finished runs are skipped
python3 pca_study/analyze_pca.py --seeds 42 --out writeup/pca_study
```
