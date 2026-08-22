> **🟦 B — CLAUDE SOẠN → BẠN DUYỆT** · Trạng thái: `NHÁP` → `ĐÃ DUYỆT` · **Chỉ bạn mới được đổi sang ĐÃ DUYỆT**

# B4 — BASELINE VÀ CHỈ SỐ

Nguồn: `B1` (đã duyệt), `A4`, `QD-001` + đọc mã `transmtl/evaluation.py` ngày 2026-08-17.

---

## 1. Chỉ số chính — đúng một

$$\text{Combined} = \frac{\text{ROUGE-L} + \text{Key-F1}}{2}$$

kèm **hai sàn cứng** (`QD-001`): ROUGE-L ≥ 0,3113 **và** Key-F1 ≥ 0,5085. Cấu hình vi phạm
bất kỳ sàn nào bị loại bất kể Combined cao đến đâu.

### 1.1. Cách tổng hợp — hai nhánh dùng hai kiểu khác nhau

**Đây là chi tiết bắt buộc phải ghi trong bài báo**, vì hai kiểu tổng hợp cho hai con số
khác nhau và người đọc không đoán được nếu ta không nói.

| Thành phần | Kiểu tổng hợp | Công thức thực tế trong mã |
|---|---|---|
| **Key-F1** | **micro** (gộp toàn tập) | Cộng dồn `match`, `pred_count`, `true_count` trên **toàn bộ** 6.504 bài rồi mới tính P, R, F1 một lần |
| **ROUGE-L** | **macro** (trung bình theo bài) | Tính ROUGE-L cho từng bài rồi lấy trung bình cộng |

Hệ quả cần biết: Key-F1 micro cho bài nhiều từ khoá **trọng số lớn hơn** bài ít từ khoá;
ROUGE-L macro cho mọi bài **trọng số bằng nhau**. Combined vì vậy là trung bình của hai
đại lượng không cùng kiểu tổng hợp — hợp lệ, nhưng phải nói rõ.

**So khớp từ khoá:** khớp chính xác trên tập hợp (set) sau khi chuẩn hoá (thay `_` bằng
khoảng trắng, chuyển thường, gộp khoảng trắng). Từ khoá trùng trong cùng một bài chỉ tính
một lần.

### 1.2. Một bất nhất trong mã hiện có — **cần bạn chốt**

> ⚠️ **ĐÍNH CHÍNH (2026-08-17, Bước 4).** Mô tả bên dưới **SAI một phần** và được giữ
> nguyên theo quy tắc không xoá bản ghi. Khi lần theo đường gọi thật ở Bước 4 mới phát
> hiện `evaluate_summaries()` **không được gọi ở bất kỳ đâu** — đó là **mã chết**. Đường
> chấm điểm test thật là `tester.py:173`, vốn **đã dùng `use_stemmer=False`**.
>
> Hệ quả cần biết:
> 1. **Không có bất nhất nào trong đường chạy thật.** `validate()` và `run_test()` đều
>    dùng `False`.
> 2. Dòng "nhược điểm" của phương án A bên dưới (*"số ROUGE có thể lệch nhẹ so với con số
>    0,3113 đã công bố"*) là **sai**: số cũ vốn đã đo với `use_stemmer=False`.
> 3. Quyết định của bạn (**phương án A**) vẫn đúng và đã được thi hành: `evaluation.py`
>    trong `souce_code/` nay đặt `use_stemmer=False` cho nhất quán.
>
> Bài học rút ra ghi ở `BH-001`.

Đọc mã phát hiện hai chỗ chấm ROUGE dùng **hai cấu hình khác nhau**:

| Vị trí | Cấu hình | Dùng khi nào |
|---|---|---|
| `train.py` → `validate()` | `use_stemmer=False` | Chọn checkpoint mỗi epoch |
| `evaluation.py` → `evaluate_summaries()` | `use_stemmer=True` | ~~Chấm điểm test~~ → **mã chết, không ai gọi** |

`use_stemmer=True` bật Porter stemmer, một thuật toán cắt hậu tố **thiết kế cho tiếng
Anh**. Tiếng Việt không biến hình, nên với dữ liệu này nó chỉ có thể cắt nhầm (ví dụ cắt
đuôi "s", "ing", "ed" trên các từ latinh lọt vào văn bản), không bao giờ giúp.

| # | Phương án | Ưu | Nhược |
|---|---|---|---|
| **A** *(khuyến nghị)* | **Đặt `use_stemmer=False` ở cả hai chỗ** | Đúng về mặt ngôn ngữ học; validate và test cuối cùng nhất quán | Số ROUGE có thể lệch nhẹ so với con số 0,3113 đã công bố |
| B | Giữ `True` ở test để khớp số cũ | So sánh trực tiếp được với công trình trước | Cố ý giữ một cấu hình sai; reviewer biết tiếng Việt sẽ hỏi |
| C | Báo cáo cả hai | Đầy đủ | Bảng kết quả rối, không giải quyết được vấn đề chọn cái nào |

**Khuyến nghị: A.** Dù sao baseline cũng phải chạy lại trong dự án này (`QD-003` đã đổi
`LEN_OUT`), nên mốc so sánh sẽ là số tự đo chứ không phải số cũ — cái giá của A gần bằng 0.

### 1.3. Điểm yếu của chỉ số chính

| Điểm yếu | Ảnh hưởng | Giảm nhẹ bằng |
|---|---|---|
| Combined che giấu đánh đổi giữa hai nhánh | Cao | Hai sàn cứng `YC-02`, `YC-03`; luôn báo cáo kèm hai thành phần |
| Key-F1 khớp chính xác phạt oan biến thể hình thái và cách viết khác | Vừa | Báo cáo thêm khớp mềm làm **chỉ số phụ**; xem `GT-5` |
| ROUGE-L đo trùng lặp n-gram, không đo tính đúng ngữ nghĩa | Vừa | Hạn chế đã biết của lĩnh vực; ghi vào `D5` khi viết bài |
| Trần recall 60,3% chặn cứng Key-F1 | Cao | `HC-001`, phải nêu trong bài |

### 1.4. Ngưỡng chênh lệch có ý nghĩa

**ĐÃ XÁC ĐỊNH 2026-08-20 từ `TN-02`.** (Ô này vốn để `CHƯA BIẾT`; đây là việc điền số
đã hẹn trước, không phải sửa quyết định đã duyệt.)

| Chỉ số | Ngưỡng nhiễu (độ lệch chuẩn 3 seed) |
|---|---|
| **ROUGE-L** | **0,0059** |
| **Key-F1** | **0,0085** |
| Combined *(dẫn xuất)* | 0,0028 |
| ROUGE-2 | 0,0134 — **quá nhiễu, không dùng để phân xử** |

**Dùng ngưỡng nào:** `QD-006` đã bỏ Combined khỏi vai trò chỉ số quyết định, nên khi so
sánh phải dùng **0,0059 cho ROUGE-L** và **0,0085 cho Key-F1**. Combined nhỏ hơn cả hai
chỉ vì hai sai số triệt tiêu nhau; lấy 0,0028 ra phán xét ROUGE-L là sai.

Ngưỡng "5% tương đối" của `QD-002` quy ra 0,0186 trên Combined — gấp 6,6 lần nhiễu, nên
`QD-002` vẫn dùng được.

*Cảnh báo:* ước lượng độ lệch từ n = 3 rất nhiễu, và huấn luyện không tái lập từng bit
dù cố định seed, nên các số trên là **chặn trên** của nhiễu seed thuần tuý. Xem
`QD-012` và `thi_nghiem/TN-02_baseline_3seed.md`.

> **Bổ sung 2026-08-22 (`QD-017`) — không sửa quy tắc đã duyệt, chỉ giới hạn phạm vi.**
> Cảnh báo trên nay đã được định lượng: KTC 95% của σ thật là **R-L [0,0031 – 0,0372]** và
> **Key-F1 [0,0044 – 0,0536]**, rộng gấp 12 lần. Ngoài ra hai số này là độ lệch của **MỘT
> hệ**, không phải của **HIỆU giữa hai hệ**: với 3 seed mỗi bên, tiêu chí ~95% cho hiệu cần
> ~0,0096 (R-L) và ~0,0140 (Key-F1) — ngưỡng hiện tại **dễ dãi hơn**, không nghiêm ngặt hơn.
> Quy tắc ở mục này **vẫn giữ nguyên** cho phạm vi nó được lập ra (so cấu hình FKD với
> baseline, cùng kiến trúc student). Khi so **hai giáo viên với nhau** thì dùng paired
> bootstrap trên `val`, không dùng ngưỡng này. Xem `QD-017` và `HC-011`.

Quy tắc đã chốt trước:

> Chênh lệch Combined **nhỏ hơn độ lệch chuẩn giữa 3 seed của baseline** thì **không được
> gọi là cải thiện**, dù bảng có đẹp đến đâu.

Ngoài ra mọi so sánh chính phải kèm **paired bootstrap 10.000 lần** trên cùng tập test
(`YC-08`, `YC-09`), báo cáo Δ, khoảng tin cậy 95% và p.

## 2. Chỉ số phụ

| Chỉ số | Vì sao cần |
|---|---|
| ROUGE-1, ROUGE-2 | So được với bảng của công trình trước |
| Key-Precision, Key-Recall | Bản KG cải thiện chủ yếu nhờ Recall (+15,1 điểm); cần biết FKD có đi cùng cơ chế đó không |
| Key-F1 khớp mềm | Kiểm chứng `GT-5`, ước lượng trần thật |
| Số tham số lúc suy luận | `YC-04` |
| Thông lượng (bài/giây) | `YC-05` |
| Combined tách theo nhóm A/B | `GT-3b` — kiểm chứng cơ chế |
| **Tỷ lệ n-gram mới (novel-1/2/3-gram)** | **Thêm 2026-08-21 — xem mục 2.1** |

### 2.1. Tỷ lệ n-gram mới — bổ sung sau khi có TN-01 và TN-02

> **Ghi chú quy trình.** `B4` đã được duyệt ngày 2026-08-17. Mục 2.1 là **bổ sung một
> chỉ số phụ** theo quyết định của người dùng ngày 2026-08-21, không sửa và không xoá
> mục nào đã duyệt. Hai chỉ số chính (`QD-006`) **không đổi**: vẫn là ROUGE-L và Key-F1.

**Vì sao phải thêm.** TN-01 và TN-02 cho thấy ROUGE không tách được "hiểu" khỏi "chép"
trên corpus này:

| | ROUGE-2 | ROUGE-L |
|---|---|---|
| BL-0 lead-3 (chép ba câu đầu, không huấn luyện) | **0,2177** | 0,2988 |
| BL-1 TransMTL (3 seed, 100 epoch) | 0,1716 | 0,3056 |

Baseline **thua** baseline tầm thường ở ROUGE-2 và chỉ hơn 2,3% ở ROUGE-L. Ngoài ra độ
lệch giữa seed của ROUGE-2 là 0,0134 — lớn hơn khoảng cách giữa hai công trình trước
(0,1845 so với 0,1870). Một chỉ số vừa thưởng việc chép vừa nhiễu hơn thứ nó cần phân
biệt thì không dùng để phân xử được. Xem `HC-005`.

**Định nghĩa.** Với mỗi bài, tỷ lệ n-gram trong bản tóm tắt sinh ra **không** xuất hiện
trong văn bản nguồn. Tổng hợp **MACRO** (trung bình theo bài), đồng bộ với cách tính
ROUGE ở mục 1.1. Cài đặt: `transmtl/evaluation.py::evaluate_novel_ngrams`, báo cáo tự
động trong `tester.py`.

**Cách đọc — quan trọng, dễ dùng sai.** Chỉ số này **không phải càng cao càng tốt**.
Một mô hình sinh văn bản vô nghĩa đạt 1,00. Nó chỉ có nghĩa khi đọc **cùng** ROUGE:

| ROUGE | n-gram mới | Diễn giải |
|---|---|---|
| cao | thấp | Chép giỏi. Đây là chỗ lead-3 đứng — và có thể cả BL-1 |
| cao | cao | **Điều ta muốn**: diễn đạt lại mà vẫn bám nội dung |
| thấp | cao | Sinh lung tung |
| thấp | thấp | Chép sai chỗ |

**Mốc neo bắt buộc.** BL-0 lead-3 có n-gram mới **bằng 0 theo định nghĩa** (nó chép
nguyên văn). Mọi bảng báo cáo chỉ số này phải có dòng BL-0 để người đọc thấy điểm 0.

**Không dùng để phân xử.** Đây là chỉ số **phụ**, dùng để diễn giải, không dùng để tuyên
bố thắng thua. Luật phân xử vẫn là `QD-006` trên ROUGE-L và Key-F1. Lý do: ta chưa có
ngưỡng nhiễu cho nó, và nó không có hướng "tốt" đơn điệu.

**Vì sao KHÔNG chọn BERTScore.** Đã cân nhắc và loại, vì lý do cụ thể chứ không phải chi
phí: BERTScore tiếng Việt phải chạy trên một PLM tiếng Việt, mà lựa chọn tự nhiên nhất là
**PhoBERT — chính là giáo viên từ khoá của ta** (`QD-007`). Dùng PhoBERT làm thước đo cho
một mô hình vừa được chưng cất từ PhoBERT là **vòng luẩn quẩn**: mô hình học sinh được
kéo về không gian biểu diễn của PhoBERT, rồi lại được chấm điểm bằng chính không gian đó.
Chênh lệch đo được sẽ không tách khỏi hiệu ứng này, và một phản biện tinh ý sẽ chỉ ra
ngay. Tỷ lệ n-gram mới không có vấn đề đó: nó là phép đếm trên chuỗi ký tự, không dùng mô
hình nào.

*(Nếu về sau vẫn muốn có BERTScore, phải dùng một PLM **không** nằm trong tập giáo viên —
ví dụ `xlm-roberta` — và nói rõ lý do chọn. Chưa làm trong dự án này.)*

## 3. Baseline

Khung bắt buộc ≥ 2 baseline, trong đó **một baseline tầm thường**. Dự án này có 8.

| Mã | Baseline | Loại | Vai trò | Chi phí |
|---|---|---|---|---|
| **BL-0** | **Tầm thường**: tóm tắt = 3 câu đầu (lead-3); từ khoá = 4 cụm danh từ tần suất cao nhất (tách bằng underthesea) | bắt buộc theo khung | Cho biết **sàn**: bao nhiêu điểm là *miễn phí* từ cấu trúc bài báo. Tin tức viết theo hình tháp ngược nên lead-3 thường mạnh bất ngờ | ~30 phút |
| **BL-1** | TransMTL 36M không chưng cất, ×3 seed | đối chứng chính | Cô lập đóng góp của FKD; **thiết lập ngưỡng nhiễu** | 3 × 6–8h |
| **BL-2** | Chưng cất theo logit | phương pháp phổ biến | Kiểm chứng `GT-2` | 1 × 6–8h |
| **BL-3** | FKD một giáo viên (chỉ nhánh từ khoá) | ablation | Tách đóng góp của giáo viên thứ hai | 1 × 6–8h |
| **BL-4** | FKD một giáo viên (chỉ nhánh tóm tắt) | ablation | như trên | 1 × 6–8h |
| **BL-5** | FKD hai giáo viên, **không** hoà giải | ablation | Kiểm chứng `GT-3` — tách đóng góp mới nhất của bài | 1 × 6–8h |
| **BL-6** | **Đối chứng nhiễu**: đặc trưng giáo viên hoán vị giữa các bài | đối chứng âm | Kiểm chứng `GT-4`. **Khớp số tham số tuyệt đối** với cấu hình đầy đủ | 1 × 6–8h |
| **BL-7** | Chính giáo viên: PhoBERT-CRF và ViT5 fine-tuned | trần trên + baseline ngoài | `YC-12` go/no-go; đồng thời lấp chỗ "[Cần bổ sung sau]" của công trình trước | 2 lần fine-tune |

> **Về quy tắc khớp tham số của khung** ("khi bỏ một thành phần phải khớp lại số tham số"):
> BL-3 → BL-6 đều là **cùng một kiến trúc học sinh 36M**, chỉ khác hàm mất mát và nội dung
> mục tiêu giám sát. Các lớp chiếu dùng cho chưng cất bị bỏ sau huấn luyện nên không tính
> vào tham số suy luận. Riêng BL-5 so BL-8 (đầy đủ) **có lệch** phần tham số của khối hoà
> giải — phải ghi rõ con số lệch trong bảng ablation, không được lờ đi.

## 4. So sánh với công trình trước — quy tắc trình bày

Số của TransMTL (R-L 0,3108 / Key-F1 0,4331) và OntoKG-TransMTL (0,3113 / 0,5085) là số
của **công trình khác**, đo với `LEN_OUT=128` và có thể với `use_stemmer=True`.

> **Quy tắc bắt buộc:** trong mọi bảng, số của công trình trước phải nằm ở **khối riêng có
> ghi chú rõ**, không được đặt chung hàng với số ta tự đo như thể cùng một điều kiện đo.
> Mốc chính thức của dự án này là `TN-02` (baseline chạy lại với `LEN_OUT=96`).

---

## ☑ DUYỆT

- [x] Tôi đã đọc toàn bộ file này
- [x] Tôi đã chọn phương án ở mục 1.2 (`use_stemmer`): phương án A
- [x] Tôi đổi ý rồi, Combined sẽ không là chỉ số chính duy nhất và hai sàn cứng. Combine chỉ được tính ra sau khi 2 chỉ số chính là Rouge-L và F1 đã có.
- [x] **ĐÃ DUYỆT**

Người duyệt: ______ · Ngày: ______
