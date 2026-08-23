#!/usr/bin/env bash
# scripts/run_crossfit.sh — HC-012: chia du lieu 2 phan cho Stage 1.
#
#   pha "build"        : fit teacher tren PHAN BU cua fold k
#   pha "self-learning": chi sinh nhan gia CHO fold k, bang mo hinh CHUA thay no
#
# Vi sao bat buoc: HC-012 do duoc giao vien nho train rat nhieu — TRAIN 0,5713 so
# voi VAL 0,3750, chenh 23 lan nguong nhieu; rieng nhom VANG (nhom ma nhan gia
# nham toi) chenh +81%. Sinh nhan gia TRONG MAU thi thu duoc chu yeu la KY UC.
#
# DUNG o buoc 2. Khong tu dong chay buoc 3 (huan luyen teacher cuoi, ~11,6 gio)
# — phai xem so luong va chat luong nhan gia truoc.
set -u
cd "$(dirname "$0")/.."
PY=/home/hoangtrung/miniconda3/envs/MTL/bin/python
mkdir -p data_pseudo logs

echo "########## BUOC 1: bon mo hinh fold ##########"
for M in VietAI/vit5-base vinai/bartpho-syllable; do
  for K in 0 1; do
    T=$(basename "$M")_fold$K
    if [ -f "checkpoints/teacher_mt_${T}_key.pt" ]; then
      echo "[bo qua] $T da co"; continue
    fi
    echo "===== $T  $(date +%H:%M) ====="
    $PY scripts/train_teacher_multitask.py --model "$M" --fold $K --n-folds 2 \
        --epochs 8 --patience 3 --bs 2 --accum 8 --bf16 --eval-limit 2000 \
      || { echo "[LOI] $T that bai"; exit 1; }
  done
done

echo "########## BUOC 2: sinh nhan gia NGOAI MAU ##########"
for K in 0 1; do
  echo "===== fold $K  $(date +%H:%M) ====="
  $PY scripts/cross_check.py \
      --ckpt-a checkpoints/teacher_mt_vit5-base_fold${K}_key.pt \
      --ckpt-b checkpoints/teacher_mt_bartpho-syllable_fold${K}_key.pt \
      --fold $K --n-folds 2 \
      --out data_pseudo/train_pseudo_fold${K}.csv \
    || { echo "[LOI] fold $K that bai"; exit 1; }
done

echo "########## GOP hai fold ##########"
$PY - <<'PYEOF'
import pandas as pd, pathlib
fs = sorted(pathlib.Path("data_pseudo").glob("train_pseudo_fold*.csv"))
df = pd.concat([pd.read_csv(f) for f in fs]).sort_index()
o = pathlib.Path("data_pseudo/train_pseudo.csv")
df.to_csv(o, index=False)
print(f"gop {len(fs)} fold -> {len(df)} bai -> {o}")
PYEOF

echo "########## XONG BUOC 1-2 $(date +%H:%M) ##########"
echo "DUNG O DAY. Buoc 3 (huan luyen teacher cuoi, ~11,6 gio) can nguoi dung xem"
echo "so luong va chat luong nhan gia truoc khi quyet."
