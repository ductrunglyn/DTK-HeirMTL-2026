"""fkd/ — Chung cat dac trung da giao vien co cong dong thuan (B6).

    alignment  — luoi tu chung cho 3 tokenizer          (QD-009)
    teachers   — PhoBERT (cua so truot) + ViT5          (QD-007)
    cache      — kho dac trung giao vien tren dia
    agreement  — ban do dong thuan A(i)                 (QD-008)
    losses     — mat mat cosine co trong so + logit-KD
    trainer    — FKDTrainer, dieu phoi trong vong huan luyen (QD-010)

Toan bo goi nay CHI ton tai luc huan luyen. Mo hinh suy luan khong import gi
tu day — do la noi dung cua YC-04.
"""
from .agreement import agreement_map, agreement_weights, overlap_stats
from .trainer import FKDTrainer, strip_checkpoint

__all__ = ["FKDTrainer", "strip_checkpoint", "agreement_map",
           "agreement_weights", "overlap_stats"]
