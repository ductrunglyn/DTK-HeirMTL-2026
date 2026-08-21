#!/bin/bash
# Cham diem lai 3 checkpoint TN-02 de lay chi so n-gram moi (QD-013).
# KHONG huan luyen lai gi — cung checkpoint, cung test.csv, chi them chi so.
# ROUGE/Key-F1 phai ra DUNG BANG lan truoc; lech la co loi.
set -u
cd "$(dirname "$0")/.."
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate MTL
for S in 42 43 44; do
  echo "===== RETEST SEED $S — $(date '+%F %T') ====="
  python main.py --mode test --tag base_s$S --dump-preds results/preds_base_s$S.pkl \
      > logs/retest_s$S.log 2>&1
  echo "retest seed $S rc=$? — $(date '+%F %T')"
done
echo "===== RETEST XONG — $(date '+%F %T') ====="
