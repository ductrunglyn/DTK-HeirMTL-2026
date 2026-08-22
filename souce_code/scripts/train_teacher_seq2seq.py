#!/usr/bin/env python
"""scripts/train_teacher_seq2seq.py — Stage 1: MOT giao vien, MOT nhiem vu.

Stage 1 cua B6 v2 doi CA HAI giao vien lam CA HAI nhiem vu, tuc BON to hop:

              tom tat        tu khoa
  ViT5        TN-03d         TN-03e
  BARTpho     TN-03f         TN-03c (da co script rieng, dang chay)

Script nay chay duoc bat ky o nao trong bang. Hai giao vien deu la seq2seq —
day chinh la dieu kien de buoc HOC CHEO doi xung duoc o ca hai nhiem vu.
XLM-R bi loai o day: encoder-only, khong sinh duoc ban tom tat (B6 v2 §2).

Chon tren VAL. Khong cham TEST (QD-016).

    python scripts/train_teacher_seq2seq.py --model vinai/bartpho-syllable --task sum
    python scripts/train_teacher_seq2seq.py --model VietAI/vit5-base --task key
"""
import argparse, json, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader, Dataset

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fkd_config as F
from transmtl.evaluation import (evaluate_keyphrase_full, evaluate_novel_ngrams,
                                 evaluate_summaries, in_bang_tu_khoa,
                                 normalize_phrase)
from transmtl.preprocessing import normalize_text, parse_keywords_field

SEP = " ; "

# MOC do duoc, dung de in phan xu cong G1 ngay trong log.
HS_ROUGEL, HS_KEYF1 = 0.3056, 0.4397     # hoc sinh TransMTL (TN-02)
GV_BIOES_KEYF1 = 0.3566                   # giao vien gan nhan tot nhat (TN-03)
NHIEU_ROUGEL, NHIEU_KEYF1 = 0.0059, 0.0085   # QD-012, doc kem QD-017
TRAN_BIOES = 0.575                        # TN-00c


class DS(Dataset):
    def __init__(self, csv, task, limit=0):
        df = pd.read_csv(csv)
        if limit:
            df = df.head(limit)
        self.src, self.tgt, self.gold = [], [], []
        for _, r in df.iterrows():
            text = normalize_text(r.get("content", ""))
            if not text:
                continue
            if task == "sum":
                s = normalize_text(r.get("summary", ""))
                if not s:
                    continue
                self.src.append(text); self.tgt.append(s); self.gold.append(s)
            else:
                g = [normalize_phrase(k) for k in
                     parse_keywords_field(r.get("cleaned_keywords", "")) if k.strip()]
                if not g:
                    continue
                self.src.append(text); self.tgt.append(SEP.join(g)); self.gold.append(g)

    def __len__(self):
        return len(self.src)

    def __getitem__(self, i):
        return self.src[i], self.tgt[i]


def make_collate(tok, max_in, max_out):
    def collate(b):
        x = tok([i[0] for i in b], max_length=max_in, truncation=True,
                padding=True, return_tensors="pt")
        y = tok(text_target=[i[1] for i in b], max_length=max_out,
                truncation=True, padding=True, return_tensors="pt")
        lab = y["input_ids"].clone()
        lab[lab == tok.pad_token_id] = -100
        x["labels"] = lab
        return x
    return collate


def tach_cum(s):
    out, seen = [], set()
    for p in s.split(";"):
        p = normalize_phrase(p)
        if p and p not in seen:
            seen.add(p); out.append(p)
    return out


@torch.no_grad()
def danh_gia(model, tok, ds, task, dev, bs, max_in, max_out, beams, limit=0):
    model.eval()
    n = len(ds) if not limit else min(limit, len(ds))
    ra = []
    for i in range(0, n, bs):
        x = tok(ds.src[i:i + bs], max_length=max_in, truncation=True,
                padding=True, return_tensors="pt").to(dev)
        o = model.generate(**x, max_length=max_out, num_beams=beams, early_stopping=True)
        ra.extend(tok.batch_decode(o, skip_special_tokens=True))

    if task == "sum":
        kq = evaluate_summaries(ra, ds.gold[:n])
        # HC-008: giao vien co the thang ROUGE nho CHEP. Khong do n-gram moi thi
        # khong phat hien duoc, va chung cat tu no se pha tinh dien dat lai.
        kq["novel"] = evaluate_novel_ngrams(ra, ds.src[:n])
        chinh = kq["ROUGEL"]
    else:
        preds = [tach_cum(t) for t in ra]
        kq = evaluate_keyphrase_full(preds, ds.gold[:n], ds.src[:n])
        chinh = kq["micro"]["F1-score"]
    return chinh, kq, ra


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--task", choices=["sum", "key"], required=True)
    ap.add_argument("--epochs", type=int, default=5)
    ap.add_argument("--bs", type=int, default=2)
    ap.add_argument("--accum", type=int, default=8)
    ap.add_argument("--lr", type=float, default=3e-5)
    ap.add_argument("--max-in", type=int, default=1024)
    ap.add_argument("--max-out", type=int, default=0)   # 0 -> theo nhiem vu
    ap.add_argument("--beams", type=int, default=4)
    ap.add_argument("--eval-bs", type=int, default=16)
    ap.add_argument("--eval-limit", type=int, default=2000)
    ap.add_argument("--patience", type=int, default=2)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--bf16", action="store_true")
    ap.add_argument("--tag", default=None)
    args = ap.parse_args()
    if not args.max_out:
        args.max_out = 160 if args.task == "sum" else 64

    from transformers import (AutoModelForSeq2SeqLM, AutoTokenizer,
                              get_linear_schedule_with_warmup)

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForSeq2SeqLM.from_pretrained(args.model).to(dev)
    tag = args.tag or f"{args.model.split('/')[-1]}_{args.task}"
    print(f"[{tag}] {sum(p.numel() for p in model.parameters())/1e6:.1f}M | {dev} | "
          f"max_in {args.max_in} max_out {args.max_out}", flush=True)

    tr = DS(F.TRAIN_CSV, args.task, args.limit)
    va = DS(F.VAL_CSV, args.task, args.limit)
    print(f"[data] train {len(tr)} | val {len(va)} (danh gia {min(args.eval_limit,len(va))})", flush=True)

    dl = DataLoader(tr, batch_size=args.bs, shuffle=True, num_workers=2,
                    collate_fn=make_collate(tok, args.max_in, args.max_out))
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    total = (len(dl) // args.accum + 1) * args.epochs
    sch = get_linear_schedule_with_warmup(opt, int(0.06 * total), total)
    amp = torch.bfloat16 if args.bf16 else None

    out = Path(F.CKPT_DIR) / f"teacher_{tag}.pt"
    out.parent.mkdir(parents=True, exist_ok=True)
    best, no_imp, lich_su = -1.0, 0, []

    for ep in range(1, args.epochs + 1):
        model.train(); t0, run = time.time(), 0.0
        opt.zero_grad(set_to_none=True)
        for i, b in enumerate(dl, 1):
            b = {k: v.to(dev) for k, v in b.items()}
            if amp is not None:
                with torch.autocast("cuda", dtype=amp):
                    loss = model(**b).loss
            else:
                loss = model(**b).loss
            (loss / args.accum).backward(); run += loss.item()
            if i % args.accum == 0:
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                opt.step(); sch.step(); opt.zero_grad(set_to_none=True)
            if i % 1000 == 0:
                print(f"    ep{ep} {i}/{len(dl)} loss {run/i:.4f}", flush=True)

        chinh, kq, _ = danh_gia(model, tok, va, args.task, dev, args.eval_bs,
                                args.max_in, args.max_out, args.beams, args.eval_limit)
        lich_su.append({"epoch": ep, "chinh": chinh, "kq": kq})
        print(f"[ep {ep}] loss {run/max(len(dl),1):.4f} | {time.time()-t0:.0f}s", flush=True)
        if args.task == "sum":
            print(f"    ROUGE-1 {kq['ROUGE1']:.4f} | ROUGE-2 {kq['ROUGE2']:.4f} | "
                  f"ROUGE-L {kq['ROUGEL']:.4f}  (hoc sinh {HS_ROUGEL:.4f})", flush=True)
            nv = kq["novel"]
            print(f"    n-gram moi: " + " | ".join(f"{k} {v:.4f}" for k, v in nv.items())
                  + "   <- HC-008: thang ROUGE nho chep?", flush=True)
        else:
            print(in_bang_tu_khoa(kq, f"val (hoc sinh micro {HS_KEYF1:.4f}, "
                                      f"gan nhan tot nhat {GV_BIOES_KEYF1:.4f})",
                                 tran_kien_truc=None), flush=True)
            print(f"    >> phep so DA CAN TRAN: present-F1 {kq['present']['F1-score']:.4f} "
                  f"vs gan nhan BIOES {GV_BIOES_KEYF1:.4f} "
                  f"({kq['present']['F1-score']-GV_BIOES_KEYF1:+.4f})", flush=True)

        if chinh > best:
            best, no_imp = chinh, 0
            torch.save({"model": model.state_dict(), "best": best, "epoch": ep,
                        "no_improve": 0, "optimizer": opt.state_dict(),
                        "task": args.task, "model_name": args.model}, out)   # LOI-005
            print(f"    -> luu {out} ({best:.4f})", flush=True)
        else:
            no_imp += 1
            print(f"    (khong cai thien {no_imp}/{args.patience})", flush=True)
            if no_imp >= args.patience:
                print(f"[DUNG SOM] bao hoa. Dinh {best:.4f}.", flush=True)
                break

    moc = HS_ROUGEL if args.task == "sum" else HS_KEYF1
    nhieu = NHIEU_ROUGEL if args.task == "sum" else NHIEU_KEYF1
    d = best - moc
    # QD-017: chenh lech nho hon nguong nhieu KHONG duoc goi la thang/thua.
    # Khong co dong nay thi log se in "VUOT" cho mot chenh lech nam gon trong
    # dai nhieu — dung loai loi ma QD-017 duoc lap ra de chan.
    if abs(d) < nhieu:
        phan = f"= HOA ({d:+.4f}, nam trong dai nhieu {nhieu:.4f})"
    else:
        phan = f"{'✓ VUOT' if d > 0 else '✗ KHONG VUOT'} ({d:+.4f})"
    print("\n" + "=" * 66)
    print(f"CONG G1 — {tag}")
    print(f"  dinh val   : {best:.4f}")
    print(f"  hoc sinh   : {moc:.4f}")
    print(f"  {phan}")
    print(f"  Nguong nhieu {nhieu:.4f} la MOC THO (QD-017): do lech chuan 3 seed cua")
    print(f"  STUDENT, n=3, KTC 95% rong gap 12 lan. Buoc chon giua hai giao vien")
    print(f"  phai dung paired bootstrap tren val, khong dung con so nay.")
    print("  Luu y (B6 v2 §5): cong moi lay MAX cua hai giao vien nen DE QUA HON")
    print("  cong cu. Phai neu trong bai bao.")
    print("=" * 66, flush=True)

    j = Path(F.RESULT_DIR) / f"TN-03_stage1_{tag}.json"
    j.parent.mkdir(parents=True, exist_ok=True)
    j.write_text(json.dumps({"best": best, "lich_su": lich_su, "args": vars(args)},
                            ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    print(f"  -> {j}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
