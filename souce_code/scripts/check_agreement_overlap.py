#!/usr/bin/env python
"""scripts/check_agreement_overlap.py — PHEP KIEM RE CHAY TRUOC TN-08.

B6 muc 8.1 canh bao hai thai cuc, ca hai deu bac bo GT-3 ma khong ton mot suat
huan luyen nao:

  - Hai ban do do noi bat gan nhu KHONG giao nhau
        -> A(i) phang, lambda_A vo nghia, cong dong thuan khong lam gi ca.
  - Hai ban do tuong quan QUA CAO
        -> phep min khong loc duoc gi, "dong thuan" chi la lap lai mot ban do.

Vung lanh manh nam o giua. Script nay do va bao ngay, chay trong vai giay tren
cache da co.

    python scripts/check_agreement_overlap.py --split train --n 2000
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import fkd_config as F
from fkd.agreement import overlap_stats
from fkd.cache import FeatureCache


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="train")
    ap.add_argument("--n", type=int, default=2000, help="so bai lay mau")
    ap.add_argument("--top-k", type=int, default=10)
    args = ap.parse_args()

    ck = FeatureCache(F.CACHE_DIR, args.split, "key")
    cs = FeatureCache(F.CACHE_DIR, args.split, "sum")
    ids = [a for a in ck.id2row if a in cs.id2row][: args.n]
    if not ids:
        print("Khong co bai nao co ca hai giao vien trong cache.")
        return 1

    pear, jac, flat = [], [], []
    for aid in ids:
        _, sk = ck.get(aid)
        _, ss = cs.get(aid)
        m = min(len(sk), len(ss))
        if m < 5:
            continue
        st = overlap_stats(sk[:m], ss[:m], top_k=args.top_k)
        if not np.isnan(st["pearson"]):
            pear.append(st["pearson"])
        jac.append(st["jaccard_topk"])
        flat.append(st["flatness"])

    print(f"\n{'='*62}\nDo chong lan hai ban do do noi bat — {len(jac)} bai\n{'='*62}")
    print(f"  Tuong quan Pearson    : {np.mean(pear):+.3f}  (do lech {np.std(pear):.3f})")
    print(f"  Jaccard top-{args.top_k:<2d}        : {np.mean(jac):.3f}")
    print(f"  Do go ghe cua A(i)    : {np.mean(flat):.3f}  (gan 0 = ban do phang)")

    print("\nDIEN GIAI (B6 muc 8.1):")
    p, j, f = np.mean(pear), np.mean(jac), np.mean(flat)
    if f < 0.05:
        print("  ⚠  A(i) gan nhu PHANG -> lambda_A se khong co tac dung.")
        print("     GT-3 bi bac bo truoc khi chay. Xem lai QD-008 phuong an B.")
    elif p > 0.85 or j > 0.80:
        print("  ⚠  Hai ban do TRUNG NHAU qua nhieu -> phep min khong loc duoc gi.")
        print("     'Dong thuan' chi la lap lai mot ban do; dong gop se khong tach bach.")
    elif p < 0.05 and j < 0.15:
        print("  ⚠  Hai ban do gan nhu DOC LAP -> phan giao rat thua.")
        print("     Kiem tra lai HC-002 (43,3% tu khoa co trong tom tat) truoc khi chay TN-08.")
    else:
        print("  ✓  Nam trong vung lanh manh: hai goc nhin co giao nhau nhung khong trung nhau.")
        print("     Du dieu kien de chay TN-08.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
