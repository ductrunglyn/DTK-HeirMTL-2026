#!/usr/bin/env python
"""scripts/cross_check.py — STAGE 1 buoc 2: HOC CHEO giua hai giao vien.

Cai dat B6 v2 §3. Chay SAU khi ca hai giao vien da nhiem vu huan luyen xong.

  3.1 CHAM CHEO   — giao vien A sinh y_A; giao vien B tinh log P_B(y_A | x)
                    chuan hoa theo do dai, va nguoc lai. Ca hai deu la seq2seq
                    nen phep cham nay DOI XUNG o ca hai nhiem vu — dung dieu ma
                    cap ViT5 + XLM-R khong lam duoc (XLM-R khong cham duoc van
                    ban sinh ra).
  3.2 NHAN GIA DONG THUAN — cum tu khoa ma CA HAI cung sinh ra, CA HAI cung cho
                    diem cao, va KHONG co trong nhan vang -> ung vien nhan gia.
  3.3 DONG HUAN LUYEN — ghi ra train_pseudo.csv de huan luyen tiep.

VI SAO nham vao tu khoa: TN-03c/TN-04 do duoc khoang cach giao vien-hoc sinh
nam o hai nhom rat khac nhau:
    nhom CO SAN : giao vien 0,4685 vs hoc sinh 0,6063  (giao vien KEM 0,1378)
    nhom VANG   : giao vien 0,2263 vs hoc sinh 0,0000  (hoc sinh bang 0 VI CAU TRUC)
Epoch nhieu hon di theo duong thu nhat va duong do dang can. Nhan gia dong
thuan di theo duong thu hai — no bo khuyet dung phan nhan vang thieu.

KY LUAT: nhan gia CHI sinh tren TRAIN. Sinh tren val se lam hong chinh tap dung
de chon (QD-016), va sinh tren test thi khoi phai noi.

    python scripts/cross_check.py \\
        --ckpt-a checkpoints/teacher_mt_vit5-base_key.pt \\
        --ckpt-b checkpoints/teacher_mt_bartpho-syllable_key.pt
"""
import argparse, json, sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fkd_config as F
from transmtl.evaluation import normalize_phrase
from transmtl.preprocessing import normalize_text, parse_keywords_field
from train_teacher_multitask import SEP, TIEN_TO, tach_cum

# TN-00d: top-10 chuoi nhom B2, chot TU TRAIN. Day la THE CHUYEN MUC do bien
# tap gan ("tin nong" mot minh chiem 5,9% toan bo nhan vang), khong phai cum rut
# tu bai. Dong thuan giua hai giao vien KHONG loc duoc chung vi ca hai deu hoc
# cung thoi quen do tu du lieu. Them chung lam nhan gia la day mo hinh CHOI CHI
# SO — dung dieu TN-00c da viet canh bao.
THE_CHUYEN_MUC = {
    "tin nóng", "ý kiến", "tin", "mỹ", "hồ sơ phá án",
    "tp hcm", "dân sinh", "trung quốc", "chiến sự nga – ukraine",
    "kinh tế việt nam",
}


def _tu_cua(s):
    return set(normalize_phrase(s).split())


def nap(ckpt, dev):
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    ck = torch.load(ckpt, map_location="cpu")
    ten = ck["model_name"]
    tok = AutoTokenizer.from_pretrained(ten)
    m = AutoModelForSeq2SeqLM.from_pretrained(ten)
    m.load_state_dict(ck["model"]); m.to(dev).eval()
    print(f"[nap] {ckpt} | {ten} | epoch {ck.get('epoch','?')} | best {ck.get('best',float('nan')):.4f}")
    return m, tok, ten


@torch.no_grad()
def sinh(model, tok, srcs, task, dev, bs, max_in, max_out, beams):
    ra = []
    for i in range(0, len(srcs), bs):
        x = tok([TIEN_TO[task] + s for s in srcs[i:i + bs]], max_length=max_in,
                truncation=True, padding=True, return_tensors="pt").to(dev)
        o = model.generate(**x, max_length=max_out, num_beams=beams,
                           early_stopping=(beams > 1))
        ra.extend(tok.batch_decode(o, skip_special_tokens=True))
    return ra


@torch.no_grad()
def cham(model, tok, cap, task, dev, bs, max_in, max_out):
    """log P(tgt | src) CHUAN HOA THEO DO DAI, cho tung cap (src, tgt).

    Phai chuan hoa: khong chuan hoa thi cum ngan luon duoc diem cao hon cum dai
    chi vi it token hon, va bo loc se thien vi cum mot tu.
    """
    diem = []
    for i in range(0, len(cap), bs):
        lo = cap[i:i + bs]
        x = tok([TIEN_TO[task] + s for s, _ in lo], max_length=max_in,
                truncation=True, padding=True, return_tensors="pt").to(dev)
        y = tok(text_target=[t for _, t in lo], max_length=max_out,
                truncation=True, padding=True, return_tensors="pt").to(dev)
        lab = y["input_ids"]
        out = model(**x, labels=lab)
        lp = torch.log_softmax(out.logits.float(), dim=-1)
        chon = lp.gather(-1, lab.unsqueeze(-1)).squeeze(-1)      # (B, T)
        mask = (lab != tok.pad_token_id).float()
        diem.extend(((chon * mask).sum(1) / mask.sum(1).clamp(min=1)).tolist())
    return diem


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt-a", required=True)
    ap.add_argument("--ckpt-b", required=True)
    ap.add_argument("--split", choices=["train"], default="train",
                    help="chi train — nhan gia tren val/test se lam hong tap chon (QD-016)")
    ap.add_argument("--max-in", type=int, default=1024)
    ap.add_argument("--max-out", type=int, default=64)
    ap.add_argument("--beams", type=int, default=4)
    ap.add_argument("--bs", type=int, default=16)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--percentile", type=float, default=50.0,
                    help="cum phai nam tren phan vi nay o CA HAI giao vien")
    ap.add_argument("--fold", type=int, default=None,
                    help="CHI sinh nhan gia cho fold nay. Hai checkpoint truyen vao "
                         "PHAI la mo hinh huan luyen tren PHAN BU cua fold nay (HC-012).")
    ap.add_argument("--n-folds", type=int, default=2)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    A, tokA, tenA = nap(args.ckpt_a, dev)
    B, tokB, tenB = nap(args.ckpt_b, dev)

    df = pd.read_csv(F.TRAIN_CSV)
    if args.limit:
        df = df.head(args.limit)
    if args.fold is not None:
        if args.limit:
            raise ValueError(
                '--limit cung voi --fold se lam cach chia khac voi luc huan luyen '
                '(chia_fold lay len(df)). Bo --limit khi chay cross-fitting.')
        from train_teacher_multitask import chia_fold
        # Xem ghi chu cung ten o train_teacher_multitask.py.
        g = chia_fold(len(df), args.n_folds)
        df = df[g == args.fold]
        print(f"[fold] CHI fold {args.fold}/{args.n_folds} -> {len(df)} bai "
              f"(hai checkpoint phai la mo hinh NGOAI fold nay — HC-012)")
    else:
        print("[!] CANH BAO: khong truyen --fold. Nhan gia se sinh TRONG MAU.")
        print("    HC-012 do duoc chenh lech train-val +0,1963 (23 lan nguong nhieu),")
        print("    rieng nhom VANG +0,1770. Nhan gia se chu yeu la KY UC.")
    srcs, golds, hang = [], [], []
    for idx, r in df.iterrows():
        t = normalize_text(r.get("content", ""))
        g = [normalize_phrase(k) for k in
             parse_keywords_field(r.get("cleaned_keywords", "")) if k.strip()]
        if t and g:
            srcs.append(t); golds.append(g); hang.append(idx)
    print(f"[data] {len(srcs)} bai tren TRAIN")

    print("[3.1] sinh tu ca hai giao vien...")
    raA = [tach_cum(x) for x in sinh(A, tokA, srcs, "key", dev, args.bs,
                                     args.max_in, args.max_out, args.beams)]
    raB = [tach_cum(x) for x in sinh(B, tokB, srcs, "key", dev, args.bs,
                                     args.max_in, args.max_out, args.beams)]

    # Ung vien = cum CA HAI cung sinh ra, va KHONG co trong nhan vang.
    # Tu dien cum tu khoa THAT tren toan train — dung de bat ao giac. Mot cum
    # chua tung la nhan vang o BAT KY bai nao nhieu kha nang la sinh hong
    # ("belander graham bell" thay vi "alexander graham bell"), khong phai nhan
    # vang bi thieu. Bat duoc trong lan kiem thu 2026-08-22.
    tu_dien = set()
    for g in golds:
        tu_dien.update(g)

    ung_vien, chu_so = [], []
    bo = Counter()
    for i, (a, b, g) in enumerate(zip(raA, raB, golds)):
        gs = set(g)
        tu_bai = _tu_cua(srcs[i])
        for c in (set(a) & set(b)) - gs:
            if c in THE_CHUYEN_MUC:
                bo["the chuyen muc"] += 1; continue
            # Giu neu: (a) la nhan vang that o dau do, HOAC (b) moi tu deu co
            # trong bai (nhom B1 — cum nam roi rac, TN-00c do duoc 14,4%).
            if c not in tu_dien and not _tu_cua(c) <= tu_bai:
                bo["khong co trong tu dien va khong du tu"] += 1; continue
            ung_vien.append((srcs[i], c)); chu_so.append(i)
    print(f"[3.2] {len(ung_vien)} ung vien sau khi loc "
          f"(bo: {dict(bo)})")
    if not ung_vien:
        print("  khong co ung vien nao — dung.")
        return 0

    print("[3.2] cham cheo tung cum...")
    dA = np.array(cham(A, tokA, ung_vien, "key", dev, args.bs, args.max_in, args.max_out))
    dB = np.array(cham(B, tokB, ung_vien, "key", dev, args.bs, args.max_in, args.max_out))
    nA, nB = np.percentile(dA, args.percentile), np.percentile(dB, args.percentile)
    giu = (dA >= nA) & (dB >= nB)
    print(f"  nguong phan vi {args.percentile}: A {nA:.4f} | B {nB:.4f}")
    print(f"  giu {giu.sum()} / {len(ung_vien)} ({100*giu.mean():.1f}%)")
    print(f"  tuong quan diem hai giao vien: {np.corrcoef(dA, dB)[0,1]:.4f}")

    them = {}
    for k in np.where(giu)[0]:
        them.setdefault(chu_so[k], []).append(ung_vien[k][1])

    # Ghi ra CSV moi: nhan vang + nhan gia dong thuan
    # KHONG ghi vao F.DATA_DIR — do la thu muc du lieu GOC cua nguoi dung
    # (TransMTL_OntoKG/data_split). File sinh ra phai nam trong du an nay.
    out = Path(args.out or (Path(F.RESULT_DIR).parent / "data_pseudo" / "train_pseudo.csv"))
    df2 = df.copy()
    # hang.index(idx) trong vong lap se la O(n^2) tren 19513 dong (~380 trieu
    # phep). Tra cuu bang dict thay vi quet tuyen tinh.
    vi_tri = {idx: i for i, idx in enumerate(hang)}
    cot = []
    n_them = 0
    for idx in df2.index:
        i = vi_tri.get(idx)
        if i is None:
            cot.append(df2.at[idx, "cleaned_keywords"]); continue
        tx = them.get(i, [])
        n_them += len(tx)
        cot.append(", ".join(golds[i] + tx))
    df2["cleaned_keywords"] = cot
    out.parent.mkdir(parents=True, exist_ok=True)
    df2.to_csv(out, index=False)

    tk = Counter(c for v in them.values() for c in v)
    print(f"\n[3.3] them {n_them} nhan gia vao {len(them)} bai -> {out}")
    print(f"  trung binh {n_them/max(len(them),1):.2f} nhan gia moi bai co them")
    print(f"  20 cum nhan gia hay gap nhat:")
    for c, v in tk.most_common(20):
        print(f"    {v:>5}x  {c}")
    j = Path(F.RESULT_DIR) / "TN-05_nhan_gia_dong_thuan.json"
    j.parent.mkdir(parents=True, exist_ok=True)
    j.write_text(json.dumps({"n_ung_vien": len(ung_vien), "n_giu": int(giu.sum()),
                             "n_them": n_them, "n_bai": len(them),
                             "tuong_quan": float(np.corrcoef(dA, dB)[0, 1]),
                             "hay_gap": tk.most_common(50), "args": vars(args)},
                            ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  -> {j}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
