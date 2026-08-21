#!/usr/bin/env python
"""scripts/extract_teacher.py — Trich va cache dac trung giao vien (TN-03b).

Chay MOT LAN cho moi (split, teacher). Giao vien dong bang nen dac trung bat
bien qua moi epoch va moi cau hinh; cache mot lan roi dung lai cho ca 6 cau
hinh FKD trong B4.

Vi du:
    python scripts/extract_teacher.py --split train --teacher key \\
           --ckpt checkpoints/teacher_key.pt
    python scripts/extract_teacher.py --split train --teacher sum \\
           --ckpt checkpoints/teacher_sum

Uoc luong dung luong (RR-09, dia con 93 GB):
    19.513 bai x ~350 tu x 768 chieu x 2 byte (fp16) ~ 10,5 GB moi giao vien
"""
import argparse
import sys
import time
from pathlib import Path

import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import fkd_config as F
from fkd.cache import FeatureCacheWriter
from transmtl.preprocessing import get_word_spans, normalize_text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["train", "val", "test"], required=True)
    # "keylogit" = phan bo xac suat 5 nhan BIOES o muc tu, dung cho BL-2 (GT-2).
    # Dung chung ha tang cache, chi khac dim: 5 thay vi 768.
    ap.add_argument("--teacher", choices=["key", "sum", "keylogit"], required=True)
    ap.add_argument("--temperature", type=float, default=1.0,
                    help="nhiet do lam mem phan bo giao vien (chi cho keylogit)")
    ap.add_argument("--ckpt", default=None,
                    help="checkpoint giao vien da fine-tune; thieu thi dung ban goc "
                         "(CHI de thu nghiem — B6 doi hoi giao vien da fine-tune)")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--limit", type=int, default=0, help="chi lam N bai dau (de thu)")
    args = ap.parse_args()

    csv_path = {"train": F.TRAIN_CSV, "val": F.VAL_CSV, "test": F.TEST_CSV}[args.split]
    df = pd.read_csv(csv_path)
    if args.limit:
        df = df.head(args.limit)

    if args.teacher in ("key", "keylogit"):
        from fkd.teachers import KeyphraseTeacher
        model = KeyphraseTeacher(F.PHOBERT_NAME)
        if args.ckpt:
            model.load_state_dict(torch.load(args.ckpt, map_location="cpu"))
        else:
            print("[CANH BAO] Dung PhoBERT GOC chua fine-tune. "
                  "B6/YC-12 doi hoi giao vien da fine-tune tren train.csv.")
        model.to(args.device).eval()
    else:
        from fkd.teachers import SummaryTeacher
        model = SummaryTeacher(args.ckpt or F.VIT5_NAME)
        if not args.ckpt:
            print("[CANH BAO] Dung ViT5 GOC chua fine-tune tom tat.")
        model.to(args.device).eval()

    out_dir = Path(F.CACHE_DIR)
    t0 = time.time()
    n_empty = 0
    dim = 5 if args.teacher == "keylogit" else F.TEACHER_DIM
    with FeatureCacheWriter(str(out_dir), args.split, args.teacher, dim) as w:
        for n, (_, row) in enumerate(df.iterrows(), 1):
            text = normalize_text(row.get("content", ""))
            words = [x[0] for x in get_word_spans(text)]
            if not words:
                n_empty += 1
            if args.teacher == "key":
                feats, sal = model.extract(words, device=args.device)
            elif args.teacher == "keylogit":
                feats, sal = model.extract_probs(words, device=args.device,
                                                 temperature=args.temperature)
            else:
                feats, sal = model.extract(
                    words, normalize_text(row.get("summary", "")), device=args.device
                )
            w.add(str(row["article_id"]), feats, sal)
            if n % 500 == 0:
                el = time.time() - t0
                print(f"  {n}/{len(df)} bai | {el:.0f}s | "
                      f"con ~{el/n*(len(df)-n)/60:.1f} phut", flush=True)

    print(f"[XONG] {args.split}/{args.teacher}: {len(df)} bai "
          f"({n_empty} bai rong) trong {(time.time()-t0)/60:.1f} phut")
    print(f"       -> {out_dir}/{args.split}__{args.teacher}.feats")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
