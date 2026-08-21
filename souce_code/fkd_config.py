# fkd_config.py — duong dan va sieu tham so FKD (B6 muc 9).
import os as _os
from pathlib import Path

def _env(k, d): return _os.environ.get(k, d)

ROOT = Path(__file__).resolve().parent

# --- du lieu (B3): KHONG copy, doc thang tu bo da chia co dinh ---
DATA_DIR   = _env("FKD_DATA_DIR", "/home/hoangtrung/hdtrungoi/TransMTL_OntoKG/data_split")
TRAIN_CSV  = f"{DATA_DIR}/train.csv"
VAL_CSV    = f"{DATA_DIR}/val.csv"
TEST_CSV   = f"{DATA_DIR}/test.csv"
TOKEN_CSV  = f"{DATA_DIR}/trainval.csv"   # corpus co dinh dung dung vocab BPE 40k

PRETRAINED_VEC = _env(
    "PRETRAINED_VEC",
    "/home/hoangtrung/hdtrungoi/CoKhanh/TransMTL_K-Fold/word_embedding_pretrain/cc.vi.300.bin",
)

CACHE_DIR  = _env("FKD_CACHE_DIR", str(ROOT / "cache"))
CKPT_DIR   = _env("FKD_CKPT_DIR",  str(ROOT / "checkpoints"))
RESULT_DIR = _env("FKD_RESULT_DIR", str(ROOT / "results"))
TOKENIZER_DIR = str(ROOT / "vocab_subword")

# --- giao vien (QD-007) ---
PHOBERT_NAME = _env("FKD_PHOBERT", "vinai/phobert-base")
VIT5_NAME    = _env("FKD_VIT5", "VietAI/vit5-base")   # BAN GOC, khong phai vietnews (YC-07)
TEACHER_DIM  = 768

# --- sieu tham so chung cat (B6 muc 9) ---
BETA_MAX      = float(_env("FKD_BETA", "1.0"))
BETA_WARMUP   = int(_env("FKD_WARMUP", "5"))      # RR-06
LAMBDA_A      = float(_env("FKD_LAMBDA_A", "1.0"))  # 0 => BL-5 (khong hoa giai)
WINDOW_OVERLAP = 32
