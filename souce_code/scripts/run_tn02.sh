#!/bin/bash
# TN-02 — BL-1 baseline x3 seed. Chay tuan tu, moi seed train roi test ngay.
# Log rieng tung seed de neu seed sau hong thi seed truoc van con nguyen.
set -u
cd "$(dirname "$0")/.."
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate MTL
for S in 42 43 44; do
  echo "===== SEED $S — TRAIN — $(date '+%F %T') ====="
  python main.py --mode train --tag base_s$S --seed $S > logs/tn02_train_s$S.log 2>&1
  rc=$?
  echo "train seed $S ket thuc rc=$rc — $(date '+%F %T')"
  if [ $rc -ne 0 ]; then echo "!!! SEED $S TRAIN HONG, bo qua test, sang seed sau"; continue; fi
  echo "===== SEED $S — TEST — $(date '+%F %T') ====="
  python main.py --mode test --tag base_s$S --dump-preds results/preds_base_s$S.pkl > logs/tn02_test_s$S.log 2>&1
  echo "test seed $S ket thuc rc=$? — $(date '+%F %T')"
done
echo "===== TN-02 XONG — $(date '+%F %T') ====="
