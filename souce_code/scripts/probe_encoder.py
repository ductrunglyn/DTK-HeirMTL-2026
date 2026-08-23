#!/usr/bin/env python
"""scripts/probe_encoder.py — E4: encoder giao vien co GIAU tri thuc tu khoa
hon encoder hoc sinh khong?

Cau hoi. TN-04 ket luan nhanh tu khoa truot cong G1: giao vien tot nhat 0,3841
so voi hoc sinh 0,4331. Nhung cong G1 so CHAT LUONG DAU RA, trong khi QD-008
chung cat DAC TRUNG ENCODER. Mot giao vien co dau ra kem van co the co bieu dien
tot hon — dau ra kem co the do BO GIAI MA chu khong do encoder.

Phep thu tach hai gia thuyet: DONG BANG encoder, gan mot dau BIOES TUYEN TINH,
chi huan luyen dau do. Encoder nao giau thong tin tu khoa hon se cho F1 cao hon.

  encoder giao vien HON hoc sinh -> cong G1 dang loai nham, phai sua cong
  encoder giao vien KHONG hon    -> nhanh tu khoa dong lai, ket qua am tinh

THIEN LECH PHAI NEU. Encoder hoc sinh da duoc huan luyen 100 epoch VOI mot dau
BIOES + CRF, tuc no co loi the san tren dung nhiem vu nay. Encoder giao vien duoc
huan luyen de SINH. Vay phep thu nay THIEN VE HOC SINH: neu giao vien van thang
thi bang chung rat manh; neu thua thi khong ket luan duoc dut khoat.

Doi chung TRONG SO NGAU NHIEN (LL-07): cung kien truc, chua huan luyen. No cho
biet bao nhieu phan F1 den tu BIEU DIEN va bao nhieu den tu viec mot dau tuyen
tinh co the hoc duoc tren dac trung bat ky.

    python scripts/probe_encoder.py --n-train 5000 --n-val 2000
"""
import argparse, json, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import conf as cfg
import fkd_config as F
from transmtl.evaluation import evaluate_keyphrase_lists, normalize_phrase
from transmtl.preprocessing import (get_word_spans, normalize_text,
                                    parse_keywords_field)

NHAN = {"O": 0, "B": 1, "I": 2, "E": 3, "S": 4}
NGUOC = {v: k for k, v in NHAN.items()}


def gan_nhan_bioes(words_norm, golds):
    """Danh dau cac cum tu khoa vang tren luoi tu (QD-009). Cum khong ton tai
    duoi dang day tu lien tiep thi KHONG danh dau duoc — do la tran 57,5%
    (HC-010), va no ap dung nhu nhau cho MOI encoder trong phep thu nay."""
    y = np.zeros(len(words_norm), dtype=np.int64)
    for kw in golds:
        kt = normalize_phrase(kw).split()
        n = len(kt)
        if n == 0 or n > len(words_norm):
            continue
        for i in range(len(words_norm) - n + 1):
            if words_norm[i:i + n] == kt and (y[i:i + n] == 0).all():
                if n == 1:
                    y[i] = NHAN["S"]
                else:
                    y[i] = NHAN["B"]; y[i + n - 1] = NHAN["E"]
                    y[i + 1:i + n - 1] = NHAN["I"]
                break
    return y


def rut_cum(y, words):
    """BIOES -> danh sach cum. Bo qua cum dang do (B khong co E) — giu chat de
    khong tu thoi phong so lieu."""
    out, i, n = [], 0, len(y)
    while i < n:
        t = NGUOC.get(int(y[i]), "O")
        if t == "S":
            out.append(words[i]); i += 1
        elif t == "B":
            j = i + 1
            while j < n and NGUOC.get(int(y[j]), "O") == "I":
                j += 1
            if j < n and NGUOC.get(int(y[j]), "O") == "E":
                out.append(" ".join(words[i:j + 1])); i = j + 1
            else:
                i += 1
        else:
            i += 1
    seen, kq = set(), []
    for c in (normalize_phrase(x) for x in out):
        if c and c not in seen:
            seen.add(c); kq.append(c)
    return kq


def nap_du_lieu(csv, n, max_words):
    df = pd.read_csv(csv).head(n)
    mau = []
    for _, r in df.iterrows():
        text = normalize_text(r.get("content", ""))
        sp = get_word_spans(text)
        if not sp:
            continue
        words = [w for w, _, _ in sp] if len(sp[0]) == 3 else [x[0] for x in sp]
        words = words[:max_words]
        golds = [k for k in parse_keywords_field(r.get("cleaned_keywords", "")) if k.strip()]
        if not words or not golds:
            continue
        wn = [normalize_phrase(w) for w in words]
        mau.append((words, wn, gan_nhan_bioes(wn, golds),
                    [normalize_phrase(g) for g in golds]))
    return mau


# ---------------------------------------------------------------- encoder ----
class BocHF:
    """Encoder cua mo hinh HuggingFace seq2seq, DONG BANG."""

    def __init__(self, ckpt, ngau_nhien=False, dev="cuda"):
        from transformers import AutoConfig, AutoModelForSeq2SeqLM, AutoTokenizer
        ck = torch.load(ckpt, map_location="cpu")
        ten = ck["model_name"]
        self.tok = AutoTokenizer.from_pretrained(ten)
        if ngau_nhien:
            m = AutoModelForSeq2SeqLM.from_config(AutoConfig.from_pretrained(ten))
        else:
            m = AutoModelForSeq2SeqLM.from_pretrained(ten)
            m.load_state_dict(ck["model"])
        self.enc = m.get_encoder().to(dev).eval()
        for p in self.enc.parameters():
            p.requires_grad = False
        self.dim = self.enc.config.d_model
        self.dev = dev
        self.max_tok = min(1024, getattr(self.enc.config, "max_position_embeddings", 1024))

    def ma_hoa(self, words):
        ids, wid = [], []
        for i, w in enumerate(words):
            pc = self.tok.encode(w, add_special_tokens=False)
            if not pc:
                pc = [self.tok.unk_token_id]
            ids.extend(pc); wid.extend([i] * len(pc))
        ids, wid = ids[:self.max_tok], wid[:self.max_tok]
        x = torch.tensor([ids], device=self.dev)
        h = self.enc(input_ids=x).last_hidden_state[0]      # (T, D)
        return gop_theo_tu(h, np.asarray(wid), len(words))


class BocHocSinh:
    """Bieu dien cua TransMTL o DUNG DIEM MA FKD GAN VAO.

    QD-010: FKD lay bieu dien SAU MMoE (`branch_key`), khong phai dau ra encoder
    chung. Ban dau script nay lay `enc_out_shared` (truoc MMoE) — SAI CHO, va sai
    theo huong HA THAP hoc sinh, vi phan lon nang luc tu khoa cua no nam o MMoE.
    Bat duoc 2026-08-23 khi doi chieu voi transmtl/model.py:366.
    """

    def __init__(self, ckpt, ngau_nhien=False, dev="cuda", truoc_mmoe=False):
        from tokenizers import ByteLevelBPETokenizer
        from transmtl.model import Encoder, MMoE, PositionalEncoding
        td = Path(__file__).resolve().parent.parent / "vocab_subword"
        self.tok = ByteLevelBPETokenizer(str(td / "vocab.json"), str(td / "merges.txt"))
        sd = torch.load(ckpt, map_location="cpu")
        sd = sd.get("model_state_dict", sd.get("model", sd))
        d = cfg.D_MODEL
        self.emb = nn.Embedding(cfg.SIZE_VOCAB, d, padding_idx=0)
        self.pos = PositionalEncoding(d, 0.0, max_len=cfg.LEN_IN)
        self.enc = Encoder(cfg.NUM_LAYER, d, cfg.NUM_HEADS, cfg.DFF, cfg.LEN_IN, 0.0)
        self.truoc_mmoe = truoc_mmoe
        self.mmoe = None
        if not truoc_mmoe:
            # DOC sieu tham so tu chinh checkpoint thay vi doan. Mac dinh
            # expert_hidden = input_dim*4 = 1200, nhung checkpoint dung 1024 —
            # doan sai thi state_dict khong nap duoc (bat duoc 2026-08-23).
            n_exp = len([k for k in sd if k.startswith("mmoe.experts.")
                         and k.endswith(".0.weight")]) or 4
            e_hid = sd["mmoe.experts.0.0.weight"].shape[0]
            g_key = [k for k in sd if k.startswith("mmoe.gates.0.") and k.endswith(".weight")]
            g_hid = sd[sorted(g_key)[0]].shape[0] if g_key else None
            print(f"    [mmoe] doc tu ckpt: {n_exp} expert, hidden {e_hid}, gate {g_hid}")
            # LAY TU conf.py, khong dung mac dinh cua lop. conf dat
            # GATE_TEMPERATURE=2.0 va RESIDUAL_SCALE=1.0, trong khi mac dinh
            # cua MMoE la 1.0 va 0.1 — chenh 10 lan o residual, du de dau ra
            # thanh vo nghia (probe cho F1 0.0000 truoc khi sua).
            self.mmoe = MMoE(input_dim=d, num_experts=n_exp, num_tasks=2,
                             expert_hidden=e_hid, gate_hidden=g_hid,
                             dropout=0.0,
                             use_residual=cfg.MMOE_USE_RESIDUAL,
                             gate_temperature=cfg.MMOE_GATE_TEMPERATURE,
                             residual_scale=cfg.MMOE_RESIDUAL_SCALE)
            print(f"    [mmoe] temp {cfg.MMOE_GATE_TEMPERATURE} "
                  f"residual {cfg.MMOE_RESIDUAL_SCALE} "
                  f"use_res {cfg.MMOE_USE_RESIDUAL}")
        if not ngau_nhien:
            self.emb.load_state_dict({"weight": sd["embedding.weight"]})
            self.enc.load_state_dict({k[len("encoder."):]: v for k, v in sd.items()
                                      if k.startswith("encoder.")})
            if self.mmoe is not None:
                self.mmoe.load_state_dict({k[len("mmoe."):]: v for k, v in sd.items()
                                           if k.startswith("mmoe.")})
        for m in [self.emb, self.pos, self.enc] + ([self.mmoe] if self.mmoe else []):
            m.to(dev).eval()
            for p in m.parameters():
                p.requires_grad = False
        self.dim, self.dev, self.max_tok = d, dev, cfg.LEN_IN

    def ma_hoa(self, words):
        ids, wid = [], []
        for i, w in enumerate(words):
            pc = self.tok.encode(w).ids
            if not pc:
                pc = [self.tok.token_to_id("<unk>") or 0]
            ids.extend(pc); wid.extend([i] * len(pc))
        ids, wid = ids[:self.max_tok], wid[:self.max_tok]
        x = torch.tensor([ids], device=self.dev)
        h = self.enc(self.pos(self.emb(x) * (self.dim ** 0.5)), training=False)
        if self.mmoe is not None:
            outs, _ = self.mmoe(h, mask=torch.ones_like(x, dtype=torch.bool),
                                return_gates=True)
            h = outs[1]                     # branch_key — DIEM FKD GAN VAO
        return gop_theo_tu(h[0], np.asarray(wid), len(words))


def gop_theo_tu(h, wid, n_words):
    """Trung binh vector subword theo TU. Tu bi cat khoi cua so -> vector 0 va
    se bi mask khoi ham mat mat."""
    D = h.size(1)
    out = torch.zeros(n_words, D, device=h.device, dtype=h.dtype)
    dem = torch.zeros(n_words, device=h.device)
    idx = torch.from_numpy(wid).to(h.device).long()
    out.index_add_(0, idx, h)
    dem.index_add_(0, idx, torch.ones_like(idx, dtype=h.dtype))
    co = dem > 0
    out[co] /= dem[co].unsqueeze(1)
    return out, co


def uoc_thong_ke(boc, mau, n=200):
    """Trung binh/do lech theo TUNG CHIEU tren tap huan luyen.

    BAT BUOC, khong phai tuy chon. Do 2026-08-23: bien do bien thien GIUA CAC TU
    cua `branch_key` hoc sinh la 0,0203, cua encoder giao vien la ~0,64 — chenh
    31 lan. Voi cung mot learning rate, dau tuyen tinh se tim thay dac trung
    giao vien de dang con dac trung hoc sinh thi khong — KHONG phai vi thieu
    thong tin ma vi thieu BIEN DO. Khong chuan hoa thi phep thu do "tin hieu to
    den dau" chu khong do "chua bao nhieu thong tin", va so sanh giua hai kien
    truc mat y nghia.
    """
    v = []
    for words, _, _, _ in mau[:n]:
        f, co = boc.ma_hoa(words)
        if co.any():
            v.append(f[co].float().cpu())
    X = torch.cat(v, 0)
    return X.mean(0).to(boc.dev), X.std(0).clamp(min=1e-6).to(boc.dev)


def chay_probe(boc, tr, va, ten, epochs, lr, dev, w_o):
    mu, sd_ = uoc_thong_ke(boc, tr)
    print(f"    [chuan hoa] std theo chieu: min {sd_.min():.5f} "
          f"trung vi {sd_.median():.5f} max {sd_.max():.5f}", flush=True)
    dau = nn.Linear(boc.dim, 5).to(dev)
    opt = torch.optim.AdamW(dau.parameters(), lr=lr)
    # LOI-004: 99,19% token la "O". Khong can bang thi dau tuyen tinh se doan "O"
    # cho tat ca va F1 = 0 voi MOI encoder — phep thu se khong phan biet duoc gi.
    w = torch.tensor([w_o] + [1.0] * 4, device=dev)
    lf = nn.CrossEntropyLoss(weight=w)

    for ep in range(1, epochs + 1):
        dau.train(); tong, t0 = 0.0, time.time()
        for words, wn, y, _ in tr:
            with torch.no_grad():
                v, co = boc.ma_hoa(words)
            if not co.any():
                continue
            yt = torch.tensor(y, device=dev)
            loss = lf(dau(((v - mu) / sd_)[co]), yt[co])
            opt.zero_grad(); loss.backward(); opt.step()
            tong += loss.item()
        print(f"    [{ten}] ep{ep} loss {tong/max(len(tr),1):.4f} ({time.time()-t0:.0f}s)",
              flush=True)

    dau.eval(); pred, gold = [], []
    with torch.no_grad():
        for words, wn, y, g in va:
            v, co = boc.ma_hoa(words)
            yh = dau((v - mu) / sd_).argmax(-1).cpu().numpy()
            yh[~co.cpu().numpy()] = 0
            pred.append(rut_cum(yh, wn)); gold.append(g)
    return evaluate_keyphrase_lists(pred, gold)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-train", type=int, default=5000)
    ap.add_argument("--n-val", type=int, default=2000)
    ap.add_argument("--max-words", type=int, default=400)
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--w-o", type=float, default=0.1, help="trong so lop O")
    ap.add_argument("--student-ckpt", default=None)
    args = ap.parse_args()

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[data] nap train {args.n_train} / val {args.n_val}, toi da {args.max_words} tu")
    tr = nap_du_lieu(F.TRAIN_CSV, args.n_train, args.max_words)
    va = nap_du_lieu(F.VAL_CSV, args.n_val, args.max_words)
    print(f"[data] train {len(tr)} | val {len(va)}")

    sck = args.student_ckpt or str(Path(F.CKPT_DIR) / "base_s42.pt")
    he = [
        ("ViT5-base (giao vien)",   lambda: BocHF(Path(F.CKPT_DIR)/"teacher_mt_vit5-base_key.pt", False, dev)),
        ("BARTpho (giao vien)",     lambda: BocHF(Path(F.CKPT_DIR)/"teacher_mt_bartpho-syllable_key.pt", False, dev)),
        ("TransMTL sau MMoE  <-FKD", lambda: BocHocSinh(sck, False, dev, truoc_mmoe=False)),
        ("TransMTL truoc MMoE",      lambda: BocHocSinh(sck, False, dev, truoc_mmoe=True)),
        ("ViT5 NGAU NHIEN 768 (san)", lambda: BocHF(Path(F.CKPT_DIR)/"teacher_mt_vit5-base_key.pt", True, dev)),
        # LOI-008: BARTpho la 1024 chieu, truoc day dem tru sai vao san 768 cua ViT5.
        ("BARTpho NGAU NHIEN 1024 (san)", lambda: BocHF(Path(F.CKPT_DIR)/"teacher_mt_bartpho-syllable_key.pt", True, dev)),
        ("TransMTL NGAU NHIEN 300 (san)", lambda: BocHocSinh(sck, True, dev, truoc_mmoe=False)),
    ]
    kq = {}
    for ten, tao in he:
        print(f"\n=== {ten} ===", flush=True)
        try:
            boc = tao()
        except Exception as e:
            print(f"    BO QUA: {type(e).__name__}: {e}"); continue
        print(f"    dim {boc.dim}")
        r = chay_probe(boc, tr, va, ten, args.epochs, args.lr, dev, args.w_o)
        kq[ten] = r
        print(f"    -> F1 {r['F1-score']:.4f} (P {r['Precision']:.4f} R {r['Recall']:.4f})", flush=True)
        del boc; torch.cuda.empty_cache()

    print("\n" + "=" * 68)
    print("PROBE ENCODER — dau BIOES TUYEN TINH tren encoder DONG BANG")
    for ten, r in sorted(kq.items(), key=lambda x: -x[1]["F1-score"]):
        print(f"  {ten:<26} F1 {r['F1-score']:.4f}  (P {r['Precision']:.4f} R {r['Recall']:.4f})")
    print("\n  Phep thu nay THIEN VE HOC SINH: encoder cua no da huan luyen 100")
    print("  epoch VOI mot dau BIOES+CRF. Giao vien thang -> bang chung rat manh.")
    print("  Giao vien thua -> KHONG ket luan dut khoat duoc.")
    print("=" * 68)
    o = Path(F.RESULT_DIR) / "E4_probe_encoder.json"
    o.write_text(json.dumps(kq, ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    print(f"  -> {o}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
