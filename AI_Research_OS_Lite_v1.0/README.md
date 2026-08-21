# AI Research OS Lite v2.0

Bộ khung để thực hiện một nghiên cứu khoa học AI cùng Claude Code, và chuẩn bị sẵn
vật liệu để viết bài báo.

## Cấu trúc — chỉ có 2 thứ

```
Pipeline_template.md     ← Claude đọc file này ĐẦU TIÊN. Bản đồ + trạng thái dự án.
NGHIEN_CUU/              ← toàn bộ nội dung, 32 file trong 1 thư mục
CLAUDE.md                ← quy tắc làm việc
```

## Năm loại file — nhìn chữ cái đầu là biết ai viết

| Đầu tên | Loại | Ai viết | Bạn phải làm gì |
|---|---|---|---|
| `A_` | 🟩 **BẠN ĐIỀN** | Bạn, trước khi bắt đầu | Điền tay 4 file |
| `B_` | 🟦 **CLAUDE SOẠN → BẠN DUYỆT** | Claude soạn, bạn duyệt | **Đọc và duyệt** — đây là chỗ bạn kiểm soát |
| `C_` | ⬜ **CLAUDE TỰ GHI** | Claude | Không cần đụng vào |
| `D_` | 🟨 **TRÍ NHỚ** | Claude ghi, bạn xác nhận | Không được xoá |
| `E_` | 🟪 **VẬT LIỆU BÀI BÁO** | Claude tổng hợp | Dùng khi viết bài |
| `MAU_` | ⬛ Mẫu trắng | — | Copy khi cần |

Mỗi file có một dòng banner ở đầu nhắc lại nó thuộc loại nào.

## Bắt đầu

```
1. Đọc  NGHIEN_CUU/00_DOC_FILE_NAY_TRUOC.md   (3 phút)
2. Điền NGHIEN_CUU/A1 → A2 → A3 → A4
3. Mở Claude Code tại thư mục dự án
4. Gõ:  Đọc Pipeline_template.md và bắt đầu
```

Những lần sau, chỉ cần: **`Đọc Pipeline_template.md và tiếp tục`**

## Vì sao có Pipeline_template.md

Nó ghi: đang ở bước mấy, đang làm file nào, bước sau cần đọc file nào.

Nhờ vậy Claude **không phải đọc lại 32 file** hay nhớ lại phiên chat cũ — đọc một file
là biết tiếp tục từ đâu. Đây là thứ cho phép bạn quay lại dự án sau hai tháng mà không
mất phương hướng, và cho phép dùng lại bộ khung này cho nhiều dự án khác nhau.

## Chín bước

| Bước | Tên | Ai làm chính |
|---|---|---|
| 0 | Chuẩn bị | 🟩 Bạn |
| 1 | Làm rõ bài toán | 🟦 Claude hỏi → bạn duyệt |
| 2 | Thiết kế nghiên cứu | 🟦 Claude soạn → bạn duyệt |
| 3 | Phương pháp đề xuất | 🟦 Claude soạn → bạn duyệt |
| 4 | Chạy baseline | ⬜ Claude |
| 5 | Thí nghiệm chính | ⬜ Claude |
| 6 | Phân tích và ablation | ⬜🟪 Claude |
| 7 | Viết bài báo | 🟪 Claude tổng hợp → bạn viết |
| 8 | Tổng kết | 🟨 Cả hai |

## File đáng chú ý nhất

**`NGHIEN_CUU/E1_SO_TAY_LAP_LUAN.md`** — Sổ tay lập luận.

Mọi lời giải thích *vì sao* xuất hiện trong quá trình làm việc đều được ghi vào đây kèm
nhãn cho biết sẽ dùng ở mục nào của bài báo. Đó là phần khó viết lại nhất vào tuần cuối
trước hạn nộp, và cũng là phần người phản biện đánh giá cao nhất.

## Quy tắc cốt lõi

1. Một thông tin chỉ có một nơi lưu chính thức.
2. Giả định không được biến thành sự thật.
3. Không có baseline thì không kết luận được gì.
4. Không dùng test set để tuning lặp lại.
5. Kết quả âm tính vẫn phải ghi.
6. Mọi con số trong bài báo phải truy về một thí nghiệm cụ thể.
7. Không xoá thí nghiệm hỏng hay ý tưởng bị loại.

## Dùng cho dự án mới

Copy `Pipeline_template.md` + `NGHIEN_CUU/` + `CLAUDE.md` vào thư mục dự án, xoá trắng
Bảng 1, điền lại 4 file `A_`. Xem Bảng 7 trong `Pipeline_template.md`.

## Phù hợp với

Computer Vision · NLP và LLM · Time Series · Speech và OCR · Multimodal · Medical AI ·
AIoT và các bài toán nghiên cứu AI khác.

Không tập trung vào: MLOps quy mô lớn, vận hành production, quy trình kiểm soát nặng.
