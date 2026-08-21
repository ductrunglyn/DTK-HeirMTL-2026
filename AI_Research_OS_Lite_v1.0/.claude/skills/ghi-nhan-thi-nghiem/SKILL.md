---
name: ghi-nhan-thi-nghiem
description: Bước 4 và 5 — tạo bản ghi thí nghiệm đầy đủ, chạy, và cập nhật sổ thí nghiệm cùng bảng kết quả.
---

# Bước 4–5 — CHẠY VÀ GHI NHẬN THÍ NGHIỆM

## Đọc (chỉ những file này)
`Pipeline_template.md` → `NGHIEN_CUU/B2` `B4` `B5` `B6` · `C3_KET_QUA_TONG_HOP.md`
· `D1` `D2` `D4`

Đọc `D4` là bắt buộc: ý tưởng sắp thử có thể đã bị loại trước đây, kèm lý do.

## Trình tự

### 1. TRƯỚC khi chạy
Tạo bản ghi `TN-xx` từ `MAU_THI_NGHIEM.md`, điền:
- giả thuyết đang kiểm chứng (`GT-xx` từ `B2`)
- điều gì sẽ bác bỏ nó
- thí nghiệm đối chứng
- **đúng một** yếu tố thay đổi, và danh sách yếu tố giữ nguyên
- seed, phiên bản dữ liệu, commit, lệnh chạy

Thêm một dòng vào `C2_SO_THI_NGHIEM.md` với trạng thái `ĐANG CHẠY`.

> Điền giả thuyết sau khi đã thấy kết quả làm hỏng giá trị của thí nghiệm. Nếu lỡ làm
> vậy, đánh dấu thí nghiệm `HỎNG` và chạy lại.

### 2. Chạy
Ghi lại lệnh thật và kết quả thật. Không báo thành công nếu chưa chạy.

### 3. SAU khi chạy
- Điền kết quả vào bản ghi `TN-xx`
- Cập nhật `C2` (trạng thái `XONG` / `HỎNG`) và `C3`
- Kết luận giả thuyết: `ỦNG HỘ` / `BÁC BỎ` / `CHƯA KẾT LUẬN ĐƯỢC`
- Ghi quan sát ngoài dự kiến và hạn chế của thí nghiệm
- Lỗi mất >30 phút → `C4`
- Thay đổi mô hình → `C5`

### 4. Chạy Bảng 5 — Kiểm tra trí nhớ

## Quy tắc

- Bước 4 chạy **baseline tầm thường trước tiên**. Tốn vài phút, tránh được hiểu lầm lớn.
- Số seed tối thiểu theo `B4`, mặc định 3.
- Chênh lệch nhỏ hơn độ lệch giữa các seed **không phải** cải thiện.
- Mỗi lần chạm test set: ghi một dòng vào bảng cuối `C2`.
- Thí nghiệm hỏng: `HỎNG` + lý do. **Không xoá.**
- Kết quả âm tính: ghi rõ ràng như kết quả dương tính.
- Thí nghiệm `ĐANG CHẠY` quá 2 tuần: báo người dùng — gần như luôn là thí nghiệm bị bỏ quên.

## Kết thúc

Cập nhật Bảng 1, kết thúc bằng `SẴN_SÀNG_REVIEW` hoặc `BỊ_CHẶN`.
