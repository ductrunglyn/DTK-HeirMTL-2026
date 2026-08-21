"""fkd/alignment.py — Luoi tu chung cho ba bo tokenizer (QD-009).

Bai toan: hoc sinh dung ByteLevelBPE 40k, PhoBERT dung BPE tren van ban da tach
tu, ViT5 dung SentencePiece. Ba bo cat chuoi khac nhau nen KHONG the khop theo
chi so token. Giai phap: quy ca ba ve mot LUOI TU chung, xac dinh bang offset
ky tu tren van ban goc.

    van ban goc
        |
        v  get_word_spans()  (da co san trong transmtl/preprocessing.py)
    luoi tu w_1 .. w_M   <- moc chung
        ^          ^          ^
        |          |          |
   hoc sinh    PhoBERT      ViT5      (moi ben gop subword -> tu bang offset)

Moi ham o day deu tra ve tensor/array co hang thu nhat la M (so tu), nen sau do
so sanh theo tung vi tri la co nghia.
"""
from typing import List, Sequence, Tuple

import numpy as np
import torch


def offsets_to_word_ids(
    offsets: Sequence[Tuple[int, int]],
    word_spans: Sequence[Tuple[str, int, int]],
) -> np.ndarray:
    """Anh xa moi subword -> chi so tu, dua tren chong lan span ky tu.

    offsets:    [(start, end)] cua tung subword, do tokenizer cung cap
    word_spans: [(word, start, end)] tu get_word_spans()

    Tra ve mang (len(offsets),) int32; -1 nghia la subword khong thuoc tu nao
    (thuong la token dac biet nhu <s>, </s>, hoac khoang trang).

    Dung con tro chay tuyen tinh nen chi phi O(n_subword + n_word), khong phai
    O(n*m) nhu vong long nhau.
    """
    word_ids = np.full(len(offsets), -1, dtype=np.int32)
    if not word_spans:
        return word_ids
    w = 0
    n_w = len(word_spans)
    for t, (ts, te) in enumerate(offsets):
        if te <= ts:  # token rong / token dac biet
            continue
        # tien con tro tu toi khi tu ket thuc sau diem bat dau cua token
        while w < n_w and word_spans[w][2] <= ts:
            w += 1
        if w >= n_w:
            break
        _, ws, we = word_spans[w]
        # chong lan that su thi moi gan
        if ts < we and te > ws:
            word_ids[t] = w
    return word_ids


def pool_subwords_to_words(
    hidden: np.ndarray,
    word_ids: np.ndarray,
    n_words: int,
) -> Tuple[np.ndarray, np.ndarray]:
    """Gop vector subword -> vector tu bang TRUNG BINH CONG.

    hidden:   (T, H) dac trung subword
    word_ids: (T,)   chi so tu cua tung subword, -1 = bo qua
    n_words:  M

    Tra ve:
      feats (M, H) float32 — tu khong co subword nao thi la vector 0
      mask  (M,)   bool    — True o tu THAT SU co du lieu
    """
    H = hidden.shape[1]
    acc = np.zeros((n_words, H), dtype=np.float32)
    cnt = np.zeros(n_words, dtype=np.float32)
    valid = (word_ids >= 0) & (word_ids < n_words)
    if valid.any():
        np.add.at(acc, word_ids[valid], hidden[valid].astype(np.float32))
        np.add.at(cnt, word_ids[valid], 1.0)
    mask = cnt > 0
    acc[mask] /= cnt[mask, None]
    return acc, mask


def pool_scores_to_words(
    scores: np.ndarray,
    word_ids: np.ndarray,
    n_words: int,
    reduce: str = "max",
) -> np.ndarray:
    """Gop diem vo huong (do noi bat) subword -> tu.

    reduce='max'  cho do noi bat: mot tu duoc coi la noi bat neu BAT KY subword
                  nao cua no noi bat (dung cho m_key, m_sum).
    reduce='mean' cho dai luong trung binh.
    """
    out = np.zeros(n_words, dtype=np.float32)
    valid = (word_ids >= 0) & (word_ids < n_words)
    if not valid.any():
        return out
    wi = word_ids[valid]
    sc = scores[valid].astype(np.float32)
    if reduce == "max":
        np.maximum.at(out, wi, sc)
    else:
        cnt = np.zeros(n_words, dtype=np.float32)
        np.add.at(out, wi, sc)
        np.add.at(cnt, wi, 1.0)
        nz = cnt > 0
        out[nz] /= cnt[nz]
    return out


def pool_student_to_words(
    branch: torch.Tensor,
    token_maps: List[List[int]],
    n_words_list: List[int],
    pad_mask: torch.Tensor,
) -> Tuple[torch.Tensor, torch.Tensor]:
    """Gop bieu dien token cua HOC SINH -> muc tu, giu duoc gradient.

    branch:      (B, L, d) — enc_out_key hoac enc_out_sum sau MMoE
    token_maps:  danh sach B phan tu, moi phan tu la token_to_word_map cua bai do
                 (da co san trong MultiTaskDataset, xem transmtl/data.py)
    n_words_list: so tu cua tung bai
    pad_mask:    (B, L) True o vi tri THAT (khong phai padding)

    Tra ve:
      words (B, M_max, d) — trung binh cong cac token thuoc cung mot tu
      mask  (B, M_max)    bool, True o tu that

    Dung scatter_add nen van nam trong do thi tinh toan cua autograd.
    """
    B, L, d = branch.shape
    device = branch.device
    M_max = max(n_words_list) if n_words_list else 1

    idx = torch.zeros(B, L, dtype=torch.long, device=device)
    keep = torch.zeros(B, L, dtype=torch.bool, device=device)
    for b, tm in enumerate(token_maps):
        n_w = n_words_list[b]
        upto = min(L, len(tm))
        if upto == 0 or n_w == 0:
            continue
        arr = torch.as_tensor(tm[:upto], dtype=torch.long, device=device)
        ok = (arr >= 0) & (arr < n_w)
        idx[b, :upto][ok] = arr[ok]
        keep[b, :upto] = ok
    keep = keep & pad_mask

    acc = torch.zeros(B, M_max, d, device=device, dtype=branch.dtype)
    cnt = torch.zeros(B, M_max, device=device, dtype=branch.dtype)
    src = branch * keep.unsqueeze(-1).to(branch.dtype)
    acc.scatter_add_(1, idx.unsqueeze(-1).expand(-1, -1, d), src)
    cnt.scatter_add_(1, idx, keep.to(branch.dtype))

    mask = cnt > 0
    words = acc / cnt.clamp(min=1.0).unsqueeze(-1)
    return words, mask
