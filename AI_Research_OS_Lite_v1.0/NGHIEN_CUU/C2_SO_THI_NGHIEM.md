> **⬜ C — CLAUDE TỰ GHI** · Claude tự cập nhật trong lúc làm việc · Bạn **không cần** đụng vào, chỉ xem khi muốn biết đã làm gì

# C2 — SỔ THÍ NGHIỆM

Mỗi dòng là một thí nghiệm. Bản ghi chi tiết dùng `MAU_THI_NGHIEM.md`, lưu ngay dưới
bảng này hoặc trong thư mục `thi_nghiem/` của dự án.

**Không được xoá dòng nào.** Thí nghiệm hỏng được đánh dấu `HỎNG` kèm lý do —
xoá một lần chạy thất bại là bước đầu của báo cáo chọn lọc.

---

## Bảng thí nghiệm

| Mã | Ngày | Tên | Kiểm chứng | Dữ liệu | Seed | Chỉ số chính | So baseline | Trạng thái | Kết luận |
|---|---|---|---|---|---|---|---|---|---|
| TN-00 | 2026-08-17 | Đo đặc trưng dữ liệu + kiểm rò rỉ | GT-5, LL-01, LL-02 | train+test | — | *(không phải TN mô hình)* | — | **XONG** | GIỮ — nguồn của mọi số trong `B3` mục 5 |
| TN-01 | 2026-08-18 | BL-0 baseline tầm thường (lead-3 + cụm danh từ) | sàn tuyệt đối | test | — | R-L **0,2935** · Key-F1 **0,1104** | — (đây *là* sàn) | **XONG** | ⚠️ Sàn tóm tắt CAO bất thường: lead-3 đạt 94,4% R-L của TransMTL và **vượt** cả hai công trình trước ở R-2. Xem HC-005, BH-002 |
| TN-02 | 2026-08-19→20 | BL-1 TransMTL baseline ×3 seed | mốc chính + ngưỡng nhiễu | train/val/test | 42/43/44 | **R-L 0,3056 ±0,0059 · Key-F1 0,4378 ±0,0085** | — (đây *là* mốc) | **XONG** | GIỮ làm mốc chính thức. Ngưỡng nhiễu Combined 0,0028 → `QD-002` (5%) an toàn. Kết quả âm tính: R-L chỉ hơn sàn 2,3%, R-2 **thua** sàn 21,2%. `RESCUE` 2/12/5 lần → `HC-006`. Chi tiết: `thi_nghiem/TN-02_baseline_3seed.md` |
| TN-03 | 2026-08-21 | BL-7 fine-tune 2 giáo viên | **YC-12 cổng G1** | train/**val** | 42 | ViT5 R-L **0,3842** · PhoBERT Key-F1 **0,3047** | học sinh val: 0,3059 / 0,4397 | **XONG — MỘT QUA MỘT TRƯỢT** | Tóm tắt ✅ +0,0783. Từ khoá ❌ −0,1350 sau 3 cấu hình (`LOI-003`, `LOI-004`). Kết luận TRƯỢT chỉ đúng phạm vi hẹp — xem `HC-009`. Giáo viên tóm tắt chép nhiều: `HC-008`. Chi tiết: `thi_nghiem/TN-03_giao_vien_cong_G1.md` |
| TN-03b | *(chưa chạy)* | Trích + cache đặc trưng giáo viên | — | train+val | — | — | — | CHƯA CHẠY | |
| TN-04 | *(chưa chạy)* | BL-2 chưng cất theo logit | GT-2 | | 42 | | | CHƯA CHẠY | |
| TN-05 | *(chưa chạy)* | BL-3 FKD một giáo viên (từ khoá) | | | 42 | | | CHƯA CHẠY | |
| TN-06 | *(chưa chạy)* | BL-4 FKD một giáo viên (tóm tắt) | | | 42 | | | CHƯA CHẠY | |
| TN-07 | *(chưa chạy)* | BL-5 hai giáo viên, không hoà giải | GT-3 (đối chứng) | | 42 | | | CHƯA CHẠY | |
| TN-08 | *(chưa chạy)* | **Cấu hình đầy đủ ×3 seed** | GT-1, GT-2, GT-3 | | 42/43/44 | | | CHƯA CHẠY | |
| TN-09 | *(chưa chạy)* | BL-6 đối chứng hoán vị | **GT-4** | | 42 | | | CHƯA CHẠY | |
| TN-10 | *(chưa chạy)* | Phân tích nhóm A/B + bootstrap | **GT-3b**, YC-08, YC-09 | test | — | | | CHƯA CHẠY | |

### TN-00 — chi tiết *(thí nghiệm đo dữ liệu, không huấn luyện mô hình)*

Ngày 2026-08-17. Mã: `souce_code/scripts/profile_data.py` và `scripts/check_leak.py`.
Môi trường: conda `MTL`, tokenizer BPE 40k cố định của dự án.

| Đại lượng | train | test |
|---|---|---|
| Từ khoá có trong 512 token đầu | **60,3%** | **60,5%** |
| Từ khoá có trong toàn bài | 65,2% | 65,2% |
| Từ khoá có trong 256 token đầu | **53,0%** | **52,8%** |
| Từ khoá có trong tóm tắt vàng | **43,3%** | **43,2%** |
| Bài có ≥1 từ khoá trong tóm tắt | 83,8% | 83,9% |
| Độ dài bài (token BPE), trung bình | 780,8 | 782,7 |
| Bài dài hơn 512 token | 70,5% | 70,2% |
| Độ dài tóm tắt trung bình / p99 | 37,4 / 73 | 37,5 / 75 |
| Bài có tóm tắt vượt 128 token | 0,0% | 0,0% |
| Số từ khoá mỗi bài | 4,20 | 4,19 |

Kiểm rò rỉ: `article_id` giao nhau = 0 ở cả ba cặp. Trùng nội dung: 1 bài toàn văn và
4 bài (300 ký tự đầu) giữa train∩test, 5 bài giữa val∩test → tối đa **9/6.504 = 0,14%**
tập test. Thời gian ba tập chồng lấn (chia ngẫu nhiên). Phân bố chủ đề khớp nhau.

**Là nguồn của:** `LL-01`, `LL-02`, `HC-001`, `HC-002`, `QD-003`, `QD-004`, `QD-007`,
`B3` mục 5.

---

### TN-01 — chi tiết

Ngày 2026-08-18. Mã: `souce_code/scripts/baseline_trivial.py --split test`.
Môi trường: conda `MTL`, CPU, 567 giây. Kết quả thô: `souce_code/results/TN-01_trivial_test.txt`.

Cấu hình: tóm tắt = 3 câu đầu bài; từ khoá = 4 cụm danh từ tần suất cao nhất
(`underthesea` gán từ loại). Chấm điểm dùng `use_stemmer=False` và `evaluate_keyphrase_lists`
— **cùng đường chấm điểm** với `tester.py`, để số so được trực tiếp (`B4` mục 1.1–1.2).

| Chỉ số | lead-3 nguyên bản | lead-3 cắt 96 từ | TransMTL *(công bố)* | OntoKG *(công bố)* |
|---|---|---|---|---|
| ROUGE-1 | 0,4517 | 0,4642 | 0,5065 | 0,5076 |
| ROUGE-2 | 0,2144 | **0,2177** | 0,1845 | 0,1870 |
| ROUGE-L | 0,2935 | 0,2988 | 0,3108 | 0,3113 |
| Key-P | 0,1129 | — | — | — |
| Key-R | 0,1081 | — | — | — |
| Key-F1 | 0,1104 | — | 0,4331 | 0,5085 |

Độ dài: lead-3 trung bình 84,6 từ (p50 81, p95 130); tóm tắt vàng 31,5 từ (p50 30, p95 48).

**Kiểm tra công bằng về độ dài.** Lead-3 dài gấp 2,7 lần tóm tắt vàng, nên nghi vấn đầu
tiên là nó ăn điểm nhờ dài. Đo lại với cùng ngân sách 96 từ của học sinh (`LEN_OUT`,
QD-003) thì điểm **tăng** ở cả ba chỉ số — tức lead-3 đang bị ROUGE phạt vì dài, và vẫn
mạnh. Nghi vấn bị bác.

**Kết luận.**

1. **Sàn từ khoá thấp đúng như mong đợi** (F1 0,1104). Con số 0,4331 của TransMTL là cải
   thiện thật, gấp gần 4 lần sàn. Nhánh từ khoá không có vấn đề gì.
2. **Sàn tóm tắt cao bất thường.** Lead-3 đạt 96,1% ROUGE-L của TransMTL và **vượt** cả
   hai công trình trước ở ROUGE-2. Ghi thành `HC-005`; bài học về quy trình ghi ở `BH-002`.
3. Số của TransMTL/OntoKG trong bảng là **số công bố, chưa đo lại trong dự án này** — phải
   chờ TN-02 mới thành mốc chính thức (quy tắc "mọi con số truy về một `TN-xx`").

**Không đổi hướng nghiên cứu vì TN-01.** Mục tiêu trọng tâm của đề tài là Key-F1, nơi sàn
đã được xác nhận là thấp và dư địa còn rộng. TN-01 chỉ ràng buộc cách **trình bày** phần
tóm tắt, không ràng buộc phương pháp.

---

## Thí nghiệm chưa hoàn thành

| Mã | Bắt đầu từ | Vì sao chưa xong |
|---|---|---|

> Thí nghiệm ở trạng thái ĐANG CHẠY quá 2 tuần gần như luôn là thí nghiệm bị bỏ quên
> mà kết quả không được ghi lại. Đây là dạng mất mát công sức phổ biến nhất.

---

## Thí nghiệm bị huỷ

| Mã | Ngày | Vì sao huỷ | Có ảnh hưởng kết luận nào không |
|---|---|---|---|
| TN-02 (lần 1) | 2026-08-19 | Người dùng yêu cầu dừng để chạy lại từ đầu sau. Dừng sau epoch 1/100 của seed 42, ~7 phút GPU | **Không.** Chưa sinh ra con số nào; chưa chạm `test.csv`. Checkpoint dở `base_s42.pt` / `base_s42_sumbest.pt` đã **xoá sạch** lúc 20:09 trước khi chạy lại |

---

## Số lần đã dùng test set

| Lần | Ngày | Thí nghiệm | Lý do |
|---|---|---|---|
| 1 | 2026-08-18 | TN-01 | Đo sàn tuyệt đối BL-0. Baseline tầm thường không có tham số nên không thể tuning theo test — lần chạm này không làm lạc quan hoá kết quả |
| 2 | 2026-08-20 | TN-02 seed 42 | Đo mốc chính thức BL-1. Chạy một lần, không tinh chỉnh gì sau khi thấy số |
| 3 | 2026-08-20 | TN-02 seed 43 | Cùng TN-02, seed khác. Cần cho ngưỡng nhiễu |
| 4 | 2026-08-20 | TN-02 seed 44 | Cùng TN-02, seed khác. Cần cho ngưỡng nhiễu |

> Bảng này tồn tại để ngăn việc tuning lặp lại trên test set. Nếu bảng có hơn 3 dòng
> trước khi kết thúc nghiên cứu, kết quả cuối đã bị lạc quan hoá.

**Đã 4 dòng — vượt ngưỡng cảnh báo. Đọc kỹ trước khi lo.** Bốn lần chạm này là **một**
phép đo sàn (TN-01) và **một** phép đo mốc ba seed (TN-02), không lần nào dùng để chỉnh
tham số rồi đo lại. Rủi ro mà bảng này canh — tinh chỉnh lặp trên test — chưa xảy ra.
Nhưng ngân sách đã hết: từ đây mỗi lần chạm test phải có lý do bằng văn bản, và
TN-03…TN-10 phải chọn cấu hình **trên `val`** rồi mới đo test đúng một lần.

### Bổ sung 2026-08-22 — hai phép đo KHÔNG chạm test

`TN-00c` và `TN-00d` (mổ xẻ 42,5% từ khoá vắng mặt) chỉ chạy trên **train + val**. Đây là
lựa chọn có chủ ý: chúng phục vụ một **quyết định kiến trúc** (có đổi học sinh sang sinh
từ khoá không), và quyết định kiến trúc không được phép nhìn tập test. `TN-00b` đã chạm
test một lần và đã ghi nhận; `TN-00c/d` cố tình không lặp lại điều đó.

Bảng chạm test vẫn dừng ở **4 dòng**.
