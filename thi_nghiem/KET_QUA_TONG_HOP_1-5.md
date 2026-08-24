# Kết quả tổng hợp 1–5 — học sinh và giáo viên, hai nhánh, hai tập, ba thước đo

**Ngày:** 2026-08-24 · **Script:** `scripts/tong_hop_ket_qua.py`, `scripts/eval_stage1_full.py --split test`
**Log:** `logs/hang_doi.log` · **Dự đoán:** `results/preds_base_s4*{,_VAL}.pkl`,
`results/TN-04_du_doan_tung_bai{,_test}.pkl`

Mọi con số dưới đây do **cùng một hàm đo** tính ra, trên **cùng một tập**, từ file dự đoán
lưu sẵn. Không có số nào suy ra bằng lập luận.

---

## Định nghĩa hai thước đo

| | nhãn vàng dùng để chấm | `val` | `test` |
|---|---|---|---|
| **ĐẦY ĐỦ** (đúng) | `cleaned_keywords` trong CSV | 27 376 cụm | 27 174 cụm |
| **BIOES** (có lỗi `LOI-012`) | giải mã ngược từ nhãn BIOES | 2 522 cụm | 2 463 cụm |

Tập BIOES **giống hệt nhau ở cả 3 seed** — nó do `data.py` sinh ra tất định. Nó chỉ giữ được
**9,1–9,2%** nhãn vàng, và trong đó **33,2%** là chuỗi dính dấu câu (`texas.`, `(hpv)`)
**không tồn tại** trong nhãn gốc.

---

## KẾT QUẢ 1 — Nhánh TÓM TẮT (ROUGE-L)

| mô hình | `val` | `test` |
|---|---|---|
| Học sinh seed 42 | 0,3124 | 0,3124 |
| Học sinh seed 43 | 0,3032 | 0,3016 |
| Học sinh seed 44 | 0,3022 | 0,3028 |
| **Học sinh — TB** | **0,3059** | **0,3056** |
| ViT5 | 0,3915 | 0,3905 |
| **BARTpho** | **0,3956** | **0,3949** |
| | | **+0,0893** so với học sinh |

Nhánh này **không bị `LOI-012` đụng tới**. Bốn số của giáo viên chênh nhau tối đa `0,0010`
giữa `val` và `test` — dưới ngưỡng nhiễu `0,0059` rất nhiều. **BARTpho là giáo viên tóm tắt.**

---

## KẾT QUẢ 2 — Nhánh TỪ KHOÁ, `val`, nhãn vàng ĐẦY ĐỦ (27 376 cụm)

| mô hình | F1 | cụm phát ra | cụm ĐÚNG THẬT |
|---|---|---|---|
| Học sinh s42 | 0,0472 | 1 371 | 678 |
| Học sinh s43 | 0,0482 | 1 375 | 693 |
| Học sinh s44 | 0,0479 | 1 454 | 691 |
| **Học sinh — TB** | **0,0478** | | |
| Học sinh — TB, *bỏ dấu câu cho công bằng* | **0,0616** | | |
| **ViT5** | **0,3841** | 22 382 | **9 555** |
| BARTpho | 0,3779 | 24 014 | 9 709 |

---

## KẾT QUẢ 3 — Nhánh TỪ KHOÁ, `test`, thước đo BIOES CÓ LỖI (2 463 cụm)

Thước đo mà bài cũ đã dùng. Giữ lại để đối chiếu với `TransMTL_v2` đã công bố.

| mô hình | F1 |
|---|---|
| Học sinh s42 | 0,4297 |
| Học sinh s43 | 0,4370 |
| Học sinh s44 | 0,4467 |
| **Học sinh — TB** | **0,4378** |
| *(số đã công bố của TransMTL_v2)* | *0,4331* |
| **ViT5** | **0,0816** |
| BARTpho | 0,0784 |

Số công bố `0,4331` **nằm gọn trong dải** `0,4297–0,4467` tôi tái tạo → xác nhận nó sinh ra
từ chính đường tính này.

---

## KẾT QUẢ 4 — Nhánh TỪ KHOÁ, `test`, nhãn vàng ĐẦY ĐỦ (27 174 cụm)

| mô hình | F1 | cụm phát ra | cụm ĐÚNG THẬT | cụm đúng bị tính SAI ở thước đo cũ |
|---|---|---|---|---|
| Học sinh s42 | 0,0453 | 1 335 | 646 | 48 |
| Học sinh s43 | 0,0475 | 1 400 | 678 | 55 |
| Học sinh s44 | 0,0468 | 1 419 | 669 | 43 |
| **Học sinh — TB** | **0,0465** | | | |
| Học sinh — TB, *bỏ dấu câu* | **0,0613** | | | |
| **ViT5** | **0,3976** | 22 502 | **9 875** | **8 862** |
| BARTpho | 0,3890 | 23 926 | 9 940 | 8 907 |

---

## Bảng then chốt cho bài báo — cùng mô hình, cùng tập `test`, đổi thước đo

| | thước đo CŨ (2 463) | thước đo ĐÚNG (27 174) | cụm đúng thật |
|---|---|---|---|
| TransMTL_v2 (công bố) | 0,4331 | — | — |
| TransMTL_v2 (chạy lại, TB) | **0,4378** | **0,0613** | 646–678 |
| ViT5 (giáo viên) | **0,0816** | **0,3976** | **9 875** |

**Đọc theo hàng:** đổi thước đo làm học sinh **rơi 7,1 lần** và giáo viên **tăng 4,9 lần**.

**Đọc theo cột:** dưới thước đo cũ, một mô hình tìm đúng **9 875** cụm bị chấm `0,0816`, còn
mô hình tìm đúng **663** cụm được chấm `0,4378`. **Giáo viên tìm đúng nhiều hơn 14,9 lần mà
điểm thấp hơn 5,4 lần.**

Một thước đo cho ra kết quả như vậy tự nó bác bỏ chính nó — không cần lập luận thêm.

**Cơ chế:** `8 862` cụm **đúng thật** của ViT5 bị tính là **sai** chỉ vì nằm ngoài tập 2 463
cụm. Con số đó ở học sinh là **48**. Vì `P = khớp / số cụm phát ra`, thu tập vàng nhỏ đi
11 lần mà không đổi dự đoán thì mô hình nào phát ra nhiều cụm sẽ bị huỷ hoại precision. Học
sinh phát ra 0,21 cụm/bài nên gần như không hề hấn; giáo viên phát ra 3,5 cụm/bài nên sập.

---

## Kết luận trạng thái Stage 1

| nhiệm vụ | giáo viên | học sinh | chênh trên `test` | cổng |
|---|---|---|---|---|
| Tóm tắt | BARTpho 0,3949 | 0,3056 | **+0,0893** | ✅ |
| Từ khoá | ViT5 0,3976 | 0,0613 | **+0,3363** | ✅ |

Cùng phân công như trên `val` (BARTpho→tóm tắt, ViT5→từ khoá) — **phân ly kép giữ nguyên
trên cả hai tập**.

Trước khi sửa `LOI-012`, nhánh từ khoá bị báo là **trượt `−0,049`**. Sau khi sửa, nó **vượt
`+0,336`**. Toàn bộ động lực của bước 2 (học chéo để lấp khoảng cách) dựa trên một khoảng
cách **không có thật**.

## KẾT QUẢ 5 — đang chạy

Đánh giá lại học sinh bằng nhãn **đã sửa** `LOI-012`. Lưu ý diễn giải: checkpoint **không
đổi** (vẫn huấn luyện trên nhãn hỏng), chỉ nhãn vàng đem chấm là đổi. Con số sẽ **thấp** —
đó chính là thước đo mức thiệt hại mà lỗi gây ra cho khâu huấn luyện.
