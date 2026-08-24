#!/usr/bin/env python
"""scripts/eval_stage1_full.py — do lai checkpoint da chon bang BEAM tren TOAN BO val.

TN-04 chon epoch bang GREEDY tren 2 000 bai cho re. Ban ghi gia thuyet da rang
buoc: "checkpoint da chon phai do lai bang beam tren TOAN BO val truoc khi bao
cao". Ly do la LOI-006 do duoc do nhay subset ~0,019 — gap 2,2 lan nguong nhieu,
du de dao thu tu hai he.

Luu du doan TUNG BAI de chay paired bootstrap giua hai giao vien (QD-017 doi
cong cu nay cho phep so teacher-vs-teacher, khong dung nguong seed cua student).

    python scripts/eval_stage1_full.py
"""
import argparse, json, pickle, sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fkd_config as F
from transmtl.evaluation import (evaluate_keyphrase_full, evaluate_novel_ngrams,
                                 evaluate_summaries, in_bang_tu_khoa)
from train_teacher_multitask import (HS_KEYF1, HS_ROUGEL, NHIEU_KEYF1,
                                     NHIEU_ROUGEL, MultiDS, TIEN_TO, tach_cum)

CK = [("vit5-base", "sum"), ("vit5-base", "key"),
      ("bartpho-syllable", "sum"), ("bartpho-syllable", "key")]


@torch.no_grad()
def sinh(model, tok, src, task, dev, bs, max_in, max_out, beams):
    ra = []
    for i in range(0, len(src), bs):
        x = tok([TIEN_TO[task] + s for s in src[i:i + bs]], max_length=max_in,
                truncation=True, padding=True, return_tensors="pt").to(dev)
        o = model.generate(**x, max_length=max_out, num_beams=beams, early_stopping=True)
        ra.extend(tok.batch_decode(o, skip_special_tokens=True))
        if (i // bs) % 50 == 0:
            print(f"      {i}/{len(src)}", flush=True)
    return ra


def main():
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["val", "test"], default="val",
                    help="test = CHAM TAP TEST, phai ghi vao C2 (A1 §8)")
    args = ap.parse_args()
    CSV = F.VAL_CSV if args.split == "val" else F.TEST_CSV
    HOA = args.split.upper()
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    ds = {t: MultiDS(CSV, chi_task=t) for t in ("sum", "key")}
    print(f"[data] {HOA} sum {len(ds['sum'].goc['sum'])} | key {len(ds['key'].goc['key'])}")
    if args.split == "test":
        print("[!] DANG CHAM TAP TEST — ghi vao C2 theo A1 §8.")

    ket_qua, du_doan = {}, {}
    for ten, task in CK:
        p = Path(F.CKPT_DIR) / f"teacher_mt_{ten}_{task}.pt"
        ck = torch.load(p, map_location="cpu")
        tok = AutoTokenizer.from_pretrained(ck["model_name"])
        m = AutoModelForSeq2SeqLM.from_pretrained(ck["model_name"])
        m.load_state_dict(ck["model"]); m.to(dev).eval()
        print(f"\n[{ten} / {task}] epoch {ck['epoch']} | greedy-2000 {ck['best']:.4f}", flush=True)

        d = ds[task]
        src = [c[0] for c in d.goc[task]]
        gold = [c[1] for c in d.goc[task]]
        mo = 160 if task == "sum" else 64
        ra = sinh(m, tok, src, task, dev, 16, 1024, mo, 4)

        if task == "sum":
            kq = evaluate_summaries(ra, gold)
            kq["novel"] = evaluate_novel_ngrams(ra, src)
            chinh, moc, nh = kq["ROUGEL"], HS_ROUGEL, NHIEU_ROUGEL
            print(f"  ROUGE-1 {kq['ROUGE1']:.4f} | ROUGE-2 {kq['ROUGE2']:.4f} | "
                  f"ROUGE-L {chinh:.4f}")
            print("  n-gram moi: " + " | ".join(f"{k} {v:.4f}" for k, v in kq["novel"].items()))
            du_doan[(ten, task)] = ra
        else:
            pr = [tach_cum(x) for x in ra]
            kq = evaluate_keyphrase_full(pr, gold, src)
            chinh, moc, nh = kq["micro"]["F1-score"], HS_KEYF1, NHIEU_KEYF1
            print(in_bang_tu_khoa(kq))
            du_doan[(ten, task)] = pr

        dd = chinh - moc
        trang = "HOA" if abs(dd) < nh else ("✓ VUOT" if dd > 0 else "✗ kem")
        print(f"  BEAM/TOAN {HOA} {chinh:.4f} | student v2 {moc:.4f} | {dd:+.4f} {trang}"
              f"  (greedy-2000 cho {ck['best']:.4f}, lech {chinh-ck['best']:+.4f})", flush=True)
        ket_qua[f"{ten}_{task}"] = {"chinh": chinh, "kq": kq, "epoch": ck["epoch"],
                                    "greedy_2000": ck["best"]}
        del m; torch.cuda.empty_cache()

    print("\n" + "=" * 72)
    print(f"TN-04 — STAGE 1 (beam 4, toan bo {HOA})")
    print(f"  {'':<18}{'tom tat':>10}{'vs v2':>10}   {'tu khoa':>10}{'vs v2':>10}")
    for ten in ("vit5-base", "bartpho-syllable"):
        s = ket_qua[f"{ten}_sum"]["chinh"]; k = ket_qua[f"{ten}_key"]["chinh"]
        print(f"  {ten:<18}{s:>10.4f}{s-HS_ROUGEL:>+10.4f}   {k:>10.4f}{k-HS_KEYF1:>+10.4f}")
    print(f"  {'student v2':<18}{HS_ROUGEL:>10.4f}{'':>10}   {HS_KEYF1:>10.4f}")
    ms = max(ket_qua['vit5-base_sum']['chinh'], ket_qua['bartpho-syllable_sum']['chinh'])
    mk = max(ket_qua['vit5-base_key']['chinh'], ket_qua['bartpho-syllable_key']['chinh'])
    print(f"\n  CONG G1 (B6 v2 §5 — moi nhiem vu can IT NHAT MOT giao vien vuot):")
    print(f"    tom tat: max {ms:.4f} vs {HS_ROUGEL+NHIEU_ROUGEL:.4f} -> "
          f"{'✓ QUA' if ms > HS_ROUGEL+NHIEU_ROUGEL else '✗ TRUOT'}")
    print(f"    tu khoa: max {mk:.4f} vs {HS_KEYF1+NHIEU_KEYF1:.4f} -> "
          f"{'✓ QUA' if mk > HS_KEYF1+NHIEU_KEYF1 else '✗ TRUOT'}")
    print("=" * 72)

    o = Path(F.RESULT_DIR) / f"TN-04_stage1_beam_toan{args.split}.json"
    o.write_text(json.dumps(ket_qua, ensure_ascii=False, indent=2, default=float),
                 encoding="utf-8")
    # Du doan tung bai -> paired bootstrap teacher-vs-teacher (QD-017)
    pk = Path(F.RESULT_DIR) / f"TN-04_du_doan_tung_bai_{args.split}.pkl"
    with pk.open("wb") as f:
        pickle.dump({"du_doan": {f"{a}_{b}": v for (a, b), v in du_doan.items()},
                     "gold_sum": [c[1] for c in ds["sum"].goc["sum"]],
                     "gold_key": [c[1] for c in ds["key"].goc["key"]],
                     "src_key": [c[0] for c in ds["key"].goc["key"]]}, f)
    print(f"  -> {o}\n  -> {pk}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
