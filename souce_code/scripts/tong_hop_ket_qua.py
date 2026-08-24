#!/usr/bin/env python
"""Tong hop ket qua 1-5: hoc sinh vs giao vien, ca hai nhanh, tren val va test,
voi cac thuoc do nhan vang khac nhau (LOI-012).

Moi con so deu chay qua CUNG mot ham do (evaluate_keyphrase_full / evaluate_summaries).
"""
import pickle, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
import fkd_config as F
from transmtl.preprocessing import parse_keywords_field as pk
from transmtl.evaluation import (evaluate_keyphrase_full, evaluate_summaries,
                                 normalize_phrase as npz)

CSV = {"val": F.VAL_CSV, "test": F.TEST_CSV}
SEEDS = (42, 43, 44)


def nap_hoc_sinh(split, sua=False):
    """Tra ve (preds_theo_seed, gold_bioes, src). gold_bioes lay tu seed dau."""
    hau = "_SUA" if sua else ""
    ten = {"val": "_VAL", "test": ""}[split] if not sua else f"_{split}_SUA"
    preds = {}
    gold_bioes = src = None
    for s in SEEDS:
        p = Path(F.RESULT_DIR) / f"preds_base_s{s}{ten}.pkl"
        if not p.exists():
            print(f"  [thieu] {p.name}"); continue
        r = pickle.load(p.open("rb"))["records"]
        preds[s] = [b["pred_kws"] for b in r]
        if gold_bioes is None:
            gold_bioes = [b["gold_kws"] for b in r]
            src = [b["src"] for b in r]
    return preds, gold_bioes, src


def nap_giao_vien(split):
    p = Path(F.RESULT_DIR) / (f"TN-04_du_doan_tung_bai_{split}.pkl" if split == "test"
                              else "TN-04_du_doan_tung_bai.pkl")
    if not p.exists():
        print(f"  [thieu] {p.name}"); return None
    return pickle.load(p.open("rb"))


def vang_day_du(split):
    df = pd.read_csv(CSV[split])
    return [list(pk(v)) for v in df["cleaned_keywords"]], [str(x) for x in df["content"]]


def do(pred, gold, src, nhan):
    kq = evaluate_keyphrase_full(pred, gold, src)
    m = kq["micro"]
    ng = sum(len({npz(x) for x in g}) for g in gold)
    print(f"    {nhan:<34} F1 {m['F1-score']:.4f}  (P {m['Precision']:.4f} "
          f"R {m['Recall']:.4f})  | vang {ng}")
    return kq


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phan", default="all")
    a = ap.parse_args()

    for split in ("val", "test"):
        gd, contents = vang_day_du(split)
        hs, gold_bioes, src_hs = nap_hoc_sinh(split)
        gv = nap_giao_vien(split)
        if not hs:
            continue
        print(f"\n{'='*78}\nTAP {split.upper()} — {len(gd)} bai, "
              f"{sum(len({npz(x) for x in g}) for g in gd)} cum vang day du")
        print(f"{'='*78}")

        # kiem thang hang giua hai nguon du doan
        if gv is not None:
            s1 = npz(src_hs[0])[:60]; s2 = npz(gv["src_key"][0])[:60]
            print(f"  [thang hang] hoc sinh vs giao vien bai 0: {'KHOP' if s1 == s2 else 'LECH — CAN XEM LAI'}")

        print(f"\n  --- nhan vang DAY DU ({split}) ---")
        for s, p in hs.items():
            do(p, gd, contents, f"hoc sinh seed {s}")
        if gv is not None:
            for ten in ("vit5-base", "bartpho-syllable"):
                k = f"{ten}_key"
                if k in gv["du_doan"]:
                    do(gv["du_doan"][k], gd, contents, f"giao vien {ten}")

        print(f"\n  --- nhan vang BIOES GIAI MA NGUOC (bi LOI-012) ---")
        for s, p in hs.items():
            do(p, gold_bioes, contents, f"hoc sinh seed {s}")
        if gv is not None:
            for ten in ("vit5-base", "bartpho-syllable"):
                k = f"{ten}_key"
                if k in gv["du_doan"]:
                    do(gv["du_doan"][k], gold_bioes, contents, f"giao vien {ten}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
