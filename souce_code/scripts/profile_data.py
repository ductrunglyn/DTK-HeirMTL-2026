"""Data profiling cho B1 — KHÔNG phải mã mô hình.
Đo: (1) phân bố độ dài token, (2) tỉ lệ từ khoá vàng xuất hiện trong content/summary.
Dùng đúng tokenizer BPE 40k đã cố định của TransMTL.
"""
import sys, re, csv, unicodedata
import numpy as np
import pandas as pd

sys.path.insert(0, "/home/hoangtrung/hdtrungoi/TransMTL_OntoKG")
from tokenizers import ByteLevelBPETokenizer

TOKDIR = "/home/hoangtrung/hdtrungoi/TransMTL_OntoKG/vocab_subword"
tok = ByteLevelBPETokenizer(f"{TOKDIR}/vocab.json", f"{TOKDIR}/merges.txt")

csv.field_size_limit(10**9)


def norm(s):
    s = unicodedata.normalize("NFC", str(s or ""))
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s


def parse_kws(field):
    s = str(field or "").strip()
    if not s or s.lower() == "nan":
        return []
    # thử các dấu phân cách phổ biến
    if s.startswith("[") and s.endswith("]"):
        s = s[1:-1]
    parts = re.split(r"[;,]|\|", s)
    out = []
    for p in parts:
        p = p.strip().strip("'\"[]")
        if p:
            out.append(p)
    return out


def pct(a, ps=(50, 75, 90, 95, 99)):
    return {f"p{p}": float(np.percentile(a, p)) for p in ps}


for split in ["train", "test"]:
    path = f"/home/hoangtrung/hdtrungoi/TransMTL_OntoKG/data_split/{split}.csv"
    df = pd.read_csv(path)
    n = len(df)

    clen, slen, nkw = [], [], []
    kw_in_content = kw_total = 0
    kw_in_content_512 = 0
    kw_in_summary = 0
    art_any_kw_in_sum = 0

    for _, row in df.iterrows():
        content = norm(row.get("content", ""))
        summary = norm(row.get("summary", ""))

        enc_c = tok.encode(content)
        enc_s = tok.encode(summary)
        clen.append(len(enc_c.tokens))
        slen.append(len(enc_s.tokens))

        # phần content nằm trong 512 token đầu (theo offset ký tự)
        if len(enc_c.offsets) > 512:
            cut_char = enc_c.offsets[511][1]
        else:
            cut_char = len(content)
        content_512 = content[:cut_char]

        kws = parse_kws(row.get("cleaned_keywords", ""))
        nkw.append(len(kws))
        hit_sum_this = False
        for kw in kws:
            k = norm(kw)
            if not k:
                continue
            kw_total += 1
            if k in content:
                kw_in_content += 1
            if k in content_512:
                kw_in_content_512 += 1
            if k in summary:
                kw_in_summary += 1
                hit_sum_this = True
        if hit_sum_this:
            art_any_kw_in_sum += 1

    print(f"\n{'='*70}\n{split}.csv — {n} bài\n{'='*70}")
    print(f"Độ dài content (token BPE): mean {np.mean(clen):7.1f} | " + " ".join(
        f"{k} {v:.0f}" for k, v in pct(clen).items()))
    print(f"   > 512 token (bị cắt)   : {100*np.mean(np.array(clen) > 512):5.1f}% bài")
    print(f"   < 512 (phải padding)   : {100*np.mean(np.array(clen) < 512):5.1f}% bài | "
          f"lãng phí trung bình {np.mean(np.clip(512-np.array(clen),0,None)):.0f} vị trí/bài "
          f"({100*np.mean(np.clip(512-np.array(clen),0,None))/512:.0f}% chiều dài)")
    print(f"Độ dài summary (token BPE): mean {np.mean(slen):7.1f} | " + " ".join(
        f"{k} {v:.0f}" for k, v in pct(slen).items()))
    print(f"   > 128 token (bị cắt)   : {100*np.mean(np.array(slen) > 128):5.1f}% bài")
    print(f"Số từ khoá/bài            : mean {np.mean(nkw):5.2f} | " + " ".join(
        f"{k} {v:.0f}" for k, v in pct(nkw, (50, 90, 99)).items()))
    print(f"\nTỔNG SỐ TỪ KHOÁ VÀNG      : {kw_total}")
    print(f"  có mặt trong content     : {100*kw_in_content/max(kw_total,1):5.1f}%")
    print(f"  có mặt trong 512 token   : {100*kw_in_content_512/max(kw_total,1):5.1f}%  "
          f"<-- TRẦN RECALL của nhánh từ khoá")
    print(f"  có mặt trong SUMMARY     : {100*kw_in_summary/max(kw_total,1):5.1f}%  "
          f"<-- tiền đề của cơ chế kiểm tra chéo")
    print(f"  bài có >=1 từ khoá trong summary: {100*art_any_kw_in_sum/n:5.1f}%")
