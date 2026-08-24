#!/usr/bin/env python
"""scripts/train_teacher_multitask.py — STAGE 1: mot teacher, HAI dau ra.

Nguoi dung chot 2026-08-22: moi teacher la MOT checkpoint da nhiem vu, phan
biet bang TIEN TO nhiem vu trong dau vao. Dung nghia den cua "moi model teacher
deu cho ra 2 dau ra", va hop voi Stage 2 ("moi teacher chi tra ra 1 dau ra" —
ham y no tung co 2).

    "tom tat: <bai>"  -> ban tom tat
    "tu khoa: <bai>"  -> cum ; cum ; cum

Moi epoch danh gia CA HAI nhiem vu tren val va luu HAI checkpoint rieng — dinh
cua hai nhiem vu thuong khong roi vao cung mot epoch. Dung y nguoi dung:
"danh gia tren val de chon ra trong so cho tung nhiem vu tot nhat cua tung
model teacher". Chi chon tren VAL, khong cham TEST (QD-016).

Moc doi chieu don nhiem vu (de biet chia se giup hay gay nhieu loan):
    BARTpho x tu khoa, don nhiem vu = 0,3662  (TN-03c)
    ViT5    x tom tat, don nhiem vu = 0,3839  (TN-03)

Giai ma luc theo doi tung epoch dung GREEDY cho re; checkpoint duoc chon xong
moi do lai bang beam tren TOAN BO val. Ghi ro vi day la danh doi co the anh
huong den viec chon epoch.

    python scripts/train_teacher_multitask.py --model vinai/bartpho-syllable
    python scripts/train_teacher_multitask.py --model VietAI/vit5-base
"""
import argparse, json, random, sys, time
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
TIEN_TO = {"sum": "tom tat: ", "key": "tu khoa: "}

# Moc: TransMTL_v2 CONG BO cua nguoi dung (khong phai so tai lap cua Claude).
# Ban tai lap TN-02 3 seed cho 0,4378 — lech +0,0047, trong dai nhieu 0,0085.
# LOI-011: truoc day dung 0,3108/0,4331 — do la so CONG BO cua TransMTL_v2 tren
# tap TEST — de cham diem giao vien tren tap VAL. So sanh cheo tap.
# Chon mo hinh o Stage 1 danh gia tren VAL, nen moc phai la hoc sinh tren VAL.
# Hoc sinh, 3 seed (42/43/44), cung val.csv 6504 bai, cung ham do:
#   VAL   R-L  0,3124 / 0,3032 / 0,3022  -> TB 0,3059 (std 0,0057)
#   VAL   Key  0,4403 / 0,4357 / 0,4432  -> TB 0,4397 (std 0,0038)
#   TEST  R-L  0,3124 / 0,3016 / 0,3028  -> TB 0,3056 (std 0,0059)  <- QD-012
#   TEST  Key  0,4297 / 0,4370 / 0,4467  -> TB 0,4378 (std 0,0085)  <- QD-012
HS_ROUGEL, HS_KEYF1 = 0.3059, 0.4397          # hoc sinh tren VAL (TB 3 seed)
HS_VAL_MAX = (0.3124, 0.4432)                 # seed tot nhat, de khong bi cho la chon so de
HS_TEST_CONGBO = (0.3108, 0.4331)             # TransMTL_v2 cong bo — CHI dung cho bao cao TEST cuoi
NHIEU_ROUGEL, NHIEU_KEYF1 = 0.0059, 0.0085     # QD-012, doc kem QD-017
DON_NHIEM = {"sum": 0.3839, "key": 0.3662}      # TN-03 / TN-03c


def chia_fold(n, n_folds, seed=12345):
    """Chia n bai thanh n_folds phan, TAT DINH va GIONG NHAU giua moi giao vien.

    HC-012: giao vien nho train rat nhieu (TRAIN 0,5713 vs VAL 0,3750, chenh 23
    lan nguong nhieu). Nhan gia sinh TRONG MAU se chu yeu la ky uc chu khong
    phai tri thuc. Cross-fitting bat buoc: fit tren phan bu cua fold k, roi chi
    sinh nhan gia CHO fold k.

    Phai tat dinh va dung chung cho ca hai giao vien, neu khong thi mot bai co
    the nam trong mau cua giao vien nay va ngoai mau cua giao vien kia — dong
    thuan luc do khong con nghia gi.
    """
    rng = np.random.RandomState(seed)
    return rng.randint(0, n_folds, size=n)


class MultiDS(Dataset):
    """Moi bai sinh ra HAI vi du — mot cho moi nhiem vu."""

    def __init__(self, csv, limit=0, chi_task=None, fold=None, n_folds=2,
                 lay_trong_fold=False):
        df = pd.read_csv(csv)
        if limit:
            df = df.head(limit)
        if fold is not None:
            if limit:
                raise ValueError(
                    '--limit cung voi --fold se lam cach chia khac voi cross_check.py '
                    '(chia_fold lay len(df)). Bo --limit khi chay cross-fitting.')
        # chia_fold lay len(df) lam dau vao. Neu lan huan luyen va lan sinh
        # nhan gia dung so bai KHAC NHAU (vi --limit) thi cach chia am tham
        # khac nhau -> cross-fitting mat tac dung ma khong co gi bao.
        # Chan bang cach bat loi ngay.
            g = chia_fold(len(df), n_folds)
            df = df[g == fold] if lay_trong_fold else df[g != fold]
            print(f"  [fold] fold={fold}/{n_folds} "
                  f"{'TRONG' if lay_trong_fold else 'NGOAI'} -> {len(df)} bai")
        self.mau = []                       # (task, src_co_tien_to, tgt)
        self.theo_task = {"sum": [], "key": []}   # chi so, de danh gia rieng
        self.goc = {"sum": [], "key": []}         # (src_tho, gold)
        for _, r in df.iterrows():
            text = normalize_text(r.get("content", ""))
            if not text:
                continue
            if chi_task in (None, "sum"):
                s = normalize_text(r.get("summary", ""))
                if s:
                    self.theo_task["sum"].append(len(self.mau))
                    self.mau.append(("sum", TIEN_TO["sum"] + text, s))
                    self.goc["sum"].append((text, s))
            if chi_task in (None, "key"):
                g = [normalize_phrase(k) for k in
                     parse_keywords_field(r.get("cleaned_keywords", "")) if k.strip()]
                if g:
                    self.theo_task["key"].append(len(self.mau))
                    self.mau.append(("key", TIEN_TO["key"] + text, SEP.join(g)))
                    self.goc["key"].append((text, g))

    def __len__(self):
        return len(self.mau)

    def __getitem__(self, i):
        _, s, t = self.mau[i]
        return s, t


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
def danh_gia(model, tok, ds, task, dev, bs, max_in, max_out, beams, limit):
    model.eval()
    cap = ds.goc[task]
    n = len(cap) if not limit else min(limit, len(cap))
    src = [c[0] for c in cap[:n]]
    gold = [c[1] for c in cap[:n]]
    ra = []
    for i in range(0, n, bs):
        x = tok([TIEN_TO[task] + s for s in src[i:i + bs]], max_length=max_in,
                truncation=True, padding=True, return_tensors="pt").to(dev)
        o = model.generate(**x, max_length=max_out, num_beams=beams,
                           early_stopping=(beams > 1))
        ra.extend(tok.batch_decode(o, skip_special_tokens=True))
    if task == "sum":
        kq = evaluate_summaries(ra, gold)
        kq["novel"] = evaluate_novel_ngrams(ra, src)      # HC-008
        return kq["ROUGEL"], kq
    kq = evaluate_keyphrase_full([tach_cum(t) for t in ra], gold, src)
    return kq["micro"]["F1-score"], kq


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--epochs", type=int, default=5)
    ap.add_argument("--bs", type=int, default=2)
    ap.add_argument("--accum", type=int, default=8)
    ap.add_argument("--lr", type=float, default=3e-5)
    ap.add_argument("--max-in", type=int, default=1024)
    ap.add_argument("--max-out-sum", type=int, default=160)
    ap.add_argument("--max-out-key", type=int, default=64)
    ap.add_argument("--eval-beams", type=int, default=1, help="1 = greedy, cho re")
    ap.add_argument("--eval-bs", type=int, default=16)
    ap.add_argument("--eval-limit", type=int, default=2000)
    ap.add_argument("--patience", type=int, default=2)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--bf16", action="store_true")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--fold", type=int, default=None,
                    help="huan luyen tren PHAN BU cua fold nay (cross-fitting, HC-012)")
    ap.add_argument("--n-folds", type=int, default=2)
    ap.add_argument("--nhe", action="store_true",
                    help="Khong luu optimizer (ckpt nho 3 lan). Tu bat khi co --fold: "
                         "mo hinh fold dung MOT lan de sinh nhan gia roi bo, khong bao gio "
                         "resume, va cross_check.py chi doc ck['model'] (LOI-009).")
    ap.add_argument("--tag", default=None)
    ap.add_argument("--train-csv", default=None,
                    help="BUOC 3: tro toi data_pseudo/train_pseudo.csv de huan luyen "
                         "giao vien cuoi tren nhan vang + nhan gia ngoai mau.")
    args = ap.parse_args()

    random.seed(args.seed); np.random.seed(args.seed); torch.manual_seed(args.seed)
    from transformers import (AutoModelForSeq2SeqLM, AutoTokenizer,
                              get_linear_schedule_with_warmup)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tag = args.tag or (args.model.split("/")[-1] +
                       (f"_fold{args.fold}" if args.fold is not None else ""))
    nhe = args.nhe or (args.fold is not None)   # LOI-009
    if nhe:
        print("[ckpt] NHE: khong luu optimizer (ckpt nho ~3 lan). "
              "Mo hinh fold dung mot lan, khong resume.", flush=True)
    tok = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForSeq2SeqLM.from_pretrained(args.model).to(dev)
    print(f"[{tag}] {sum(p.numel() for p in model.parameters())/1e6:.1f}M | {dev} | "
          f"DA NHIEM VU, tien to {list(TIEN_TO.values())}", flush=True)

    TRAIN = args.train_csv or F.TRAIN_CSV
    if args.train_csv:
        print(f"[data] BUOC 3 — huan luyen tren {TRAIN}", flush=True)
        if args.fold is not None:
            raise ValueError("--train-csv (buoc 3) khong di cung --fold (buoc 1).")
    tr = MultiDS(TRAIN, args.limit, fold=args.fold, n_folds=args.n_folds)
    va = MultiDS(F.VAL_CSV, args.limit)
    print(f"[data] train {len(tr)} vi du ({len(tr.theo_task['sum'])} sum + "
          f"{len(tr.theo_task['key'])} key) | val sum {len(va.goc['sum'])} "
          f"key {len(va.goc['key'])}", flush=True)

    max_out = max(args.max_out_sum, args.max_out_key)
    dl = DataLoader(tr, batch_size=args.bs, shuffle=True, num_workers=2,
                    collate_fn=make_collate(tok, args.max_in, max_out))
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    total = (len(dl) // args.accum + 1) * args.epochs
    sch = get_linear_schedule_with_warmup(opt, int(0.06 * total), total)
    amp = torch.bfloat16 if args.bf16 else None

    ck = {t: Path(F.CKPT_DIR) / f"teacher_mt_{tag}_{t}.pt" for t in ("sum", "key")}
    ck["sum"].parent.mkdir(parents=True, exist_ok=True)
    best = {"sum": -1.0, "key": -1.0}
    best_ep = {"sum": 0, "key": 0}
    khong_cai_thien, lich_su = 0, []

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
            if i % 2000 == 0:
                print(f"    ep{ep} {i}/{len(dl)} loss {run/i:.4f}", flush=True)

        print(f"[ep {ep}] loss {run/max(len(dl),1):.4f} | huan luyen {time.time()-t0:.0f}s", flush=True)
        ghi = {"epoch": ep}
        co_cai_thien = False
        for task, mo in (("sum", args.max_out_sum), ("key", args.max_out_key)):
            chinh, kq = danh_gia(model, tok, va, task, dev, args.eval_bs,
                                 args.max_in, mo, args.eval_beams, args.eval_limit)
            ghi[task] = {"chinh": chinh, "kq": kq}
            moc = HS_ROUGEL if task == "sum" else HS_KEYF1
            nh = NHIEU_ROUGEL if task == "sum" else NHIEU_KEYF1
            d = chinh - moc
            trang = ("HOA" if abs(d) < nh else ("VUOT" if d > 0 else "kem"))
            print(f"  [{task}] {chinh:.4f} | student v2 {moc:.4f} ({d:+.4f} {trang}) | "
                  f"don nhiem vu {DON_NHIEM[task]:.4f} ({chinh-DON_NHIEM[task]:+.4f})", flush=True)
            if task == "sum":
                nv = kq["novel"]
                print("      n-gram moi: " + " | ".join(f"{k} {v:.4f}" for k, v in nv.items())
                      + "   <- HC-008", flush=True)
            else:
                print("      " + in_bang_tu_khoa(kq).replace("\n", "\n  "), flush=True)
            if chinh > best[task]:
                best[task], best_ep[task], co_cai_thien = chinh, ep, True
                goi = {"model": model.state_dict(), "best": chinh, "epoch": ep,
                       "task": task, "model_name": args.model}
                if not nhe:
                    goi["optimizer"] = opt.state_dict()   # LOI-005 (de resume duoc)
                torch.save(goi, ck[task])
                print(f"      -> luu {ck[task].name}", flush=True)
        lich_su.append(ghi)

        # Dung som khi CA HAI nhiem vu deu khong cai thien.
        khong_cai_thien = 0 if co_cai_thien else khong_cai_thien + 1
        if khong_cai_thien >= args.patience:
            print(f"[DUNG SOM] ca hai nhiem vu khong cai thien {args.patience} epoch.", flush=True)
            break

    print("\n" + "=" * 70)
    print(f"STAGE 1 — {tag} (truoc hoc cheo)")
    for task in ("sum", "key"):
        moc = HS_ROUGEL if task == "sum" else HS_KEYF1
        nh = NHIEU_ROUGEL if task == "sum" else NHIEU_KEYF1
        d = best[task] - moc
        trang = "HOA" if abs(d) < nh else ("✓ VUOT" if d > 0 else "✗ kem")
        print(f"  {task:<4} dinh {best[task]:.4f} (epoch {best_ep[task]}) | "
              f"student v2 {moc:.4f} | {d:+.4f} {trang} | "
              f"don nhiem vu {DON_NHIEM[task]:.4f} ({best[task]-DON_NHIEM[task]:+.4f})")
    print("  Chon tren val, giai ma GREEDY. Checkpoint da chon phai do lai bang")
    print("  beam tren TOAN BO val truoc khi bao cao (do nhay subset ~0,019).")
    print("=" * 70, flush=True)

    j = Path(F.RESULT_DIR) / f"TN-04_stage1_{tag}.json"
    j.parent.mkdir(parents=True, exist_ok=True)
    j.write_text(json.dumps({"best": best, "best_ep": best_ep, "lich_su": lich_su,
                             "args": vars(args)}, ensure_ascii=False, indent=2,
                            default=float), encoding="utf-8")
    print(f"  -> {j}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
