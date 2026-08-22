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

GV_BIOES = 0.3566          # XLM-R large + CRF, val (TN-03)
XLMR_PR  = (0.5264, 0.2696)   # P, R day du cua no
HS_F1    = 0.4398          # hoc sinh TransMTL, trung binh 3 seed tren VAL (TN-02)
HS_PR    = (0.6162, 0.3419)   # P, R day du, trung binh 3 seed val
TRAN_VAL = 0.573           # ty le cum vang CO SAN tren val (TN-00b)
NHIEU    = 0.0085          # nguong nhieu Key-F1 (QD-012), doc kem QD-017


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
    print(in_bang_tu_khoa(kq, f"val ({len(ds) if not args.limit else min(args.limit, len(ds))} bai)"))
    print("=" * 70)
    p = kq["present"]["F1-score"]
    # ===================================================================
    # LOI-006: ban dau doan nay so present-F1 (CHI tren nhan vang co san)
    # voi 0,3566 cua XLM-R (tren TOAN BO nhan vang) roi ket luan "sinh gioi
    # hon gan nhan ngay ca khi can tran". SAI — do la so mot so DA can tran
    # voi mot so CHUA can tran, dung loi ma B6 v2 §6.5 duoc viet ra de chan.
    #
    # Phep can dung: bo GAN NHAN chi xuat duoc cum co san, nen moi khop cua no
    # deu nam trong nhom co san. Gioi han vao nhom do thi P giu nguyen, R chia
    # cho tran. Quy doi nhu duoi.
    # ===================================================================
    def can_tran(P, R):
        r = R / TRAN_VAL
        return 2 * P * r / (P + r) if (P + r) else 0.0

    xlmr_p = can_tran(*XLMR_PR)
    hs_p = can_tran(*HS_PR)
    print(f"\nPHEP SO DA CAN TRAN — chi tren nhan vang CO SAN (tran val {TRAN_VAL:.3f})")
    print(f"  {'he':<30}{'F1 day du':>11}{'F1 CO SAN':>11}{'F1 VANG':>10}")
    print("  " + "-" * 62)
    print(f"  {'Hoc sinh TransMTL (3 seed)':<30}{HS_F1:>11.4f}{hs_p:>11.4f}{0.0:>10.4f}")
    print(f"  {'XLM-R large + CRF':<30}{GV_BIOES:>11.4f}{xlmr_p:>11.4f}{0.0:>10.4f}")
    print(f"  {'mo hinh nay (SINH)':<30}{kq['micro']['F1-score']:>11.4f}{p:>11.4f}"
          f"{kq['absent']['F1-score']:>10.4f}")

    d_day_du = kq["micro"]["F1-score"] - GV_BIOES
    d_co_san = p - xlmr_p
    print(f"\n  Chi so DAY DU vs XLM-R : {d_day_du:+.4f}"
          f"  ({'HOA — trong dai nhieu' if abs(d_day_du) < NHIEU else 'ngoai dai nhieu'} {NHIEU:.4f})")
    print(f"  Nhom CO SAN  vs XLM-R : {d_co_san:+.4f}"
          f"  ({'HOA' if abs(d_co_san) < NHIEU else 'THAT SU KHAC'})")
    if d_co_san < -NHIEU:
        print(f"\n  -> O CUNG MOT TRAN, GAN NHAN THANG SINH ({-d_co_san:.4f}).")
        print(f"     Loi the duy nhat cua sinh la nhom VANG ({kq['absent']['F1-score']:.4f}),")
        print(f"     phan ma bo gan nhan khong bao gio cham toi. Hai chieu triet tieu nhau")
        print(f"     nen chi so day du ra bang nhau.")
        print(f"     -> KHONG co can cu de doi kien truc student sang sinh.")
    elif d_co_san > NHIEU:
        print(f"\n  -> SINH THANG NGAY CA KHI CAN TRAN (+{d_co_san:.4f}).")
        print(f"     Can cu de xet doi kien truc student. Chi phi ~21 gio GPU.")
    else:
        print(f"\n  -> Hai kien truc HOA o cung mot tran.")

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
