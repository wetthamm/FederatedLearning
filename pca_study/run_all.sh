#!/usr/bin/env bash
# Full PCA study. Run from the repository root. Finished runs are skipped, so the script
# can simply be restarted after an interruption.
# Threshold 0.90: above the highest silhouette in the seed-7 clean calibration runs (0.873).
# Defenses: none, pca (flagged clients excluded that round), pca_sticky (excluded for good).
set -e
cd "$(dirname "$0")"
C="--cache ../data/pca_study/femnist_hf.pt --out ../results_pca --theta 0.90 --medium D-0 --save-model --jobs 4 --threads 1"
# 0. clean calibration runs (seed 7) and clean baselines (seed 42)
python3 pca_study.py --split iid non_iid --pair none --defense none --seeds 42 7 $C
# 1. all attacks, seed 42
python3 pca_study.py --split iid non_iid --pair A-h O-0 backdoor --defense none pca --seeds 42 $C
python3 pca_study.py --split iid non_iid --pair A-h O-0 backdoor --defense pca_sticky --seeds 42 $C
# 2. repetitions: seeds 43 and 44, including their clean baselines
python3 pca_study.py --split iid non_iid --pair none --defense none --seeds 43 44 $C
python3 pca_study.py --split iid non_iid --pair A-h O-0 backdoor --defense none pca --seeds 43 44 $C
python3 pca_study.py --split iid non_iid --pair A-h O-0 backdoor --defense pca_sticky --seeds 43 44 $C
