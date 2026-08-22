# TN-00b — Đo độ phủ của nhãn từ khoá vàng trong văn bản

> **Thí nghiệm đo dữ liệu, không huấn luyện mô hình.** Chạy trên CPU.
> Mã: `souce_code/scripts/measure_label_coverage.py`

## Vì sao thí nghiệm này quan trọng

Học sinh TransMTL và mọi giáo viên từ khoá trong dự án đều là **bộ gán nhãn BIOES trên
chuỗi token**. Chúng chỉ có thể đánh dấu **một dãy từ liên tiếp đã có sẵn** trong văn bản.

Suy ra một điều không thể tránh: **cụm từ khoá vàng nào không tồn tại trong bài dưới dạng
dãy từ liên tiếp thì không mô hình nào trong kiến trúc này xuất ra được — kể cả một mô
hình hoàn hảo.** Đó là **trần cứng của Recall**, và mọi con số Key-F1 của dự án phải được
đọc trong tương quan với trần đó, không phải trong tương quan với 1,0.

Không có phép đo này, một Key-F1 bằng 0,44 trông như "mới đạt 44%". Có nó rồi thì con số
đúng là **82% của trần khả thi**. Hai cách đọc dẫn tới hai kết luận trái ngược về việc còn
bao nhiêu dư địa cải thiện.

## Cách đo — đo BỐN mức độ chặt, vì chúng cho số rất khác nhau

| Mức | Định nghĩa | Dùng để làm gì |
|---|---|---|
| 1 | Khớp **chuỗi con** trong văn bản đã chuẩn hoá (mức ký tự) | Con số rộng nhất; **KHÔNG dùng làm trần** |
| 2 | Khớp **dãy TỪ liên tiếp** trên lưới từ | ← **TRẦN THẬT SỰ**, đúng thứ mô hình BIOES thấy |
| 3 | Mức 2, và nằm trọn trong 512 từ đầu | Thêm giới hạn `LEN_IN` của học sinh (`QD-004`) |
| 4 | Mức 2 sau khi **bỏ dấu** | Đo phần mất chỉ vì khác dấu/hoa thường |

**Vì sao mức 1 không dùng được làm trần.** Khớp chuỗi ký tự có thể cắt ngang giữa từ: cụm
`học sinh` khớp được bên trong `sinh học sinh học` dù ở đó nó không phải một cụm danh từ.
Bộ gán nhãn BIOES làm việc trên **ranh giới từ**, nên chỉ mức 2 phản ánh đúng khả năng của
nó. Chênh lệch giữa mức 1 và mức 2 (khoảng 8 điểm) chính là phần khớp giả.

**Chuẩn hoá dùng ở mọi mức:** NFC → chữ thường → gộp khoảng trắng. Đúng bằng hàm `_norm()`
mà `train_teacher_key.py` và `evaluation.py` đang dùng, để con số này so được trực tiếp với
Key-F1 chứ không phải một đại lượng khác.

```bash
python scripts/measure_label_coverage.py --split train val test
# -> results/TN-00b_do_phu_nhan.txt
```

## Kết quả

*(Số dưới đây đo trên **300 bài `val`**. Lần chạy toàn bộ 32.521 bài đang chạy —
điền lại khi xong, và **không xoá số cũ** để thấy mẫu nhỏ lệch bao nhiêu.)*

| Mức | Số cụm | % |
|---|---|---|
| 1. chuỗi con thô | 814 | 61,9% |
| **2. dãy từ liên tiếp** | **709** | **53,9%** |
| 3. mức 2, trong 512 từ đầu | 709 | 53,9% |
| cứu thêm nếu bỏ dấu | 7 | 0,5% |

→ **46,1% từ khoá vàng không thể được xuất ra bởi bất kỳ mô hình BIOES nào.**

### Phân tách theo độ dài cụm — phần quan trọng nhất

| Độ dài | Khớp / Tổng | Tỷ lệ |
|---|---|---|
| 1 từ | 193/228 | **84,6%** |
| 2 từ | 321/576 | 55,7% |
| 3 từ | 107/202 | 53,0% |
| 4 từ | 54/180 | **30,0%** |
| 5 từ | 17/72 | **23,6%** |
| 6 từ | 9/29 | 31,0% |

**Trần sụp theo độ dài cụm.** Cụm 4–5 từ gần như không tồn tại nguyên văn trong bài.

## Kết luận

1. **Trần Recall của kiến trúc gán nhãn là ~0,54**, không phải 1,0. Mọi bảng kết quả từ
   khoá phải ghi con số này, nếu không người đọc sẽ đánh giá sai dư địa còn lại.
2. **Key-F1 0,4397 của học sinh = 82% của trần**, không phải 44% của tuyệt đối.
3. **Recall kẹt quanh 0,20–0,34 ở mọi giáo viên không phải do mô hình kém** mà phần lớn do
   cụm dài không khớp được. Đây là lời giải thích cho `HC-009` mà bốn cấu hình giáo viên
   đều không vượt qua được.
4. **Nhãn vàng chắc chắn không đầy đủ theo chiều ngược lại nữa**: nhãn do biên tập viên
   viết cho mục đích xuất bản (`HC-004`), nên vừa có cụm không nằm trong bài, vừa **thiếu**
   những cụm đúng có trong bài. Đây là cơ sở định lượng cho hướng "đồng thuận bổ khuyết
   nhãn" ghi ở `D4`.

## Đối chiếu với TN-00

TN-00 đã đo "từ khoá có trong toàn bài 65,2%" và "trong 512 token đầu 60,3%". Con số đó
**cao hơn** 53,9% ở đây vì TN-00 đo **khớp chuỗi con** (mức 1), còn đây đo **khớp dãy từ**
(mức 2). Hai con số không mâu thuẫn — chúng đo hai thứ khác nhau, và **mức 2 mới là con số
phải dùng khi nói về trần của mô hình**. `HC-001` cần được đọc lại theo ghi chú này.

## Hạn chế của chính thí nghiệm này

- Chỉ xét khớp **chính xác sau chuẩn hoá**. Cụm vàng `ô nhiễm không khí` và cụm trong bài
  `ô nhiễm của không khí` bị tính là không khớp, dù về ngữ nghĩa là một. Trần thật có thể
  cao hơn 53,9% một chút nếu tính khớp mềm.
- Không đo được chiều ngược lại (nhãn **thiếu**) — việc đó cần `D4` mục "che nhãn để đo".
