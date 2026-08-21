> **⬜ C — CLAUDE TỰ GHI** · Claude tự cập nhật trong lúc làm việc · Bạn **không cần** đụng vào, chỉ xem khi muốn biết đã làm gì

# C5 — LỊCH SỬ CẢI TIẾN MÔ HÌNH

Mô hình thay đổi qua thời gian. File này cho biết **vì sao** nó thành ra như hiện tại.

---

## Dòng thời gian

| Phiên bản | Ngày | Thay đổi | Vì sao | Chỉ số trước | Chỉ số sau | Thí nghiệm | Giữ lại? |
|---|---|---|---|---|---|---|---|
| v0.1 | 2026-08-17 | Dựng `souce_code/` từ TransMTL base, **gỡ toàn bộ OntoKG** (GraphEncoder, GatedFusion, OntoKGBridge, 122 chỗ tham chiếu) | `B1` mục `KL-1` | — | 35,83M tham số (vocab thật 40k) | — | CÓ |
| v0.2 | 2026-08-17 | `LEN_OUT` 128 → 96 | `QD-003`: p99 tóm tắt vàng = 75 token, 0% bài vượt 128 → cắt ~25% chi phí giải mã | — | — | — | CÓ |
| v0.3 | 2026-08-17 | Thêm `return_branch_states` vào `TransformerMTL.forward` | `QD-010`: FKD cần biểu diễn hai nhánh **sau MMoE**. Mặc định TẮT nên đường baseline không đổi một bit | — | — | — | CÓ |
| v0.4 | 2026-08-17 | Thêm gói `fkd/` (alignment, teachers, cache, agreement, losses, trainer) | `B6` | — | +0,46M lúc huấn luyện, **+0 lúc suy luận** | — | CÓ |
| v0.5 | 2026-08-17 | `_save_clean()` trong `train.py` + chặn ở `tester.py` | `YC-04`: checkpoint suy luận không được chứa lớp chiếu FKD | — | — | — | CÓ |
| v0.6 | 2026-08-17 | `evaluation.py`: `use_stemmer` True → False | `B4` mục 1.2 (phương án A). Porter stemmer thiết kế cho tiếng Anh | — | — | — | CÓ |
| v0.7 | 2026-08-17 | `trainer.py`: cắt lưới từ giáo viên theo phần học sinh thật sự đọc | Học sinh chỉ đọc 512 token đầu; cache giữ toàn bài → cấp phát thừa cho bài dài | — | — | — | CÓ |
| v0.8 | 2026-08-17 | Thêm `train_teacher_key.py` + `train_teacher_sum.py` | `TN-03` cổng G1 cần fine-tune hai giáo viên; script tự in kết luận cổng | — | — | TN-03 | CÓ |
| v0.9 | 2026-08-17 | `PHOBERT_MAX` 256 → **254** | Lỗi thật: RoBERTa dịch chỉ số vị trí +2 nên chuỗi tối đa là 256 **kể cả** `<s>`/`</s>`. Đặt 256 gây `CUDA device-side assert` | — | — | — | CÓ |
| v0.10 | 2026-08-17 | Thêm `bootstrap_compare.py`; gỡ dòng `augmenter.close()` còn sót trong `tester.py` | `YC-08`/`YC-09` cần paired bootstrap; dòng sót sẽ gây `NameError` khi chạy test | — | — | TN-10 | CÓ |

---

## Những thay đổi đã thử rồi bỏ

| Thay đổi | Vì sao thử | Kết quả | Vì sao bỏ | Có nên thử lại khi nào |
|---|---|---|---|---|

> Cột cuối ngăn việc thử lại vô ích, đồng thời không chôn vùi một ý tưởng có thể tốt
> ở điều kiện khác.

---

## Cấu hình hiện tại

| Mục | Giá trị | Đã thử giá trị nào khác chưa | Nhạy cảm không |
|---|---|---|---|
| `LEN_IN` | 512 | chưa (1024 đã bị loại ở `QD-004`) | **có** — quyết định trần recall 60,3% |
| `LEN_OUT` | 96 | 128 (bản cũ) | thấp — 0% bài chạm 128 |
| `D_MODEL` / tầng / head | 300 / 4 / 6 | chưa — `KL-7` cấm đổi | — |
| Vocab BPE | 40.000 cố định | chưa — `KL-2` cấm đổi | — |
| `beta_max` (hệ số KD) | 1,0 | chưa | **có** — chưa dò |
| `beta` warmup | 5 epoch | chưa | vừa — `RR-06` |
| `lambda_A` (cổng đồng thuận) | 1,0 | 0 = cấu hình BL-5 | **có** — là biến ablation chính |
| Chồng lấn cửa sổ PhoBERT | 32 token | chưa | thấp |
| LR lớp chiếu FKD | 1× `LR_BASE` | chưa | chưa rõ |

---

## Hạn chế đã biết của mô hình hiện tại

| Hạn chế | Bằng chứng | Có khắc phục được không |
|---|---|---|
| Huấn luyện hội tụ ở epoch 42–75 nhưng vẫn chạy đủ 100 → phí 2–5 giờ GPU/seed | TN-02: 25–58 epoch cuối chỉ đổi `val_score` +0,005…+0,014 | Được — nhưng đổi lịch huấn luyện thì phải chạy lại BL-1, xem mục v0.11 |
| Nhánh CRF sập không đều giữa seed (`RESCUE` 2/12/5 lần) | TN-02, `HC-006` | Được về kỹ thuật, **không được sửa** vì đây là baseline so sánh |
| `Val KeyLoss` TĂNG suốt quá trình (0,005 → 0,024) trong khi Key-F1 cũng tăng | TN-02 cả 3 seed | Không phải lỗi — NLL của CRF và F1 không đồng biến; ghi lại để không hiểu nhầm là hỏng |
| Key-Recall 0,342 so với trần 0,603 (`HC-001`) — mới khai thác 57% phần khả thi | TN-02 + TN-00 | Đây **chính là chỗ FKD nhắm tới** |

---

## v0.11 — 2026-08-21 · Bổ sung chỉ số n-gram mới (`QD-013`)

**Đổi gì:** thêm `evaluate_novel_ngrams` vào `transmtl/evaluation.py`; `tester.py` báo cáo
và ghi `pred_sum`/`ref_sum`/`src` vào dump (để TN-10 bootstrap được chỉ số này);
`scripts/baseline_trivial.py` báo cáo kèm.

**Vì sao:** ROUGE thưởng việc chép nguyên văn — BL-0 lead-3 vượt BL-1 ở ROUGE-2 (`HC-005`).

**Đã kiểm chứng:** chạy 300 bài `val` cho `novel-1/2/3gram = 0,0000` đúng như dự đoán lý
thuyết cho lead-3 (chép nguyên văn thì không có n-gram nào mới). Mốc neo đúng.

**KHÔNG đổi:** kiến trúc, siêu tham số, lịch huấn luyện. Số của TN-02 không bị ảnh hưởng.

> Chép các mục ở đây sang `D5_HAN_CHE_DA_BIET.md` khi đã chắc chắn, và sang mục
> Limitations của bài báo khi viết.
