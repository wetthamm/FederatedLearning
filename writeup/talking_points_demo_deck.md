# Talking points: slides 5–24 of the Group 10 demo deck

These slides supplement the short workshop presentation. The audience has already heard
the headline results:
* the two pairs and their clean confusion (24.2% / 2.2%);
* recall collapsing to 7% / 31% at 50%;
* accuracy hiding the damage (−1.85 / −0.48 pts);
* PCA flagging 10/10 attackers at 20%.

**Recap** marks a one-line reminder. Everything else is new material for this deck.

---

**5: Title, Label-Flipping Attacks and Defense in FEMNIST**
* Recap: same experiment as the workshop. This deck shows how it was built and adds the
  evidence behind the headline numbers.
* Every number comes from our own runs. The method follows Tolpegin et al. (ESORICS 2020).

**6: Research question & headline findings**
* Recap: attack, stealth and defense, with the four headline numbers.
* New framing: the question has two halves. Can a minority damage one class unnoticed, and can
  the server identify who did it? The rest of the deck answers each half with code and data.
* Stealth is now quantified: below 30% malicious, accuracy stays inside run-to-run noise.

**7: Dataset and federated setup**
* 81,766 images from 378 writers (LEAF's 10% sample); each writer's images split 90/10.
* Pooled training images are shuffled once (seed 1) and dealt evenly: ≈1,468 per participant.
* Seeded pairing: a clean run and an attacked run with the same id share the same split and
  the same participant picks. Any difference between them is caused by the attack.
* Class imbalance matters later:
  * digits have 3,338–3,993 training images per class, letters as few as 208;
  * no class is more than 5.4% of the test set.
* The image strip shows 10 real training images. Note the look-alikes: 0/O, 1/l, 5/S.

**8: Threat model and poisoning implementation**
* Attackers are drawn at random for each run (0–25 of 50). They use the same training code as
  honest participants. Only labels change; images are untouched.
* Each attacker relabels every source image it holds: about 53 'O' or 13 'A'.
* The snippet shows the whole attack: a list comprehension that flips labels only for the
  malicious ids.
* Concrete example, 10% run: malicious #5 holds 113 '0' and 0 'O'. Honest #0 holds 69 '0' and
  45 'O'.

**9: Code walkthrough: how the label flip is introduced**
* `LabelFlip` finds every source label and overwrites it with the target.
* It is applied once, before training. After that, poisoned participants are
  indistinguishable in behaviour.
* Our contribution: the original code had one hand-written function per digit pair. This class
  works for any of FEMNIST's 62 classes, so any pair can be tested.

**10: Code walkthrough: from updates to a flagged participant**
* Recap: PCA detection at silhouette ≥ 0.65.
* New: what the code actually does.
  * A: standardize and PCA the 955 source-row updates (paper's Algorithm 1).
  * B: average each participant over all its rounds.
  * C: split in two with k-means and flag the smaller group only if the split is clear.
* What X is: for each update, the change in the 'O' (or 'A') row of the final layer, local model
  minus global model. That is 1,568 numbers per update, and rounds 10–200 × 5 updates gives 955
  updates.
* Why step B exists: our first version clustered single updates. Early updates are 6–12×
  larger than late ones, so it split early rounds from late ones and flagged 147 updates in a
  clean run. Averaging per participant removes that drift.
* True attacker labels are used only to score the rule, never to make the decision.

**11: Code walkthrough: training and evaluation**
* One loop runs every experiment:
  1. select 5 of 50;
  2. one local epoch;
  3. record the source-row change;
  4. FedAvg;
  5. evaluate on all 8,341 test images.
* Source recall is defined explicitly: the share of the attacked letter still predicted
  correctly. That is the damage metric. The confusion matrix shows where lost images go.
* Engineering win: the recorder keeps 1,568 numbers per update instead of saving every client
  model. That is about 900 MB → 5 MB per run.
* What "the model" means at each step:
  * each participant trains its own copy for one local epoch;
  * the server's global model is the average of the 5 copies;
  * only that global model is tested. Evaluation runs in eval mode, so batch norm uses its
    stored statistics.

**12: Experiment flow (pipeline)**
* End to end:
  1. LEAF data;
  2. 50 IID participants;
  3. m% flip labels;
  4. local CNN;
  5. FedAvg × 200 rounds.
* The run then splits into two branches: evaluation, and defense recording.
* Every run starts from the same initial weights and is evaluated after every round. That is
  what makes the per-round analysis on slide 22 possible.

**13: Demo: one experiment from input to output**
* Real console output of a 3-round run (O→0, 10% malicious). A full run is the same command
  without `--rounds 3`.
* Point at the log:
  * the 5 poisoned participants;
  * #5's counts ('O' gone, '0' inflated);
  * a malicious participant (#19) picked in round 1;
  * accuracy climbing 53.7% → 64.0% → 71.8%.
* Output files feed every chart: per-class results, confusion matrix, participant picks and
  settings.

**14: CNN model architecture**

*What the network is*
* A small two-block convolutional network: the paper's Fashion-MNIST model, with the output
  layer widened from 10 to 62 classes. Nothing else changed, because FEMNIST images are also
  28×28 grayscale.
* Layer by layer:

  | Layer | Output shape | Parameters |
  |---|---|---|
  | Input | 1 × 28 × 28 | — |
  | Conv 5×5, 16 filters (padding 2) + batch norm + ReLU | 16 × 28 × 28 | 416 + 32 |
  | Max-pool 2×2 | 16 × 14 × 14 | — |
  | Conv 5×5, 32 filters + batch norm + ReLU | 32 × 14 × 14 | 12,832 + 64 |
  | Max-pool 2×2 | 32 × 7 × 7 | — |
  | Flatten | 1,568 | — |
  | Fully connected → 62 outputs | 62 class scores | 97,278 |

* 110,622 parameters in total, a 0.45 MB file. **88% of them sit in the final layer**, and
  that layer is where both the attack and the defense act.
* No dropout and no data augmentation. Softmax is applied only at prediction time; training
  uses cross-entropy loss.

*Why the last layer matters*
* Each class has its own row of 1,568 weights (`fc.weight[c]`). A class's score is that row
  multiplied by the 1,568 image features.
* Flipping 'O' to '0' mainly teaches the 'O' row to *stop* responding to O-shaped features, and
  the '0' row to start. That is why the defense inspects only the source class's row.

*How it is trained (per participant)*
* SGD with learning rate 0.001, momentum 0.9 and batch size 4: one local epoch is about 367
  update steps over ~1,468 images.
* Each participant keeps its own optimizer between rounds, so its momentum and its
  learning-rate schedule persist.
* The learning rate drops ×0.1 after every 10 rounds that participant has trained. Participants
  are picked about 20 times in 200 rounds (6 to 31 in the seed-3000 run), so most finish at
  0.00001.
* This decay is why late updates are 6–12× smaller than early ones, the drift the defense had to
  correct for (slide 10).

*How the global model is formed*
* Every participant starts from the same initial weights θ₀ (seed 1).
* Each round, the 5 selected models are averaged equally (FedAvg), including the batch-norm
  running statistics. Everyone then receives the averaged model.
* Settings are the paper's, deliberately not re-tuned for FEMNIST, to stay comparable.

*How good the clean model is*
* 86.04% ± 0.09% test accuracy over 10 clean runs. It learns fast: 57% after round 1, 81% by
  round 10, 84.5% by round 50, then levels off.
* Per class it is very uneven. Digits like '3' and '7' reach about 98%. The worst classes are
  lowercase letters that look like other characters ('f', 'p', 's' around 22–28%). Lowercase
  'o' is almost never predicted (0.8% recall), because 'O' and '0' absorb it.
* That unevenness explains the starting points of the two tests: 'O' starts at 75% (it competes
  with '0' and 'o') and 'A' at 92%.

**15: Evaluation protocol: metrics and speed**
* Small test classes limit precision. 'A' has 73 test images, so one image is 1.37 recall
  points. That is why low attack levels are hard to read.
* Noise band: clean accuracy varies by σ = 0.09 across 10 runs, so ±0.27 pts (3σ) is noise.
* Speed:
  * one prediction takes 0.36 ms;
  * 7,074 images/s on 1 thread, 25,940 on 4;
  * one round takes 7.3 s and one full run 24 min.
* The runtime explains the design: about 60 runs is why there are 3 runs per level rather than
  the paper's 10.
* Prediction is cheap because the model is tiny: 110,622 parameters, 0.45 MB, CPU only.
  Training is the expensive part: each round runs 5 × ~367 small SGD steps, then scores all
  8,341 test images.

**16: Results: Test 1, 'O' → '0'**
* Recap: 'O' recall 75 → 7%; accuracy −1.9 pts at 50%.
* New: the full curve.
  * Accuracy stays within 0.3 pts of clean all the way to 30% malicious.
  * Recall falls slowly to 20%, then steeply.
* At 50%, 92% of 'O' test images are read as '0'.

**17: Results: Test 2, 'A' → 'h'**
* Recap: 'A' recall 92 → 31%; accuracy −0.5 pts.
* New: even quieter than Test 1. Accuracy stays within 0.2 pts up to 30%, because 'A' is under
  1% of the test set.
* The clean model has no natural lean toward 'h', yet 58% of 'A's end up as 'h' at 50%.

**18: Test 1 vs Test 2 comparison**
* The look-alike pair is confused 45× more often by the clean model (72.3 vs 1.6 images).
  Even so, from 20% to 40% the two attacks do almost the same damage (within 2.5 pts).
* Look-alikes only matter at the extremes:
  * at 10%: 6.4 vs 3.0 pts lost;
  * at 50%: 'O' keeps 7%, 'A' keeps 31%.
* New finding: the target only gains when it was losing images to the source. '0' recall rises
  14.6 pts, because real 0s that were mistaken for 'O' now go to '0'. 'h' rises only 1.4.
* Implication: a defender who watches for a class whose recall rises would catch only
  look-alike attacks.

**19: Sample analysis: where the flipped images go**
* Recap: 92.1% of 'O' → '0' and 58.2% of 'A' → 'h' at 50%.
* New: the 'other classes' bucket.
  * For 'O' it stays under 1% at every level. The attack is surgical.
  * For 'A' it grows from 5% to 11%. Forcing an unrelated label also makes 'A' harder to
    recognize in general, not only more h-like.

**20: Sample analysis: confidently wrong, not uncertain**
* Models shown: the final global models after round 200 (seed 3000) of three runs, namely
  clean, O→0 at 50% malicious and A→h at 50%. Their overall test accuracy is 85.98%, 83.90% and
  85.36%.
* "Confidence" is the softmax probability the model gives each class. The 62 probabilities sum
  to 100%.
* Softmax output for one image across three models: top-1, the next 4, and the remaining 58
  classes.
* Clean model: 87% 'O'. After the O→0 attack, the same image is 76% '0'.
* Across all 299 'O' images, confidence in '0' rises from 26% to 81%. For 'A', confidence in
  'h' rises from 3% to 49%.
* The attacked O→0 model is slightly *more* confident on average than the clean model.
  Confidence thresholds would not flag it.

**21: Sample analysis: easy, hard and self-made test data**
* Same three saved models as slide 20, tested without any re-training. The font set shows how
  the model handles printed characters it was never trained on.
* Test sets fixed before testing:
  * easy and hard split FEMNIST by whether a class has a look-alike (0/O/o, 1/I/l, 5/S/s…);
  * the self-made font set is 62 characters × 16 fonts × 2 sizes = 1,984 printed images,
    drawn in FEMNIST's format.
* Clean model: 93% easy, 79% hard, 60% fonts. It already reads printed 'O' as '0', with 12%
  'O' recall on fonts.
* The O→0 model loses 4 pts on hard and under 1 on easy, while 'O' recall is 0% on both.
  Overall metrics still barely move.
* The attack carries over to data never seen in training: 'A' recall on fonts falls 75 → 31%
  under A→h.

**22: Attack Successes (discussion)**
* Why it works:
  * attackers push the same letter the same way every time;
  * from 20% malicious, an attacker is in 69% of rounds (93% at 40%), so honest rounds rarely
    undo the damage.
* Why accuracy hides it: the drop is about class share × recall lost. That predicts 1.66
  vs 1.85 observed for 'O', and 0.53 vs 0.48 for 'A'.
* Why 1–2 attackers do nothing:
  * one attacker appears in only 10% of rounds;
  * its update is averaged with 4 honest ones;
  * it holds only ~1/50 of the source images.
* Why results swing:
  * under attack, recall swings 20–40 pts from round to round;
  * runs with an attacker in the last round end lower (r ≈ −0.55);
  * other classes shift identically in both tests (r ≈ 0.9), so those shifts are luck, not
    the attack.

**23: Defense experiment: every damaging attacker is flagged**
* Recap: 10/10 at 20%, 5/5 at 10%.
* New: the full table, including where it fails.
  * 'A' attackers are caught even when there is just 1 or 2.
  * 'O' attackers at 2–4% are not flagged: they rank most extreme, but the split isn't clear
    enough to act.
  * Clean runs are never flagged.
* Why 'A' is easier:
  * honest 'A' updates are quiet (size 0.038), because the letter is already learned, so an
    attacker's update is 1.6–3.0× larger;
  * honest 'O' updates are loud (0.084), because 'O'/'0' is still confused, so attackers
    are only 1.2–1.7× larger.
* Using only rounds 10–50 gives the same result, so the server could act early.
* Caveats:
  * the threshold was chosen after seeing the clean runs;
  * there is one run per level;
  * the server must know the source class.

**24: Conclusion, limitations, next steps**
* Main conclusion: a minority can wipe out one letter while accuracy drops under 2 pts, and
  checking that letter's weights catches every attacker that did damage.
* Limitations:
  * 3 runs per level;
  * IID split;
  * LEAF's 10% sample, though its class mix matches full FEMNIST within 0.16 pts per class;
  * two pairs, with settings not tuned for FEMNIST.
* Interpretation limits: recovery after removing flagged participants is an estimate, not a
  measurement.
* Next steps:
  * 10 runs per level and more letter pairs;
  * a writer-based split on full FEMNIST;
  * re-training with the flagged participants removed.
* Takeaway line: defenses must check each class, or each participant's updates, not just
  accuracy.
