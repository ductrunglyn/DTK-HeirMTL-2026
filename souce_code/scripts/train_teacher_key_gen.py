#!/usr/bin/env python
"""scripts/train_teacher_key_gen.py — TN-03c: giao vien TU KHOA dang SINH.

BARTpho-syllable fine-tune de SINH ra chuoi tu khoa noi bang " ; ".

Vi sao ton tai: TN-03 ket luan 5 cau hinh gan nhan BIOES deu truot cong G1
(dinh 0,3566 so voi hoc sinh 0,4397). Nhung TN-00c do duoc BIOES bi chan tren
o 57,5% Recall boi chinh cach gan nhan cua corpus. Bo SINH khong chiu tran do:
71,9% neu chi copy, 100% neu tu do. Script nay do xem du dia ay co bien thanh
Key-F1 that khong.

Ba nguong da ghi TRUOC khi chay (thi_nghiem/TN-03c_giao_vien_sinh_tu_khoa.md):
    > 0,4397          QUA CONG G1
    0,3566 - 0,4397   truot cong nhung SINH co du dia
    <= 0,3566         sinh khong mua duoc gi -> hoc sinh giu BIOES

    python scripts/train_teacher_key_gen.py --epochs 5 --patience 2
"""
import argparse, json, sys, time
from pathlib import Path

import pandas as pd
import torch
from torch.utils.data import DataLoader, Dataset

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fkd_config as F
from transmtl.evaluation import evaluate_keyphrase_lists, normalize_phrase
from transmtl.preprocessing import normalize_text, parse_keywords_field

SEP = " ; "

# TN-00d: top-10 chuoi B2, chot TU TRAIN. Dung de bao cao Key-F1 lan thu hai
# sau khi bo nhom the chuyen muc. KHONG duoc nhin val/test de lap danh sach nay.
THE_CHUYEN_MUC = {
    "tin nóng", "ý kiến", "tin", "mỹ", "hồ sơ phá án",
    "tp hcm", "dân sinh", "trung quốc", "chiến sự nga – ukraine",
    "kinh tế việt nam",
}


class KeyGenDS(Dataset):
    def __init__(self, csv, tok, max_in, max_out, limit=0):
        df = pd.read_csv(csv)
        if limit:
            df = df.head(limit)
        self.src, self.tgt, self.gold = [], [], []
        for _, r in df.iterrows():
            text = normalize_text(r.get("content", ""))
            golds = [normalize_phrase(k) for k in
                     parse_keywords_field(r.get("cleaned_keywords", "")) if k.strip()]
            if not text or not golds:
                continue
            self.src.append(text)
            self.tgt.append(SEP.join(golds))
            self.gold.append(golds)
        self.tok, self.max_in, self.max_out = tok, max_in, max_out

    def __len__(self):
        return len(self.src)

    def __getitem__(self, i):
        return self.src[i], self.tgt[i]


def make_collate(tok, max_in, max_out):
    def collate(batch):
        s = [b[0] for b in batch]
        t = [b[1] for b in batch]
        x = tok(s, max_length=max_in, truncation=True, padding=True, return_tensors="pt")
        with tok.as_target_tokenizer():
            y = tok(t, max_length=max_out, truncation=True, padding=True, return_tensors="pt")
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
            seen.add(p)
            out.append(p)
    return out


@torch.no_grad()
def evaluate(model, tok, ds, device, bs, max_out, beams, limit=0):
    model.eval()
    n = len(ds) if not limit else min(limit, len(ds))
    preds, golds = [], []
    for i in range(0, n, bs):
        s = ds.src[i:i + bs]
        x = tok(s, max_length=ds.max_in, truncation=True, padding=True,
                return_tensors="pt").to(device)
        o = model.generate(**x, max_length=max_out, num_beams=beams,
                           early_stopping=True)
        for txt in tok.batch_decode(o, skip_special_tokens=True):
            preds.append(tach_cum(txt))
        golds.extend(ds.gold[i:i + bs])

    day_du = evaluate_keyphrase_lists(preds, golds)
    # Do lan thu hai sau khi bo nhom the chuyen muc (TN-00d). Bat buoc: neu chi
    # bao cao con so dau thi lap lai dung loi HC-005 da bat duoc o lead-3.
    p2 = [[k for k in p if k not in THE_CHUYEN_MUC] for p in preds]
    g2 = [[k for k in g if k not in THE_CHUYEN_MUC] for g in golds]
    khong_the = evaluate_keyphrase_lists(p2, g2)
    return day_du, khong_the, preds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="vinai/bartpho-syllable")
    ap.add_argument("--epochs", type=int, default=5)
    ap.add_argument("--bs", type=int, default=4)
    ap.add_argument("--accum", type=int, default=4)
    ap.add_argument("--lr", type=float, default=3e-5)
    ap.add_argument("--max-in", type=int, default=1024)
    ap.add_argument("--max-out", type=int, default=64)
    ap.add_argument("--beams", type=int, default=4)
    ap.add_argument("--eval-bs", type=int, default=16)
    ap.add_argument("--eval-limit", type=int, default=2000)
    ap.add_argument("--patience", type=int, default=2)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--bf16", action="store_true")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForSeq2SeqLM.from_pretrained(args.model).to(dev)
    print(f"[model] {args.model} | {sum(p.numel() for p in model.parameters())/1e6:.1f}M tham so | {dev}")

    tr = KeyGenDS(F.TRAIN_CSV, tok, args.max_in, args.max_out, args.limit)
    va = KeyGenDS(F.VAL_CSV, tok, args.max_in, args.max_out, args.limit)
    print(f"[data] train {len(tr)} | val {len(va)} (danh gia tren {min(args.eval_limit, len(va))} bai)")

    dl = DataLoader(tr, batch_size=args.bs, shuffle=True, num_workers=2,
                    collate_fn=make_collate(tok, args.max_in, args.max_out))
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    total = (len(dl) // args.accum + 1) * args.epochs
    from transformers import get_linear_schedule_with_warmup
    sch = get_linear_schedule_with_warmup(opt, int(0.06 * total), total)
    amp = torch.bfloat16 if args.bf16 else None

    out = Path(args.out or (Path(F.CKPT_DIR) / "teacher_key_gen.pt"))
    out.parent.mkdir(parents=True, exist_ok=True)
    best, no_imp, lich_su = -1.0, 0, []

    for ep in range(1, args.epochs + 1):
        model.train()
        t0, run = time.time(), 0.0
        opt.zero_grad(set_to_none=True)
        for i, b in enumerate(dl, 1):
            b = {k: v.to(dev) for k, v in b.items()}
            if amp is not None:
                with torch.autocast("cuda", dtype=amp):
                    loss = model(**b).loss
            else:
                loss = model(**b).loss
            (loss / args.accum).backward()
            run += loss.item()
            if i % args.accum == 0:
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                opt.step(); sch.step(); opt.zero_grad(set_to_none=True)
            if i % 400 == 0:
                print(f"    ep{ep} {i}/{len(dl)} loss {run/i:.4f}", flush=True)

        day_du, khong_the, preds = evaluate(model, tok, va, dev, args.eval_bs,
                                            args.max_out, args.beams, args.eval_limit)
        f1 = day_du["F1-score"]
        lich_su.append({"epoch": ep, "day_du": day_du, "bo_the": khong_the})
        print(f"[ep {ep}] loss {run/max(len(dl),1):.4f} | "
              f"val Key-F1 {f1:.4f} (P {day_du['Precision']:.4f} R {day_du['Recall']:.4f}) | "
              f"BO THE CHUYEN MUC: {khong_the['F1-score']:.4f} "
              f"(P {khong_the['Precision']:.4f} R {khong_the['Recall']:.4f}) | "
              f"{time.time()-t0:.0f}s", flush=True)

        if f1 > best:
            best, no_imp = f1, 0
            # LOI-005: luu ca trang thai QUYET DINH, khong chi state_dict.
            torch.save({"model": model.state_dict(), "best": best, "epoch": ep,
                        "no_improve": no_imp, "optimizer": opt.state_dict()}, out)
            print(f"    -> luu {out} (Key-F1 {best:.4f})", flush=True)
        else:
            no_imp += 1
            print(f"    (khong cai thien {no_imp}/{args.patience})", flush=True)
            if no_imp >= args.patience:
                print(f"[DUNG SOM] bao hoa. Dinh {best:.4f}.", flush=True)
                break

    HOC_SINH, GIAO_VIEN_BIOES = 0.4397, 0.3566
    print("\n" + "=" * 66)
    print(f"CONG G1 — giao vien SINH tu khoa")
    print(f"  dinh val Key-F1        : {best:.4f}")
    print(f"  hoc sinh TransMTL      : {HOC_SINH:.4f}")
    print(f"  giao vien BIOES tot nhat: {GIAO_VIEN_BIOES:.4f}")
    if best > HOC_SINH:
        print(f"  ✓ QUA CONG (+{best-HOC_SINH:.4f}) -> co hai giao vien hop le, viet lai B6")
    elif best > GIAO_VIEN_BIOES:
        print(f"  ~ TRUOT CONG ({best-HOC_SINH:+.4f}) nhung SINH CO DU DIA "
              f"(+{best-GIAO_VIEN_BIOES:.4f} so voi BIOES) -> ban tiep ve kien truc hoc sinh")
    else:
        print(f"  ✗ TRUOT HAN ({best-GIAO_VIEN_BIOES:+.4f} so voi BIOES) "
              f"-> sinh khong mua duoc gi, hoc sinh GIU BIOES")
    print("=" * 66)

    j = Path(F.RESULT_DIR) / "TN-03c_giao_vien_sinh.json"
    j.parent.mkdir(parents=True, exist_ok=True)
    j.write_text(json.dumps({"best": best, "lich_su": lich_su, "args": vars(args)},
                            ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  -> {j}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
