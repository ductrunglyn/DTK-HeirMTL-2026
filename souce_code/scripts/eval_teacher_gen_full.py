#!/usr/bin/env python
"""scripts/eval_teacher_gen_full.py — danh gia lai MOT checkpoint sinh tu khoa
bang bo so lieu DAY DU (micro/macro/present/absent).

Vi sao can: TN-03c duoc phong TRUOC khi evaluate_keyphrase_full() ton tai, nen
log cua no khong co present-F1 — dung con so ma luat quyet dinh ghi truoc o
TN-03c can den:

    present-F1 > 0,3566  -> sinh gioi hon gan nhan NGAY CA KHI CAN TRAN
    chi micro-F1 cao     -> cai thang chi la TRAN

present-F1 la phep so DA CAN TRAN: no chi tinh tren nhung cum CO SAN trong bai
duoi dang day tu lien tiep — dung tap ma mot bo gan nhan BIOES cung voi toi
duoc (TN-00c). So micro-F1 cua bo sinh (tran 100%) voi micro-F1 cua bo gan nhan
(tran 57,5%) la so hai TRAN, khong phai so hai NANG LUC.

Chon tren val. KHONG cham test (QD-016).

    python scripts/eval_teacher_gen_full.py --ckpt checkpoints/teacher_key_gen.pt
"""
import argparse, json, sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fkd_config as F
from transmtl.evaluation import evaluate_keyphrase_full, in_bang_tu_khoa

sys.path.insert(0, str(Path(__file__).resolve().parent))
from train_teacher_seq2seq import DS, danh_gia

GV_BIOES = 0.3566     # giao vien gan nhan tot nhat (TN-03, XLM-R large + CRF)
HOC_SINH = 0.4397     # hoc sinh TransMTL (TN-02)
TRAN_BIOES = 0.575    # TN-00c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--model", default=None, help="mac dinh doc tu checkpoint")
    ap.add_argument("--split", choices=["val"], default="val",
                    help="chi val — QD-016 cam cham test o buoc chon")
    ap.add_argument("--max-in", type=int, default=1024)
    ap.add_argument("--max-out", type=int, default=64)
    ap.add_argument("--beams", type=int, default=4)
    ap.add_argument("--bs", type=int, default=16)
    ap.add_argument("--limit", type=int, default=2000)
    args = ap.parse_args()

    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    ck = torch.load(args.ckpt, map_location="cpu")
    ten = args.model or ck.get("model_name", "vinai/bartpho-syllable")
    print(f"[ckpt] {args.ckpt} | epoch {ck.get('epoch','?')} | "
          f"best luc luu {ck.get('best', float('nan')):.4f} | model {ten}")

    tok = AutoTokenizer.from_pretrained(ten)
    model = AutoModelForSeq2SeqLM.from_pretrained(ten)
    model.load_state_dict(ck["model"] if "model" in ck else ck)
    model.to(dev)

    ds = DS(F.VAL_CSV, "key")
    chinh, kq, ra = danh_gia(model, tok, ds, "key", dev, args.bs,
                             args.max_in, args.max_out, args.beams, args.limit)

    print("\n" + "=" * 70)
    print(in_bang_tu_khoa(kq, f"val ({min(args.limit, len(ds))} bai)"))
    print("=" * 70)
    p = kq["present"]["F1-score"]
    print(f"\nLUAT QUYET DINH ghi truoc (TN-03c):")
    print(f"  present-F1 (da can tran) : {p:.4f}")
    print(f"  gan nhan BIOES tot nhat  : {GV_BIOES:.4f}   ({p-GV_BIOES:+.4f})")
    print(f"  micro-F1 (tran 100%)     : {kq['micro']['F1-score']:.4f}")
    print(f"  hoc sinh TransMTL        : {HOC_SINH:.4f}")
    if p > GV_BIOES:
        print(f"\n  -> SINH GIOI HON gan nhan NGAY CA KHI CAN TRAN (+{p-GV_BIOES:.4f}).")
        print(f"     Can cu manh de xet doi kien truc student. Chi phi ~21 gio GPU.")
    elif kq["micro"]["F1-score"] > GV_BIOES:
        print(f"\n  -> Cai thang chi la TRAN, khong phai nang luc.")
        print(f"     present-F1 {p:.4f} <= {GV_BIOES:.4f}. Doi kien truc la danh doi thuan.")
    else:
        print(f"\n  -> Sinh khong mua duoc gi. Student GIU BIOES.")
    print(f"\n  Ghi chu: nhom VANG F1 {kq['absent']['F1-score']:.4f} — day la phan ma bo")
    print(f"  gan nhan BIOES KHONG BAO GIO cham toi duoc (42,5% nhan vang, TN-00c).")

    o = Path(F.RESULT_DIR) / f"{Path(args.ckpt).stem}_full_val.json"
    o.parent.mkdir(parents=True, exist_ok=True)
    o.write_text(json.dumps({"kq": kq, "ckpt": args.ckpt, "args": vars(args)},
                            ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    print(f"\n  -> {o}")
    # Luu vai vi du de doc bang mat
    ex = Path(F.RESULT_DIR) / f"{Path(args.ckpt).stem}_vi_du.txt"
    with ex.open("w", encoding="utf-8") as f:
        for i in range(min(30, len(ra))):
            f.write(f"--- bai {i}\n  SINH : {ra[i]}\n  VANG : {', '.join(ds.gold[i])}\n\n")
    print(f"  -> {ex}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
