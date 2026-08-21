> **🟪 E — VẬT LIỆU BÀI BÁO** · Claude tổng hợp từ `C_` và `D_` · Bạn dùng khi viết bài · Mọi con số phải truy được về một `TN-xx`

# E3 — BẢNG VÀ HÌNH

**Quy tắc số một: không con số nào được gõ tay.** Mọi bảng và hình phải sinh lại được
bằng một lệnh. Số gõ tay sẽ lệch khỏi nguồn và không kiểm chứng lại được vào đúng lúc
cần nhất — lúc viết phản hồi phản biện.

---

## Danh sách

| Mã | Loại | Nội dung | Khẳng định nó bảo vệ | Nguồn số | Lệnh sinh lại | Trạng thái |
|---|---|---|---|---|---|---|
| B-01 | bảng | Kết quả chính | DG-01 | TN-xx | `` | NHÁP |
| H-01 | hình | | | | | NHÁP |

---

## B-XXX — <tên bảng>

**Khẳng định nó bảo vệ**

**Nội dung**

| Phương pháp | Chỉ số chính | Chỉ số phụ | Nguồn |
|---|---|---|---|
| Baseline | | | TN-xx |
| **Đề xuất** | | | TN-xx |

**Điều kiện từng dòng** *(bắt buộc)*

| Dòng | Dữ liệu | Số seed | Ngân sách huấn luyện | Cùng giao thức với dòng ta? |
|---|---|---|---|---|

**Số lấy từ bài báo khác** *(nếu có)*

| Dòng | `TL-xx` | Giao thức của họ | So sánh trực tiếp được không |
|---|---|---|---|

> Số trích từ bài báo khác **phải đánh dấu rõ** (ví dụ dấu †) và không bao giờ được
> trình bày như thể ta tự đo. Đây là lỗi vô ý phổ biến nhất trong bảng kết quả.

**Xử lý thống kê** — số seed, cách báo cáo độ lệch, in đậm theo tiêu chí nào

**Lệnh sinh lại**
```bash
```

**Chú thích (caption)** *(đọc hiểu được mà không cần đọc thân bài)*

---

## H-XXX — <tên hình>

**Khẳng định nó bảo vệ**

**Hình thể hiện gì** — trục, đơn vị, đường, thanh sai số, cỡ mẫu

**Nguồn dữ liệu** — `TN-xx`

**Lệnh sinh lại**
```bash
```

**Chú thích**

**Kiểm tra**
- [ ] Có thanh sai số ở mọi chỗ có so sánh
- [ ] Ghi cỡ mẫu
- [ ] Trục có nhãn và đơn vị
- [ ] Đọc được khi in đen trắng
- [ ] An toàn với người mù màu
- [ ] Trục Y **không** bị cắt để phóng đại khác biệt
- [ ] Có baseline bên cạnh phương pháp đề xuất
