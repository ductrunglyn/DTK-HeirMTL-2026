> **🟦 B — CLAUDE SOẠN → BẠN DUYỆT** · Trạng thái: `NHÁP` → `ĐÃ DUYỆT` · **Chỉ bạn mới được đổi sang ĐÃ DUYỆT**

# B2 — CÂU HỎI NGHIÊN CỨU VÀ GIẢ THUYẾT

Nguồn: `B1` (đã duyệt 2026-08-17), `A4`.
**Mọi giả thuyết ở đây phải được ghi TRƯỚC khi chạy thí nghiệm tương ứng.** Ghi sau khi
thấy kết quả là tự lừa mình.

---

## 1. Câu hỏi nghiên cứu chính

> Chưng cất đặc trưng từ hai giáo viên chuyên biệt, có bước hoà giải hai không gian biểu
> diễn trước khi dạy, có nâng đồng thời ROUGE-L và Key-F1 của mô hình đa nhiệm 36M so với
> chính nó không chưng cất — trong khi mô hình vẫn chạy độc lập lúc suy luận?

## 2. Câu hỏi phụ

| Mã | Câu hỏi | Trả lời bằng |
|---|---|---|
| CH-1 | Chưng cất **đặc trưng** có thật sự hơn chưng cất **logit** trên bài toán này? | `GT-2` |
| CH-2 | Bước hoà giải giữa hai giáo viên có đóng góp riêng, hay hai nhánh chưng cất song song là đủ? | `GT-3` |
| CH-3 | Nếu có đóng góp, nó đến **qua cơ chế nào** — đúng cơ chế ta giả định hay một cơ chế khác? | `GT-3b` |
| CH-4 | Cải thiện đến từ **tri thức** của giáo viên hay từ hiệu ứng điều hoà của tham số thêm? | `GT-4` |
| CH-5 | Trần recall 60,3% có phải giới hạn thật, hay chỉ là ảo ảnh của phép đo khớp chuỗi thô? | `GT-5` |

---

## 3. Giả thuyết

### GT-1 — Giả thuyết chính

> **Nếu** chưng cất đặc trưng từ hai giáo viên chuyên biệt vào hai nhánh tương ứng sau
> MMoE, **thì** Combined trên `test.csv` sẽ **tăng ít nhất +0,038 tuyệt đối** so với
> TransMTL baseline (từ mốc ~0,3720 lên ≥ 0,4099), **bởi vì** biểu diễn ẩn của một mô
> hình 135M–270M tham số đã học trên hàng chục GB văn bản mang cấu trúc ngữ nghĩa — quan
> hệ giữa các thực thể, đâu là câu trung tâm của đoạn — mà một encoder 300 chiều khởi tạo
> từ FastText không thể tự học được chỉ từ 19.513 bài.

| Mục | Nội dung |
|---|---|
| Thí nghiệm | `TN-08` (cấu hình đầy đủ ×3 seed) đối chứng `TN-02` (baseline ×3 seed) |
| Yêu cầu liên quan | `YC-01`, `YC-02`, `YC-03` |
| Trạng thái | CHƯA CHẠY |

**Điều gì sẽ bác bỏ GT-1** *(bất kỳ điều nào)*:
1. ΔCombined ≤ độ lệch chuẩn giữa 3 seed của baseline; **hoặc**
2. Combined tăng nhưng ROUGE-L < sàn hoặc Key-F1 < sàn (chỉ là đánh đổi hai nhánh); **hoặc**
3. Paired bootstrap cho p ≥ 0,05.

---

### GT-2 — Chưng cất đặc trưng hơn chưng cất logit

> **Nếu** thay mất mát chưng cất theo logit bằng chưng cất theo đặc trưng, giữ nguyên mọi
> yếu tố khác (cùng giáo viên, cùng seed, cùng lịch huấn luyện), **thì** Combined sẽ
> **tăng ít nhất +0,010**, **bởi vì** logit ở nhánh từ khoá chỉ là phân phối trên 5 nhãn
> BIOES — toàn bộ hiểu biết của giáo viên bị nén xuống 5 con số mỗi vị trí — trong khi
> vector ẩn 768 chiều giữ được hình học của không gian biểu diễn.

| Mục | Nội dung |
|---|---|
| Thí nghiệm | `TN-08` đối chứng `TN-04` |
| Yêu cầu liên quan | `YC-08` |
| Lập luận nguồn | `LL-03` (hiện độ mạnh **vừa** — đây chính là thí nghiệm nâng nó lên **mạnh** hoặc bác bỏ nó) |

**Điều gì sẽ bác bỏ GT-2**: ΔCombined ≤ 0, hoặc paired bootstrap p ≥ 0,05.

> ⚠️ **Hệ quả nếu bị bác bỏ:** `LL-03` sai, và luận điểm "chuyển dịch từ logit-based sang
> feature-based" — vốn là khung câu chuyện của bài báo — phải viết lại. Đây là kết quả âm
> tính có giá trị công bố, nhưng nó đổi hẳn tiêu đề bài.

---

### GT-3 — Bước hoà giải giữa hai giáo viên có đóng góp riêng

> **Nếu** thêm mất mát hoà giải giữa hai không gian biểu diễn giáo viên, **thì** Combined
> sẽ **tăng ít nhất +0,005** so với cấu hình hai giáo viên chưng cất song song không hoà
> giải, **bởi vì** phần tri thức mà hai giáo viên *cùng đồng ý* đáng tin hơn phần mà chỉ
> một giáo viên khẳng định, và học sinh 36M có dung lượng hạn chế nên cần được ưu tiên
> học phần đáng tin trước.

| Mục | Nội dung |
|---|---|
| Thí nghiệm | `TN-08` đối chứng `TN-07` |
| Yêu cầu liên quan | — (đây là đóng góp mới nhất của bài) |
| Rủi ro liên quan | `RR-03`, `RR-04` |

**Điều gì sẽ bác bỏ GT-3**: ΔCombined ≤ 0, hoặc p ≥ 0,05.

> ⚠️ **Đây là giả thuyết rủi ro nhất của dự án**, vì hai lý do đã biết trước:
> `RR-03` — tiền đề "tóm tắt bao hàm từ khoá" chỉ đúng với 43,3% từ khoá vàng;
> `RR-04` — nếu hai giáo viên đóng băng thì "hoà giải" chỉ huấn luyện các lớp chiếu,
> chưa phải cơ chế tương tác thật. Thiết kế cụ thể chốt ở `B6`.

---

### GT-3b — Kiểm chứng CƠ CHẾ của bước hoà giải ★

> **Nếu** bước hoà giải hoạt động đúng theo cơ chế ta giả định ("bản tóm tắt phải bao hàm
> các thực thể từ khoá"), **thì** lợi ích của nó phải **tập trung ở nhóm bài mà tiền đề
> đúng**: ΔCombined trên nhóm A (bài có ≥1 từ khoá vàng xuất hiện trong tóm tắt vàng —
> 83,8% test) phải **lớn hơn rõ rệt** ΔCombined trên nhóm B (16,2% còn lại).

| Mục | Nội dung |
|---|---|
| Thí nghiệm | `TN-10` — **không cần huấn luyện mới**, chỉ phân tích lại dự đoán của `TN-08` và `TN-07` theo hai nhóm |
| Chi phí | Gần bằng 0 (một script phân tích) |

**Điều gì sẽ bác bỏ cơ chế**: Δ(A) ≈ Δ(B), hoặc Δ(B) > Δ(A).

> ★ **Vì sao giả thuyết này quan trọng hơn vẻ ngoài của nó.** `GT-3` chỉ hỏi "cơ chế có
> giúp không"; `GT-3b` hỏi "**nó giúp có đúng vì lý do ta nói không**". Một kết quả kiểu
> "Combined tăng nhưng mức tăng giống hệt nhau ở cả hai nhóm" nghĩa là cơ chế thật nằm ở
> chỗ khác — có thể chỉ là hiệu ứng điều hoà — và ta phải đi tìm lời giải thích đúng thay
> vì kể một câu chuyện nghe hợp lý nhưng sai. Người phản biện Q1 hỏi đúng câu này.
> Chi phí gần bằng 0, giá trị khoa học cao nhất trong toàn bộ `B2`.

---

### GT-4 — Cải thiện đến từ tri thức giáo viên, không phải từ tham số thêm

> **Nếu** hoán vị đặc trưng giáo viên giữa các bài (bài X được dạy bằng đặc trưng của bài
> Y) trong khi giữ nguyên toàn bộ kiến trúc, số tham số và lịch huấn luyện, **thì**
> Combined sẽ **giảm có ý nghĩa thống kê** so với cấu hình đúng, **bởi vì** nếu cải thiện
> đến từ nội dung tri thức thì tri thức sai bài phải làm hỏng nó.

| Mục | Nội dung |
|---|---|
| Thí nghiệm | `TN-09` đối chứng `TN-08` |
| Yêu cầu liên quan | `YC-09` |

**Điều gì sẽ bác bỏ GT-4**: Combined của cấu hình hoán vị ≈ hoặc ≥ cấu hình đúng.

> ⚠️ **Nếu GT-4 bị bác bỏ thì luận điểm trung tâm của bài báo sụp đổ**, bất kể `GT-1` có
> được ủng hộ hay không: cải thiện khi đó chỉ là hiệu ứng của việc thêm tham số và thêm
> tín hiệu điều hoà, không liên quan gì tới "tri thức của giáo viên". Đây là lý do
> `TN-09` **không được bỏ** dù kết quả `TN-08` có đẹp đến đâu.

---

### GT-5 — Trần recall là giới hạn thật của dữ liệu

> **Nếu** trần recall 60,3% đo được là giới hạn thật, **thì** Key-Recall của **mọi** cấu
> hình trong dự án sẽ **không vượt 0,62**, **bởi vì** mô hình gán nhãn chuỗi chỉ chọn được
> span có sẵn trong đầu vào, không sinh ra được chữ không tồn tại.

| Mục | Nội dung |
|---|---|
| Thí nghiệm | Quan sát trên mọi `TN-xx` có đo Key-Recall |
| Lập luận nguồn | `LL-01`, `HC-001` |

**Điều gì sẽ bác bỏ GT-5**: bất kỳ cấu hình nào đạt Key-Recall > 0,62. Khi đó phép đo trần
bằng khớp chuỗi thô là cận dưới quá lỏng, và **phải đo lại bằng khớp mềm trước khi đưa con
số 60,3% vào bài báo**.

---

## 4. Bảng ánh xạ giả thuyết ↔ thí nghiệm ↔ yêu cầu

| Giả thuyết | Thí nghiệm cần | Đối chứng | Yêu cầu `B1` | Nếu bị bác bỏ thì sao |
|---|---|---|---|---|
| GT-1 | `TN-08` ×3 seed | `TN-02` ×3 seed | YC-01/02/03 | Hướng nghiên cứu thất bại — vẫn công bố được dưới dạng kết quả âm tính có phân tích |
| GT-2 | `TN-08` | `TN-04` | YC-08 | Đổi khung câu chuyện bài báo, `LL-03` bị gỡ |
| GT-3 | `TN-08` | `TN-07` | — | Mất đóng góp mới nhất; bài lùi về "multi-teacher FKD" thông thường |
| GT-3b | `TN-10` (phân tích) | — | — | Cơ chế giải thích sai → phải tìm lời giải thích đúng |
| GT-4 | `TN-09` | `TN-08` | YC-09 | **Luận điểm trung tâm sụp đổ** |
| GT-5 | mọi `TN` | — | — | Phải đo lại trần bằng khớp mềm |

## 5. Thứ tự ưu tiên — thí nghiệm nào có khả năng bác bỏ sớm nhất

Nguyên tắc: chạy trước những thí nghiệm **rẻ** và **có khả năng giết dự án**.

| Ưu tiên | Thí nghiệm | Chi phí | Giết được gì |
|---|---|---|---|
| 1 | `TN-03` — fine-tune giáo viên | vừa | **Giết cả dự án** nếu giáo viên không mạnh hơn học sinh (`YC-12`) |
| 2 | `TN-02` — baseline ×3 seed | cao nhưng bắt buộc | Không giết, nhưng **thiết lập ngưỡng nhiễu** — không có nó thì mọi so sánh sau đều vô nghĩa |
| 3 | `TN-09` — đối chứng hoán vị | 1 lần chạy | Giết luận điểm trung tâm (`GT-4`) |
| 4 | `TN-10` — phân tích cơ chế | ~0 | Giết lời giải thích (`GT-3b`) |

---

## ☑ DUYỆT

- [x] Tôi đã đọc toàn bộ file này
- [x] Các giả thuyết phản ánh đúng điều tôi tin và muốn kiểm chứng
- [x] Tôi chấp nhận các điều kiện bác bỏ ghi ở đây, kể cả khi chúng dẫn tới kết quả âm tính
- [x] **ĐÃ DUYỆT**

Người duyệt: ______ · Ngày: ______
