#!/usr/bin/env python
"""scripts/baseline_trivial.py — TN-01 / BL-0: baseline TAM THUONG.

Khung bat buoc phai co mot baseline tam thuong truoc khi tin bat ky con so nao:
no cho biet chi so SAN, tuc bao nhieu diem la mien phi tu cau truc bai bao.
Tin tuc viet theo hinh thap nguoc nen lead-3 thuong manh bat ngo — khong chay
cai nay thi rat de tuong 0,31 ROUGE-L la thanh tuu.

  Tom tat  = 3 cau dau bai
  Tu khoa  = 4 cum danh tu tan suat cao nhat (underthesea POS)

Chay ~vai phut, khong can GPU:
    python scripts/baseline_trivial.py --split test
"""
import argparse
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from rouge_score import rouge_scorer

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import fkd_config as F
from transmtl.evaluation import evaluate_keyphrase_lists, evaluate_novel_ngrams
from transmtl.preprocessing import normalize_text, parse_keywords_field

N_LEAD = 3
N_KEYS = 4


def lead_n(text: str, n: int = N_LEAD) -> str:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return " ".join(parts[:n]).strip()


def top_noun_phrases(text: str, n: int = N_KEYS):
    """Cum danh tu tan suat cao nhat. Khong co underthesea thi lui ve n-gram."""
    try:
        from underthesea import pos_tag
        tags = pos_tag(text[:2000])
        phrases, cur = [], []
        for w, t in tags:
            if t in ("N", "Np", "Nc", "Ny", "Nu"):
                cur.append(w)
            else:
                if cur:
                    phrases.append(" ".join(cur))
                cur = []
        if cur:
            phrases.append(" ".join(cur))
    except Exception:
        toks = re.findall(r"\w+", text[:2000].lower())
        phrases = [" ".join(toks[i:i + 2]) for i in range(len(toks) - 1)]
    phrases = [p.lower().strip() for p in phrases if len(p.split()) <= 4 and len(p) > 2]
    return [p for p, _ in Counter(phrases).most_common(n)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="test", choices=["train", "val", "test"])
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    csv_path = {"train": F.TRAIN_CSV, "val": F.VAL_CSV, "test": F.TEST_CSV}[args.split]
    df = pd.read_csv(csv_path)
    if args.limit:
        df = df.head(args.limit)

    # use_stemmer=False — dong bo voi tester.py:173 (B4 muc 1.2)
    scorer = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=False)
    r1, r2, rl = [], [], []
    preds, golds = [], []

    pred_sums, src_texts = [], []
    t0 = time.time()
    for n, (_, row) in enumerate(df.iterrows(), 1):
        content = normalize_text(row.get("content", ""))
        gold_sum = normalize_text(row.get("summary", ""))
        pred_sum = lead_n(content)
        sc = scorer.score(gold_sum, pred_sum)
        r1.append(sc["rouge1"].fmeasure)
        r2.append(sc["rouge2"].fmeasure)
        rl.append(sc["rougeL"].fmeasure)

        pred_sums.append(pred_sum); src_texts.append(content)
        preds.append(top_noun_phrases(content))
        golds.append([k.lower().strip() for k in parse_keywords_field(
            row.get("cleaned_keywords", "")) if k.strip()])
        if n % 1000 == 0:
            print(f"  {n}/{len(df)}...", flush=True)

    key = evaluate_keyphrase_lists(preds, golds)
    # B4 muc 2.1: lead-3 chep nguyen van nen ty le n-gram moi phai bang 0.
    # Tinh that chu khong ghi 0 theo suy luan — day la moc neo cua ca chi so.
    novel = evaluate_novel_ngrams(pred_sums, src_texts)
    R_L = float(np.mean(rl))
    F1 = key["F1-score"]

    print(f"\n{'='*58}\nTN-01 / BL-0 — baseline tam thuong ({args.split}, {len(df)} bai)\n{'='*58}")
    print(f"  ROUGE-1        {np.mean(r1):.4f}")
    print(f"  ROUGE-2        {np.mean(r2):.4f}")
    print(f"  ROUGE-L        {R_L:.4f}   <- chi so chinh #1")
    print(f"  Key-P          {key['Precision']:.4f}")
    print(f"  Key-R          {key['Recall']:.4f}")
    print(f"  Key-F1         {F1:.4f}   <- chi so chinh #2")
    print(f"  Combined       {(R_L + F1) / 2:.4f}   (dai luong dan xuat, QD-006)")
    print(f"  Novel-1gram    {novel['novel-1gram']:.4f}   <- moc neo cua B4 muc 2.1")
    print(f"  Novel-2gram    {novel['novel-2gram']:.4f}")
    print(f"  Novel-3gram    {novel['novel-3gram']:.4f}")
    print(f"  thoi gian      {time.time()-t0:.0f}s")

    out = Path(F.RESULT_DIR) / f"TN-01_trivial_{args.split}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        f"TN-01 BL-0 baseline tam thuong ({args.split}, {len(df)} bai)\n"
        f"lead-{N_LEAD} + top-{N_KEYS} cum danh tu\n"
        f"ROUGE-1 {np.mean(r1):.4f}\nROUGE-2 {np.mean(r2):.4f}\nROUGE-L {R_L:.4f}\n"
        f"Key-P {key['Precision']:.4f}\nKey-R {key['Recall']:.4f}\nKey-F1 {F1:.4f}\n"
        f"Combined {(R_L + F1)/2:.4f}\n"
        f"Novel-1gram {novel['novel-1gram']:.4f}\n"
        f"Novel-2gram {novel['novel-2gram']:.4f}\n"
        f"Novel-3gram {novel['novel-3gram']:.4f}\n", encoding="utf-8")
    print(f"  -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
