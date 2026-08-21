#!/usr/bin/env python
"""scripts/eval_teacher_sum_full.py — do giao vien tom tat tren TOAN BO val.

Vi sao can script rieng: `evaluate()` trong train_teacher_sum.py dung o
max_batches=40 (=160 bai) — du de theo doi trong luc huan luyen, KHONG du de
phan xu cong G1. Hoc sinh do tren toan bo 6.504 bai val, nen so cua giao vien
cung phai do tren toan bo 6.504 bai. So 160 bai voi 6.504 bai la khap khieng
(cung lop loi voi LOI-003).

Dung dung tham so sinh va dung duong cham diem cua train_teacher_sum.py, cong
them ty le n-gram moi (QD-013) de doi chieu voi hoc sinh.

    python scripts/eval_teacher_sum_full.py
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
import torch
from rouge_score import rouge_scorer
from torch.utils.data import DataLoader

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import fkd_config as F
from transmtl.evaluation import evaluate_novel_ngrams

sys.path.insert(0, str(Path(__file__).resolve().parent))
from train_teacher_sum import MAX_TGT, SumDS, make_collate


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", default=str(Path(F.CKPT_DIR) / "teacher_sum"))
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--student-rl", type=float, default=None)
    args = ap.parse_args()

    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(args.ckpt)
    model = AutoModelForSeq2SeqLM.from_pretrained(args.ckpt).to(args.device).eval()

    ds = SumDS(F.VAL_CSV, tok, args.limit)
    ld = DataLoader(ds, batch_size=args.batch_size, shuffle=False,
                    collate_fn=make_collate(tok))
    print(f"[data] val {len(ds)} bai | ckpt {args.ckpt}")

    sc = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=False)
    r1, r2, rl = [], [], []
    hyps_all, srcs_all = [], []
    t0 = time.time()
    with torch.no_grad():
        for n, (enc, refs) in enumerate(ld, 1):
            gen = model.generate(
                input_ids=enc["input_ids"].to(args.device),
                attention_mask=enc["attention_mask"].to(args.device),
                max_length=MAX_TGT, num_beams=3, length_penalty=0.6,
                no_repeat_ngram_size=3,
            )
            hyps = tok.batch_decode(gen, skip_special_tokens=True)
            base = (n - 1) * args.batch_size
            for k, (h, r) in enumerate(zip(hyps, refs)):
                s = sc.score(r, h)
                r1.append(s["rouge1"].fmeasure)
                r2.append(s["rouge2"].fmeasure)
                rl.append(s["rougeL"].fmeasure)
                hyps_all.append(h)
                srcs_all.append(ds.src[base + k])
            if n % 50 == 0:
                print(f"  {len(rl)}/{len(ds)} — {time.time()-t0:.0f}s", flush=True)

    novel = evaluate_novel_ngrams(hyps_all, srcs_all)
    R_L = float(np.mean(rl))
    print(f"\n{'='*62}\nGIAO VIEN TOM TAT — TOAN BO val ({len(rl)} bai)\n{'='*62}")
    print(f"  ROUGE-1      {np.mean(r1):.4f}")
    print(f"  ROUGE-2      {np.mean(r2):.4f}")
    print(f"  ROUGE-L      {R_L:.4f}")
    print(f"  Novel-1gram  {novel['novel-1gram']:.4f}")
    print(f"  Novel-2gram  {novel['novel-2gram']:.4f}")
    print(f"  Novel-3gram  {novel['novel-3gram']:.4f}")
    print(f"  thoi gian    {time.time()-t0:.0f}s")

    print(f"\n{'='*62}\nCONG G1 (YC-12) — giao vien tom tat, do tren TOAN TAP\n{'='*62}")
    if args.student_rl is not None:
        print(f"  ROUGE-L giao vien (val, {len(rl)} bai): {R_L:.4f}")
        print(f"  ROUGE-L hoc sinh  (val, 6504 bai):     {args.student_rl:.4f}")
        if R_L > args.student_rl:
            print(f"  ✓ QUA CONG — giao vien manh hon {R_L-args.student_rl:+.4f}")
        else:
            print(f"  ✗ TRUOT CONG — giao vien KHONG manh hon ({R_L-args.student_rl:+.4f})")
    out = Path(F.RESULT_DIR) / "TN-03_teacher_sum_val_full.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        f"GIAO VIEN TOM TAT — toan bo val ({len(rl)} bai)\nckpt {args.ckpt}\n"
        f"ROUGE-1 {np.mean(r1):.4f}\nROUGE-2 {np.mean(r2):.4f}\nROUGE-L {R_L:.4f}\n"
        f"Novel-1gram {novel['novel-1gram']:.4f}\n"
        f"Novel-2gram {novel['novel-2gram']:.4f}\n"
        f"Novel-3gram {novel['novel-3gram']:.4f}\n", encoding="utf-8")
    print(f"  -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
