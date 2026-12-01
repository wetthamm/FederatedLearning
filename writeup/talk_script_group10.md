# 5-minute script: dataset and label-flipping attack (Group 10 deck, slides 4–8)

Roughly 690 words, about 5 minutes at a normal speaking pace. Times are approximate.
If a teammate presents slide 4, start at slide 5; slides 5–8 take about 4 minutes.

---

## Slide 4: Same task, different experimental configurations (≈1:00)

Before I get into the attack, a quick word on the data, because our two experiments use
FEMNIST in different ways.

FEMNIST is handwritten characters: 62 classes, the ten digits plus upper- and lowercase
letters. Each image is a 28-by-28 grayscale scan, labeled with the person who wrote it.

For label flipping I used LEAF's standard 10% sample: 378 writers, about 73,000 training
images and 8,300 test images. I dealt the training images out evenly to 50 participants. Each
round, the server picks 5 of them at random, they train for one epoch, and the server averages
their models. That repeats for 200 rounds.

The backdoor experiment uses the full Flower version of the dataset, with 10 clients that all
train every round and different training settings. So as we go, compare the patterns, not the
headline percentages.

## Slide 5: Label flipping: change the label, not the image (≈0:55)

Label flipping is the simplest kind of poisoning: the attacker changes the label, not the
image. A malicious participant takes every image of one letter in its own data, relabels it as
another letter, and then trains completely normally. There's no trigger and nothing unusual
about the images. And since the server never sees the data, it can't check the labels.

I ran two attacks. The first, O to zero, uses letters that already look alike: even without
an attack, the model calls 24% of O's a zero. The second, A to h, uses letters that look
nothing alike: only about 2% of A's go to h. That tells us whether the attacker needs a
look-alike pair. I varied the malicious share from 0 to 50%, with 10 clean runs and 3 runs per
attack level.

## Slide 6: Targeted class recall collapses as attacker share rises (≈1:00)

This is what happens to the attacked letter. Each bar is how much recall we lose compared with
the clean model, where recall is the share of that letter the model still gets right. Gold is
O to zero, navy is A to h.

On the left, with one, two or even five attackers out of fifty, the change is within normal
run-to-run variation, so we can't tell it apart from noise. Around 20% the damage becomes
clear, and then it climbs steeply. At 50%, O recall falls from 75% to about 7%, and A recall
from 92% to 31%.

What surprised me is that between 20 and 40%, both attacks do almost the same damage, even
though the model naturally confuses O and zero far more often. So the attacker doesn't need a
look-alike pair. That only makes a difference at the extremes.

## Slide 7: Global accuracy conceals class-level damage (≈0:55)

Here is where the attacked letter's test images end up. Light gray means still correct. At 50%
malicious, 92% of O's are now called zero, and almost none go anywhere else. The model learns
exactly the lie it was taught. For A, 58% become h, and a few scatter to other letters.

Yet global accuracy, the number a server would normally watch, drops by less than 2 points for
O and half a point for A. These letters are a small slice of the test set: O is 3.6% and A is
under 1%. For O, the zero class also wins back some images, which offsets part of the loss. So
a model can lose most of a letter while its overall accuracy looks healthy.

## Slide 8: PCA detects malicious clients from output updates (≈1:00)

So can the server catch the attackers? Following the original paper, the server looks only at
the weights that feed the attacked letter's output: 1,568 numbers per update. Honest
participants pull those weights toward the letter, and attackers push them the other way. The
server compresses each update with PCA, averages each participant's score over every round it
trained, and splits the participants into two groups. It only acts if the split is clear,
meaning a silhouette score of at least 0.65.

Each dot is a participant, and the crosses are attackers. At 20% malicious, all 10 attackers
were flagged in both attacks, and no honest participant was. At 10%, all 5 were caught, along
with a few false positives.

Two caveats. The server has to know which letter is under attack. And this is detection, not
recovery: we didn't retrain without the flagged clients.

With that, I'll hand it over to Cha for the backdoor experiment.

---

**If you're asked:**

* **Why so few runs?** Each run takes about 25 minutes on CPU, so there are 3 per level. The
  trend is clear, but individual numbers can shift by a few points.
* **Does it hold on the full dataset?** Our 10% sample has the same class mix as full FEMNIST,
  to within 0.16 percentage points per class. The threshold and the defense results depend on
  our 50-participant IID setup, though.
* **Why does the defense work better for A?** The model already knows A well, so honest
  updates barely touch it. An attacker's update stands out: it is 1.6–3 times larger, against
  1.2–1.7 times for O.
