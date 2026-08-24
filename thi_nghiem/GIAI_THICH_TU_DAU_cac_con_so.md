# Giải thích từ đầu — mọi con số, lấy từ đâu, bằng cách nào, để làm gì

**Ngày:** 2026-08-24 · Viết theo yêu cầu: *"nói rõ những con số đó được lấy từ đâu ra, lấy
ra thế nào và lấy ra để làm gì"*. Không có số nào trong tài liệu này là suy đoán; mỗi số đều
kèm lệnh/log sinh ra nó.

---

## 0. Kết luận quan trọng nhất, đặt lên đầu

**Con số `0,4331` (Key-F1 của TransMTL_v2) và con số `0,3841` (Key-F1 của ViT5) KHÔNG so
sánh được với nhau.** Chúng được chấm trên hai tập nhãn vàng khác nhau về quy mô **11 lần**.

| | nhãn vàng đem ra chấm | nguồn |
|---|---|---|
| Học sinh (TransMTL_v2) | **2 463** cụm | nhãn BIOES giải mã ngược |
| Giáo viên (ViT5) | **27 174** cụm | `cleaned_keywords` trong `test.csv` |

Học sinh được chấm trên **9,1%** số nhãn vàng thật. Chấm lại học sinh trên **toàn bộ** nhãn
vàng như giáo viên: **`0,0572`**, không phải `0,4297`.

Mọi kết luận trước đây của tôi về "giáo viên thua học sinh ở nhiệm vụ từ khoá" đều dựa trên
phép so này. **Nó sai.** Chi tiết ở mục 4.

---

## 1. Mục tiêu đang theo đuổi

Huấn luyện mô hình học sinh nhỏ (TransMTL, ~36M tham số, không phụ thuộc PLM lúc suy luận)
làm **hai việc cùng lúc** trên báo tiếng Việt:
- **Tóm tắt** — sinh ra đoạn tóm tắt.
- **Trích từ khoá** — đưa ra danh sách cụm từ khoá.

Ý tưởng: dùng hai mô hình lớn (giáo viên) đã tinh chỉnh, **chưng cất đặc trưng** từ chúng
sang học sinh, để học sinh giỏi hơn mà vẫn nhỏ.

---

## 2. Dữ liệu — chia thế nào, mỗi tập dùng làm gì

Nguồn: `/home/hoangtrung/hdtrungoi/TransMTL_OntoKG/data_split/` (chia sẵn từ trước, `A1 §8`
cấm đổi cách chia).

| tập | số bài | số cụm từ khoá vàng | dùng để |
|---|---|---|---|
| `train.csv` | 19 513 | 81 935 | huấn luyện |
| `val.csv` | 6 504 | 27 478 | **chọn mô hình** — mọi so sánh trong quá trình làm |
| `test.csv` | 6 504 | 27 274 | **chỉ báo cáo cuối**; mỗi lần chạm phải ghi `C2` |

Lệnh sinh bảng này: đếm bằng `parse_keywords_field` trên cột `cleaned_keywords`.

### Phép chia "build / self-learning" nằm ở đâu

Nó **chia riêng `train`** thành hai nửa (9 637 và 9 876 bài), **không đụng** `val` và `test`.
Mục đích duy nhất: sinh nhãn giả mà mô hình sinh nhãn **chưa từng thấy** bài được gán nhãn.
Giáo viên cuối cùng vẫn huấn luyện trên **toàn bộ** `train`. Vì vậy **không** được huấn luyện
lại học sinh trên nửa dữ liệu — làm thế là trói tay học sinh, không phải làm cho công bằng.

---

## 3. "CÓ SẴN" và "VẮNG" nghĩa là gì

Nhãn vàng của bộ dữ liệu là danh sách cụm do **người biên tập** gán, ví dụ bài về thuế của
Mỹ có nhãn: `donald trump, mỹ, kinh tế mỹ, mexico, trung quốc, canada, tin nóng`.

- **CÓ SẴN** = cụm xuất hiện **nguyên văn, liền mạch** trong bài. `donald trump` có mặt trong
  bài → CÓ SẴN.
- **VẮNG** = cụm **không** xuất hiện nguyên văn. `tin nóng` là **thẻ chuyên mục** của toà
  soạn, không ai viết chữ đó trong bài → VẮNG. `kinh tế mỹ` có thể vắng nếu bài chỉ viết
  *"kinh tế của Mỹ"*.

**Đo trên `val`, bằng chính hàm `_cum_co_trong_bai` của dự án:**

```
val: 6 504 bài, 27 478 cụm vàng
  CÓ SẴN : 15 631 = 56,9%
  VẮNG   : 11 847 = 43,1%
  bài không có cụm CÓ SẴN nào: 596 = 9,2%
```

*(Lần đầu tôi tự viết lại phép kiểm và ra `24,6%` — sai, vì tôi so cụm đã hạ chữ thường với
bài **chưa** hạ chữ thường. `normalize_text` không hạ chữ thường, `normalize_phrase` có. Bài
học: gọi hàm có sẵn của dự án, đừng viết lại.)*

### Vì sao chia CÓ SẴN / VẮNG lại quan trọng

Vì **hai kiến trúc có không gian đầu ra khác nhau**:

| | học sinh (TransMTL) | giáo viên (ViT5/BARTpho) |
|---|---|---|
| cách làm | **gán thẻ BIOES** trên chính các từ của bài | **sinh** chuỗi ký tự tự do |
| code | `final_key_proj` → `CRF.decode` trên `inp` (`model.py:305,395,411`) | decoder seq2seq |
| có thể phát ra cụm VẮNG không? | **KHÔNG — theo cấu trúc** | **CÓ** |

Học sinh gán nhãn cho **từng từ trong bài**, rồi ghép các từ được gán thành cụm. Nó **không
thể** phát ra `tin nóng` nếu chữ đó không có trong bài — không phải vì kém, mà vì cơ chế
không cho phép. Trần lý thuyết của nó là `56,9%`.

**Đây chính là câu bạn hỏi: "TransMTL gán thẻ BIOES mà teacher là sinh thì có hợp lý không".**
Trả lời: so **F1 tổng** giữa hai kiến trúc này là **không hợp lý**, và lý do sâu hơn tôi
tưởng — xem mục 4.

---

## 4. Lỗi đo lường: học sinh và giáo viên được chấm trên hai tập nhãn vàng khác nhau

### 4.1 Phát hiện thế nào

Mở file dự đoán đã lưu `results/preds_base_s42.pkl` (6 504 bản ghi, tập `test`, seed 42):

```
bản ghi có gold_kws khác rỗng: 1 797 / 6 504  (27,6%)
```

Nhưng đo trên `val.csv` thì chỉ **9,2%** số bài không có cụm CÓ SẴN nào. Vậy `72,4%` bài bị
coi là **không có nhãn vàng nào** là điều không giải thích được bằng chuyện vắng mặt.

### 4.2 Nguyên nhân — đọc theo mã nguồn

Nhãn vàng của học sinh **không** lấy thẳng từ `cleaned_keywords`. Nó đi qua đường vòng:

```
cleaned_keywords  →  nhãn BIOES  →  (huấn luyện / đánh giá)  →  giải mã ngược ra cụm
                     data.py:203          tester.py:248            tester.py:276
```

`_keywords_to_bioes_subword` (`data.py:203`) **bỏ** một cụm khi:
- không dò được vị trí trong bài (`if not spans: keyword_spans.append(""); continue`);
- vị trí nằm ngoài 512 sub-word (`if t0 >= n: ... continue`);
- một dãy nhãn BIOES chỉ mã hoá được các cụm **không chồng nhau** — cụm chồng nhau mất.

Và ở `tester.py:317`, chỉ số được tính trên **chính** danh sách đã mất mát đó:
`evaluate_keyphrase_lists(all_pred_kws, all_gold_kws)`, với `all_gold_kws` là cụm **giải mã
ngược từ nhãn BIOES**, không phải nhãn vàng gốc.

### 4.3 Đo mức thiệt hại — và tái tạo đúng số đã công bố

Tính lại từ `preds_base_s42.pkl`, tập `test`:

```
nhãn vàng THẬT trong test.csv        : 27 174
nhãn vàng học sinh ĐƯỢC CHẤM         :  2 463   (9,1%)
số cụm học sinh dự đoán              :  1 335
khớp                                 :    816

  P = 816/1335 = 0,6112
  R = 816/2463 = 0,3313
  F1                    = 0,4297     ← TRÙNG KHÍT số trong log
```

Tái tạo đúng `0,4297` (log: `Keyphrase F1: 0.4297 (P: 0.6112, R: 0.3313)`) xác nhận đây đúng
là đường tính của chỉ số, không phải một nhánh nào khác.

**Chấm lại trên toàn bộ nhãn vàng thật, đúng như giáo viên được chấm:**

```
  P = 816/1335   = 0,6112
  R = 816/27174  = 0,0300
  F1             = 0,0572
```

### 4.4 Hệ quả

| | chấm trên nhãn BIOES giải mã (2 463 cụm) | chấm trên nhãn vàng thật (27 174 cụm) |
|---|---|---|
| Học sinh TransMTL_v2 | 0,4297 | **0,0572** |
| Giáo viên ViT5 | — | **0,3841** |

Trên **cùng một thước đo**, giáo viên **hơn học sinh `0,3269`**, chứ không phải kém `0,0490`
như tôi đã báo. Dấu của kết luận **đảo ngược hoàn toàn**.

Lưu ý: học sinh có `P = 0,6112` rất cao — trong số ít cụm nó dám phát ra thì phần lớn đúng.
Vấn đề nằm ở `R`: nó chỉ phát ra 1 335 cụm cho 6 504 bài (0,21 cụm/bài) trong khi mỗi bài
trung bình có 4,2 cụm vàng.

---

## 5. Những con số khác, kèm nguồn

| số | nghĩa | tập | lấy từ đâu |
|---|---|---|---|
| 0,3956 | ROUGE-L của BARTpho | `val` toàn 6 504 | `logs/tn04_beam_toanval.log`, beam 4 |
| 0,3841 | Key-F1 của ViT5 | `val` toàn 6 504 | cùng log, chấm trên **toàn bộ** nhãn vàng |
| 0,3059 | ROUGE-L học sinh, TB 3 seed | `val` | `logs/val_s4{2,3,4}.log` |
| 0,4397 | Key-F1 học sinh, TB 3 seed | `val` | cùng log — **nhưng theo thước đo BIOES, xem mục 4** |
| 0,3108 / 0,4331 | số công bố TransMTL_v2 | `test` | bảng kết quả của tác giả |
| 56,9% | tỷ lệ cụm CÓ SẴN | `val` | đo bằng `_cum_co_trong_bai` |
| 3 408 | số nhãn giả sinh ra | `train` | `data_pseudo/train_pseudo.csv` |
| 2,69× | ngoài mẫu / trong mẫu | `train` fold 1 | `logs/doichung_trong_mau.log` |
| +0,2354 / +0,0552 | độ giàu đặc trưng trên sàn ngẫu nhiên | `train`/`val` probe | `results/E4_probe_encoder.json` |

---

## 6. Việc phải làm tiếp, theo thứ tự

1. **Thống nhất thước đo từ khoá.** Mọi mô hình phải chấm trên **cùng** tập nhãn vàng —
   `cleaned_keywords` đầy đủ — và báo kèm phân tách CÓ SẴN / VẮNG. Đây là việc bắt buộc
   trước mọi so sánh khác.
2. **Chạy lại đánh giá học sinh** 3 seed trên `val` bằng thước đo thống nhất.
3. **Xem lại `_keywords_to_bioes_subword`** — mất 91% nhãn vàng là quá nhiều so với trần
   `56,9%`; phần chênh giữa `56,9%` và `9,1%` chưa có lời giải thích, cần truy.
4. Chỉ sau đó mới bàn tiếp `QD-019`, bước 3, và `TN-06`.

**Điểm 3 cũng ảnh hưởng tới huấn luyện, không chỉ đánh giá:** học sinh **học** từ chính bộ
nhãn BIOES đó, nên nó chỉ từng được dạy 9,1% số nhãn vàng. Đây có thể là giới hạn lớn nhất
của nhánh từ khoá, và nó nằm ở khâu chuẩn bị dữ liệu chứ không nằm ở kiến trúc.
