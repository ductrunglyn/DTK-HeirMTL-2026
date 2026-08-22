# B6 v2 — PHƯƠNG PHÁP ĐỀ XUẤT (BẢN VIẾT LẠI, **CHỜ NGƯỜI DÙNG DUYỆT**)

> ✅ **ĐÃ DUYỆT** — người dùng, 2026-08-22, kèm điều kiện sửa §6.4 (đã sửa, xem bên dưới).
> Bản này viết lại theo thiết kế hai giai đoạn người dùng mô tả ngày 2026-08-22.
> `B6` v1 vẫn giữ nguyên, không xoá.
> *(Tên file vẫn còn hậu tố `_DE_XUAT` để không phá đường dẫn đang mở; nội dung đã duyệt.)*

## 0. Vì sao phải viết lại

`B6` v1 giả định **mỗi giáo viên một nhiệm vụ ngay từ đầu**. Thiết kế đó có một lỗ hổng
mà người dùng chỉ ra: học chéo đòi hỏi mỗi bên nói được điều gì đó về nhiệm vụ của bên
kia, mà "mỗi giáo viên một nhiệm vụ" lại xoá đúng phần chồng lấn đó.

Ghi nhận sai sót của người viết: tại `D4/YT-01` tôi kết luận hai ràng buộc này **mâu thuẫn
không gỡ được**. Phân tích cơ chế đúng, kết luận sai — vì tôi gộp hai giai đoạn làm một.
Người dùng tách chúng **theo thời gian**: chồng lấn ở Stage 1, chuyên biệt ở Stage 2.

## 1. Kiến trúc hai giai đoạn

```
STAGE 1 — hai giáo viên, MỖI GIÁO VIÊN LÀM CẢ HAI NHIỆM VỤ
  ┌────────────┐                      ┌────────────┐
  │   ViT5     │ ──tóm tắt─┐  ┌──────►│  BARTpho   │
  │ (seq2seq)  │ ──từ khoá─┤  ├───────│ (seq2seq)  │
  └────────────┘           │  │       └────────────┘
        ▲                  ▼  ▼               ▲
        │            ┌───────────────┐        │
        └────────────│  HỌC CHÉO     │────────┘
                     │ chấm nhau +   │
                     │ nhãn giả đồng │
                     │ thuận         │
                     └───────────────┘
  Chọn trên VAL: giáo viên nào giỏi nhiệm vụ nào
  Đo trên TEST một lần: kịch bản A (chưa học chéo) vs B (đã học chéo)

STAGE 2 — MỖI GIÁO VIÊN CHỈ CÒN MỘT NHIỆM VỤ
  ViT5*      ──đặc trưng encoder──►┐
                                   ├──► TransMTL (student)
  BARTpho*   ──đặc trưng encoder──►┘
  (* bản đã học chéo, mỗi bản dùng cho đúng nhiệm vụ nó thắng ở Stage 1)
```

## 2. Vì sao XLM-R bị loại — lý do cấu trúc, không phải lý do yếu

| | tóm tắt | từ khoá |
|---|---|---|
| ViT5 (encoder-decoder) | sinh ✓ | sinh ✓ |
| BARTpho (encoder-decoder) | sinh ✓ | sinh ✓ |
| **XLM-R (encoder-only)** | **không thể** ✗ | gán nhãn ✓ |

Stage 1 đòi mỗi giáo viên cho **cả hai** đầu ra. XLM-R không có bộ giải mã nên không sinh
được bản tóm tắt — nó không đủ tư cách, bất kể Key-F1 bao nhiêu. Đây là lý do dứt khoát
hơn kết quả trượt cổng G1 ở `TN-03`.

Cặp thay thế phải là **hai seq2seq khác họ** (giữ nguyên "mỗi giáo viên một nhiệm vụ" ở
Stage 2, và bảo đảm hai nguồn quy nạp khác nhau): **ViT5** + **BARTpho-syllable**.

**Rò rỉ dữ liệu:** cả hai đều tiền huấn luyện trên tin tức tiếng Việt, nên bài trong test
có thể nằm trong dữ liệu tiền huấn luyện. `A1` §8 cấm checkpoint đã **fine-tune trên nhiệm
vụ** với corpus chứa test (`vit5-*-vietnews-summarization`) — ta dùng bản **gốc**. Chồng lấn
mức tiền huấn luyện là không tránh được và phải nêu trong bài báo.

## 3. Học chéo — định nghĩa chính xác

Ba cơ chế, chạy theo thứ tự này:

**3.1 Chấm chéo.** Với mỗi bài, giáo viên A sinh đầu ra `y_A`; giáo viên B tính
`log P_B(y_A | x)` chuẩn hoá theo độ dài, và ngược lại. Cả hai đều là seq2seq nên
**phép chấm này đối xứng cho cả hai nhiệm vụ** — đúng điều `B6` v1 không làm được.

**3.2 Nhãn giả đồng thuận.** Với nhiệm vụ từ khoá: cụm nào **cả hai** giáo viên cùng sinh
ra, và cả hai cùng cho điểm cao, mà **không** có trong nhãn vàng → ứng viên nhãn giả.
Đây là hướng đánh vào 42,5% nhãn vàng thiếu mà `TN-00c` đo được.

**3.3 Đồng huấn luyện.** Fine-tune tiếp mỗi giáo viên trên tập nhãn vàng **cộng** nhãn giả
đồng thuận. Mỗi giáo viên học từ chỗ mạnh của bên kia.

**Điều kiện dừng ghi trước:** nếu sau vòng học chéo, `val` của **bất kỳ** nhiệm vụ nào tụt
quá ngưỡng nhiễu của chính nhiệm vụ đó (`QD-012`: R-L 0,0059 · Key-F1 0,0085), dừng và
báo cáo kết quả âm tính. Không lặp thêm vòng để "tìm cấu hình chạy được".

## 4. ⚠ Kỷ luật tập test — một chỗ phải sửa trong mô tả của người dùng

Người dùng viết: *"kịch bản 2 là sau khi cho 2 model teacher học chéo lẫn nhau xong thì
đánh giá so sánh lại trên tập test ..., chọn ra model tốt nhất cho từng task vụ."*

**Việc CHỌN không được làm trên test.** Chọn giáo viên nào cho nhiệm vụ nào là một quyết
định model selection; làm trên test là tinh chỉnh trên test, đúng điều `A1` §8 cấm, và
`C2` đã ở mức 4/3 dòng cảnh báo.

Cách giữ nguyên ý định mà không phá kỷ luật:

| Bước | Tập | Vai trò |
|---|---|---|
| Chọn epoch tốt nhất mỗi nhiệm vụ mỗi giáo viên | `val` | chọn |
| Chọn giáo viên nào thắng nhiệm vụ nào | `val` | chọn |
| Kịch bản A (chưa học chéo) vs B (đã học chéo) | `test` | **báo cáo, đo ĐÚNG MỘT LẦN** |

Người dùng vẫn thấy đúng bảng so sánh mong muốn trên test; chỉ khác là test không tham gia
vào việc chọn. Ghi thêm 1 dòng vào `C2`.

## 5. Cổng G1 đổi hình

Cũ: 2 con số (ViT5 vs student ở tóm tắt; XLM-R vs student ở từ khoá).
Mới: **4 con số** — {ViT5, BARTpho} × {tóm tắt, từ khoá}, mỗi ô so với student.

Điều kiện qua cổng: **mỗi nhiệm vụ có ÍT NHẤT MỘT giáo viên vượt student.**
Lưu ý trung thực: lấy max của hai giáo viên khiến cổng **dễ qua hơn** cổng cũ. Phải nêu
trong bài báo, không được lặng lẽ hưởng lợi.

## 6. Đánh giá công bằng giữa hai nhiệm vụ — bốn thay đổi

Vấn đề: hai nhánh đang được chấm bằng hai quy ước khác nhau nên không đặt cạnh nhau mà
đọc được.

| # | Vấn đề | Sửa |
|---|---|---|
| 1 | ROUGE **macro**, Key-F1 **micro** | Thêm `macro_F1` cho từ khoá. **Không** lặng lẽ đổi chỉ số chính — đổi `B4` §1.2 cần người dùng duyệt |
| 2 | Key-F1 phụ thuộc **trần kiến trúc** (BIOES 57,5% · sinh 100%) | Thêm nhóm **CÓ SẴN** — phép so đã cân trần, dùng khi đối chiếu bộ sinh với bộ gán nhãn |
| 3 | Tóm tắt có chỉ số chống chép (n-gram mới), từ khoá **không có** | Thêm nhóm **VẮNG**. Mô hình từ khoá chỉ xuất cụm có sẵn đang làm đúng việc lead-3 làm với tóm tắt |
| 4 | Hai nhiệm vụ có ngưỡng nhiễu khác nhau, và ngưỡng `QD-012` đang bị dùng sai chỗ | Xem §6.5 — **sửa theo điều kiện duyệt của người dùng 2026-08-22** |

Điểm 3 là phép đối ứng đáng chú ý:
**n-gram mới : tóm tắt :: F1 nhóm VẮNG : từ khoá.** Cả hai đo cùng một câu hỏi — mô hình
có làm gì hơn việc chép không.

**Đã cài đặt** trong `transmtl/evaluation.py`: `evaluate_keyphrase_full()` và
`in_bang_tu_khoa()`. Đã kiểm bằng ví dụ tay.

### 6.5 Dùng công cụ nào cho phép so nào — sửa theo điều kiện duyệt

Bản đầu của §6.4 viết: *"mỗi quyết định chọn dùng ngưỡng của chính nhiệm vụ đó"*, tức lấy
`QD-012` (R-L 0,0059 · Key-F1 0,0085) ra phân xử **teacher nào thắng nhiệm vụ nào**. Sai
theo hai tầng, người dùng phát hiện ngày 2026-08-22:

1. `0,0059`/`0,0085` là độ lệch chuẩn giữa 3 seed của **student TransMTL**. Hai teacher là
   kiến trúc khác hẳn, không có lý do gì phương sai của chúng bằng phương sai của student.
2. Đó là độ lệch **điểm số của MỘT hệ**, không phải độ lệch của **HIỆU giữa hai hệ**.
   Với 3 seed mỗi bên, `SE(hiệu) = s·√(2/3)` = 0,0048 (R-L) · 0,0070 (Key-F1); một tiêu chí
   ~95% cần khoảng **2·SE** = 0,0096 · 0,0140. Ngưỡng đang dùng **dễ dãi hơn** một phép thử
   ý nghĩa thật, chứ không nghiêm ngặt hơn. Bản thân ±1 SD chỉ là khoảng ~68%.

**Bảng công cụ đúng:**

| Phép so | Công cụ | Vì sao |
|---|---|---|
| Teacher A vs teacher B (bước chọn Stage 1) | **paired bootstrap 10.000 lần trên `val`** | cùng tập, cùng bài, so từng cặp — không cần giả định gì về phương sai giữa seed |
| Teacher vs student (cổng G1) | ngưỡng seed `QD-012`, **là mốc THÔ** | chỉ có 1 lần chạy mỗi teacher; ngưỡng seed là thứ duy nhất có sẵn |
| Cấu hình FKD vs baseline (TN-04 trở đi) | ngưỡng seed **và** paired bootstrap, cả hai | `B4` §1.4 + `YC-08`/`YC-09` |

**Bắt buộc khi báo cáo ngưỡng seed:** kèm khoảng tin cậy của chính nó. Với n=3, KTC 95% của
σ thật là **R-L [0,0031 – 0,0372]** và **Key-F1 [0,0044 – 0,0536]** — rộng gấp 12 lần. Nêu
`0,0059` như một hằng số mà không nêu khoảng này là trình bày sai độ chắc chắn.

Hai công cụ trả lời hai câu khác nhau và không thay thế nhau:
- ngưỡng seed: *huấn luyện lại thì còn ra số này không?*
- paired bootstrap: *đổi mẫu test thì còn ra số này không?*

Cài đặt sẵn có: `scripts/bootstrap_compare.py`. Cần bổ sung chế độ so hai teacher trên `val`.

### 6.6 Mốc baseline — chốt 2026-08-22

**Mốc duy nhất là `TransMTL_v2` (số công bố của người dùng):**

| | tham số | ROUGE-L | Key-F1 | P | R |
|---|---|---|---|---|---|
| **TransMTL_v2** | 36,0M | **0,3108** | **0,4331** | 0,5932 | 0,3410 |

Bản tái lập `TN-02` 3 seed cho Key-F1 `0,4378` — lệch `+0,0047`, **nằm trong dải nhiễu
0,0085**, nên hai con số nhất quán. Dùng số công bố làm mốc; số tái lập chỉ để ước lượng
nhiễu.

**`OntoKG-TransMTL` nằm ngoài phạm vi** (người dùng chốt 2026-08-22): đó là công trình độc
lập, không dùng để so sánh trong bài này. Không mở lại.

`TransMTL_v1` cũng không dùng làm mốc — student của FKD là kiến trúc v2 (36,0M ≈ 35,83M đo
được).

## 7. Nhánh từ khoá của student có phải đổi không?

**Cho tính công bằng: KHÔNG.** Điểm 6.2 giải quyết bằng chỉ số, không cần đổi kiến trúc.
So `present-F1` của bộ sinh với `micro-F1` của bộ gán nhãn là phép so đã cân trần.

**Cho việc ăn thêm trần: CHƯA ĐỦ CĂN CỨ.** `TN-00c` cho `B1 = 14,4%` — vùng xám của luật
ghi trước. Ba điều phải cân:

| | |
|---|---|
| Được | trần Recall 57,5% → 71,9% |
| Mất | `RESCUE` hỏng — nếu nhánh từ khoá dùng chung bộ giải mã với tóm tắt thì khôi phục nó sẽ phá nhánh tóm tắt, mà `HC-006` cho thấy nó phải cứu 2–12 lần mỗi lần chạy |
| Chi phí | **huấn luyện lại toàn bộ baseline 3 seed ≈ 21 giờ GPU** (TN-02: 6,5–8,5 h/seed) |

**Luật quyết định, ghi trước, dựa trên `TN-03c` đang chạy:**

| Kết quả BARTpho trên `val` | Kết luận về kiến trúc student |
|---|---|
| `present-F1 > 0,3566` | Sinh giỏi hơn gán nhãn **ngay cả khi cân trần** → căn cứ mạnh để đổi, chấp nhận 21 giờ |
| chỉ `micro-F1` cao, `present-F1 ≤ 0,3566` | Cái thắng là **trần**, không phải năng lực → đổi hay không là đánh đổi thuần, cần người dùng quyết |
| cả hai đều thấp | Sinh không mua được gì → student **GIỮ BIOES**, câu hỏi đóng lại |

## 8. Việc phải làm, theo thứ tự

| # | Việc | Chi phí | Phụ thuộc |
|---|---|---|---|
| 1 | `TN-03c` BARTpho sinh từ khoá | ~3 h | đang chạy |
| 2 | ViT5 sinh từ khoá (nhiệm vụ phụ) | ~3 h | — |
| 3 | BARTpho tóm tắt (nhiệm vụ phụ) | ~3 h | — |
| 4 | Kịch bản A trên `test`, đo một lần | ~1 h | 1–3 |
| 5 | Học chéo (§3) | ~6 h | 4 |
| 6 | Kịch bản B trên `test`, đo một lần | ~1 h | 5 |
| 7 | Quyết kiến trúc student (§7) | — | 1 |
| 8 | *(nếu đổi)* huấn luyện lại baseline 3 seed | ~21 h | 7 |
| 9 | Stage 2: trích đặc trưng + chưng cất | ~8 h | 6, 8 |

Mục 2 và 3 chưa có script — phải viết. Mục 1 đã có `scripts/train_teacher_key_gen.py`.

## 9. Cần người dùng quyết trước khi chạy tiếp

1. ~~Duyệt `B6` v2 này~~ — **XONG 2026-08-22**, duyệt kèm điều kiện sửa §6.4 → đã sửa ở §6.5.
2. ~~Xác nhận cách xử lý test ở §4~~ — **XONG 2026-08-22** → `QD-016`.
3. §6.1: có đổi chỉ số chính của từ khoá từ micro sang macro không (sửa `B4` §1.2)? Người
   viết khuyến nghị **giữ micro làm chính** và báo cáo macro kèm theo, để không phá tính so
   sánh với `0,4397` và với hai công trình trước.
