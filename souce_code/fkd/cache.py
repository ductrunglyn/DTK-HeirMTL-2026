"""fkd/cache.py — Kho dac trung giao vien tren dia.

Vi sao phai cache. Giao vien bi DONG BANG nen dac trung cua mot bai la bat bien
qua moi epoch va moi cau hinh. Chay lai ViT5 + BARTpho moi batch la lang phi
thuan tuy, va con lam thoi gian huan luyen phu thuoc vao giao vien — dieu tra
nguoc muc tieu "toan bo chi phi nam o giai doan huan luyen mot lan".

Dinh dang. Moi (split, teacher) gom hai file:

    <split>__<teacher>.feats   memmap float16, shape (tong_so_tu, dim)
                               dim = 768 (ViT5-base) hoac 1024 (BARTpho) — QD-020
    <split>__<teacher>.index   npz: offsets (N+1,) int64
                                    saliency (tong_so_tu,) float16
                                    n_words  (N,) int32
                                    ids      (N,) chuoi article_id

Bai thu i chiem cac hang [offsets[i], offsets[i+1]).

Dung memmap chu khong dung npz nguyen khoi: 19.513 bai x ~350 tu x 768 chieu
fp16 ~ 10 GB (ViT5) va ~14 GB (BARTpho). Nap ca vao RAM cho hai giao vien cong
them qua trinh huan luyen thi cham nguong 52 GB kha dung (A3 muc 1, RR-09).
memmap cho phep he dieu hanh tu quan ly phan nao nam trong bo nho.
"""
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import logging

import numpy as np

logger = logging.getLogger("fkd.cache")

FEAT_DIM = 768
DTYPE = np.float16


class FeatureCacheWriter:
    """Ghi dan tung bai. Dung trong scripts/extract_teacher.py."""

    def __init__(self, cache_dir: str, split: str, teacher: str, dim: int, *,
                 model_name: str = ""):
        # `dim` BAT BUOC khi GHI (khong con mac dinh 768): ViT5 la 768 con BARTpho
        # la 1024. Quen doi se ghi ra cache lech chieu — assert o add() se bat,
        # nhung bat ngay o day thi thong bao ro rang hon.
        if not isinstance(dim, int) or dim <= 0:
            raise ValueError(f"dim phai la so nguyen duong, nhan {dim!r}. "
                             "Lay tu Seq2SeqTeacher.hidden_size.")
        self.model_name = model_name
        self.dir = Path(cache_dir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.stem = self.dir / f"{split}__{teacher}"
        self.dim = dim
        self._fp = open(f"{self.stem}.feats", "wb")
        self._offsets: List[int] = [0]
        self._sal: List[np.ndarray] = []
        self._n_words: List[int] = []
        self._ids: List[str] = []

    def add(self, article_id: str, feats: np.ndarray, saliency: np.ndarray) -> None:
        assert feats.ndim == 2 and feats.shape[1] == self.dim, feats.shape
        assert feats.shape[0] == saliency.shape[0], (feats.shape, saliency.shape)
        self._fp.write(np.ascontiguousarray(feats, dtype=DTYPE).tobytes())
        self._offsets.append(self._offsets[-1] + feats.shape[0])
        self._sal.append(saliency.astype(DTYPE))
        self._n_words.append(int(feats.shape[0]))
        self._ids.append(str(article_id))

    def close(self) -> None:
        self._fp.close()
        np.savez(
            f"{self.stem}.index",
            offsets=np.asarray(self._offsets, dtype=np.int64),
            saliency=np.concatenate(self._sal) if self._sal else np.zeros(0, DTYPE),
            n_words=np.asarray(self._n_words, dtype=np.int32),
            ids=np.asarray(self._ids, dtype=object),
            # Ghi chieu THAT vao index. Khong co no thi FeatureCache phai tin
            # vao tham so `dim` nguoi goi truyen vao, va np.memmap voi dim sai
            # se dinh dang lai IM LANG thanh du lieu rac chu khong bao loi.
            # Quan trong tu QD-015: hai giao vien co the khac chieu an
            # (xlm-roberta-large 1024 so voi ViT5-base 768).
            dim=np.int32(self.dim),
            # Ghi ten mo hinh de truy nguon: cache "key" cua ViT5 va cua BARTpho
            # cung ten file nhung khac chieu va khac phan phoi.
            model_name=np.asarray(self.model_name, dtype=object),
        )

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class FeatureCache:
    """Doc dac trung + do noi bat theo article_id."""

    def __init__(self, cache_dir: str, split: str, teacher: str, dim: int = FEAT_DIM):
        self.stem = Path(cache_dir) / f"{split}__{teacher}"
        idx_path = f"{self.stem}.index.npz"
        if not Path(idx_path).exists():
            raise FileNotFoundError(
                f"Thieu cache giao vien: {idx_path}\n"
                f"Chay truoc: python scripts/extract_teacher.py --split {split} --teacher {teacher}"
            )
        z = np.load(idx_path, allow_pickle=True)
        self.offsets = z["offsets"]
        self.saliency = z["saliency"]
        self.n_words = z["n_words"]
        # Uu tien chieu ghi trong file; tham so `dim` chi la du phong cho cache
        # cu chua co truong nay.
        if "dim" in z.files:
            self.dim = int(z["dim"])
            if dim is not None and int(dim) != self.dim:
                logger.warning(
                    "Cache %s co dim=%d nhung nguoi goi truyen dim=%d — dung theo file.",
                    self.stem, self.dim, int(dim))
        else:
            self.dim = dim
        dim = self.dim
        self.id2row: Dict[str, int] = {str(a): i for i, a in enumerate(z["ids"])}
        total = int(self.offsets[-1])
        self.feats = np.memmap(f"{self.stem}.feats", dtype=DTYPE, mode="r",
                               shape=(total, dim))

    def __contains__(self, article_id: str) -> bool:
        return str(article_id) in self.id2row

    def get(self, article_id: str) -> Optional[Tuple[np.ndarray, np.ndarray]]:
        """Tra ve (feats (M,768) float32, saliency (M,) float32) hoac None."""
        r = self.id2row.get(str(article_id))
        if r is None:
            return None
        a, b = int(self.offsets[r]), int(self.offsets[r + 1])
        return (np.asarray(self.feats[a:b], dtype=np.float32),
                np.asarray(self.saliency[a:b], dtype=np.float32))

    def coverage(self, article_ids: List[str]) -> float:
        if not article_ids:
            return 0.0
        return sum(1 for a in article_ids if str(a) in self.id2row) / len(article_ids)

    def __len__(self) -> int:
        return len(self.id2row)
