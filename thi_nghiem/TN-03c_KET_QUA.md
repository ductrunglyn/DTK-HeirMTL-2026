# TN-03c — KẾT QUẢ: giáo viên từ khoá dạng SINH (BARTpho)

**Ngày:** 2026-08-22 · **Bản ghi giả thuyết:** `TN-03c_giao_vien_sinh_tu_khoa.md`
**Log:** `logs/tn03c_key_gen_bartpho.log` · `logs/tn03c_eval_full_toanval.log`

## Quá trình huấn luyện (val, 2 000 bài)

| epoch | Key-F1 | Δ | P | R |
|---|---|---|---|---|
| 1 | 0,2901 | — | 0,3598 | 0,2430 |
| 2 | 0,3347 | +0,0446 | 0,3825 | 0,2974 |
| 3 | 0,3519 | +0,0172 | 0,4158 | 0,3049 |
| 4 | 0,3619 | +0,0100 | 0,3979 | 0,3318 |
| 5 | **0,3642** | +0,0023 | 0,4064 | 0,3300 |

Ràng buộc ghi trước *"nếu đường cong còn dốc ở epoch 5 thì không được kết luận trần"*
**không kích hoạt**: `+0,0023` nhỏ hơn ngưỡng nhiễu 0,0085. Kết luận bão hoà hợp lệ.

## Kết quả cuối, đo lại trên TOÀN BỘ val (6 504 bài)

| hệ | F1 đầy đủ | **F1 nhóm CÓ SẴN** | F1 nhóm VẮNG |
|---|---|---|---|
| Học sinh TransMTL (3 seed) | 0,4398 | **0,6063** | 0,0000 |
| XLM-R large + CRF | 0,3566 | **0,4969** | 0,0000 |
| BARTpho sinh | 0,3662 | **0,4685** | **0,2263** |

BARTpho: P 0,4079 · R 0,3322 · macro-F1 0,3585 · sinh 41,40% cụm vắng.

## Ba dự đoán ghi trước

| # | Dự đoán | Kết quả |
|---|---|---|
| 1 | Recall **cao hơn** XLM-R (0,2696) | ✓ ĐÚNG — 0,3322 (+0,0626) |
| 2 | Precision **thấp hơn** XLM-R (0,5264) | ✓ ĐÚNG — 0,4079 (−0,1185) |
| 3 | Học phát `tin nóng`, **thổi phồng** F1 | ✗ **SAI** — bỏ nhóm thẻ chuyên mục ra, F1 gần như không đổi (0,3642 → 0,3604 ở epoch 5, có epoch còn nhích lên). Mô hình **không** khai thác thẻ. Con số là năng lực thật |

## Ba ngưỡng ghi trước — và vì sao ngưỡng thứ hai không đọc được như đã viết

| Ngưỡng | Đạt? |
|---|---|
| `> 0,4397` → qua cổng G1 | **KHÔNG** (0,3662, −0,0736) |
| `0,3566 < F1 ≤ 0,4397` → "trượt cổng nhưng sinh có dư địa" | rơi vào đây |
| `≤ 0,3566` → sinh vô dụng | không |

**Nhưng chính luật này mắc `LOI-006`.** Nó so `present-F1` (chỉ trên nhãn vàng có sẵn) với
`0,3566` (trên toàn bộ nhãn vàng) — hai mẫu số khác nhau. Luật *thoả* nhưng phép so vô hiệu.

Phép cân đúng cho câu trả lời ngược lại: **ở cùng một trần, gán nhãn thắng sinh 0,0283**
(gấp 3,3 lần ngưỡng nhiễu). "Dư địa" của bộ sinh **chỉ và đúng là nhóm VẮNG** (0,2263),
phần mà bộ gán nhãn bằng 0 vì cấu trúc. Hai chiều gần như triệt tiêu nhau nên chỉ số đầy
đủ ra ngang nhau: `+0,0096`, chỉ hơn ngưỡng nhiễu 1,13 lần → **chưa đủ để gọi là thắng**
(`QD-017` đòi paired bootstrap cho phép so hai giáo viên; chưa chạy).

## Kết luận

**1. Cổng G1 nhánh từ khoá: BARTpho TRƯỢT** (−0,0736). Cùng với XLM-R (−0,0832), đã có hai
họ kiến trúc hoàn toàn khác nhau — gán nhãn và sinh — cùng thua học sinh.

**2. Kiến trúc student: KHÔNG đổi sang sinh.** Ước lượng đã sửa cho ~**0,4246** so với
0,4397 hiện tại (**−0,0151**), và đó là dưới giả định hào phóng rằng mô hình 35,83M không
tiền huấn luyện đạt bằng BARTpho 396M ở nhóm vắng — chính là phần khó nhất. Tiết kiệm
được **~21 giờ GPU** không phải chi.

**3. Nhánh từ khoá CHƯA đóng.** `B6` v2 Stage 1 có bốn ô; mới xong một. **ViT5 × từ khoá
chưa đo.** Không được tuyên bố "không tồn tại giáo viên từ khoá" trước khi đo ô đó.

## Xử lý

- [x] TRƯỢT CỔNG, và "dư địa" đã được truy ra là nhóm VẮNG chứ không phải năng lực tổng thể
