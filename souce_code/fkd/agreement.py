"""fkd/agreement.py — Ban do dong thuan giua hai giao vien (QD-008).

Day la dong gop moi cua bai bao, va la cho giai duoc RR-04.

VAN DE. Y tuong ban dau la "hai giao vien kiem tra cheo nhau". Nhung neu ca hai
giao vien deu dong bang thi khong mot ham mat mat nao cap nhat duoc tham so cua
ho — "cai nhau" chi la an du, khong phai co che.

GIAI PHAP. Bien "dong thuan" thanh mot VAT THE TINH DUOC tu hai giao vien dong
bang: moi giao vien cho mot ban do do noi bat tren CUNG chuoi nguon, phan giao
nhau chinh la vung ca hai cung cho la quan trong.

    m_key(i)  <- PhoBERT : 1 - P(nhan O | tu i)      "tu nay giong tu khoa"
    m_sum(i)  <- ViT5    : cross-attention decoder    "tom tat nhin vao tu nay"

    A(i) = min(m_key(i), m_sum(i)) / max_j min(...)

Phep min la cho "kiem tra cheo": mot tu chi duoc trong so cao khi CA HAI cung
noi co. Tu ma PhoBERT cho la tu khoa nhung ViT5 khong he nhin toi khi viet tom
tat se bi ha trong so, va nguoc lai.

TINH CHAT QUAN TRONG: ham nay KHONG CO THAM SO HOC DUOC nao. Nho vay cau hinh
lambda_A=0 (BL-5) va lambda_A>0 (day du) khop tham so TUYET DOI — dieu kien
kho nhat ma Pipeline Buoc 6 dat ra, va la muc phan bien kiem tra dau tien.
Xem LL-07.
"""
from typing import Optional

import numpy as np
import torch

EPS = 1e-8


def normalize_saliency(m: np.ndarray, mask: Optional[np.ndarray] = None) -> np.ndarray:
    """Dua do noi bat ve [0, 1] bang min-max tren cac vi tri that.

    Dung min-max chu khong dung softmax: softmax se lam ban do phu thuoc do dai
    bai (bai dai -> moi gia tri deu nho), khien lambda_A co y nghia khac nhau
    giua cac bai.
    """
    m = np.asarray(m, dtype=np.float32)
    if mask is None:
        mask = np.ones_like(m, dtype=bool)
    if not mask.any():
        return np.zeros_like(m)
    v = m[mask]
    lo, hi = float(v.min()), float(v.max())
    out = np.zeros_like(m)
    if hi - lo < EPS:
        out[mask] = 0.0          # ban do phang -> khong uu tien tu nao
    else:
        out[mask] = (m[mask] - lo) / (hi - lo)
    return out


def agreement_map(
    m_key: np.ndarray,
    m_sum: np.ndarray,
    mask: Optional[np.ndarray] = None,
) -> np.ndarray:
    """A(i) = chuan hoa( min(m_key(i), m_sum(i)) ).

    Ca hai dau vao duoc chuan hoa ve [0,1] truoc khi lay min, neu khong thi
    thang do khac nhau cua hai giao vien se lam phep min bi mot ben ap dao.
    """
    a = normalize_saliency(m_key, mask)
    b = normalize_saliency(m_sum, mask)
    inter = np.minimum(a, b)
    return normalize_saliency(inter, mask)


def agreement_weights(A: torch.Tensor, lambda_A: float) -> torch.Tensor:
    """omega_i = 1 + lambda_A * A(i).

    lambda_A = 0 -> omega == 1 o moi vi tri, tuc chung cat khong co cong dong
    thuan. Do CHINH LA cau hinh BL-5, va no dung chung ma nguon, chung so tham
    so voi cau hinh day du.
    """
    if lambda_A == 0.0:
        return torch.ones_like(A)
    return 1.0 + lambda_A * A


def overlap_stats(m_key: np.ndarray, m_sum: np.ndarray,
                  mask: Optional[np.ndarray] = None, top_k: int = 10) -> dict:
    """Do do chong lan giua hai ban do — PHEP KIEM RE CHAY TRUOC TN-08.

    B6 muc 8.1 canh bao: neu hai ban do gan nhu khong giao nhau thi A(i) phang
    va lambda_A vo nghia; neu tuong quan qua cao thi phep min khong loc duoc gi.
    Ca hai thai cuc deu bac bo GT-3 TRUOC khi tieu mot suat huan luyen.

    Tra ve:
      pearson      — tuong quan tuyen tinh giua hai ban do
      jaccard_topk — ty le trung nhau giua top-k tu noi bat cua hai ben
      flatness     — do lech chuan cua A; gan 0 nghia la ban do phang (vo dung)
    """
    if mask is None:
        mask = np.ones_like(m_key, dtype=bool)
    if mask.sum() < 2:
        return {"pearson": float("nan"), "jaccard_topk": float("nan"), "flatness": 0.0}
    a = normalize_saliency(m_key, mask)[mask]
    b = normalize_saliency(m_sum, mask)[mask]
    if a.std() < EPS or b.std() < EPS:
        pearson = float("nan")
    else:
        pearson = float(np.corrcoef(a, b)[0, 1])
    k = min(top_k, len(a))
    ta = set(np.argsort(-a)[:k].tolist())
    tb = set(np.argsort(-b)[:k].tolist())
    jac = len(ta & tb) / max(len(ta | tb), 1)
    A = agreement_map(m_key, m_sum, mask)
    return {"pearson": pearson, "jaccard_topk": float(jac), "flatness": float(A[mask].std())}
