#!/usr/bin/env python
"""scripts/measure_absent_type.py — TN-00c: mo xe 42,5% cum tu khoa "vang mat".

TN-00b do duoc: chi 57,5% cum tu khoa vang ton tai duoi dang DAY TU LIEN TIEP,
tuc 42,5% nam ngoai tam voi cua moi bo gan nhan BIOES. Nhung con so 42,5% do
gop chung hai thu rat khac nhau, va su khac nhau do quyet dinh viec co nen doi
kien truc hoc sinh sang SINH tu khoa hay khong:

  (a) MOI TU cua cum deu co trong bai, chi la nam roi rac / sai thu tu.
      -> bo giai ma pointer-generator CO SAN cua hoc sinh chi can COPY roi noi
         lai. Khong can sinh tu vung moi. Day la phan sinh tu khoa co the an.

  (b) Cum chua it nhat mot tu KHONG he xuat hien trong bai.
      -> phai sinh tu moi that su. Trong van lieu keyphrase generation tieng
         Anh, day la phan F1 gan nhu bang 0.

Neu (a) chiem phan lon 42,5% thi doi sang sinh tu khoa la co co so. Neu (b)
chiem phan lon thi trần chi la ao — doi kien truc cung khong lay lai duoc.

CHI DO TREN TRAIN + VAL. Quyet dinh kien truc khong duoc phep nhin tap test
(A1 muc 8). TN-00b da cham test mot lan va da ghi C2; khong cham lai o day.

    python scripts/measure_absent_type.py
"""
import re, sys, unicodedata
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import conf as cfg
import fkd_config as F
from transmtl.preprocessing import (get_word_spans, normalize_text,
                                    parse_keywords_field)

_WS = re.compile(r"\s+")

def norm(s):
    return _WS.sub(" ", unicodedata.normalize("NFC", str(s or "")).lower()).strip()

def khop_day_tu(wn, kt):
    n = len(kt)
    if n == 0 or n > len(wn):
        return False
    return any(wn[i:i+n] == kt for i in range(len(wn)-n+1))

def la_day_con(wn, kt):
    """kt xuat hien theo DUNG THU TU nhung cho phep chen tu khac o giua."""
    it = iter(wn)
    return all(any(w == k for w in it) for k in kt)

def main():
    tong = {}
    for sp, path in (("train", F.TRAIN_CSV), ("val", F.VAL_CSV)):
        df = pd.read_csv(path)
        n_kw = 0
        c_lien_tiep = c_day_con = c_du_tu = c_thieu_tu = 0
        thieu_bao_nhieu = Counter()
        dai_cua_a = Counter(); dai_cua_b = Counter()
        for _, r in df.iterrows():
            text = normalize_text(r.get("content", ""))
            spans = get_word_spans(text)
            if not spans:
                continue
            words = [w for w, _, _ in spans] if len(spans[0]) == 3 else [x[0] for x in spans]
            golds = [k for k in parse_keywords_field(r.get("cleaned_keywords", "")) if k.strip()]
            if not words or not golds:
                continue
            wn = [norm(w) for w in words]
            kho = set(wn)
            for kw in golds:
                kt = norm(kw).split()
                if not kt:
                    continue
                n_kw += 1
                if khop_day_tu(wn, kt):
                    c_lien_tiep += 1
                    continue
                thieu = [t for t in kt if t not in kho]
                if not thieu:
                    c_du_tu += 1
                    dai_cua_a[len(kt)] += 1
                    if la_day_con(wn, kt):
                        c_day_con += 1
                else:
                    c_thieu_tu += 1
                    dai_cua_b[len(kt)] += 1
                    thieu_bao_nhieu[len(thieu)] += 1
        tong[sp] = dict(n_kw=n_kw, lien_tiep=c_lien_tiep, du_tu=c_du_tu,
                        day_con=c_day_con, thieu_tu=c_thieu_tu,
                        thieu_bn=thieu_bao_nhieu, dai_a=dai_cua_a, dai_b=dai_cua_b)

    out = []
    for sp, d in tong.items():
        n = max(d["n_kw"], 1)
        p = lambda x: 100.0 * x / n
        vang = d["du_tu"] + d["thieu_tu"]
        out.append(f"\n{'='*72}\n{sp.upper()} — {d['n_kw']} cum tu khoa vang\n{'='*72}")
        out.append(f"  {'Phan loai':<50}{'so cum':>9}{'%':>8}")
        out.append("  " + "-"*67)
        out.append(f"  {'A. khop DAY TU LIEN TIEP (BIOES lam duoc)':<50}{d['lien_tiep']:>9}{p(d['lien_tiep']):>7.1f}%")
        out.append(f"  {'B. VANG MAT — tong':<50}{vang:>9}{p(vang):>7.1f}%")
        out.append(f"  {'   B1. moi tu DEU co trong bai, chi nam roi rac':<50}{d['du_tu']:>9}{p(d['du_tu']):>7.1f}%")
        out.append(f"  {'       trong do dung THU TU (chi bi chen giua)':<50}{d['day_con']:>9}{p(d['day_con']):>7.1f}%")
        out.append(f"  {'   B2. co it nhat 1 tu KHONG HE co trong bai':<50}{d['thieu_tu']:>9}{p(d['thieu_tu']):>7.1f}%")
        if vang:
            out.append(f"\n  Trong rieng phan vang mat: B1 = {100.0*d['du_tu']/vang:.1f}%  |  B2 = {100.0*d['thieu_tu']/vang:.1f}%")
        out.append(f"\n  TRAN cua bo gan nhan BIOES        : {p(d['lien_tiep']):5.1f}%")
        out.append(f"  TRAN cua bo SINH chi dung COPY     : {p(d['lien_tiep']+d['du_tu']):5.1f}%   (+{p(d['du_tu']):.1f} diem)")
        out.append(f"  TRAN cua bo SINH co tu vung tu do  : 100.0%")
        out.append(f"\n  B2 thieu bao nhieu tu: " + ", ".join(f"{k} tu: {v}" for k, v in sorted(d["thieu_bn"].items())[:6]))
        out.append(f"  Do dai cum trong B1  : " + ", ".join(f"{k}:{v}" for k, v in sorted(d["dai_a"].items())[:8]))
        out.append(f"  Do dai cum trong B2  : " + ", ".join(f"{k}:{v}" for k, v in sorted(d["dai_b"].items())[:8]))

    txt = "\n".join(out)
    print(txt)
    o = Path(F.RESULT_DIR) / "TN-00c_phan_loai_vang_mat.txt"
    o.parent.mkdir(parents=True, exist_ok=True)
    o.write_text(txt, encoding="utf-8")
    print(f"\n  -> {o}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
