> **🟦 B — CLAUDE SOẠN → BẠN DUYỆT** · Trạng thái: `NHÁP` → `ĐÃ DUYỆT` · **Chỉ bạn mới được đổi sang ĐÃ DUYỆT**

# B5 — KẾ HOẠCH THÍ NGHIỆM

Nguồn: `B2` (giả thuyết), `B4` (baseline), `A3` (ngân sách), `QD-002`, `QD-005`.

---

## 1. Ngân sách thật

| Mục | Số |
|---|---|
| Thời hạn | 2 tháng ≈ 8 tuần (từ 2026-08-17) |
| Ngày máy mỗi tuần | 4 (`A3` §2) |
| Một lần huấn luyện học sinh | 6–8 giờ (`A3` §4e) |
| GPU | 1× RTX 5090 32 GB, **dùng chung** |
| Tổng số lần huấn luyện học sinh trong kế hoạch | **13** |
| Ước tính GPU cần | ~91 giờ + ~6 giờ fine-tune giáo viên + ~3 giờ trích đặc trưng ≈ **100 giờ** |

Với 4 ngày máy/tuần trong 8 tuần, ngân sách dư khá rộng — nút thắt thật là GPU dùng chung
và thời gian rà soát của một người, không phải số lần chạy.

**Đếm theo hạn `QD-005`** *(chỉ đếm cấu hình FKD khác nhau, không đếm baseline/ablation/seed)*:
kế hoạch dùng **5** trên hạn **10**, còn 5 suất dự phòng để tinh chỉnh khi cấu hình đầu chưa đạt.

## 2. Danh sách thí nghiệm

| Mã | Nội dung | Kiểm chứng | Số lần chạy | Ước giờ |
|---|---|---|---|---|
| `TN-00` | Đo đặc trưng dữ liệu *(đã chạy 2026-08-17)* | `GT-5`, `LL-01`, `LL-02` | 0 | xong |
| `TN-01` | **BL-0** baseline tầm thường: lead-3 + 4 cụm danh từ | sàn tuyệt đối | 0 | 0,5 |
| `TN-02` | **BL-1** TransMTL baseline ×3 seed (`LEN_OUT=96`) | mốc chính + **ngưỡng nhiễu** | 3 | 21 |
| `TN-03` | **BL-7** fine-tune 2 giáo viên + đo trên test | **`YC-12` GO/NO-GO** | 2 | 6 |
| `TN-03b` | Trích và cache đặc trưng giáo viên cho train+val | — | 0 | 3 |
| `TN-04` | **BL-2** chưng cất theo logit | `GT-2` | 1 | 7 |
| `TN-05` | **BL-3** FKD một giáo viên (từ khoá) | đóng góp giáo viên 1 | 1 | 7 |
| `TN-06` | **BL-4** FKD một giáo viên (tóm tắt) | đóng góp giáo viên 2 | 1 | 7 |
| `TN-07` | **BL-5** FKD hai giáo viên, không hoà giải | `GT-3` (đối chứng) | 1 | 7 |
| `TN-08` | **Cấu hình đầy đủ** ×3 seed | `GT-1`, `GT-2`, `GT-3` | 3 | 21 |
| `TN-09` | **BL-6** đối chứng hoán vị đặc trưng | **`GT-4`** | 1 | 7 |
| `TN-10` | Phân tích theo nhóm A/B + paired bootstrap | **`GT-3b`**, `YC-08`, `YC-09` | 0 | 1 |
| | | | **13** | **~88** |

## 3. Thứ tự chạy — rẻ trước, giết dự án trước

Nguyên tắc của khung: baseline chạy trước; thí nghiệm rẻ và có khả năng bác bỏ giả thuyết
chính chạy sớm; thí nghiệm đắt chạy sau.

```
TN-01  (30 phút)   ─→ biết sàn tuyệt đối trước khi tin bất kỳ con số nào
TN-02  (21 giờ)    ─→ mốc chính thức + ngưỡng nhiễu giữa seed
                      (không có nó thì mọi so sánh về sau đều vô nghĩa)
TN-03  (6 giờ)     ─→ ╔══ CỔNG G1 ══╗ giáo viên có mạnh hơn học sinh không?
                      ╚══ nếu KHÔNG → DỪNG HƯỚNG (YC-12) ══╝
TN-03b (3 giờ)     ─→ cache đặc trưng
TN-04  (7 giờ)     ─→ logit-KD: mốc để feature-KD phải vượt
TN-05, TN-06       ─→ từng giáo viên riêng
TN-07              ─→ hai giáo viên, chưa hoà giải
TN-08  (21 giờ)    ─→ cấu hình đầy đủ ×3 seed
TN-09  (7 giờ)     ─→ ╔══ CỔNG G2 ══╗ đối chứng hoán vị
                      ╚══ nếu KHÔNG thua → luận điểm trung tâm sụp (GT-4) ══╝
TN-10  (1 giờ)     ─→ kiểm chứng cơ chế + kiểm định thống kê
```

> **Vì sao `TN-03` phải chạy trước mọi mã chưng cất:** nó là phép thử rẻ nhất có thể giết
> cả dự án. Chưng cất từ một giáo viên yếu hơn học trò là vô nghĩa. Sáu giờ ở đây tiết
> kiệm được nhiều tuần nếu kết quả là "không".

> **Vì sao `TN-09` không được bỏ dù `TN-08` đẹp:** nếu đặc trưng hoán vị cho kết quả ngang
> bằng, thì cải thiện đến từ hiệu ứng điều hoà chứ không từ tri thức — và cả bài báo mất
> luận điểm. Thà biết sớm.

## 4. Lịch 8 tuần

| Tuần | Việc | Kết quả phải có | Cổng |
|---|---|---|---|
| **1** | Dựng repo `TransMTL_FKD` từ TransMTL base (gỡ OntoKG) · đưa `check_leak.py` vào repo · `TN-01` · `TN-02` | `C3` có số baseline + độ lệch chuẩn 3 seed | |
| **2** | `TN-03` fine-tune 2 giáo viên · `TN-03b` cache đặc trưng | Biết giáo viên mạnh hơn học sinh bao nhiêu | **G1** `YC-12` |
| **3** | Cài mã chưng cất · `TN-04` logit-KD · `TN-05` | Lần chạy FKD đầu tiên → **bắt đầu đếm 3 tuần của `QD-002`** | |
| **4** | `TN-06` · `TN-07` | Thang ablation gần đủ | |
| **5** | `TN-08` cấu hình đầy đủ ×3 seed | Con số chính của bài báo | |
| **6** | `TN-09` · `TN-10` · kiểm định thống kê | Bảng ablation + bootstrap đầy đủ | **G2** `QD-002` + `GT-4` |
| **7** | Dự phòng: chạy lại, tinh chỉnh (còn 5 suất theo `QD-005`), ablation bổ sung | Bù rủi ro trượt lịch | |
| **8** | Bước 6–7: phân tích, `E2`–`E5`, dựng bản thảo | Dàn ý bài báo + bảng truy vết số liệu | |

**Mốc `QD-002`** (3 tuần kể từ lần chạy FKD đầu tiên ở tuần 3) rơi vào **cuối tuần 6** —
trùng đúng cổng G2. Tại đó phải trả lời: ROUGE-L ≥ 0,3269 **và** Key-F1 ≥ 0,5339 chưa?

## 5. Năm kịch bản thực nghiệm cho bài báo

`A3` §2 yêu cầu ít nhất 5 kịch bản có bảng kết quả. Kế hoạch cho 6:

| Kịch bản | Nội dung | Nguồn số | Bảng |
|---|---|---|---|
| KB-1 | So sánh chính: tầm thường · baseline · giáo viên · đề xuất | `TN-01`, `TN-02`, `TN-03`, `TN-08` | Bảng 1 |
| KB-2 | Thang ablation chưng cất: logit → 1 giáo viên → 2 giáo viên → +hoà giải | `TN-04`…`TN-08` | Bảng 2 |
| KB-3 | Kiểm định thống kê: paired bootstrap 10.000 lần | `TN-10` | Bảng 3 |
| KB-4 | Đối chứng nhiễu + kiểm chứng cơ chế theo nhóm A/B | `TN-09`, `TN-10` | Bảng 4 |
| KB-5 | Chi phí suy luận: tham số, thông lượng, độc lập PLM | `TN-08` | Bảng 5 |
| KB-6 | Độ bền vững đa seed | `TN-02`, `TN-08` | Bảng 6 |

## 6. Quy tắc thi hành

1. **Ghi giả thuyết trước khi chạy.** Mỗi `TN-xx` tạo bản ghi từ `MAU_THI_NGHIEM.md`,
   điền phần giả thuyết **trước** khi bấm lệnh.
2. **Mỗi thí nghiệm chỉ đổi một yếu tố** so với đối chứng của nó.
3. **Mỗi lần chạm `test.csv` ghi vào bảng cuối `C2`.** Không tinh chỉnh trên test.
4. **Kết quả xấu vẫn ghi.** Thí nghiệm hỏng đánh dấu `HỎNG` kèm lý do, không xoá.
5. **Chạy Kiểm tra trí nhớ (Bảng 5) sau mỗi thí nghiệm.**
6. Trước khi thử một ý tưởng mới: đọc `D4` — có thể nó đã bị loại rồi.

## 7. Rủi ro lịch và cách xử

| Rủi ro | Dấu hiệu | Xử lý |
|---|---|---|
| GPU bị chiếm dài ngày | Không xếp được lần chạy trong 4 ngày máy | Ưu tiên tuyệt đối `TN-02` và `TN-03`; các ablation có thể dồn sang tuần 7 |
| Cổng G1 trượt (giáo viên yếu) | `TN-03` cho kết quả thua học sinh | Dừng theo `YC-12`; chuyển sang thử giáo viên khác (XLM-R, ViT5-large) — tiêu 1 suất trong 10 |
| Cache đặc trưng tràn đĩa | Còn dưới 20 GB trống | Gộp đặc trưng về mức từ, lưu fp16, xoá cache sau mỗi cấu hình (`RR-09`) |
| Nhánh CRF sụp khi thêm mất mát KD | Key-F1 val sụt quá nửa đỉnh | Giữ cơ chế RESCUE; giảm hệ số KD; ghi vào `C4` (`RR-06`) |
| Trượt mốc `QD-002` ở tuần 6 | R-L vẫn quanh 0,31 | Kích hoạt thảo luận điều chỉnh mục tiêu, ghi quyết định mới vào `D1` — **không được lặng lẽ nới ngưỡng** |

---

## ☑ DUYỆT

- [x] Tôi đã đọc toàn bộ file này
- [x] Thứ tự chạy và hai cổng G1/G2 hợp lý với tôi
- [x] Lịch 8 tuần khả thi với thời gian thực tế của tôi
- [x] **ĐÃ DUYỆT**

Người duyệt: ______ · Ngày: ______
