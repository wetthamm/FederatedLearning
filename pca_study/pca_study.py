"""
PCA defense against label flipping, using the backdoor experiment's federated setup.

The federated learning setup matches BDS_Proj_Jh_Cha.ipynb:

* 10 clients, all 10 train every round, 70 rounds;
* FEMNIST_CNN: conv 3x3 (32 filters), conv 3x3 (64), each followed by ReLU and a 2x2
  max-pool, then FC 3136 -> 128 -> 62;
* local training: 3 epochs, batch 32, plain SGD (momentum 0) with
  lr = 0.04 * 0.985^round and a fresh optimizer every round;
* aggregation: FedAvg weighted by client size;
* malicious clients: 0 and 1 (20%);
* ``set_seed(seed)`` at the start of every run, and every run starts from the same initial
  weights (seed 42).

New in this study:

* attacks:
  * label flipping: malicious clients relabel every source-class image in their 1,000
    training images as the target class;
  * the backdoor notebook's backdoor: 20% of the malicious clients' non-'A' images get a
    2x2 corner trigger and the label 'A'. ASR is measured on the 4,946 triggered non-'A'
    test images, as in that notebook;
* defenses: "pca" excludes the flagged group for that round only; "pca_sticky" excludes a
  client for the rest of training once it has been flagged.
* defense details: the PCA defense (Tolpegin et al., Algorithm 1) used online, at the server. Each
  round, before aggregation:
  1. take every client's update to the source class's output weights (the fc2 row,
     128 numbers);
  2. standardize all updates seen so far and project them onto 2 principal components;
  3. average each client's PC 1 over its rounds;
  4. split the 10 averages in two with k-means;
  5. if the split is clear (silhouette >= theta) and the smaller group is a minority,
     leave that group out of FedAvg this round.
  The server is assumed to know the source class, as in the paper;
* monitoring: the same PCA statistics are recorded in every run, including runs with the
  defense off. This shows the signal is there, and calibrates theta on clean runs.

Usage:
    python3 pca_study/pca_study.py --split non_iid iid --pair none A-h O-0 --defense none pca \\
        --seeds 42 43 44 --theta 0.80 --jobs 4 --out results_pca
"""
import argparse
import copy
import json
import multiprocessing
import os
import random
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, TensorDataset

NUM_ROUNDS = 70
LOCAL_EPOCHS = 3
BATCH_SIZE = 32
INITIAL_LR = 0.04
LR_DECAY = 0.985
MALICIOUS_CLIENTS = [0, 1]
LABELS = [str(i) for i in range(10)] + [chr(65 + i) for i in range(26)] + [chr(97 + i) for i in range(26)]
PAIRS = {"none": None, "A-h": ("A", "h"), "O-0": ("O", "0"), "backdoor": "backdoor"}  # medium pair added with --medium
BACKDOOR_TARGET = 10   # 'A', as in the backdoor notebook
POISON_RATE = 0.2


def add_trigger(X):
    """2x2 patch at the bottom-right, set to the normalized value 0.0 (mid-gray)."""
    X = X.clone()
    X[:, :, 26:28, 26:28] = 0.0
    return X


def backdoor_poison(X, Y, client_id, target=BACKDOOR_TARGET, rate=POISON_RATE):
    """The notebook's PoisonedDataset: 20% of the client's non-target images get the trigger
    and the target label; random.Random(42 + client_id) chooses them."""
    cand = [i for i in range(len(Y)) if int(Y[i]) != target]
    idx = sorted(random.Random(42 + client_id).sample(cand, int(len(cand) * rate)))
    X, Y = X.clone(), Y.clone()
    X[idx] = add_trigger(X[idx])
    Y[idx] = target
    return X, Y, len(idx)


def triggered_test(X, Y, target=BACKDOOR_TARGET):
    """The notebook's BackdoorTestDataset: every non-target test image, triggered, original label kept."""
    keep = Y != target
    return add_trigger(X[keep]), Y[keep]


class FEMNIST_CNN(nn.Module):
    def __init__(self, num_classes=62):
        super(FEMNIST_CNN, self).__init__()
        self.conv1 = nn.Conv2d(in_channels=1, out_channels=32, kernel_size=3, padding=1)
        self.conv2 = nn.Conv2d(in_channels=32, out_channels=64, kernel_size=3, padding=1)
        self.pool = nn.MaxPool2d(2, 2)
        self.fc1 = nn.Linear(64 * 7 * 7, 128)
        self.fc2 = nn.Linear(128, num_classes)

    def forward(self, x):
        x = self.pool(F.relu(self.conv1(x)))
        x = self.pool(F.relu(self.conv2(x)))
        x = torch.flatten(x, start_dim=1)
        x = F.relu(self.fc1(x))
        return self.fc2(x)


def set_seed(seed=42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def local_train(model, train_loader, epochs=LOCAL_EPOCHS, lr=INITIAL_LR, momentum=0):
    model.train()
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.SGD(model.parameters(), lr=lr, momentum=momentum)
    total_loss = 0.0
    for _ in range(epochs):
        for images, labels in train_loader:
            optimizer.zero_grad()
            loss = criterion(model(images), labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
    return total_loss / (epochs * len(train_loader))


def fedavg(global_model, client_models, client_sizes):
    total = sum(client_sizes)
    weights = copy.deepcopy(global_model.state_dict())
    states = [m.state_dict() for m in client_models]
    for key in weights.keys():
        weights[key] = sum(states[i][key] * (client_sizes[i] / total) for i in range(len(client_models)))
    global_model.load_state_dict(weights)
    return global_model


@torch.no_grad()
def evaluate(model, loader, num_classes=62):
    """Loss, accuracy and the confusion matrix (rows = true class)."""
    model.eval()
    criterion = nn.CrossEntropyLoss()
    total_loss, conf = 0.0, np.zeros((num_classes, num_classes), dtype=np.int64)
    for images, labels in loader:
        out = model(images)
        total_loss += criterion(out, labels).item() * labels.size(0)
        np.add.at(conf, (labels.numpy(), out.argmax(1).numpy()), 1)
    n = conf.sum()
    return total_loss / n, 100.0 * np.trace(conf) / n, conf


def pca_rule(deltas, theta, min_rounds=1):
    """deltas: (rounds, clients, 128) source-row updates so far. Returns stats and flagged ids."""
    from sklearn.cluster import KMeans
    from sklearn.decomposition import PCA
    from sklearn.metrics import silhouette_score
    from sklearn.preprocessing import StandardScaler
    r, k, d = deltas.shape
    X = deltas.reshape(r * k, d)
    pc1 = PCA(n_components=2).fit_transform(StandardScaler().fit_transform(X))[:, 0].reshape(r, k)
    avg = pc1.mean(0).reshape(-1, 1)
    labels = KMeans(n_clusters=2, n_init=10, random_state=0).fit(avg).labels_
    counts = np.bincount(labels, minlength=2)
    sil = float(silhouette_score(avg, labels)) if counts.min() > 0 else 0.0
    small = int(np.argmin(counts))
    act = r >= min_rounds and sil >= theta and counts[small] < k / 2
    flagged = [int(c) for c in np.where(labels == small)[0]] if act else []
    return {"silhouette": round(sil, 4), "acted": bool(act), "flagged": flagged,
            "pc1_avg": [round(float(v), 4) for v in avg[:, 0]]}


def load_split(data, split, source, target, attack="flip"):
    """Client loaders (malicious clients poisoned) and the 5,000-image test loader."""
    loaders, sizes = [], []
    for cid, (X, Y) in enumerate(data[split]):
        Y = Y.clone()
        if attack == "backdoor" and cid in MALICIOUS_CLIENTS:
            X, Y, _ = backdoor_poison(X, Y, cid)
        elif source is not None and cid in MALICIOUS_CLIENTS:
            Y[Y == source] = target
        loaders.append(DataLoader(TensorDataset(X, Y), batch_size=BATCH_SIZE, shuffle=True))
        sizes.append(len(Y))
    test_loader = DataLoader(TensorDataset(*data["test_quick"]), batch_size=BATCH_SIZE, shuffle=False)
    return loaders, sizes, test_loader


def run_experiment(data, split, pair, defense, seed, theta, num_rounds=NUM_ROUNDS, rng_compat=True,
                   monitor_class=None, log=print, checkpoint=None, checkpoint_every=5):
    """One federated run. pair: (source_char, target_char), "backdoor", or None (clean).

    PCA watches the source class's output row for label flipping, the target class's row
    ('A') for the backdoor, and monitor_class in clean runs."""
    backdoor = pair == "backdoor"
    source = LABELS.index(pair[0]) if (pair and not backdoor) else None
    target = LABELS.index(pair[1]) if (pair and not backdoor) else None
    watch = BACKDOOR_TARGET if backdoor else (source if source is not None else monitor_class)
    loaders, sizes, test_loader = load_split(data, split, source, target, "backdoor" if backdoor else "flip")
    # ASR on the triggered test set is measured every round in every run, as in the backdoor
    # notebook. Building that loader also draws one number from torch's RNG, so doing the same
    # keeps the random sequence identical to the notebook's runs.
    asr_loader = DataLoader(TensorDataset(*triggered_test(*data["test_quick"])), batch_size=BATCH_SIZE, shuffle=False)

    set_seed(42)
    initial_state = copy.deepcopy(FEMNIST_CNN().state_dict())
    set_seed(seed)
    model = FEMNIST_CNN()
    model.load_state_dict(copy.deepcopy(initial_state))

    hist = {k: [] for k in ("round", "lr", "loss", "accuracy", "asr", "source_recall", "to_target", "excluded",
                            "silhouette", "seconds")}
    recall_rows, deltas, pca_log, all_deltas = [], [], [], []
    banned = set()
    start = 0
    if checkpoint and os.path.exists(checkpoint):
        # Resume exactly: model, logs and every random-number state as they were.
        ck = torch.load(checkpoint, weights_only=False)
        model.load_state_dict(ck["model"])
        hist, recall_rows, deltas, pca_log, all_deltas = ck["hist"], ck["recall_rows"], ck["deltas"], ck["pca_log"], ck["all_deltas"]
        banned, start = set(ck["banned"]), ck["round"]
        if pca_log:
            stats = pca_log[-1]
        torch.set_rng_state(ck["torch_rng"]); random.setstate(ck["py_rng"]); np.random.set_state(ck["np_rng"])
        log("resumed {} from round {}".format(os.path.basename(checkpoint), start))
    for r in range(start, num_rounds):
        t0 = time.perf_counter()
        lr = INITIAL_LR * (LR_DECAY ** r)
        client_models = []
        global_fc2 = model.state_dict()["fc2.weight"].clone()
        global_row = global_fc2[watch] if watch is not None else None
        for cid in range(len(loaders)):
            local = copy.deepcopy(model)
            local_train(local, loaders[cid], epochs=LOCAL_EPOCHS, lr=lr)
            client_models.append(local)
        if pair is None:  # clean run: keep every class row for offline calibration
            all_deltas.append(np.stack([(m.state_dict()["fc2.weight"] - global_fc2).numpy().astype(np.float16)
                                        for m in client_models]))
        if watch is not None:
            deltas.append(np.stack([(m.state_dict()["fc2.weight"][watch] - global_row).numpy() for m in client_models]))
            stats = pca_rule(np.array(deltas), theta)
            pca_log.append(stats)
        if defense == "pca" and watch is not None:
            excluded = stats["flagged"]
        elif defense == "pca_sticky" and watch is not None:
            banned.update(stats["flagged"])   # once flagged, excluded for the rest of training
            excluded = sorted(banned)
        else:
            excluded = []
        keep = [i for i in range(len(client_models)) if i not in excluded]
        model = fedavg(model, [client_models[i] for i in keep], [sizes[i] for i in keep])

        loss, acc, conf = evaluate(model, test_loader)
        _, _, asr_conf = evaluate(model, asr_loader)
        asr = 100.0 * asr_conf[:, BACKDOOR_TARGET].sum() / asr_conf.sum()
        with np.errstate(divide="ignore", invalid="ignore"):
            recall = np.nan_to_num(np.diag(conf) / conf.sum(1))
        hist["round"].append(r + 1); hist["lr"].append(lr); hist["loss"].append(loss); hist["accuracy"].append(acc)
        hist["asr"].append(asr)
        hist["source_recall"].append(100 * recall[source] if source is not None else None)
        hist["to_target"].append(100 * conf[source, target] / conf[source].sum() if source is not None else None)
        hist["excluded"].append(excluded)
        hist["silhouette"].append(pca_log[-1]["silhouette"] if pca_log else None)
        hist["seconds"].append(time.perf_counter() - t0)
        recall_rows.append(recall)
        if checkpoint and ((r + 1) % checkpoint_every == 0) and r + 1 < num_rounds:
            tmp = checkpoint + ".tmp"
            torch.save({"model": model.state_dict(), "hist": hist, "recall_rows": recall_rows, "deltas": deltas,
                        "pca_log": pca_log, "all_deltas": all_deltas, "banned": sorted(banned), "round": r + 1,
                        "torch_rng": torch.get_rng_state(), "py_rng": random.getstate(), "np_rng": np.random.get_state()}, tmp)
            os.replace(tmp, checkpoint)
        if (r + 1) % 10 == 0 or r == 0:
            log("{} {} {} seed {} | round {:2d} | acc {:.2f}% | ASR {:.2f}%{}{}".format(
                split, "backdoor" if backdoor else (pair and "{}->{}".format(*pair) or "clean"), defense, seed, r + 1, acc, asr,
                " | source recall {:.1f}%".format(100 * recall[source]) if source is not None else "",
                " | excluded {}".format(excluded) if excluded else ""))
    return model, hist, np.array(recall_rows), conf, np.array(deltas), pca_log, np.array(all_deltas)


def final_full_test(model, data):
    if "test_full" not in data:
        return None
    X, Y = data["test_full"]
    loader = DataLoader(TensorDataset(X, Y), batch_size=1000, shuffle=False)
    loss, acc, conf = evaluate(model, loader)
    _, _, asr_conf = evaluate(model, DataLoader(TensorDataset(*triggered_test(X, Y)), batch_size=1000, shuffle=False))
    return {"loss": loss, "accuracy": acc, "confusion": conf,
            "asr": 100.0 * asr_conf[:, BACKDOOR_TARGET].sum() / asr_conf.sum()}


def run_job(job):
    torch.set_num_threads(job.pop("threads", 1))
    out_dir = job.pop("out_dir")
    pair = PAIRS_ALL[job["pair"]]
    name = "{}_{}_{}_s{}".format(job["split"], job["pair"], job["defense"], job["seed"])
    path = os.path.join(out_dir, name)
    if os.path.exists(path + ".json"):
        return name + " (skipped, done)"
    if job["defense"] == "pca_sticky":
        # Until the first flag, sticky PCA trains exactly like per-round PCA. So if the
        # per-round run never flagged anyone, the sticky run is identical: reuse it.
        twin = os.path.join(out_dir, "{}_{}_pca_s{}".format(job["split"], job["pair"], job["seed"]))
        if os.path.exists(twin + ".json"):
            t = json.load(open(twin + ".json"))
            if not any(t["history"]["excluded"]):
                import shutil
                t["job"]["defense"] = "pca_sticky"
                t["note"] = "identical to the per-round PCA run, which never flagged a client"
                json.dump(t, open(path + ".json", "w"))
                shutil.copy(twin + ".npz", path + ".npz")
                if os.path.exists(twin + "_model.pt"):
                    shutil.copy(twin + "_model.pt", path + "_model.pt")
                return name + " (copied from the per-round PCA run: no flags)"
    from femnist_hf import prepare
    data = prepare(job.pop("cache"))
    model, hist, recall, conf, deltas, pca_log, all_deltas = run_experiment(
        data, job["split"], pair, job["defense"], job["seed"], job["theta"], num_rounds=job["rounds"],
        monitor_class=job.get("monitor_class"), checkpoint=os.path.join(out_dir, "ckpt_" + name + ".pt"))
    full = final_full_test(model, data)
    os.makedirs(out_dir, exist_ok=True)
    np.savez_compressed(path + ".npz", recall_per_round=recall, final_confusion_quick=conf, deltas=deltas, all_deltas=all_deltas,
                        final_confusion_full=full["confusion"] if full else np.zeros(0))
    if job.get("save_model"):
        torch.save(model.state_dict(), path + "_model.pt")
    json.dump({"job": job, "malicious": MALICIOUS_CLIENTS if pair else [], "history": hist, "pca": pca_log,
               "full_test": {k: v for k, v in full.items() if k != "confusion"} if full else None},
              open(path + ".json", "w"))
    if os.path.exists(os.path.join(out_dir, "ckpt_" + name + ".pt")):
        os.remove(os.path.join(out_dir, "ckpt_" + name + ".pt"))
    return name


PAIRS_ALL = dict(PAIRS)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--split", nargs="+", default=["non_iid", "iid"], choices=["non_iid", "iid"])
    p.add_argument("--pair", nargs="+", default=["none", "A-h", "O-0"])
    p.add_argument("--medium", default=None, help="medium pair as SRC-TGT, e.g. S-5 (added to the pair list)")
    p.add_argument("--defense", nargs="+", default=["none", "pca"], choices=["none", "pca", "pca_sticky"])
    p.add_argument("--seeds", nargs="+", type=int, default=[42])
    p.add_argument("--theta", type=float, default=0.80)
    p.add_argument("--rounds", type=int, default=NUM_ROUNDS)
    p.add_argument("--monitor-class", default="O", help="class row the PCA monitor watches in clean runs")
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--threads", type=int, default=1)
    p.add_argument("--cache", default=os.environ.get("PCA_STUDY_CACHE", "data/pca_study/femnist_hf.pt"))
    p.add_argument("--out", default="results_pca")
    p.add_argument("--save-model", action="store_true")
    a = p.parse_args()
    if a.medium:
        s, t = a.medium.split("-", 1)
        PAIRS_ALL[a.medium] = (s, t)
        if a.medium not in a.pair and a.pair != ["none"]:  # attack runs only
            a.pair.append(a.medium)

    jobs = [dict(split=sp, pair=pr, defense=df, seed=sd, theta=a.theta, rounds=a.rounds, threads=a.threads,
                 cache=a.cache, out_dir=a.out, save_model=a.save_model,
                 monitor_class=LABELS.index(a.monitor_class) if pr == "none" else None)
            for sp in a.split for pr in a.pair for df in a.defense for sd in a.seeds]
    print("Running", len(jobs), "runs,", a.jobs, "in parallel")
    if a.jobs <= 1:
        for j in jobs:
            print("finished", run_job(j))
    else:
        ctx = multiprocessing.get_context("fork")
        with ctx.Pool(a.jobs, maxtasksperchild=1) as pool:
            for name in pool.imap_unordered(run_job, jobs):
                print("finished", name, flush=True)
