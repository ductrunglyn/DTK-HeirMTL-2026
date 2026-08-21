---
name: viet-bai-bao
description: Bước 6 và 7 — phân tích kết quả, chạy ablation, và lắp ghép nội dung bài báo từ những gì đã ghi nhận.
---

# Bước 6–7 — PHÂN TÍCH VÀ VIẾT BÀI BÁO

## Nguyên tắc

**Bài báo được lắp ghép từ những gì đã ghi, không phải nghĩ ra lúc viết.**

Nếu một mục không lắp ghép được, đó là lỗ hổng trong nghiên cứu chứ không phải trong
cách viết. Báo rõ điều đó thay vì viết bù bằng văn.

## Đọc (chỉ những file này)
`Pipeline_template.md` → `NGHIEN_CUU/B1` `B2` `B6` · `C3` · `D5` · `E1` `E2` `E6`
Thêm khi cần: `TN-xx` cụ thể mà một khẳng định trích dẫn.

Không đọc log thô, không đọc cả thư mục.

## Bước 6 — Phân tích và ablation

Chạy ablation theo `B5`. Với mỗi ablation:
- Nêu rõ nó bảo vệ **đóng góp nào** trong `E2`. Ablation không bảo vệ khẳng định nào
  thì không nên đưa vào bài.
- **Khớp lại số tham số** khi bỏ một thành phần, hoặc ghi rõ là không khớp. Bỏ mô-đun
  luôn làm giảm tham số; không khớp lại thì phần chênh lệch bị gán nhầm cho ý tưởng.
  Người phản biện kiểm tra mục này đầu tiên.
- Kết luận: `bảo vệ được` / `bảo vệ một phần` / `không bảo vệ được`.

`không bảo vệ được` là kết quả hợp lệ và quan trọng — nó nghĩa là khẳng định trong bài
phải được làm nhẹ đi. Tự làm nhẹ rẻ hơn nhiều so với để người phản biện làm.

Điền `E4_PHAN_TICH_VA_THAO_LUAN.md`, chép lập luận sang `E1`.

## Bước 7 — Lắp ghép bài báo

| Mục | Lấy từ |
|---|---|
| Introduction | `B1` `B2` + `E1` nhãn `INTRO` |
| Related Work | `E6` |
| Method | `B6` + `E1` nhãn `METHOD` |
| Experimental Setup | `B3` `B4` |
| Results | `C3` → `E3` |
| Ablation | `C3` + `E1` nhãn `ABLATION` |
| Discussion | `E4` + `E1` nhãn `DISCUSSION` |
| Limitations | `D5` — **tất cả**, không chọn lọc phần dễ chịu |
| Future Work | `D4` các mục `TẠM GÁC` |

Điền `E2` `E3` `E5` `E7`.

## Cấm

- Viết một con số không có trong `C2`/`C3`
- Trích một tài liệu chưa đánh dấu đã đọc toàn văn trong `E6`
- Đặt số của bài báo khác chung bảng với số của ta mà không đánh dấu rõ
- Bỏ một dòng ablation cho kết quả bất lợi
- Làm nhẹ đi một hạn chế khi chuyển từ `D5` sang mục Limitations
- Khẳng định tính mới mà không nêu công trình gần nhất

## Báo cáo mức sẵn sàng

```
MỨC SẴN SÀNG NỘP BÀI
Đóng góp     : DG-01 đủ bằng chứng · DG-02 mới một phần (thiếu baseline khớp compute)
Thiếu        : thí nghiệm trả lời PB-03; seed 4-5 cho bảng B-01
Tài liệu     : TL-021 TL-024 chưa đọc toàn văn
Số chưa truy : 3 con số ở mục Results
Hạn chế      : đã nêu 4/4
KẾT LUẬN     : CHƯA SẴN SÀNG — 2 điểm chặn
```

## Kết thúc

Chạy Bảng 5, cập nhật Bảng 1, kết thúc bằng `SẴN_SÀNG_REVIEW` hoặc `BỊ_CHẶN`.
