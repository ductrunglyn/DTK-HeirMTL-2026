# ĐỌC FILE NÀY TRƯỚC — 3 PHÚT

Bạn đang có một bộ khung để làm một nghiên cứu khoa học AI cùng Claude Code.

## 1. Chỉ có 5 loại file. Nhìn chữ cái đầu là biết ngay

| Đầu tên | Loại | Ai viết? | Bạn phải làm gì |
|---|---|---|---|
| **`A_`** | 🟩 **BẠN ĐIỀN** | **Bạn**, trước khi bắt đầu | Điền tay. Claude không được tự điền |
| **`B_`** | 🟦 **CLAUDE SOẠN → BẠN DUYỆT** | Claude soạn, bạn sửa và duyệt | **Đọc kỹ và duyệt.** Đây là chỗ bạn kiểm soát hướng đi |
| **`C_`** | ⬜ **CLAUDE TỰ GHI** | Claude, trong lúc làm việc | Không cần đụng vào. Xem khi muốn biết đã làm gì |
| **`D_`** | 🟨 **TRÍ NHỚ** | Claude ghi, bạn xác nhận | Không được xoá. Đây là thứ giữ cho dự án không lặp lại sai lầm |
| **`E_`** | 🟪 **VẬT LIỆU BÀI BÁO** | Claude tổng hợp, bạn viết | Khi viết bài báo thì lấy từ đây ra |
| `MAU_` | ⬛ Mẫu trắng | — | Copy khi cần tạo bản ghi mới |

Mỗi file đều có một dòng banner ở đầu nhắc lại nó thuộc loại nào. Không cần nhớ.

## 2. Bạn chỉ cần làm 3 việc

1. **Điền 4 file `A_`** trước khi bắt đầu. Chưa biết thì ghi `CHƯA BIẾT` — đó là câu
   trả lời hợp lệ và Claude sẽ hỏi bạn sau.
2. **Duyệt các file `B_`** khi Claude soạn xong. Đây là việc quan trọng nhất của bạn.
3. **Xác nhận khi Claude báo đã ghi trí nhớ** (`D_`). Nếu Claude ghi sai bản chất một
   quyết định, sửa ngay lúc đó — một tháng sau sẽ không ai nhớ để sửa.

Mọi thứ còn lại Claude tự làm.

## 3. Bắt đầu như thế nào

```
Bước 1. Điền NGHIEN_CUU/A1_BAI_TOAN.md → A2 → A3 → A4
Bước 2. Mở Claude Code tại thư mục dự án
Bước 3. Gõ:  Đọc Pipeline_template.md và bắt đầu
```

Từ đó trở đi, mỗi lần mở phiên làm việc mới bạn chỉ cần gõ **`Đọc Pipeline_template.md
và tiếp tục`**. Claude sẽ tự biết đang ở bước nào và cần đọc file nào.

## 4. Vì sao có `Pipeline_template.md` ở ngoài thư mục này

Đó là **bản đồ và trạng thái** của dự án. Nó ghi: đang ở bước mấy, đang làm file nào,
bước sau cần đọc những file nào.

Nhờ nó, Claude **không phải đọc lại toàn bộ 30 file** hay nhớ lại cả phiên chat cũ —
chỉ đọc 1 file là biết phải tiếp tục từ đâu. Đây là thứ giúp bạn quay lại dự án sau
2 tháng mà không mất phương hướng.

**Quy tắc:** cuối mỗi phiên làm việc, Claude phải cập nhật lại trạng thái trong
`Pipeline_template.md`. Nếu Claude quên, bạn nhắc: *"Cập nhật Pipeline_template.md"*.

## 5. File quan trọng nhất mà người mới hay bỏ qua

**`E1_SO_TAY_LAP_LUAN.md`** — Sổ tay lập luận.

Trong lúc làm nghiên cứu, Claude sẽ giải thích rất nhiều điều: vì sao chọn cách này,
vì sao kết quả lại như vậy, vì sao phương pháp cũ thất bại. Những lời giải thích đó
**chính là phần "tại sao" của bài báo** — và chúng biến mất nếu không ghi lại.

Mỗi lần có một lập luận đáng giá, nó được ghi vào `E1` kèm nhãn cho biết sẽ dùng ở
mục nào của bài báo. Đến lúc viết bài, bạn không phải nghĩ lại từ đầu.

## 6. Ba điều Claude không bao giờ được làm

1. Tự điền file `A_` thay bạn.
2. Tự đánh dấu `ĐÃ DUYỆT` cho file `B_`. Chỉ bạn mới duyệt được.
3. Xoá bất cứ thứ gì trong `D_`. Thí nghiệm thất bại và ý tưởng bị loại là những
   bản ghi có giá trị nhất — chúng ngăn bạn đi lại đúng ngõ cụt cũ.

## 7. Câu hỏi thường gặp

**Tôi chưa biết dùng metric nào, có sao không?**
Không sao. Ghi `CHƯA BIẾT` vào `A4`. Bước 2 Claude sẽ đề xuất và giải thích, bạn chọn.

**Tôi có thể bỏ qua bước nào không?**
Có thể bỏ Bước 6 (ablation) nếu không viết bài báo. Không nên bỏ Bước 4 (baseline) —
không có baseline thì mọi con số về sau đều vô nghĩa.

**Dự án của tôi không phải AI thuần, có dùng được không?**
Được. Bộ khung này không giả định loại mô hình nào.

**Tôi làm nhiều dự án cùng lúc thì sao?**
Mỗi dự án một bản copy của `Pipeline_template.md` + thư mục `NGHIEN_CUU/`. Chúng độc
lập hoàn toàn.
