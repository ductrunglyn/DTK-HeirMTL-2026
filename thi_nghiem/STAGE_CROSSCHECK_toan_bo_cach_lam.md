# Stage cross-check giáo viên → học sinh — toàn bộ cách làm

**Ngày:** 2026-08-24 · **Script:** `scripts/run_crossfit.sh`, `scripts/train_teacher_multitask.py`,
`scripts/cross_check.py` · **Log:** `logs/crossfit{,2,3}.log`, `logs/doichung_trong_mau.log`

Tài liệu này mô tả **đúng những gì đã chạy**, kèm số đo. Phần chưa chạy được đánh dấu rõ.

---

## 0. Vì sao Stage này tồn tại

Ta muốn giáo viên giỏi hơn nữa trước khi chưng cất. Cách rẻ nhất là để hai giáo viên **bổ
sung nhãn cho nhau** trên chính tập `train`: cụm nào cả hai cùng nghĩ là từ khoá mà nhãn vàng
bỏ sót thì thêm vào.

**Cạm bẫy chết người:** nếu mô hình sinh nhãn cho bài mà nó **đã huấn luyện trên đó**, nó chỉ
đọc lại ký ức. `HC-012` đo được: cùng một mô hình cho `TRAIN 0,5713` so với `VAL 0,3750` —
chênh **23 lần** ngưỡng nhiễu; riêng nhóm VẮNG chênh **+81%**.

Vì thế phải chia `train` thành hai phần: phần **dựng mô hình** và phần **được gán nhãn**.

---

## 1. Chia dữ liệu

```python
def chia_fold(n, n_folds=2, seed=12345):
    rng = np.random.RandomState(seed)
    return rng.randint(0, n_folds, size=n)      # moi bai -> nhom 0 hoac 1
```

| nhóm | số bài |
|---|---|
| `g = 0` | 9 637 |
| `g = 1` | 9 876 |
| tổng | **19 513** |

Ba tính chất bắt buộc:
- **Tất định** — cùng `seed`, cùng kết quả, chạy lại tái tạo được.
- **Hai giáo viên dùng CHUNG một phép chia** — nếu mỗi bên chia khác nhau thì bài `i` có thể
  nằm trong mẫu của bên này, ngoài mẫu của bên kia, và bảo đảm sụp.
- **`val` và `test` KHÔNG tham gia** — phép chia này chỉ đụng `train`.

---

## 2. HỌ B — bốn mô hình fold

**Khởi tạo từ mô hình gốc HuggingFace, KHÔNG phải từ giáo viên họ A.**

```python
model = AutoModelForSeq2SeqLM.from_pretrained(args.model)   # VietAI/vit5-base
```

Không có `--ckpt`, không `--init-from`. Nếu khởi tạo từ giáo viên họ A — vốn đã tinh chỉnh
trên **toàn bộ** `train` — thì mô hình fold đã thấy chính những bài nó sắp gán nhãn, và toàn
bộ phép chia trở nên vô nghĩa.

| mô hình fold | huấn luyện trên | gán nhãn cho | R-L val | Key-F1 val |
|---|---|---|---|---|
| ViT5 fold0 | `g≠0` (9 876) | `g=0` (9 637) | 0,3774 | 0,3408 |
| ViT5 fold1 | `g≠1` (9 637) | `g=1` (9 876) | 0,3734 | 0,3428 |
| BARTpho fold0 | `g≠0` (9 876) | `g=0` (9 637) | 0,3903 | 0,3342 |
| BARTpho fold1 | `g≠1` (9 637) | `g=1` (9 876) | 0,3864 | 0,3437 |

8 epoch, `patience 3`. Bốn mô hình này **chỉ dùng để sinh nhãn giả**, không bao giờ làm giáo
viên cuối.

### Giá của việc dùng nửa dữ liệu

So cùng epoch 8, cùng giao thức, với mô hình huấn luyện trên toàn bộ `train`:

| | tóm tắt | từ khoá |
|---|---|---|
| ViT5 | −0,0047 *(trong nhiễu)* | **−0,0246** = 2,9× nhiễu |
| BARTpho | −0,0026 *(trong nhiễu)* | **−0,0361** = 4,2× nhiễu |

Nhiệm vụ từ khoá đòi thuộc một kho cụm lớn nên nhạy với số bài đã thấy; tóm tắt là kỹ năng
tổng quát nên gần như không nhạy.

---

## 3. Sinh nhãn giả ngoài mẫu — bốn bước

Với mỗi fold `k`, dùng **hai mô hình fold `k`** (cả hai đều **chưa thấy** bài đích):

**[3.1]** Cả hai sinh danh sách từ khoá cho từng bài đích.

**[3.2] Lấy ứng viên** — dòng quyết định (`cross_check.py`):
```python
for c in (set(a) & set(b)) - gs:      # gs = nhan vang cua bai nay
```
Ứng viên = cụm **cả hai cùng sinh ra**, **trừ** cụm đã là nhãn vàng. Đồng thuận giữa hai kiến
trúc khác nhau là bộ lọc nhiễu thứ nhất.

**Lọc hai tầng:**
- bỏ nếu nằm trong `THE_CHUYEN_MUC` (10 thẻ chuyên mục hay gặp nhất: `tin nóng`, `ý kiến`…)
- giữ nếu **hoặc** cụm đó là nhãn vàng thật ở bài nào đó trong `train`, **hoặc** mọi từ của
  nó đều có trong bài. Bắt ảo giác kiểu `belander graham bell`.

**[3.3] Chấm chéo** — mỗi giáo viên chấm từng ứng viên bằng log-likelihood **chuẩn hoá độ dài**:

$$s_T(c) = \frac{1}{|c|}\sum_t \log P_T\!\left(c_t \mid c_{<t},\, x_i\right)$$

Giữ nếu **cả hai** điểm ≥ trung vị của chính nó (phân vị 50). Chuẩn hoá độ dài là bắt buộc —
không có nó, cụm ngắn luôn thắng.

**[3.4]** Ghi thêm vào nhãn vàng của bài đó.

| | fold 0 | fold 1 | gộp |
|---|---|---|---|
| ứng viên thô | 6 959 | 6 732 | 13 691 |
| bỏ — thẻ chuyên mục | −2 518 | −2 407 | −4 925 |
| bỏ — không đủ từ / không có trong từ điển | −110 | −86 | −196 |
| vào chấm chéo | 4 331 | 4 239 | 8 570 |
| **giữ** | 1 713 | 1 695 | **3 408** |
| số bài được thêm | 1 595 | 1 597 | **3 192** (16,4%) |

Tương quan điểm hai giáo viên: **0,799**. Kết quả: **+4,18%** so với 81 624 cụm vàng có sẵn.

### Đối chứng chứng minh phép chia là cần thiết

Cùng 9 876 bài đích, cùng code, cùng bộ lọc, cùng ngưỡng — khác **duy nhất** việc mô hình gán
nhãn có huấn luyện trên các bài đó hay không:

| | TRONG mẫu | NGOÀI mẫu | tỷ lệ |
|---|---|---|---|
| nhãn giả giữ lại | 629 | **1 695** | **2,69×** |
| chuỗi khác nhau | 463 | 1 140 | 2,46× |

Ngược với trực giác: sinh **ngoài mẫu** cho **nhiều hơn 2,7 lần**. Cơ chế nằm ở `- gs` — mô
hình đã ghi nhớ bài thì sinh ra **chính nhãn vàng của nó**, và phép trừ xoá gần hết. **Ghi
nhớ tự bóp sản lượng của chính nó.**

---

## 4. Nhãn CÓ SẴN và VẮNG — dùng thế nào, và giới hạn thật

| nhóm | số cụm | tỷ lệ |
|---|---|---|
| **CÓ SẴN** (xuất hiện nguyên văn trong bài) | 972 | 28,5% |
| **VẮNG** (không xuất hiện nguyên văn) | **2 436** | **71,5%** |

Phân biệt này được dùng ở hai chỗ: trong **bộ lọc** (ứng viên vắng mặt vẫn được giữ nếu mọi
từ của nó có trong bài, hoặc nó là nhãn vàng thật ở bài khác), và trong **báo cáo**.

### Giới hạn cấu trúc — đo được, và quyết định toàn bộ kế hoạch

Đầu từ khoá của học sinh là **gán thẻ BIOES trên chính các từ của bài**. Nó chỉ học được
những cụm **dò được vị trí trong bài**. Đo trực tiếp: lấy 2 000 bài có nhãn giả, dựng lại bộ
nhãn BIOES (đã sửa `LOI-012`), đếm nhãn học sinh học được:

| | nhãn BIOES học được |
|---|---|
| `train` gốc | 4 452 |
| `train` + nhãn giả | 5 617 |
| **chênh** | **+1 165** trên **2 131** nhãn giả thêm vào |

**Học sinh học được 54,7% số nhãn giả. 45,3% còn lại VÔ HÌNH với đầu BIOES** — chúng không
dò được vị trí nên bị bỏ, đóng góp đúng bằng không.

**Hệ quả cho thiết kế:**
- Nhãn giả **có ích trọn vẹn cho giáo viên** (mô hình sinh, phát ra được cụm vắng mặt).
- Với **học sinh**, chỉ hơn một nửa dùng được — trừ khi đổi nhánh từ khoá sang **sinh**.

Đây chính là câu hỏi bạn đặt ra ngay từ đầu dự án (*"chuyển kiến trúc học sinh sang sinh từ
khoá có được không"*), và giờ nó có bằng chứng đo được chứ không còn là phỏng đoán.

---

## 5. Đánh giá Stage này thế nào

**Nguyên tắc bắt buộc, rút ra từ `LOI-011` và `LOI-012`:** mọi mô hình phải chấm trên **cùng
một tập**, bằng **cùng một hàm**, trên **nhãn vàng đầy đủ** (`cleaned_keywords`), và báo kèm
**tách CÓ SẴN / VẮNG** — vì hai kiến trúc có không gian đầu ra khác nhau, F1 tổng gộp lại sẽ
giấu mất điều đó.

| | báo cáo cái gì |
|---|---|
| chọn mô hình | `val`, nhãn vàng đầy đủ |
| báo cáo cuối | `test`, nhãn vàng đầy đủ, ghi `C2` mỗi lần chạm |
| đối chiếu bài cũ | `test`, thước đo BIOES cũ — **chỉ** để chỉ ra nó hỏng |
| luôn kèm | số cụm phát ra, số cụm **đúng thật**, tách CÓ SẴN/VẮNG |

---

## 6. Trạng thái — cái gì đã chạy, cái gì chưa

| bước | trạng thái |
|---|---|
| Chia `train` hai phần | ✅ |
| 4 mô hình fold (7,5 giờ GPU) | ✅ |
| Nhãn giả ngoài mẫu, chấm chéo | ✅ — 3 408 nhãn |
| Đối chứng trong mẫu | ✅ — 2,69× |
| **Huấn luyện lại giáo viên trên `train` + nhãn giả** | ❌ **CHƯA** |
| **Chưng cất vào học sinh (`TN-06`)** | ❌ **CHƯA** |

**Khuyến nghị: KHÔNG chạy bước huấn luyện lại giáo viên.** Mục đích của nó là lấp khoảng
cách `0,049` ở nhánh từ khoá; sau `LOI-012` ta biết khoảng cách đó **không có thật** — trên
thước đo đúng giáo viên đã dẫn **`+0,336`**. `+4,18%` nhãn không đáng 11,6 giờ GPU.

Việc đáng làm thay vào đó: **huấn luyện lại học sinh với nhãn đã sửa `LOI-012`** — nó đang chỉ
được dạy 9% nhãn vàng, và sửa xong thì được **gấp 6,4 lần** tín hiệu giám sát.

---

## Phụ lục — một cạm bẫy trong file nhãn giả

`data_pseudo/train_pseudo.csv` có **19 505/19 513 dòng lệch vị trí** so với `train.csv`, do
bước gộp dùng `pd.concat(...).sort_index()` trên hai file đều có `RangeIndex` 0..N-1 → **đan
xen** hai fold.

**Dữ liệu KHÔNG hỏng** — đã kiểm: 19 513 `article_id` duy nhất, không trùng, không thiếu, nội
dung đi đúng với `article_id`, đúng 3 408 nhãn giả. Thứ tự dòng không ảnh hưởng huấn luyện.

**Nhưng mọi phép so theo VỊ TRÍ DÒNG sẽ ra rác** — chính tôi đã dính khi đo lần đầu và ra
`12 685` nhãn giả trong 3 000 bài (con số vô lý, tổng chỉ có 3 408). **Luôn khớp theo
`article_id`.** Bước gộp đã được sửa để giữ đúng thứ tự `train.csv`.
