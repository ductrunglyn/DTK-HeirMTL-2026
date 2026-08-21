#!/bin/bash
# TN-03 — CONG G1 (YC-12). Nguong phan xu chot TRUOC khi chay (QD-014, do tren val):
#   Key-F1 hoc sinh (val, TB 3 seed) = 0.4397
#   ROUGE-L hoc sinh (val, TB 3 seed) = 0.3059
set -u
cd "$(dirname "$0")/.."
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate MTL
echo "===== GIAO VIEN TU KHOA (PhoBERT) — $(date '+%F %T') ====="
python scripts/train_teacher_key.py --epochs 3 --student-f1 0.4397 > logs/tn03_key.log 2>&1
echo "teacher key rc=$? — $(date '+%F %T')"
tail -12 logs/tn03_key.log
echo "===== GIAO VIEN TOM TAT (ViT5) — $(date '+%F %T') ====="
python scripts/train_teacher_sum.py --epochs 2 --student-rl 0.3059 > logs/tn03_sum.log 2>&1
echo "teacher sum rc=$? — $(date '+%F %T')"
tail -12 logs/tn03_sum.log
echo "===== TN-03 XONG — $(date '+%F %T') ====="
