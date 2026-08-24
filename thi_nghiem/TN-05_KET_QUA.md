# `TN-05` — KẾT QUẢ: nhãn giả đồng thuận sinh NGOÀI MẪU

**Ngày:** 2026-08-24 · **Script:** `scripts/run_crossfit.sh` (bước 1–2) ·
**Log:** `logs/crossfit.log`, `logs/crossfit2.log`, `logs/crossfit3.log` ·
**Đầu ra:** `data_pseudo/train_pseudo.csv` (19 513 bài)

Vì sao phải ngoài mẫu: `HC-012` · Cách chia và bảo đảm: `E1` mục `METHOD`.

---

## 1. Bước 1 — bốn mô hình fold

Mỗi mô hình fold `k` huấn luyện trên **phần bù** của fold `k` (nửa dữ liệu), 8 epoch,
`patience 3`, đánh giá greedy trên 2 000 bài `val`. Đỉnh trên `val`:

| mô hình fold | huấn luyện trên | tóm tắt R-L | từ khoá F1 |
|---|---|---|---|
| ViT5 fold0 | 9 876 bài | 0,3774 (ep8) | 0,3408 (ep8) |
| ViT5 fold1 | 9 637 bài | 0,3734 (ep7) | 0,3428 (ep6) |
| BARTpho fold0 | 9 876 bài | 0,3903 (ep6) | 0,3342 (ep8) |
| BARTpho fold1 | 9 637 bài | 0,3864 (ep5) | 0,3437 (ep8) |

### Giá của nửa dữ liệu — đo được, và bất đối xứng

So **cùng epoch 8, cùng giao thức** (greedy, `val` 2 000) với mô hình huấn luyện trên
**toàn bộ** 19 513 bài (`logs/tn04_stage1_multitask.log`):

| | tóm tắt R-L | | | từ khoá F1 | | |
|---|---|---|---|---|---|---|
| | toàn bộ | nửa | chênh | toàn bộ | nửa | chênh |
| ViT5 | 0,3821 | 0,3774 | −0,0047 | 0,3654 | 0,3408 | **−0,0246** |
| BARTpho | 0,3881 | 0,3855 | −0,0026 | 0,3703 | 0,3342 | **−0,0361** |

Chênh tóm tắt nằm **trong** ngưỡng nhiễu `0,0059`; chênh từ khoá là **2,9×** và **4,2×**
ngưỡng nhiễu `0,0085`. Bốn mô hình, hai họ, hai fold — từ khoá đều rơi vào dải hẹp
`0,334–0,344` so với `0,365–0,370` trên toàn dữ liệu.

**Mất nửa dữ liệu làm hỏng nhiệm vụ từ khoá nhiều hơn nhiệm vụ tóm tắt khoảng một bậc độ
lớn.** Đây là cái giá thật — và, như mục 4 đo được, là cái giá **duy nhất**: mô hình fold gán
nhãn yếu hơn khoảng `0,03` Key-F1. Suy đoán ban đầu rằng nhãn giả ngoài mẫu cũng sẽ **ít hơn**
đã được đo và **sai theo hướng ngược, hệ số 2,7** (mục 4).

Hai fold của cùng một mô hình sát nhau (`0,3408`/`0,3428` và `0,3342`/`0,3437`) → phép chia
không tạo ra hai nửa lệch nhau, điều kiện cần để gộp nhãn giả hai fold thành một tập đồng nhất.

---

## 2. Bước 2 — sinh nhãn giả ngoài mẫu

Mỗi fold: hai mô hình **chưa từng thấy** bài đích cùng sinh ứng viên, lọc hai tầng, rồi chấm
chéo có chuẩn hoá theo độ dài.

| | fold 0 | fold 1 | gộp |
|---|---|---|---|
| bài đích | 9 637 | 9 876 | 19 513 |
| ứng viên thô | 6 959 | 6 732 | 13 691 |
| bỏ — thẻ chuyên mục | −2 518 | −2 407 | −4 925 |
| bỏ — không có trong từ điển và không đủ từ trong bài | −110 | −86 | −196 |
| vào chấm chéo | 4 331 | 4 239 | 8 570 |
| **giữ** | **1 713** (39,6%) | **1 695** (40,0%) | **3 408** (39,8%) |
| số bài được thêm | 1 595 | 1 597 | 3 192 |

Tương quan điểm chấm giữa hai giáo viên (fold 1): **0,799**.

**Kết quả gộp:** `3 408` nhãn giả trên `3 192` bài = **16,4% số bài**, tức **+4,18%** so với
`81 624` cụm vàng có sẵn.

---

## 3. Chất lượng

### 3.1 Chúng rơi vào đúng nhóm cần bù

| | số cụm | tỷ lệ |
|---|---|---|
| CÓ SẴN (xuất hiện nguyên văn trong bài) | 972 | 28,5% |
| **VẮNG** (không xuất hiện nguyên văn) | **2 436** | **71,5%** |

Nhóm VẮNG là nhóm mà `HC-010` chứng minh trần BIOES của học sinh **không bao giờ chạm tới
được** — đầu gán thẻ chỉ phát ra được cụm có sẵn. Gần ba phần tư nhãn giả nằm ở đó.

### 3.2 Không phải bệnh nhãn-chuyên-mục lặp lại

Nhìn danh sách hay gặp nhất (`donald trump` 81×, `hà nội` 35×, `học công nghệ thông tin` 32×,
`du học mỹ`, `ielts`, `từ vựng tiếng anh`) thì **trông giống** đúng bệnh mà `THE_CHUYEN_MUC`
sinh ra để chặn. Đo lại thì không phải:

| | nhãn giả (gộp) | tập vàng (`TN-00d`) |
|---|---|---|
| top-1 chiếm | 2,4% | 5,9% (`tin nóng`) |
| top-10 chiếm | **8,6%** | **32%** (khối B2) |
| chuỗi xuất hiện đúng 1 lần | 81,0% | 79,3% |
| số chuỗi khác nhau | 2 090 | — |

Nhãn giả **phân tán gần 4 lần** tập vàng ở nhóm vắng mặt. Bộ lọc bỏ **36%** ứng viên thô
(4 925/13 691) và phần còn lại là đuôi dài thật.

*Ghi nhận:* đọc danh sách top-10 rồi kết luận là **sai**; chỉ phép so với tỷ lệ nền mới phân
biệt được "đuôi dài" với "nhãn chuyên mục". Đây là lần thứ hai trong dự án một trực giác đúng
hướng cho kết luận sai vì thiếu tỷ lệ nền (lần đầu: `LOI-006`).

### 3.3 Hai chi tiết phải nêu

1. **Cột `cleaned_keywords` bị hạ chữ thường toàn bộ** (`Donald Trump` → `donald trump`), vì
   code ghi lại từ danh sách vàng đã chuẩn hoá. Vô hại với pipeline hiện tại — mọi phép đánh
   giá (`normalize_phrase`) và mọi bộ nạp dữ liệu đều chuẩn hoá trước — nhưng file **không
   còn khớp bản gốc** ở cột đó.
2. **`results/TN-05_nhan_gia_dong_thuan.json` bị fold sau ghi đè fold trước**; số của fold 0
   chỉ còn trong log. Không mất gì về nội dung (đã dẫn lại ở đây) nhưng nên sửa nếu chạy lại.

---

## 4. Đối chứng TRONG MẪU — chia hai phần cho NHIỀU nhãn hơn, không ít hơn

**Ngày:** 2026-08-24 · **Log:** `logs/doichung_trong_mau.log` ·
**Đầu ra:** `doi_chung/TRONG_MAU_fold1_bang_mohinh_fold0.csv` (KHÔNG dùng để huấn luyện)

Cùng **9 876** bài đích của fold 1, cùng code, cùng bộ lọc, cùng ngưỡng phân vị. Khác **duy
nhất một điều**: mô hình gán nhãn có huấn luyện trên các bài đó hay không. Mô hình fold0
huấn luyện trên `g ≠ 0` = `g = 1`, tức **đúng** tập bài mà `--fold 1` nhắm tới.

| | TRONG mẫu (fold0, *đã thấy*) | NGOÀI mẫu (fold1, *chưa thấy*) | tỷ lệ |
|---|---|---|---|
| ứng viên thô | 3 942 | 6 732 | 1,71× |
| bỏ — thẻ chuyên mục | −2 317 | −2 407 | |
| vào chấm chéo | 1 588 | 4 239 | 2,67× |
| **nhãn giả giữ lại** | **629** | **1 695** | **2,69×** |
| số bài được thêm | 608 (6,2%) | 1 597 (16,2%) | 2,63× |
| số chuỗi khác nhau | 463 | 1 140 | 2,46× |
| top-10 chiếm | 14,3% | 9,8% | trong mẫu **tập trung hơn** |
| nhóm VẮNG | 79,2% | 72,2% | |

### Cơ chế — đọc thẳng từ code

```python
for c in (set(a) & set(b)) - gs:     # gs = nhãn vàng của bài này
```

Ứng viên là cụm **cả hai giáo viên cùng sinh ra, TRỪ nhãn vàng**. Mô hình đã ghi nhớ bài `i`
thì sinh ra **chính nhãn vàng của nó**, và phép trừ `- gs` xoá gần hết. **Ghi nhớ tự bóp sản
lượng của chính nó.**

### Hai hiệu ứng riêng biệt, trước đó đã bị gộp

| hiệu ứng | đo ở | dấu |
|---|---|---|
| nửa dữ liệu → mô hình gán nhãn yếu hơn | mục 1 | −0,03 Key-F1 |
| ghi nhớ → sinh trùng nhãn vàng | mục 4 | **ngoài mẫu +169% sản lượng** |

**Kết luận đổi chiều so với `METHOD` bản đầu:** chia hai phần **không** phải đánh đổi số lượng
lấy tính sạch. Nó cho **nhiều hơn 2,7 lần** nhãn giả, **đa dạng hơn 2,5 lần**, và sạch.

Điểm sâu hơn cho bài báo: nhãn giả **trong mẫu** không chỉ ít, mà là **phần dư sau khi mô hình
đã đọc lại nhãn vàng** — tức phần mà việc ghi nhớ **thất bại**, không phải niềm tin tổng quát
hoá của mô hình. Vừa ít, vừa lấy từ đúng chỗ không nên lấy.

---

## 5. Mối lo còn lại — quy mô, không phải chất lượng

`+4,18%`. Khoảng cách mà bước 3 phải bù là **`0,0490`** (ViT5 `0,3841` beam/toàn `val` so với
học sinh `0,4331`). Liệu +4% nhãn — dù đặt đúng chỗ, 71,5% ở nhóm VẮNG — có đủ đẩy `0,0490`
hay không thì **chưa biết**, và không suy ra được bằng lập luận.

Ba lựa chọn, chưa chọn:
- **Chạy bước 3 như thiết kế** (~11,6 giờ) và nhận kết quả, kể cả âm tính.
- **Nới ngưỡng chấm chéo** để tăng sản lượng (hiện giữ ~40%), đánh đổi độ chính xác. `TN-05`
  đã ghi trước: quét phân vị 50/75/90 và chọn trên `val`.
- **Báo kết quả âm tính** nếu `QD-019` là điều kiện chặn cứng.

Quyết định này thuộc người dùng.
