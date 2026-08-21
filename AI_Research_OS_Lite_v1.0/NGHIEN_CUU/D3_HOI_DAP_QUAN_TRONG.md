> **🟨 D — TRÍ NHỚ** · Claude ghi, bạn xác nhận · **KHÔNG ĐƯỢC XOÁ** · Chỉ thêm mới, không sửa mục cũ

# D3 — HỎI ĐÁP QUAN TRỌNG

Chỉ lưu câu hỏi mà **sẽ có người hỏi lại** — người phản biện, thành viên mới, hoặc
chính bạn sau bốn tháng.

Câu hỏi kiểu *"sao không dùng luôn X?"* thuộc về đây. Chúng sẽ quay lại, và lần sau
bạn sẽ không muốn nghĩ lại từ đầu.

---

## QA-001 — Sao không đưa thẳng embedding của PLM làm đầu vào cho MMoE?

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Ai hỏi | hdtrung (ý tưởng ban đầu), và chắc chắn sẽ có reviewer hỏi lại |

**Câu hỏi** *(nguyên văn)* — "Ý tưởng của tôi là sử dụng không gian nhúng (embeddings) làm
vùng không gian chung để các mô hình Giáo viên (PLM) tương tác… đưa embedding của PLM làm
đầu vào trực tiếp cho MMoE."

**Trả lời ngắn** — Không được, vì khi đó mô hình học sinh **không bao giờ chạy độc lập**
được: lúc suy luận vẫn phải nạp cả PhoBERT lẫn ViT5, phá huỷ toàn bộ lý do tồn tại của
hướng nghiên cứu. Dùng embedding làm **mục tiêu giám sát** thay vì đầu vào.

**Trả lời đầy đủ** — Có ba lý do độc lập:
1. **Phụ thuộc lúc suy luận.** Đây là lý do quyết định. `A1` §8.1 đặt điều này thành ràng
   buộc cứng: nếu phải nạp PLM lúc chạy thật thì mô hình không còn là mô hình 36M nữa mà
   là mô hình 36M + 135M + 220M.
2. **Lệch chiều đặc trưng.** Học sinh dùng `d_model=300`; PhoBERT-base 768; ViT5 768.
   Ghép trực tiếp gây xung đột chiều, phải chèn lớp chiếu — và lớp chiếu đó lại phải tồn
   tại lúc suy luận.
3. **Lệch tokenizer.** Ba bộ tokenizer khác nhau (ByteLevelBPE 40k tự train, PhoBERT BPE
   trên văn bản đã tách từ, ViT5 SentencePiece) khiến việc ghép theo từng vị trí token
   không có nghĩa nếu không có bước căn chỉnh.

**Mức độ chắc chắn**
- [x] ĐÃ XÁC NHẬN — có bằng chứng: `A1` §8.1 (ràng buộc cứng của tác giả); thông số mô
      hình đo trên máy 2026-08-17 (PhoBERT hidden 768, `d_model` học sinh 300)
- [ ] GIẢ ĐỊNH
- [ ] ĐỀ XUẤT
- [ ] CHƯA BIẾT

**Dẫn tới thay đổi gì**
- [x] Sửa yêu cầu trong `B1` → `YC-04` (độc lập lúc suy luận)
- [x] Chỉ để tham khảo — đồng thời là một luận điểm cho phần Method

**Khi nào câu trả lời này hết đúng** — Nếu mục tiêu dự án đổi từ "mô hình nhẹ chạy độc lập"
sang "chất lượng tối đa bất kể chi phí", toàn bộ lập luận này sụp và phải xem lại `A1` §7.

> Câu hỏi này gần như chắc chắn xuất hiện trong phản biện → đã đánh dấu để chép sang
> `E7_CAU_HOI_PHAN_BIEN.md` ở Bước 7.

---

## QA-002 — "10 lần training" trong điều kiện dừng tính như thế nào?

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Ai hỏi | Claude (phát hiện mâu thuẫn ngân sách khi soạn `B1`) |

**Câu hỏi** *(nguyên văn)* — `A4` §6: "Hoặc sau 10 lần training không đạt được quá 5% ở cả
2 chỉ số là F1 và Rouge-L." Nhưng `A3` §2 lại yêu cầu "ít nhất 5 kịch bản thực nghiệm", và
kế hoạch có 7 cấu hình × 3 seed = 21 lần chạy. Vậy 10 lần đếm những lần nào?

**Trả lời ngắn** — Diễn giải đang dùng: hạn 10 lần áp cho **các lần thử phương pháp đề
xuất** (cấu hình FKD và các biến thể của nó), **không** đếm baseline, không đếm ablation,
không đếm các lần chạy lặp seed. **Chưa được tác giả xác nhận.**

**Trả lời đầy đủ** — Nếu hiểu theo nghĩa đen là 10 lần chạy bất kỳ, thì chỉ riêng việc
hoàn thành yêu cầu tối thiểu của khung đã vượt hạn: 1 baseline tầm thường + 1 TransMTL
baseline × 3 seed + 1 logit-KD + 1 FKD × 3 seed = 9 lần, chưa có bất kỳ ablation nào.
Khi đó dự án sẽ bị tuyên bố dừng trước khi kịp chạy thí nghiệm chính.

Ngân sách thực tế cho phép nhiều hơn nhiều: `A3` §2 cho 4 ngày máy mỗi tuần trong 8 tuần,
với 6–8 giờ mỗi lần chạy thì trên lý thuyết đủ cho khoảng 100 lần chạy. Ràng buộc thật
không phải số lần chạy mà là GPU dùng chung và thời gian rà soát của một người.

**Mức độ chắc chắn**
- [ ] ĐÃ XÁC NHẬN
- [ ] GIẢ ĐỊNH
- [x] ĐỀ XUẤT — **cần tác giả xác nhận khi duyệt `B1`**
- [ ] CHƯA BIẾT

**Dẫn tới thay đổi gì**
- [x] Sửa yêu cầu trong `B1` → `RR-07`
- [ ] Tạo quyết định `QD-xx` *(sẽ tạo sau khi tác giả xác nhận)*

**Khi nào câu trả lời này hết đúng** — Khi tác giả xác nhận hoặc bác bỏ cách diễn giải này
lúc duyệt `B1`.

---

## QA-003 — Cơ chế "hai giáo viên kiểm tra chéo nhau" thực chất là gì?

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Ai hỏi | Claude (nêu ở phiên tư vấn ý tưởng), tác giả đã ghi nhận vào `A4` §5 |

**Câu hỏi** *(nguyên văn)* — "Hệ thống sẽ tính toán độ tương đồng giữa các vùng đặc trưng…
Nếu Teacher tóm tắt không nhìn vào từ khoá mà Teacher từ khoá tìm thấy, hệ thống sẽ phạt
cả hai." Hai giáo viên bị đóng băng thì "phạt cả hai" nghĩa là gì?

**Trả lời ngắn** — Nếu cả hai giáo viên đóng băng thì hàm mất mát tương phản **không cập
nhật được tham số nào của họ**; nó chỉ huấn luyện các lớp chiếu ta đặt thêm lên trên. "Hai
giáo viên cãi nhau" khi đó là cách nói ẩn dụ, không phải cơ chế.

**Trả lời đầy đủ** — Có hai đường thoát, phải chọn ở Bước 3:
1. **Giữ giáo viên đóng băng, phát biểu lại claim.** Cái ta thật sự học được là một *không
   gian hoà giải* giữa hai góc nhìn, và ta chưng cất không gian đó xuống học sinh. Đây là
   thiết kế hợp lệ, rẻ, tái lập được — nhưng bài báo phải mô tả đúng như vậy, không được
   viết là hai giáo viên tác động lẫn nhau.
2. **Cho giáo viên học qua adapter/LoRA.** Khi đó "kiểm tra chéo" là cơ chế thật, nhưng
   tốn thêm ngân sách huấn luyện và phải chỉ rõ tham số nào được cập nhật.

Một dữ kiện quan trọng cho lựa chọn này: đo được rằng **chỉ 43,3% từ khoá vàng xuất hiện
trong tóm tắt vàng**. Nghĩa là tiền đề "bản tóm tắt phải bao hàm từ khoá" chỉ đúng với dưới
một nửa trường hợp — nên dù chọn đường nào, mất mát kiểm tra chéo cũng phải là ràng buộc
**mềm có trọng số**, không được là ràng buộc cứng.

**Mức độ chắc chắn**
- [x] ĐÃ XÁC NHẬN — phần dữ liệu: đo 2026-08-17, 43,3% (train) / 43,2% (test)
- [ ] GIẢ ĐỊNH
- [x] ĐỀ XUẤT — phần lựa chọn cơ chế: chưa chốt, thuộc Bước 3
- [ ] CHƯA BIẾT

**Dẫn tới thay đổi gì**
- [x] Sửa yêu cầu trong `B1` → `RR-03`, `RR-04`
- [ ] Tạo quyết định `QD-xx` ở Bước 3 khi chốt phương án

**Khi nào câu trả lời này hết đúng** — Khi Bước 3 chốt thiết kế cụ thể trong `B6`.

> Câu hỏi này sẽ xuất hiện trong phản biện dưới dạng "cơ chế của anh có thật sự là
> multi-teacher interaction không, hay chỉ là hai nhánh distillation song song?"
> → chép sang `E7_CAU_HOI_PHAN_BIEN.md` ở Bước 7.

---

## QA-004 — Sao không dùng luôn checkpoint ViT5 đã fine-tune sẵn cho tóm tắt tiếng Việt?

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Ai hỏi | Claude (nêu như một rủi ro), sẽ có reviewer hỏi lại |

**Câu hỏi** *(nguyên văn)* — Trên HuggingFace có sẵn `VietAI/vit5-*-vietnews-summarization`
đã fine-tune cho tóm tắt tin tức tiếng Việt. Dùng luôn thì đỡ một vòng huấn luyện, sao phải
tự fine-tune?

**Trả lời ngắn** — Vì rủi ro rò rỉ gián tiếp: checkpoint đó fine-tune trên corpus tin tức
tiếng Việt, mà dữ liệu của ta cũng crawl từ ~15 báo chính thống Việt Nam. Nếu hai corpus
giao nhau thì giáo viên đã "thấy" tập test của ta, và mọi con số chưng cất đều mất giá trị.

**Trả lời đầy đủ** — Ta không có cách kiểm chứng chắc chắn corpus của checkpoint công khai
có chứa bài nào trong `test.csv` hay không. Nguyên tắc an toàn: dùng checkpoint **gốc**
(`vit5-base` chưa fine-tune cho tóm tắt) rồi tự fine-tune trên `train.csv` của ta. Chi phí
thêm một vòng huấn luyện, đổi lấy một luận điểm sạch trước phản biện. Việc này đã thành
yêu cầu `YC-07` trong `B1`.

Lợi ích phụ đáng kể: giáo viên tự fine-tune cũng chính là **baseline ngoài** mà công trình
trước còn để trống ("[Cần bổ sung sau]: ViT5/BARTpho cho tóm tắt; PhoBERT-CRF cho từ khoá").

**Mức độ chắc chắn**
- [x] ĐÃ XÁC NHẬN — nguồn dữ liệu: `A2` §2 (tự crawl từ ~15 báo chính thống VN)
- [x] GIẢ ĐỊNH — mức độ giao nhau thực tế giữa hai corpus: **chưa kiểm chứng được**
- [ ] ĐỀ XUẤT
- [ ] CHƯA BIẾT

**Dẫn tới thay đổi gì**
- [x] Sửa yêu cầu trong `B1` → `YC-07`, `RR-08`

**Khi nào câu trả lời này hết đúng** — Nếu tìm được bằng chứng rõ ràng về danh sách nguồn
của corpus vietnews và chứng minh được không giao với 15 báo trong dữ liệu của ta.

---

## QA-005 — Vì sao Key-F1 không thể tiến gần 1,0 dù mô hình có tốt đến đâu?

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Ai hỏi | Claude (phát hiện khi đo dữ liệu), sẽ có reviewer hỏi lại |

**Câu hỏi** *(nguyên văn)* — Key-F1 chỉ khoảng 0,50 nghe có vẻ thấp. Mô hình yếu hay bài
toán khó?

**Trả lời ngắn** — Cả hai đều không hẳn: **chỉ 60,3% từ khoá vàng thật sự xuất hiện trong
512 token đầu của bài**. Gần 40% từ khoá còn lại là thứ mô hình trích xuất *không thể nào*
bắt được, vì chúng không có mặt trong đoạn văn bản mà mô hình đọc.

**Trả lời đầy đủ** — Nhãn từ khoá lấy từ tag do biên tập viên đặt (`A2` §3). Biên tập viên
gán tag theo hiểu biết về chủ đề, không bắt buộc dùng đúng chữ trong bài — nên có tag khái
quát ("chính trị Mỹ") không xuất hiện nguyên văn ở đâu cả. Đo được:

| Phạm vi tìm | Tỉ lệ từ khoá vàng bắt được |
|---|---|
| Toàn bộ nội dung bài | 65,2% |
| 512 token đầu (đầu vào của mô hình) | **60,3%** |
| Trong bản tóm tắt vàng | 43,3% |

Do đó với một mô hình **trích xuất** (không sinh), recall bị chặn cứng ở khoảng 0,60. Con số
Key-Recall 0,4921 của OntoKG-TransMTL tương ứng **82% của trần khả thi** — cao hơn nhiều so
với ấn tượng ban đầu.

**Mức độ chắc chắn**
- [x] ĐÃ XÁC NHẬN — có bằng chứng: đo 2026-08-17 trên cả `train.csv` và `test.csv`, hai tập
      cho kết quả trùng khớp (60,3% / 60,5%)
- [ ] GIẢ ĐỊNH
- [ ] ĐỀ XUẤT
- [ ] CHƯA BIẾT

**Dẫn tới thay đổi gì**
- [x] Sửa yêu cầu trong `B1` → `RR-01`
- [x] Tạo quyết định `QD-004` (giữ `LEN_IN=512`, ghi trần vào bài báo)

**Khi nào câu trả lời này hết đúng** — Nếu đổi sang mô hình **sinh** từ khoá thay vì trích
xuất, trần này biến mất (nhưng đó là bài toán khác, ngoài phạm vi — xem `B1` mục "Không làm").

> Đây là một trong những luận điểm mạnh nhất của bài báo cho phần thảo luận, đồng thời
> là câu trả lời sẵn cho phản biện "sao con số thấp thế" → `E7` ở Bước 7.

---
