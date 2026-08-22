> **🟪 E — VẬT LIỆU BÀI BÁO** · Claude tổng hợp từ `C_` và `D_` · Bạn dùng khi viết bài · Mọi con số phải truy được về một `TN-xx`

# E1 — SỔ TAY LẬP LUẬN ★

**Đây là file tạo ra khác biệt giữa một bài báo liệt kê số liệu và một bài báo thuyết phục.**

## Vấn đề file này giải quyết

Trong suốt quá trình nghiên cứu, Claude và bạn sẽ giải thích rất nhiều điều:

- vì sao chọn cách này thay vì cách kia
- vì sao kết quả lại ra như vậy
- vì sao phương pháp của bài báo khác thất bại trên dữ liệu của ta
- vì sao một con số nhìn có vẻ tốt nhưng thật ra không có ý nghĩa

Những lời giải thích đó **chính là phần "tại sao" của bài báo** — phần mà người phản
biện đánh giá cao nhất và cũng là phần khó viết lại nhất vào tuần cuối trước hạn nộp.
Nếu không ghi ngay lúc nghĩ ra, chúng biến mất.

## Cách dùng

Mỗi khi trong lúc làm việc xuất hiện một lập luận đáng giá — dù đang debug, đang đọc
kết quả, hay đang tranh luận — ghi ngay vào đây kèm nhãn cho biết sẽ dùng ở mục nào
của bài báo. **Không cần viết hay.** Viết đúng ý là đủ; câu chữ sửa sau.

Đến lúc viết bài, bạn lọc theo nhãn và đã có sẵn nguyên liệu.

---

## Bảng tra nhanh

| Mã | Nhãn mục bài báo | Lập luận một dòng | Độ mạnh | Bằng chứng |
|---|---|---|---|---|
| LL-01 | `DISCUSSION` `LIMITATION` | Key-F1 của mọi mô hình trích xuất trên bộ này bị chặn cứng quanh 0,60 vì chỉ 60,3% từ khoá vàng có mặt trong 512 token đầu | mạnh | Đo dữ liệu 2026-08-17 (chờ mã `TN-00`) |
| LL-02 | `METHOD` `LIMITATION` | Cơ chế kiểm tra chéo phải là ràng buộc mềm, vì chỉ 43,3% từ khoá vàng xuất hiện trong tóm tắt vàng | mạnh | Đo dữ liệu 2026-08-17 (chờ mã `TN-00`) |
| LL-03 | `INTRO` `METHOD` | Chưng cất theo logit bỏ phí phần lớn tri thức của giáo viên vì phân phối đầu ra đã nén mất cấu trúc biểu diễn | vừa | Lý thuyết + sẽ đo bằng nhánh đối chứng logit-KD |
| LL-04 | `METHOD` | Giáo viên phải là mục tiêu giám sát chứ không phải đầu vào, nếu không mô hình mất tính độc lập lúc suy luận | mạnh | Ràng buộc `A1` §8.1 + số đo tham số |
| LL-05 | `SETUP` | ~~Chọn Combined kèm hai sàn cứng~~ → **thay bằng**: hai chỉ số chính ngang hàng, Combined là đại lượng dẫn xuất, kèm luật phân xử ghi trước | vừa | `QD-006` *(thay `QD-001`)* |
| LL-06 | `METHOD` | Phép `min` giữa hai bản đồ độ nổi bật lọc được nhiễu riêng của từng giáo viên, cho học sinh dung lượng hạn chế học phần đáng tin trước | vừa | `TN-08` vs `TN-07` |
| LL-07 | `METHOD` `ABLATION` | Cổng đồng thuận không thêm tham số nào, nên ablation của nó khớp tham số tuyệt đối — điều người phản biện kiểm tra đầu tiên | mạnh | Thiết kế, `QD-008` |
| LL-08 | `METHOD` | Cross-attention của decoder là đại lượng đúng để trả lời "bản tóm tắt nhìn vào đâu", đúng câu hỏi gốc của nghiên cứu | vừa | `QD-008` |

**Nhãn mục bài báo:** `INTRO` `RELATED` `METHOD` `SETUP` `RESULT` `ABLATION`
`DISCUSSION` `LIMITATION` `FUTURE`

**Độ mạnh:**
- **mạnh** — có thí nghiệm trong nghiên cứu này chứng minh
- **vừa** — có tài liệu ngoài hỗ trợ, hoặc lý lẽ chặt nhưng chưa đo
- **yếu** — mới là trực giác, **không được dùng như khẳng định trong bài báo**

---

## LL-01 — Trần recall của bài toán trích xuất từ khoá trên bộ dữ liệu này là khoảng 0,60, do bản chất của nhãn chứ không do mô hình

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Nhãn | `DISCUSSION` `LIMITATION` |
| Độ mạnh | mạnh |

**Lập luận** — Vì nhãn từ khoá là tag do biên tập viên đặt theo chủ đề chứ không phải cụm
từ trích từ văn bản, chỉ 60,3% từ khoá vàng thật sự xuất hiện trong 512 token đầu của bài;
do đó recall của **mọi** mô hình trích xuất trên bộ này bị chặn cứng quanh mức đó.

**Giải thích đầy đủ** *(cơ chế)* — Quy trình gán nhãn quyết định trần này. Biên tập viên
gán tag theo hiểu biết về chủ đề bài viết, không có ràng buộc phải dùng đúng chữ có trong
bài. Kết quả là tồn tại một lớp tag khái quát hoá không xuất hiện nguyên văn ở bất kỳ đâu
trong văn bản. Một mô hình **gán nhãn chuỗi** (BIOES + CRF) chỉ có thể chọn ra các span
có sẵn trong đầu vào — nó không có khả năng sinh ra chữ không tồn tại. Vì vậy phần từ khoá
không xuất hiện trong văn bản là vùng mà kiến trúc này *về nguyên tắc* không với tới được.

Số đo trên cả hai tập độc lập, trùng khớp nhau:

| Phạm vi tìm | train.csv | test.csv |
|---|---|---|
| Toàn bộ nội dung bài | 65,2% | 65,2% |
| 512 token đầu (đầu vào mô hình) | **60,3%** | **60,5%** |
| Trong bản tóm tắt vàng | 43,3% | 43,2% |

Hệ quả để diễn giải kết quả: Key-Recall 0,4921 của OntoKG-TransMTL tương đương **81,6% của
trần khả thi**, chứ không phải "chưa được một nửa" như con số tuyệt đối gợi ra.

**Bằng chứng**
| Loại | Nguồn |
|---|---|
| Thí nghiệm trong nghiên cứu này | Đo dữ liệu 2026-08-17 — **cần cấp mã `TN-00` và ghi vào `C2` ở Bước 4** |
| Tài liệu ngoài | — |
| Suy luận lý thuyết | Mô hình gán nhãn chuỗi không thể sinh token ngoài đầu vào |

**Điểm yếu của lập luận này** — Phép đo dùng khớp chuỗi thô sau khi chuẩn hoá (thường và
gộp khoảng trắng). Nó **không** bắt được các biến thể hình thái, viết tắt, hay cách viết
khác của cùng một khái niệm. Con số 60,3% vì vậy là **cận dưới** của trần thật; trần thật
có thể cao hơn vài điểm. Cần nói rõ điều này trong bài, nếu không reviewer sẽ chỉ ra.

**Câu phản biện có thể gặp** — "Trần 60,3% của các anh đo bằng khớp chuỗi chính xác; nếu
dùng khớp mềm thì sao?" → Cần chạy thêm một phép đo với khớp mềm trước khi đưa con số vào
bài. Đã ghi vào `E7` ở Bước 7.

**Đã dùng ở đâu trong bản thảo** — *(điền khi viết)*

---

## LL-02 — Cơ chế kiểm tra chéo giữa hai giáo viên phải là ràng buộc mềm, vì tiền đề của nó chỉ đúng với 43,3% từ khoá

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Nhãn | `METHOD` `LIMITATION` |
| Độ mạnh | mạnh |

**Lập luận** — Ý tưởng "ép biểu diễn của giáo viên tóm tắt phải khớp với vùng từ khoá mà
giáo viên từ khoá tìm thấy" chỉ có cơ sở với 43,3% số từ khoá vàng; áp nó thành ràng buộc
cứng sẽ dạy mô hình một quan hệ **không tồn tại** trong phần lớn dữ liệu.

**Giải thích đầy đủ** *(cơ chế)* — Giả thuyết cốt lõi của phương pháp là "bản tóm tắt tốt
phải bao hàm các thực thể từ khoá cốt lõi". Đo thực tế cho thấy quan hệ này tồn tại nhưng
thưa: chỉ 43,3% (train) / 43,2% (test) từ khoá vàng xuất hiện trong tóm tắt vàng, dù 83,8%
số bài có **ít nhất một** từ khoá xuất hiện trong tóm tắt.

Hai con số này gợi ra đúng hình dạng của thiết kế cần có:
- Vì 83,8% bài có ít nhất một cặp khớp → tín hiệu **có thật** và đủ phổ biến để học được.
- Vì chỉ 43,3% từ khoá riêng lẻ khớp → không được phạt mô hình mỗi khi một từ khoá vắng
  mặt trong tóm tắt; làm vậy là ép mô hình khớp nhiễu.

Kết luận thiết kế: hàm mất mát kiểm tra chéo nên tính ở **mức bài** (bài này có sự tương
hợp giữa hai góc nhìn hay không) hoặc **mức span có trọng số**, chứ không phải ràng buộc
cứng theo từng từ khoá.

**Bằng chứng**
| Loại | Nguồn |
|---|---|
| Thí nghiệm trong nghiên cứu này | Đo dữ liệu 2026-08-17 — **cần cấp mã `TN-00`** |
| Tài liệu ngoài | — |
| Suy luận lý thuyết | Ràng buộc cứng trên quan hệ chỉ đúng 43% sẽ tối ưu về phía nhiễu |

**Điểm yếu của lập luận này** — Cùng hạn chế của `LL-01`: đo bằng khớp chuỗi thô. Một từ
khoá có thể được tóm tắt diễn đạt lại bằng từ đồng nghĩa mà phép đo không bắt được. Con số
43,3% là cận dưới; quan hệ ngữ nghĩa thật có thể dày hơn. Điều này **củng cố** kết luận
(dùng ràng buộc mềm ở mức biểu diễn thay vì khớp chuỗi) chứ không làm nó yếu đi.

**Câu phản biện có thể gặp** — "Nếu tiền đề chỉ đúng 43% thì vì sao cơ chế của anh vẫn có
tác dụng?" → Câu trả lời phải dựa vào ablation: cấu hình có kiểm tra chéo so với cấu hình
hai giáo viên không kiểm tra chéo. Đây chính là lý do baseline #5 tồn tại trong `A4` §4.

**Đã dùng ở đâu trong bản thảo** — *(điền khi viết)*

---

## LL-03 — Chưng cất theo logit bỏ phí phần lớn tri thức của giáo viên

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Nhãn | `INTRO` `METHOD` |
| Độ mạnh | **vừa** — mới là lý lẽ, **chưa đo trong nghiên cứu này** |

**Lập luận** — Phân phối xác suất ở lớp cuối là một phép chiếu mất mát rất mạnh từ không
gian biểu diễn của giáo viên; chưng cất theo đặc trưng giữ lại được cấu trúc mà chưng cất
theo logit đã vứt bỏ.

**Giải thích đầy đủ** *(cơ chế)* — Với nhánh từ khoá, logit của giáo viên là phân phối trên
5 nhãn BIOES tại mỗi vị trí; toàn bộ hiểu biết của một mô hình 135M tham số về ngữ nghĩa
thực thể bị nén xuống còn 5 con số. Với nhánh tóm tắt, logit là phân phối trên từ điển —
giàu hơn, nhưng vẫn là phân phối *trên không gian từ vựng của giáo viên*, không phải cấu
trúc quan hệ giữa các vị trí. Biểu diễn ẩn giữ được hình học: những vùng văn bản nào gần
nhau về ngữ nghĩa, câu nào là trung tâm, thực thể nào liên quan tới thực thể nào.

**Bằng chứng**
| Loại | Nguồn |
|---|---|
| Thí nghiệm trong nghiên cứu này | **Chưa có** — nhánh đối chứng logit-KD (`YC-08`) sinh ra chính để kiểm chứng lập luận này |
| Tài liệu ngoài | Cần bổ sung ở Bước 2 vào `E6` (dòng FitNets/TinyBERT và các công trình feature-based KD) |
| Suy luận lý thuyết | Số chiều thông tin: 5 nhãn BIOES so với vector 768 chiều mỗi vị trí |

**Điểm yếu của lập luận này** — Đây là **niềm tin dẫn đường của cả dự án nhưng chưa được
chứng minh trên dữ liệu này**. Nếu nhánh logit-KD hoá ra ngang bằng hoặc tốt hơn feature-KD,
lập luận này sai và bài báo phải kể lại câu chuyện khác. Tuyệt đối không được viết vào bài
như một khẳng định cho tới khi có số của `YC-08`.

**Câu phản biện có thể gặp** — "Nhiều công trình cho thấy logit-KD đơn giản lại mạnh bất
ngờ. Anh có so không?" → Có, đó là `YC-08`, và câu trả lời phải là số kèm kiểm định thống kê.

**Đã dùng ở đâu trong bản thảo** — *(điền khi viết)*

---

## LL-04 — Giáo viên phải là mục tiêu giám sát, không phải đầu vào

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Nhãn | `METHOD` |
| Độ mạnh | mạnh |

**Lập luận** — Đưa embedding của mô hình tiền huấn luyện vào làm đầu vào cho học sinh sẽ
huỷ bỏ chính tính chất khiến mô hình đáng công bố: khả năng chạy độc lập với 36M tham số.

**Giải thích đầy đủ** *(cơ chế)* — Chi tiết đầy đủ đã ghi ở `QA-001`. Tóm tắt cơ chế: nếu
đường suy luận có một cạnh phụ thuộc vào PhoBERT hoặc ViT5, thì chi phí thực tế của hệ
thống là tổng của cả ba mô hình, và mọi tuyên bố về tính gọn nhẹ đều sai. Chưng cất giải
quyết bằng cách chuyển phụ thuộc từ *thời điểm suy luận* sang *thời điểm huấn luyện* — giáo
viên định hình trọng số học sinh rồi biến mất.

**Bằng chứng**
| Loại | Nguồn |
|---|---|
| Thí nghiệm trong nghiên cứu này | `YC-04` sẽ đo trực tiếp: số tham số nạp lúc suy luận |
| Tài liệu ngoài | — |
| Suy luận lý thuyết | Ràng buộc kiến trúc, xem `QA-001` |

**Điểm yếu của lập luận này** — Lập luận đúng nhưng **chưa** trả lời được câu hỏi khó hơn:
liệu tri thức có thật sự nội hoá được không, hay chỉ nội hoá được một phần nhỏ. Công trình
trước cho bằng chứng nội hoá với đồ thị tri thức, chưa phải với đặc trưng PLM.

**Câu phản biện có thể gặp** — "Làm sao chứng minh học sinh thật sự học được tri thức của
giáo viên chứ không chỉ được lợi từ hiệu ứng điều hoà của các lớp chiếu thêm vào?"
→ Đối chứng nhiễu (`YC-09`) sinh ra chính để trả lời câu này.

**Đã dùng ở đâu trong bản thảo** — *(điền khi viết)*

---

## LL-06 — Phép `min` giữa hai bản đồ độ nổi bật lọc được nhiễu riêng của từng giáo viên

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Nhãn | `METHOD` |
| Độ mạnh | **vừa** — lý lẽ chặt, chưa đo |

**Lập luận** — Vì hai giáo viên được huấn luyện cho hai tác vụ khác nhau nên chúng sai theo
những kiểu khác nhau; phần giao nhau của hai bản đồ độ nổi bật vì thế có tỉ lệ tín hiệu
trên nhiễu cao hơn từng bản đồ riêng lẻ.

**Giải thích đầy đủ** *(cơ chế)* — PhoBERT-CRF gán độ nổi bật cao cho các cụm *trông giống*
từ khoá về mặt hình thái và ngữ cảnh cục bộ, kể cả khi cụm đó không quan trọng với nội dung
chính. ViT5 gán chú ý cao cho vùng văn bản mà nó dùng để viết tóm tắt, kể cả khi vùng đó là
câu chuyển tiếp không chứa thực thể nào. Hai loại lỗi này **độc lập về nguyên nhân**. Phép
`min` chỉ giữ lại những từ vượt ngưỡng ở **cả hai** góc nhìn — tức những từ vừa mang hình
thái từ khoá vừa được bộ tóm tắt thật sự dùng tới.

Điều này quan trọng đặc biệt với học sinh 36M: dung lượng biểu diễn hạn chế nên thứ tự ưu
tiên học là có thật, không phải chuyện phụ. Cho học sinh học mọi tín hiệu với trọng số bằng
nhau là buộc nó chia đều dung lượng cho cả phần đáng tin lẫn phần nhiễu.

**Bằng chứng**
| Loại | Nguồn |
|---|---|
| Thí nghiệm trong nghiên cứu này | **Chưa có** — `TN-08` đối chứng `TN-07` sẽ đo (`GT-3`) |
| Tài liệu ngoài | Cần bổ sung ở Bước 7: dòng công trình về lọc nhiễu bằng đồng thuận nhiều mô hình |
| Suy luận lý thuyết | Hai nguồn lỗi độc lập → giao của hai tập tin cậy có độ chính xác cao hơn |

**Điểm yếu của lập luận này** — Giả định "hai loại lỗi độc lập" **chưa được kiểm chứng**.
Nếu cả hai giáo viên cùng bị hút về những từ tần suất cao thì lỗi tương quan mạnh, và phép
`min` không lọc được gì. Phép kiểm rẻ: đo tương quan giữa $m_{key}$ và $m_{sum}$ trước khi
chạy `TN-08` — nếu tương quan quá cao thì cổng đồng thuận gần như vô nghĩa.

**Câu phản biện có thể gặp** — "Vì sao dùng `min` mà không phải tích, trung bình hình học,
hay một cổng học được?" → Cần trả lời bằng ablation nhỏ hoặc bằng lý lẽ: `min` là phép hợp
lưu bảo thủ nhất, đúng tinh thần "chỉ tin khi cả hai cùng nói".

**Đã dùng ở đâu trong bản thảo** — *(điền khi viết)*

---

## LL-07 — Cổng đồng thuận không thêm tham số, nên ablation của nó là ablation sạch ★

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Nhãn | `METHOD` `ABLATION` |
| Độ mạnh | **mạnh** — là tính chất của thiết kế, kiểm chứng bằng phép đếm tham số |

**Lập luận** — Vì bản đồ đồng thuận chỉ sinh ra một trọng số vô hướng cho mỗi vị trí chứ
không chứa tham số học được nào, cấu hình có cổng đồng thuận và cấu hình không có nó **giống
hệt nhau về số tham số** — nên chênh lệch kết quả giữa chúng không thể quy cho kích thước mô hình.

**Giải thích đầy đủ** *(cơ chế)* — Quy tắc mà `Pipeline_template.md` đặt ở Bước 6 — *"khi bỏ
một thành phần, phải khớp lại số tham số, nếu không thì phần chênh lệch bị gán nhầm cho ý
tưởng thay vì cho kích thước mô hình"* — là mục người phản biện kiểm tra đầu tiên ở mọi bài
báo có ablation. Phần lớn cơ chế "chú ý" hay "hợp nhất" trong tài liệu **không** thoả được
điều này, vì chúng mang theo ma trận trọng số riêng.

Ở đây $\lambda_A = 0$ cho ra đúng cấu hình `BL-5` và $\lambda_A > 0$ cho ra cấu hình đầy đủ,
trên **cùng một tập tham số**. Đây là ablation lý tưởng: một siêu tham số vô hướng bật/tắt
đúng một cơ chế.

**Bằng chứng**
| Loại | Nguồn |
|---|---|
| Thí nghiệm trong nghiên cứu này | Phép đếm tham số ở `TN-07` và `TN-08` sẽ xác nhận |
| Suy luận lý thuyết | $\omega_i = 1 + \lambda_A A(i)$ là vô hướng, $A(i)$ tính từ giáo viên đóng băng |

**Điểm yếu của lập luận này** — Khớp tham số không có nghĩa là khớp **chi phí huấn luyện**:
tính $A(i)$ vẫn cần một lần chạy giáo viên (đã cache). Và nó không loại trừ khả năng cải
thiện đến từ hiệu ứng điều hoà của việc **đánh trọng số lệch** nói chung, chứ không phải từ
nội dung đồng thuận cụ thể. Muốn loại trừ khả năng đó cần một đối chứng nữa: trọng số ngẫu
nhiên có cùng phân bố với $A(i)$.

**Câu phản biện có thể gặp** — "Cải thiện của anh có phải chỉ vì đánh trọng số không đều,
bất kể trọng số đó là gì?" → Đáng thêm một cấu hình đối chứng "trọng số ngẫu nhiên cùng
phân bố". Rẻ, và chặn đứng được câu hỏi này. **Đề xuất bổ sung vào `B5` khi còn suất.**

**Đã dùng ở đâu trong bản thảo** — *(điền khi viết)*

---

## LL-08 — Cross-attention của decoder là đại lượng đúng để hỏi "bản tóm tắt nhìn vào đâu"

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Nhãn | `METHOD` |
| Độ mạnh | **vừa** |

**Lập luận** — Câu hỏi gốc của nghiên cứu là *"bản tóm tắt có bao hàm các thực thể từ khoá
không"*, và đó là câu hỏi về việc **dùng vùng nào của văn bản nguồn** — nên cross-attention
của decoder, chứ không phải trạng thái encoder, mới là đại lượng trả lời trực tiếp.

**Giải thích đầy đủ** *(cơ chế)* — Trạng thái ẩn của encoder cho biết mô hình *hiểu* mỗi
vùng văn bản như thế nào; nó tồn tại kể cả với những vùng mà bộ sinh không bao giờ dùng tới.
Cross-attention khi giải mã cho biết ở mỗi bước viết, mô hình **rút thông tin từ đâu**. Cộng
dồn khối lượng chú ý qua mọi bước giải mã cho ta một bản đồ trên chuỗi nguồn: "bản tóm tắt
này được xây từ những chỗ này của bài báo".

Đặt cạnh bản đồ từ khoá của PhoBERT — cũng trên đúng chuỗi nguồn đó — ta có hai đại lượng
**cùng miền, cùng đơn vị vị trí**, nên so sánh chúng là phép so sánh có nghĩa. Đây là điều
khiến cơ chế đồng thuận khả thi mà không cần gỡ đóng băng giáo viên nào (`RR-04`).

**Bằng chứng**
| Loại | Nguồn |
|---|---|
| Thí nghiệm trong nghiên cứu này | **Chưa có** — `GT-3b` (`TN-10`) sẽ kiểm chứng cơ chế |
| Tài liệu ngoài | Cần bổ sung: dòng công trình dùng attention làm giải thích/độ nổi bật |
| Suy luận lý thuyết | Cross-attention là phân phối trên vị trí nguồn theo định nghĩa |

**Điểm yếu của lập luận này** — Có một tranh luận lâu năm trong lĩnh vực về việc **attention
có phải là lời giải thích hay không**. Trọng số chú ý cao không nhất thiết đồng nghĩa với
"thông tin này được dùng". Bài báo không nên tuyên bố attention *giải thích* mô hình; chỉ nên
dùng nó như một **tín hiệu độ nổi bật có ích**, và để kết quả thực nghiệm (`GT-3b`) nói thay.

**Câu phản biện có thể gặp** — "Attention is not explanation — sao anh dùng nó làm bản đồ độ
quan trọng?" → Phải trả lời trước trong bài: ta không tuyên bố nó là lời giải thích, ta chỉ
dùng nó như tín hiệu, và tính hữu ích của tín hiệu được kiểm chứng bằng ablation chứ không
bằng lời. Chép sang `E7`.

**Đã dùng ở đâu trong bản thảo** — *(điền khi viết)*

---

## Ba loại lập luận nên ghi mà người ta hay bỏ sót

**1. Vì sao cách làm hiển nhiên lại không dùng được**
Người phản biện luôn hỏi *"sao không dùng luôn X?"*. Nếu bạn đã thử X và nó hỏng, đó
là một lập luận rất mạnh — nhưng chỉ khi ghi lại lúc đó, kèm số liệu.

**2. Vì sao một kết quả tốt lại KHÔNG chứng minh điều ta muốn chứng minh**
Tự bắt được giới hạn của chính mình trước khi người phản biện bắt được. Việc này biến
một điểm yếu thành một đoạn phân tích sắc sảo.

**3. Vì sao kết quả âm tính vẫn có giá trị**
Chứng minh một hướng phổ biến không hiệu quả trong bối cảnh này là đóng góp thật —
nhưng phải lập luận được vì sao nó không hiệu quả, chứ không chỉ báo rằng nó không chạy.

---

## `METHOD` — Vì sao học chéo nhắm vào nhóm VẮNG, không nhắm vào epoch

*(Ghi 2026-08-22, dùng cho phần Method của bài báo)*

Khoảng cách giữa giáo viên và học sinh ở nhánh từ khoá **không phải một khoảng cách đồng
nhất**. Tách theo hai nhóm nhãn vàng thì nó đảo dấu:

| | nhóm CÓ SẴN (57,3%) | nhóm VẮNG (42,7%) | đầy đủ |
|---|---|---|---|
| Học sinh TransMTL_v2 | **0,6063** | 0,0000 | 0,4331 |
| Giáo viên sinh (BARTpho) | 0,4685 | **0,2263** | 0,3662 |

Học sinh **hơn** giáo viên `0,1378` ở phần cả hai đều làm được, và chỉ thua ở phần nó
**bằng 0 vì cấu trúc** — bộ gán nhãn BIOES chỉ đánh dấu được dãy từ liên tiếp có sẵn trong
bài, nên 42,7% nhãn vàng nằm ngoài tầm với của nó bất kể huấn luyện bao lâu (`HC-010`).

Điều đó xác định **cơ chế** mà một bước cải thiện phải đi qua:

- **Tăng epoch / tăng cỡ mô hình** đẩy nhóm CÓ SẴN. Đó là nơi học sinh đã mạnh sẵn sau 100
  epoch chuyên biệt cộng `RESCUE`. Đo được: đà tăng của giáo viên giảm một nửa mỗi epoch.
- **Học chéo + nhãn giả đồng thuận** đẩy nhóm VẮNG. Hai giáo viên cùng sinh ra một cụm
  không có trong nhãn vàng, cùng cho điểm cao → nhiều khả năng đó là nhãn vàng **bị thiếu**
  chứ không phải ảo giác. Cơ chế này không giúp gì cho nhóm CÓ SẴN, nhưng nó là cơ chế duy
  nhất trong tầm tay chạm được vào 42,7% kia.

**Lập luận cho bài báo:** giá trị của giáo viên trong khung này không nằm ở chỗ nó giỏi hơn
học sinh **nói chung** — nó không giỏi hơn. Nó nằm ở chỗ nó biết một thứ mà học sinh **không
thể biết** do giới hạn kiến trúc. Đó là một lý do chưng cất khác với lý do thông thường
("thầy giỏi hơn trò"), và nó đo được: `0,2263` so với `0,0000`.

**Điều này chưa được kiểm chứng.** Nó là giả thuyết cơ chế, không phải kết quả. Phép thử là
`TN-05`: nếu nhãn giả đồng thuận nâng được nhóm VẮNG của giáo viên mà không hạ nhóm CÓ SẴN,
lập luận đứng; nếu nó chỉ thêm nhiễu, lập luận đổ và phải ghi vào `D4`.
