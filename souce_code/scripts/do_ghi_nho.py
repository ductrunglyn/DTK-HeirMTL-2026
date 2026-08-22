#!/usr/bin/env python
"""scripts/do_ghi_nho.py — HC-012: giao vien nho tap TRAIN den muc nao?

Cau hoi quyet dinh: co can cross-fitting cho buoc sinh nhan gia khong?

  chenh lech TRAIN - VAL trong nguong nhieu (0,0085) -> nho it, ro ri khong
      dang ke, sinh nhan gia trong mau chap nhan duoc
  chenh lech LON -> mo hinh doc lai chinh tin hieu huan luyen cua no khi sinh
      tren train; moi nhan gia deu nhiem, phai lam cross-fitting (2x, ~14 gio)

Do tren CUNG SO BAI o ca hai tap de chenh lech khong den tu co mau. Khong cham
TEST — day la chan doan, khong phai bao cao ket qua.

    python scripts/do_ghi_nho.py --ckpt checkpoints/teacher_mt_vit5-base_key.pt
"""
import argparse, json, sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fkd_config as F
from transmtl.evaluation import in_bang_tu_khoa
from train_teacher_multitask import MultiDS, danh_gia

NHIEU = {"key": 0.0085, "sum": 0.0059}      # QD-012, doc kem QD-017


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--task", choices=["key", "sum"], default="key")
    ap.add_argument("--n", type=int, default=2000, help="so bai MOI tap")
    ap.add_argument("--max-in", type=int, default=1024)
    ap.add_argument("--max-out", type=int, default=0)
    ap.add_argument("--beams", type=int, default=4)
    ap.add_argument("--bs", type=int, default=16)
    args = ap.parse_args()
    if not args.max_out:
        args.max_out = 160 if args.task == "sum" else 64

    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    ck = torch.load(args.ckpt, map_location="cpu")
    ten = ck["model_name"]
    tok = AutoTokenizer.from_pretrained(ten)
    model = AutoModelForSeq2SeqLM.from_pretrained(ten)
    model.load_state_dict(ck["model"]); model.to(dev)
    print(f"[ckpt] {args.ckpt} | {ten} | epoch {ck.get('epoch','?')} | "
          f"best luc luu {ck.get('best', float('nan')):.4f} | task {args.task}")

    ra = {}
    for ten_tap, csv in (("TRAIN", F.TRAIN_CSV), ("VAL", F.VAL_CSV)):
        ds = MultiDS(csv, limit=args.n, chi_task=args.task)
        chinh, kq = danh_gia(model, tok, ds, args.task, dev, args.bs,
                             args.max_in, args.max_out, args.beams, args.n)
        ra[ten_tap] = {"chinh": chinh, "kq": kq, "n": len(ds.goc[args.task])}
        print(f"\n=== {ten_tap} ({len(ds.goc[args.task])} bai) ===")
        if args.task == "key":
            print(in_bang_tu_khoa(kq))
        else:
            print(f"  ROUGE-L {kq['ROUGEL']:.4f} | ROUGE-2 {kq['ROUGE2']:.4f}")

    d = ra["TRAIN"]["chinh"] - ra["VAL"]["chinh"]
    nh = NHIEU[args.task]
    print("\n" + "=" * 68)
    print(f"HC-012 — do ghi nho ({args.task})")
    print(f"  TRAIN {ra['TRAIN']['chinh']:.4f} | VAL {ra['VAL']['chinh']:.4f} | "
          f"chenh {d:+.4f}  (nguong nhieu {nh:.4f})")
    if abs(d) < nh:
        print(f"\n  -> NHO IT. Chenh lech nam trong dai nhieu.")
        print(f"     Sinh nhan gia TREN TRAIN chap nhan duoc; cross-fitting la")
        print(f"     thu tuc hinh thuc. Tiet kiem ~14 gio GPU.")
    elif d > 0:
        print(f"\n  -> NHO NHIEU ({d:+.4f} = {d/nh:.1f} lan nguong nhieu).")
        print(f"     Mo hinh doc lai chinh tin hieu huan luyen cua no khi sinh")
        print(f"     tren train. Moi nhan gia deu nhiem -> PHAI cross-fitting.")
    else:
        print(f"\n  -> BAT NGO: train THAP hon val ({d:+.4f}). Kiem lai duong ong")
        print(f"     truoc khi ket luan gi — day khong phai hanh vi binh thuong.")
    print("=" * 68)

    o = Path(F.RESULT_DIR) / f"HC-012_ghi_nho_{Path(args.ckpt).stem}_{args.task}.json"
    o.parent.mkdir(parents=True, exist_ok=True)
    o.write_text(json.dumps({"train": ra["TRAIN"]["chinh"], "val": ra["VAL"]["chinh"],
                             "chenh": d, "nguong": nh, "chi_tiet": ra,
                             "args": vars(args)}, ensure_ascii=False, indent=2,
                            default=float), encoding="utf-8")
    print(f"  -> {o}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
