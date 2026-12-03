"""
Summarize the PCA study: tables (CSV and markdown) and charts.

    python3 pca_study/analyze_pca.py --seeds 42 --out writeup/pca_study

For each split (IID, non-IID) and attack, without and with the PCA defense:
* clean accuracy (5,000-image test subset at round 70, and the full 164,296-image test split);
* label flipping: recall of the source letter, and the share of it sent to the target;
* backdoor: attack success rate (ASR) on triggered non-'A' test images;
* PCA: the round both attackers were first excluded, how many rounds each attacker was
  excluded, and how many honest client-rounds were wrongly excluded.

Clean runs are checked offline. They record every class's updates, so the PCA rule is
replayed on the rows each attack watches ('A', 'D', 'O'), and any false alarms are counted.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from pca_study import LABELS, pca_rule  # noqa: E402

ATTACKS = [("A-h", "Label flip A→h (easy)"), ("D-0", "Label flip D→0 (medium)"), ("O-0", "Label flip O→0 (hard)"),
           ("backdoor", "Backdoor (trigger→A)")]
SPLITS = [("iid", "IID"), ("non_iid", "Non-IID")]
NAVY, GOLD, GOLD_D, GRAY, MUTED = "#051E39", "#B39051", "#8F713D", "#8A94A6", "#526579"


def load(res, split, pair, defense, seed):
    p = os.path.join(res, "{}_{}_{}_s{}".format(split, pair, defense, seed))
    if not os.path.exists(p + ".json"):
        return None
    d = json.load(open(p + ".json"))
    z = np.load(p + ".npz")
    d["conf_full"] = z["final_confusion_full"]
    return d


def clean_asr_full(res, split, seed, cache="data/pca_study/femnist_hf.pt"):
    """Clean runs made before ASR tracking: compute ASR on the full test split from the saved model."""
    import torch
    from torch.utils.data import DataLoader, TensorDataset
    from pca_study import FEMNIST_CNN, triggered_test, evaluate, BACKDOOR_TARGET
    mp = os.path.join(res, "{}_none_none_s{}_model.pt".format(split, seed))
    if not os.path.exists(mp):
        return None
    m = FEMNIST_CNN()
    m.load_state_dict(torch.load(mp))
    data = torch.load(cache)
    _, _, c = evaluate(m, DataLoader(TensorDataset(*triggered_test(*data["test_full"])), batch_size=1000))
    return 100.0 * c[:, BACKDOOR_TARGET].sum() / c.sum()


def recall_full(d, src):
    c = d["conf_full"][src]
    return 100.0 * c[src] / c.sum()


def to_target_full(d, src, tgt):
    c = d["conf_full"][src]
    return 100.0 * c[tgt] / c.sum()


def pca_summary(d):
    ex = d["history"]["excluded"]
    both = [i + 1 for i, e in enumerate(ex) if 0 in e and 1 in e]
    return {"first_round_both_excluded": both[0] if both else None,
            "rounds_attacker0_excluded": sum(0 in e for e in ex),
            "rounds_attacker1_excluded": sum(1 in e for e in ex),
            "honest_client_rounds_excluded": sum(len([c for c in e if c not in (0, 1)]) for e in ex),
            "final_silhouette": d["history"]["silhouette"][-1]}


def clean_false_alarms(res, split, seed, theta):
    p = os.path.join(res, "{}_none_none_s{}.npz".format(split, seed))
    if not os.path.exists(p):
        return None
    D = np.load(p)["all_deltas"].astype(np.float32)
    out = {}
    for ch in ("A", "D", "O"):
        c = LABELS.index(ch)
        acted = [pca_rule(D[:r, :, c, :], theta)["acted"] for r in range(1, D.shape[0] + 1)]
        out[ch] = int(sum(acted))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", default="results_pca")
    ap.add_argument("--seeds", nargs="+", type=int, default=[42])
    ap.add_argument("--theta", type=float, default=0.90)
    ap.add_argument("--out", default="writeup/pca_study")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    rows = []
    for split, split_name in SPLITS:
        for seed in a.seeds:
            clean = load(a.res, split, "none", "none", seed)
            if clean is None:
                continue
            fa = clean_false_alarms(a.res, split, seed, a.theta)
            rows.append({"split": split_name, "seed": seed, "attack": "None (clean)", "defense": "none",
                         "acc_quick": clean["history"]["accuracy"][-1], "acc_full": clean["full_test"]["accuracy"],
                         "source_recall_full": None, "to_target_full": None,
                         "asr_full": clean["full_test"].get("asr", clean_asr_full(a.res, split, seed)),
                         "clean_pca_false_alarm_rounds": fa})
            for pair, name in ATTACKS:
                for defense in ("none", "pca", "pca_sticky"):
                    d = load(a.res, split, pair, defense, seed)
                    if d is None:
                        continue
                    r = {"split": split_name, "seed": seed, "attack": name, "defense": defense,
                         "acc_quick": d["history"]["accuracy"][-1], "acc_full": d["full_test"]["accuracy"],
                         "asr_full": d["full_test"].get("asr"), "asr_quick": d["history"]["asr"][-1]}
                    if pair != "backdoor":
                        s, t = LABELS.index(pair[0]), LABELS.index(pair.split("-")[1])
                        r["source_recall_full"] = recall_full(d, s)
                        r["to_target_full"] = to_target_full(d, s, t)
                        r["clean_source_recall_full"] = recall_full(clean, s)
                        r["clean_to_target_full"] = to_target_full(clean, s, t)
                    r.update(pca_summary(d))
                    rows.append(r)
    json.dump(rows, open(os.path.join(a.out, "summary_seeds_{}.json".format("_".join(map(str, a.seeds)))), "w"), indent=1)

    # markdown table
    lines = ["| Split | Attack | Defense | Clean acc. (full test) | Source recall | → target | ASR | Attackers excluded from round | Honest client-rounds excluded |",
             "|---|---|---|---|---|---|---|---|---|"]
    f = lambda v, n=1: "—" if v is None else ("{:.%df}" % n).format(v)
    for r in rows:
        lines.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            r["split"], r["attack"], {"pca": "PCA (per round)", "pca_sticky": "PCA (sticky)"}.get(r["defense"], "none"), f(r["acc_full"], 2),
            f(r.get("source_recall_full")), f(r.get("to_target_full")), f(r.get("asr_full"), 2),
            r.get("first_round_both_excluded") or ("—" if r["defense"] == "none" else "never"),
            r.get("honest_client_rounds_excluded", "—") if r["defense"] != "none" else "—"))
    open(os.path.join(a.out, "summary_table.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    mean_table(a, rows)

    charts(a, rows)


def agg(rows, split_name, attack, defense, key):
    v = [r[key] for r in rows if r["split"] == split_name and r["attack"] == attack and r["defense"] == defense
         and r.get(key) is not None]
    return (float(np.mean(v)), float(np.std(v)), len(v)) if v else (np.nan, np.nan, 0)


def mean_table(a, rows):
    """Mean ± std over seeds for every split / attack / defense."""
    f = lambda m, sd, n=1: "—" if np.isnan(m) else ("{:.%df} ± {:.%df}" % (n, n)).format(m, sd)
    lines = ["| Split | Attack | Defense | Seeds | Clean acc. (full test) | Source recall | ASR | Seeds with attackers flagged | Honest client-rounds excluded |",
             "|---|---|---|---|---|---|---|---|---|"]
    for _, split_name in SPLITS:
        for attack in ["None (clean)"] + [n for _, n in ATTACKS]:
            for defense in ("none", "pca", "pca_sticky"):
                sel = [r for r in rows if r["split"] == split_name and r["attack"] == attack and r["defense"] == defense]
                if not sel:
                    continue
                acc, rec, asr = (agg(rows, split_name, attack, defense, k) for k in ("acc_full", "source_recall_full", "asr_full"))
                flagged = sum(1 for r in sel if r.get("first_round_both_excluded"))
                lines.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
                    split_name, attack, {"pca": "PCA (per round)", "pca_sticky": "PCA (sticky)"}.get(defense, "none"), len(sel),
                    f(*acc[:2], n=2), f(*rec[:2]), f(*asr[:2], n=2),
                    "—" if defense == "none" else "{}/{}".format(flagged, len(sel)),
                    "—" if defense == "none" else sum(r.get("honest_client_rounds_excluded", 0) for r in sel)))
    open(os.path.join(a.out, "summary_mean.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


def charts(a, rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "Inter", "font.size": 13, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#DDE3E8", "axes.grid": True, "axes.grid.axis": "y", "grid.color": "#DDE3E8",
                         "text.color": NAVY, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                         "legend.frameon": False, "savefig.dpi": 200})
    seed = a.seeds[0]
    # 1. label flipping: source recall, clean vs attack vs attack + PCA
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), sharey=True)
    for ax, (split, split_name) in zip(axes, SPLITS):
        x = np.arange(3)
        vals = {k: [] for k in ("clean", "none", "pca", "pca_sticky")}
        errs = {k: [] for k in vals}
        for pair, name in ATTACKS[:3]:
            for k in ("none", "pca", "pca_sticky"):
                m, sd, _ = agg(rows, split_name, name, k, "source_recall_full")
                vals[k].append(m); errs[k].append(sd)
            m, sd, _ = agg(rows, split_name, name, "none", "clean_source_recall_full")
            vals["clean"].append(m); errs["clean"].append(sd)
        for i, (k, col, lab) in enumerate([("clean", GRAY, "No attack"), ("none", GOLD, "Attack, no defense"),
                                           ("pca", "#4C6A8C", "Attack + PCA (per round)"), ("pca_sticky", NAVY, "Attack + PCA (sticky)")]):
            ax.bar(x + (i - 1.5) * 0.21, vals[k], 0.19, color=col, label=lab,
                   yerr=errs[k] if len(a.seeds) > 1 else None, error_kw={"ecolor": "#9AA5B4", "capsize": 2, "lw": 1})
            for xx, v, e in zip(x + (i - 1.5) * 0.21, vals[k], errs[k]):
                if not np.isnan(v):
                    ax.text(xx, v + (e if len(a.seeds) > 1 else 0) + 1.2, "{:.0f}".format(v), ha="center", fontsize=10)
        ax.set_xticks(x, ["A→h (easy)", "D→0 (medium)", "O→0 (hard)"])
        ax.set_title(split_name, loc="left", fontsize=14)
        ax.set_ylim(0, 105)
    axes[0].set_ylabel("Source-letter recall, full test (%)" + (" — mean ± std over seeds" if len(a.seeds) > 1 else ""))
    axes[0].legend(loc="upper center", bbox_to_anchor=(1.05, -0.12), ncol=4)
    fig.savefig(os.path.join(a.out, "p1_labelflip_recall.png"), bbox_inches="tight")
    plt.close(fig)

    # 2. backdoor ASR over rounds
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5), sharey=True)
    for ax, (split, split_name) in zip(axes, SPLITS):
        for k, col, lab, ls in [("none", GOLD, "Backdoor, no defense", "-"), ("pca", "#4C6A8C", "Backdoor + PCA (per round)", "-"),
                                ("pca_sticky", NAVY, "Backdoor + PCA (sticky)", "--")]:
            curves = [d["history"]["asr"] for d in (load(a.res, split, "backdoor", k, s) for s in a.seeds) if d]
            if curves:
                c = np.array(curves)
                rounds = np.arange(1, c.shape[1] + 1)
                ax.plot(rounds, c.mean(0), color=col, lw=2, ls=ls, label=lab)
                if len(curves) > 1:
                    ax.fill_between(rounds, c.min(0), c.max(0), color=col, alpha=0.15, lw=0)
        ax.set_title(split_name, loc="left", fontsize=14)
        ax.set_xlabel("Communication round")
        ax.set_ylim(-2, 102)
    axes[0].set_ylabel("Attack success rate (%)")
    axes[0].legend(loc="center right")
    fig.savefig(os.path.join(a.out, "p2_backdoor_asr.png"), bbox_inches="tight")
    plt.close(fig)

    # 3. PCA separation (silhouette) per round, attacked runs with PCA, vs the threshold
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5), sharey=True)
    styles = {"A-h": (GOLD, "-"), "D-0": (GOLD_D, "--"), "O-0": (MUTED, "-."), "backdoor": (NAVY, "-")}
    for ax, (split, split_name) in zip(axes, SPLITS):
        for pair, name in ATTACKS:
            d = load(a.res, split, pair, "none", seed)
            if d:
                col, ls = styles[pair]
                ax.plot(d["history"]["round"], d["history"]["silhouette"], color=col, ls=ls, lw=1.8, label=name)
        ax.axhline(a.theta, color="#A4443A", lw=1, ls=":")
        ax.text(70, a.theta + 0.01, "threshold {:.2f}".format(a.theta), ha="right", va="bottom", fontsize=10, color="#A4443A")
        ax.set_title(split_name, loc="left", fontsize=14)
        ax.set_xlabel("Communication round")
        ax.set_ylim(0.3, 1.02)
    axes[0].set_ylabel("PCA split clarity (silhouette)")
    axes[0].legend(loc="upper center", bbox_to_anchor=(1.05, -0.15), ncol=4, fontsize=11)
    fig.savefig(os.path.join(a.out, "p3_pca_separation.png"), bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
