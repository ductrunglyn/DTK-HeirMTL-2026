> **🟨 D — TRÍ NHỚ** · Claude ghi, bạn xác nhận · **KHÔNG ĐƯỢC XOÁ** · Chỉ thêm mới, không sửa mục cũ

# D2 — BÀI HỌC KINH NGHIỆM

Chỉ ghi khi câu trả lời cho *"lần sau tôi có làm khác không?"* là **có**.

---

## BH-XXX — <viết dưới dạng bài học, không phải sự cố>

| Mục | Nội dung |
|---|---|
| Ngày | |
| Bắt nguồn từ | `LOI-xx` / `TN-xx` / `QD-xx` |

**Chuyện đã xảy ra** — 2–3 câu, không đổ lỗi

**Điều chúng tôi đã tin** — viết đúng như lúc đó thật sự nghĩ, không phải nhìn lại

**Điều thật sự đúng**

**Cái giá phải trả** — thời gian, compute, kết quả bị huỷ, tiến độ chậm
*(bài học không ghi giá thì sẽ bị bỏ qua)*

**Từ nay làm khác thế nào** — cụ thể và kiểm tra được

> ✗ "Cẩn thận hơn với dữ liệu" — không dùng được
> ✓ "Luôn assert train và test không giao nhau ngay trong dataloader" — dùng được

**Đã đưa vào đâu để không quên**
- [ ] Thêm test / assert tự động
- [ ] Thêm vào mục kiểm tra trước khi chạy thí nghiệm
- [ ] Ghi vào `B3` hoặc `B4`
- [ ] Không đưa vào đâu được — vì sao: ___

> Bài học không được gắn vào một cơ chế nào sẽ được học lại lần nữa. Ô cuối là chỗ
> trung thực: nếu không tự động hoá được thì nói thẳng.

**Áp dụng được cho dự án khác không?** có / không

---

## BH-001 — Phải lần theo đường gọi thật trước khi kết luận một hàm là "đường sinh ra số của bài báo"

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Bắt nguồn từ | `B4` mục 1.2 (soạn ở Bước 2, phát hiện sai ở Bước 4) |

**Chuyện đã xảy ra** — Khi soạn `B4`, Claude đọc `transmtl/evaluation.py` thấy
`evaluate_summaries()` dùng `use_stemmer=True` và `train.py` dùng `use_stemmer=False`, rồi
kết luận có "bất nhất giữa validate và test", trong đó bản `True` là "đường chấm điểm test —
số đưa vào bài báo". Sang Bước 4, khi lần theo đường gọi thật thì phát hiện
`evaluate_summaries()` **không được gọi ở bất kỳ đâu** — đó là mã chết. Đường chấm điểm
test thật là `tester.py:173`, vốn đã dùng `use_stemmer=False`.

**Điều chúng tôi đã tin** — Rằng một hàm tên `evaluate_summaries` nằm trong
`evaluation.py` thì đương nhiên là hàm được dùng để đánh giá.

**Điều thật sự đúng** — Tên hàm và vị trí file không nói lên nó có được gọi hay không.
`tester.py` tự dựng scorer riêng; `evaluation.py` chỉ còn được dùng cho phần keyphrase
(`evaluate_keyphrase_lists`).

**Cái giá phải trả** — Nhỏ, vì bắt được ngay ở bước sau: một mục sai trong `B4` đã duyệt,
và một dòng "nhược điểm" sai trong bảng phương án (nói rằng chọn `use_stemmer=False` sẽ
làm số lệch so với con số 0,3113 đã công bố — thực tế số cũ vốn đã đo với `False`, nên
không có độ lệch nào từ nguyên nhân này). Quyết định cuối (`use_stemmer=False`) may mắn
vẫn đúng.

**Từ nay làm khác thế nào** — Trước khi khẳng định một hàm là đường sinh ra số liệu, chạy
`grep -rn "<tên hàm>" --include=*.py .` để xác nhận nó có người gọi. Nếu không có, gọi
đúng tên: **mã chết**, và không dùng nó làm căn cứ cho bất kỳ quyết định nào.

**Đã đưa vào đâu để không quên** — `B4` mục 1.2 đã được đính chính kèm ghi chú trỏ về bài
học này; quy tắc grep đưa vào `README.md` của `souce_code/`.

---

## BH-002 — Baseline tầm thường phải chạy TRƯỚC khi chốt ngưỡng mục tiêu, không phải sau

**Ngày** 2026-08-18 · **Nguồn** TN-01 · **Liên quan** HC-005, QD-002, `A4` mục ngưỡng

**Chuyện gì xảy ra** — `A4` chốt ngưỡng "ROUGE-L ≥ 0,3113" từ Bước 1, lấy mốc là công
trình OntoKG-TransMTL trước đó. TN-01 chạy ở Bước 4 cho thấy lead-3 — ba câu đầu bài,
không huấn luyện gì — đạt **R-L 0,2988** với cùng ngân sách 96 từ của học sinh. Ngưỡng
mục tiêu hoá ra chỉ cao hơn baseline tầm thường **4,2%**.

**Điều chúng tôi đã tin** — Rằng ngưỡng đặt theo công trình trước là ngưỡng đủ tham vọng,
vì nó là số đã công bố của một mô hình có đồ thị tri thức.

**Điều thật sự đúng** — Một ngưỡng chỉ có nghĩa khi biết khoảng cách từ nó tới sàn. So với
công trình trước thì 0,3113 là mốc hợp lý; so với sàn thì gần như cả hai công trình đều
nằm sát chỗ lead-3 đã đứng sẵn. Với ROUGE-2 thì lead-3 còn **vượt** cả hai (0,2177 so với
0,1845 và 0,1870).

**Cái giá phải trả** — Chưa mất gì về mã nguồn hay giờ GPU, vì bắt được trước khi chạy
TN-02. Cái giá thật nằm ở chỗ khác: nếu phát hiện muộn sau khi đã có kết quả đầy đủ, cả
phần đóng góp về tóm tắt của bài báo sẽ bị phản biện đánh sập bằng một dòng "các anh không
so với lead-3".

**Từ nay làm khác thế nào** — Baseline tầm thường chạy ở Bước 2 cùng lúc với việc chốt
ngưỡng, không xếp vào TN-01 của Bước 4. Ngưỡng phải viết dạng **khoảng cách tới sàn**
("cao hơn lead-3 ít nhất X%"), không phải số tuyệt đối.

**Đã đưa vào đâu để không quên** — HC-005 ghi hạn chế; mọi bảng kết quả trong `E` phải có
dòng BL-0 nằm ngay dưới dòng tiêu đề, không đẩy xuống phụ lục.

---

## BH-003 — Không tuyên bố "tái lập được" từ một seed

**Ngày** 2026-08-20 · **Nguồn** TN-02 · **Liên quan** `HC-006`, `QD-012`

**Chuyện gì xảy ra** — Seed 42 xong trước, tôi báo ngay rằng mô hình "tái lập số công bố
trong 0,0034 ở cả bốn chỉ số" và rút ra hai kết luận mạnh từ đó (`QD-003` trung tính; gỡ
122 chỗ OntoKG không hỏng gì). Khi đủ ba seed thì seed 42 hoá ra là seed **tốt nhất**
trong ba. Trung bình thật lệch nhiều hơn: R-1 −0,0026 · R-2 −0,0129 · R-L −0,0052 ·
Key-F1 +0,0047.

**Điều chúng tôi đã tin** — Rằng một seed khớp sát số công bố là bằng chứng đủ để nói
"tái lập được".

**Điều thật sự đúng** — Một seed cho một điểm trong phân bố. Với `HC-006` (nhánh CRF sập
không đều giữa seed), phân bố này còn rộng hơn bình thường. Con số 0,0034 không sai,
nhưng nó là con số của seed may nhất, không phải con số đại diện.

**Cái giá phải trả** — Nhỏ: kết luận cuối vẫn đúng (cả bốn chỉ số trung bình đều nằm
trong ±0,02 đã hẹn), nên không có quyết định nào phải đảo. Cái giá thật là đã nói với
người dùng một con số lạc quan hơn thực tế và để nó đứng suốt một ngày.

**Từ nay làm khác thế nào** — Khi thí nghiệm có nhiều seed, số của seed lẻ chỉ được báo
kèm chữ "một seed, chưa phải số đại diện". Không rút kết luận về việc tái lập, về tính
trung tính của một quyết định thiết kế, hay về việc mã có hỏng hay không, cho tới khi đủ
số seed đã lên kế hoạch.

**Đã đưa vào đâu để không quên** — Ghi trong `thi_nghiem/TN-02_baseline_3seed.md` mục
"Quan sát ngoài dự kiến" điểm 1.

---
