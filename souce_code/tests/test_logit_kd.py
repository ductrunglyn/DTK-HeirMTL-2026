"""tests/test_logit_kd.py — kiem duong chung cat theo LOGIT (BL-2 / GT-2).

Khong can GPU, khong can giao vien that: dung cache gia va kiem tinh chat.
"""
import sys
import tempfile
from pathlib import Path

import numpy as np
import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fkd.cache import FeatureCacheWriter
from fkd.losses import logit_distill_key
from fkd.trainer import FKDTrainer

C = 5


def _fake_cache(d, ids, n_words, rng):
    with FeatureCacheWriter(d, "train", "keylogit", dim=C) as w:
        for aid, M in zip(ids, n_words):
            p = rng.random((M, C)).astype(np.float32)
            p /= p.sum(1, keepdims=True)
            w.add(aid, p, (1.0 - p[:, 0]).astype(np.float32))


def test_kl_bang_khong_khi_trung_khop():
    """Hoc sinh du doan y het giao vien -> KL phai la 0."""
    q = torch.tensor([[[0.7, 0.1, 0.05, 0.1, 0.05]]])
    T = 2.0
    # emission sao cho softmax(emission/T) == q
    em = torch.log(q) * T
    loss = logit_distill_key(em, q, torch.ones(1, 1, dtype=torch.bool), T)
    assert loss.item() == pytest.approx(0.0, abs=1e-5)


def test_kl_duong_khi_lech():
    q = torch.tensor([[[0.9, 0.025, 0.025, 0.025, 0.025]]])
    em = torch.zeros(1, 1, C)          # hoc sinh doan deu
    loss = logit_distill_key(em, q, torch.ones(1, 1, dtype=torch.bool), 2.0)
    assert loss.item() > 0.1


def test_mask_loai_bo_vi_tri_gia():
    q = torch.rand(1, 4, C); q /= q.sum(-1, keepdim=True)
    em = torch.randn(1, 4, C)
    m_all = torch.ones(1, 4, dtype=torch.bool)
    m_one = torch.tensor([[True, False, False, False]])
    assert logit_distill_key(em, q, m_all, 2.0).item() != \
           logit_distill_key(em, q, m_one, 2.0).item()


def test_khong_co_vi_tri_hop_le_thi_bang_khong_va_giu_autograd():
    em = torch.randn(1, 3, C, requires_grad=True)
    q = torch.full((1, 3, C), 1.0 / C)
    loss = logit_distill_key(em, q, torch.zeros(1, 3, dtype=torch.bool), 2.0)
    assert loss.item() == 0.0
    loss.backward()                      # khong duoc no dut do thi
    assert em.grad is not None


def test_trainer_logit_khong_gan_lop_chieu_nao():
    """YC-04: BL-2 phai co 0 tham so them, neu khong phan bien se noi rang
    feature-KD thang chi vi no co lop chieu."""
    rng = np.random.default_rng(0)
    d = tempfile.mkdtemp()
    _fake_cache(d, ["a", "b"], [6, 4], rng)
    tr = FKDTrainer(cache_dir=d, split="train", kd_mode="logit", use_sum=True)
    assert tr.use_sum is False           # nhanh tom tat bi bo, co canh bao
    model = torch.nn.Linear(2, 2)
    before = sum(p.numel() for p in model.parameters())
    tr.attach(model, "cpu")
    assert sum(p.numel() for p in model.parameters()) == before
    assert not any("fkd_proj" in n for n, _ in model.named_parameters())


def test_trainer_logit_tinh_duoc_va_co_gradient():
    rng = np.random.default_rng(1)
    d = tempfile.mkdtemp()
    _fake_cache(d, ["a", "b"], [6, 4], rng)
    tr = FKDTrainer(cache_dir=d, split="train", kd_mode="logit")
    tr.attach(torch.nn.Linear(2, 2), "cpu")

    B, L = 2, 8
    em = torch.randn(B, L, C, requires_grad=True)
    token_maps = [[0, 0, 1, 2, 3, 4, 5, 5], [0, 1, 1, 2, 3, 3, 3, 3]]
    kd_key, kd_sum = tr.distill_losses(
        torch.zeros(B, L, 300), torch.zeros(B, L, 300),
        ["a", "b"], token_maps, "cpu", key_emissions=em,
    )
    assert kd_key.item() > 0.0
    assert kd_sum.item() == 0.0          # nhanh tom tat khong tham gia
    kd_key.backward()
    assert em.grad is not None and em.grad.abs().sum() > 0


def test_trainer_logit_bao_loi_neu_thieu_emission():
    rng = np.random.default_rng(2)
    d = tempfile.mkdtemp()
    _fake_cache(d, ["a"], [3], rng)
    tr = FKDTrainer(cache_dir=d, split="train", kd_mode="logit")
    with pytest.raises(ValueError, match="key_emissions"):
        tr.distill_losses(torch.zeros(1, 4, 300), torch.zeros(1, 4, 300),
                          ["a"], [[0, 1, 2, 2]], "cpu")
