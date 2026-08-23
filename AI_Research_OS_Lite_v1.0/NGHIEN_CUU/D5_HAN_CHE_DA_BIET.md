> **🟨 D — TRÍ NHỚ** · Claude ghi, bạn xác nhận · **KHÔNG ĐƯỢC XOÁ** · Chỉ thêm mới, không sửa mục cũ

# D5 — HẠN CHẾ ĐÃ BIẾT

Ranh giới mà nghiên cứu này **sẽ không vượt qua**. Khác với lỗi: lỗi sửa được, hạn chế thì không.

File này đi thẳng vào mục **Limitations** của bài báo. Viết dần từ bây giờ sẽ dễ hơn
nhiều so với cố nhớ lại vào tuần cuối trước hạn nộp.

---

## HC-001 — Recall của nhánh từ khoá bị chặn cứng ở khoảng 0,60 bởi bản chất của nhãn

| Mục | Nội dung |
|---|---|
| Ngày phát hiện | 2026-08-17 |
| Trạng thái | CHẤP NHẬN (xem `QD-004`) |

**Hạn chế là gì** — Chỉ 60,3% từ khoá vàng thật sự xuất hiện trong 512 token đầu của bài
báo. Gần 40% còn lại là tag khái quát do biên tập viên đặt, không có mặt nguyên văn trong
văn bản. Một mô hình **trích xuất** không thể bắt được chúng, dù tốt đến đâu.

**Phạm vi** — Áp dụng cho toàn bộ nhánh từ khoá, mọi cấu hình, mọi bài trong cả ba tập.
Không áp dụng cho nhánh tóm tắt.

**Bằng chứng** — Đo 2026-08-17 trên `train.csv` (81.935 từ khoá) và `test.csv` (27.274 từ
khoá), hai tập cho kết quả trùng khớp: 60,3% và 60,5%. **Cần cấp mã `TN-00` ở Bước 4.**

**Bản chất**
- [x] Do dữ liệu — nhãn là tag chủ đề, không phải cụm từ trích từ văn bản
- [ ] Do phương pháp
- [ ] Do tài nguyên
- [x] Do phạm vi — cố ý giữ `LEN_IN=512` (`QD-004`) khiến trần giảm từ 65,2% xuống 60,3%

**Ảnh hưởng ai, nặng đến đâu** — Ảnh hưởng trực tiếp tới việc diễn giải mọi con số Key-F1
trong bài báo. Nếu không nêu, người đọc sẽ tưởng Key-F1 ~0,51 là mô hình yếu, trong khi
thực tế nó tương đương 82% trần khả thi.

**Hỏng lặng lẽ hay hỏng rõ ràng?** — **Lặng lẽ.** Mô hình vẫn chạy bình thường và trả kết
quả tự tin; chỉ là có một lớp từ khoá nó không bao giờ tìm ra. Cách phát hiện: so recall
thực đo với trần 0,60 — nếu recall tiệm cận 0,58–0,60 thì mô hình đã chạm trần và mọi nỗ
lực cải thiện tiếp theo là vô ích.

**Cách né tránh cho người dùng** — Không có cách né trong khuôn khổ mô hình trích xuất.
Người dùng cần biết rằng đầu ra là "các cụm từ khoá **có mặt trong bài**", không phải
"toàn bộ tag mà một biên tập viên sẽ gán".

**Có gỡ được không, cần gì để gỡ** — Gỡ được bằng cách đổi sang mô hình **sinh** từ khoá
thay vì trích xuất, nhưng đó là bài toán khác và nằm ngoài phạm vi (`B1` mục "Không làm").
Hoặc nâng `LEN_IN` lên 1024 để thu thêm 4,9 điểm trần — đã bị loại vì chi phí (`QD-004`).

**Đã công bố ở đâu**
- [x] Trong bài báo, mục Limitations *(dự kiến — nguồn: `LL-01`)*
- [ ] Trong tài liệu bàn giao
- [ ] Chưa công bố ở đâu

---

## HC-002 — Tiền đề của cơ chế kiểm tra chéo chỉ đúng với dưới một nửa số từ khoá

| Mục | Nội dung |
|---|---|
| Ngày phát hiện | 2026-08-17 |
| Trạng thái | ĐANG TỒN TẠI — ảnh hưởng tới thiết kế ở Bước 3 |

**Hạn chế là gì** — Giả thuyết "bản tóm tắt bao hàm các thực thể từ khoá cốt lõi" chỉ đúng
với 43,3% từ khoá vàng. Cơ chế kiểm tra chéo — đóng góp mới nhất của bài báo — vì vậy hoạt
động trên một tín hiệu thưa.

**Phạm vi** — Áp dụng cho toàn bộ thành phần kiểm tra chéo. 83,8% số bài vẫn có ít nhất một
từ khoá xuất hiện trong tóm tắt, nên tín hiệu tồn tại ở mức bài, chỉ thưa ở mức từ khoá.

**Bằng chứng** — Đo 2026-08-17: 43,3% (train) / 43,2% (test). **Cần cấp mã `TN-00`.**

**Bản chất**
- [x] Do dữ liệu — tóm tắt (sapo) và tag được biên tập viên viết độc lập, không ràng buộc nhau
- [ ] Do phương pháp
- [ ] Do tài nguyên
- [ ] Do phạm vi

**Ảnh hưởng ai, nặng đến đâu** — Ảnh hưởng nặng tới **thiết kế** (`B6` ở Bước 3): loại bỏ
phương án ràng buộc cứng theo từng từ khoá. Nếu bỏ qua điều này mà áp ràng buộc cứng, mô
hình sẽ được dạy một quan hệ không tồn tại trong 57% trường hợp.

**Hỏng lặng lẽ hay hỏng rõ ràng?** — **Lặng lẽ.** Hàm mất mát vẫn giảm bình thường, mô hình
vẫn hội tụ, nhưng nó hội tụ về phía nhiễu. Cách phát hiện: so cấu hình có kiểm tra chéo với
cấu hình hai giáo viên không kiểm tra chéo (baseline #5 trong `A4` §4) — nếu kiểm tra chéo
không giúp gì hoặc làm hại, đây là nghi phạm đầu tiên.

**Cách né tránh cho người dùng** — Không liên quan tới người dùng cuối; đây là hạn chế nội
tại của phương pháp.

**Có gỡ được không, cần gì để gỡ** — Giảm nhẹ được bằng cách tính mất mát ở mức bài hoặc
mức span có trọng số thay vì mức từ khoá. Gỡ hoàn toàn cần dữ liệu có ràng buộc rõ giữa
tóm tắt và từ khoá — không có trong bộ này.

**Đã công bố ở đâu**
- [x] Trong bài báo, mục Limitations *(dự kiến — nguồn: `LL-02`)*
- [ ] Trong tài liệu bàn giao
- [ ] Chưa công bố ở đâu

---

## HC-003 — Mọi kết quả đều là in-domain; không đo được khả năng khái quát hoá

| Mục | Nội dung |
|---|---|
| Ngày phát hiện | 2026-08-17 |
| Trạng thái | CHẤP NHẬN — không có nguồn dữ liệu thứ hai (`A2` §5.2, `B1` mục `TH-2`) |

**Hạn chế là gì** — Train, val và test đều cắt ra từ cùng một tập crawl của khoảng 15 tờ
báo Việt Nam, cùng phong cách viết sapo và cùng quy ước đặt tag. Không có tập kiểm thử độc
lập từ nguồn khác.

**Phạm vi** — Áp dụng cho toàn bộ con số của bài báo.

**Bằng chứng** — `A2` §2 (nguồn dữ liệu) và `A2` §5.2 (tác giả tự nêu là thứ "ước gì có").

**Bản chất**
- [x] Do dữ liệu
- [ ] Do phương pháp
- [x] Do tài nguyên — không có kinh phí và nhân lực thu thập nguồn thứ hai (`A3` §3, §6)
- [ ] Do phạm vi

**Ảnh hưởng ai, nặng đến đâu** — Reviewer sẽ hỏi. Không thể tuyên bố mô hình khái quát hoá
sang miền tin tức khác; chỉ được tuyên bố trong phạm vi phân phối đã huấn luyện.

**Hỏng lặng lẽ hay hỏng rõ ràng?** — **Lặng lẽ**, nếu ai đó đem mô hình sang miền khác. Đặc
biệt rủi ro với nhánh từ khoá: quy ước đặt tag khác toà soạn sẽ khác hẳn.

**Cách né tránh cho người dùng** — Ghi rõ trong bài báo và tài liệu bàn giao rằng kết quả
chỉ có hiệu lực trên tin tức tiếng Việt cùng phong cách với dữ liệu huấn luyện.

**Có gỡ được không, cần gì để gỡ** — Cần một tập kiểm thử từ nguồn báo khác. Đã ghi vào
`B1` mục "Tạm hoãn" `TH-2`.

**Đã công bố ở đâu**
- [x] Trong bài báo, mục Limitations *(dự kiến)*
- [ ] Trong tài liệu bàn giao
- [ ] Chưa công bố ở đâu

---

## HC-004 — Nhãn không có độ đồng thuận giữa nhiều người gán

| Mục | Nội dung |
|---|---|
| Ngày phát hiện | 2026-08-17 |
| Trạng thái | CHẤP NHẬN (`A2` §3, `B1` mục `TH-1`) |

**Hạn chế là gì** — Mỗi bài chỉ có một bộ nhãn do một biên tập viên viết. Không đo được
inter-annotator agreement, nên không biết trần thực tế của bài toán là bao nhiêu, cũng
không biết bao nhiêu phần chênh lệch giữa các mô hình nằm trong vùng nhiễu của nhãn.

**Phạm vi** — Cả hai tác vụ, toàn bộ dữ liệu.

**Bằng chứng** — `A2` §3 (tác giả xác nhận: không có nhiều người gán cùng một mẫu).

**Bản chất**
- [x] Do dữ liệu
- [ ] Do phương pháp
- [x] Do tài nguyên — không có kinh phí gán nhãn (`A3` §6)
- [ ] Do phạm vi

**Ảnh hưởng ai, nặng đến đâu** — Vừa. Điểm nhẹ hơn so với dữ liệu gán nhãn bởi người
không chuyên: nhãn ở đây do biên tập viên chuyên nghiệp viết trong quy trình xuất bản
thật, nên chất lượng có cơ sở tin cậy dù không đo được.

**Hỏng lặng lẽ hay hỏng rõ ràng?** — **Lặng lẽ.** Cách phát hiện duy nhất là gán nhãn lại
một tập con — chính là việc đã tạm hoãn.

**Cách né tránh cho người dùng** — Nêu rõ nguồn gốc nhãn trong bài báo, không tuyên bố
nhãn là chuẩn vàng tuyệt đối.

**Có gỡ được không, cần gì để gỡ** — Cần người gán nhãn độc lập trên một tập con (`TH-1`).

**Đã công bố ở đâu**
- [x] Trong bài báo, mục Limitations *(dự kiến)*
- [ ] Trong tài liệu bàn giao
- [ ] Chưa công bố ở đâu

---

## HC-005 — Nhánh tóm tắt gần như không vượt được ba câu đầu bài; ở ROUGE-2 thì thua

**Ngày phát hiện** 2026-08-18 · **Nguồn** TN-01 · **Liên quan** BH-002, `A4`

**Hạn chế là gì** — Baseline tầm thường lead-3 (ba câu đầu, không huấn luyện) đo trên
6.504 bài test:

| | R-1 | R-2 | R-L |
|---|---|---|---|
| lead-3, cắt 96 từ (cùng ngân sách với học sinh) | 0,4642 | **0,2177** | 0,2988 |
| lead-3 nguyên bản (trung bình 84,6 từ) | 0,4517 | 0,2144 | 0,2935 |
| TransMTL baseline *(số công bố, chờ đo lại ở TN-02)* | 0,5065 | 0,1845 | 0,3108 |
| OntoKG-TransMTL *(số công bố)* | 0,5076 | 0,1870 | 0,3113 |

Ba điều rút ra:

1. **R-L**: cả hai mô hình đã huấn luyện chỉ hơn lead-3 khoảng **+0,012 (+4,0%)**.
2. **R-2**: lead-3 **vượt** cả hai, hơn OntoKG **+16,4% tương đối**. Mô hình sinh diễn đạt
   lại nên mất trùng khớp 2-gram, còn lead-3 chép nguyên văn.
3. **R-1**: đây là chỗ duy nhất mô hình hơn rõ (+0,042).

**Vì sao có** — Tin tức viết theo hình tháp ngược, và tóm tắt vàng của bộ dữ liệu này phần
lớn mang tính trích rút. Đây là đặc tính của **dữ liệu**, không phải lỗi của mô hình.

- [ ] Do dữ liệu — ✅ đúng, nhưng tác động rơi vào cách diễn giải kết quả
- [ ] Do phương pháp
- [ ] Do tài nguyên
- [x] Do phạm vi — chỉ số ROUGE trên corpus tin tức không tách được "hiểu" khỏi "chép"

**Ảnh hưởng ai, nặng đến đâu** — **Nặng, và ảnh hưởng thẳng vào bài báo.** Mọi tuyên bố
cải thiện tóm tắt phải đặt cạnh lead-3, nếu không phản biện sẽ bác. Ngưỡng "R-L ≥ 0,3113"
trong `A4` cần đọc lại: nó chỉ là +4,2% so với sàn.

**Hỏng lặng lẽ hay hỏng rõ ràng?** — **Lặng lẽ**, và đã suýt lặng lẽ trót lọt: không có
TN-01 thì 0,31 trông như một con số đàng hoàng.

**Cách né tránh cho người dùng** — Báo cáo BL-0 ngay trong bảng chính. Nếu muốn tuyên bố
mạnh hơn về tóm tắt, cần thêm chỉ số không thưởng cho việc chép nguyên văn (ví dụ tỷ lệ
n-gram mới, hoặc BERTScore) — hiện **chưa** có trong `B4`.

**Có gỡ được không, cần gì để gỡ** — Không gỡ được bằng phương pháp; đây là tính chất của
bộ dữ liệu. Chỉ gỡ được bằng cách bổ sung chỉ số và trình bày trung thực.

**Đã công bố ở đâu**
- [x] Trong bài báo, mục Limitations *(dự kiến)*
- [ ] Trong tài liệu bàn giao
- [ ] Chưa công bố ở đâu

### ĐÍNH CHÍNH 2026-08-21 — chỉ số n-gram mới đảo ngược cách diễn giải

*(Giữ nguyên phần trên theo quy tắc không xoá. Đọc mục này trước khi dùng `HC-005`.)*

`QD-013` thêm tỷ lệ n-gram mới; chấm lại 3 checkpoint TN-02 ngày 2026-08-21 cho:

| | novel-1gram | novel-2gram | novel-3gram | ROUGE-2 |
|---|---|---|---|---|
| BL-0 lead-3 | 0,0000 | 0,0000 | 0,0000 | **0,2177** |
| BL-1 seed 42 | 0,2767 | 0,6462 | 0,8023 | 0,1868 |
| BL-1 seed 43 | 0,3156 | 0,7706 | 0,9216 | 0,1618 |
| BL-1 seed 44 | 0,3410 | 0,7722 | 0,9153 | 0,1661 |
| **BL-1 trung bình** | **0,3111** | **0,7297** | **0,8797** | 0,1716 |

**Điều này KHÔNG bác bỏ `HC-005`, nhưng đổi hẳn ý nghĩa của nó.**

Cách đọc cũ ngầm định: "baseline thua lead-3 ở ROUGE-2 → có lẽ nó cũng chỉ đang chép, mà
chép dở hơn." **Sai.** BL-1 sinh ra **73% bigram và 88% trigram không có trong văn bản
nguồn**, trong khi lead-3 theo định nghĩa là 0%. Hai mô hình đang làm hai việc **khác
loại**, không phải cùng một việc với chất lượng khác nhau.

BL-1 thua ROUGE-2 **chính vì** nó diễn đạt lại. ROUGE-2 đếm trùng khớp 2-gram nguyên văn,
nên nó thưởng việc chép — đúng như lý do `QD-013` ra đời.

**Bằng chứng nội tại mạnh:** thứ hạng novel-2gram và ROUGE-2 gần như ngược nhau hoàn toàn
giữa ba seed. Seed 42 chép nhiều nhất (0,6462) và ăn ROUGE-2 cao nhất (0,1868); seed 43 và
44 diễn đạt lại nhiều hơn (0,77) và ROUGE-2 thấp hơn (0,16). Sự đánh đổi chép-hay-diễn-đạt
hiện ra ngay trong cùng một cấu hình, chỉ khác seed.

**Điều còn nguyên giá trị từ `HC-005`:** ROUGE-L của BL-1 vẫn chỉ hơn lead-3 2,3%. Nhưng
nay biết thêm rằng nó đạt mức đó **trong khi diễn đạt lại phần lớn nội dung**, chứ không
phải bằng cách chép. Đó là hai câu chuyện rất khác nhau khi viết bài báo.

**Cách trình bày bắt buộc:** mọi bảng có ROUGE-2 phải có cột n-gram mới bên cạnh, và phải
có dòng BL-0 để người đọc thấy điểm 0. Thiếu cột đó, bảng sẽ nói dối theo hướng bất lợi
cho chính công trình này.

---

## HC-006 — Nhánh từ khoá của TransMTL sập không đều giữa các seed; `RESCUE` che mất chuyện đó

**Ngày phát hiện** 2026-08-20 · **Nguồn** TN-02 · **Liên quan** `QD-012`, `B4` mục 1.4

**Hạn chế là gì** — Cùng một cấu hình, chỉ khác seed, cơ chế `RESCUE` (khôi phục nhánh
từ khoá khi Key-F1 tụt dưới 50% đỉnh) kích hoạt **2 lần với seed 42, 12 lần với seed 43,
5 lần với seed 44** trong 100 epoch. Seed 43 có lúc Key-F1 rơi xuống 0,0102 — tức CRF
gần như đoán nhãn "O" cho mọi token.

| seed | lần `RESCUE` | Key-F1 cuối | ROUGE-L | ROUGE-2 |
|---|---|---|---|---|
| 42 | 2 | 0,4297 | 0,3124 | 0,1868 |
| 44 | 5 | 0,4467 | 0,3028 | 0,1661 |
| 43 | 12 | 0,4370 | 0,3016 | 0,1618 |

**Vì sao có** — Đây là tính chất của `TransMTL` **gốc**, không phải của phần chưng cất.
Nhánh CRF nằm sau bộ mã hoá dùng chung; khi bộ mã hoá còn dịch chuyển nhanh (LR còn ở
`5e-5`), đầu CRF dễ rơi vào nghiệm suy biến "đoán O hết". `RESCUE` khôi phục tham số
nhánh key từ đỉnh và xoá trạng thái AdamW **của riêng nhánh key** (`train.py` ~dòng
606–612), nhưng **không** hạ LR — nên với seed xấu nó lao lại đúng chỗ vừa sập, tạo vòng
lặp sập-cứu-sập.

- [ ] Do dữ liệu
- [x] **Do phương pháp** — thuộc kiến trúc/lịch huấn luyện kế thừa từ TransMTL
- [ ] Do tài nguyên
- [ ] Do phạm vi

**Ảnh hưởng ai, nặng đến đâu** — **Vừa, nhưng phải công bố.** Key-F1 cuối cùng *không* bị
hại: seed sập 12 lần vẫn kết thúc cao hơn seed sập 2 lần. Cơ chế `RESCUE` làm đúng việc
của nó. Cái phải nói là: **con số Key-F1 của baseline này phụ thuộc vào một cơ chế cứu
hộ**, và người đọc bài báo có quyền biết điều đó.

Rủi ro cụ thể cho nghiên cứu: nếu `RESCUE` kích hoạt khác nhau giữa cấu hình baseline và
cấu hình chưng cất, phần chênh lệch đo được có thể đến từ **số lần được cứu** chứ không
từ chưng cất. Từ TN-04 trở đi phải **đếm và báo cáo số lần `RESCUE` của mọi lần chạy**.

**Hỏng lặng lẽ hay hỏng rõ ràng?** — **Lặng lẽ.** `RESCUE` in ra log rồi mô hình vẫn hội
tụ về số đẹp; không đọc log thì không ai biết đã có 12 lần sập.

**Cách né tránh cho người dùng** — Báo cáo số lần `RESCUE` cạnh mỗi con số Key-F1. Nếu
hai cấu hình lệch nhau nhiều về số lần cứu, phải nói rõ trước khi diễn giải chênh lệch.

**Có gỡ được không, cần gì để gỡ** — Có thể gỡ (giảm LR khi cứu, hoặc warmup riêng cho
CRF), nhưng **không được sửa trong dự án này**: `TransMTL` là baseline, sửa nó thì mọi so
sánh với công trình trước mất nghĩa. Ghi vào phần Hướng phát triển.

**Ghi chú kèm — nghi vấn chưa kết luận được.** Thứ hạng số lần `RESCUE` khớp hoàn hảo
(ngược chiều) với thứ hạng ROUGE-L và ROUGE-2. Có thể seed nào nhánh key vật vã nhiều thì
bộ mã hoá dùng chung bị gradient key kéo nhiều hơn, và tóm tắt chịu thiệt. **Nhưng ba
điểm dữ liệu cho tương quan hạng hoàn hảo với xác suất ngẫu nhiên 1/6** — không kết luận
gì. Kiểm lại khi TN-08 có thêm seed.

**Đã công bố ở đâu**
- [x] Trong bài báo, mục Limitations *(dự kiến)*
- [ ] Trong tài liệu bàn giao
- [ ] Chưa công bố ở đâu

---

## HC-007 — Giáo viên PhoBERT chạy trên văn bản chưa tách từ, yếu hơn tiềm năng

**Ngày phát hiện** 2026-08-21 · **Nguồn** chuẩn bị TN-03 · **Liên quan** `LOI-002`, `QD-009`

**Hạn chế là gì** — PhoBERT được tiền huấn luyện trên văn bản tiếng Việt **đã tách từ**
bằng VnCoreNLP (`Thủ_tướng` là một token). Trong dự án này nó nhận văn bản **thô**
(`Thủ`, `tướng` rời nhau), tức chạy lệch phân bố so với lúc tiền huấn luyện. Giáo viên vì
thế yếu hơn khả năng thật của nó.

**Vì sao có** — Không phải sơ suất mà là **đánh đổi thiết kế**. `QD-009` chốt lưới từ
chung lấy từ văn bản thô để căn chỉnh ba tokenizer. Tách từ cho riêng PhoBERT sẽ làm lưới
của nó lệch khỏi lưới của học sinh, phá cơ chế căn chỉnh — tức phá đúng phần lõi của
phương pháp. Giữ nhất quán (không tách từ ở cả lúc huấn luyện giáo viên lẫn lúc trích đặc
trưng) là lựa chọn ít rủi ro hơn.

- [ ] Do dữ liệu
- [x] **Do phương pháp** — hệ quả trực tiếp của `QD-009`
- [ ] Do tài nguyên
- [ ] Do phạm vi

**Ảnh hưởng ai, nặng đến đâu** — **Vừa, và ảnh hưởng bất lợi cho chính công trình này.**
Giáo viên yếu hơn thì trần chưng cất thấp hơn. Nếu cổng G1 qua, hạn chế này chỉ có nghĩa
là kết quả đạt được là **chặn dưới** của điều khả thi — một dạng bất lợi lành tính. Nếu
cổng G1 **trượt sát ngưỡng** thì hạn chế này trở thành nghi can số một, và **không được
tuyên bố NO-GO** trước khi thử phương án tách từ + ánh xạ ngược về từ thô.

**Hỏng lặng lẽ hay hỏng rõ ràng?** — **Lặng lẽ.** Mô hình chạy bình thường, chỉ kém hơn
mức đáng ra đạt được. Không có cảnh báo nào.

**Cách né tránh cho người dùng** — Nêu rõ trong bài báo rằng giáo viên PhoBERT chạy không
tách từ và vì sao. Không tuyên bố con số của giáo viên là trần của PhoBERT.

**Có gỡ được không, cần gì để gỡ** — Gỡ được: tách từ cho PhoBERT rồi ánh xạ mỗi từ ghép
về các từ thô cấu thành (chia đều hoặc lặp đặc trưng). Cần viết thêm phần ánh xạ và kiểm
lại toàn bộ `tests/test_alignment.py`. Chưa làm vì chưa biết có cần không — chờ kết quả
cổng G1.

**Đã công bố ở đâu**
- [x] Trong bài báo, mục Limitations *(dự kiến)*
- [ ] Trong tài liệu bàn giao
- [ ] Chưa công bố ở đâu

---

## HC-008 — Giáo viên tóm tắt thắng ROUGE nhờ chép nhiều hơn; chưng cất từ nó có thể phá tính diễn đạt lại của học sinh

**Ngày phát hiện** 2026-08-21 · **Nguồn** TN-03 · **Liên quan** `QD-013`, `HC-005`

**Hạn chế là gì** — Giáo viên ViT5 qua cổng G1 với ROUGE-L 0,3842 so với học sinh 0,3059,
nhưng đo tỷ lệ n-gram mới trên cùng 6.504 bài `val`:

| | nov-1gram | nov-2gram | nov-3gram | ROUGE-L |
|---|---|---|---|---|
| BL-0 lead-3 (chép nguyên văn) | 0,0000 | 0,0000 | 0,0000 | 0,2988 |
| Học sinh BL-1 | 0,3111 | **0,7297** | 0,8797 | 0,3059 |
| **Giáo viên ViT5** | 0,0801 | **0,2711** | 0,4202 | **0,3842** |

Giáo viên chỉ đạt **37%** tỷ lệ 2-gram mới của học sinh. Trên trục chép-hay-diễn-đạt nó
nằm gần lead-3 hơn gần học sinh.

**Vì sao có** — ViT5 fine-tune 2 epoch trên corpus mà tóm tắt vàng phần lớn mang tính
trích rút (`HC-005`) sẽ học cách chép. ROUGE thưởng đúng hành vi đó.

- [x] **Do dữ liệu** — tóm tắt vàng của corpus tin tức phần lớn là trích rút
- [x] **Do phương pháp** — chọn ROUGE làm mục tiêu fine-tune giáo viên
- [ ] Do tài nguyên
- [ ] Do phạm vi

**Ảnh hưởng ai, nặng đến đâu** — **Nặng, và ảnh hưởng thẳng vào phương pháp đề xuất.**
Chưng cất nhánh tóm tắt từ giáo viên này nhiều khả năng kéo học sinh về phía chép. Hệ quả
dự kiến: ROUGE-L tăng (con số tiêu đề đẹp lên) trong khi tỷ lệ n-gram mới giảm — tức phá
đúng thứ phân biệt học sinh với lead-3.

**Hỏng lặng lẽ hay hỏng rõ ràng?** — **Lặng lẽ, và lặng lẽ theo hướng nguy hiểm nhất:**
bảng kết quả sẽ *đẹp lên*. Nếu chỉ báo cáo ROUGE thì không có cột nào báo động.

**Dự đoán ghi trước để kiểm ở TN-06** — Chưng cất một-giáo-viên-tóm-tắt (BL-4) sẽ làm
**ROUGE-L tăng** và **tỷ lệ n-gram mới giảm** so với BL-1. Nếu đúng, `B6` phải bàn: chưng
cất nhánh tóm tắt có đáng không, hoặc cần thêm ràng buộc giữ tính diễn đạt.

**Cách né tránh cho người dùng** — Mọi bảng có ROUGE của cấu hình chưng cất **bắt buộc**
kèm cột n-gram mới. Không được báo cáo mức tăng ROUGE-L mà không nói tỷ lệ n-gram mới đã
đi đâu.

**Có gỡ được không, cần gì để gỡ** — Có vài hướng chưa thử: thêm phạt vào hàm mất mát khi
n-gram mới tụt; chỉ chưng cất ở tầng biểu diễn chứ không ở tầng đầu ra; hoặc chọn giáo
viên tóm tắt theo tiêu chí kép (ROUGE **và** n-gram mới) thay vì chỉ ROUGE.

**Đã công bố ở đâu**
- [x] Trong bài báo, mục Limitations *(dự kiến)*
- [ ] Trong tài liệu bàn giao
- [ ] Chưa công bố ở đâu

---

## HC-009 — Cổng G1 nhánh từ khoá so lệch bốn yếu tố cùng lúc, nên kết luận TRƯỢT chỉ đúng trong phạm vi hẹp

**Ngày phát hiện** 2026-08-21 · **Nguồn** TN-03 · **Liên quan** `HC-006`, `LOI-004`, `YC-12`

**Hạn chế là gì** — Cổng G1 phần từ khoá kết luận giáo viên PhoBERT (0,3047) thua học sinh
(0,4397). Nhưng hai bên khác nhau ở **bốn** yếu tố, không phải một:

| | Học sinh | Giáo viên từ khoá |
|---|---|---|
| Tiền huấn luyện | không | **có** |
| Kiến trúc đầu ra | **CRF** | lớp tuyến tính + argmax |
| Cơ chế chống sập | **`RESCUE`** (2–12 lần/lần chạy) | không có |
| Số epoch | **100** | 5 |

Chênh lệch được gán hết cho yếu tố "tiền huấn luyện", nhưng ba yếu tố còn lại đều nghiêng
về phía học sinh. `HC-006` cho thấy `RESCUE` phải cứu học sinh 2–12 lần mỗi lần chạy — tức
không có nó thì chính học sinh cũng sập về đoán "O" trên đúng mức mất cân bằng 99:1 này.

- [ ] Do dữ liệu
- [x] **Do phương pháp** — thiết kế phép so
- [ ] Do tài nguyên
- [x] **Do phạm vi** — chỉ thử một họ cấu hình giáo viên

**Ảnh hưởng ai, nặng đến đâu** — **Nặng.** `YC-12` dùng cổng này làm căn cứ DỪNG HƯỚNG.
Dừng một hướng nghiên cứu dựa trên một phép so lẫn bốn biến là quyết định không an toàn.

**Phát biểu đúng phạm vi của kết luận TN-03:** *PhoBERT-base + đầu phân loại token chuẩn,
fine-tune 5 epoch, không vượt được TransMTL đã tinh chỉnh kỹ cho nhiệm vụ này.* Nó
**không** đồng nghĩa với *"không tồn tại giáo viên từ khoá nào mạnh hơn học sinh"*.

**Hỏng lặng lẽ hay hỏng rõ ràng?** — **Lặng lẽ.** Script in ra `✗ TRUOT CONG` kèm khuyến
nghị dừng hướng, đọc qua rất thuyết phục.

**Có gỡ được không, cần gì để gỡ** — Phép thử tách bạch rẻ nhất: **PhoBERT + CRF**, giữ
nguyên tiền huấn luyện, bỏ khác biệt kiến trúc đầu ra. ~1–2 giờ GPU. Chưa chạy vì đã tự
ràng buộc không sửa cấu hình giáo viên thêm (`LOI-004`) — cần người dùng quyết.

### CẬP NHẬT 2026-08-21 — đã chạy, ba trong bốn yếu tố bị loại

Người dùng duyệt chạy. Kết quả v4 (PhoBERT + đúng lớp `torchcrf.CRF` của học sinh):

| Yếu tố lệch | Đã kiểm chưa | Kết luận |
|---|---|---|
| Kiến trúc đầu ra (CRF) | ✅ v4 | **Có ảnh hưởng nhưng nhỏ.** 0,3015 → 0,3151, lấp 11% khoảng cách |
| Số epoch (100 so với 5) | ✅ quỹ đạo 3 cấu hình | **Không phải.** Cả ba bão hoà từ epoch 3–4 rồi dao động |
| `RESCUE` | ⚠️ không kiểm riêng | `RESCUE` chỉ cứu khỏi sập về đoán "O", mà v4 không hề sập (P 0,53) nên khó là nguyên nhân. Đây là suy luận, không phải phép đo |
| Tiền huấn luyện | — | Yếu tố còn lại duy nhất chưa loại được |

Bốn cấu hình cho bốn con số trong vùng hẹp 0,2926–0,3151. **Phát biểu cập nhật:** ba trong
bốn yếu tố lệch đã được kiểm và không cái nào giải thích được khoảng cách 0,1246. Kết luận
thu hẹp lại còn: *PhoBERT-base không đủ mạnh cho nhiệm vụ này trên bộ dữ liệu này* — vẫn
**không** đồng nghĩa với *không tồn tại giáo viên từ khoá nào đủ mạnh*. `QD-015`
(XLM-R large) đang chạy để kiểm đúng phát biểu đó.

**Đã công bố ở đâu**
- [x] Trong bài báo, mục Limitations *(dự kiến)*
- [ ] Trong tài liệu bàn giao
- [ ] Chưa công bố ở đâu

---

---

## `HC-010` — Key-F1 bị chặn trên bởi chính cách gắn nhãn của corpus

**Ngày:** 2026-08-22 · **Nguồn:** `TN-00b`, `TN-00c`, `TN-00d`

Chỉ **57,5%** cụm từ khoá vàng tồn tại trong bài dưới dạng dãy từ liên tiếp. 42,5% còn lại
nằm ngoài tầm với của *mọi* bộ gán nhãn BIOES, kể cả bộ hoàn hảo. Học sinh đạt `0,4397`
tức **76,5% của trần**, không phải 44% của 100%.

Trần sụp theo độ dài cụm: 1 từ 84,2% · 4 từ 36,9% · 9 từ 9,4%.

Phần vắng mặt gồm: **B1** 14,4% (mọi từ đều có, nằm rời rạc — bộ sinh có copy với tới
được) và **B2** 28,1% (thiếu từ không có trong bài). B2 lại gồm ba loại: thẻ chuyên mục
(riêng `tin nóng` = 5,9% toàn bộ nhãn vàng), tên riêng thiếu phần đầu (`novak djokovic`
khi bài chỉ có "Djokovic"), và đuôi dài thật (79,3% cụm duy nhất chỉ xuất hiện một lần).

**Hệ quả cho bài báo:**
1. Mọi con số Key-F1 phải được nêu kèm trần 57,5%, nếu không người đọc sẽ hiểu sai.
2. Cải thiện Key-F1 đến từ việc đoán thẻ chuyên mục **không phải** cải thiện năng lực
   trích xuất. Nếu triển khai hướng đó, bắt buộc báo cáo cả hai dạng có/không thẻ.
3. Chưa kiểm được hai công trình so sánh có tính phần khối lượng này vào số của họ không.

---

## `HC-011` — Ngưỡng nhiễu của dự án ước lượng từ n=3, khoảng bất định rộng gấp 12 lần

**Ngày:** 2026-08-22 · **Nguồn:** truy lại `QD-012` theo câu hỏi của người dùng

`R-L 0,0059` và `Key-F1 0,0085` là độ lệch chuẩn mẫu giữa **3 seed**. Với n=3, khoảng tin
cậy 95% của σ thật là **[0,0031 – 0,0372]** và **[0,0044 – 0,0536]** — rộng gấp 12 lần từ
đầu này sang đầu kia.

Ba giới hạn phải nêu trong bài báo:

1. **n=3.** Con số có thể lệch 6 lần theo cả hai hướng. Không được trình bày như hằng số.
2. **Là SD của một hệ, không phải của hiệu.** Dùng ±1 SD làm ngưỡng phán "A hơn B" là dùng
   sai công cụ, và theo hướng **dễ dãi**: tiêu chí ~95% cho hiệu cần ~0,0096 (R-L) và
   ~0,0140 (Key-F1). Xem `QD-017`.
3. **Đo trên student TransMTL, tập test.** Áp cho teacher (kiến trúc khác) hoặc cho `val` là
   ngoại suy. Với teacher, `QD-017` chuyển sang paired bootstrap.

Ngoài ra huấn luyện không tái lập từng bit dù cố định seed (đo 2026-08-19: cùng seed 42,
ROUGE-1 epoch 1 ra 0,1520 rồi 0,1523), nên các số này là **chặn trên** của nhiễu seed thuần
tuý — điểm này `QD-012` đã ghi.

**Khi nào hết hạn chế:** TN-08 chạy 3 seed cấu hình đầy đủ; gộp 6 lần chạy cho ước lượng
tốt hơn. Vẫn là n nhỏ.

---

## `HC-012` — Nhãn giả sinh TRONG MẪU: hai pha của Stage 1 dùng chung một tập

**Ngày:** 2026-08-22 · **Phát hiện bởi:** thầy hướng dẫn của người dùng, qua câu hỏi
*"Phần chia dữ liệu 2 phần (build pre-trained models, self-learning) thế nào?"*

**Vấn đề.** `scripts/cross_check.py` sinh nhãn giả trên **chính tập `train`** mà hai giáo
viên vừa được fine-tune. Không có phần chia nào giữa pha *build* và pha *self-learning*.

**Vì sao nghiêm trọng.** Mô hình đã fine-tune trên `train` đã nhớ một phần tập đó. Khi nó
sinh từ khoá cho một bài **trong train** và ta coi đồng thuận là bằng chứng "nhãn vàng bị
thiếu", ta chủ yếu đọc lại tín hiệu huấn luyện của chính nó. Huấn luyện tiếp trên nhãn giả
ấy thì giáo viên **tự xác nhận chính mình**, và mọi cải thiện đo được sau học chéo không
tách khỏi hiệu ứng đó.

Điều này làm **giả thuyết cơ chế ở `E1/METHOD` không kiểm chứng được** dưới thiết kế hiện
tại — không phải sai, mà là không đo được.

**Cách sửa — sinh ngoài mẫu (cross-fitting, chuẩn out-of-fold của stacking):**

```
Chia train thành A và B
  fit trên A -> sinh nhãn giả cho B
  fit trên B -> sinh nhãn giả cho A     (mọi nhãn giả từ mô hình CHƯA thấy bài đó)
Huấn luyện giáo viên cuối trên TOÀN BỘ train + nhãn giả
val/test giữ nguyên
```

**Chi phí:** không phải 4×. Mỗi mô hình fold huấn luyện trên một nửa dữ liệu, hai fold cộng
lại bằng đúng một lần chạy toàn tập → tổng là **2×** (một cho các mô hình fold, một cho
giáo viên cuối), khoảng 14 giờ thêm.

**Phép đo phải chạy TRƯỚC khi quyết.** Đo Key-F1 của giáo viên trên 2 000 bài `train` so với
2 000 bài `val`:
- chênh trong ngưỡng nhiễu `0,0085` → nhớ ít, rò rỉ không đáng kể, cross-fitting là thủ tục
- chênh lớn → nhớ nhiều, mọi nhãn giả sinh trong mẫu đều nhiễm

**ĐÃ ĐO 2026-08-22 20:20** — `scripts/do_ghi_nho.py`, ViT5-base đa nhiệm epoch 6,
2 000 bài mỗi tập, beam 4:

| | TRAIN | VAL | chênh |
|---|---|---|---|
| micro F1 | **0,5713** | 0,3750 | **+0,1963** = **23,1 lần** ngưỡng nhiễu |
| nhóm CÓ SẴN | 0,6885 | 0,4763 | +0,2122 |
| **nhóm VẮNG** | **0,3956** | **0,2186** | **+0,1770** (+81% tương đối) |

**Kết luận: nhớ rất nhiều. Cross-fitting BẮT BUỘC.**

Dòng quan trọng nhất là dòng cuối. Nhóm VẮNG là **đúng nhóm mà nhãn giả đồng thuận nhắm
tới**, và nó cao hơn 81% trên train. Ước lượng thô: `(0,3956−0,2186)/0,3956 ≈ 45%` năng
lực biểu kiến ở nhóm vắng là hiện vật của ghi nhớ, không phải tri thức tổng quát.

Nếu chạy `cross_check.py` như đã viết, nhãn giả thu được chủ yếu là ký ức, và giả thuyết
cơ chế ở `E1/METHOD` sẽ được "xác nhận" bởi một phép đo hỏng — đúng kiểu tự lừa mà toàn bộ
khung `A_`/`B_`/`C_` được lập ra để chặn.

**Trạng thái:** `TN-05` **BỊ CHẶN**. `cross_check.py` **không được chạy trên train** dưới
thiết kế hiện tại. Phải cài cross-fitting trước. Chi phí 2×, khoảng 14 giờ.

---

## `HC-013` — `branch_key` gần như bất biến theo từ, mà `QD-010` gắn chưng cất MỨC TỪ vào đó

**Ngày:** 2026-08-23 · **Nguồn:** đo khi viết `scripts/probe_encoder.py`

Đo trên `base_s42.pt`, một bài 200 từ, xác nhận bằng cách chạy **chính `TransformerMTL`**
(số khớp tới 4 chữ số thập phân):

| biểu diễn | std tổng | **std GIỮA các từ** |
|---|---|---|
| encoder chung (trước MMoE) | 0,9778 | **0,6398** |
| `branch_key` (sau MMoE) | 4,9598 | **0,0203** |

Sau MMoE, các vector từ gần như **trùng nhau** — biến thiên giữa các từ nhỏ hơn **31 lần**.

Đầu từ khoá vẫn đọc đúng chỗ đó (`key_emissions = final_key_proj(enc_out_key)`) và học sinh
vẫn đạt Key-F1 `0,4331`, nên thông tin mức từ **có tồn tại** — nó chỉ nằm ở biên độ rất nhỏ
mà `final_key_proj` + CRF được huấn luyện 100 epoch để khuếch đại.

**Câu hỏi thiết kế chưa ai đặt ra.** `QD-010` chốt điểm gắn chưng cất là **sau MMoE**, và
hàm mất mát chưng cất so đặc trưng **mức từ** của giáo viên với `branch_key`. Nhưng
`branch_key` là biểu diễn gần như bất biến theo từ. Ép nó khớp đặc trưng giáo viên (std
giữa các từ `~0,64`) là ép nó thay đổi bản chất, không phải tinh chỉnh nó.

Hai khả năng, chưa phân biệt được:
- **Chưng cất sẽ hỏng**: kéo `branch_key` ra khỏi chế độ mà `final_key_proj` + CRF đã học,
  làm sập nhánh từ khoá (`RESCUE` sẽ phải cứu liên tục — `HC-006` cho thấy nó đã phải cứu
  2–12 lần mỗi lần chạy ngay cả khi **không** chưng cất).
- **Chưng cất sẽ giúp**: chính vì `branch_key` nghèo thông tin mức từ nên bơm thêm vào là
  đúng chỗ.

**Chưa kiểm được, và không thể kiểm bằng lập luận.** Vòng huấn luyện FKD đầy đủ **chưa chạy
lần nào** (`cache/` còn rỗng). Đây là rủi ro phải nêu trước khi chạy TN-06, không phải sau.

**Việc cần làm:** khi chạy FKD lần đầu, theo dõi std giữa các từ của `branch_key` theo epoch
và số lần `RESCUE` kích hoạt. Nếu `RESCUE` kích hoạt nhiều hơn hẳn baseline thì khả năng thứ
nhất đang xảy ra.
