---
name: thiet-ke-nghien-cuu
description: Bước 2 và 3 — thiết kế câu hỏi nghiên cứu, dữ liệu, baseline, chỉ số, kế hoạch thí nghiệm và phương pháp đề xuất.
---

# Bước 2–3 — THIẾT KẾ NGHIÊN CỨU

## Đọc (chỉ những file này)
`Pipeline_template.md` → `NGHIEN_CUU/B1_DAC_TA_NGHIEN_CUU.md` (đã duyệt) `A2` `A4`
Bước 3 đọc thêm: `B2` `B4` `E6`

Nếu `B1` chưa có **ĐÃ DUYỆT**: dừng, báo người dùng.

## Bước 2 — soạn 4 file

`B2_CAU_HOI_VA_GIA_THUYET.md` · `B3_DU_LIEU_VA_CHIA_TAP.md` ·
`B4_BASELINE_VA_CHI_SO.md` · `B5_KE_HOACH_THI_NGHIEM.md`

### Yêu cầu bắt buộc

**Giả thuyết** — viết dạng có thể bác bỏ:
> Nếu [thay đổi X], thì [chỉ số Y] sẽ [tăng/giảm] ít nhất [Z], bởi vì [cơ chế].

Mỗi giả thuyết phải ghi rõ **điều gì sẽ bác bỏ nó**.

**Baseline** — ít nhất hai:
1. Baseline tầm thường (đoán lớp đa số / trung bình / ngẫu nhiên). Bắt buộc.
2. Phương pháp phổ biến hiện nay.

Baseline tầm thường quan trọng hơn người ta tưởng: nó cho biết chỉ số "sàn". Không có
nó, cả nhóm có thể tưởng 92% là tốt trong khi đoán bừa đã được 91%.

**Chỉ số** — đúng **một** chỉ số chính. Ghi rõ cách tổng hợp (trên toàn tập hay trung
bình theo batch — hai cách cho số khác nhau), điểm yếu của chỉ số, và ngưỡng chênh lệch
có ý nghĩa.

**Chia tập** — chia theo đơn vị đúng (người / phiên / nguồn, không phải theo mẫu nếu
dữ liệu có nhiều mẫu cùng nguồn). Phải có **kiểm tra rò rỉ tự động**, ghi tên file test
hoặc lệnh — không được ghi "sẽ cẩn thận".

**Kế hoạch thí nghiệm** — baseline chạy trước; thí nghiệm rẻ và có khả năng bác bỏ giả
thuyết chính chạy sớm; thí nghiệm đắt sau cùng.

## Bước 3 — soạn B6

`B6_PHUONG_PHAP_DE_XUAT.md`. Song song, chép mọi lập luận *vì sao phương pháp này có
thể hiệu quả* sang `E1_SO_TAY_LAP_LUAN.md` với nhãn `METHOD`.

Nếu ý tưởng cốt lõi không giải thích được bằng lời trong 3 câu thì nó chưa đủ rõ — nói
thẳng điều đó thay vì viết dài.

## Khi có nhiều lựa chọn hợp lý

Trình bày tối đa 3 phương án dạng bảng so sánh, khuyến nghị một, **chờ người dùng chọn**.
Khuyến nghị của Claude không phải là quyết định. Chọn xong ghi `D1`.

## Ghi

`B2` `B3` `B4` `B5` `B6` · `D1` (quyết định) · `E6` (tài liệu tham khảo) · `E1` (lập luận)

## Kết thúc

Chạy Bảng 5, cập nhật Bảng 1, kết thúc bằng `SẴN_SÀNG_REVIEW` hoặc `BỊ_CHẶN`.
