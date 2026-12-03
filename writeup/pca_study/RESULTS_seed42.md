# PCA defense against label flipping and backdoor attacks: results, seed 42

The setup is the backdoor experiment's, made identical. Data is Hugging Face `flwrlabs/femnist`,
with the same writer split and the same 1,000 images per client. Ten clients all train every
round, for 70 rounds. Clients 0 and 1 are malicious. The model is the same CNN with the same
training settings.

The PCA defense runs at the server every round. It looks at each client's update to one class's
output weights: the attacked letter for label flipping, and 'A' for the backdoor. It flags a
minority group of clients and leaves them out of FedAvg for that round. Its threshold (silhouette
≥ 0.90) was set on separate clean runs (seed 7, highest score 0.873).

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
"Excluded" means both attackers were left out of aggregation.

| Split | Attack | Clean recall / ASR | Attack, no defense | Attack + PCA | Rounds excluded (of 70) | Honest clients excluded |
|---|---|---|---|---|---|---|
| IID | A→h (easy) | 'A' 79.7% | 68.3% | 68.3% | 0 | 0 |
| IID | D→0 (medium) | 'D' 64.3% | 52.5% | 52.5% | 0 | 0 |
| IID | O→0 (hard) | 'O' 67.9% | 48.3% | 49.2% | 8 | 0 |
| IID | Backdoor → 'A' | ASR 0.16% | ASR 94.22% | **ASR 0.17%** | **70 (from round 1)** | 0 |
| Non-IID | A→h (easy) | 'A' 81.8% | 66.8% | 67.0% | 4 | 0 |
| Non-IID | D→0 (medium) | 'D' 64.1% | 49.6% | 49.6% | 0 | 0 |
| Non-IID | O→0 (hard) | 'O' 70.4% | 42.7% | 42.7% | 13 | 0 |
| Non-IID | Backdoor → 'A' | ASR 0.16% | ASR 93.44% | **ASR 0.15%** | **66 (from round 5)** | 0 |

Global accuracy barely moves under label flipping (79.4–80.3%). With the backdoor, PCA costs
0.9 points of accuracy: 79.64 → 78.76 (IID) and 80.23 → 79.37 (non-IID). The cost is roughly
what losing 2 of the 10 clients' data costs.

![Label flipping recall](p1_labelflip_recall.png)
![Backdoor ASR](p2_backdoor_asr.png)
![PCA separation](p3_pca_separation.png)

## Findings

1. **PCA stops the backdoor completely, in both splits.**
   * The two attackers stand out from round 1 (IID) or round 5 (non-IID), with silhouette up
     to 0.98, and are excluded almost every round.
   * ASR stays at the clean level (0.15–0.17%) instead of climbing to 93–94%.
   * No honest client was ever excluded.
2. **PCA does not stop label flipping here.**
   * The attacks still cost the attacked letter 11–28 points of recall.
   * The attackers' updates sit at or below the threshold (silhouette 0.77–0.94), inside the
     range clean runs reach on their own (up to 0.87).
   * PCA excluded them only in brief stretches (0–13 of 70 rounds), which changed nothing.
3. **The reason is how much each attacker poisons.**
   * A backdoor attacker relabels about 197 of its 1,000 images, and adds a new visual feature
     (the trigger) that the 'A' row must learn.
   * A label-flipping attacker relabels only the source letters it happens to hold: 37–44 'O',
     5–11 'A', or 3–8 'D'.
   * That is enough to hurt the letter, because both attackers train every round. But the
     change it makes to the watched weights is no larger than the normal differences between
     honest clients.
4. **Difficulty works differently for the attack and for PCA.**
   * The hard pair (O→0) does the most damage (−20 / −28 points) and is the only label flip PCA
     ever notices, because 'O' is common enough to give attackers ~40 images to flip.
   * The easy and medium pairs do less damage and are invisible to PCA.
5. **Non-IID makes everything slightly worse.** The attacks do more damage (−15 / −15 / −28
   points vs −11 / −12 / −20 IID), and honest clients differ more from each other, which is
   why the threshold had to be 0.90.

## Caveats

* **One seed so far.** Seeds 43 and 44 will show how stable these numbers are.
* **The server is assumed to know which class to watch:** the source letter, or 'A' for the
  backdoor. Without that, it would have to watch all 62 rows, with more false alarms.
* **The threshold is fixed at 0.90 from clean calibration runs.** A lower threshold would catch
  O→0 attackers more often, but would also flag honest clients in clean non-IID runs.
* **The exclusion is per round.** A flagged client can rejoin the next round. A "sticky" rule
  (once flagged, always excluded) is a natural variant that was not tested.
* **These attacks are specific.** The label flips poison every source image of only 2 clients
  out of 10. The backdoor is the notebook's, unmodified.

## Reproduce

```bash
python3 pca_study/femnist_hf.py          # download flwrlabs/femnist and build the split (once)
pca_study/run_all.sh                      # all runs; finished runs are skipped
python3 pca_study/analyze_pca.py --seeds 42 --out writeup/pca_study
```
