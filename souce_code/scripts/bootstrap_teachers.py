#!/usr/bin/env python
"""scripts/bootstrap_teachers.py — paired bootstrap giua HAI GIAO VIEN tren val.

QD-017: nguong nhieu QD-012 (R-L 0,0059 / Key-F1 0,0085) la do lech chuan giua
3 seed cua STUDENT. Dung no de phan xu TEACHER nao thang TEACHER nao la sai hai
tang: (1) hai giao vien la kien truc khac han, khong co ly do gi phuong sai cua
chung bang phuong sai cua student; (2) do la do lech cua MOT he, khong phai cua
HIEU giua hai he. Cong cu dung la paired bootstrap tren cung tap, cung bai.

Bootstrap PHAI GHEP CAP: lay mau lai theo BAI, roi tinh chi so cho ca hai he
tren dung tap bai do. Bootstrap thuong (moi he mot mau) se bo mat tuong quan
giua hai he va thoi phong khoang tin cay.

    python scripts/bootstrap_teachers.py --task key
"""
import argparse, pickle, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fkd_config as F
from transmtl.evaluation import (evaluate_keyphrase_lists, evaluate_summaries,
                                 normalize_phrase)


def dem_tung_bai(pred, gold):
    """Tra ve (khop, so_du_doan, so_that) cho TUNG bai.

    Micro-F1 la ham cua BA TONG nay, nen bootstrap tren ba vector cho ket qua
    GIONG HET viec goi lai evaluate_keyphrase_lists moi lan lap — nhung nhanh
    hon nhieu bac. Goi lai ham do 10.000 lan tren 6.504 bai la 65 trieu phep
    tap hop khong can thiet.
    """
    k = np.empty(len(pred)); dd = np.empty(len(pred)); th = np.empty(len(pred))
    for i, (p_, g_) in enumerate(zip(pred, gold)):
        ps = {normalize_phrase(x) for x in p_ if str(x).strip()}
        gs = {normalize_phrase(x) for x in g_ if str(x).strip()}
        k[i], dd[i], th[i] = len(ps & gs), len(ps), len(gs)
    return k, dd, th


def micro_f1(k, dd, th):
    P = k.sum() / dd.sum() if dd.sum() else 0.0
    R = k.sum() / th.sum() if th.sum() else 0.0
    return 2 * P * R / (P + R) if (P + R) else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=["key", "sum"], default="key")
    ap.add_argument("--a", default="vit5-base")
    ap.add_argument("--b", default="bartpho-syllable")
    ap.add_argument("--n", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    with (Path(F.RESULT_DIR) / "TN-04_du_doan_tung_bai.pkl").open("rb") as f:
        d = pickle.load(f)
    pa = d["du_doan"][f"{args.a}_{args.task}"]
    pb = d["du_doan"][f"{args.b}_{args.task}"]
    gold = d[f"gold_{args.task}"]
    n = len(gold)
    assert len(pa) == len(pb) == n, f"{len(pa)} {len(pb)} {n}"

    if args.task == "sum":
        # ROUGE macro: tinh truoc tung bai roi bootstrap tren vector — nhanh hon
        # rat nhieu va cho ket qua giong het, vi macro la trung binh theo bai.
        va = np.array([evaluate_summaries([p], [g])["ROUGEL"] for p, g in zip(pa, gold)])
        vb = np.array([evaluate_summaries([p], [g])["ROUGEL"] for p, g in zip(pb, gold)])
        qa, qb = va.mean(), vb.mean()
    else:
        ka, da, ta = dem_tung_bai(pa, gold)
        kb, db, tb = dem_tung_bai(pb, gold)
        qa, qb = micro_f1(ka, da, ta), micro_f1(kb, db, tb)
        # Kiem: cach tinh nhanh phai trung khop ham goc
        assert abs(qa - evaluate_keyphrase_lists(pa, gold)["F1-score"]) < 1e-12
        assert abs(qb - evaluate_keyphrase_lists(pb, gold)["F1-score"]) < 1e-12

    print(f"[toan tap] {args.a} {qa:.4f} | {args.b} {qb:.4f} | hieu {qa-qb:+.4f}")
    print(f"[bootstrap] {args.n} lan, GHEP CAP theo bai, n={n}")

    rng = np.random.RandomState(args.seed)
    hieu = np.empty(args.n)
    for t in range(args.n):
        idx = rng.randint(0, n, size=n)
        if args.task == "sum":
            hieu[t] = va[idx].mean() - vb[idx].mean()
        else:
            hieu[t] = (micro_f1(ka[idx], da[idx], ta[idx])
                       - micro_f1(kb[idx], db[idx], tb[idx]))

    lo, hi = np.percentile(hieu, [2.5, 97.5])
    # p hai phia: ty le lan bootstrap doi dau so voi hieu quan sat duoc
    p = 2 * min((hieu <= 0).mean(), (hieu >= 0).mean())
    print(f"\n{'='*66}")
    print(f"  {args.a} - {args.b}  ({args.task})")
    print(f"    hieu quan sat : {qa-qb:+.4f}")
    print(f"    KTC 95%       : [{lo:+.4f}, {hi:+.4f}]")
    print(f"    p (hai phia)  : {p:.4f}")
    if lo > 0 or hi < 0:
        print(f"    -> KHAC BIET THAT SU (KTC khong chua 0)")
    else:
        print(f"    -> HOA (KTC chua 0). Khong duoc noi ben nao hon ben nao.")
    print("=" * 66)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
