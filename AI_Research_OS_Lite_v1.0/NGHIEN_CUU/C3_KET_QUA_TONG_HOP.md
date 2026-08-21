> **⬜ C — CLAUDE TỰ GHI** · Claude tự cập nhật trong lúc làm việc · Bạn **không cần** đụng vào, chỉ xem khi muốn biết đã làm gì

# C3 — KẾT QUẢ TỔNG HỢP

Bảng chính để nhìn toàn cảnh. Mọi số ở đây phải truy được về một mã `TN-xx` trong `C2`.

---

## Kết quả chính

Hai chỉ số chính ngang hàng theo `QD-006`: **ROUGE-L** và **Key-F1**. Combined là đại
lượng dẫn xuất `(R-L + Key-F1)/2`, không phải chỉ số quyết định.

| Phương pháp | ROUGE-L | Key-F1 | Combined | Chỉ số phụ (R-1 / R-2) | Số seed | Độ lệch (Combined) | Thí nghiệm |
|---|---|---|---|---|---|---|---|
| **BL-0** tầm thường (lead-3, cắt 96 từ) | 0,2988 | 0,1104 | 0,2046 | 0,4642 / **0,2177** | — | — | TN-01 |
| **BL-1** TransMTL baseline | **0,3056** | **0,4378** | 0,3717 | 0,5039 / 0,1716 | 3 | **0,0028** | TN-02 |
| *(tham chiếu ngoài)* TransMTL công bố | 0,3108 | 0,4331 | 0,3720 | 0,5065 / 0,1845 | ? | ? | — |
| *(tham chiếu ngoài)* OntoKG-TransMTL công bố | 0,3113 | 0,5085 | 0,4099 | 0,5076 / 0,1870 | ? | ? | — |
| **BL-7** giáo viên ViT5 *(val)* | **0,3842** | — | — | 0,5797 / 0,2715 | 1 | — | TN-03 |
| **BL-7** giáo viên PhoBERT *(val)* | — | **0,3047** | — | — | 1 | — | TN-03 |
| **Phương pháp đề xuất** | *(chưa chạy)* | | | | | | TN-08 |

> Hai dòng BL-7 đo trên **`val`** (`QD-014`), các dòng còn lại đo trên **`test`** — không
> so trực tiếp được. Để đối chiếu cổng G1: học sinh trên `val` đạt R-L 0,3059 và Key-F1
> 0,4397. Giáo viên tóm tắt **vượt** (+0,0783); giáo viên từ khoá **thua** (−0,1350).

### BL-1 chi tiết từng seed (TN-02)

| Chỉ số | seed 42 | seed 43 | seed 44 | Trung bình | Độ lệch (n−1) | Biên độ |
|---|---|---|---|---|---|---|
| ROUGE-1 | 0,5068 | 0,4992 | 0,5056 | 0,5039 | 0,0041 | 0,0076 |
| ROUGE-2 | 0,1868 | 0,1618 | 0,1661 | 0,1716 | **0,0134** | 0,0250 |
| ROUGE-L | 0,3124 | 0,3016 | 0,3028 | 0,3056 | 0,0059 | 0,0108 |
| Key-P | 0,6112 | 0,6029 | 0,6110 | 0,6084 | 0,0047 | 0,0083 |
| Key-R | 0,3313 | 0,3427 | 0,3520 | 0,3420 | 0,0104 | 0,0207 |
| Key-F1 | 0,4297 | 0,4370 | 0,4467 | 0,4378 | 0,0085 | 0,0170 |
| Combined | 0,3710 | 0,3693 | 0,3748 | 0,3717 | **0,0028** | 0,0055 |
| *(số lần `RESCUE`)* | *2* | *12* | *5* | — | — | — |

### Khoảng cách tới sàn — đọc kỹ trước khi tuyên bố bất cứ điều gì

| Chỉ số | BL-0 sàn | BL-1 trung bình | Chênh |
|---|---|---|---|
| Key-F1 | 0,1104 | 0,4378 | **+296,6%** |
| ROUGE-1 | 0,4642 | 0,5039 | +8,5% |
| ROUGE-L | 0,2988 | 0,3056 | **chỉ +2,3%** |
| ROUGE-2 | **0,2177** | 0,1716 | **−21,2% — BL-1 THUA sàn** |

**Điều kiện so sánh:** cùng `test.csv` 6.504 bài · cùng đường chấm điểm (`use_stemmer=False`,
Key-F1 micro, ROUGE macro) · BL-1 chạy 100 epoch không early-stop, 3 seed · BL-0 không
huấn luyện nên không có seed. Hai dòng "tham chiếu ngoài" **đo ở `LEN_OUT=128`** và
**không truy về `TN-xx` nào trong dự án này** — chỉ dùng để đối chiếu, không dùng để tuyên bố.

> Nếu các dòng chạy dưới điều kiện khác nhau, phải ghi rõ. So sánh chéo điều kiện mà
> không nói là dạng sai sót phổ biến nhất trong bảng kết quả bài báo.

---

## Kết quả ablation

| Cấu hình | Chỉ số chính | Chênh lệch | Số tham số | Bảo vệ đóng góp | Thí nghiệm |
|---|---|---|---|---|---|
| Đầy đủ | | — | | | |
| Bỏ ___ | | | | DG-xx | |

---

## Kết quả tốt nhất hiện tại

| Mục | Giá trị |
|---|---|
| Chỉ số chính | ROUGE-L 0,3056 · Key-F1 0,4378 (trung bình 3 seed) |
| Đạt ở thí nghiệm | TN-02 (BL-1) — đây mới là **mốc baseline**, chưa phải phương pháp đề xuất |
| Commit | `8f66fbb` (HEAD repo `hdtrungoi`; `TransMTL_FKD/` **chưa vào git** — phải commit trước khi số này vào bài báo) |
| Checkpoint lưu ở | `souce_code/checkpoints/base_s{42,43,44}.pt` · dự đoán: `results/preds_base_s{42,43,44}.pkl` |
| Đã tái lập được chưa | **rồi — 2026-08-20.** Ba seed độc lập, độ lệch Combined 0,0028 |

---

## Kết quả âm tính và chưa kết luận được

| Thí nghiệm | Kỳ vọng | Thực tế | Diễn giải |
|---|---|---|---|
| TN-01 vs TN-02 | Mô hình đã huấn luyện hơn hẳn lead-3 ở tóm tắt | ROUGE-L chỉ **+2,3%**; ROUGE-2 **thua sàn 21,2%** | **Kết quả âm tính thật.** Nhánh tóm tắt gần như không vượt được việc chép ba câu đầu. Xem `HC-005`. Không phải lỗi cài đặt — seed 42 tái lập đúng số công bố |
| TN-02, ổn định giữa seed | `RESCUE` hiếm khi kích hoạt | 2 / 12 / 5 lần tuỳ seed | Nhánh CRF của `TransMTL` gốc **không ổn định giữa các seed**. Xem `HC-006` |
| TN-03 cổng G1, nhánh từ khoá | PhoBERT tiền huấn luyện vượt học sinh 35,83M | 0,3047 so với 0,4397 — **thua 0,1350** qua 3 cấu hình | **Kết quả âm tính, nhưng phạm vi hẹp.** Phép so lẫn 4 yếu tố (tiền huấn luyện · CRF · `RESCUE` · 100 so với 5 epoch). Xem `HC-009`. Chưa được dùng làm căn cứ dừng hướng |
| TN-03, chất lượng giáo viên tóm tắt | Giáo viên vừa đúng ROUGE vừa diễn đạt lại tốt | ROUGE-L +0,0783 nhưng n-gram mới chỉ bằng **37%** học sinh | Giáo viên thắng ROUGE nhờ **chép**. Chưng cất từ nó có thể phá tính diễn đạt lại. Xem `HC-008` |

> Mục này phải được điền. Kết quả âm tính là dữ liệu, không phải thất bại — và nó
> thường là phần thú vị nhất của một bài báo trung thực.
