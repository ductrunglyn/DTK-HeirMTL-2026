---
name: khoi-tao-du-an
description: Bước 1 — phỏng vấn người dùng để làm rõ bài toán và soạn đặc tả nghiên cứu B1.
---

# Bước 1 — LÀM RÕ BÀI TOÁN

## Đọc (chỉ những file này)
`Pipeline_template.md` → `NGHIEN_CUU/A1_BAI_TOAN.md` `A2_DU_LIEU_HIEN_CO.md`
`A3_GIOI_HAN_VA_TAI_NGUYEN.md` `A4_KY_VONG_KET_QUA.md`

Không đọc file khác. Không đọc cả thư mục.

## Kiểm tra trước

Nếu 4 file `A_` chưa có dấu ☑ xác nhận: dừng lại, báo người dùng còn thiếu file nào,
**không tự điền hộ**.

## Cách phỏng vấn

Hỏi **từng câu một**. Mỗi câu:
- chỉ một vấn đề
- nêu vì sao cần biết (tối đa 2 câu)
- giới hạn độ dài câu trả lời
- kèm một ví dụ trả lời

Ưu tiên câu hỏi trắc nghiệm khi hợp lý.

Sau mỗi câu trả lời: tóm tắt tối đa 3 ý, ghi rõ đâu là **ĐÃ XÁC NHẬN** (người dùng nói)
và đâu là **GIẢ ĐỊNH** (Claude suy ra).

Chỉ hỏi những câu thực sự chặn việc viết đặc tả. Chi tiết kỹ thuật có thể đề xuất sau
thì đừng bắt người dùng quyết bây giờ.

## Ghi

- `NGHIEN_CUU/B1_DAC_TA_NGHIEN_CUU.md` — chỉ dùng thông tin đã xác nhận
- `NGHIEN_CUU/D3_HOI_DAP_QUAN_TRONG.md` — câu hỏi sẽ được hỏi lại
- `NGHIEN_CUU/D1_QUYET_DINH.md` — nếu người dùng chốt một lựa chọn

## Không được làm

Viết code · chọn mô hình · chọn kiến trúc · tự điền file `A_` ·
tự đánh dấu ĐÃ DUYỆT cho `B1`.

## Yêu cầu chất lượng của B1

- Mọi yêu cầu có mã `YC-xx` và **đo được**
- Từ mơ hồ ("nhanh", "chính xác", "ổn định") phải quy đổi thành số, hoặc ghi `CHƯA BIẾT`
- Mục 5 không còn dòng `GIẢ ĐỊNH` nào chưa được người dùng xác nhận
- Có mục "Không làm" — nó ngăn dự án phình ra

## Kết thúc

Chạy **Bảng 5 — Kiểm tra trí nhớ**, cập nhật **Bảng 1** của `Pipeline_template.md`,
kết thúc bằng `SẴN_SÀNG_REVIEW` hoặc `BỊ_CHẶN`.
