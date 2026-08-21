> **🟦 B — CLAUDE SOẠN → BẠN DUYỆT** · Trạng thái: `NHÁP` → `ĐÃ DUYỆT` · **Chỉ bạn mới được đổi sang ĐÃ DUYỆT**

# B6 — PHƯƠNG PHÁP ĐỀ XUẤT

**TransMTL-FKD — Chưng cất đặc trưng đa giáo viên có cổng đồng thuận**
*(Agreement-Gated Multi-Teacher Feature Distillation)*

Nguồn: `B1` `B2` `B4` (đã duyệt) · `E6` · bốn quyết định thiết kế chốt ngày 2026-08-17
(`QD-007` … `QD-010`).

---

## 1. Ý tưởng cốt lõi — ba câu

1. Hai mô hình tiền huấn luyện chuyên biệt cùng đọc một bài báo, và mỗi mô hình cho biết
   **vùng nào của bài là quan trọng theo góc nhìn của nó** — PhoBERT chỉ ra chỗ chứa từ
   khoá, ViT5 chỉ ra chỗ mà bộ sinh tóm tắt thật sự nhìn vào.
2. Ta tính **vùng mà cả hai cùng đồng ý là quan trọng**, rồi dùng chính vùng đó làm trọng
   số cho việc truyền biểu diễn ẩn của mỗi giáo viên xuống nhánh tương ứng của học sinh.
3. Sau huấn luyện, hai giáo viên và hai lớp chiếu bị bỏ đi; học sinh giữ nguyên 36M tham
   số và chạy một mình.

## 2. Toàn cảnh: lúc huấn luyện khác lúc suy luận

| | Lúc huấn luyện | Lúc suy luận |
|---|---|---|
| Học sinh TransMTL 36M | ✔ | ✔ |
| PhoBERT-base (giáo viên từ khoá) | ✔ *(đóng băng, đặc trưng đã cache)* | ✘ |
| ViT5-base (giáo viên tóm tắt) | ✔ *(đóng băng, đặc trưng đã cache)* | ✘ |
| Hai lớp chiếu `P_key`, `P_sum` | ✔ *(~0,46M tham số)* | ✘ **bỏ** |
| Bản đồ đồng thuận | ✔ *(tính sẵn, 0 tham số)* | ✘ |

> Đây là nội dung của `YC-04`: mô hình đem đi đo và đem đi triển khai **đúng bằng** mô
> hình baseline về số tham số. Toàn bộ chi phí của phương pháp nằm ở giai đoạn huấn luyện.

## 3. Các thành phần

### 3.1. Học sinh — giữ nguyên không sửa

`TransformerMTL` từ `transmtl/model.py`: embedding FastText 300 chiều → encoder 4 tầng →
MMoE 4 chuyên gia 2 cổng → hai nhánh (`enc_out_sum`, `enc_out_key`) → decoder
pointer-generator và đầu CRF BIOES. Không đổi một dòng kiến trúc nào (`B1` mục `KL-7`).

### 3.2. Giáo viên 1 — nhánh từ khoá (`QD-007`)

`vinai/phobert-base` + đầu CRF, fine-tune trên `train.csv`, tách từ bằng VnCoreNLP.

**Cửa sổ trượt hai cửa** để phủ đủ 512 token của học sinh: cửa 1 = token 0–255, cửa 2 =
token 224–511, vùng chồng lấn 32 token lấy trung bình cộng. Lý do có ở `QD-007`: chỉ dùng
256 token đầu thì giáo viên chỉ "thấy" 53,0% từ khoá vàng thay vì 60,3%.

**Trích ra hai thứ:**
- $\mathbf{E}^{\text{key}} \in \mathbb{R}^{M \times 768}$ — biểu diễn tầng ẩn cuối, gộp về mức từ
- $m_{\text{key}}(i) \in [0,1]$ — độ nổi bật của từ $i$, lấy $1 - P(\texttt{O} \mid i)$ từ phân phối nhãn BIOES của giáo viên

### 3.3. Giáo viên 2 — nhánh tóm tắt (`QD-007`)

`VietAI/vit5-base` **gốc** (không phải bản `vietnews-summarization` — lý do ở `QA-004` và
`TL-02`), tự fine-tune tóm tắt trên `train.csv`.

**Trích ra hai thứ**, cả hai đều trên **cùng chuỗi nguồn** với học sinh:
- $\mathbf{E}^{\text{sum}} \in \mathbb{R}^{M \times 768}$ — trạng thái ẩn của encoder, gộp về mức từ
- $m_{\text{sum}}(i) \in [0,1]$ — **độ nổi bật từ cross-attention của decoder**: chạy teacher-forcing trên tóm tắt vàng, cộng dồn khối lượng chú ý mà mọi bước giải mã đổ vào từ $i$, trung bình theo head, rồi chuẩn hoá

> **Vì sao lấy cross-attention chứ không chỉ lấy encoder.** Trạng thái encoder cho biết
> ViT5 *hiểu* từng vùng văn bản thế nào; cross-attention của decoder cho biết ViT5 *thật
> sự dùng* vùng nào khi viết ra bản tóm tắt. Câu hỏi gốc của nghiên cứu — "bản tóm tắt có
> bao hàm các thực thể từ khoá không" — chính là câu hỏi về việc **nhìn vào đâu**, nên
> cross-attention là đại lượng đúng để trả lời nó.

### 3.4. Lưới căn chỉnh mức từ (`QD-009`)

Ba bộ tokenizer khác nhau được quy về **một lưới từ chung** bằng offset ký tự:

```
văn bản gốc  ────────────────────────────────────────
                 ↓ get_word_spans()          (đã có trong preprocessing.py)
lưới từ w_1 … w_M   ←── mốc chung cho cả ba mô hình

học sinh  BPE 40k     ──(token_to_word_maps, đã có)──→  gộp trung bình → u_i, s_i
PhoBERT   BPE+VnCoreNLP ──(offset ký tự)────────────→  gộp trung bình → E^key_i
ViT5      SentencePiece ──(offset ký tự)────────────→  gộp trung bình → E^sum_i
```

`token_to_word_maps` và `token_offsets_list` **đã tồn tại sẵn** trong
`transmtl/data.py:84-112` — không phải xây mới, chỉ mở rộng cho hai giáo viên.

### 3.5. Bản đồ đồng thuận (`QD-008`) — đóng góp mới của bài

Với mỗi từ $i$ trên lưới chung:

$$A(i) = \frac{\min\big(m_{\text{key}}(i),\; m_{\text{sum}}(i)\big)}{\max_j \min\big(m_{\text{key}}(j),\; m_{\text{sum}}(j)\big) + \epsilon}$$

Phép `min` là chỗ hai giáo viên "kiểm tra chéo" nhau: một từ chỉ nhận trọng số cao khi
**cả hai** cùng cho là quan trọng. Từ mà PhoBERT cho là từ khoá nhưng ViT5 không hề nhìn
tới khi viết tóm tắt sẽ bị hạ trọng số, và ngược lại.

Trọng số dùng cho mất mát: $\omega_i = 1 + \lambda_A \cdot A(i)$.

> **Ba tính chất khiến lựa chọn này đáng giá về mặt khoa học:**
>
> 1. **Giải quyết `RR-04`.** "Đồng thuận" là một vật thể **tính được từ hai giáo viên đóng
>    băng**, không cần ai cập nhật ai. Bài báo mô tả đúng cơ chế thật, không phải ẩn dụ.
> 2. **Ablation khớp tham số tuyệt đối.** Bản đồ đồng thuận **không thêm một tham số nào**
>    ($\omega_i$ chỉ là trọng số vô hướng). Nên cấu hình `BL-5` (hai giáo viên, không hoà
>    giải, $\lambda_A = 0$) và cấu hình đầy đủ ($\lambda_A > 0$) có **số tham số giống hệt
>    nhau** — thoả điều kiện khắt khe nhất mà `Pipeline_template.md` Bước 6 đặt ra, và là
>    mục người phản biện kiểm tra đầu tiên. *(Ghi chú `B4` §3 về "lệch tham số giữa BL-5 và
>    cấu hình đầy đủ" nay không còn áp dụng — nhờ lựa chọn `QD-008`.)*
> 3. **`GT-3b` kiểm chứng được trực tiếp.** $A(i)$ là một bản đồ vẽ ra được, so sánh được
>    giữa nhóm bài mà tiền đề đúng và nhóm còn lại.

### 3.6. Hai lớp chiếu — bỏ sau huấn luyện

$P_{\text{key}}, P_{\text{sum}} : \mathbb{R}^{300} \to \mathbb{R}^{768}$, mỗi lớp ~0,23M
tham số. Chiếu **lên** không gian giáo viên theo kiểu TinyBERT, không nén giáo viên xuống
— nén xuống 300 chiều sẽ vứt bỏ chính thứ ta muốn truyền.

## 4. Hàm mất mát

Với $\mathbf{u}_i$ = biểu diễn mức từ của nhánh **từ khoá** (gộp từ `enc_out_key`) và
$\mathbf{s}_i$ = của nhánh **tóm tắt** (gộp từ `enc_out_sum`):

$$\mathcal{L}_{\text{kd}}^{\text{key}} = \frac{1}{\sum_i \omega_i}\sum_{i=1}^{M} \omega_i \Big(1 - \cos\big(P_{\text{key}}(\mathbf{u}_i),\; \mathbf{E}^{\text{key}}_i\big)\Big)$$

$$\mathcal{L}_{\text{kd}}^{\text{sum}} = \frac{1}{\sum_i \omega_i}\sum_{i=1}^{M} \omega_i \Big(1 - \cos\big(P_{\text{sum}}(\mathbf{s}_i),\; \mathbf{E}^{\text{sum}}_i\big)\Big)$$

**Tổng hợp vào vòng huấn luyện hiện có** (`QD-010` — gắn sau MMoE, mỗi nhánh một giáo viên):

$$\mathcal{L}_{\text{key}}' = \mathcal{L}_{\text{key}} + \beta \cdot \mathcal{L}_{\text{kd}}^{\text{key}}, \qquad \mathcal{L}_{\text{sum}}' = \mathcal{L}_{\text{sum}} + \beta \cdot \mathcal{L}_{\text{kd}}^{\text{sum}}$$

rồi hai mất mát này đi vào **đúng cơ chế PCGrad bất đối xứng đã có** ở
`transmtl/train.py:140-182`. Điểm quan trọng: gộp **trước** khi backward giữ nguyên cấu
trúc hai lần backward mỗi batch — không đội chi phí lên ba lần.

## 5. Ba cơ chế bảo vệ giữ nguyên từ mã hiện có

| Cơ chế | Vì sao vẫn cần | Nguồn |
|---|---|---|
| **RESCUE nhánh CRF** | Nhánh CRF vốn hay sụp về "toàn O"; thêm lực kéo chưng cất là thêm rủi ro | `RR-06`, `train.py:594-610` |
| **PCGrad bất đối xứng** | Bảo vệ nhánh tóm tắt khỏi gradient xung đột | `train.py:158-159` |
| **Warmup hệ số $\beta$** | $\beta$ tăng dần $0 \to \beta_{\max}$ trong 5 epoch đầu, để nhánh CRF ổn định trước khi chịu thêm lực | `RR-06`, mới thêm |

## 6. Cái gì bị bỏ sau huấn luyện — chứng minh `YC-04`

| Thành phần | Tham số | Số phận |
|---|---|---|
| PhoBERT-base | ~135M | Bỏ hoàn toàn |
| ViT5-base | ~270M | Bỏ hoàn toàn |
| `P_key`, `P_sum` | ~0,46M | Bỏ hoàn toàn |
| Bản đồ đồng thuận | 0 | Không tồn tại lúc suy luận |
| **TransMTL còn lại** | **~36M** | **Chính là mô hình công bố** |

Cách kiểm chứng ở Bước 4: nạp checkpoint cuối, đếm tham số, và chạy suy luận trong một
tiến trình **không import `transformers`** — nếu chạy được thì `YC-04` đạt.

## 7. Vì sao phương pháp này có thể hiệu quả

*(chép sang `E1` nhãn `METHOD` — `LL-06`, `LL-07`, `LL-08`)*

1. **Biểu diễn ẩn giàu hơn nhãn mềm.** Với nhánh từ khoá, logit của giáo viên chỉ là phân
   phối trên 5 nhãn BIOES; vector 768 chiều giữ được hình học của không gian ngữ nghĩa
   (`LL-03`).
2. **Phép `min` lọc nhiễu của từng giáo viên.** Mỗi giáo viên đều sai theo kiểu riêng.
   Phần giao nhau của hai góc nhìn độc lập có tỉ lệ tín hiệu trên nhiễu cao hơn từng góc
   nhìn riêng lẻ — học sinh 36M có dung lượng hạn chế nên rất cần được ưu tiên học phần
   đáng tin trước.
3. **Gắn sau MMoE tôn trọng thiết kế sẵn có.** MMoE vốn sinh ra để mỗi tác vụ định tuyến
   riêng; cấp cho mỗi nhánh một giáo viên chuyên biệt là kéo dài đúng logic đó, đồng thời
   tránh ngõ cụt của công trình trước (fusion chung làm ROUGE-1 tụt 0,53 → 0,46).

## 8. Vì sao phương pháp này có thể KHÔNG hiệu quả

*(ghi trước, để sau này đối chiếu thay vì bào chữa)*

1. **Tiền đề đồng thuận thưa.** Chỉ 43,3% từ khoá vàng có mặt trong tóm tắt vàng
   (`HC-002`). Nếu $m_{\text{key}}$ và $m_{\text{sum}}$ ít chồng lấn, phép `min` sẽ cho một
   bản đồ gần như phẳng và $\lambda_A$ thành vô nghĩa. **Phải đo độ chồng lấn của hai bản
   đồ trước khi chạy `TN-08`** — đây là phép kiểm rẻ nhất có thể bác bỏ `GT-3` sớm.
2. **Cosine mức từ có thể quá thô.** Gộp trung bình subword về mức từ làm mất thông tin
   nội bộ từ ghép tiếng Việt.
3. **ROUGE-L vẫn có thể bất động.** Chưng cất định hình `enc_out_sum`, nhưng ROUGE phụ
   thuộc nhiều vào decoder và cơ chế sao chép — vốn không nhận tín hiệu chưng cất trực
   tiếp nào trong thiết kế này (`RR-02`).

> Điểm 3 là rủi ro nghiêm trọng nhất đối với `QD-002`. Nếu `TN-05`/`TN-06` cho thấy ROUGE-L
> không nhúc nhích, phương án dự phòng là mở rộng chưng cất sang trạng thái decoder —
> tiêu thêm một suất trong hạn 10 của `QD-005`.

## 9. Siêu tham số cần chốt ở Bước 4

| Ký hiệu | Ý nghĩa | Giá trị khởi điểm đề xuất |
|---|---|---|
| $\beta_{\max}$ | Hệ số mất mát chưng cất | 1,0 — dò trong {0,5 · 1,0 · 2,0} nếu cần |
| $\lambda_A$ | Cường độ cổng đồng thuận | 1,0 ($\lambda_A = 0$ chính là cấu hình `BL-5`) |
| Warmup $\beta$ | Số epoch tăng dần | 5 |
| Chồng lấn cửa sổ PhoBERT | Số token | 32 |
| LR của $P_{\text{key}}$, $P_{\text{sum}}$ | Nhóm tham số riêng | 1× `LR_BASE` |

---

## ☑ DUYỆT

- [x] Tôi đã đọc toàn bộ file này
- [x] Bốn quyết định thiết kế (`QD-007`…`QD-010`) phản ánh đúng lựa chọn của tôi
- [x] Tôi chấp nhận mục 8 — các đường mà phương pháp này có thể thất bại.
- [x] Tôi quyết định lại, bỏ đi tất cả những phần nào nói đến sau 10 lần chạy thì đổi hướng, mà chỉ còn là sau 3 tuần có có tiến triển ở QD-005 để các thực nghiệm có thể chạy thoải mái hơn và tìm ra hướng đi tốt hơn. 
- [x] **ĐÃ DUYỆT** — cho phép sang Bước 4 (viết mã và chạy baseline)

Người duyệt: ______ · Ngày: ______
