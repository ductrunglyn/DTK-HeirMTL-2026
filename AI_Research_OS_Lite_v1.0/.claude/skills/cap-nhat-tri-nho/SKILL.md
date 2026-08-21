---
name: cap-nhat-tri-nho
description: Chạy Kiểm tra trí nhớ 9 câu và ghi lại những gì vừa xảy ra vào đúng file. Chạy sau mỗi task, thí nghiệm, lần sửa lỗi và cuối mỗi phiên.
---

# KIỂM TRA TRÍ NHỚ

Tri thức không được ghi ngay lúc nghĩ ra sẽ mất. Đây là quy trình biến việc ghi nhớ
từ "nhớ thì ghi" thành một thao tác có bước rõ ràng.

## Khi nào chạy

Sau mỗi task · sau mỗi thí nghiệm · sau mỗi lần sửa lỗi · cuối mỗi phiên làm việc ·
khi người dùng gõ `Chạy Kiểm tra trí nhớ`.

## Bước 1 — Liệt kê

Từ phiên làm việc vừa rồi, liệt kê: quyết định đã lấy, vấn đề đã gặp, thứ đã đo được,
điều đã học, thứ đã hoãn lại. Chưa lọc.

## Bước 2 — Trả lời cả 9 câu

Im lặng không phải câu trả lời. Trả lời rõ ràng cả khi câu trả lời là "không".

| # | Câu hỏi | Nếu CÓ |
|---|---|---|
| 1 | Có quyết định ràng buộc công việc về sau? | `D1_QUYET_DINH.md` |
| 2 | Có lỗi mất hơn 30 phút để tìm? | `C4_NHAT_KY_LOI.md` |
| 3 | Có điều gì lần sau sẽ làm khác? | `D2_BAI_HOC.md` |
| 4 | Có thí nghiệm vừa chạy? | `C2` + `C3` |
| 5 | Có cải tiến hoặc thay đổi mô hình? | `C5_LICH_SU_CAI_TIEN_MO_HINH.md` |
| 6 | Có câu hỏi sẽ được hỏi lại? | `D3_HOI_DAP_QUAN_TRONG.md` |
| 7 | Có ý tưởng mới hoặc hướng vừa bị loại? | `D4_Y_TUONG_VA_HUONG_DA_LOAI.md` |
| 8 | **Có lập luận đáng đưa vào bài báo?** | `E1_SO_TAY_LAP_LUAN.md` |
| 9 | Có ranh giới nào không gỡ được? | `D5_HAN_CHE_DA_BIET.md` |

Câu 8 hay bị bỏ qua nhất và có giá trị lâu dài nhất. Mỗi lần Claude giải thích *vì sao*
một điều gì đó đúng hoặc sai, đó là ứng viên cho `E1`.

## Bước 3 — Ghi

Với mỗi câu trả lời CÓ: mở file tương ứng, dùng mẫu có sẵn, cấp mã tiếp theo, điền đầy đủ.

- Một sự kiện một bản ghi. Không gộp nhiều việc vào một mục.
- Chỉ thêm mới vào `D_`. Không sửa, không xoá mục cũ.
- Quyết định bị thay thế: đổi trạng thái sang `BỊ THAY THẾ bởi QD-xxx`, giữ nguyên nội dung cũ.

## Bước 4 — Báo cáo

```
KIỂM TRA TRÍ NHỚ
1 quyết định  CÓ  -> QD-004 chọn macro-F1 làm chỉ số chính
2 lỗi         không
3 bài học     CÓ  -> BH-002 phải assert train/test không giao nhau
4 thí nghiệm  CÓ  -> TN-007 xong
5 mô hình     không
6 hỏi đáp     không
7 ý tưởng     CÓ  -> YT-003 TẠM GÁC
8 lập luận    CÓ  -> LL-005 vì sao accuracy đánh lừa ở dữ liệu lệch
9 hạn chế     không
```

Cả 9 câu "không" là hợp lệ và vẫn phải báo cáo. Không báo cáo là lỗi quy trình.

## Bước 5 — Cập nhật Pipeline

Cập nhật **Bảng 1** của `Pipeline_template.md`: bước hiện tại, trạng thái, file đang làm,
đang chờ ai, việc tiếp theo.

## Không ghi cái gì

Việc chạy đúng như dự kiến. Lỗi sửa trong một phút. Thứ mà code đã tự nói lên.
Trí nhớ ghi mọi thứ cũng vô dụng như trí nhớ không ghi gì — bảng tra sẽ không tìm được nữa.
