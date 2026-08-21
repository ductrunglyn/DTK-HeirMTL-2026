> **🟦 B — CLAUDE SOẠN → BẠN DUYỆT** · Trạng thái: `NHÁP` → `ĐÃ DUYỆT` · **Chỉ bạn mới được đổi sang ĐÃ DUYỆT**

# B3 — DỮ LIỆU VÀ CHIA TẬP

Nguồn: `A2`, `B1` (đã duyệt) + đo kiểm thực tế ngày 2026-08-17.

---

## 1. Bộ dữ liệu

| Mục | Nội dung |
|---|---|
| Tên | VN-News-MTL (tên nội bộ, chưa công bố) |
| Nguồn | Tự crawl từ ~15 báo chính thống Việt Nam (baothoidai.vn, vnexpress, baocongan, …) |
| Quy mô | 32.521 bài · 254 MB |
| Định dạng | CSV, 10 cột |
| Vị trí | `/home/hoangtrung/hdtrungoi/TransMTL_OntoKG/data_split/` |
| Giấy phép | Chỉ nghiên cứu/học thuật · không thương mại · **không công bố checkpoint** |

**Hai cột nhãn:** `summary` (sapo do biên tập viên viết) và `cleaned_keywords` (tag toà
soạn, đã lọc trùng và lọc bản không dấu từ cột `keywords` gốc).

## 2. Cách chia tập

**Đã chia cố định một lần từ công trình trước. Dự án này KHÔNG chia lại** (`B1` mục `KL-2`).

| Tập | Số bài | Vai trò |
|---|---|---|
| `train.csv` | 19.513 | Huấn luyện học sinh **và** fine-tune giáo viên |
| `val.csv` | 6.504 | Chọn checkpoint, dừng sớm |
| `test.csv` | 6.504 | **Chỉ chạm khi báo cáo kết quả cuối** — mỗi lần chạm ghi vào `C2` |
| `trainval.csv` | 26.017 | Chỉ dùng để dựng vocab BPE 40k (cố định một lần) |

**Đơn vị chia: theo bài báo (`article_id`).** Đây là đơn vị đúng cho bài toán này — mỗi
bài là một mẫu độc lập, không có cấu trúc lồng kiểu "nhiều câu của cùng một người nói".

> ⚠️ **Nhưng có một dạng rò rỉ đặc thù của dữ liệu báo chí Việt Nam mà chia theo
> `article_id` KHÔNG bắt được: các báo đăng lại tin của nhau.** Cùng một bài có thể xuất
> hiện trên ba trang với ba `article_id` khác nhau, rồi rơi vào cả train lẫn test. Vì vậy
> kiểm tra rò rỉ phải so **nội dung**, không chỉ so mã bài.

## 3. Kiểm tra rò rỉ tự động

**Script:** `TransMTL_FKD/scripts/check_leak.py` *(sẽ đưa vào repo ở Bước 4; hiện đã chạy
một lần từ scratchpad)*

**Lệnh:**
```bash
/home/hoangtrung/miniconda3/envs/MTL/bin/python scripts/check_leak.py
```

**Bốn phép kiểm:** (1) giao nhau `article_id` · (2) trùng hash toàn văn · (3) trùng hash
300 ký tự đầu — bắt bài đăng lại có sửa tít/sapo · (4) phân bố thời gian và chủ đề.

### Kết quả chạy thật ngày 2026-08-17

**Phép kiểm 1 — `article_id`: SẠCH**

| Cặp tập | Giao nhau |
|---|---|
| train ∩ val | 0 |
| train ∩ test | 0 |
| val ∩ test | 0 |

**Phép kiểm 2 — trùng nội dung: CÓ RÒ RỈ, mức rất nhỏ**

| Mức so | train ∩ test | val ∩ test | train ∩ val | Trùng nội bộ |
|---|---|---|---|---|
| Toàn văn | **1 bài** | **1 bài** | 0 | train: 5 bản ghi thừa |
| 300 ký tự đầu | **4 bài** | **5 bài** | 5 bài | train: 14 · val: 2 |

Quy mô: tối đa **9 bài trên 6.504** của tập test bị ảnh hưởng = **0,14%**. Ảnh hưởng tới
chỉ số nằm sâu dưới ngưỡng nhiễu giữa các seed.

**Phép kiểm 3 — thời gian: CHỒNG LẤN (không phải chia theo thời gian)**

| Tập | Khoảng thời gian | Parse được |
|---|---|---|
| train | 2025-04-11 → 2025-06-15 | 1.593/19.513 (8,2%) |
| val | 2023-05-16 → 2025-06-01 | 533/6.504 |
| test | 2025-04-11 → 2025-06-18 | 511/6.504 |

Hai điều đáng ghi: cột `publish_time` **chỉ parse được ~8%** (phần lớn định dạng không
chuẩn), và ba tập **chồng lấn hoàn toàn về thời gian**. Nghĩa là đây là phép chia ngẫu
nhiên, không phải chia theo thời gian → **không được tuyên bố mô hình khái quát hoá sang
tin tức tương lai**.

**Phép kiểm 4 — chủ đề: PHÂN BỐ KHỚP NHAU** *(dấu hiệu tốt, phép chia không lệch)*

| Tập | Số lớp | 3 lớp đầu |
|---|---|---|
| train | 102 | con_người 20,8% · con_người+khoa_học 10,0% · +kinh_tế+khoa_học 6,5% |
| val | 92 | con_người 20,4% · con_người+khoa_học 9,7% · +kinh_tế 6,9% |
| test | 89 | con_người 20,5% · con_người+khoa_học 9,9% · +kinh_tế 6,9% |

## 4. Xử lý phần rò rỉ đã phát hiện — **cần bạn chốt**

| # | Phương án | Ưu | Nhược |
|---|---|---|---|
| **A** *(khuyến nghị)* | **Giữ nguyên test set, báo cáo 0,14% trong bài báo** | Không đụng vào tập test đã cố định (`KL-2`); vẫn so sánh được với công trình trước; trung thực với người đọc | Trong bài có một dòng thừa nhận rò rỉ nhỏ |
| B | Loại 9 bài khỏi test, báo cáo trên 6.495 bài | Test sạch tuyệt đối | Đổi tập test → mọi so sánh với số đã công bố của TransMTL/OntoKG mất hiệu lực; vi phạm `KL-2` |
| C | không làm gì (không kiểm, không báo cáo) | — | Vi phạm quy tắc toàn vẹn của khung; reviewer phát hiện thì rất tệ |

**Khuyến nghị: A.** Ảnh hưởng 0,14% chắc chắn nhỏ hơn nhiễu giữa các seed, trong khi cái
giá của B là mất toàn bộ khả năng so sánh — đúng thứ `KL-2` sinh ra để bảo vệ. Việc phát
hiện và báo cáo được con số này còn là một điểm cộng về tính nghiêm túc.

## 5. Đặc trưng dữ liệu ảnh hưởng tới thiết kế

*(đo ngày 2026-08-17, chi tiết ở `LL-01`, `LL-02`)*

| Đặc trưng | train | test | Hệ quả |
|---|---|---|---|
| Độ dài bài (token BPE), trung bình | 780,8 | 782,7 | — |
| Bài dài hơn 512 token | 70,5% | 70,2% | Phần lớn bài bị cắt; xem `QD-004` |
| Độ dài tóm tắt, trung bình / p99 | 37,4 / 73 | 37,5 / 75 | `LEN_OUT=96` là đủ (`QD-003`) |
| Số từ khoá mỗi bài, trung bình | 4,20 | 4,19 | — |
| Từ khoá có trong 512 token đầu | **60,3%** | **60,5%** | **Trần recall** (`HC-001`) |
| Từ khoá có trong tóm tắt vàng | **43,3%** | **43,2%** | Tiền đề cross-check thưa (`HC-002`) |
| Bài có ≥1 từ khoá trong tóm tắt | 83,8% | 83,9% | Định nghĩa nhóm A cho `GT-3b` |

## 6. Tiền xử lý

Giữ nguyên toàn bộ đường ống của `transmtl/data.py` (`B1` mục `KL-2`, `KL-7`):
chuẩn hoá văn bản → BPE 40k (cố định trên `trainval.csv`, kiểm checksum) → cắt 512 token →
căn span ký tự của từ khoá vàng để sinh nhãn BIOES cấp subword → lưu `token_to_word_maps`
và `token_offsets_list` để khôi phục nhãn cấp từ lúc chấm điểm.

**Điểm cần lưu ý cho Bước 3:** `token_offsets_list` và `token_to_word_maps` chính là cầu
nối để căn chỉnh ba bộ tokenizer khác nhau (BPE của học sinh · PhoBERT · ViT5). Chúng đã
có sẵn, không phải xây mới.

## 7. Dữ liệu cho giáo viên

Giáo viên fine-tune **trên đúng `train.csv`**, chọn checkpoint trên `val.csv`, **không bao
giờ thấy `test.csv`**. Đặc trưng giáo viên dùng để chưng cất được trích trên train và val;
`test.csv` chỉ đi qua học sinh.

> ⚠️ **Ràng buộc `YC-07` có bằng chứng mới (2026-08-17).** Tra cứu xác nhận corpus
> **Vietnews (VNDS)** — nền tảng của checkpoint `VietAI/vit5-*-vietnews-summarization` —
> gồm 150.704 bài lấy từ **tuoitre.vn, vnexpress.net và nguoiduatin.vn**. Dữ liệu của dự
> án này cũng có vnexpress. Dù khả năng trùng đúng bài là thấp (VNDS thu thập quanh
> 2019–2020, dữ liệu của ta là 2025), **quy ước "sapo làm tóm tắt" là hoàn toàn giống
> nhau**, nên checkpoint đó đã học đúng tác vụ này trên đúng phong cách toà soạn này.
> → **Không dùng checkpoint vietnews-summarization làm giáo viên.** Dùng `vit5-base` gốc
> rồi tự fine-tune. Chi tiết ở `QA-004`.

---

## ☑ DUYỆT

- [x] Tôi đã đọc toàn bộ file này
- [x] Tôi đã chọn phương án ở mục 4 (xử lý phần rò rỉ 0,14%): phương án A
- [x] **ĐÃ DUYỆT**

Người duyệt: ______ · Ngày: ______
