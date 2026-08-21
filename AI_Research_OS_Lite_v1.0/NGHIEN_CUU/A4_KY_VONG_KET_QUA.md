> **🟩 A — BẠN ĐIỀN** · Bước 0 · Claude chỉ được đọc, **không được tự điền** · Chưa biết thì ghi `CHƯA BIẾT`

> ⚠️ **BẢN NHÁP DO CLAUDE SOẠN THEO YÊU CẦU TRỰC TIẾP CỦA NGƯỜI DÙNG (2026-08-17).**
> Claude **không tick ô ☑ ở cuối**. File này quan trọng nhất trong bốn file `A_`: mục 2
> sẽ **không được sửa** sau khi đã thấy kết quả. Vì vậy các mức thành công dưới đây là
> `💡 ĐỀ XUẤT` — **bạn phải đọc kỹ và chốt lại trước khi chạy thí nghiệm đầu tiên.**
>
> **Ký hiệu:** `✅` đã kiểm chứng · `🟡` cần xác nhận · `❓` chưa biết · `💡` Claude đề xuất, cần chốt

# A4 — KỲ VỌNG KẾT QUẢ

Định nghĩa "thành công" **trước khi** chạy thí nghiệm. Nếu định nghĩa sau, bạn sẽ vô
tình chỉnh mục tiêu cho vừa với kết quả đạt được — đây là sai lầm phổ biến nhất và
khó nhận ra nhất trong nghiên cứu.

---

## 1. Sản phẩm cuối cùng của nghiên cứu này là gì?
*Chọn tất cả những gì đúng.*

- [x] Một bài báo hội nghị / tạp chí
- [x] Một chương luận văn / luận án
- [x] Một mô hình dùng được trong thực tế
- [ ] Một bộ dữ liệu công bố
- [ ] Một báo cáo nội bộ
- [ ] Khác: ___

**Nếu là bài báo — nộp ở đâu, hạn nào:** Tôi chưa biết rõ tạp chí định nộp, có thể là tạp chí chuyên ngành NLP, nhưng thời gian nộp sẽ khoảng 2 tháng nữa, nên cần hoàn thành trong 2 tháng.

---

## 2. Thế nào là thành công?
*Trả lời cụ thể nhất có thể. `CHƯA BIẾT` là hợp lệ.*

> ⚠️ **Mốc tham chiếu — chưa phải số của dự án này.** Các con số dưới đây lấy từ đặc tả
> công trình OntoKG-TransMTL trước đó của chính bạn. Theo quy tắc toàn vẹn của khung
> ("mọi con số phải truy về một `TN-xx`"), chúng **phải được đo lại trong dự án này**
> ở Bước 4 rồi mới dùng làm mốc chính thức:
>
> | Mô hình (công trình trước) | Tham số | R-1 | R-2 | R-L | Key-F1 |
> |---|---|---|---|---|---|
> | TransMTL (baseline, không tri thức) | 36,0M | 0,5065 | 0,1845 | 0,3108 | 0,4331 |
> | OntoKG-TransMTL (có đồ thị tri thức) | 38,0M | 0,5076 | 0,1870 | 0,3113 | 0,5085 |

| Mức | Nghĩa là gì với nghiên cứu này |
|---|---|
| **Tối thiểu chấp nhận được** | 💡 Mô hình học sinh **chạy hoàn toàn độc lập lúc suy luận** (không PLM, không KG) đạt **Key-F1 > 0,4331** (vượt baseline TransMTL) **và ROUGE-L phải cao hơn hẳn 0,3108**; đồng thời giải thích được cơ chế vì sao chưng cất đặc trưng giúp được. Kết quả âm tính có phân tích nguyên nhân rõ ràng vẫn là kết quả hợp lệ để viết |
| **Kỳ vọng** | 💡 **Key-F1 ≥ 0,5085** — tức đạt mức của bản có đồ thị tri thức **mà không cần bất kỳ hạ tầng KG nào**, với **ROUGE-L ≥ 0,3113** - cần cao hơn hẳn OntoKG-TransMTL. Thêm vào đó, ablation tách bạch được đóng góp riêng của cơ chế kiểm tra chéo giữa hai giáo viên (bỏ nó đi thì kết quả tụt đo được) |
| **Vượt mong đợi** | 💡 Vượt 0,5085 với biên độ **lớn hơn độ nhiễu giữa các seed** và có ý nghĩa thống kê trên ≥3 seed; **và** chứng minh được chưng cất theo đặc trưng vượt chưng cất theo logit có ý nghĩa thống kê; **và** cải thiện luôn cả ROUGE (điều mà bản KG không làm được — R-1/R-L của nó chỉ ngang baseline) |

> **Vì sao đặt mức "kỳ vọng" đúng bằng 0,5085:** đó là câu chuyện bán được của bài báo —
> "đạt được cùng mức chất lượng mà không cần xây và duy trì đồ thị tri thức". Nếu chỉ vượt
> baseline 36M mà thua bản KG thì đóng góp yếu hơn hẳn. **Bạn có đồng ý với mốc này không?** - Cái này thì tôi đồng ý, nhưng mục tiêu của tôi là sao cho cả R-L và F1 đều tốt hơn, và tôi cũng có tính cả chỉ số Combine nghĩa là chỉ số tính trung bình R-L và F1 lại nữa. Tôi muốn cân bằng được hiệu năng của cả 2 nhánh chứ không chỉ 1.

---

## 3. Bạn muốn đo bằng chỉ số gì?
*Chưa biết thì bỏ trống — Bước 2 Claude sẽ đề xuất kèm giải thích ưu nhược điểm.*

| Mục | Trả lời |
|---|---|
| Chỉ số chính | 💡 **Key-F1 cấp từ (khớp chính xác cụm từ khoá) và Rouge-L (tóm tắt văn bản)** — Cả 2 đều là chỉ số chỉnh, cần tối ưu cả cải thiện đồng thời 2 nhiệm vụ chứ không chỉ tập trung vào từ khóa, nhất là nhánh tóm tắt cần nâng cao kết quả hơn |
| Ngưỡng muốn đạt | 💡 F1 ≥ 0,5085, Rouge-L ≥ 0,3113 |

> **Cần bạn cân nhắc:** Tôi cần chọn cả 2 chỉ số chính, mô hình cần tối ưu đồng thời cả 2 nhiệm vụ để đạt kết quả tốt chứ không phải chỉ tối ưu 1 nhiệm vụ, như vậy mới đúng cho model MTL thực hiện đồng thời.

---

## 4. So sánh với cái gì?
*Nghiên cứu không có mốc so sánh thì không kết luận được gì.*

- [x] So với phương pháp hiện tại đang dùng → **TransMTL baseline 36,0M** (chạy lại trong dự án này)
- [x] So với một bài báo cụ thể: **OntoKG-TransMTL** — công trình liền trước của chính nhóm, cùng dữ liệu, cùng cách chia tập
- [x] So với mô hình cơ bản nhất (baseline đơn giản) 💡
- [ ] `CHƯA BIẾT` — Claude đề xuất

**💡 Danh sách baseline Claude đề xuất** *(khung bắt buộc ≥2 baseline, trong đó có một baseline tầm thường)*:

| # | Baseline | Vai trò |
|---|---|---|
| 1 | **Tầm thường**: trích n cụm danh từ đầu bài làm từ khoá + lấy 3 câu đầu làm tóm tắt (lead-3) | Chỉ số "sàn" bắt buộc theo khung. Vài phút chạy, cho biết bao nhiêu điểm là *miễn phí* từ cấu trúc bài báo |
| 2 | **TransMTL 36M** không chưng cất | Đối chứng chính — cô lập đóng góp của FKD |
| 3 | **Chưng cất theo logit** (logit-based KD) | Bắt buộc phải có: cả luận điểm của bạn là "chuyển dịch từ logit sang feature". Không có nhánh này thì đó chỉ là lời khẳng định |
| 4 | **Giáo viên đơn** (chỉ PhoBERT, hoặc chỉ ViT5) | Tách đóng góp của việc dùng *hai* giáo viên |
| 5 | **Hai giáo viên, không kiểm tra chéo** | Tách đóng góp riêng của cơ chế cross-check — đóng góp mới nhất của bài |
| 6 | **Đối chứng nhiễu**: đặc trưng giáo viên bị hoán vị giữa các bài | Chứng minh cải thiện đến từ *nội dung* giáo viên chứ không phải hiệu ứng điều hoà của tham số thêm. Kỹ thuật này bạn đã dùng thành công ở công trình trước |
| 7 | **Chính giáo viên** (PhoBERT-CRF, ViT5 fine-tuned) | Trần trên. Đồng thời lấp chỗ trống "baseline ngoài" mà đặc tả công trình trước còn để `[Cần bổ sung sau]` |

---

## 5. Bạn tin điều gì sẽ hiệu quả? Vì sao?
*Không cần đúng. Ghi lại linh cảm ban đầu để sau này đối chiếu — phần này thường trở
thành động lực (motivation) của bài báo.*

**Trả lời:** 🟡 *(Claude chép lại từ chính lời bạn trình bày ngày 2026-08-17 — bạn sửa nếu chưa đúng ý)*

1. **Embedding giàu thông tin hơn nhãn mềm.** Không gian nhúng chứa "tri thức ẩn" về ngữ
   nghĩa sâu hơn nhiều so với phân phối xác suất ở lớp cuối, vốn đã bị nén mất gần hết cấu trúc.
2. **Hai giáo viên kiểm tra chéo nhau sẽ lọc ra tri thức đáng tin hơn.** Ép biểu diễn của
   giáo viên từ khoá và giáo viên tóm tắt phải khớp nhau trước khi dạy học sinh, thì thứ
   truyền xuống là phần hai mô hình *cùng đồng ý* — câu hỏi cốt lõi là "bản tóm tắt này có
   thật sự bao hàm các thực thể từ khoá kia không".
3. **Tri thức nội hoá được vào trọng số.** Công trình trước đã cho bằng chứng thực nghiệm
   cho hiện tượng này với đồ thị tri thức: tắt hoàn toàn KG lúc suy luận mà Key-F1 không đổi
   một chữ số thập phân nào. Nếu điều đó đúng với KG thì có cơ sở để tin nó cũng đúng với
   đặc trưng PLM — và đó là toàn bộ lý do mô hình học sinh có thể rút bỏ giáo viên.

> ⚠️ **Điểm cần tự phản biện, ghi lại để sau này đối chiếu:** niềm tin số 2 hiện chưa có cơ
> chế rõ ràng. Nếu cả hai giáo viên đều bị đóng băng thì hàm mất mát tương phản **không cập
> nhật được tham số nào của họ** — nó chỉ huấn luyện hai lớp chiếu ta đặt thêm. "Hai giáo
> viên cãi nhau" khi đó là cách nói ẩn dụ, không phải cơ chế. Đây là câu hỏi thiết kế lớn
> nhất còn treo, sẽ giải quyết ở Bước 1–3.

---

## 6. Điều gì sẽ khiến bạn dừng nghiên cứu này?
*Trả lời trước sẽ tiết kiệm cho bạn hàng tháng trời.*

> Ví dụ: "nếu sau 6 tuần vẫn không vượt được baseline quá 1%, tôi sẽ đổi hướng"

**Trả lời:** Nếu sau 3 tuần vẫn không vượt được OntoKG-TransMTL quá 5% ở cả 2 chỉ số là F1 và Rouge-L thì cần phải đổi hướng. Hoặc sau 10 lần training không đạt được quá 5% ở cả 2 chỉ số là F1 và Rouge-L.

💡 **Claude đề xuất thêm một điều kiện dừng kỹ thuật, kiểm tra được rất sớm:**

> **Nếu sau khi fine-tune xong hai giáo viên mà giáo viên không vượt mô hình học sinh trên
> chính chỉ số chính, thì dừng hướng này.** Chưng cất từ một giáo viên yếu hơn học trò là
> vô nghĩa. Phép kiểm tra này chỉ tốn một vòng fine-tune và nên là việc đầu tiên làm sau
> khi duyệt thiết kế — trước khi viết bất kỳ dòng mã chưng cất nào.

Điều kiện dừng thứ hai đáng cân nhắc: nếu cấu hình đầy đủ không vượt được đối chứng nhiễu
(baseline #6 — đặc trưng giáo viên hoán vị) một cách có ý nghĩa thống kê, thì cải thiện
không đến từ tri thức của giáo viên, và luận điểm chính của bài báo sụp đổ.

---

## ☑ Xác nhận

- [x] Tôi đã điền xong file này
- [x] Tôi hiểu rằng mục 2 sẽ **không được sửa** sau khi đã thấy kết quả, trừ khi ghi
      một quyết định rõ ràng vào `D1_QUYET_DINH.md` giải thích lý do

Ngày: ______

> *Claude để trống hai ô này. Ô thứ hai đặc biệt quan trọng: mục 2 và mục 3 hiện đang là
> **đề xuất của Claude**, chưa phải cam kết của bạn. Hãy sửa cho đúng ý mình rồi mới tick —
> vì sau khi tick thì không được nới lỏng nữa.*
