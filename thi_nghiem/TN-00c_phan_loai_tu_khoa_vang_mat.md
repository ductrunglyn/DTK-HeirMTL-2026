# TN-00c / TN-00d — Mổ xẻ 42,5% từ khoá vàng "vắng mặt"

**Ngày:** 2026-08-22 · **Tập đo:** train + val · **KHÔNG chạm test** (`A1` §8)
**Script:** `scripts/measure_absent_type.py`, `scripts/measure_b2_shape.py`
**Kết quả thô:** `results/TN-00c_phan_loai_vang_mat.txt`, `results/TN-00d_hinh_dang_B2.txt`

## Vì sao đo

`TN-00b` đo được: chỉ **57,5%** cụm từ khoá vàng tồn tại dưới dạng **dãy từ liên tiếp**
trong bài — tức 42,5% nằm ngoài tầm với của *mọi* bộ gán nhãn BIOES, kể cả bộ hoàn hảo.

Người dùng hỏi: có nên đổi kiến trúc học sinh sang **sinh** từ khoá để phá trần đó?

Câu hỏi này không trả lời được nếu 42,5% còn là một khối. Nó gộp hai thứ có chi phí giải
quyết chênh nhau hàng bậc:

- **B1** — mọi từ của cụm **đều có** trong bài, chỉ nằm rời rạc hoặc sai thứ tự.
  Bộ giải mã pointer-generator **đã có sẵn** của học sinh chỉ cần copy rồi nối lại.
- **B2** — cụm chứa ít nhất một từ **không hề** xuất hiện trong bài. Phải sinh từ vựng mới.

## Luật quyết định — ghi TRƯỚC khi nhìn số

| B1 | Kết luận |
|---|---|
| ≥ 20 điểm | Đáng chạy thử có kiểm soát |
| 10–20 điểm | Vùng xám |
| < 10 điểm | Trần là ảo — giữ BIOES |

## Kết quả TN-00c

| Phân loại | train | val |
|---|---|---|
| **A.** khớp dãy từ liên tiếp (BIOES làm được) | 57,5% | 57,3% |
| **B.** vắng mặt — tổng | 42,5% | 42,7% |
| **B1.** mọi từ đều có, chỉ nằm rời rạc | **14,4%** | **14,5%** |
| — trong đó đúng thứ tự, chỉ bị chèn giữa | 11,8% | 12,0% |
| **B2.** thiếu ≥1 từ không hề có trong bài | 28,1% | 28,2% |

**Trần theo kiến trúc:**

| Kiến trúc | Trần Recall |
|---|---|
| Gán nhãn BIOES (hiện tại) | 57,5% |
| Sinh, chỉ dùng copy | **71,9%** (+14,4 điểm) |
| Sinh, từ vựng tự do | 100% |

`B1 = 14,4` rơi vào **vùng xám**. Luật được giữ nguyên, không uốn theo số.

## TN-00d — B2 có phải tập nhãn đóng không?

62,8% cụm B2 chỉ thiếu **đúng một** từ, và B2 bị cụm 2 từ chiếm quá bán. Hình dạng đó gợi
ý B2 là **thẻ chuyên mục do biên tập gắn**, không phải khái niệm trừu tượng.

**Cách bác bỏ ghi trước:** nếu top-N phủ được ít khối lượng B2 và đuôi rất dài thì B2
không phải tập nhãn đóng.

**Kết quả — giả thuyết đúng phần đầu, sai phần đuôi:**

| | train | val |
|---|---|---|
| Tỷ lệ lặp của B2 | 2,87 lượt/cụm | 2,31 |
| top-10 chuỗi phủ | **32,0%** khối lượng B2 | 32,1% |
| top-100 chuỗi phủ | 47,3% | 48,1% |
| Cụm xuất hiện **đúng 1 lần** | 79,3% số cụm duy nhất<br>(27,7% khối lượng) | 83,1%<br>(36,0%) |

B2 là **hỗn hợp ba loại**, không phải một:

1. **Thẻ chuyên mục** — `tin nóng` 4 852x, `ý kiến` 772x, `hồ sơ phá án` 226x,
   `dân sinh` 166x, `chính trị xã hội thế giới` 68x. Riêng `tin nóng` = **5,9% toàn bộ
   từ khoá vàng**. Không rút được và cũng không sinh được từ nội dung — đây là bài toán
   **phân loại đa nhãn trên tập nhãn đóng**.
2. **Tên riêng thiếu phần đầu** — `novak djokovic` 111x, `carlos alcaraz` 64x,
   `donald trump` 52x. Bài có "Djokovic" nhưng không có "Novak". Cần một từ điển tên,
   không cần năng lực trừu tượng hoá.
3. **Đuôi dài thật** — 79,3% cụm duy nhất chỉ xuất hiện một lần.

## Hệ quả cho câu hỏi kiến trúc

Hai hướng nhắm vào hai phần khác nhau, chi phí chênh nhau rất xa:

| Hướng | Nhắm vào | Chi phí | Rủi ro |
|---|---|---|---|
| Sinh từ khoá | B1 = 14,4 điểm | đổi kiến trúc, phá `RESCUE` | cao |
| Đầu phân loại nhãn đóng | ~9 điểm ở đầu B2 | một lớp tuyến tính | thấp |

## ⚠ Cảnh báo trung thực — phải ghi vào bài báo

Đầu phân loại nhãn đóng sẽ **làm tăng Key-F1 mà không cải thiện việc trích xuất từ khoá**.
Đoán đúng `tin nóng` không phải năng lực trích xuất; nó là phân loại chuyên mục. Công bố
"cải thiện trích xuất từ khoá" trong khi phần tăng đến từ `tin nóng` là gây hiểu nhầm —
cùng loại lỗi mà `HC-005` đã bắt được ở lead-3.

**Ràng buộc ghi trước:** nếu triển khai hướng này, **bắt buộc** báo cáo Key-F1 ở hai dạng —
có và không có nhóm thẻ chuyên mục — và nêu rõ trong bài.

**Câu hỏi mở:** hai công trình so sánh có tính nhóm thẻ này vào Key-F1 của họ không? Nếu
có, con số của họ cũng chứa cùng phần khối lượng đó. Chưa kiểm được. Ghi vào `E7`.

## Hạn chế

- "Từ" định nghĩa theo `get_word_spans` trên văn bản thô, không tách từ tiếng Việt
  (`QD-009`). Cụm ghép có thể bị phân loại khác nếu dùng bộ tách từ.
- So khớp chính xác sau chuẩn hoá. Không xét biến thể chính tả ngoài `TN-00b` đã đo
  (bỏ dấu chỉ cứu thêm 0,2–0,4%).
- B1 là trần **lý thuyết** của bộ sinh dùng copy; không có gì bảo đảm mô hình 35,83M
  tham số đạt được tỷ lệ 76,5% của trần như bộ gán nhãn hiện đang đạt.
