"""tests/test_alignment.py — Kiem thu lop can chinh (QD-009).

Vi sao rieng phan nay phai co test. Lech can chinh giua ba bo tokenizer la loai
loi HONG LANG LE: mo hinh van chay, mat mat van giam, chi co dieu hoc sinh dang
hoc dac trung cua SAI VI TRI. Khong co test thi khong the phat hien.

Chay: python -m pytest tests/ -q
      hoac: python tests/test_alignment.py
"""
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fkd.agreement import agreement_map, agreement_weights, normalize_saliency
from fkd.alignment import (offsets_to_word_ids, pool_scores_to_words,
                           pool_student_to_words, pool_subwords_to_words)


def test_offsets_to_word_ids_khop_dung():
    # "Thu tuong Pham Minh Chinh" — 4 tu
    word_spans = [("Thu", 0, 3), ("tuong", 4, 9), ("Pham", 10, 14), ("Minh", 15, 19)]
    offsets = [(0, 3), (4, 9), (10, 12), (12, 14), (15, 19)]  # "Pham" bi cat 2 subword
    wid = offsets_to_word_ids(offsets, word_spans)
    assert wid.tolist() == [0, 1, 2, 2, 3], wid.tolist()


def test_offsets_bo_qua_token_dac_biet():
    word_spans = [("abc", 0, 3)]
    offsets = [(0, 0), (0, 3), (0, 0)]     # <s> abc </s>
    wid = offsets_to_word_ids(offsets, word_spans)
    assert wid.tolist() == [-1, 0, -1]


def test_pool_subwords_trung_binh_dung():
    hidden = np.array([[1.0, 1.0], [3.0, 3.0], [5.0, 5.0]], dtype=np.float32)
    wid = np.array([0, 0, 1], dtype=np.int32)
    feats, mask = pool_subwords_to_words(hidden, wid, n_words=3)
    assert np.allclose(feats[0], [2.0, 2.0])    # trung binh cua 1 va 3
    assert np.allclose(feats[1], [5.0, 5.0])
    assert np.allclose(feats[2], [0.0, 0.0])    # tu khong co subword
    assert mask.tolist() == [True, True, False]


def test_pool_scores_lay_max():
    sc = np.array([0.1, 0.9, 0.4], dtype=np.float32)
    wid = np.array([0, 0, 1], dtype=np.int32)
    out = pool_scores_to_words(sc, wid, n_words=2, reduce="max")
    assert np.allclose(out, [0.9, 0.4])


def test_pool_student_giu_gradient():
    """Gop muc tu phai nam trong do thi autograd — neu khong thi khong hoc duoc."""
    B, L, d = 2, 5, 3
    branch = torch.randn(B, L, d, requires_grad=True)
    token_maps = [[0, 0, 1, 1, 2], [0, 1, 1]]
    n_words = [3, 2]
    pad = torch.tensor([[1, 1, 1, 1, 1], [1, 1, 1, 0, 0]], dtype=torch.bool)
    words, mask = pool_student_to_words(branch, token_maps, n_words, pad)
    assert words.shape == (B, 3, d)
    assert words.requires_grad, "mat gradient -> chung cat se khong cap nhat hoc sinh"
    # bai 0: tu 0 = trung binh token 0,1
    assert torch.allclose(words[0, 0], branch[0, :2].mean(dim=0), atol=1e-6)
    # bai 1 chi co 2 tu, vi tri thu 3 phai bi mask
    assert mask[1].tolist() == [True, True, False]
    words.sum().backward()
    assert branch.grad is not None


def test_agreement_min_ha_trong_so_khi_mot_ben_khong_dong_y():
    # tu 0: ca hai cung cao | tu 1: chi PhoBERT cao | tu 2: chi ViT5 cao
    m_key = np.array([1.0, 1.0, 0.0], dtype=np.float32)
    m_sum = np.array([1.0, 0.0, 1.0], dtype=np.float32)
    A = agreement_map(m_key, m_sum)
    assert A[0] > A[1] and A[0] > A[2], "phep min phai uu tien vung DONG THUAN"


def test_agreement_ban_do_phang_thi_khong_uu_tien():
    m = np.ones(5, dtype=np.float32)
    A = agreement_map(m, m)
    assert np.allclose(A, 0.0), "moi tu bang nhau -> khong tu nao duoc uu tien"


def test_lambda_khong_thi_omega_bang_mot():
    """lambda_A=0 phai cho DUNG cau hinh BL-5 — day la co so cua LL-07."""
    A = torch.rand(4, 7)
    w = agreement_weights(A, 0.0)
    assert torch.allclose(w, torch.ones_like(w))


def test_normalize_saliency_ve_khoang_don_vi():
    m = np.array([2.0, 4.0, 6.0], dtype=np.float32)
    out = normalize_saliency(m)
    assert np.isclose(out.min(), 0.0) and np.isclose(out.max(), 1.0)


if __name__ == "__main__":
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"  ok   {name}")
            except AssertionError as e:
                fails += 1
                print(f"  FAIL {name}: {e}")
    print(f"\n{'TAT CA DAT' if not fails else f'{fails} test HONG'}")
    raise SystemExit(1 if fails else 0)
