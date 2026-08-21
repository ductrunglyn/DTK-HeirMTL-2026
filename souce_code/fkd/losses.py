"""fkd/losses.py — Mat mat chung cat dac trung co trong so dong thuan.

Cong thuc (B6 muc 4):

    L_kd = ( 1 / sum_i omega_i ) * sum_i omega_i * ( 1 - cos( P(u_i), E_i ) )

trong do omega_i = 1 + lambda_A * A(i) la trong so dong thuan (QD-008), P la
lop chieu 300 -> 768, u_i la bieu dien muc tu cua hoc sinh, E_i la dac trung
muc tu cua giao vien.

Vi sao dung cosine chu khong dung MSE. Bien do cua khong gian giao vien khong
mang y nghia can truyen — cai ta muon hoc sinh hoc la HUONG cua vector, tuc
quan he ngu nghia giua cac vi tri. Ep khop ca bien do se buoc lop chieu tieu
dung dung luong cho viec chinh thang do, khong phai cho noi dung.
"""
import torch
import torch.nn.functional as F


def weighted_cosine_distill(
    student_words: torch.Tensor,   # (B, M, 768) — DA qua lop chieu
    teacher_words: torch.Tensor,   # (B, M, 768)
    valid_mask: torch.Tensor,      # (B, M) bool — True o tu that o CA hai ben
    omega: torch.Tensor,           # (B, M) float — trong so dong thuan
) -> torch.Tensor:
    """Tra ve scalar. Bai khong co tu hop le nao thi dong gop 0."""
    cos = F.cosine_similarity(student_words, teacher_words, dim=-1, eps=1e-8)
    per_pos = (1.0 - cos) * omega * valid_mask.to(cos.dtype)
    denom = (omega * valid_mask.to(omega.dtype)).sum()
    if denom.item() <= 0.0:
        return student_words.sum() * 0.0     # giu lien ket autograd
    return per_pos.sum() / denom


def logit_distill_key(
    student_emissions: torch.Tensor,   # (B, L, 5)
    teacher_probs: torch.Tensor,       # (B, L, 5)
    valid_mask: torch.Tensor,          # (B, L) bool
    temperature: float = 2.0,
) -> torch.Tensor:
    """Chung cat theo LOGIT cho nhanh tu khoa — dung cho baseline BL-2 (GT-2).

    Day la nhanh doi chung bat buoc: ca luan diem cua bai la "chuyen dich tu
    logit-based sang feature-based". Khong co no thi do chi la loi khang dinh.
    """
    T = temperature
    log_p = F.log_softmax(student_emissions / T, dim=-1)
    q = torch.clamp(teacher_probs, min=1e-8)
    kl = (q * (q.log() - log_p)).sum(dim=-1) * (T * T)
    m = valid_mask.to(kl.dtype)
    denom = m.sum()
    if denom.item() <= 0.0:
        return student_emissions.sum() * 0.0
    return (kl * m).sum() / denom
