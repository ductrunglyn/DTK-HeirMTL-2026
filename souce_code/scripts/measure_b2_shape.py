#!/usr/bin/env python
"""scripts/measure_b2_shape.py — TN-00d: nhom B2 co phai NHAN CHUYEN MUC khong?

TN-00c tach 42,5% cum "vang mat" thanh:
  B1 14,4% — moi tu deu co trong bai, chi nam roi rac  (bo sinh co copy voi toi duoc)
  B2 28,1% — thieu it nhat 1 tu khong he co trong bai   (phai sinh tu vung moi)

Nhung 62,8% cua B2 chi thieu DUNG MOT tu, va B2 bi cum 2 tu chiem qua ban. Tren
corpus tin tuc, hinh dang do goi y B2 khong phai "khai niem truu tuong" ma la
THE CHUYEN MUC do bien tap gan san ("bong da", "chung khoan", "showbiz").

Neu dung: chung den tu mot TAP NHAN DONG nho, lap lai hang nghin lan. Khi do
ca bo gan nhan BIOES lan bo sinh deu dang giai sai bai — dung cach re hon nhieu
la mot dau PHAN LOAI DA NHAN tren tap nhan tan suat cao.

Cach bac bo: neu top-N cum B2 chi phu duoc mot phan nho khoi luong B2, va duoi
dai phan bo rat dai, thi B2 KHONG phai tap nhan dong — gia thuyet nay sai.

CHI DO TREN TRAIN + VAL (A1 muc 8).
"""
import re, sys, unicodedata
from collections import Counter
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fkd_config as F
from transmtl.preprocessing import (get_word_spans, normalize_text,
                                    parse_keywords_field)

_WS = re.compile(r"\s+")
def norm(s):
    return _WS.sub(" ", unicodedata.normalize("NFC", str(s or "")).lower()).strip()

def khop_day_tu(wn, kt):
    n = len(kt)
    if n == 0 or n > len(wn): return False
    return any(wn[i:i+n] == kt for i in range(len(wn)-n+1))

out = []
for sp, path in (("train", F.TRAIN_CSV), ("val", F.VAL_CSV)):
    df = pd.read_csv(path)
    b2 = Counter(); tat_ca = Counter(); n_kw = 0
    for _, r in df.iterrows():
        text = normalize_text(r.get("content", ""))
        spans = get_word_spans(text)
        if not spans: continue
        words = [w for w, _, _ in spans] if len(spans[0]) == 3 else [x[0] for x in spans]
        golds = [k for k in parse_keywords_field(r.get("cleaned_keywords", "")) if k.strip()]
        if not words or not golds: continue
        wn = [norm(w) for w in words]; kho = set(wn)
        for kw in golds:
            k = norm(kw); kt = k.split()
            if not kt: continue
            n_kw += 1; tat_ca[k] += 1
            if khop_day_tu(wn, kt): continue
            if any(t not in kho for t in kt): b2[k] += 1

    tong_b2 = sum(b2.values()); n_uniq = len(b2)
    out.append(f"\n{'='*72}\n{sp.upper()} — {n_kw} cum vang, B2 = {tong_b2} luot ({100.0*tong_b2/max(n_kw,1):.1f}%), {n_uniq} cum DUY NHAT\n{'='*72}")
    out.append(f"  Ty le lap cua B2: {tong_b2/max(n_uniq,1):.2f} luot/cum  "
               f"(neu ~1.0 thi KHONG phai tap nhan dong)")
    acc = 0
    moc = [10, 50, 100, 500, 1000, 5000]
    xep = b2.most_common()
    out.append(f"\n  Do phu tich luy cua top-N cum B2:")
    for i, (k, v) in enumerate(xep, 1):
        acc += v
        if i in moc:
            out.append(f"    top {i:>5}: {100.0*acc/max(tong_b2,1):5.1f}% khoi luong B2  "
                       f"({100.0*i/max(n_uniq,1):.1f}% so cum duy nhat)")
    n1 = sum(1 for _, v in xep if v == 1)
    out.append(f"    cum chi xuat hien DUNG 1 LAN: {n1} / {n_uniq} = {100.0*n1/max(n_uniq,1):.1f}% so cum duy nhat, "
               f"{100.0*n1/max(tong_b2,1):.1f}% khoi luong B2")
    out.append(f"\n  30 cum B2 hay gap nhat:")
    for k, v in xep[:30]:
        out.append(f"    {v:>6}x  {k}")

txt = "\n".join(out)
print(txt)
o = Path(F.RESULT_DIR) / "TN-00d_hinh_dang_B2.txt"
o.parent.mkdir(parents=True, exist_ok=True); o.write_text(txt, encoding="utf-8")
print(f"\n  -> {o}")
