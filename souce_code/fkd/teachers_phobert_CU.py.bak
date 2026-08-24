"""fkd/teachers.py — Hai giao vien (QD-007).

Giao vien 1 (tu khoa): vinai/phobert-base + dau phan loai token, CUA SO TRUOT
    2 cua de phu du 512 token cua hoc sinh. Do 2026-08-17: 256 token dau chi
    chua 53,0% tu khoa vang, so voi 60,3% trong 512 -> cat 256 la tu nguyen
    vut 7,3 diem tin hieu giam sat.

Giao vien 2 (tom tat): VietAI/vit5-base GOC (khong phai ban vietnews-summarization,
    xem QA-004: corpus Vietnews lay tu tuoitre/vnexpress/nguoiduatin, trung nguon
    voi du lieu du an -> YC-07).

CACH CAN CHINH. Ca hai giao vien deu duoc token hoa THEO TUNG TU tren luoi tu
chung (QD-009) thay vi token hoa ca cau roi doi chieu offset. Ly do: PhobertTokenizer
la tokenizer cham, khong cung cap return_offsets_mapping on dinh; token hoa theo
tung tu cho anh xa subword->tu DUNG THEO CAU TRUC, khong the lech am tham.
Cai gia la mat ngu canh noi tu, chap nhan duoc vi ta chi can bieu dien theo vi tri.
"""
import logging
from typing import List, Optional, Sequence, Tuple

import numpy as np
import torch
import torch.nn as nn

logger = logging.getLogger("fkd.teachers")

PHOBERT_NAME = "vinai/phobert-base"
VIT5_NAME = "VietAI/vit5-base"
# PhoBERT: config ghi max_position_embeddings=258, NHUNG RoBERTa dich chi so vi
# tri len padding_idx+1 = 2, nen chi so vi tri lon nhat dung duoc la 257 ->
# chuoi toi da 256 token KE CA <s> va </s> -> chi 254 subword noi dung.
# Dat 256 se gay "CUDA error: device-side assert triggered" o LayerNorm cua
# embeddings, va thong bao loi KHONG he chi ra nguyen nhan that.
PHOBERT_MAX = 254
WINDOW_OVERLAP = 32        # B6 muc 3.2


# --------------------------------------------------------------------------- #
#  Tien ich: token hoa theo tung tu tren luoi chung                            #
# --------------------------------------------------------------------------- #
def tokenize_by_word(tokenizer, words: Sequence[str]) -> Tuple[List[int], np.ndarray]:
    """Token hoa tung tu roi noi lai, tra ve (ids, word_ids).

    word_ids[j] = chi so tu ma subword thu j thuoc ve. Dung theo cau truc nen
    khong can offset_mapping.
    """
    ids: List[int] = []
    wid: List[int] = []
    for i, w in enumerate(words):
        piece = tokenizer.encode(w, add_special_tokens=False)
        if not piece:                      # tu bi tokenizer bo (ky tu la)
            piece = [tokenizer.unk_token_id]
        ids.extend(piece)
        wid.extend([i] * len(piece))
    return ids, np.asarray(wid, dtype=np.int32)


def _windows(n: int, size: int, overlap: int):
    """Sinh cac cua (start, end) phu het [0, n) voi do chong lan cho truoc."""
    if n <= size:
        yield 0, n
        return
    step = size - overlap
    s = 0
    while s < n:
        e = min(s + size, n)
        yield s, e
        if e >= n:
            break
        s += step


# --------------------------------------------------------------------------- #
#  Giao vien 1 — tu khoa                                                       #
# --------------------------------------------------------------------------- #
class KeyphraseTeacher(nn.Module):
    """PhoBERT + dau phan loai token BIOES (5 nhan).

    Dung cho CA HAI viec:
      - fine-tune tren train.csv (scripts/train_teacher_key.py)
      - trich dac trung + do noi bat (scripts/extract_teacher.py)
    """

    def __init__(self, model_name: str = PHOBERT_NAME, num_labels: int = 5,
                 dropout: float = 0.1):
        super().__init__()
        from transformers import AutoModel, AutoTokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.encoder = AutoModel.from_pretrained(model_name)
        h = self.encoder.config.hidden_size
        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Linear(h, num_labels)
        self.hidden_size = h
        self.num_labels = num_labels

    def forward(self, input_ids, attention_mask):
        out = self.encoder(input_ids=input_ids, attention_mask=attention_mask)
        hid = out.last_hidden_state
        return self.classifier(self.dropout(hid)), hid

    @torch.no_grad()
    def extract(self, words: Sequence[str], device: str = "cuda"
                ) -> Tuple[np.ndarray, np.ndarray]:
        """Trich dac trung + do noi bat cho mot bai, o MUC TU.

        Tra ve:
          feats (M, 768) float32 — tang an cuoi, gop ve muc tu
          m_key (M,)     float32 — 1 - P(nhan O | tu), tuc "do giong tu khoa"

        Cua so truot: subword nam trong vung chong lan duoc lay TRUNG BINH
        cua hai cua, tranh vet noi.
        """
        M = len(words)
        if M == 0:
            return np.zeros((0, self.hidden_size), np.float32), np.zeros(0, np.float32)

        ids, wid = tokenize_by_word(self.tokenizer, words)
        n_sub = len(ids)
        acc = np.zeros((M, self.hidden_size), np.float32)
        sal = np.zeros(M, np.float32)
        cnt = np.zeros(M, np.float32)

        cls_id = self.tokenizer.cls_token_id
        sep_id = self.tokenizer.sep_token_id
        pad_id = self.tokenizer.pad_token_id or 1

        for s, e in _windows(n_sub, PHOBERT_MAX, WINDOW_OVERLAP):
            chunk = [cls_id] + ids[s:e] + [sep_id]
            inp = torch.tensor([chunk], dtype=torch.long, device=device)
            att = torch.ones_like(inp)
            logits, hid = self.forward(inp, att)
            # bo <s> va </s>
            hid_np = hid[0, 1:-1].float().cpu().numpy()
            prob = torch.softmax(logits[0, 1:-1].float(), dim=-1).cpu().numpy()
            not_o = 1.0 - prob[:, 0]        # nhan 0 = "O" (conf.LABELS)

            w_slice = wid[s:e]
            valid = (w_slice >= 0) & (w_slice < M)
            np.add.at(acc, w_slice[valid], hid_np[valid])
            np.add.at(cnt, w_slice[valid], 1.0)
            np.maximum.at(sal, w_slice[valid], not_o[valid])

        nz = cnt > 0
        acc[nz] /= cnt[nz, None]
        return acc, sal

    @torch.no_grad()
    def extract_probs(self, words: Sequence[str], device: str = "cuda",
                      temperature: float = 1.0) -> Tuple[np.ndarray, np.ndarray]:
        """Trich PHAN BO XAC SUAT 5 nhan BIOES o MUC TU — dung cho BL-2 (GT-2).

        Khac `extract()` o cho tra ve ca 5 chieu chu khong nen ve mot so do noi
        bat. Day la thu ma chung cat theo LOGIT can: muc tieu mem tren khong
        gian nhan, khong phai bieu dien an.

        Tra ve:
          probs (M, 5) float32 — phan bo tren {O, B, I, E, S}, da chuan hoa lai
                                 sau khi trung binh cong cac cua
          sal   (M,)   float32 — 1 - P(O), giu de dung chung ha tang cache

        Trung binh XAC SUAT giua cac cua chu khong trung binh logit: logit cua
        hai lan chay khac nhau khong cung thang do nen cong lai la vo nghia.
        """
        M = len(words)
        if M == 0:
            return np.zeros((0, 5), np.float32), np.zeros(0, np.float32)

        ids, wid = tokenize_by_word(self.tokenizer, words)
        n_sub = len(ids)
        acc = np.zeros((M, self.num_labels), np.float32)
        cnt = np.zeros(M, np.float32)

        cls_id = self.tokenizer.cls_token_id
        sep_id = self.tokenizer.sep_token_id

        for a, b in _windows(n_sub, PHOBERT_MAX, WINDOW_OVERLAP):
            chunk = [cls_id] + ids[a:b] + [sep_id]
            inp = torch.tensor([chunk], dtype=torch.long, device=device)
            logits, _ = self.forward(inp, torch.ones_like(inp))
            prob = torch.softmax(logits[0, 1:-1].float() / temperature,
                                 dim=-1).cpu().numpy()
            w_slice = wid[a:b]
            valid = (w_slice >= 0) & (w_slice < M)
            np.add.at(acc, w_slice[valid], prob[valid])
            np.add.at(cnt, w_slice[valid], 1.0)

        nz = cnt > 0
        acc[nz] /= cnt[nz, None]
        # Tu khong nam trong cua nao -> dat ve phan bo "chac chan O" thay vi
        # toan 0, de KL khong nhan mot phan bo khong hop le.
        acc[~nz, 0] = 1.0
        acc /= np.clip(acc.sum(axis=1, keepdims=True), 1e-8, None)
        return acc.astype(np.float32), (1.0 - acc[:, 0]).astype(np.float32)


# --------------------------------------------------------------------------- #
#  Giao vien 2 — tom tat                                                       #
# --------------------------------------------------------------------------- #
class SummaryTeacher(nn.Module):
    """ViT5 fine-tune tom tat tren train.csv.

    Do noi bat lay tu CROSS-ATTENTION cua decoder chu khong tu trang thai
    encoder — xem LL-08. Ly do ngan: trang thai encoder cho biet mo hinh HIEU
    tung vung the nao, con cross-attention cho biet no THAT SU DUNG vung nao
    khi viet ra ban tom tat. Cau hoi goc cua nghien cuu la cau hoi ve viec
    nhin vao dau.
    """

    def __init__(self, model_name: str = VIT5_NAME):
        super().__init__()
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        self.hidden_size = self.model.config.d_model
        self.max_source = 512

    @torch.no_grad()
    def extract(self, words: Sequence[str], summary: str, device: str = "cuda"
                ) -> Tuple[np.ndarray, np.ndarray]:
        """Trich dac trung encoder + do noi bat cross-attention, o MUC TU.

        words:   luoi tu cua VAN BAN NGUON
        summary: tom tat VANG (chi co luc huan luyen — day la KD, hop le)

        Tra ve:
          feats (M, d) float32
          m_sum (M,)   float32 — khoi luong chu y decoder do vao tung tu
        """
        M = len(words)
        if M == 0:
            return np.zeros((0, self.hidden_size), np.float32), np.zeros(0, np.float32)

        ids, wid = tokenize_by_word(self.tokenizer, words)
        ids = ids[: self.max_source]
        wid = wid[: self.max_source]

        src = torch.tensor([ids], dtype=torch.long, device=device)
        src_att = torch.ones_like(src)
        lab = self.tokenizer(summary or "", return_tensors="pt",
                             truncation=True, max_length=128).input_ids.to(device)

        out = self.model(input_ids=src, attention_mask=src_att, labels=lab,
                         output_attentions=True, output_hidden_states=True)

        enc = out.encoder_last_hidden_state[0].float().cpu().numpy()   # (T_src, d)

        # cross_attentions: tuple theo tang, moi phan tu (B, heads, T_dec, T_src)
        xatt = out.cross_attentions[-1][0]              # tang cuoi
        xatt = xatt.mean(dim=0)                          # trung binh theo head
        sal_tok = xatt.sum(dim=0).float().cpu().numpy()  # cong don moi buoc giai ma
        sal_tok = sal_tok[: len(ids)]

        feats = np.zeros((M, self.hidden_size), np.float32)
        sal = np.zeros(M, np.float32)
        cnt = np.zeros(M, np.float32)
        valid = (wid >= 0) & (wid < M)
        np.add.at(feats, wid[valid], enc[: len(ids)][valid])
        np.add.at(cnt, wid[valid], 1.0)
        np.maximum.at(sal, wid[valid], sal_tok[valid])
        nz = cnt > 0
        feats[nz] /= cnt[nz, None]
        return feats, sal


# --------------------------------------------------------------------------- #
#  Tach tu tieng Viet cho PhoBERT                                              #
# --------------------------------------------------------------------------- #
def get_segmenter() -> Optional[object]:
    """Tra ve bo tach tu VnCoreNLP neu co, khong thi None.

    ┌─────────────────────────────────────────────────────────────────────────┐
    │ CHUA DUOC DUNG O DAU — CO Y, KHONG PHAI QUEN. Xem LOI-002 va HC-007.    │
    │                                                                         │
    │ PhoBERT duoc tien huan luyen tren van ban DA TACH TU (`Thu_tuong` la    │
    │ mot token), nen ve nguyen tac phai tach tu truoc khi dua vao.           │
    │                                                                         │
    │ NHUNG QD-009 chot rang ca ba tokenizer chieu len MOT luoi tu chung lay  │
    │ tu van ban THO. Neu tach tu rieng cho PhoBERT thi no thay `Thu_tuong`   │
    │ la MOT tu trong khi hoc sinh thay `Thu` va `tuong` la HAI -> luoi lech  │
    │ nhau -> hong toan bo co che can chinh, tuc hong phan loi cua phuong     │
    │ phap.                                                                   │
    │                                                                         │
    │ Quyet dinh: giu KHONG tach tu, nhat quan giua luc huan luyen giao vien  │
    │ va luc trich dac trung. Cai gia la giao vien yeu hon tiem nang (HC-007).│
    │                                                                         │
    │ KHI NAO DUNG DEN HAM NAY: neu cong G1 truot SAT NGUONG. Khi do phai     │
    │ viet them phan anh xa moi tu ghep ve cac tu tho cau thanh, va chay lai  │
    │ toan bo tests/test_alignment.py.                                        │
    └─────────────────────────────────────────────────────────────────────────┘

    Ham nay da duoc kiem la CHAY DUOC (2026-08-21): can VnCoreNLP model o
    ~/vncorenlp (hoac bien moi truong VNCORENLP_DIR) va mot JDK that su —
    JRE khong du, py_vncorenlp doi `javac`. May nay chi co JRE nen da cai
    `openjdk=21` vao env conda MTL.
    """
    import os
    save_dir = os.environ.get("VNCORENLP_DIR", os.path.expanduser("~/vncorenlp"))
    try:
        import py_vncorenlp
        # py_vncorenlp doi save_dir tuyet doi va TU DOI thu muc lam viec sang do
        # (quirk cua thu vien). Luu lai cwd roi tra ve, neu khong moi duong dan
        # tuong doi phia sau trong pipeline se hong.
        cwd = os.getcwd()
        try:
            return py_vncorenlp.VnCoreNLP(annotators=["wseg"], save_dir=save_dir)
        finally:
            os.chdir(cwd)
    except Exception as exc:
        logger.warning(
            "Khong nap duoc py_vncorenlp (%s). Giao vien tu khoa se chay tren "
            "luoi tu tho -> chat luong thap hon. Cai: pip install py_vncorenlp "
            "roi py_vncorenlp.download_model(save_dir='%s')", exc, save_dir
        )
        return None
