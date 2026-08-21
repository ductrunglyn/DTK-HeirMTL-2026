# CHANGELOG

## [2.0.0] — Tái cấu trúc theo vai trò file

Vấn đề của v1.0: 66 file nằm rải trong 9 thư mục, không có gì cho biết file nào người
dùng phải điền, file nào Claude tự điền, file nào cần duyệt. Người mới không biết bắt
đầu từ đâu.

### Thêm

- **`Pipeline_template.md`** ở ngoài thư mục nội dung — bản đồ và trạng thái dự án.
  Claude đọc **một** file này là biết đang ở bước nào, đang làm file nào, và cần đọc
  đúng file nào để tiếp tục. Không phải đọc lại toàn bộ thư mục hay nhớ lại phiên chat cũ.
  - Bảng 1: trạng thái hiện tại (phần duy nhất thay đổi thường xuyên)
  - Bảng 2: tiến độ 9 bước
  - Bảng 3: **định tuyến đọc file** theo từng bước
  - Bảng 4: chi tiết từng bước
  - Bảng 5: Kiểm tra trí nhớ 9 câu
  - Bảng 6: quy tắc cho Claude
  - Bảng 7: cách dùng lại cho dự án mới

- **`NGHIEN_CUU/E1_SO_TAY_LAP_LUAN.md`** — sổ tay lập luận. Ghi lại mọi lời giải thích
  *vì sao* xuất hiện trong quá trình làm việc, kèm nhãn cho biết sẽ dùng ở mục nào của
  bài báo. Đây là phần khó viết lại nhất vào tuần cuối trước hạn nộp.

- **`NGHIEN_CUU/00_DOC_FILE_NAY_TRUOC.md`** — hướng dẫn 3 phút cho người chưa biết gì.

- **Ba bước mới trong quy trình:** Bước 4 (chạy baseline riêng), Bước 6 (phân tích và
  ablation), Bước 8 (tổng kết). Trước đây baseline lẫn vào bước thí nghiệm và thường bị bỏ.

### Thay đổi

- **Toàn bộ 9 thư mục gộp thành một: `NGHIEN_CUU/`.** 33 file, tên file mã hoá vai trò
  ngay ở chữ cái đầu:

  | Đầu tên | Ai viết |
  |---|---|
  | `A_` | 🟩 Người dùng điền, trước khi bắt đầu |
  | `B_` | 🟦 Claude soạn → người dùng duyệt |
  | `C_` | ⬜ Claude tự ghi |
  | `D_` | 🟨 Trí nhớ, chỉ thêm không xoá |
  | `E_` | 🟪 Vật liệu bài báo |
  | `MAU_` | ⬛ Mẫu trắng |

- **Mỗi file có một dòng banner ở đầu** nhắc lại nó thuộc loại nào và Claude được phép
  làm gì với nó. Không cần nhớ quy ước.

- **Mỗi file `B_` có ô ☑ DUYỆT ở cuối.** Claude không được tự đánh dấu.

- Kiểm tra trí nhớ mở rộng từ 6 lên **9 câu**, thêm câu về lập luận cho bài báo, ý tưởng
  bị loại, và hạn chế đã biết.

- 5 skill viết lại: mỗi skill khai báo rõ **đọc file nào**, ghi file nào, và điều kiện
  hoàn thành.

- `CLAUDE.md` viết lại quanh quy tắc "đọc `Pipeline_template.md` trước tiên".

### Bỏ

- `PROMPT_KHOI_DONG.md` — thay bằng một câu lệnh duy nhất:
  `Đọc Pipeline_template.md và tiếp tục`
- 9 file `README.md` con trong từng thư mục — nội dung đã nằm trong banner của từng file
  và trong Bảng 3.

### Lưu ý

Thư mục vẫn tên `AI_Research_OS_Lite_v1.0`. Nếu muốn khớp phiên bản, đổi tên thành
`AI_Research_OS_Lite_v2.0`. Nội dung không phụ thuộc vào tên thư mục.

## [1.0.0]

Bản đầu: 66 file, 9 thư mục, 5 skill, 2 rule.
