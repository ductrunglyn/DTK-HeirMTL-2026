#!/usr/bin/env python
"""scripts/train_teacher_key.py — TN-03 phan 1: fine-tune GIAO VIEN TU KHOA.

PhoBERT-base + dau phan loai token BIOES, huan luyen tren train.csv (QD-007).

DAY LA CONG G1. Sau khi chay xong, so Key-F1 cua giao vien phai LON HON hoc
sinh; neu khong thi chung cat tu no la vo nghia va phai dung huong (YC-12).
Script tu in ra ket luan cong G1 o cuoi.

    python scripts/train_teacher_key.py --epochs 3
    python scripts/train_teacher_key.py --epochs 3 --limit 500   # chay thu

Nhan duoc dung o MUC TU tren dung luoi tu ma hoc sinh va hai giao vien cung
dung (QD-009) — nho vay dac trung trich ra sau nay khop vi tri theo cau truc.
"""
import argparse
import re
import sys
import time
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import fkd_config as F
from fkd.teachers import (PHOBERT_MAX, WINDOW_OVERLAP, KeyphraseTeacher,
                          _windows, tokenize_by_word)

# QD-007: giao vien phai phu du 512 token cua hoc sinh bang CUA SO TRUOT 2 cua.
# Truoc 2026-08-21 doan nay cat cung o PHOBERT_MAX -> tran recall bi ep xuong
# 0,539 trong khi hoc sinh co 0,603, tuc giao vien thua ngay tu vach xuat phat.
# Xem LOI-003.
MAX_WINDOWS = 2

# Do dai cua so, dat lai theo config cua mo hinh trong main(). Mac dinh PhoBERT
# de giu nguyen hanh vi cu khi khong truyen --model.
WIN_LEN = PHOBERT_MAX


def win_len_for(model_name: str) -> int:
    """So subword noi dung toi da trong MOT cua, doc TU CONFIG cua mo hinh.

    RoBERTa/XLM-R dich chi so vi tri len padding_idx+1 = 2, va con phai tru
    hai token dac biet <s></s> -> max_position_embeddings - 4.
    Dat sai se gay "CUDA error: device-side assert triggered" o LayerNorm, va
    thong bao loi KHONG he chi ra nguyen nhan that (LOI-001).
    """
    from transformers import AutoConfig
    return AutoConfig.from_pretrained(model_name).max_position_embeddings - 4
from transmtl.evaluation import evaluate_keyphrase_lists
from transmtl.preprocessing import (get_word_spans, normalize_text,
                                    parse_keywords_field)

LABELS = {"O": 0, "B": 1, "I": 2, "E": 3, "S": 4}
IGN = -100


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFC", str(s or "")).lower()
    return re.sub(r"\s+", " ", s).strip()


def word_bioes(words, keywords):
    """Gan nhan BIOES o MUC TU bang cach khop chuoi tu lien tiep."""
    lab = [LABELS["O"]] * len(words)
    low = [_norm(w) for w in words]
    for kw in keywords:
        k = _norm(kw)
        if not k:
            continue
        kt = k.split()
        n = len(kt)
        if n == 0 or n > len(low):
            continue
        for i in range(len(low) - n + 1):
            if low[i:i + n] == kt:
                if n == 1:
                    lab[i] = LABELS["S"]
                else:
                    lab[i] = LABELS["B"]
                    for j in range(i + 1, i + n - 1):
                        lab[j] = LABELS["I"]
                    lab[i + n - 1] = LABELS["E"]
                break          # chi lay lan khop dau tien, giong data.py
    return lab


def tags_to_phrases(words, tags):
    out, cur = [], []
    for w, t in zip(words, tags):
        if t == LABELS["S"]:
            if cur:
                out.append(" ".join(cur)); cur = []
            out.append(w)
        elif t == LABELS["B"]:
            if cur:
                out.append(" ".join(cur))
            cur = [w]
        elif t in (LABELS["I"], LABELS["E"]):
            if cur:
                cur.append(w)
                if t == LABELS["E"]:
                    out.append(" ".join(cur)); cur = []
        else:
            if cur:
                out.append(" ".join(cur)); cur = []
    if cur:
        out.append(" ".join(cur))
    seen, uniq = set(), []
    for p in out:
        p = _norm(p)
        if p and p not in seen:
            seen.add(p); uniq.append(p)
    return uniq


class KeyDS(Dataset):
    def __init__(self, csv_path, tokenizer, limit=0):
        df = pd.read_csv(csv_path)
        if limit:
            df = df.head(limit)
        self.rows = []
        for _, r in df.iterrows():
            text = normalize_text(r.get("content", ""))
            words = [x[0] for x in get_word_spans(text)]
            if not words:
                continue
            golds = [k for k in parse_keywords_field(r.get("cleaned_keywords", "")) if k.strip()]
            self.rows.append((words, word_bioes(words, golds),
                              [_norm(g) for g in golds]))
        self.tok = tokenizer

        # Trai phang thanh CUA SO: moi phan tu cua dataset la MOT cua cua mot bai.
        # Giu row_idx de luc danh gia gop lai theo bai.
        self.index = []
        for ri, (words, _, _) in enumerate(self.rows):
            ids, _ = tokenize_by_word(self.tok, words)
            n_sub = min(len(ids), WIN_LEN + (WIN_LEN - WINDOW_OVERLAP)
                        * (MAX_WINDOWS - 1))
            for k, (a, b) in enumerate(_windows(n_sub, WIN_LEN, WINDOW_OVERLAP)):
                if k >= MAX_WINDOWS:
                    break
                self.index.append((ri, a, b))

    def __len__(self):
        return len(self.index)

    def __getitem__(self, i):
        ri, a, b = self.index[i]
        words, wlab, golds = self.rows[ri]
        ids, wid = tokenize_by_word(self.tok, words)
        ids, wid = ids[a:b], wid[a:b]
        # nhan gan vao SUBWORD DAU TIEN cua moi tu TRONG CUA NAY, cac subword
        # sau = IGN. Tu bi cat doi giua hai cua se duoc gan nhan o ca hai cua —
        # khong sao, day la nhan giam sat chu khong phai du doan.
        lab, seen = [], set()
        for w in wid:
            if w in seen:
                lab.append(IGN)
            else:
                seen.add(w); lab.append(wlab[w] if w < len(wlab) else IGN)
        return {"ids": ids, "lab": lab, "wid": wid.tolist(),
                "words": words, "golds": golds, "row": ri}


def collate(batch, pad_id, cls_id, sep_id):
    L = max(len(b["ids"]) for b in batch) + 2
    ids = torch.full((len(batch), L), pad_id, dtype=torch.long)
    lab = torch.full((len(batch), L), IGN, dtype=torch.long)
    att = torch.zeros((len(batch), L), dtype=torch.long)
    for i, b in enumerate(batch):
        n = len(b["ids"])
        ids[i, 0] = cls_id
        ids[i, 1:n + 1] = torch.tensor(b["ids"])
        ids[i, n + 1] = sep_id
        lab[i, 1:n + 1] = torch.tensor(b["lab"])
        att[i, :n + 2] = 1
    return ids, lab, att, batch


@torch.no_grad()
def evaluate(model, loader, device):
    """Danh gia o MUC BAI, gop du doan tu nhieu cua (QD-007).

    Mot bai bi chia thanh nhieu cua nen KHONG duoc cham diem tung cua roi lay
    trung binh — phai gop nhan ve muc tu cua ca bai roi moi tach cum tu khoa.
    O vung chong lan giua hai cua, nhan KHAC "O" duoc uu tien: mot cua nhin
    thay tu khoa con cua kia khong thi ta tin cua nhin thay.
    """
    model.eval()
    per_row = {}          # row_idx -> (wtag, words, golds)
    use_crf = getattr(model, "crf", None) is not None
    amp = getattr(model, "_use_bf16", False)
    for ids, lab, att, raw in loader:
        ids_d, att_d = ids.to(device), att.to(device)
        if amp:
            with torch.autocast("cuda", dtype=torch.bfloat16):
                logits, _ = model(ids_d, att_d)
            logits = logits.float()
        else:
            logits, _ = model(ids_d, att_d)
        if use_crf:
            mask = att_d.bool().clone()
            mask[:, 0] = True
            paths = model.crf.decode(logits, mask=mask)
            pred = np.zeros((logits.size(0), logits.size(1)), dtype=np.int64)
            for bi, pth in enumerate(paths):
                pred[bi, :len(pth)] = pth
            pred = pred[:, 1:]
        else:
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
    preds, golds = [], []
    for ri in sorted(per_row):
        wtag, words, g = per_row[ri]
        preds.append(tags_to_phrases(words, wtag))
        golds.append(g)
    return evaluate_keyphrase_lists(preds, golds)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default=None)
    ap.add_argument("--student-f1", type=float, default=None,
                    help="Key-F1 cua hoc sinh (TN-02) de doi chieu cong G1")
    # Do 2026-08-21 tren 500 bai val: 99,19% token mang nhan "O", chi 0,81%
    # mang nhan tu khoa. Cross-entropy tran tren muc mat can bang nay se day
    # mo hinh ve doan "O". Hoc sinh co CRF + co che RESCUE de song sot; giao
    # vien khong co gi ca. Trong so lop la cach bu tieu chuan. Xem LOI-004.
    ap.add_argument("--class-weight", type=float, default=0.0,
                    help="he so nhan trong so cho cac lop KHAC O "
                         "(0 = tat, dung cross-entropy tran nhu truoc)")
    # HC-009: cong G1 lan dau so lech BON yeu to cung luc (tien huan luyen,
    # CRF, RESCUE, so epoch). Co --crf de tach bach yeu to KIEN TRUC DAU RA:
    # dung DUNG lop CRF cua hoc sinh (torchcrf.CRF, transmtl/model.py:306) nen
    # phep so chi con khac nhau o tien huan luyen.
    ap.add_argument("--crf", action="store_true",
                    help="dung CRF o dau ra thay cho argmax (giong hoc sinh)")
    # QD-015: doi giao vien khi PhoBERT khong du. Do dai cua so lay TU CONFIG
    # cua mo hinh chu khong hardcode — xlm-roberta-large co 514 vi tri (=510
    # subword noi dung trong MOT cua) so voi 258 cua PhoBERT (=254).
    ap.add_argument("--model", default=F.PHOBERT_NAME,
                    help="ten PLM lam giao vien (vd xlm-roberta-large)")
    # bf16 chi de CHAY NHANH HON, khong doi thiet ke. Can cho mo hinh large:
    # xlm-roberta-large gap ~4 lan PhoBERT-base ve tham so va cua so dai gap 2.
    # LUU Y: CRF van tinh o fp32 vi logsumexp cua no khong on dinh o bf16.
    ap.add_argument("--bf16", action="store_true", help="dung bf16 cho encoder")
    ap.add_argument("--resume", default=None,
                    help="nap trong so tu checkpoint roi hoc tiep. LUU Y: trang "
                         "thai AdamW KHONG duoc luu nen momentum bat dau lai tu "
                         "0 -> thuong tut mot epoch roi moi hoi.")
    ap.add_argument("--patience", type=int, default=0,
                    help="dung som neu Key-F1 val khong cai thien sau N epoch "
                         "(0 = tat, chay du --epochs)")
    args = ap.parse_args()

    global WIN_LEN
    WIN_LEN = win_len_for(args.model)
    print(f"[model] {args.model} | cua so {WIN_LEN} subword x toi da {MAX_WINDOWS} cua")

    out = args.out or str(Path(F.CKPT_DIR) / "teacher_key.pt")
    Path(F.CKPT_DIR).mkdir(parents=True, exist_ok=True)

    model = KeyphraseTeacher(args.model).to(args.device)
    model._use_bf16 = args.bf16
    tok = model.tokenizer
    pad, cls, sep = tok.pad_token_id, tok.cls_token_id, tok.sep_token_id
    coll = lambda b: collate(b, pad, cls, sep)

    print(f"[data] nap train/val (limit={args.limit or 'khong'})...")
    tr = DataLoader(KeyDS(F.TRAIN_CSV, tok, args.limit), batch_size=args.batch_size,
                    shuffle=True, collate_fn=coll)
    va = DataLoader(KeyDS(F.VAL_CSV, tok, args.limit // 4 if args.limit else 0),
                    batch_size=args.batch_size, shuffle=False, collate_fn=coll)
    # Sau QD-007 (cua so truot) mot bai sinh ra NHIEU cua, nen day la so CUA
    # chu khong phai so bai. Ghi ro de khong doc nham thanh "du lieu tang gap doi".
    print(f"[data] train {len(tr.dataset)} cua / {len(tr.dataset.rows)} bai | "
          f"val {len(va.dataset)} cua / {len(va.dataset.rows)} bai")

    # CRF phai duoc tao TRUOC optimizer, neu khong tham so cua no khong bao gio
    # duoc cap nhat va ta se do mot lop CRF ngau nhien co dinh.
    if args.crf and args.class_weight > 0:
        # CRF thay the hoan toan CrossEntropyLoss nen trong so lop se bi bo qua
        # AM THAM. Bao loi thay vi de nguoi chay tuong minh dang dung ca hai.
        print("LOI: --crf va --class-weight khong dung chung duoc. CRF thay the "
              "CrossEntropyLoss nen trong so lop se bi bo qua am tham.\n"
              "     Chon MOT trong hai.")
        return 2

    if args.crf:
        from torchcrf import CRF
        model.crf = CRF(model.num_labels, batch_first=True).to(args.device)
        print(f"[crf] dung CRF o dau ra (giong hoc sinh) — "
              f"{sum(p.numel() for p in model.crf.parameters())} tham so")
    else:
        model.crf = None

    if args.resume:
        sd = torch.load(args.resume, map_location=args.device)
        missing, unexpected = model.load_state_dict(sd, strict=False)
        print(f"[resume] nap {args.resume} | thieu {len(missing)} | thua {len(unexpected)}")
        if missing or unexpected:
            print(f"         thieu: {missing[:4]}\n         thua : {unexpected[:4]}")

    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)

    if args.class_weight > 0:
        # Trong so nghich voi tan suat, chan tren bang --class-weight de tranh
        # nhay sang thai cuc nguoc lai (doan tu khoa khap noi -> precision sup).
        w = torch.ones(model.num_labels, device=args.device)
        w[1:] = args.class_weight
        lossf = nn.CrossEntropyLoss(ignore_index=IGN, weight=w)
        print(f"[loss] trong so lop: O=1.0, B/I/E/S={args.class_weight}")
    else:
        lossf = nn.CrossEntropyLoss(ignore_index=IGN)
        print("[loss] cross-entropy tran (khong trong so lop)")
    best = -1.0
    _no_improve = 0

    for ep in range(1, args.epochs + 1):
        model.train(); t0 = time.time(); tot = 0.0
        for n, (ids, lab, att, _) in enumerate(tr, 1):
            ids_d, att_d, lab_d = (ids.to(args.device), att.to(args.device),
                                   lab.to(args.device))
            if args.bf16:
                with torch.autocast("cuda", dtype=torch.bfloat16):
                    logits, _ = model(ids_d, att_d)
                logits = logits.float()      # CRF/CE tinh o fp32
            else:
                logits, _ = model(ids_d, att_d)
            if model.crf is not None:
                # CRF khong nhan nhan IGN(-100) va doi mask[:,0] luon True.
                mask = (lab_d != IGN) & att_d.bool()
                mask[:, 0] = True
                lab_safe = lab_d.clone()
                lab_safe[lab_d == IGN] = LABELS["O"]
                loss = -model.crf(logits, lab_safe, mask=mask,
                                  reduction="token_mean")
            else:
                loss = lossf(logits.reshape(-1, model.num_labels),
                             lab_d.reshape(-1))
            opt.zero_grad(); loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); tot += loss.item()
            if n % 200 == 0:
                print(f"    ep{ep} {n}/{len(tr)} loss {tot/n:.4f}", flush=True)
        res = evaluate(model, va, args.device)
        print(f"[ep {ep}] loss {tot/max(len(tr),1):.4f} | val Key-F1 {res['F1-score']:.4f} "
              f"(P {res['Precision']:.4f} R {res['Recall']:.4f}) | {time.time()-t0:.0f}s")
        if res["F1-score"] > best:
            best = res["F1-score"]
            _no_improve = 0
            torch.save(model.state_dict(), out)
            print(f"    luu -> {out}")
        else:
            _no_improve += 1
            if args.patience > 0 and _no_improve >= args.patience:
                print(f"[DUNG SOM] Key-F1 khong cai thien {args.patience} epoch lien tiep "
                      f"-> bao hoa. Dinh {best:.4f}.")
                break

    print(f"\n{'='*60}\nCONG G1 (YC-12) — giao vien tu khoa\n{'='*60}")
    print(f"  Key-F1 giao vien (val): {best:.4f}")
    if args.student_f1 is not None:
        print(f"  Key-F1 hoc sinh  (TN-02): {args.student_f1:.4f}")
        if best > args.student_f1:
            print(f"  ✓ QUA CONG — giao vien manh hon {best-args.student_f1:+.4f}")
        else:
            print(f"  ✗ TRUOT CONG — giao vien KHONG manh hon hoc sinh.")
            print(f"    Chung cat tu giao vien yeu hon hoc tro la vo nghia.")
            print(f"    Theo YC-12: dung huong, hoac doi giao vien (PhoBERT-large/XLM-R).")
    else:
        print("  (chay lai voi --student-f1 <so cua TN-02> de tu ket luan cong G1)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
