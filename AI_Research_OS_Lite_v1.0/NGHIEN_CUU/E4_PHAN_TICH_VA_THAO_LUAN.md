> **🟪 E — VẬT LIỆU BÀI BÁO** · Claude tổng hợp từ `C_` và `D_` · Bạn dùng khi viết bài · Mọi con số phải truy được về một `TN-xx`

# E4 — PHÂN TÍCH VÀ THẢO LUẬN

Bảng kết quả cho biết *cái gì*. Mục này trả lời *vì sao* — và đó là phần phân biệt một
báo cáo với một bài báo.

Nguyên liệu chính lấy từ `E1_SO_TAY_LAP_LUAN.md` (nhãn `RESULT`, `ABLATION`, `DISCUSSION`).

---

## 1. Kết quả chính nói lên điều gì

| Quan sát | Diễn giải | Mức độ chắc chắn | Bằng chứng |
|---|---|---|---|
| | | ĐO ĐƯỢC / SUY RA / PHỎNG ĐOÁN | `TN-xx` |

> Ba mức này phải phân biệt rõ trong bài báo. Trình bày một suy đoán bằng giọng của
> một phép đo là dạng phóng đại phổ biến nhất trong viết khoa học.

---

## 2. Vì sao phương pháp hiệu quả *(nếu hiệu quả)*
*Cơ chế, không phải mô tả lại bảng số.*

---

## 3. Ở đâu phương pháp không hiệu quả
*Mục này làm bài báo mạnh lên, không phải yếu đi. Người phản biện tin một bài báo tự
nêu được giới hạn của mình.*

| Trường hợp | Biểu hiện | Vì sao | Bằng chứng |
|---|---|---|---|

---

## 4. Phân tích lỗi

| Nhóm lỗi | Tỷ lệ | Ví dụ | Nguyên nhân | Có sửa được không |
|---|---|---|---|---|

---

## 5. Ablation nói lên điều gì

| Cấu hình | Chênh lệch | Diễn giải | Có khớp số tham số không |
|---|---|---|---|

**Chênh lệch nào thực sự do thành phần, chênh lệch nào chỉ do số tham số?**

> Bỏ một mô-đun luôn làm giảm số tham số. Nếu không khớp lại, phần chênh lệch bị gán
> nhầm cho ý tưởng. Người phản biện kiểm tra mục này đầu tiên.

---

## 6. Kết quả bất ngờ

| Bất ngờ | Kỳ vọng ban đầu | Thực tế | Giải thích |
|---|---|---|---|

---

## 7. So sánh với các nghiên cứu khác

| `TL-xx` | Kết quả họ báo | Kết quả ta | So sánh trực tiếp được không | Nếu khác, vì sao |
|---|---|---|---|---|

---

## 8. Điều kết quả này KHÔNG chứng minh
*Viết trước khi viết phần kết luận. Nó giữ cho phần kết luận trung thực.*

---

## Vì sao chưng cất nhánh từ khoá có thể **không thể** giúp — lập luận cấu trúc

*(Ghi 2026-08-23, sau TN-04. Đây là lập luận, không phải kết quả đo.)*

Tách khoảng cách giáo viên–học sinh theo hai nhóm nhãn vàng cho một bức tranh mà con số
tổng hợp che mất:

| | nhóm CÓ SẴN (57,3%) | nhóm VẮNG (42,7%) |
|---|---|---|
| Học sinh (BIOES) | **0,6063** | **0,0000** — không thể, do cấu trúc |
| Giáo viên tốt nhất (sinh) | ~0,47–0,49 | ~0,22 |

Ghép hai dòng đó lại thì ra một kết luận khó chịu:

1. Ở nhóm **CÓ SẴN**, giáo viên **kém hơn** học sinh khoảng `0,12`. Chưng cất ở đây là
   **dạy xuống**.
2. Ở nhóm **VẮNG**, giáo viên hơn tuyệt đối — nhưng học sinh là bộ gán nhãn BIOES, nó
   **không thể xuất ra** cụm không tồn tại dưới dạng dãy từ liên tiếp, **bất kể biểu diễn
   của nó tốt đến đâu**.

Nghĩa là: **thứ duy nhất giáo viên có để cho, học sinh không có cách nào nhận.** Và thứ học
sinh có thể nhận thì giáo viên lại kém hơn.

Điều này khác với "chưa tìm được giáo viên đủ tốt". Tám cấu hình đã thử đều thất bại, nhưng
lập luận trên nói rằng ngay cả một giáo viên **tốt hơn** cũng chỉ chuyển được lợi thế qua
nhóm CÓ SẴN — nơi học sinh đã ở `76%` của trần kiến trúc (`HC-010`).

### Giới hạn của lập luận này — phải nêu trong bài báo

Lập luận trên so **chất lượng đầu ra**, trong khi `QD-008` chưng cất **đặc trưng encoder**.
Một giáo viên có đầu ra kém vẫn có thể có biểu diễn tốt hơn: đầu ra kém có thể do bộ giải
mã, không do encoder. Cổng G1 (`YC-12`) dùng chất lượng đầu ra làm **đại diện** cho chất
lượng biểu diễn — đó là một giả định của dự án, không phải một định lý.

Vậy phát biểu chặt là: *dưới giả định của cổng G1, giáo viên từ khoá không có gì để cho.*
Nếu muốn bác bỏ, phải đo trực tiếp chất lượng biểu diễn — ví dụ probing encoder của giáo
viên bằng một đầu BIOES tuyến tính và so với encoder của học sinh. Phép thử đó **rẻ hơn
nhiều** so với một vòng chưng cất đầy đủ, và nó là cách duy nhất tách được hai giả thuyết.

### Hệ quả cho quyết định

- Nếu probing cho thấy encoder giáo viên **tốt hơn**: cổng G1 đang loại nhầm, phải sửa cổng.
- Nếu encoder giáo viên **không tốt hơn**: nhánh từ khoá đóng lại, và đó là kết quả âm tính
  có bằng chứng dày (8 cấu hình, 4 họ mô hình, 2 mô thức, cộng phân tích trần).

Cả hai đường đều cho một đóng góp viết được. Đường thứ hai còn trung thực hơn phần lớn
những gì được công bố về chưng cất tri thức.

---

## KẾT QUẢ probe encoder — tiền đề của cổng G1 sai

**Ngày:** 2026-08-23 · **Script:** `scripts/probe_encoder.py` · 5 000 train / 2 000 val,
3 epoch, đầu BIOES tuyến tính trên encoder **đóng băng**, đặc trưng **đã chuẩn hoá** theo
từng chiều (`LOI-007` — không chuẩn hoá thì đo biên độ chứ không đo thông tin).

| hệ | số chiều | F1 | sàn ngẫu nhiên | khớp chiều? | **mức tăng trên sàn** |
|---|---|---|---|---|---|
| ViT5-base | 768 | 0,2889 | 0,0535 (768) | ✓ | **+0,2354** |
| BARTpho | **1024** | 0,2945 | 0,0535 (768) | **✗** | +0,2410 *(xem cảnh báo)* |
| TransMTL trước MMoE | 300 | 0,1147 | 0,0398 (300) | ✓ | +0,0749 |
| **TransMTL sau MMoE** ← điểm FKD gắn | 300 | 0,0950 | 0,0398 (300) | ✓ | **+0,0552** |

> **Cảnh báo — hàng BARTpho chưa khớp chiều (`LOI-008`).** BARTpho là **1024** chiều, nhưng
> sàn ngẫu nhiên 1024 **chưa được đo**; `0,0535` là sàn 768 của ViT5. Sàn tăng theo số chiều
> (300 → `0,0398`, 768 → `0,0535`), nên sàn 1024 nhiều khả năng **cao hơn** `0,0535` và
> `+0,2410` là **nói quá**. Không dùng hàng này để suy luận cho tới khi đo xong sàn 1024.
> Mọi kết luận dưới đây do đó dựa trên **ViT5-base**, hàng duy nhất khớp chiều với sàn của nó.

So `F1` tuyệt đối giữa 768 và 300 chiều là vô nghĩa; đại lượng so được là **mức tăng trên
sàn ngẫu nhiên cùng số chiều**, vì nó khử phần "đầu tuyến tính học được gì trên đặc trưng
bất kỳ". Hai sàn có biên độ khác nhau thật (std theo chiều `~0,53` so với `~0,93`), nên phép
khử này không phải hình thức.

**Tại đúng điểm FKD gắn vào, đặc trưng giáo viên giàu hơn 4,3 lần**
(`+0,2354` so với `+0,0552`, dùng ViT5 vì đó là phép so khớp chiều).

### Điều này bác bỏ tiền đề của cổng G1

`YC-12` dựng cổng G1 trên giả định: **chất lượng đầu ra đại diện cho chất lượng biểu diễn.**
Đo được điều ngược lại:

| | đầu ra (Key-F1 trên val) | biểu diễn (mức tăng trên sàn) |
|---|---|---|
| ViT5-base (giáo viên từ khoá được chọn) | 0,3841 | **+0,2354** |
| Học sinh | **0,4331** | +0,0552 |

Cả hai cột đều là **cùng một mô hình** ViT5 — bảng cũ trộn Key-F1 của ViT5 với mức tăng
probe của BARTpho, đã sửa (`LOI-008`).

Giáo viên cho đầu ra **kém hơn** nhưng biểu diễn **giàu hơn 4,3 lần**. Cổng G1 **đang loại
nhầm** — nó loại một giáo viên vẫn còn thứ để cho.

Phép đo này liên quan trực tiếp chứ không phải một đại lượng chọn cho tiện: lớp chiếu của
FKD là `nn.Linear(d_model, teacher_dim_key)` (`fkd/trainer.py:131`), nên **khả năng đọc
được bằng phép tuyến tính** đúng là thứ thiết kế chưng cất này phụ thuộc vào.

### Hai thiên lệch, ngược chiều — phải nêu cả hai

**Thiên VỀ học sinh:** encoder của nó đã huấn luyện 100 epoch với đúng một đầu BIOES + CRF.
Giáo viên thắng dù bị thiệt → bằng chứng mạnh hơn con số thể hiện.

**Thiên CHỐNG học sinh:** nó đạt Key-F1 `0,4331` từ **chính** `branch_key` này bằng đầu
riêng, trong khi probe tuyến tính mới chỉ moi ra `0,0950` — gấp **4,6 lần**. Probe hạ thấp
học sinh rất nhiều, vì thông tin trong `branch_key` được mã hoá theo hướng mà chỉ đầu đã
huấn luyện cùng nó mới đọc được.

Nêu một thiên lệch mà giấu thiên lệch kia là chọn lọc bằng chứng. Phát biểu chặt nhất mà
phép thử cho phép **không** phải *"encoder giáo viên tốt hơn"*, mà là:

> *Đặc trưng giáo viên mang thông tin từ khoá **đọc được bằng phép tuyến tính** nhiều hơn
> hẳn tại đúng điểm mà FKD gắn vào, và lớp chiếu của FKD là tuyến tính.*

### Nhưng "có thứ để cho" không đồng nghĩa "cho được"

`HC-013`: `branch_key` gần như bất biến theo từ (std giữa các từ `0,0203` so với `0,6398`
trước MMoE), và `final_key_proj` + CRF đã tinh chỉnh 100 epoch cho đúng chế độ đó. Ép một
phép chiếu tuyến tính của nó khớp đặc trưng giáo viên biến thiên mạnh **buộc** `branch_key`
phải đổi bản chất, không phải tinh chỉnh nó.

Hai kết quả cộng lại cho một tình huống **thật sự chưa xác định**:

- Giáo viên **có** thứ để cho (probe: giàu hơn 4,3 lần).
- Cho nó **có thể phá** thứ đang chạy (`HC-013` + `HC-006`: `RESCUE` đã phải cứu 2–12 lần
  mỗi lần chạy ngay cả khi **không** chưng cất).

Chỉ `TN-06` phân xử được. **Hai đại lượng quan sát ghi trước:**
1. `std` giữa các từ của `branch_key` theo epoch — chưng cất **phải** làm nó tăng; nếu không
   thì mất mát chưng cất không thực sự tác động.
2. Số lần `RESCUE` kích hoạt so với baseline (2 / 12 / 5 tuỳ seed). Nhiều hơn hẳn → khả năng
   thứ hai đang xảy ra, và ta biết ngay chứ không phải suy từ Key-F1 cuối.

### Hệ quả cho quyết định

Trước probe, khuyến nghị là **đóng nhánh từ khoá** (kết quả âm tính, 8 cấu hình). Sau probe,
khuyến nghị đổi: **chạy `TN-06`**, vì cổng G1 loại nó dựa trên một tiền đề đã được đo là sai.

Đây là đổi ý dựa trên bằng chứng mới, và bằng chứng đó rẻ (~1 giờ GPU) so với thứ nó thay
đổi (một nhánh của bài báo).
