#!/usr/bin/env python
"""scripts/measure_label_coverage.py — TN-00b: do do PHU cua nhan tu khoa vang.

Cau hoi: bao nhieu phan tram tu khoa vang thuc su TON TAI trong van ban, o dang
ma mot mo hinh gan nhan BIOES co the xuat ra duoc?

Vi sao quan trong. Hoc sinh TransMTL va giao vien deu la bo gan nhan BIOES tren
chuoi token: chung chi co the danh dau MOT DAY TU LIEN TIEP co san trong bai.
Cum tu khoa nao khong ton tai duoi dang do thi KHONG MO HINH NAO trong kien
truc nay xuat ra duoc — ke ca mo hinh hoan hao. Do la tran cung cua Recall, va
moi con so Key-F1 phai duoc doc trong tuong quan voi tran do.

Do BON muc do chat khac nhau, vi chung cho ra nhung con so rat khac:

  1. chuoi con tho        — khop chuoi ky tu trong van ban da chuan hoa
  2. chuoi TU lien tiep   — khop tren LUOI TU (dung thu mo hinh BIOES thay)
  3. muc 2, va nam tron trong LEN_IN=512 token BPE dau cua HOC SINH (QD-004)
  4. muc 2, sau khi bo dau — noi long chuan hoa, de biet bao nhieu phan mat
                             chi vi khac dau/hoa thuong

Muc 2 la con so PHAI dung khi noi ve tran cua kien truc. Muc 1 rong hon vi mot
chuoi con co the cat ngang giua tu ("hoc sinh" khop trong "sinh hoc sinh hoc").

    python scripts/measure_label_coverage.py --split train val test
"""
import argparse
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import conf as cfg
import fkd_config as F
from transmtl.preprocessing import (get_word_spans, normalize_text,
                                    parse_keywords_field)

_WS = re.compile(r"\s+")
_DAU = re.compile(r"[̀-ͯ]")


def norm(s: str) -> str:
    return _WS.sub(" ", unicodedata.normalize("NFC", str(s or "")).lower()).strip()


def bo_dau(s: str) -> str:
    return _DAU.sub("", unicodedata.normalize("NFD", s))


def khop_day_tu(words_norm, kt):
    """Cum kt (list tu) co xuat hien duoi dang DAY TU LIEN TIEP khong."""
    n = len(kt)
    if n == 0 or n > len(words_norm):
        return -1
    for i in range(len(words_norm) - n + 1):
        if words_norm[i:i + n] == kt:
            return i
    return -1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", nargs="+", default=["train", "val", "test"])
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    paths = {"train": F.TRAIN_CSV, "val": F.VAL_CSV, "test": F.TEST_CSV}
    out_lines = []

    # Dung DUNG tokenizer BPE 40k cua hoc sinh — neu uoc luong bang so tu thi
    # muc 3 se sai theo huong lac quan.
    from tokenizers import ByteLevelBPETokenizer
    tdir = Path(__file__).resolve().parent.parent / "vocab_subword"
    tok = ByteLevelBPETokenizer(str(tdir / "vocab.json"), str(tdir / "merges.txt"))
    print(f"[tokenizer] BPE 40k cua hoc sinh tu {tdir} | LEN_IN={cfg.LEN_IN}")

    for sp in args.split:
        df = pd.read_csv(paths[sp])
        if args.limit:
            df = df.head(args.limit)

        n_kw = 0
        c_sub = c_word = c_512 = c_nodau = 0
        n_bai = 0
        do_dai = Counter()
        dai_khop = Counter()
        kw_moi_bai = []

        for _, r in df.iterrows():
            text = normalize_text(r.get("content", ""))
            spans = get_word_spans(text)
            words = [w for w, _, _ in spans] if spans and len(spans[0]) == 3 \
                    else [x[0] for x in spans]
            if not words:
                continue
            golds = [k for k in parse_keywords_field(r.get("cleaned_keywords", ""))
                     if k.strip()]
            if not golds:
                continue
            n_bai += 1
            kw_moi_bai.append(len(golds))

            wn = [norm(w) for w in words]
            wn_nd = [bo_dau(w) for w in wn]
            tn = norm(text)
            # So tu ma hoc sinh THAT SU doc: token hoa TUNG TU bang dung BPE 40k
            # cua hoc sinh, cong don cho toi khi cham nguong LEN_IN.
            # (Truoc 2026-08-21 dong nay dat = len(wn), khien muc 3 trung khit
            #  muc 2 mot cach vo nghia. Xem phan "Hieu chinh" cua TN-00b.)
            n_word_512, _acc = 0, 0
            for w in words:
                _acc += max(1, len(tok.encode(w).ids))
                if _acc > cfg.LEN_IN:
                    break
                n_word_512 += 1

            for kw in golds:
                k = norm(kw)
                kt = k.split()
                n_kw += 1
                do_dai[len(kt)] += 1

                if k and k in tn:
                    c_sub += 1
                pos = khop_day_tu(wn, kt)
                if pos >= 0:
                    c_word += 1
                    dai_khop[len(kt)] += 1
                    if pos + len(kt) <= n_word_512:
                        c_512 += 1
                if pos < 0 and khop_day_tu(wn_nd, [bo_dau(x) for x in kt]) >= 0:
                    c_nodau += 1

        def pct(x):
            return 100.0 * x / max(n_kw, 1)

        out_lines.append(f"\n{'='*70}\n{sp.upper()} — {n_bai} bai co nhan, {n_kw} cum tu khoa vang\n{'='*70}")
        out_lines.append(f"  trung binh {np.mean(kw_moi_bai):.2f} cum/bai (p50 {np.percentile(kw_moi_bai,50):.0f}, p95 {np.percentile(kw_moi_bai,95):.0f})")
        out_lines.append(f"\n  {'Muc do chat':<44}{'so cum':>9}{'%':>8}")
        out_lines.append("  " + "-"*61)
        out_lines.append(f"  {'1. khop chuoi con tho (ky tu)':<44}{c_sub:>9}{pct(c_sub):>7.1f}%")
        out_lines.append(f"  {'2. khop DAY TU lien tiep  <- TRAN THAT SU':<44}{c_word:>9}{pct(c_word):>7.1f}%")
        out_lines.append(f"  {'3. muc 2, trong 512 token BPE dau (hoc sinh)':<44}{c_512:>9}{pct(c_512):>7.1f}%")
        out_lines.append(f"  {'   + cuu them duoc neu BO DAU':<44}{c_nodau:>9}{pct(c_nodau):>7.1f}%")
        out_lines.append(f"\n  -> {pct(n_kw - c_word):.1f}% cum tu khoa vang KHONG the duoc xuat ra")
        out_lines.append(f"     boi bat ky mo hinh gan nhan BIOES nao, ke ca mo hinh hoan hao.")
        out_lines.append(f"\n  Ty le khop theo do dai cum:")
        for L in sorted(do_dai):
            if do_dai[L] < 20:
                continue
            out_lines.append(f"    {L} tu: {dai_khop[L]:>6}/{do_dai[L]:<6} = {100.0*dai_khop[L]/do_dai[L]:5.1f}%")

    txt = "\n".join(out_lines)
    print(txt)
    out = Path(F.RESULT_DIR) / "TN-00b_do_phu_nhan.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(txt, encoding="utf-8")
    print(f"\n  -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
