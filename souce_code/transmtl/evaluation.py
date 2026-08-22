# evaluation.py
import numpy as np
from typing import List
from rouge_score import rouge_scorer
import logging
logger = logging.getLogger(__name__)

def normalize_phrase(phrase: str) -> str:
    p = phrase.replace("_", " ").lower().strip()
    p = " ".join(p.split())
    return p

def unique_preserve_order(seq: List[str]) -> List[str]:
    seen = set()
    out = []
    for x in seq:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out

def token_labels_to_keyphrases(decoded_seq: List[int], token_words: List[str]):
    """
    Convert numeric BIOES sequence + token words -> list of keyphrase strings
    decoded_seq: list[int] tags (0..4)
    token_words: list[str] words aligned
    """
    L = min(len(decoded_seq), len(token_words))
    kws = []
    i = 0
    cur = []
    while i < L:
        tag = int(decoded_seq[i])
        if tag == 4:  # S
            if cur:
                kws.append(" ".join(cur)); cur=[]
            kws.append(token_words[i])
            i += 1
            continue
        if tag == 1:  # B
            if cur:
                kws.append(" ".join(cur)); cur=[]
            cur = [token_words[i]]
            j = i+1
            while j < L and decoded_seq[j] in (2,3):
                cur.append(token_words[j])
                if decoded_seq[j] == 3:
                    break
                j += 1
            kws.append(" ".join(cur))
            cur = []
            i = j+1
            continue
        # O or I/E unexpected handling
        i += 1
    kws = [normalize_phrase(k) for k in kws if k.strip()]
    return unique_preserve_order(kws)

def evaluate_keyphrase_lists(predictions: List[List[str]], groundtruth: List[List[str]]):
    assert len(predictions) == len(groundtruth)
    total = len(predictions)
    pred_count = 0
    true_count = 0
    match = 0
    for p, g in zip(predictions, groundtruth):
        ps = set([normalize_phrase(x) for x in p])
        gs = set([normalize_phrase(x) for x in g])
        pred_count += len(ps)
        true_count += len(gs)
        match += len(ps & gs)
    precision = match / pred_count if pred_count > 0 else 0.0
    recall = match / true_count if true_count > 0 else 0.0
    f1 = (2*precision*recall / (precision+recall)) if (precision+recall) > 0 else 0.0
    return {"Precision": precision, "Recall": recall, "F1-score": f1}

def evaluate_summaries(preds: List[str], refs: List[str]):
    """
    Compute mean ROUGE1,2,3,L (f-measure) across lists of strings.
    """
    # use_stemmer=False: Porter stemmer thiet ke cho tieng Anh, voi tieng Viet
    # chi co the cat nham. Dong bo voi tester.py:173 va train.py (B4 muc 1.2).
    scorer = rouge_scorer.RougeScorer(["rouge1","rouge2","rouge3","rougeL"], use_stemmer=False)
    r1, r2, r3, rl = [], [], [], []
    for p, r in zip(preds, refs):
        scores = scorer.score(r, p)
        r1.append(scores["rouge1"].fmeasure)
        r2.append(scores["rouge2"].fmeasure)
        r3.append(scores["rouge3"].fmeasure)
        rl.append(scores["rougeL"].fmeasure)
    return {
        "ROUGE1": float(np.mean(r1)) if r1 else 0.0,
        "ROUGE2": float(np.mean(r2)) if r2 else 0.0,
        "ROUGE3": float(np.mean(r3)) if r3 else 0.0,
        "ROUGEL": float(np.mean(rl)) if rl else 0.0,
    }


# --------------------------------------------------------------------------- #
#  Ty le n-gram moi (novel n-gram) — B4 muc 2, them 2026-08-21                 #
# --------------------------------------------------------------------------- #
def _ngrams(tokens, n):
    return {tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def novel_ngram_ratio(pred_text: str, source_text: str, n: int = 2) -> float:
    """Ty le n-gram cua ban tom tat KHONG xuat hien trong van ban nguon.

    Ly do ton tai (HC-005): tren corpus tin tuc viet theo hinh thap nguoc, ROUGE
    thuong cho viec CHEP nguyen van. Do duoc 2026-08-18: lead-3 khong hoc gi ma
    dat ROUGE-2 0,2177, VUOT ca hai cong trinh truoc. ROUGE mot minh khong tach
    duoc "hieu" khoi "chep", nen can mot dai luong do dung dieu do.

    Quy uoc doc so:
      0,00 = chep nguyen van hoan toan (lead-3 theo dinh nghia)
      cao  = dien dat lai nhieu
    Chi so nay KHONG phai cang cao cang tot — mot mo hinh sinh bua cung dat 1,00.
    No chi co nghia khi doc CUNG ROUGE: xem B4 muc 2.
    """
    p = pred_text.lower().split()
    s = source_text.lower().split()
    if len(p) < n:
        return 0.0
    gp = _ngrams(p, n)
    if not gp:
        return 0.0
    gs = _ngrams(s, n)
    return len(gp - gs) / len(gp)


def evaluate_novel_ngrams(pred_texts, source_texts, ns=(1, 2, 3)):
    """Trung binh theo bai (MACRO) — dong bo voi cach tinh ROUGE, xem B4 muc 1.1."""
    import numpy as _np
    out = {}
    for n in ns:
        vals = [novel_ngram_ratio(p, s, n) for p, s in zip(pred_texts, source_texts)]
        out[f"novel-{n}gram"] = float(_np.mean(vals)) if vals else 0.0
    return out


# --------------------------------------------------------------------------- #
#  Danh gia CONG BANG giua hai nhiem vu — them 2026-08-22                      #
#                                                                              #
#  Van de: nhanh tom tat va nhanh tu khoa dang duoc cham bang hai quy uoc khac #
#  nhau, khien khong the dat canh nhau ma doc:                                 #
#                                                                              #
#    ROUGE   : MACRO — trung binh theo tai lieu, moi bai nang bang nhau        #
#    Key-F1  : MICRO — gop toan bo cum, bai co 12 cum nang gap 6 lan bai co 2  #
#                                                                              #
#  Va nghiem trong hon: Key-F1 phu thuoc TRAN cua kien truc sinh ra no         #
#  (TN-00c: BIOES 57,5% | sinh+copy 71,9% | sinh tu do 100%). So mot bo SINH   #
#  voi mot bo GAN NHAN bang Key-F1 tho la so hai tran khac nhau, khong phai so #
#  hai nang luc.                                                               #
#                                                                              #
#  Ba ham duoi tra ve du so lieu de doc dung:                                  #
#    - macro: cung quy uoc voi ROUGE                                           #
#    - present/absent: doi ung cua "ty le n-gram moi" ben tom tat. Mot mo hinh #
#      tu khoa chi xuat duoc cum CO SAN trong bai la dang lam dung viec ma     #
#      lead-3 lam voi tom tat — chep. Tach hai nhom moi thay duoc dieu do.     #
#    - present-only: phep so DA CAN TRAN, dung khi doi chieu bo sinh voi bo    #
#      gan nhan BIOES.                                                         #
# --------------------------------------------------------------------------- #
def _cum_co_trong_bai(cum: str, tu_nguon: List[str]) -> bool:
    """Cum co xuat hien duoi dang DAY TU LIEN TIEP trong bai khong.

    Dung dung dinh nghia cua TN-00b/TN-00c de moi con so trong du an nhat quan.
    """
    kt = normalize_phrase(cum).split()
    n = len(kt)
    if n == 0 or n > len(tu_nguon):
        return False
    return any(tu_nguon[i:i + n] == kt for i in range(len(tu_nguon) - n + 1))


def _prf(khop: int, so_du_doan: int, so_that: int):
    p = khop / so_du_doan if so_du_doan else 0.0
    r = khop / so_that if so_that else 0.0
    f = (2 * p * r / (p + r)) if (p + r) else 0.0
    return {"Precision": p, "Recall": r, "F1-score": f}


def evaluate_keyphrase_full(predictions: List[List[str]],
                            groundtruth: List[List[str]],
                            sources: List[str] = None):
    """Bo so lieu day du cho nhanh tu khoa.

    sources=None thi bo qua phan tach present/absent (van tra micro + macro).
    """
    assert len(predictions) == len(groundtruth)
    if sources is not None:
        assert len(sources) == len(predictions)

    m_khop = m_pred = m_that = 0
    f1_theo_bai = []
    p_khop = p_pred = p_that = 0      # nhom cum CO SAN trong bai
    a_khop = a_pred = a_that = 0      # nhom cum VANG MAT

    for i, (pr, gt) in enumerate(zip(predictions, groundtruth)):
        ps = {normalize_phrase(x) for x in pr if str(x).strip()}
        gs = {normalize_phrase(x) for x in gt if str(x).strip()}
        khop = ps & gs
        m_khop += len(khop); m_pred += len(ps); m_that += len(gs)
        f1_theo_bai.append(_prf(len(khop), len(ps), len(gs))["F1-score"])

        if sources is not None:
            tu = normalize_phrase(sources[i]).split()
            gs_co = {g for g in gs if _cum_co_trong_bai(g, tu)}
            gs_vang = gs - gs_co
            ps_co = {p for p in ps if _cum_co_trong_bai(p, tu)}
            ps_vang = ps - ps_co
            p_khop += len(ps_co & gs_co); p_pred += len(ps_co); p_that += len(gs_co)
            a_khop += len(ps_vang & gs_vang); a_pred += len(ps_vang); a_that += len(gs_vang)

    out = {
        "micro": _prf(m_khop, m_pred, m_that),
        "macro_F1": float(np.mean(f1_theo_bai)) if f1_theo_bai else 0.0,
    }
    if sources is not None:
        out["present"] = _prf(p_khop, p_pred, p_that)
        out["absent"] = _prf(a_khop, a_pred, a_that)
        out["ty_le_cum_vang_du_doan"] = a_pred / max(m_pred, 1)
        out["tran_present"] = p_that / max(m_that, 1)
    return out


def in_bang_tu_khoa(kq: dict, ten: str = "", tran_kien_truc: float = None) -> str:
    """In bo so lieu tu khoa kem canh bao ve tran. Dung chung moi noi de khong
    co cho nao lo bao cao thieu."""
    d = [f"  {ten}" if ten else "  Tu khoa"]
    m = kq["micro"]
    d.append(f"    micro   F1 {m['F1-score']:.4f} (P {m['Precision']:.4f} R {m['Recall']:.4f})")
    d.append(f"    macro   F1 {kq['macro_F1']:.4f}   <- cung quy uoc voi ROUGE")
    if "present" in kq:
        p, a = kq["present"], kq["absent"]
        d.append(f"    CO SAN  F1 {p['F1-score']:.4f} (P {p['Precision']:.4f} R {p['Recall']:.4f})"
                 f"  <- phep so DA CAN TRAN")
        d.append(f"    VANG    F1 {a['F1-score']:.4f} (P {a['Precision']:.4f} R {a['Recall']:.4f})"
                 f"  <- doi ung cua n-gram moi")
        d.append(f"    tran cua tap nay: {kq['tran_present']:.4f} cum co san | "
                 f"mo hinh sinh {kq['ty_le_cum_vang_du_doan']:.4f} cum vang")
    if tran_kien_truc is not None:
        d.append(f"    >> micro F1 = {100*m['F1-score']/tran_kien_truc:.1f}% CUA TRAN "
                 f"{tran_kien_truc:.3f} cua kien truc nay")
    return "\n".join(d)
