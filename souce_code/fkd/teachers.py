"""fkd/teachers.py — Trich dac trung encoder tu HAI giao vien SEQ2SEQ da nhiem vu.

Thay the hoan toan phien ban cu (PhoBERT + dau phan loai token BIOES 5 nhan).
Phien ban cu duoc viet cho bo giao vien da bi LOAI o TN-03; no khong tuong thich
voi bo giao vien hien tai. Ban cu giu tai fkd/teachers_phobert_CU.py.bak.

Giao vien hien tai (TN-04, chon tren val, xac nhan lai tren test):
    tom tat  : BARTpho-syllable  d_model = 1024
    tu khoa  : ViT5-base         d_model =  768

Ca hai deu la encoder-decoder da nhiem vu, huan luyen bang TIEN TO nhiem vu
("tom tat: " / "tu khoa: "). Vi vay:

  * DAC TRUNG  = encoder_last_hidden_state, gop ve MUC TU bang luoi tu chung.
  * DO NOI BAT = khoi luong cross-attention ma decoder do vao tung tu nguon khi
    sinh dau ra VANG cua nhiem vu do. Voi nhanh tu khoa, dai luong nay thay cho
    "1 - P(O)" cua dau BIOES cu: no do truc tiep "tu nay dong gop bao nhieu vao
    viec sinh ra cum tu khoa".

QUAN TRONG — tien to nhiem vu phai co mat trong dau vao encoder, neu khong dac
trung se lech phan phoi so voi luc huan luyen. Nhung sub-word cua tien to KHONG
thuoc tu nao trong luoi, nen chung mang word-id = -1 va bi loai khi gop.
"""
from typing import List, Optional, Sequence, Tuple

import logging

import numpy as np
import torch
import torch.nn as nn

logger = logging.getLogger("fkd.teachers")

# Phai khop TIEN_TO trong scripts/train_teacher_multitask.py
TIEN_TO = {"sum": "tom tat: ", "key": "tu khoa: "}
SEP = " ; "
MAX_SOURCE = 1024          # khop --max-in luc huan luyen va luc danh gia


def tokenize_by_word(tokenizer, words: Sequence[str]) -> Tuple[List[int], np.ndarray]:
    """Token hoa TUNG TU roi noi lai, tra ve (ids, word_ids).

    word_ids[j] = chi so tu ma sub-word thu j thuoc ve. Dung theo cau truc nen
    khong phu thuoc offset_mapping (SentencePiece cua ViT5 khong cho offset dang
    tin cay tren tieng Viet co dau).
    """
    ids: List[int] = []
    wid: List[int] = []
    for i, w in enumerate(words):
        piece = tokenizer.encode(w, add_special_tokens=False)
        if not piece:                      # tu bi tokenizer bo (ky tu la)
            unk = tokenizer.unk_token_id
            piece = [unk if unk is not None else 0]
        ids.extend(piece)
        wid.extend([i] * len(piece))
    return ids, np.asarray(wid, dtype=np.int32)


class Seq2SeqTeacher(nn.Module):
    """Giao vien seq2seq da nhiem vu, dung cho CA hai nhiem vu.

    Tham so:
        ckpt_path : checkpoint tu train_teacher_multitask.py, chua
                    {"model": state_dict, "model_name": ten HF, ...}
        task      : "sum" hoac "key" — quyet dinh tien to va dau ra vang.

    Thuoc tinh:
        hidden_size : d_model that cua mo hinh (768 ViT5 / 1024 BARTpho).
                      DOC TU CONFIG, khong hard-code — LOI-007 va LOI-008 deu
                      bat nguon tu viec doan sieu tham so.
    """

    def __init__(self, ckpt_path: str, task: str, device: str = "cuda"):
        super().__init__()
        if task not in TIEN_TO:
            raise ValueError(f"task phai la 'sum' hoac 'key', nhan duoc {task!r}")
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

        ck = torch.load(ckpt_path, map_location="cpu")
        if "model_name" not in ck or "model" not in ck:
            raise ValueError(
                f"{ckpt_path} khong phai checkpoint cua train_teacher_multitask.py "
                f"(thieu khoa 'model_name'/'model'). Cac khoa co: {list(ck)[:6]}")
        self.model_name = ck["model_name"]
        self.task = task
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        # attn_implementation="eager": BARTpho mac dinh dung `sdpa`, ma sdpa
        # KHONG tra ve cross_attentions (out.cross_attentions = None). Do noi bat
        # cua ta chinh la cross-attention, nen bat buoc phai dung eager.
        try:
            self.model = AutoModelForSeq2SeqLM.from_pretrained(
                self.model_name, attn_implementation="eager")
        except TypeError:      # transformers cu chua co tham so nay
            self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name)
        self.model.load_state_dict(ck["model"])
        self.model.to(device).eval()
        for p in self.model.parameters():
            p.requires_grad = False

        self.hidden_size = int(self.model.config.d_model)
        self.device = device
        self.tien_to_ids = self.tokenizer.encode(TIEN_TO[task], add_special_tokens=False)
        logger.info("Giao vien %s / %s | d_model=%d | tien to %d sub-word | ckpt epoch %s",
                    self.model_name, task, self.hidden_size,
                    len(self.tien_to_ids), ck.get("epoch"))

    # ------------------------------------------------------------------ #
    def dau_ra_vang(self, summary: Optional[str], keywords: Optional[Sequence[str]]) -> str:
        """Chuoi dich ma decoder phai sinh — dung dinh dang luc huan luyen."""
        if self.task == "sum":
            return (summary or "").strip()
        return SEP.join(k.strip() for k in (keywords or []) if k and k.strip())

    @torch.no_grad()
    def extract(self, words: Sequence[str], target_text: str,
                device: Optional[str] = None) -> Tuple[np.ndarray, np.ndarray]:
        """Trich dac trung + do noi bat cho MOT bai, o MUC TU.

        words       : luoi tu cua van ban nguon (moc chung cho ca ba tokenizer)
        target_text : dau ra VANG cua nhiem vu (tom tat, hoac cac cum noi bang
                      SEP). Chi co luc huan luyen — day la chung cat, hop le.

        Tra ve:
            feats (M, hidden_size) float32
            sal   (M,)             float32 — khoi luong cross-attention
        """
        dev = device or self.device
        M = len(words)
        if M == 0:
            return (np.zeros((0, self.hidden_size), np.float32),
                    np.zeros(0, np.float32))

        ids_tu, wid_tu = tokenize_by_word(self.tokenizer, words)
        # Tien to di truoc va KHONG thuoc tu nao -> word-id = -1
        ids = self.tien_to_ids + ids_tu
        wid = np.concatenate([np.full(len(self.tien_to_ids), -1, np.int32), wid_tu])
        # Cat cho khop luc huan luyen; ids va wid PHAI cat cung nhau
        ids = ids[:MAX_SOURCE]
        wid = wid[:MAX_SOURCE]

        src = torch.tensor([ids], dtype=torch.long, device=dev)
        src_att = torch.ones_like(src)

        tgt = (target_text or "").strip()
        if not tgt:
            # Khong co dau ra vang -> khong tinh duoc cross-attention.
            # Van tra ve dac trung encoder; do noi bat = 0 (agreement.py se
            # chuan hoa thanh phang, tuc omega == 1 o moi vi tri).
            enc = self.model.get_encoder()(input_ids=src, attention_mask=src_att
                                           ).last_hidden_state[0].float().cpu().numpy()
            sal_tok = np.zeros(len(ids), np.float32)
        else:
            lab = self.tokenizer(tgt, return_tensors="pt", truncation=True,
                                 max_length=160 if self.task == "sum" else 64
                                 ).input_ids.to(dev)
            out = self.model(input_ids=src, attention_mask=src_att, labels=lab,
                             output_attentions=True)
            enc = out.encoder_last_hidden_state[0].float().cpu().numpy()
            # cross_attentions: tuple theo tang, moi phan tu (B, heads, T_dec, T_src)
            if out.cross_attentions is None:
                raise RuntimeError(
                    f"{self.model_name} khong tra ve cross_attentions. Nguyen nhan "
                    "thuong gap: mo hinh dang dung `sdpa`. Nap lai voi "
                    'attn_implementation="eager".')
            xatt = out.cross_attentions[-1][0].mean(dim=0)     # tang cuoi, TB theo head
            sal_tok = xatt.sum(dim=0).float().cpu().numpy()    # cong don moi buoc giai ma

        n = min(len(ids), enc.shape[0], len(sal_tok))
        enc = enc[:n]
        sal_tok = sal_tok[:n]
        wid_n = wid[:n]

        feats = np.zeros((M, self.hidden_size), np.float32)
        sal = np.zeros(M, np.float32)
        cnt = np.zeros(M, np.float32)
        valid = (wid_n >= 0) & (wid_n < M)
        np.add.at(feats, wid_n[valid], enc[valid])
        np.add.at(cnt, wid_n[valid], 1.0)
        np.maximum.at(sal, wid_n[valid], sal_tok[valid])
        nz = cnt > 0
        feats[nz] /= cnt[nz, None]
        return feats, sal

    # ------------------------------------------------------------------ #
    def extract_probs(self, *a, **k):
        """KHONG con kha dung — xem ghi chu duoi.

        Nhanh doi chung BL-2 (chung cat theo LOGIT) can giao vien phat ra phan bo
        tren 5 nhan BIOES. Giao vien cu (PhoBERT + dau phan loai token) lam duoc;
        giao vien seq2seq hien tai thi KHONG — no sinh chuoi, khong gan the.
        Khong the "sua" bang cach viet them ham; day la khac biet ve kien truc.
        """
        raise NotImplementedError(
            "BL-2 (chung cat logit) khong thuc hien duoc voi giao vien seq2seq: "
            "mo hinh sinh khong co dau ra 5 nhan BIOES de lay phan bo. Muon giu "
            "nhanh doi chung nay thi phai huan luyen rieng mot giao vien gan the, "
            "hoac bo BL-2 va noi ro trong bai.")
