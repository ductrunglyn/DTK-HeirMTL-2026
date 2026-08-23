# TN-04 — KẾT QUẢ: Stage 1 kịch bản A (trước học chéo)

**Ngày:** 2026-08-23 · **Bản ghi giả thuyết:** `TN-04_stage1_kich_ban_A.md`
**Đo:** beam 4, **toàn bộ val** (6 504 bài). Chọn epoch bằng greedy/2 000 rồi đo lại — đúng
ràng buộc ghi trước.

## Bảng chính

| | tham số | ROUGE-L | vs v2 | Key-F1 | vs v2 | novel-2gram |
|---|---|---|---|---|---|---|
| ViT5-base đa nhiệm | 226,0M | 0,3915 | +0,0807 | **0,3841** | −0,0490 | 0,3396 |
| BARTpho đa nhiệm | 395,8M | **0,3956** | +0,0848 | 0,3779 | −0,0552 | 0,2938 |
| **Học sinh TransMTL_v2** | 36,0M | 0,3108 | — | **0,4331** | — | **0,7308** |
| lead-3 (`TN-01`) | 0 | 0,2935 | — | 0,1104 | — | 0,0000 |

## Cổng G1 (`B6` v2 §5)

| nhiệm vụ | max hai giáo viên | ngưỡng | |
|---|---|---|---|
| Tóm tắt | 0,3956 | 0,3167 | **✓ QUA** |
| Từ khoá | 0,3841 | 0,4416 | **✗ TRƯỢT** −0,0575 |

## Phán xử bốn dự đoán ghi trước

| | dự đoán | kết quả |
|---|---|---|
| `DĐ-1` | chia sẻ hai nhiệm vụ **không** giúp từ khoá quá ngưỡng nhiễu (< 0,3747) | **✗ BỊ BÁC BỎ.** BARTpho đa nhiệm 0,3779 so với đơn nhiệm 0,3662 = **+0,0117**, gấp 1,4 lần ngưỡng. Chia sẻ **có** giúp |
| `DĐ-2` | BARTpho từ khoá bão hoà **dưới 0,39** dù 12 epoch | ✓ ĐÚNG — đỉnh 0,3779 ở epoch 8, dừng sớm ở epoch 11 |
| `DĐ-3` | ViT5 thắng ở tóm tắt; hoà ở từ khoá | **nửa sai** — BARTpho thắng tóm tắt (p = 0,0004); từ khoá **không hoà**, ViT5 thắng thật (p = 0,0214) |
| `DĐ-4` | không giáo viên nào qua cổng từ khoá | ✓ ĐÚNG — max 0,3841, thiếu 0,0575 |

**Hai đúng, một bị bác bỏ, một nửa sai.** `DĐ-1` bị bác bỏ là thông tin có giá trị: thiết
kế đa nhiệm của Stage 1 **không chỉ vô hại mà còn có ích** cho nhánh yếu.

## Phép gán giáo viên cho nhiệm vụ — paired bootstrap, không dùng ngưỡng seed

`QD-017` bắt buộc dùng paired bootstrap cho phép so giáo viên–giáo viên. 10 000 vòng, ghép
cặp theo bài, trên toàn val:

| | hiệu | KTC 95% | p |
|---|---|---|---|
| Từ khoá: ViT5 − BARTpho | +0,0062 | [+0,0010, +0,0115] | **0,0214** |
| Tóm tắt: ViT5 − BARTpho | −0,0041 | [−0,0065, −0,0017] | **0,0004** |

> **BARTpho → tóm tắt · ViT5 → từ khoá.** Phân ly kép, cả hai chiều đều có ý nghĩa.

**Điểm phương pháp đáng ghi vào bài báo.** Cả hai chênh lệch **nằm trong** ngưỡng nhiễu seed
(0,0059 / 0,0085). Dùng ngưỡng đó sẽ tuyên bố "hoà" cả hai và **mất phép gán**. Paired
bootstrap loại được phương sai giữa các bài nên nhạy hơn hẳn. Ngưỡng seed ở đây không chỉ
sai về nguyên tắc (`QD-017`) mà còn **quá bảo thủ**.

## Kết quả quan trọng nhất: cổng tóm tắt QUA, nhưng giáo viên thắng bằng CHÉP

| | ROUGE-L | novel-2gram | vị trí trên thang chép→học sinh |
|---|---|---|---|
| lead-3 | 0,2935 | 0,0000 | 0% |
| BARTpho | 0,3956 | 0,2938 | **40%** |
| ViT5 | 0,3915 | 0,3396 | **46%** |
| Học sinh | 0,3108 | 0,7308 | 100% |

Giáo viên hơn ROUGE-L `+0,08` nhưng sinh **chưa tới một nửa** lượng bigram mới của học sinh.
Đây đúng là cơ chế `HC-005` bắt được ở lead-3 và `QD-013` được thêm vào để đo.

**Hệ quả:** chưng cất đặc trưng từ hai giáo viên này nhiều khả năng kéo học sinh về phía
trích rút. `HC-008` đã cảnh báo điều này với ViT5 đơn nhiệm; nay xác nhận trên cả hai giáo
viên với số liệu đầy đủ.

Nói cách khác: **cả hai nhánh đều có vấn đề, khác kiểu.** Từ khoá trượt cổng thẳng. Tóm tắt
qua cổng ROUGE nhưng giáo viên kém hẳn trên chính trục ta thêm vào để chống chép.

## Phân tách theo nhóm nhãn (từ khoá)

| | nhóm CÓ SẴN (57,1%) | nhóm VẮNG (42,9%) |
|---|---|---|
| Học sinh | **0,6063** | 0,0000 (không thể, do cấu trúc) |
| ViT5 | 0,4865 | 0,2323 |
| BARTpho | 0,4815 | 0,2344 |

Khớp đúng lập luận cấu trúc đã ghi ở `E4` **trước khi** có số: giáo viên kém học sinh
`~0,12` ở phần cả hai làm được, và chỉ hơn ở phần học sinh không thể nhận.

## Xử lý

- [x] Tóm tắt QUA CỔNG — nhưng kèm cảnh báo chép, xem trên
- [x] Từ khoá TRƯỢT CỔNG — cấu hình thứ 8 liên tiếp

## Dẫn tới

Ba việc, không việc nào chạy được nếu người dùng chưa quyết:
1. **Probing encoder** (`E4`) — tách giả thuyết "giáo viên kém thật" khỏi "đầu ra kém nhưng
   biểu diễn tốt". Rẻ, và là phép thử duy nhất bác bỏ được cổng G1.
2. **Cross-fitting cho `TN-05`** (`HC-012`) — ~14 giờ, bắt buộc nếu muốn học chéo kết luận
   được điều gì.
3. **Quyết định về nhánh tóm tắt** — có chưng cất từ một giáo viên chép nhiều hơn học sinh
   2,2 lần không, và nếu có thì bảo vệ tính diễn đạt lại bằng cách nào.
