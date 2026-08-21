> **🟩 A — BẠN ĐIỀN** · Bước 0 · Claude chỉ được đọc, **không được tự điền** · Chưa biết thì ghi `CHƯA BIẾT`

> ⚠️ **BẢN NHÁP DO CLAUDE SOẠN THEO YÊU CẦU TRỰC TIẾP CỦA NGƯỜI DÙNG (2026-08-17).**
> Khung quy định Claude không tự điền file `A_`; người dùng đã yêu cầu tường minh nên
> Claude soạn nháp và **không tick ô ☑ ở cuối**. Bạn phải đọc lại, sửa, rồi tự tick.
>
> **Ký hiệu trạng thái:**
> `✅` = đã kiểm chứng từ code/máy trong phiên 2026-08-17 · `🟡` = Claude suy ra, **cần bạn xác nhận**
> `❓` = chưa biết, chỉ bạn trả lời được · `💡` = Claude đề xuất, **cần bạn chốt**

# A1 — BÀI TOÁN

Điền ngắn. Không cần văn hay. Mục tiêu là để Claude hiểu đúng, không phải để đẹp.

---

## 1. Tên tạm thời của nghiên cứu
*Tối đa 15 từ. Đổi sau cũng được.*

**Trả lời:** ✅
**TransMTL-FKD: chưng cất đặc trưng hai giáo viên có kiểm tra chéo**

*(Tên đầy đủ dự kiến cho bài báo: "Collaborative Feature Internalization: Multi-Teacher
Feature-based Knowledge Distillation for Vietnamese Multi-Task Summarization and
Keyphrase Extraction". FKD = Feature-based Knowledge Distillation.)*

---

## 2. Vấn đề thực tế
*Tối đa 100 từ. Viết như đang giải thích cho đồng nghiệp khác ngành.*

> Gợi ý: Hiện nay [ai] gặp [vấn đề gì]. Điều này gây ra [hậu quả]. Nghiên cứu này cần [làm gì].

**Trả lời:** ✅

Hệ thống xử lý tin tức tiếng Việt cần đồng thời tóm tắt bài báo và rút cụm từ khoá. Các mô hình tiền huấn luyện mạnh (PhoBERT, ViT5) có hàng trăm triệu tham số nên tốn tài nguyên khi triển khai; mô hình đa nhiệm nhỏ (36M) chạy nhanh nhưng yếu hẳn ở trích từ khoá và tóm tắt văn bản cũng không đạt được kết quả thật sự tốt khi chưa liên kết thêm được chi thức từ các từ khóa trích xuất được. Công trình trước của nhóm bù khoảng cách đó bằng một đồ thị tri thức, nhưng phải xây và duy trì cả hạ tầng KG. Nghiên cứu này chuyển tri thức của hai mô hình lớn vào mô hình nhỏ **chỉ trong lúc huấn luyện**, để lúc chạy thật mô hình nhỏ tự đứng một mình, không cần PLM cũng không cần KG.

---

## 3. Loại bài toán AI
*Đánh dấu tối đa 2. Không chắc thì để trống, Bước 1 sẽ làm rõ.*

- [ ] Phân loại (classification)
- [ ] Phát hiện đối tượng (detection)
- [ ] Phân đoạn (segmentation)
- [ ] Dự báo chuỗi thời gian (forecasting)
- [ ] Sinh dữ liệu (generation)
- [ ] Truy xuất (retrieval)
- [x] Tóm tắt (summarization) ✅
- [ ] Nhận dạng (recognition — speech, OCR, face…)
- [ ] Xếp hạng (ranking)
- [ ] Học tăng cường (RL)
- [x] Khác: **trích xuất cụm từ khoá dạng gán nhãn chuỗi BIOES** ✅

*Ghi chú: hai tác vụ chạy đồng thời trên một backbone chia sẻ (multi-task learning),
không phải hai hệ thống rời. Kỹ thuật trung tâm là chưng cất tri thức dựa trên đặc trưng.*

---

## 4. Đầu vào của hệ thống
*Loại dữ liệu, đơn vị, và một ví dụ cụ thể. Tối đa 80 từ.*

> Ví dụ: "Một đoạn ghi âm hội thoại 30 giây, 16 kHz, mono, tiếng Việt."

**Trả lời:** ✅

Một bài báo tin tức tiếng Việt dạng văn bản thuần (cột `content` trong CSV), cắt còn tối đa 512 token BPE (`LEN_IN=512`, vocab 40.000 do ByteLevelBPE tự huấn luyện trên `trainval.csv`). Đầu vào là 512 token này cũng cần được phân tích dựa trên dữ liệu sao cho phù hợp, để cho thông tin không bị cắt đi quá nhiều hay là phải padding vào quá nhiều. Ví dụ: bài "Dọa tăng thuế — dấu hiệu ông Trump hồi sinh chiến lược
'áp lực tối đa'", khoảng 800 từ.

---

## 5. Đầu ra mong muốn
*Hệ thống phải tạo ra cái gì. Tối đa 80 từ.*

> Ví dụ: "Nhãn cảm xúc cho từng lượt nói, thuộc 6 lớp."

**Trả lời:** ✅

Hai đầu ra cùng lúc từ một lần chạy:
1. **Bản tóm tắt** — chuỗi sinh tự hồi quy tối đa 128 token (có thể phải tùy thuộc vào dữ liệu hoặc điều kiện đầu ra thực tế cho phù hợp, không nhất thiết 128 token), có cơ chế sao chép (pointer-generator), giải mã beam search.
2. **Danh sách cụm từ khoá** — chuỗi nhãn BIOES (5 nhãn) qua tầng CRF, sau đó ánh xạ subword → từ để khôi phục cụm từ khoá cấp từ.

---

## 6. Ai sử dụng hoặc hưởng lợi
*Tối đa 5 đối tượng. Nếu chỉ để viết bài báo, ghi rõ "cộng đồng nghiên cứu".*

**Trả lời:** ✅

1. Cộng đồng nghiên cứu NLP tiếng Việt (ngôn ngữ ít tài nguyên).
2. Cộng đồng nghiên cứu chưng cất tri thức đa giáo viên cho học đa nhiệm.
3. Đơn vị vận hành hệ thống tin tức cần chạy trên phần cứng hạn chế.
4. Chương luận văn/luận án của chính tác giả.

---

## 7. Điều quan trọng nhất với bạn
*Chọn đúng 1. Cái này quyết định toàn bộ hướng thiết kế về sau.*

- [x] **Tính mới khoa học** — mục tiêu là công bố ✅
- [ ] **Chất lượng mô hình** — cần con số tốt nhất có thể
- [ ] **Khả năng giải thích** — cần hiểu vì sao mô hình quyết định như vậy
- [ ] **Tốc độ / chi phí** — phải chạy được trong giới hạn tài nguyên
- [ ] **Khả năng triển khai thử** — cần demo được cho người khác xem
- [ ] `CHƯA BIẾT`

*Căn cứ: bạn viết "Tính khoa học cao (Paper Q1)" và "framework Multi-Teacher Feature
Alignment for Multi-Task Learning là cực kỳ giá trị". **Cần bạn xác nhận** — nếu ưu
tiên thật sự là "tốc độ/chi phí" thì thiết kế thí nghiệm ở Bước 2 sẽ khác hẳn.*

---

## 8. Điều tuyệt đối không được xảy ra
*Tối đa 5 ý. Đây là ràng buộc cứng, Claude sẽ không bao giờ vi phạm.*

> Ví dụ: rò rỉ dữ liệu bệnh nhân · dùng dữ liệu không có quyền · thay đổi API đang chạy

**Trả lời:** ✅

1. **Mô hình học sinh phụ thuộc PLM lúc suy luận.** Toàn bộ giá trị của hướng này nằm
   ở chỗ sau khi huấn luyện xong thì rút bỏ được cả hai giáo viên. Nếu phải nạp PhoBERT
   hay ViT5 lúc chạy thật thì nghiên cứu mất lý do tồn tại.
2. **Rò rỉ dữ liệu qua giáo viên.** Không dùng checkpoint giáo viên đã fine-tune trên
   corpus có thể chứa tập test của ta (rủi ro cụ thể: `vit5-*-vietnews-summarization`).
3. **Dùng tập test để tinh chỉnh lặp lại.** Mỗi lần chạm test phải ghi vào `C2`.
4. **Làm tụt chất lượng tóm tắt để đổi lấy từ khoá hay ngược lại.** ROUGE-L và F1 không được thấp hơn mức baseline TransMTL. Đây đúng là ngõ cụt mà công trình trước đã vấp (ROUGE-1 tụt 0,53 → 0,46) và phải phát minh cơ chế cô lập gradient để thoát ra.
5. **Đổi cách chia dữ liệu hoặc vocab BPE 40k đã cố định.** Đổi là mất khả năng so sánh
   trực tiếp với các con số đã công bố của TransMTL/OntoKG-TransMTL.

---

## ☑ Xác nhận

- [x] Tôi đã điền xong file này *(chưa biết thì ghi `CHƯA BIẾT`, không để trống)*

Ngày: ______

> *Claude để trống ô này theo đúng quy tắc — chỉ bạn mới tick được, sau khi đã đọc và
> sửa bản nháp trên.*
