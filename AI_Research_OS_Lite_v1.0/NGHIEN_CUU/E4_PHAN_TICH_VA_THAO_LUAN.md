> **🟪 E — VẬT LIỆU BÀI BÁO** · Claude tổng hợp từ `C_` và `D_` · Bạn dùng khi viết bài · Mọi con số phải truy được về một `TN-xx`

# E4 — PHÂN TÍCH VÀ THẢO LUẬN

Bảng kết quả cho biết *cái gì*. Mục này trả lời *vì sao* — và đó là phần phân biệt một
báo cáo với một bài báo.

Nguyên liệu chính lấy từ `E1_SO_TAY_LAP_LUAN.md` (nhãn `RESULT`, `ABLATION`, `DISCUSSION`).

---

## 1. Kết quả chính nói lên điều gì

| Quan sát | Diễn giải | Mức độ chắc chắn | Bằng chứng |
|---|---|---|---|
| | | ĐO ĐƯỢC / SUY RA / PHỎNG ĐOÁN | `TN-xx` |

> Ba mức này phải phân biệt rõ trong bài báo. Trình bày một suy đoán bằng giọng của
> một phép đo là dạng phóng đại phổ biến nhất trong viết khoa học.

---

## 2. Vì sao phương pháp hiệu quả *(nếu hiệu quả)*
*Cơ chế, không phải mô tả lại bảng số.*

---

## 3. Ở đâu phương pháp không hiệu quả
*Mục này làm bài báo mạnh lên, không phải yếu đi. Người phản biện tin một bài báo tự
nêu được giới hạn của mình.*

| Trường hợp | Biểu hiện | Vì sao | Bằng chứng |
|---|---|---|---|

---

## 4. Phân tích lỗi

| Nhóm lỗi | Tỷ lệ | Ví dụ | Nguyên nhân | Có sửa được không |
|---|---|---|---|---|

---

## 5. Ablation nói lên điều gì

| Cấu hình | Chênh lệch | Diễn giải | Có khớp số tham số không |
|---|---|---|---|

**Chênh lệch nào thực sự do thành phần, chênh lệch nào chỉ do số tham số?**

> Bỏ một mô-đun luôn làm giảm số tham số. Nếu không khớp lại, phần chênh lệch bị gán
> nhầm cho ý tưởng. Người phản biện kiểm tra mục này đầu tiên.

---

## 6. Kết quả bất ngờ

| Bất ngờ | Kỳ vọng ban đầu | Thực tế | Giải thích |
|---|---|---|---|

---

## 7. So sánh với các nghiên cứu khác

| `TL-xx` | Kết quả họ báo | Kết quả ta | So sánh trực tiếp được không | Nếu khác, vì sao |
|---|---|---|---|---|

---

## 8. Điều kết quả này KHÔNG chứng minh
*Viết trước khi viết phần kết luận. Nó giữ cho phần kết luận trung thực.*

---

## Vì sao chưng cất nhánh từ khoá có thể **không thể** giúp — lập luận cấu trúc

*(Ghi 2026-08-23, sau TN-04. Đây là lập luận, không phải kết quả đo.)*

Tách khoảng cách giáo viên–học sinh theo hai nhóm nhãn vàng cho một bức tranh mà con số
tổng hợp che mất:

| | nhóm CÓ SẴN (57,3%) | nhóm VẮNG (42,7%) |
|---|---|---|
| Học sinh (BIOES) | **0,6063** | **0,0000** — không thể, do cấu trúc |
| Giáo viên tốt nhất (sinh) | ~0,47–0,49 | ~0,22 |

Ghép hai dòng đó lại thì ra một kết luận khó chịu:

1. Ở nhóm **CÓ SẴN**, giáo viên **kém hơn** học sinh khoảng `0,12`. Chưng cất ở đây là
   **dạy xuống**.
2. Ở nhóm **VẮNG**, giáo viên hơn tuyệt đối — nhưng học sinh là bộ gán nhãn BIOES, nó
   **không thể xuất ra** cụm không tồn tại dưới dạng dãy từ liên tiếp, **bất kể biểu diễn
   của nó tốt đến đâu**.

Nghĩa là: **thứ duy nhất giáo viên có để cho, học sinh không có cách nào nhận.** Và thứ học
sinh có thể nhận thì giáo viên lại kém hơn.

Điều này khác với "chưa tìm được giáo viên đủ tốt". Tám cấu hình đã thử đều thất bại, nhưng
lập luận trên nói rằng ngay cả một giáo viên **tốt hơn** cũng chỉ chuyển được lợi thế qua
nhóm CÓ SẴN — nơi học sinh đã ở `76%` của trần kiến trúc (`HC-010`).

### Giới hạn của lập luận này — phải nêu trong bài báo

Lập luận trên so **chất lượng đầu ra**, trong khi `QD-008` chưng cất **đặc trưng encoder**.
Một giáo viên có đầu ra kém vẫn có thể có biểu diễn tốt hơn: đầu ra kém có thể do bộ giải
mã, không do encoder. Cổng G1 (`YC-12`) dùng chất lượng đầu ra làm **đại diện** cho chất
lượng biểu diễn — đó là một giả định của dự án, không phải một định lý.

Vậy phát biểu chặt là: *dưới giả định của cổng G1, giáo viên từ khoá không có gì để cho.*
Nếu muốn bác bỏ, phải đo trực tiếp chất lượng biểu diễn — ví dụ probing encoder của giáo
viên bằng một đầu BIOES tuyến tính và so với encoder của học sinh. Phép thử đó **rẻ hơn
nhiều** so với một vòng chưng cất đầy đủ, và nó là cách duy nhất tách được hai giả thuyết.

### Hệ quả cho quyết định

- Nếu probing cho thấy encoder giáo viên **tốt hơn**: cổng G1 đang loại nhầm, phải sửa cổng.
- Nếu encoder giáo viên **không tốt hơn**: nhánh từ khoá đóng lại, và đó là kết quả âm tính
  có bằng chứng dày (8 cấu hình, 4 họ mô hình, 2 mô thức, cộng phân tích trần).

Cả hai đường đều cho một đóng góp viết được. Đường thứ hai còn trung thực hơn phần lớn
những gì được công bố về chưng cất tri thức.
