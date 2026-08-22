# TN-04 — Stage 1, kịch bản A: hai giáo viên đa nhiệm, TRƯỚC học chéo

**Lập ngày:** 2026-08-22 17:02 — **TRƯỚC KHI CÓ KẾT QUẢ**
**Căn cứ:** `B6` v2 (đã duyệt) §1, §5 · `QD-016` (chọn trên val) · `QD-018` (mốc v2)
**Log:** `logs/tn04_stage1_multitask.log`

## Mục đích

Kịch bản A của Stage 1: đo **cả hai giáo viên trên cả hai nhiệm vụ** khi chưa học chéo.
Đây là mốc để kịch bản B (sau học chéo) so vào, và là phép thử cổng G1 dưới thiết kế mới.

## Cấu hình

| | |
|---|---|
| Giáo viên | `VietAI/vit5-base` (226,0M) · `vinai/bartpho-syllable` (395,8M) |
| Kiến trúc | **một checkpoint đa nhiệm mỗi giáo viên**, tiền tố `"tom tat: "` / `"tu khoa: "` |
| Epoch | **12**, `--patience 3` (tăng từ 5 theo yêu cầu người dùng 2026-08-22) |
| Chọn | trên `val`, giải mã greedy, 2 000 bài · checkpoint đã chọn đo lại bằng beam trên toàn val |
| Lưu | **hai** checkpoint mỗi giáo viên — đỉnh hai nhiệm vụ hiếm khi cùng epoch |

## Mốc đối chiếu

| | ROUGE-L | Key-F1 |
|---|---|---|
| **Học sinh TransMTL_v2** (`QD-018`) | **0,3108** | **0,4331** |
| ViT5 đơn nhiệm (`TN-03`) | 0,3839 | — |
| BARTpho đơn nhiệm (`TN-03c`) | — | 0,3662 |
| Ngưỡng nhiễu (`QD-012`, đọc kèm `QD-017`) | 0,0059 | 0,0085 |

## Dự đoán ghi TRƯỚC

**DĐ-1 — Chia sẻ hai nhiệm vụ KHÔNG giúp nhánh từ khoá quá ngưỡng nhiễu.**
BARTpho đa nhiệm sẽ **không** vượt `0,3747` (= 0,3662 + 0,0085). Cơ chế: hai định dạng đầu
ra quá khác nhau, bộ giải mã dùng chung phải phục vụ cả hai.
*Bác bỏ nếu:* Key-F1 đa nhiệm > 0,3747.

**DĐ-2 — Epoch không phải nút thắt. BARTpho từ khoá sẽ bão hoà dưới `0,39` dù có 12 epoch.**
Cơ chế: đà tăng đo được giảm một nửa mỗi epoch (`+0,0446 → +0,0172 → +0,0100 → +0,0023`);
tổng phần còn lại của cấp số nhân đó khoảng `+0,005`.
*Bác bỏ nếu:* Key-F1 ≥ 0,39. **Đây là dự đoán mạnh nhất và dễ bác bỏ nhất trong bản này.**

**DĐ-3 — ViT5 thắng BARTpho ở tóm tắt; hai bên hoà ở từ khoá.**
*Bác bỏ nếu:* BARTpho ≥ ViT5 ở ROUGE-L, hoặc chênh lệch Key-F1 giữa hai bên > 0,0085.

**DĐ-4 — Không giáo viên nào qua cổng ở nhánh từ khoá.**
*Bác bỏ nếu:* bất kỳ Key-F1 nào > 0,4331.

## Ngưỡng phán xử (`B6` v2 §5)

Cổng G1 mới: **mỗi nhiệm vụ phải có ÍT NHẤT MỘT giáo viên vượt học sinh.**

| Nhiệm vụ | Điều kiện |
|---|---|
| Tóm tắt | max(ViT5, BARTpho) > 0,3108 + 0,0059 |
| Từ khoá | max(ViT5, BARTpho) > 0,4331 + 0,0085 |

Lấy max của hai giáo viên khiến cổng **dễ qua hơn** cổng cũ — phải nêu trong bài báo.

## Yêu cầu bổ sung của người dùng (2026-08-22)

> *"sau khi thực hiện xong stage 1 thì kết quả của cả 2 teacher đều tốt hơn student ở chính
> task vụ mạnh nhất của nó."*

Chặt hơn cổng G1: **cả hai** giáo viên phải vượt, không phải chỉ một. Ghi nhận là **mục
tiêu**; chưa chốt là điều kiện cứng — người dùng chưa trả lời câu hỏi đó.

Bằng chứng hiện có nói yêu cầu này khó ở nhánh từ khoá: khoảng cách `−0,0669` bằng 8 lần
ngưỡng nhiễu, và nó nằm ở nhóm CÓ SẴN (giáo viên `0,4685` so với học sinh `0,6063`,
chênh `−0,1378`), không phải ở nhóm vắng.

## Hai đường tới mốc — ghi trước để không lẫn lộn về sau

| đường | phải làm gì | hệ số | epoch có giúp không |
|---|---|---|---|
| **A** nâng nhóm CÓ SẴN | 0,4685 → 0,5836 | ×1,25 | đây là đường epoch đi, và nó đang cạn |
| **B** nâng nhóm VẮNG | 0,2263 → 0,3844 | ×1,70 | không — đây là đường **học chéo** đi |

Nếu `TN-04` xác nhận `DĐ-2`, kết luận là: **ngân sách huấn luyện không phải nút thắt, bước
học chéo mới là chỗ quyết định.** Đó là thông tin có giá trị kể cả khi cổng trượt.

## Hạn chế biết trước

- Một seed mỗi giáo viên.
- Chọn epoch bằng greedy trên 2 000 bài. Độ nhạy subset đo được `~0,019` (`LOI-006`), đủ để
  đảo thứ tự hai epoch liền nhau. Số **báo cáo** luôn là beam trên toàn val.
- Kéo epoch từ 5 lên 12 cũng đổi lịch learning rate → không phải "cùng thí nghiệm chạy lâu
  hơn". Khi so với `TN-03c` phải nhớ điều này.
- ViT5-base 226M so với BARTpho 395,8M — chênh lệch cỡ mô hình chưa được kiểm soát. Cỡ mô
  hình là đòn bẩy **có bằng chứng đo được** (PhoBERT-base 0,3151 → XLM-R-large 0,3566,
  `+0,0415`). Nếu `TN-04` trượt, `VietAI/vit5-large` là bước tiếp theo hợp lý hơn epoch.

## Xử lý

- [ ] QUA CỔNG cả hai nhiệm vụ  - [ ] chỉ tóm tắt  - [ ] trượt cả hai

*(điền sau khi chạy)*

---

## Ghi thêm 2026-08-22 20:05 — chuẩn bị cho `TN-05` (học chéo)

`scripts/cross_check.py` đã viết và kiểm thử đường code. Hai loại rác mà **đồng thuận
không lọc được** đã lộ ra ngay trong lần thử đầu và đã có bộ lọc riêng:

| rác | ví dụ bắt được | vì sao đồng thuận không chặn |
|---|---|---|
| Thẻ chuyên mục | `tin nóng` (3 lần trên 20 bài) | cả hai giáo viên đều học cùng thói quen từ dữ liệu |
| Ảo giác tên riêng | `belander graham bell` | cả hai hỏng cùng kiểu thì vẫn "đồng thuận" |

Bộ lọc: (1) loại danh sách thẻ chuyên mục của `TN-00d`; (2) cụm phải **là nhãn vàng thật ở
đâu đó trong train** hoặc **có đủ mọi từ trong bài** (nhóm B1). Kết quả thử: loại 8/29.

**Tham số chưa chốt — phân vị điểm.** Mức 50 giữ 52% ứng viên, quá rộng so với thông lệ
pseudo-labeling (top 10–20%). `TN-05` phải quét vài mức (ví dụ 50 / 75 / 90) và **chọn trên
`val`** theo `QD-016`. Đây là siêu tham số nhạy nhất của bước học chéo; không được chọn nó
sau khi nhìn kết quả.

**Ghi trước cho `TN-05`:** nếu nhãn giả nâng được **nhóm VẮNG** của giáo viên mà **không hạ
nhóm CÓ SẴN** quá ngưỡng nhiễu, lập luận `E1/METHOD` đứng. Nếu nó nâng chỉ số đầy đủ nhưng
hạ nhóm CÓ SẴN, thì cái ta mua được là nhiễu chứ không phải tri thức, và phải ghi vào `D4`.


---

## Ghi thêm 2026-08-22 20:20 — `HC-012` đã đo, `TN-05` bị chặn

Thầy hướng dẫn của người dùng hỏi *"Phần chia dữ liệu 2 phần (build pre-trained models,
self-learning) thế nào?"* → không có phần chia nào. Đã đo mức độ ghi nhớ:

`TRAIN 0,5713` so với `VAL 0,3750` — chênh **+0,1963 = 23,1 lần** ngưỡng nhiễu. Riêng nhóm
VẮNG (nhóm mà nhãn giả nhắm tới) chênh **+0,1770**, tức +81% tương đối.

`TN-05` không được chạy cho tới khi có cross-fitting. Xem `HC-012`.

**Điều này KHÔNG ảnh hưởng tới `TN-04`.** Mọi con số của `TN-04` đo trên `val`, mà `val`
chưa từng nằm trong dữ liệu huấn luyện giáo viên. Bốn dự đoán ghi trước vẫn phán xử được.
