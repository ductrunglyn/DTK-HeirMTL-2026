#!/usr/bin/env python
"""scripts/eval_teacher_key_full.py — cham lai giao vien tu khoa CHO CONG BANG.

Vi sao can script nay: hoc sinh va giao vien dung HAI ham khac nhau de chuyen
nhan BIOES thanh cum tu khoa, va chung xu ly chuoi lech chuan khac han:

  nhan I/E khong co B truoc no
    hoc sinh  (convert_tags_to_keyphrases): mo cum moi / giu lai
    giao vien (tags_to_phrases):            VUT BO

Hoc sinh co CRF ep chuyen trang thai hop le nen hiem khi sinh chuoi lech chuan.
Giao vien la argmax thuan nen sinh rat nhieu. Ket qua: giao vien bi phat HAI LAN
cho cung mot diem yeu, va con so so sanh khong con y nghia.

Script nay KHONG huan luyen lai gi — chi cham lai checkpoint da co bang CA HAI
ham de do dung phan chenh lech do cach cham gay ra.

    python scripts/eval_teacher_key_full.py --ckpt checkpoints/teacher_key.pt
"""
import argparse
import sys
from pathlib import Path

import torch
from torch.utils.data import DataLoader

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import fkd_config as F
from transmtl.evaluation import evaluate_keyphrase_lists
from transmtl.preprocessing import convert_tags_to_keyphrases
from train_teacher_key import (LABELS, KeyDS, collate, tags_to_phrases)
from fkd.teachers import KeyphraseTeacher


@torch.no_grad()
def collect_word_tags(model, loader, device):
    """Gop du doan ve muc tu cho tung bai (giong evaluate() cua ban goc)."""
    model.eval()
    per_row = {}
    for ids, lab, att, raw in loader:
        logits, _ = model(ids.to(device), att.to(device))
        pred = logits.argmax(-1)[:, 1:].cpu().numpy()
        for i, b in enumerate(raw):
            ri, wid, words = b["row"], b["wid"], b["words"]
            if ri not in per_row:
                per_row[ri] = ([LABELS["O"]] * len(words), words, b["golds"])
            wtag = per_row[ri][0]
            seen = set()
            for j, w in enumerate(wid):
                if w not in seen and j < pred.shape[1]:
                    seen.add(w)
                    if w < len(wtag):
                        t = int(pred[i, j])
                        if t != LABELS["O"] or wtag[w] == LABELS["O"]:
                            wtag[w] = t
    return per_row


def malformed_stats(per_row):
    """Dem ty le nhan I/E khong co B/I hop le dung truoc — phan bi ham cua
    giao vien vut bo."""
    tot = bad = 0
    for wtag, _, _ in per_row.values():
        prev = LABELS["O"]
        for t in wtag:
            if t in (LABELS["I"], LABELS["E"]):
                tot += 1
                if prev not in (LABELS["B"], LABELS["I"]):
                    bad += 1
            prev = t
    return bad, tot


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--student-f1", type=float, default=0.4397)
    args = ap.parse_args()

    model = KeyphraseTeacher().to(args.device)
    model.load_state_dict(torch.load(args.ckpt, map_location=args.device))
    tok = model.tokenizer

    ds = KeyDS(F.VAL_CSV, tok, args.limit)
    ld = DataLoader(ds, batch_size=args.batch_size, shuffle=False,
                    collate_fn=lambda b: collate(b, tok.pad_token_id,
                                                 tok.cls_token_id, tok.sep_token_id))
    print(f"[data] val {len(ds)} cua / {len(ds.rows)} bai | ckpt {args.ckpt}")

    per_row = collect_word_tags(model, ld, args.device)
    bad, tot = malformed_stats(per_row)

    res = {}
    for name, fn in (("giao vien (tags_to_phrases, NGHIEM)", tags_to_phrases),
                     ("hoc sinh  (convert_tags_to_keyphrases, KHOAN DUNG)",
                      lambda w, t: convert_tags_to_keyphrases(t, w))):
        preds, golds = [], []
        for ri in sorted(per_row):
            wtag, words, g = per_row[ri]
            preds.append(fn(words, wtag))
            golds.append(g)
        res[name] = evaluate_keyphrase_lists(preds, golds)

    print(f"\n{'='*72}")
    print(f"CHAM LAI GIAO VIEN TU KHOA — cung checkpoint, hai cach chuyen nhan")
    print('='*72)
    print(f"  Nhan I/E lech chuan (khong co B/I truoc): {bad}/{tot} = "
          f"{bad/max(tot,1)*100:.1f}%  <- phan ham NGHIEM vut bo")
    print(f"\n{'Cach cham':<52}{'P':>7}{'R':>7}{'F1':>8}")
    print('-'*72)
    for k, v in res.items():
        print(f"{k:<52}{v['Precision']:>7.4f}{v['Recall']:>7.4f}{v['F1-score']:>8.4f}")
    print('-'*72)
    ks = list(res)
    d = res[ks[1]]['F1-score'] - res[ks[0]]['F1-score']
    print(f"  Chenh lech do CACH CHAM gay ra: {d:+.4f}")
    print(f"\n  Key-F1 hoc sinh (val): {args.student_f1:.4f}")
    best = max(v['F1-score'] for v in res.values())
    if best > args.student_f1:
        print(f"  ✓ QUA CONG voi cach cham cong bang ({best-args.student_f1:+.4f})")
    else:
        print(f"  ✗ TRUOT CONG ke ca voi cach cham cong bang ({best-args.student_f1:+.4f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
