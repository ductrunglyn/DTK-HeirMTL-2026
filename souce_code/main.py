#!/usr/bin/env python
"""main.py — CLI cho TransMTL-FKD.

Cac cau hinh trong B4 duoc dieu khien hoan toan bang co dong lenh, tren CUNG
mot ma nguon — nho vay ablation khop tham so tuyet doi (LL-07):

  BL-1  baseline           : --mode train
  BL-2  chung cat logit    : --mode train --kd logit
  BL-3  mot giao vien key  : --mode train --kd feature --teachers key
  BL-4  mot giao vien sum  : --mode train --kd feature --teachers sum
  BL-5  hai gv, khong hoa giai : --mode train --kd feature --teachers both --lambda-a 0
  DAY DU                   : --mode train --kd feature --teachers both --lambda-a 1
  BL-6  doi chung hoan vi  : ... --shuffle-teacher
  Danh gia                 : --mode test --ckpt <duong dan>

Vi du mot lan chay day du:
    python main.py --mode train --tag full_s42 --kd feature --teachers both \\
                   --lambda-a 1.0 --seed 42
"""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import conf as cfg
import fkd_config as F


def build_argparser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="TransMTL-FKD")
    p.add_argument("--mode", choices=["train", "test"], required=True)
    p.add_argument("--tag", default="run", help="ten cau hinh, dung dat ten checkpoint/log")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--epochs", type=int, default=cfg.NUM_EPOCHS)
    p.add_argument("--batch-size", type=int, default=cfg.BATCH_SIZE)
    p.add_argument("--device", default=cfg.DEVICE)

    # --- chung cat ---
    p.add_argument("--kd", choices=["none", "feature", "logit"], default="none",
                   help="none = BL-1 baseline")
    p.add_argument("--teachers", choices=["key", "sum", "both"], default="both")
    p.add_argument("--lambda-a", type=float, default=F.LAMBDA_A,
                   help="cuong do cong dong thuan; 0 = BL-5 (khong hoa giai)")
    p.add_argument("--beta", type=float, default=F.BETA_MAX)
    p.add_argument("--kd-temperature", type=float, default=2.0,
                   help="nhiet do KL cho --kd logit (BL-2)")
    p.add_argument("--warmup", type=int, default=F.BETA_WARMUP)
    p.add_argument("--shuffle-teacher", action="store_true",
                   help="BL-6: hoan vi dac trung giao vien giua cac bai (GT-4)")

    # --- danh gia ---
    p.add_argument("--ckpt", default=None)
    # QD-014: tu TN-03 tro di, moi so sanh va quyet dinh GO/NO-GO lam tren val;
    # test chi cham dung mot lan cho moi cau hinh da chot.
    p.add_argument("--split", choices=["test", "val"], default="test",
                   help="do tren tap nao (QD-014: chon cau hinh tren val)")
    p.add_argument("--beam-size", type=int, default=3)
    p.add_argument("--len-penalty", type=float, default=0.6)
    p.add_argument("--key-head", choices=["gen", "bioes"], default="gen",
                   help="QD-020. gen = nhanh tu khoa SINH CHUOI (mac dinh, 38,5M). "
                        "bioes = gan the BIOES + CRF (35,8M) — chi de chay moc doi "
                        "chung v3-BIOES, tach rieng cong cua phep sua LOI-012.")
    p.add_argument("--train-csv", default=None,
                   help="Nguon nhan giam sat. Mac dinh F.TRAIN_CSV (nhan vang goc). "
                        "Tro toi data_pseudo/train_pseudo.csv de them 3408 nhan gia. "
                        "De la CO chu khong hard-code: ca ba nhanh thi nghiem deu can "
                        "chay duoc — v3 baseline (vang), v3+nhan gia (doi chung), "
                        "va TransMTL-FKD — neu hard-code thi khong tach duoc cong lao.")
    p.add_argument("--dump-preds", default=None,
                   help="luu du doan tung mau de chay paired bootstrap")
    return p


def make_fkd(args):
    """Dung FKDTrainer theo co dong lenh. None = baseline thuan."""
    if args.kd == "none":
        return None
    from fkd import FKDTrainer
    return FKDTrainer(
        cache_dir=F.CACHE_DIR,
        split="train",
        d_model=cfg.D_MODEL,
        teacher_dim=F.TEACHER_DIM,
        beta_max=args.beta,
        beta_warmup_epochs=args.warmup,
        lambda_A=args.lambda_a,
        use_key=args.teachers in ("key", "both"),
        use_sum=args.teachers in ("sum", "both"),
        shuffle_teacher=args.shuffle_teacher,
        kd_mode=args.kd,                  # "feature" | "logit"
        kd_temperature=args.kd_temperature,
    )


def main() -> int:
    args = build_argparser().parse_args()
    os.environ.setdefault("TM_SEED", str(args.seed))
    for d in (F.CKPT_DIR, F.RESULT_DIR, F.CACHE_DIR):
        Path(d).mkdir(parents=True, exist_ok=True)

    ckpt = args.ckpt or str(Path(F.CKPT_DIR) / f"{args.tag}.pt")

    if args.mode == "train":
        from transmtl.train import train_model
        best = train_model(
            data_path=F.TRAIN_CSV, save_score_path=ckpt,
            pad_idx=cfg.PAD_IDX, label_smoothing=cfg.LABEL_SMOOTHING,
            pretrained_vec_path=F.PRETRAINED_VEC,
            num_layers=cfg.NUM_LAYER, d_model=cfg.D_MODEL, num_heads=cfg.NUM_HEADS,
            dff=cfg.DFF, len_in=cfg.LEN_IN, len_out=cfg.LEN_OUT, dropout=cfg.DROPOUT,
            freeze_embeddings=cfg.FREEZE_EMBEDDINGS,
            mmoe_num_experts=cfg.MMOE_NUM_EXPERTS,
            mmoe_expert_hidden=cfg.MMOE_EXPERT_HIDDEN,
            mmoe_gate_hidden=cfg.MMOE_GATE_HIDDEN,
            mmoe_dropout=cfg.MMOE_DROPOUT,
            mmoe_use_residual=cfg.MMOE_USE_RESIDUAL,
            mmoe_gate_temperature=cfg.MMOE_GATE_TEMPERATURE,
            mmoe_residual_scale=cfg.MMOE_RESIDUAL_SCALE,
            lr=cfg.LR_BASE, weight_decay=cfg.WEIGHT_DECAY,
            num_epochs=args.epochs, warmup_mmoe=cfg.WARMUP_MMOE_EPOCHS,
            entropy_lambda=cfg.MMOE_ENTROPY_LAMBDA, clip_norm=cfg.CLIP_NORM,
            ignore_index=cfg.IGNORE_INDEX, num_workers=cfg.NUM_WORKERS,
            batch_size=args.batch_size, use_mmoe=cfg.USE_MMOE,
            device=args.device, size_vocab=cfg.SIZE_VOCAB,
            fkd_trainer=make_fkd(args), key_head=args.key_head,
            train_csv=(args.train_csv or F.TRAIN_CSV),
            val_csv=F.VAL_CSV, tokenizer_csv=F.TOKEN_CSV,
        )
        print(f"\n[XONG] best val_score = {best:.4f} | checkpoint: {ckpt}")
        print(f"[nguon nhan] {args.train_csv or F.TRAIN_CSV} | nhanh tu khoa: {args.key_head}")
        return 0

    # --- test ---
    from transmtl.tester import run_test
    eval_csv = F.TEST_CSV if args.split == "test" else F.VAL_CSV
    if args.split == "test":
        print("[QD-014] Dang cham TEST. Moi cau hinh chi duoc cham mot lan; "
              "ghi ly do vao bang cuoi C2.")
    out_txt = Path(F.RESULT_DIR) / f"{args.tag}_{args.split}.txt"
    run_test(
        key_head=args.key_head,
        path_weight=ckpt, data_path=eval_csv,
        len_in=cfg.LEN_IN, len_out=cfg.LEN_OUT, num_workers=cfg.NUM_WORKERS,
        batch_size=args.batch_size, d_model=cfg.D_MODEL, pad_idx=cfg.PAD_IDX,
        pretrained_vec_path=F.PRETRAINED_VEC, num_layers=cfg.NUM_LAYER,
        num_heads=cfg.NUM_HEADS, dff=cfg.DFF, dropout=cfg.DROPOUT,
        freeze_embeddings=cfg.FREEZE_EMBEDDINGS,
        mmoe_num_experts=cfg.MMOE_NUM_EXPERTS,
        mmoe_expert_hidden=cfg.MMOE_EXPERT_HIDDEN,
        mmoe_gate_hidden=cfg.MMOE_GATE_HIDDEN, mmoe_dropout=cfg.MMOE_DROPOUT,
        mmoe_use_residual=cfg.MMOE_USE_RESIDUAL,
        mmoe_gate_temperature=cfg.MMOE_GATE_TEMPERATURE,
        mmoe_residual_scale=cfg.MMOE_RESIDUAL_SCALE,
        ignore_index=cfg.IGNORE_INDEX, device=args.device,
        use_mmoe=cfg.USE_MMOE, size_vocab=cfg.SIZE_VOCAB,
        tokenizer_csv=F.TOKEN_CSV,
        beam_size=args.beam_size, len_penalty=args.len_penalty,
        dump_preds_path=args.dump_preds,
        result_suffix=args.split,
    )
    print(f"[XONG] ket qua -> {out_txt}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
