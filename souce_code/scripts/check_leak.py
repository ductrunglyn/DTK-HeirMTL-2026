"""Kiem tra ro ri giua cac tap — cho B3.
1. article_id trung nhau
2. noi dung trung/gan trung (bao VN hay dang lai tin cua nhau)
3. phan bo thoi gian (ro ri theo thoi gian)
"""
import re, csv, hashlib, unicodedata
from collections import Counter
import pandas as pd

csv.field_size_limit(10**9)
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import fkd_config as _F
BASE = _F.DATA_DIR

dfs = {s: pd.read_csv(f"{BASE}/{s}.csv") for s in ["train", "val", "test"]}


def norm(s):
    s = unicodedata.normalize("NFC", str(s or "")).lower()
    return re.sub(r"[^\w\s]", " ", re.sub(r"\s+", " ", s)).strip()


# ---------- 1. article_id ----------
ids = {s: set(d["article_id"].astype(str)) for s, d in dfs.items()}
print("=== 1. Giao nhau article_id ===")
for a, b in [("train", "val"), ("train", "test"), ("val", "test")]:
    print(f"  {a} & {b}: {len(ids[a] & ids[b])}")

# ---------- 2. trung noi dung ----------
print("\n=== 2. Trung noi dung ===")
# hash toan van
full = {s: {} for s in dfs}
# hash 300 ky tu dau (bat bai dang lai co sua tit/sapo)
head = {s: {} for s in dfs}
for s, d in dfs.items():
    for _, r in d.iterrows():
        c = norm(r.get("content", ""))
        if not c:
            continue
        full[s].setdefault(hashlib.md5(c.encode()).hexdigest(), []).append(str(r["article_id"]))
        if len(c) >= 300:
            head[s].setdefault(hashlib.md5(c[:300].encode()).hexdigest(), []).append(str(r["article_id"]))

for name, H in [("toan van", full), ("300 ky tu dau", head)]:
    print(f"  -- Trung {name} --")
    for s in dfs:
        dup_in = sum(len(v) - 1 for v in H[s].values() if len(v) > 1)
        print(f"     trong noi bo {s:5s}: {dup_in} ban ghi thua")
    for a, b in [("train", "val"), ("train", "test"), ("val", "test")]:
        cross = set(H[a]) & set(H[b])
        n = sum(len(H[b][k]) for k in cross)
        flag = "  <<< RO RI" if n > 0 else ""
        print(f"     {a} & {b}: {len(cross)} nhom / {n} bai ben {b}{flag}")

# ---------- 3. thoi gian ----------
print("\n=== 3. Phan bo thoi gian (publish_time) ===")
for s, d in dfs.items():
    t = pd.to_datetime(d["publish_time"], errors="coerce", format="mixed")
    ok = t.notna().sum()
    if ok:
        print(f"  {s:5s}: {t.min()} -> {t.max()}  (parse duoc {ok}/{len(d)})")
    else:
        print(f"  {s:5s}: khong parse duoc publish_time")

# ---------- 4. topic ----------
print("\n=== 4. Phan bo topic (5 lop dau) ===")
for s, d in dfs.items():
    if "topic" in d.columns:
        c = Counter(d["topic"].astype(str))
        tot = sum(c.values())
        top = ", ".join(f"{k}={100*v/tot:.1f}%" for k, v in c.most_common(5))
        print(f"  {s:5s}: {len(c)} lop | {top}")
