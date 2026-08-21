#!/usr/bin/env python
"""scripts/bootstrap_compare.py — TN-10: paired bootstrap giua hai cau hinh.

Thi hanh YC-08 (feature-KD phai hon logit-KD) va YC-09 (cau hinh day du phai
hon doi chung hoan vi), va cung dung cho GT-1 / GT-3.

Paired bootstrap chu khong phai bootstrap thuong: hai mo hinh duoc do tren
CUNG tap test, nen phai lay mau CUNG chi so bai o ca hai ben. Bo qua diem nay
se lam khoang tin cay rong ra mot cach gia tao.

Key-F1 duoc tinh lai theo kieu MICRO tren tung lan lay mau (cong don match /
pred / gold roi moi chia), dung y het transmtl/evaluation.py — neu tinh trung
binh F1 theo bai thi ra mot dai luong khac han (B4 muc 1.1).

    # buoc 1: sinh du doan tung mau cho ca hai cau hinh
    python main.py --mode test --tag full_s42 --dump-preds results/preds_full.pkl
    python main.py --mode test --tag bl5_s42  --dump-preds results/preds_bl5.pkl

    # buoc 2: so
    python scripts/bootstrap_compare.py results/preds_full.pkl results/preds_bl5.pkl \\
           --name-a "day du" --name-b "BL-5 khong hoa giai"
"""
import argparse
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def _norm_set(xs):
    return {str(x).replace("_", " ").lower().strip() for x in xs if str(x).strip()}


def load(path):
    with open(path, "rb") as f:
        d = pickle.load(f)
    rec = d["records"]
    match = np.zeros(len(rec)); npred = np.zeros(len(rec)); ngold = np.zeros(len(rec))
    rl = np.zeros(len(rec)); r1 = np.zeros(len(rec)); r2 = np.zeros(len(rec))
    for i, r in enumerate(rec):
        p, g = _norm_set(r["pred_kws"]), _norm_set(r["gold_kws"])
        match[i], npred[i], ngold[i] = len(p & g), len(p), len(g)
        r1[i], r2[i], rl[i] = r.get("r1", 0.0), r.get("r2", 0.0), r.get("rl", 0.0)
    return {"match": match, "npred": npred, "ngold": ngold,
            "r1": r1, "r2": r2, "rl": rl, "n": len(rec), "model": d.get("model")}


def micro_f1(m, p, g, idx):
    M, P, G = m[idx].sum(), p[idx].sum(), g[idx].sum()
    prec = M / P if P > 0 else 0.0
    rec = M / G if G > 0 else 0.0
    return 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0


def metrics(d, idx):
    f1 = micro_f1(d["match"], d["npred"], d["ngold"], idx)
    rl = float(d["rl"][idx].mean())
    return {"Key-F1": f1, "ROUGE-L": rl,
            "ROUGE-1": float(d["r1"][idx].mean()),
            "ROUGE-2": float(d["r2"][idx].mean()),
            "Combined": (rl + f1) / 2.0}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pred_a"); ap.add_argument("pred_b")
    ap.add_argument("--name-a", default="A"); ap.add_argument("--name-b", default="B")
    ap.add_argument("--n-boot", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    A, B = load(args.pred_a), load(args.pred_b)
    if A["n"] != B["n"]:
        print(f"LOI: hai file khac so mau ({A['n']} vs {B['n']}). "
              f"Paired bootstrap doi hoi CUNG tap test.")
        return 1
    n = A["n"]
    full = np.arange(n)
    ma, mb = metrics(A, full), metrics(B, full)

    rng = np.random.RandomState(args.seed)
    keys = ["Key-F1", "ROUGE-L", "Combined", "ROUGE-1", "ROUGE-2"]
    diffs = {k: np.zeros(args.n_boot) for k in keys}
    for b in range(args.n_boot):
        idx = rng.randint(0, n, n)          # CUNG chi so cho ca hai (paired)
        da, db = metrics(A, idx), metrics(B, idx)
        for k in keys:
            diffs[k][b] = da[k] - db[k]

    print(f"\n{'='*74}")
    print(f"PAIRED BOOTSTRAP — {args.n_boot} lan | {n} mau | seed {args.seed}")
    print(f"  A = {args.name_a}")
    print(f"  B = {args.name_b}")
    print('='*74)
    print(f"{'Chi so':<11}{'A':>9}{'B':>9}{'Delta':>10}{'CI 95%':>22}{'p':>8}  ")
    print('-'*74)
    for k in keys:
        d = diffs[k]
        lo, hi = np.percentile(d, [2.5, 97.5])
        obs = ma[k] - mb[k]
        # p hai phia: ty le lan lay mau co dau nguoc voi hieu quan sat duoc
        p = 2 * min((d <= 0).mean(), (d >= 0).mean()) if obs != 0 else 1.0
        p = min(p, 1.0)
        star = "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else "ns"
        print(f"{k:<11}{ma[k]:>9.4f}{mb[k]:>9.4f}{obs:>+10.4f}"
              f"{f'[{lo:+.4f}, {hi:+.4f}]':>22}{p:>8.3f} {star}")
    print('-'*74)
    print("  *** p<0,001   ** p<0,01   * p<0,05   ns = khong co y nghia thong ke")
    print("\nLUU Y: Key-F1 tinh MICRO (gop toan tap), ROUGE-L tinh MACRO (trung binh")
    print("theo bai) — dung y het duong danh gia chinh. Xem B4 muc 1.1.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
