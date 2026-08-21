#!/usr/bin/env python
"""scripts/train_teacher_sum.py — TN-03 phan 2: fine-tune GIAO VIEN TOM TAT.

ViT5-base GOC + fine-tune tom tat tren train.csv (QD-007).

VI SAO KHONG DUNG vit5-base-vietnews-summarization. Corpus Vietnews gom bai tu
tuoitre.vn, **vnexpress.net**, nguoiduatin.vn — trung nguon voi du lieu du an
(A2 muc 2). Du kha nang trung dung bai la thap (Vietnews ~2019-2020, du lieu ta
2025), quy uoc "sapo lam tom tat" la giong het nhau, nen checkpoint do da hoc
dung tac vu nay tren dung phong cach toa soan nay. Xem QA-004, TL-02, YC-07.

DAY LA CONG G1 (phan tom tat). ROUGE-L cua giao vien phai lon hon hoc sinh.

    python scripts/train_teacher_sum.py --epochs 2
    python scripts/train_teacher_sum.py --epochs 1 --limit 500   # chay thu
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from rouge_score import rouge_scorer
from torch.utils.data import DataLoader, Dataset

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import conf as cfg
import fkd_config as F
from transmtl.preprocessing import normalize_text

MAX_SRC = 512      # khop LEN_IN cua hoc sinh (QD-004)
MAX_TGT = 96       # khop LEN_OUT (QD-003)


class SumDS(Dataset):
    def __init__(self, csv_path, tok, limit=0):
        df = pd.read_csv(csv_path)
        if limit:
            df = df.head(limit)
        self.src = [normalize_text(x) for x in df["content"].fillna("")]
        self.tgt = [normalize_text(x) for x in df["summary"].fillna("")]
        self.tok = tok

    def __len__(self):
        return len(self.src)

    def __getitem__(self, i):
        return self.src[i], self.tgt[i]


def make_collate(tok):
    def coll(batch):
        s = [b[0] for b in batch]
        t = [b[1] for b in batch]
        enc = tok(s, max_length=MAX_SRC, truncation=True, padding=True,
                  return_tensors="pt")
        lab = tok(t, max_length=MAX_TGT, truncation=True, padding=True,
                  return_tensors="pt").input_ids
        lab[lab == tok.pad_token_id] = -100      # T5 bo qua pad khi tinh loss
        enc["labels"] = lab
        return enc, t
    return coll


@torch.no_grad()
def evaluate(model, tok, loader, device, max_batches=40):
    """ROUGE tren tap con — chi de theo doi, so chinh thuc do o TN-03 rieng."""
    model.eval()
    sc = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=False)
    r1, r2, rl = [], [], []
    for n, (enc, refs) in enumerate(loader, 1):
        gen = model.generate(
            input_ids=enc["input_ids"].to(device),
            attention_mask=enc["attention_mask"].to(device),
            max_length=MAX_TGT, num_beams=3, length_penalty=0.6,
            no_repeat_ngram_size=3,
        )
        hyps = tok.batch_decode(gen, skip_special_tokens=True)
        for h, r in zip(hyps, refs):
            s = sc.score(r, h)
            r1.append(s["rouge1"].fmeasure)
            r2.append(s["rouge2"].fmeasure)
            rl.append(s["rougeL"].fmeasure)
        if n >= max_batches:
            break
    return {"R1": float(np.mean(r1)), "R2": float(np.mean(r2)), "RL": float(np.mean(rl))}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--batch-size", type=int, default=4)
    ap.add_argument("--grad-accum", type=int, default=4)
    ap.add_argument("--lr", type=float, default=3e-5)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default=None)
    ap.add_argument("--student-rl", type=float, default=None,
                    help="ROUGE-L cua hoc sinh (TN-02) de doi chieu cong G1")
    args = ap.parse_args()

    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    out = args.out or str(Path(F.CKPT_DIR) / "teacher_sum")
    Path(out).mkdir(parents=True, exist_ok=True)

    tok = AutoTokenizer.from_pretrained(F.VIT5_NAME)
    model = AutoModelForSeq2SeqLM.from_pretrained(F.VIT5_NAME).to(args.device)
    coll = make_collate(tok)

    print(f"[data] nap train/val (limit={args.limit or 'khong'})...")
    tr = DataLoader(SumDS(F.TRAIN_CSV, tok, args.limit), batch_size=args.batch_size,
                    shuffle=True, collate_fn=coll)
    va = DataLoader(SumDS(F.VAL_CSV, tok, args.limit // 4 if args.limit else 0),
                    batch_size=args.batch_size, shuffle=False, collate_fn=coll)
    print(f"[data] train {len(tr.dataset)} bai | val {len(va.dataset)} bai")

    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    best = -1.0
    for ep in range(1, args.epochs + 1):
        model.train(); t0 = time.time(); tot = 0.0
        opt.zero_grad()
        for n, (enc, _) in enumerate(tr, 1):
            enc = {k: v.to(args.device) for k, v in enc.items()}
            loss = model(**enc).loss / args.grad_accum
            loss.backward()
            tot += loss.item() * args.grad_accum
            if n % args.grad_accum == 0:
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                opt.step(); opt.zero_grad()
            if n % 400 == 0:
                print(f"    ep{ep} {n}/{len(tr)} loss {tot/n:.4f}", flush=True)
        res = evaluate(model, tok, va, args.device)
        print(f"[ep {ep}] loss {tot/max(len(tr),1):.4f} | val R-1 {res['R1']:.4f} "
              f"R-2 {res['R2']:.4f} R-L {res['RL']:.4f} | {time.time()-t0:.0f}s")
        if res["RL"] > best:
            best = res["RL"]
            model.save_pretrained(out); tok.save_pretrained(out)
            print(f"    luu -> {out}")

    print(f"\n{'='*60}\nCONG G1 (YC-12) — giao vien tom tat\n{'='*60}")
    print(f"  ROUGE-L giao vien (val, tap con): {best:.4f}")
    if args.student_rl is not None:
        print(f"  ROUGE-L hoc sinh  (TN-02): {args.student_rl:.4f}")
        if best > args.student_rl:
            print(f"  ✓ QUA CONG — giao vien manh hon {best-args.student_rl:+.4f}")
        else:
            print(f"  ✗ TRUOT CONG — giao vien KHONG manh hon hoc sinh (YC-12).")
            print(f"    Can xem lai: so epoch, LR, hay doi sang vit5-large.")
    else:
        print("  (chay lai voi --student-rl <so cua TN-02> de tu ket luan cong G1)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
