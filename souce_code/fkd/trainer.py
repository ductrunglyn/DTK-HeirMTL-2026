"""fkd/trainer.py — Dieu phoi chung cat trong vong huan luyen.

Doi tuong FKDTrainer la thu duy nhat ma transmtl/train.py biet den. No lo:
  - nap cache dac trung hai giao vien
  - gan hai lop chieu P_key / P_sum vao model (QD-010)
  - tinh ban do dong thuan A(i) va trong so omega (QD-008)
  - tinh hai mat mat chung cat
  - lich warmup he so beta (RR-06: nhanh CRF von hay sup, khong bat het luc ngay)
  - bo lop chieu khi luu checkpoint suy luan (YC-04)

QUAN TRONG VE YC-04. Hai lop chieu duoc gan vao model bang setattr de optimizer
nhin thay chung, nhung chung KHONG thuoc kien truc hoc sinh. Truoc khi danh gia
phai goi strip_checkpoint(); tester.py se bao loi neu con sot.
"""
import logging
from typing import Dict, List, Optional, Tuple

import numpy as np
import torch
import torch.nn as nn

from .agreement import agreement_map, agreement_weights
from .alignment import pool_student_to_words
from .cache import FeatureCache
from .losses import logit_distill_key, weighted_cosine_distill

logger = logging.getLogger("fkd.trainer")

PROJ_PREFIX = "fkd_proj"     # phai khop fkd_keywords trong transmtl/train.py


class FKDTrainer:
    """Che do chay duoc dieu khien bang 3 co, tuong ung cac cau hinh trong B4:

        use_key=True,  use_sum=False, lambda_A=0   -> BL-3 (mot giao vien, tu khoa)
        use_key=False, use_sum=True,  lambda_A=0   -> BL-4 (mot giao vien, tom tat)
        use_key=True,  use_sum=True,  lambda_A=0   -> BL-5 (hai giao vien, khong hoa giai)
        use_key=True,  use_sum=True,  lambda_A>0   -> cau hinh DAY DU
        shuffle_teacher=True                       -> BL-6 (doi chung nhieu, GT-4)

    BL-5 va cau hinh day du dung CHUNG ma nguon va CHUNG so tham so — chi khac
    mot vo huong lambda_A. Do la ablation khop tham so tuyet doi (LL-07).
    """

    def __init__(
        self,
        cache_dir: str,
        split: str = "train",
        d_model: int = 300,
        teacher_dim: int = 768,          # dung cho ca hai nhanh neu khong ghi rieng
        teacher_dim_key: Optional[int] = None,
        teacher_dim_sum: Optional[int] = None,
        beta_max: float = 1.0,
        beta_warmup_epochs: int = 5,
        lambda_A: float = 1.0,
        use_key: bool = True,
        use_sum: bool = True,
        shuffle_teacher: bool = False,
        shuffle_seed: int = 12345,
        # BL-2 (GT-2): "logit" chung cat tren khong gian NHAN thay vi khong gian
        # bieu dien. Ca luan diem cua bai la chuyen tu logit sang feature, nen
        # nhanh nay la doi chung BAT BUOC chu khong phai tuy chon.
        kd_mode: str = "feature",
        kd_temperature: float = 2.0,
    ):
        self.beta_max = float(beta_max)
        self.warmup = int(beta_warmup_epochs)
        self.lambda_A = float(lambda_A)
        self.use_key = use_key
        self.use_sum = use_sum
        self.shuffle_teacher = shuffle_teacher
        self.d_model = d_model
        self.teacher_dim = teacher_dim
        # QD-015: hai giao vien co the KHAC chieu an. PhoBERT-base va ViT5-base
        # deu 768 nen mot bien dung chung van chay — nhung doi giao vien tu khoa
        # sang xlm-roberta-large (1024) thi no vo, va vo o TN-05 voi loi lech
        # kich thuoc kho truy chu khong vo ngay tai day.
        self.teacher_dim_key = teacher_dim_key or teacher_dim
        self.teacher_dim_sum = teacher_dim_sum or teacher_dim

        if kd_mode not in ("feature", "logit"):
            raise ValueError(f"kd_mode phai la 'feature' hoac 'logit', nhan '{kd_mode}'")
        self.kd_mode = kd_mode
        self.kd_temperature = float(kd_temperature)

        if kd_mode == "logit":
            # Chung cat logit chi co nghia cho nhanh tu khoa: nhanh tom tat sinh
            # chuoi tu vung 40k, muc tieu mem tren do vua khong cache noi vua
            # khong phai thu B6 dang so sanh.
            if use_sum:
                logger.warning(
                    "kd_mode='logit': BO nhanh tom tat. Chung cat logit chi ap "
                    "dung cho nhanh tu khoa (5 nhan BIOES); nhanh tom tat sinh "
                    "chuoi tren tu vung 40k nen khong cache muc tieu mem duoc.")
            self.use_sum = use_sum = False
            self.cache_key = FeatureCache(cache_dir, split, "keylogit")
            self.cache_sum = None
        else:
            self.cache_key = FeatureCache(cache_dir, split, "key") if use_key else None
            self.cache_sum = FeatureCache(cache_dir, split, "sum") if use_sum else None

        # BL-6: hoan vi anh xa article -> dac trung. Kien truc, so tham so va
        # lich huan luyen giu NGUYEN; chi noi dung tri thuc bi lam sai bai.
        self._perm: Optional[Dict[str, str]] = None
        if shuffle_teacher:
            ref = self.cache_key or self.cache_sum
            ids = sorted(ref.id2row.keys())
            rng = np.random.RandomState(shuffle_seed)
            self._perm = dict(zip(ids, [ids[i] for i in rng.permutation(len(ids))]))
            logger.warning("FKD: BAT doi chung hoan vi (BL-6) — %d bai bi trao dac trung", len(ids))

        self.proj_key: Optional[nn.Module] = None
        self.proj_sum: Optional[nn.Module] = None
        self._stat = {"kd_key": 0.0, "kd_sum": 0.0, "n": 0, "beta": 0.0, "miss": 0}

    # ---------------------------------------------------------------- #
    def attach(self, model: nn.Module, device) -> None:
        """Gan hai lop chieu 300 -> 768 vao model.

        Chieu LEN khong gian giao vien (kieu TinyBERT) chu khong nen giao vien
        xuong 300 chieu: nen xuong se vut bo chinh thu ta muon truyen (B6 muc 3.6).
        """
        if self.kd_mode == "logit":
            # KHONG co lop chieu nao: hoc sinh da san sinh ra 5 emission, so
            # thang voi phan bo cua giao vien. Day cung la ly do BL-2 khong the
            # bi phan bien la "hon nho them tham so".
            logger.info("FKD logit: khong gan lop chieu nao (0 tham so them).")
            return

        if self.use_key:
            self.proj_key = nn.Linear(self.d_model, self.teacher_dim_key).to(device)
            setattr(model, f"{PROJ_PREFIX}_key", self.proj_key)
        if self.use_sum:
            self.proj_sum = nn.Linear(self.d_model, self.teacher_dim_sum).to(device)
            setattr(model, f"{PROJ_PREFIX}_sum", self.proj_sum)

        # Kiem ngay chieu cua lop chieu co khop cache khong. Sai o day se bieu
        # hien thanh loi nhan ma tran mo ho o giua vong huan luyen.
        for nhanh, cache, proj in (("key", self.cache_key, self.proj_key),
                                   ("sum", self.cache_sum, self.proj_sum)):
            if cache is None or proj is None:
                continue
            d_cache = int(cache.dim)
            if d_cache != proj.out_features:
                raise ValueError(
                    f"FKD nhanh '{nhanh}': lop chieu ra {proj.out_features} chieu "
                    f"nhung cache giao vien co {d_cache} chieu. Truyen "
                    f"teacher_dim_{nhanh}={d_cache} khi khoi tao FKDTrainer."
                )

    def describe(self) -> str:
        parts = []
        if self.use_key:
            parts.append(f"key({len(self.cache_key)} bai)")
        if self.use_sum:
            parts.append(f"sum({len(self.cache_sum)} bai)")
        cfg = (f"mode={self.kd_mode} beta_max={self.beta_max} "
               f"warmup={self.warmup} lambda_A={self.lambda_A}")
        if self.kd_mode == "logit":
            cfg += f" T={self.kd_temperature}"
        if self.shuffle_teacher:
            cfg += " [HOAN VI - BL-6]"
        return f"{' + '.join(parts) or 'khong giao vien'} | {cfg}"

    def beta_at(self, epoch: int) -> float:
        """Tang dan 0 -> beta_max trong `warmup` epoch dau (RR-06).

        Nhanh CRF von de sup ve nghiem tam thuong 'toan O'; bat het luc chung
        cat ngay epoch 1 la them mot luc keo vao dung cho yeu nhat.
        """
        if self.warmup <= 0:
            return self.beta_max
        return self.beta_max * min(1.0, epoch / float(self.warmup))

    # ---------------------------------------------------------------- #
    def _lookup(self, article_id: str):
        aid = self._perm.get(str(article_id), str(article_id)) if self._perm else str(article_id)
        fk = self.cache_key.get(aid) if self.cache_key else None
        fs = self.cache_sum.get(aid) if self.cache_sum else None
        return fk, fs

    def distill_losses(
        self,
        branch_key: torch.Tensor,     # (B, L, d)
        branch_sum: torch.Tensor,     # (B, L, d)
        article_ids: List[str],
        token_maps: List[List[int]],
        device,
        key_emissions: Optional[torch.Tensor] = None,   # (B, L, 5) — chi cho BL-2
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """Tinh (kd_key, kd_sum) cho ca batch."""
        if self.kd_mode == "logit":
            if key_emissions is None:
                raise ValueError(
                    "kd_mode='logit' can key_emissions cua hoc sinh. "
                    "transmtl/train.py phai truyen out['key_emissions'] vao.")
            return self._logit_losses(key_emissions, article_ids, token_maps, device)

        B, L, _ = branch_key.shape

        feats_k, feats_s, sal_k, sal_s, n_words = [], [], [], [], []
        n_miss = 0
        for aid in article_ids:
            fk, fs = self._lookup(aid)
            if (self.use_key and fk is None) or (self.use_sum and fs is None):
                n_miss += 1
                feats_k.append(None); feats_s.append(None)
                sal_k.append(None); sal_s.append(None); n_words.append(0)
                continue
            M = (fk[0].shape[0] if fk is not None else fs[0].shape[0])
            feats_k.append(fk[0] if fk else None); sal_k.append(fk[1] if fk else None)
            feats_s.append(fs[0] if fs else None); sal_s.append(fs[1] if fs else None)
            n_words.append(M)
        self._stat["miss"] += n_miss

        # Hoc sinh chi doc LEN_IN=512 token dau nen chi "thay" phan dau luoi tu,
        # trong khi cache giao vien giu TOAN bai. Cat theo phan hoc sinh that su
        # thay: vua dung ve ngu nghia (khong the day tu ma hoc sinh khong doc),
        # vua tranh cap phat tensor (B, M_toan_bai, 768) vo ich cho bai dai.
        for b, tm in enumerate(token_maps):
            if n_words[b] == 0:
                continue
            seen = (max(tm[: branch_key.shape[1]]) + 1) if tm else 0
            n_words[b] = min(n_words[b], seen)

        M_max = max(n_words) if n_words else 0
        if M_max == 0:
            z = branch_key.sum() * 0.0
            return z, z

        # pad mask cua hoc sinh: token thu i la that neu i < len(token_map)
        pad_mask = torch.zeros(B, L, dtype=torch.bool, device=device)
        for b, tm in enumerate(token_maps):
            pad_mask[b, : min(L, len(tm))] = True

        Tk = torch.zeros(B, M_max, self.teacher_dim, device=device)
        Ts = torch.zeros(B, M_max, self.teacher_dim, device=device)
        omega = torch.ones(B, M_max, device=device)
        tmask = torch.zeros(B, M_max, dtype=torch.bool, device=device)

        for b, M in enumerate(n_words):
            if M == 0:
                continue
            tmask[b, :M] = True
            if feats_k[b] is not None:
                Tk[b, :M] = torch.from_numpy(feats_k[b]).to(device)
            if feats_s[b] is not None:
                Ts[b, :M] = torch.from_numpy(feats_s[b]).to(device)
            # ban do dong thuan chi tinh duoc khi CO CA HAI giao vien
            if self.lambda_A > 0.0 and sal_k[b] is not None and sal_s[b] is not None:
                A = agreement_map(sal_k[b], sal_s[b])
                omega[b, :M] = agreement_weights(
                    torch.from_numpy(A).to(device), self.lambda_A
                )

        zero = branch_key.sum() * 0.0
        kd_key, kd_sum = zero, zero

        if self.use_key and self.proj_key is not None:
            u, umask = pool_student_to_words(branch_key, token_maps, n_words, pad_mask)
            u = u[:, :M_max]; umask = umask[:, :M_max]
            kd_key = weighted_cosine_distill(self.proj_key(u), Tk, umask & tmask, omega)

        if self.use_sum and self.proj_sum is not None:
            s, smask = pool_student_to_words(branch_sum, token_maps, n_words, pad_mask)
            s = s[:, :M_max]; smask = smask[:, :M_max]
            kd_sum = weighted_cosine_distill(self.proj_sum(s), Ts, smask & tmask, omega)

        return kd_key, kd_sum

    # ---------------------------------------------------------------- #
    def _logit_losses(self, key_emissions, article_ids, token_maps, device):
        """BL-2: KL giua phan bo nhan cua giao vien va emission cua hoc sinh.

        Can chinh y het nhanh dac trung — cung luoi tu (QD-009), cung cach cat
        theo phan hoc sinh that su doc. Chi khac: gop o day la gop EMISSION chu
        khong phai bieu dien an, va khong co lop chieu nao.
        """
        B, L, C = key_emissions.shape
        probs, n_words = [], []
        n_miss = 0
        for aid in article_ids:
            fk, _ = self._lookup(aid)
            if fk is None:
                n_miss += 1
                probs.append(None); n_words.append(0)
                continue
            probs.append(fk[0]); n_words.append(fk[0].shape[0])
        self._stat["miss"] += n_miss

        for b, tm in enumerate(token_maps):
            if n_words[b] == 0:
                continue
            seen = (max(tm[:L]) + 1) if tm else 0
            n_words[b] = min(n_words[b], seen)

        M_max = max(n_words) if n_words else 0
        zero = key_emissions.sum() * 0.0
        if M_max == 0:
            return zero, zero

        pad_mask = torch.zeros(B, L, dtype=torch.bool, device=device)
        for b, tm in enumerate(token_maps):
            pad_mask[b, : min(L, len(tm))] = True

        Tq = torch.zeros(B, M_max, C, device=device)
        tmask = torch.zeros(B, M_max, dtype=torch.bool, device=device)
        for b, M in enumerate(n_words):
            if M == 0:
                continue
            tmask[b, :M] = True
            Tq[b, :M] = torch.from_numpy(probs[b][:M]).to(device)

        u, umask = pool_student_to_words(key_emissions, token_maps, n_words, pad_mask)
        u = u[:, :M_max]; umask = umask[:, :M_max]
        kd_key = logit_distill_key(u, Tq, umask & tmask, self.kd_temperature)
        return kd_key, zero

    # ---------------------------------------------------------------- #
    def log_batch(self, kd_key, kd_sum, beta: float) -> None:
        self._stat["kd_key"] += float(kd_key.detach().item())
        self._stat["kd_sum"] += float(kd_sum.detach().item())
        self._stat["n"] += 1
        self._stat["beta"] = beta

    def epoch_report(self, epoch: int) -> str:
        n = max(self._stat["n"], 1)
        msg = (f"FKD: beta={self._stat['beta']:.3f} | "
               f"kd_key={self._stat['kd_key']/n:.4f} | "
               f"kd_sum={self._stat['kd_sum']/n:.4f}")
        if self._stat["miss"]:
            msg += f" | THIEU cache {self._stat['miss']} bai"
        self._stat = {"kd_key": 0.0, "kd_sum": 0.0, "n": 0,
                      "beta": self._stat["beta"], "miss": 0}
        return msg

    def close(self) -> None:
        pass


def strip_checkpoint(state: dict) -> dict:
    """Bo moi tham so lop chieu FKD khoi state_dict truoc khi luu/danh gia.

    Day la thao tac thuc thi YC-04: mo hinh dem di do va dem di trien khai phai
    DUNG BANG baseline ve so tham so.
    """
    return {k: v for k, v in state.items() if PROJ_PREFIX not in k}
