#!/usr/bin/env python
"""scripts/extract_teacher.py — Trich va cache dac trung encoder giao vien.

Chay MOT LAN cho moi (split, teacher). Giao vien DONG BANG nen dac trung cua
mot bai bat bien qua moi epoch va moi cau hinh FKD; cache mot lan roi dung lai.

Giao vien hien tai (QD-020) la seq2seq da nhiem vu:
    --teacher sum  -> BARTpho-syllable, d_model 1024
    --teacher key  -> ViT5-base,        d_model  768

Do noi bat lay tu cross-attention decoder -> tu nguon khi sinh dau ra VANG cua
nhiem vu do. Vi vay bat buoc phai co dau ra vang: tom tat cho nhanh sum, chuoi
"cum1 ; cum2 ; ..." cho nhanh key.

Vi du:
    python scripts/extract_teacher.py --split train --teacher key \
           --ckpt checkpoints/teacher_mt_vit5-base_key.pt
    python scripts/extract_teacher.py --split train --teacher sum \
           --ckpt checkpoints/teacher_mt_bartpho-syllable_sum.pt
"""
import argparse
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import fkd_config as F
from fkd.cache import FeatureCacheWriter
from fkd.teachers import SEP, Seq2SeqTeacher
from transmtl.preprocessing import (get_word_spans, normalize_text,
                                    parse_keywords_field)

# Checkpoint mac dinh cho tung nhiem vu — theo ket qua chon o TN-04, xac nhan
# lai tren test: BARTpho thang tom tat (0,3949), ViT5 thang tu khoa (0,3976).
CKPT_MAC_DINH = {
    "sum": "checkpoints/teacher_mt_bartpho-syllable_sum.pt",
    "key": "checkpoints/teacher_mt_vit5-base_key.pt",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["train", "val", "test"], required=True)
    ap.add_argument("--teacher", choices=["key", "sum", "keylogit"], required=True)
    ap.add_argument("--ckpt", default=None,
                    help="checkpoint train_teacher_multitask.py; thieu thi dung "
                         "ban mac dinh cho nhiem vu do")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--limit", type=int, default=0, help="chi lam N bai dau (de thu)")
    args = ap.parse_args()

    if args.teacher == "keylogit":
        print("[LOI] --teacher keylogit khong con kha dung.\n"
              "      BL-2 (chung cat theo LOGIT) can giao vien phat ra phan bo tren 5\n"
              "      nhan BIOES. Giao vien seq2seq SINH CHUOI, khong gan the, nen khong\n"
              "      co phan bo do. Day la khac biet KIEN TRUC, khong sua bang code duoc.\n"
              "      Muon giu BL-2 thi phai huan luyen rieng mot giao vien gan the.",
              file=sys.stderr)
        return 2

    csv_path = {"train": F.TRAIN_CSV, "val": F.VAL_CSV, "test": F.TEST_CSV}[args.split]
    df = pd.read_csv(csv_path)
    if args.limit:
        df = df.head(args.limit)

    ckpt = args.ckpt or CKPT_MAC_DINH[args.teacher]
    if not Path(ckpt).exists():
        print(f"[LOI] khong thay checkpoint {ckpt}", file=sys.stderr)
        return 1

    model = Seq2SeqTeacher(ckpt, task=args.teacher, device=args.device)
    print(f"[giao vien] {model.model_name} / {args.teacher} | d_model {model.hidden_size}")

    out_dir = Path(F.CACHE_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    n_empty = n_no_target = 0

    with FeatureCacheWriter(str(out_dir), args.split, args.teacher,
                            model.hidden_size, model_name=model.model_name) as w:
        for n, (_, row) in enumerate(df.iterrows(), 1):
            text = normalize_text(row.get("content", ""))
            words = [x[0] for x in get_word_spans(text)]
            if not words:
                n_empty += 1

            # Dau ra VANG — cross-attention chi co nghia khi decoder dang sinh
            # dung thu no duoc huan luyen de sinh.
            if args.teacher == "sum":
                tgt = normalize_text(row.get("summary", "") or "")
            else:
                tgt = SEP.join(k.strip() for k in
                               parse_keywords_field(row.get("cleaned_keywords", ""))
                               if k and k.strip())
            if not tgt:
                n_no_target += 1

            feats, sal = model.extract(words, tgt, device=args.device)
            w.add(str(row["article_id"]), feats, sal)

            if n % 500 == 0:
                el = time.time() - t0
                print(f"  {n}/{len(df)} bai | {el:.0f}s | "
                      f"con ~{el/n*(len(df)-n)/60:.1f} phut", flush=True)

    print(f"[XONG] {args.split}/{args.teacher}: {len(df)} bai trong "
          f"{(time.time()-t0)/60:.1f} phut")
    if n_empty:
        print(f"       {n_empty} bai KHONG co tu nao -> dac trung rong")
    if n_no_target:
        print(f"       {n_no_target} bai KHONG co dau ra vang -> do noi bat = 0 "
              f"(agreement.py se chuan hoa thanh phang, omega == 1)")
    print(f"       -> {out_dir}/{args.split}__{args.teacher}.feats "
          f"(chieu {model.hidden_size})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
