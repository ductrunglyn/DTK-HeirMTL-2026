#!/bin/bash
# QD-014: lay so VAL cua hoc sinh de lam nguong phan xu cong G1 o TN-03.
# KHONG cham test. Ghi ra <ckpt>_val_results.txt, khong de file test.
set -u
cd "$(dirname "$0")/.."
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate MTL
for S in 42 43 44; do
  echo "===== VAL SEED $S — $(date '+%F %T') ====="
  python main.py --mode test --tag base_s$S --split val > logs/val_s$S.log 2>&1
  echo "val seed $S rc=$? — $(date '+%F %T')"
done
echo "===== VAL XONG — $(date '+%F %T') ====="
