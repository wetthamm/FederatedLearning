"""
FEMNIST data pipeline for the PCA-defense study.

It matches the backdoor experiment (BDS_Proj_Jh_Cha.ipynb) exactly:

* data: Hugging Face ``flwrlabs/femnist`` (814,277 images, 3,597 writers, 62 classes);
* writer-based split: ``random.seed(42)``, the writers are shuffled, each writer's images
  are shuffled and split 80% train / 20% test, and writer i goes to client i % 10;
* non-IID clients: 1,000 random images from each writer-based client, plus 5,000 random
  test images. Both come from one ``torch.Generator`` seeded with 42, in that order;
* IID clients: all writer-based training images pooled in client order, one
  ``torch.randperm`` (seed 42), 1,000 consecutive images per client;
* transform: ``ToTensor()`` then ``Normalize((0.5,), (0.5,))``.

The only difference is speed. The images used are decoded once and cached as tensors
(``prepare()``), instead of being decoded from the Hugging Face dataset on every access.
The values are identical, and so are the shuffling and batching (``TensorDataset`` with the
same length and loader settings).

The full 20% test split (164,296 images) is also cached, for a final evaluation that is
more precise than the 5,000-image subset.
"""
import os
import random
from collections import defaultdict

import numpy as np
import torch
from torchvision import transforms

NUM_CLIENTS = 10
SAMPLES_PER_CLIENT = 1000
TEST_SAMPLES = 5000
SEED = 42
CACHE = os.environ.get("PCA_STUDY_CACHE", "data/pca_study/femnist_hf.pt")

TRANSFORM = transforms.Compose([transforms.ToTensor(), transforms.Normalize((0.5,), (0.5,))])
LABELS = [str(i) for i in range(10)] + [chr(65 + i) for i in range(26)] + [chr(97 + i) for i in range(26)]


def writer_split(writer_ids, seed=SEED, num_clients=NUM_CLIENTS):
    """The notebook's cell 3: writer-based clients and a per-writer 80/20 test split."""
    random.seed(seed)
    writer_indices = defaultdict(list)
    for idx, writer_id in enumerate(writer_ids):
        writer_indices[writer_id].append(idx)
    writers = list(writer_indices.keys())
    random.shuffle(writers)

    client_train = {i: [] for i in range(num_clients)}
    test = []
    for writer_idx, writer_id in enumerate(writers):
        indices = writer_indices[writer_id].copy()
        random.shuffle(indices)
        if len(indices) < 2:
            train_part, test_part = indices, []
        else:
            split_point = int(len(indices) * 0.8)
            split_point = max(1, min(split_point, len(indices) - 1))
            train_part, test_part = indices[:split_point], indices[split_point:]
        client_train[writer_idx % num_clients].extend(train_part)
        test.extend(test_part)
    return client_train, test, len(writers)


def quick_subsets(client_train, test):
    """The notebook's cell 9 (non-IID subsets + 5,000 test) and cells 65-66 (IID)."""
    generator = torch.Generator().manual_seed(SEED)
    non_iid = {}
    for cid in range(NUM_CLIENTS):
        n = len(client_train[cid])
        sel = torch.randperm(n, generator=generator)[:min(SAMPLES_PER_CLIENT, n)].tolist()
        non_iid[cid] = [client_train[cid][i] for i in sel]
    tsel = torch.randperm(len(test), generator=generator)[:min(TEST_SAMPLES, len(test))].tolist()
    test_quick = [test[i] for i in tsel]

    pool = [i for cid in range(NUM_CLIENTS) for i in client_train[cid]]  # ConcatDataset order
    iid_generator = torch.Generator().manual_seed(SEED)
    perm = torch.randperm(len(pool), generator=iid_generator).tolist()
    iid = {cid: [pool[j] for j in perm[cid * SAMPLES_PER_CLIENT:(cid + 1) * SAMPLES_PER_CLIENT]]
           for cid in range(NUM_CLIENTS)}
    return non_iid, iid, test_quick


def _decode(train, indices, batch=4096):
    X = torch.empty((len(indices), 1, 28, 28), dtype=torch.float32)
    Y = torch.empty(len(indices), dtype=torch.int64)
    for s in range(0, len(indices), batch):
        rows = train[indices[s:s + batch]]
        for j, (img, lab) in enumerate(zip(rows["image"], rows["character"])):
            X[s + j] = TRANSFORM(img.convert("L"))
            Y[s + j] = lab
    return X, Y


def prepare(cache=CACHE, full_test=True):
    """Download (if needed), split, decode and cache. Returns the cached dict."""
    if os.path.exists(cache):
        return torch.load(cache)
    from datasets import load_dataset
    train = load_dataset("flwrlabs/femnist")["train"]
    assert train.features["character"].names == LABELS, "class order differs from the expected 0-9, A-Z, a-z"
    client_train, test, n_writers = writer_split(train["writer_id"])
    non_iid, iid, test_quick = quick_subsets(client_train, test)

    data = {"meta": {"images": len(train), "writers": n_writers,
                     "train_pool": sum(len(v) for v in client_train.values()), "test_pool": len(test),
                     "client_pool_sizes": [len(client_train[c]) for c in range(NUM_CLIENTS)]}}
    for name, split in (("non_iid", non_iid), ("iid", iid)):
        data[name] = [_decode(train, split[c]) for c in range(NUM_CLIENTS)]
        data[name + "_index"] = [split[c] for c in range(NUM_CLIENTS)]
    data["test_quick"] = _decode(train, test_quick)
    data["test_quick_index"] = test_quick
    if full_test:
        data["test_full"] = _decode(train, test)
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    torch.save(data, cache)
    return data


if __name__ == "__main__":
    d = prepare()
    print(d["meta"])
    for name in ("non_iid", "iid"):
        print(name, [len(y) for _, y in d[name]])
    print("test_quick", len(d["test_quick"][1]), "test_full", len(d["test_full"][1]) if "test_full" in d else "-")
