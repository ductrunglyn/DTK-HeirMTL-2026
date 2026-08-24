> **⬜ C — CLAUDE TỰ GHI** · Claude tự cập nhật trong lúc làm việc · Bạn **không cần** đụng vào, chỉ xem khi muốn biết đã làm gì

# C4 — NHẬT KÝ LỖI

Chỉ ghi lỗi mất **hơn 30 phút** để tìm ra, hoặc lỗi làm sai kết quả.
Lỗi gõ nhầm sửa trong một phút thì không cần ghi.

---

## LOI-XXX — <biểu hiện, không phải nguyên nhân>

| Mục | Nội dung |
|---|---|
| Ngày | |
| Mức độ | chặn / nặng / vừa / nhẹ |
| Trạng thái | ĐANG MỞ / ĐÃ SỬA / KHÔNG SỬA / TÁI PHÁT |

**Biểu hiện** *(dán nguyên văn thông báo lỗi hoặc kết quả sai)*

**Cách tái hiện**
```bash
```

**Đã thử và loại trừ** *(giữ cả những phán đoán sai — chúng ngăn người sau đi lại)*
1. Nghi ___ → loại vì ___

**Nguyên nhân gốc** *(cơ chế, không phải vị trí dòng code)*

**Cách sửa** — file nào, commit nào

**Vì sao trước đó không phát hiện được** ← mục quan trọng nhất

**Đã thêm gì để không tái phát** *(test / assert / mục kiểm tra)*

**Ảnh hưởng đến kết quả nào**
*(liệt kê TN-xx phải chạy lại hoặc đánh dấu HỎNG — bỏ sót mục này là cách một con số
sai lọt vào bài báo)*

**Thời gian mất** — chẩn đoán ___ giờ, sửa ___ giờ

---

## LOI-001 — `CUDA error: device-side assert triggered` khi chạy giáo viên PhoBERT

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Thời gian mất | ~5 phút *(dưới ngưỡng 30 phút, nhưng ghi lại vì thông báo lỗi hoàn toàn không chỉ ra nguyên nhân và lỗi này sẽ tái diễn)* |
| Trạng thái | ĐÃ SỬA — `fkd/teachers.py` v0.9 |

**Triệu chứng.** `scripts/train_teacher_key.py` chết ngay batch đầu với
`torch.AcceleratorError: CUDA error: device-side assert triggered`, stack trace trỏ vào
`LayerNorm` trong `RobertaEmbeddings.forward` — tức một chỗ **không liên quan gì** tới
nguyên nhân thật.

**Nguyên nhân.** Chỉ số vị trí vượt bảng nhúng vị trí. `vinai/phobert-base` có
`max_position_embeddings=258`, nhưng RoBERTa tính chỉ số vị trí bắt đầu từ
`padding_idx + 1 = 2`, nên độ dài chuỗi tối đa dùng được là **256 token kể cả `<s>` và
`</s>`** → chỉ **254 subword nội dung**. Mã đang đẩy 256 subword nội dung + 2 token đặc
biệt = 258, vượt đúng 2 vị trí.

**Cách sửa.** `PHOBERT_MAX = 254` trong `fkd/teachers.py`, kèm bình luận giải thích ngay
tại chỗ để không ai đặt lại thành 256.

**Dấu hiệu nhận biết lần sau.** Bất kỳ lỗi `device-side assert` nào trỏ vào `LayerNorm`
hoặc `embedding` của mô hình họ BERT/RoBERTa gần như luôn là **chỉ số vượt biên**, không
phải lỗi ở chính LayerNorm. Chạy lại với `CUDA_LAUNCH_BLOCKING=1` để có stack trace thật,
và kiểm giới hạn vị trí trước tiên.

**Ảnh hưởng tới kết luận nghiên cứu.** Không. Phép đo "53,0% từ khoá trong 256 token đầu"
ở `QD-007` đo trên tokenizer BPE của học sinh, không phải PhoBERT, nên quyết định dùng cửa
sổ trượt vẫn nguyên hiệu lực.

---

## LOI-002 — `get_segmenter()` là mã chết; PhoBERT đang chạy trên văn bản CHƯA tách từ

**Ngày** 2026-08-21 · **Phát hiện khi** chuẩn bị chạy TN-03 (cổng G1) ·
**Liên quan** `BH-001` (cùng lớp lỗi), `QD-009`, `HC-007`

**Triệu chứng** — Chạy thử giáo viên từ khoá, log cảnh báo `Khong nap duoc py_vncorenlp`.
Sửa xong (tải mô hình VnCoreNLP + cài `openjdk=21` vào env conda vì máy chỉ có JRE, không
có `javac`, và không có sudo) thì `grep -rn "get_segmenter"` cho đúng **một** kết quả:
chính dòng định nghĩa nó. **Không ai gọi.**

**Nguyên nhân thật — không phải quên nối dây.** `QD-009` chốt rằng cả ba tokenizer (BPE
40k của học sinh, PhoBERT, ViT5) cùng chiếu lên **một lưới từ chung lấy từ văn bản thô**.
`tokenize_by_word()` gọi `tokenizer.encode(w)` trên **từng từ thô**. Nếu cho VnCoreNLP tách
từ trước, PhoBERT sẽ thấy `Thủ_tướng` là **một** từ trong khi học sinh thấy `Thủ` và
`tướng` là **hai** — lưới từ lệch nhau và toàn bộ cơ chế căn chỉnh của `QD-009` hỏng.

Nói cách khác: `get_segmenter()` được viết như một tiện ích, rồi thiết kế lưới từ chung
khiến nó không dùng được nếu không viết thêm phần ánh xạ từ-đã-tách về từ-thô. Nó bị bỏ
lại chứ không bị quên.

**Đã xử lý thế nào** — Giữ **không tách từ**, vì như vậy nhất quán giữa lúc huấn luyện
giáo viên và lúc trích đặc trưng, và giữ nguyên `QD-009`. Cái giá là giáo viên PhoBERT yếu
hơn tiềm năng — ghi thành `HC-007`.

Vẫn sửa `get_segmenter()` cho chạy được (thêm `save_dir`, giữ nguyên cwd vì `py_vncorenlp`
tự đổi thư mục làm việc) và **để lại kèm chú thích rõ vì sao chưa dùng** — nếu cổng G1
trượt sát ngưỡng thì đây là việc đầu tiên phải thử.

**Mất bao lâu** — ~25 phút (tải mô hình, cài JDK, truy đường gọi).

**Dấu hiệu nhận biết lần sau** — Một hàm tiện ích có log cảnh báo tử tế và thông điệp
hướng dẫn cài đặt chi tiết là **dấu hiệu đáng ngờ**, không phải dấu hiệu yên tâm: người
viết đã lường trước nó có thể không chạy, tức là nó chưa từng chạy trong đường chính.
Luôn `grep -rn "<tên hàm>"` trước khi bỏ công sửa nó.

## LOI-003 — Đường huấn luyện giáo viên cắt cứng 254 subword, trái với `QD-007`; cổng G1 lần 1 vô hiệu

**Ngày** 2026-08-21 · **Phát hiện khi** TN-03 báo TRƯỢT cổng G1 ·
**Liên quan** `QD-007`, `HC-001`, `LOI-002`

**Triệu chứng** — Cổng G1 lần chạy đầu: giáo viên PhoBERT đạt Key-F1 **0,2926** trên `val`
so với học sinh **0,4397**. Thua 33% tương đối. Script in kết luận `✗ TRUOT CONG` và đề
nghị dừng hướng theo `YC-12`.

**Vì sao không tin ngay** — Một PhoBERT-base 135M tham số đã tiền huấn luyện mà thua mô
hình 35,83M huấn luyện từ đầu ở chính nhiệm vụ gán nhãn token là điều **bất thường**, không
phải điều tự nhiên. Kết quả bất thường theo hướng bất lợi phải bị nghi ngờ ngang với kết
quả bất thường theo hướng có lợi.

**Nguyên nhân thật** — `KeyDS.__getitem__` có dòng:

```python
ids, wid = ids[:PHOBERT_MAX], wid[:PHOBERT_MAX]   # cat cung 254 subword
```

`QD-007` chốt giáo viên dùng **cửa sổ trượt 2 cửa để phủ đủ 512 token của học sinh**, và
`KeyphraseTeacher.extract()` **có** cài cửa sổ trượt — nhưng chỉ ở đường trích đặc trưng.
Đường huấn luyện và đánh giá thì cắt cứng. Hệ quả đo được trên 400 bài `val`:

| Thiết lập | Trần recall |
|---|---|
| 1 cửa, 254 subword *(đang chạy)* | **0,539** |
| 2 cửa, 476 subword *(đúng `QD-007`)* | **0,595** |
| Học sinh, 512 token BPE *(TN-00)* | 0,603 |

Giáo viên bị ép trần thấp hơn học sinh **6,4 điểm** ngay từ vạch xuất phát. Recall đo được
0,2008 so với trần 0,539 — mới đạt 37% trần, trong khi học sinh đạt 56% trần của nó.

**Đã xử lý thế nào** — Viết lại `KeyDS` thành trải phẳng theo **cửa** (mỗi phần tử dataset
là một cửa, giữ `row_idx`), và viết lại `evaluate()` để **gộp dự đoán về mức bài** trước
khi tách cụm — chấm điểm từng cửa rồi lấy trung bình sẽ là một đại lượng khác hẳn. Ở vùng
chồng lấn, nhãn khác `O` được ưu tiên. Đã đo lại: trần lên 0,595, khớp học sinh.

Đồng thời tăng 3 → 5 epoch, vì quỹ đạo lần 1 (`0,2038 → 0,2854 → 0,2926`) cho thấy vẫn
đang lên chứ chưa bão hoà.

**Mất bao lâu** — ~20 phút chẩn đoán + sửa, sau khi mất ~20 phút chạy lần 1 vô ích.

**Dấu hiệu nhận biết lần sau** — Khi một cấu phần có **hai đường đi** (ở đây: đường huấn
luyện và đường trích đặc trưng), phải kiểm cả hai cùng tuân một quyết định thiết kế. Cửa
sổ trượt được cài đúng ở `extract()` nên đọc lướt qua sẽ tưởng `QD-007` đã được thi hành.
Cụ thể: `grep -n "PHOBERT_MAX" *.py` cho thấy ngay hai chỗ dùng nó theo hai kiểu khác nhau.

**Hệ quả với kết luận nghiên cứu** — **Phán quyết cổng G1 lần 1 VÔ HIỆU.** Không được ghi
vào `C3` như một kết quả âm tính, và tuyệt đối không được dùng làm căn cứ dừng hướng.

## LOI-004 — Giáo viên từ khoá đấu tay không với mất cân bằng lớp 99:1 mà học sinh có hai lớp giáp

**Ngày** 2026-08-21 · **Phát hiện khi** truy vì sao sửa `LOI-003` không cải thiện gì ·
**Liên quan** `LOI-003`, `HC-001`

**Triệu chứng** — Sau khi sửa cắt cửa sổ (`LOI-003`), giáo viên gần như không khá hơn:

| | epoch 1 | epoch 2 |
|---|---|---|
| v1 (cắt 254) | 0,2038 (R 0,1218) | 0,2854 (R 0,1973) |
| v2 (cửa sổ trượt) | 0,2078 (R 0,1247) | 0,2883 (R 0,1950) |

Chênh lệch nằm trong nhiễu. **Cửa sổ trượt không phải ràng buộc đang chặn.**

**Nguyên nhân thật** — Đo phân bố nhãn vàng trên 500 bài `val`, 334.996 từ:

| Nhãn | Số từ | Tỷ lệ |
|---|---|---|
| O | 332.276 | **99,19%** |
| B | 894 | 0,27% |
| I | 617 | 0,18% |
| E | 896 | 0,27% |
| S | 313 | 0,09% |

Chỉ **0,81%** token mang nhãn từ khoá. Với mức mất cân bằng này, cross-entropy trần đẩy
mô hình về đoán `O` — đúng chế độ hỏng mà học sinh được trang bị **hai lớp giáp** để sống
sót: **CRF** (mô hình hoá chuyển trạng thái) và cơ chế **`RESCUE`** (`HC-006`, kích hoạt
2–12 lần mỗi lần chạy, tức nó *thường xuyên* phải cứu).

Giáo viên có **cả hai đều không**: bộ phân loại token thuần, argmax, không trọng số lớp.
Ta đang so một mô hình có giáp với một mô hình tay không, rồi định kết luận rằng mô hình
tay không "yếu hơn về bản chất".

**Đã xử lý thế nào** — Thêm cờ `--class-weight`: nhân trọng số cho bốn lớp B/I/E/S trong
`CrossEntropyLoss`. Không dùng nghịch đảo tần suất (~122×) vì sẽ nhảy sang thái cực ngược
lại và làm precision sụp; chạy `--class-weight 10`.

**RÀNG BUỘC TỰ ĐẶT, ghi trước khi thấy kết quả:** đây là **lần sửa cấu hình cuối cùng**
cho giáo viên từ khoá. Nếu vẫn trượt thì báo NO-GO cho nhánh từ khoá kèm chẩn đoán, không
sửa tiếp. Lý do phải ghi ràng buộc này: đã hai lần sửa cấu hình sau khi thấy kết quả trượt,
và sửa lần thứ ba trở đi thì ranh giới giữa "sửa lỗi cấu hình" và "chỉnh cho tới khi qua
cổng" biến mất.

**Vì sao hai lần sửa trước là sửa lỗi chứ không phải chỉnh cho qua** — `LOI-003` vi phạm
trực tiếp `QD-007` đã ghi từ trước. Mất cân bằng 99:1 mà không xử lý là sai cấu hình theo
chuẩn chung của bài toán gán nhãn chuỗi, và bằng chứng nằm ngay trong chính dự án này: học
sinh cần tới CRF **và** `RESCUE` mới trụ được. Cả hai đều là lỗi xác định được **độc lập**
với việc kết quả có qua cổng hay không.

**Mất bao lâu** — ~15 phút chẩn đoán.

**Dấu hiệu nhận biết lần sau** — Trước khi so hai mô hình, liệt kê **cơ chế chống hỏng**
mà mỗi bên có. Nếu một bên có cơ chế mà bên kia không, phép so đang đo cơ chế chứ không
đo năng lực.

---

## `LOI-005` — `best` bị đặt lại khi resume, ghi đè checkpoint tốt hơn

**Ngày:** 2026-08-21 · **Phát hiện bởi:** người viết, khi đang theo dõi log

**Chuyện gì xảy ra** — `scripts/train_teacher_key.py` khởi tạo `best = -1.0` ở đầu mỗi
lần chạy, kể cả khi `--resume`. Lần chạy đầu đạt đỉnh **0,3566**; lần chạy tiếp cao nhất
chỉ 0,3503 nhưng vẫn thoả `> best` nội bộ, nên `checkpoints/teacher_key_xlmr.pt` **bị ghi
đè bằng checkpoint kém hơn**. `--patience 2` cũng đếm sai gốc: nó so với mốc nội bộ của
lần chạy sau chứ không so với 0,3566.

**Vì sao lọt** — `--resume` được thêm vào sau, chỉ nạp `state_dict`. Trạng thái *huấn
luyện* (best, bộ đếm patience, trạng thái AdamW) không nằm trong checkpoint nên không có
gì để nạp lại. Không ai kiểm vì lần chạy đầu không dùng resume.

**Cách khắc phục tại chỗ** — Không dừng lần chạy (nó đang leo thật: 0,3413→0,3503). Đã
sao lưu `teacher_key_xlmr_ep4.pt` trước khi resume nên checkpoint 0,3566 không mất. Cam
kết **trước khi biết kết quả**: báo cáo **max trên toàn bộ 8 epoch**, không lấy đỉnh riêng
của lần chạy sau. Đã thực hiện trong phán xử TN-03.

**Cách khắc phục thật (CHƯA LÀM)** — Lưu `best`, bộ đếm patience và `optimizer.state_dict()`
vào checkpoint, resume thì nạp lại. Chưa làm vì nhánh giáo viên từ khoá đã bị LOẠI.

**Mất bao lâu** — 0 giờ tính toán bị mất (nhờ bản sao lưu), ~4 epoch × ~1,3h chạy thừa.

**Dấu hiệu nhận biết lần sau** — Khi thêm `--resume` vào một script, liệt kê mọi biến
*nằm ngoài* `state_dict` mà vòng lặp huấn luyện dựa vào để ra quyết định. Mỗi biến như vậy
là một chỗ resume sẽ âm thầm sai. Ở đây có ba: `best`, patience, trạng thái optimizer.

---

## `LOI-006` — So một số ĐÃ cân trần với một số CHƯA cân trần, rồi kết luận ngược

**Ngày:** 2026-08-22 · **Phát hiện bởi:** người viết, khi đọc kết quả của chính mình

**Chuyện gì xảy ra** — `scripts/eval_teacher_gen_full.py` in ra:

```
present-F1 (da can tran) : 0.4656
gan nhan BIOES tot nhat  : 0.3566   (+0.1090)
-> SINH GIOI HON gan nhan NGAY CA KHI CAN TRAN
```

`0,4656` là F1 tính **chỉ trên nhãn vàng có sẵn**; `0,3566` là F1 của XLM-R tính trên
**toàn bộ** nhãn vàng. Hai mẫu số khác nhau. Kết luận in ra là **ngược** với sự thật.

Phép cân đúng: bộ gán nhãn BIOES chỉ xuất được cụm có sẵn, nên mọi khớp của nó đều nằm
trong nhóm có sẵn → giới hạn vào nhóm đó thì `P` giữ nguyên, `R` chia cho trần.

| hệ | F1 đầy đủ | **F1 nhóm CÓ SẴN** | F1 nhóm VẮNG |
|---|---|---|---|
| Học sinh TransMTL | 0,4398 | **0,6063** | 0,0000 |
| XLM-R large + CRF | 0,3566 | **0,4969** | 0,0000 |
| BARTpho sinh | 0,3642 | **0,4656** | 0,2244 |

Ở cùng một trần, **gán nhãn thắng sinh 0,0313** — không phải sinh thắng 0,1090.

**Vì sao lọt** — Không phải sơ suất ngẫu nhiên. Cùng ngày tôi viết hẳn `B6` v2 §6.5 và
`QD-017` để chặn đúng loại lỗi này, rồi mắc lại nó ở dòng `print` ngay bên dưới. Nguyên
nhân: tôi thêm `present-F1` vào bộ số liệu nhưng **giữ nguyên các hằng số mốc cũ**
(`GV_BIOES = 0.3566`, `HOC_SINH = 0.4397`) vốn là số đầy đủ, rồi đặt chúng cạnh nhau trong
cùng một khối in.

**Nghiêm trọng đến đâu** — Luật quyết định ghi trước của `TN-03c` cũng mắc **cùng lỗi**:
nó viết `present-F1 > 0,3566` → đổi kiến trúc student. Luật đó thoả (0,4656 > 0,3566) nhưng
phép so vô hiệu. Nếu không bắt được, dự án đã tiêu **~21 giờ GPU** huấn luyện lại baseline
cho một hướng mà bằng chứng thật ra chống lại.

**Cách khắc phục** — Script nay tự quy đổi mốc về cùng trần trước khi so, và in cả ba hệ
trong một bảng để không thể đặt nhầm hai con số cạnh nhau. Ước lượng đã sửa: học sinh nếu
đổi sang sinh được ~**0,4246** so với 0,4397 hiện tại — **kém 0,0151**, dưới giả định hào
phóng rằng mô hình 35,83M không tiền huấn luyện đạt bằng BARTpho 396M ở nhóm vắng.

**Dấu hiệu nhận biết lần sau** — Khi thêm một chỉ số mới có **mẫu số khác** với chỉ số cũ,
mọi hằng số mốc đang có trong file lập tức trở thành bẫy. Quy tắc: không đặt hai con số
cạnh nhau trong một dòng `print` nếu chưa nói rõ được chúng chia cho cùng cái gì.

**Ghi chú so lệch tập** — XLM-R đo trên toàn bộ val (6 504 bài), BARTpho ban đầu chỉ 2 000.
Độ nhạy subset đo được là 0,019 giữa 400 và 2 000 bài, gấp 2,2 lần ngưỡng nhiễu. Đang đo
lại BARTpho trên toàn val để phép so cuối cùng đồng nhất.

---

## `LOI-007` — Dựng lại kiến trúc bằng cách đoán mặc định; và probe không chuẩn hoá

**Ngày:** 2026-08-23 · **Phát hiện bởi:** người viết, qua đối chứng sàn

**Chuyện gì xảy ra** — `scripts/probe_encoder.py` dựng lại encoder học sinh để probe. Năm
lỗi chồng lên nhau, hai lỗi đầu tự báo, ba lỗi sau **im lặng**:

| # | lỗi | mặc định dùng | giá trị thật | tự báo? |
|---|---|---|---|---|
| 1 | `dff` | `4×300 = 1200` | 1024 | có, sai shape |
| 2 | `expert_hidden` | `input_dim×4 = 1200` | 1024 | có, `load_state_dict` |
| 3 | `gate_temperature` / `residual_scale` | 1,0 / **0,1** | 2,0 / **1,0** | **KHÔNG** |
| 4 | probe sai điểm gắn — lấy trước MMoE, `QD-010` gắn **sau** | — | — | **KHÔNG** |
| 5 | probe **không chuẩn hoá** đặc trưng | — | — | **KHÔNG** |

**Lỗi 5 là lỗi nặng nhất.** Biên độ biến thiên **giữa các từ** của `branch_key` học sinh là
`0,0203`; của encoder giáo viên là `~0,64` — chênh **31 lần**. Với cùng learning rate, đầu
tuyến tính tìm thấy đặc trưng giáo viên dễ dàng còn đặc trưng học sinh thì không. Phép thử
khi đó đo **"tín hiệu to đến đâu"** chứ không đo **"chứa bao nhiêu thông tin"**, và so sánh
giữa hai kiến trúc mất hết ý nghĩa. Sau khi chuẩn hoá theo từng chiều, học sinh sau MMoE đi
từ `0,0000` lên `0,1001`.

**Vì sao nguy hiểm** — Kết quả sai lại **ủng hộ mạnh giả thuyết của người viết** (encoder
giáo viên gấp 3 lần học sinh → "cổng G1 loại nhầm"). Không có gì báo lỗi; mô hình chạy,
`load_state_dict` thành công, chỉ kết quả là rác. Nếu lỗi 5 cho ra `0,15` thay vì `0,0000`
thì đã không ai nghi ngờ.

**Thứ chặn lại — hai đối chứng, không phải sự cẩn thận:**
1. **Đối chứng sàn**: `TransMTL sau MMoE` = `0,0000` trùng khít `TransMTL ngẫu nhiên`. Một
   mô hình đã huấn luyện 100 epoch bằng đúng một mô hình chưa huấn luyện là trùng hợp không
   thể xảy ra. Đây chính là đối chứng `LL-07` đề nghị mà tới nay chưa ai chạy.
2. **So với mô hình thật**: dựng `TransformerMTL` đầy đủ, nạp checkpoint, so `branch_key`.
   `4,9598` khớp `4,9598` — chứng minh probe **đúng** nhưng phép **so** sai.

**Dấu hiệu nhận biết lần sau** — (a) Khi dựng lại một phần kiến trúc để phân tích, **đọc mọi
siêu tham số từ checkpoint hoặc `conf`**, không bao giờ để mặc định của lớp. (b) Mọi phép
probe so hai kiến trúc **phải chuẩn hoá đặc trưng**, nếu không là đo biên độ. (c) Luôn có
đối chứng trọng số ngẫu nhiên **cùng số chiều** — nó là thứ duy nhất bắt được lỗi im lặng.

---

## `LOI-008` — Sàn ngẫu nhiên KHÔNG cùng số chiều, ngay dưới dòng vừa dặn phải cùng số chiều

**Ngày:** 2026-08-23 · **Phát hiện bởi:** người viết, khi đọc lại log `e4_probe_day_du.log`

**Chuyện gì xảy ra** — Bảng kết quả probe trong `E4` ghi cột **"sàn cùng số chiều"** rồi đặt
`BARTpho (768)` ở hàng đầu. BARTpho là **1024** chiều (`e4_probe_day_du.log`: `dim 1024`).
Sàn `0,0535` là sàn **768** của ViT5. Sàn 1024 **chưa bao giờ được đo**.

| | ghi trong bảng | thực tế |
|---|---|---|
| số chiều BARTpho | 768 | **1024** |
| sàn đem trừ | "cùng số chiều" | sàn **768** của ViT5 |

**Hướng của sai lệch xác định được, không phải không rõ.** Sàn tăng theo số chiều: 300 →
`0,0398`, 768 → `0,0535`. Sàn 1024 nhiều khả năng **cao hơn** `0,0535`, nên `+0,2410` của
BARTpho là **nói quá**. Đây là kiểu sai lệch tệ nhất: nó đẩy con số về **đúng hướng người
viết muốn**.

**Lỗi thứ hai, cùng gốc** — bảng bác bỏ tiền đề cổng G1 ghi hàng *"Giáo viên tốt nhất"* với
Key-F1 `0,3841` (**của ViT5**) đặt cạnh mức tăng probe `+0,2410` (**của BARTpho**). Một hàng,
hai mô hình khác nhau.

**Kết luận có đổi không — không.** ViT5 là phép so **khớp chiều** (768 với sàn 768):
`+0,2354` so với `+0,0552` của học sinh = **4,3 lần**. Con số công bố đổi từ `4,4` thành
`4,3`; hướng và độ lớn giữ nguyên. Điều mất đi là **hàng BARTpho**, cho tới khi đo sàn 1024.

**Vì sao đáng ghi dù kết luận không đổi** — `LOI-007` kết thúc bằng đúng bài học *"(c) Luôn
có đối chứng trọng số ngẫu nhiên **cùng số chiều**"*. `LOI-008` vi phạm chính câu đó, trong
chính bảng kết quả của chính phép thử đó. Rút ra bài học không đồng nghĩa với việc đã áp
dụng nó — chỉ có **đối chiếu lại với log thô** mới xác nhận được.

**Dấu hiệu nhận biết lần sau** — Khi bảng có cột kiểu *"cùng X"*, kiểm `X` cho **từng hàng**
với log thô, đừng tin nhãn cột. Và mỗi hàng của bảng phải ghi rõ **mô hình nào** ở mọi cột.

**Việc phải làm** — đo sàn ngẫu nhiên **1024** (`BocHF(..., ngau_nhien=True)` trên BARTpho,
~6 phút GPU). Đã thêm vào danh sách của `scripts/probe_encoder.py`; chạy sau khi cross-fitting
xong để không tranh GPU (`5,5 GB` trống trên tổng `32,6 GB`).

---

## `LOI-009` — Hết ổ đĩa giữa `torch.save`, để lại checkpoint cụt không nạp được

**Ngày:** 2026-08-24 · **Phát hiện bởi:** người viết, khi phiên làm việc mở lại

**Chuyện gì xảy ra** — `bartpho-syllable_fold1` (mô hình fold thứ 4/4) chết ngay sau epoch 1:

```
RuntimeError: [enforce fail at inline_container.cc:858]
PytorchStreamWriter failed writing file data/794: file write failed
RuntimeError: [enforce fail at inline_container.cc:664]
unexpected pos 2474319296 vs 2474319184
```

Ổ đĩa đầy giữa lúc ghi. `teacher_mt_bartpho-syllable_fold1_key.pt` còn **2,48 GB** thay vì
**4,75 GB**; xác nhận hỏng: `PytorchStreamReader failed reading zip archive: failed finding
central directory`. Ba mô hình fold trước đã xong và **không** hỏng.

**Nguyên nhân gốc, không phải "máy hết chỗ"** — mỗi checkpoint BARTpho nặng **4,75 GB**
trong khi trọng số chỉ **1,6 GB**. Hai phần ba là **trạng thái optimizer**, lưu theo `LOI-005`
để resume được. Nhưng với mô hình fold, trạng thái đó **chưa bao giờ dùng tới**:

| ai đọc checkpoint fold | đọc khoá nào |
|---|---|
| `cross_check.py:66` | chỉ `ck["model"]` |
| `train_teacher_multitask.py` | **không có đường resume nào** |
| bước 3 (teacher cuối) | huấn luyện lại từ mô hình HF gốc |

Tức là 8 file fold × ~3 GB thừa ≈ **24 GB ghi ra để không ai đọc**. `LOI-005` bảo *lưu
optimizer để resume được*; áp dụng nó cho vật thể **dùng một lần rồi bỏ** là làm đúng chữ
mà sai việc.

**Đã sửa:**
1. `train_teacher_multitask.py`: cờ `--nhe`, **tự bật khi có `--fold`** — checkpoint nhỏ
   ~3 lần (BARTpho 4,75 → 1,6 GB; ViT5 2,71 → 0,9 GB).
2. `run_crossfit.sh`: hàm `kiem_dia` chạy trước **mỗi** mô hình fold và **mỗi** fold sinh
   nhãn giả, dừng sạch nếu còn dưới 12 GB. **Dừng trước còn hơn hỏng checkpoint giữa chừng.**
3. Xoá file cụt (đã xác nhận không nạp được), chạy lại. `run_crossfit.sh` vốn có
   `[bo qua] ... da co` xét theo `_key.pt`, nên xoá đúng file đó là đủ để nó chạy tiếp
   **chỉ** mô hình thiếu — ba mô hình kia (7,5 giờ GPU) giữ nguyên.

**Vì sao suýt mất nhiều hơn** — `torch.save` ghi **thẳng vào đường dẫn đích**, không qua
file tạm rồi đổi tên. Nếu đĩa đầy khi đang ghi đè một checkpoint **tốt đã có**, nó sẽ phá
checkpoint đó chứ không phải chỉ mất bản mới. Lần này rơi vào file đang tạo lần đầu nên chỉ
mất 1 epoch.

**Dấu hiệu nhận biết lần sau** — (a) Trước mọi lượt chạy dài có ghi file lớn, kiểm dung
lượng còn trống **so với tổng sẽ ghi**, nhất là trên ổ **dùng chung** (`99%` đầy, có người
dùng khác cùng ghi). (b) Hỏi *"ai sẽ đọc khoá này?"* trước khi thêm dữ liệu vào checkpoint —
`optimizer` ở đây không có ai đọc. (c) Sau một lượt chạy bị ngắt, **thử nạp** checkpoint chứ
đừng tin vào việc file có tồn tại; `run_crossfit.sh` xét sự tồn tại nên file cụt sẽ khiến nó
bỏ qua và bước 2 mới chết.

---

## `LOI-010` — Sửa file script TRONG LÚC bash đang chạy chính file đó

**Ngày:** 2026-08-24 · **Phát hiện bởi:** người viết, qua thông báo lỗi lúc mô hình fold xong

**Chuyện gì xảy ra** — Lúc `08:52` cho `run_crossfit.sh` chạy lại. Lúc `~08:56`, khi nó đang
huấn luyện `bartpho-syllable_fold1`, tôi sửa **chính file đó** để làm chặt phép xét
checkpoint (bài học `LOI-009` (c)). `bash -n` báo cú pháp đúng, file trên đĩa đúng thật.

Đến `11:26`, mô hình fold huấn luyện xong (`sum 0,3864` / `key 0,3437`, đủ cả 4/4) và bash
đọc tiếp phần script còn lại:

```
run_crossfit.sh: line 45: ntinue: command not found
run_crossfit.sh: line 46: syntax error near unexpected token `elif'
```

`ntinue` — bốn ký tự cuối của `continue`.

**Cơ chế** — `bash` **không** nạp cả script vào bộ nhớ. Nó đọc dần theo **vị trí byte** trong
file. Bản sửa của tôi chèn thêm byte ở phần trên, nên vị trí bash đang giữ trỏ vào **giữa
một từ** ở bản mới. Script trên đĩa hoàn toàn hợp lệ; thứ hỏng là **tiến trình đang chạy**.
`bash -n` không thể bắt được điều này vì nó kiểm file, không kiểm tiến trình.

**Thiệt hại — nhỏ, và chỉ vì may.** Bốn mô hình fold đã lưu xong trước khi bash đọc tới chỗ
hỏng, nên mất **0 giờ GPU**; chỉ mất bước 2 không tự nối tiếp. Nếu vị trí byte rơi vào giữa
vòng lặp bước 1 thì nó đã có thể bỏ qua hoặc chạy lại mô hình fold **một cách âm thầm** —
và bảng kết quả sẽ sai mà không có gì báo.

**Sai lầm nối theo** — Chữa bằng cách chép script sang thư mục nháp rồi chạy bản sao. Hỏng
ngay: dòng đầu script là `cd "$(dirname "$0")/.."`, nên bản sao `cd` sang thư mục khác, không
thấy `checkpoints/` và **bắt đầu huấn luyện lại `vit5-base_fold0`** — 2,5 giờ GPU lẽ ra mất
trắng. Chỉ thoát vì đường dẫn `python` cũng sai nên nó chết ngay lập tức. **Một lần sửa vội
suýt đắt hơn lỗi gốc mười lần.**

**Dấu hiệu nhận biết lần sau** — (a) **Không bao giờ sửa file script trong lúc nó đang chạy.**
Muốn sửa thì đợi, hoặc `cp` sang tên khác **rồi sửa bản sao** — không sửa bản đang chạy.
(b) `bash -n` xanh **không** nói gì về tiến trình đang chạy. (c) Script dùng `$0` để định vị
thư mục thì **không chạy được ở nơi khác**; kiểm điều đó trước khi chép đi chỗ khác, nhất là
khi cơ chế "bỏ qua việc đã làm" dựa vào đường dẫn tương đối.

---

## `LOI-011` — So giáo viên trên VAL với học sinh trên TEST

**Ngày:** 2026-08-24 · **Phát hiện bởi:** **người dùng** — *"là bạn đang đánh giá trên tập
test à, bạn phải đánh giá trên việc chia dữ liệu thành 2 phần... chứ"*

**Chuyện gì xảy ra** — Cổng `QD-019` được chấm bằng hai số ở **hai tập khác nhau**:

| | số dùng | tập thật |
|---|---|---|
| giáo viên | BARTpho `0,3956` · ViT5 `0,3841` | **VAL** (`BEAM/TOAN VAL`, 6 504 bài) |
| học sinh | `0,3108` · `0,4331` | **TEST** (số công bố của TransMTL_v2) |

Số của giáo viên **không** lấy từ `test` — điều đó đúng. Nhưng mốc học sinh đem so lại là số
công bố, và số công bố là trên `test`. Phép so **vắt qua hai tập**.

**Sửa lại — cùng tập `val`, cùng file (`val.csv`, 6 504 bài, cùng `md5`), cùng hàm đo:**

| nhiệm vụ | giáo viên (val) | học sinh val 3 seed | TB | chênh cũ | **chênh đúng** |
|---|---|---|---|---|---|
| Tóm tắt R-L | 0,3956 | 0,3124 / 0,3032 / 0,3022 | 0,3059 | +0,0848 | **+0,0897** ✓ |
| Từ khoá F1 | 0,3841 | 0,4403 / 0,4357 / 0,4432 | 0,4397 | −0,0490 | **−0,0556** ✗ |

Kết luận **không đổi chiều** (tóm tắt vượt, từ khoá thiếu) nhưng **khoảng cách từ khoá rộng
thêm `0,0066`** ≈ 0,8× ngưỡng nhiễu. Con số tôi báo là **lạc quan hơn thực tế**, vì số công
bố `0,4331` thấp hơn cả trung bình val (`0,4397`) lẫn trung bình test (`0,4378`) của bản tôi
chạy lại — dùng nó làm mốc khiến giáo viên trông gần hơn.

**Phép đo KHÔNG sai** — đã kiểm: `evaluate_keyphrase_lists` (học sinh) và phần micro của
`evaluate_keyphrase_full` (giáo viên) tính **giống nhau** (tập cụm đã `normalize_phrase`,
micro-sum khớp/dự đoán/thật, rồi P-R-F1). Khác duy nhất: bản của giáo viên bỏ chuỗi rỗng,
bản của học sinh không — sai lệch này **bất lợi cho học sinh**, không có lợi.

**Vì sao lọt** — `train_teacher_multitask.py` ghi cứng `HS_ROUGEL, HS_KEYF1 = 0.3108, 0.4331`
kèm chú thích *"TransMTL_v2 PUBLISHED"*. Chú thích ghi đúng **nguồn** nhưng không ghi **tập**,
nên mỗi epoch nó in ra một phép so vắt tập mà trông hoàn toàn hợp lệ, 12 epoch × 4 mô hình.
Một hằng số ghi cứng đúng nguồn vẫn có thể sai chỗ dùng.

**Đã sửa** — hằng số nay là học sinh **trên val** (TB 3 seed), kèm `HS_VAL_MAX` (seed tốt nhất,
để không bị cho là chọn số dễ) và `HS_TEST_CONGBO` tách riêng, **chỉ** dùng cho báo cáo `test`
cuối cùng.

**Dấu hiệu nhận biết lần sau** — Mọi hằng số mốc phải ghi **cả ba**: giá trị, nguồn, **và tập
dữ liệu**. Thiếu tên tập thì phép so có thể vắt tập mà không có gì báo. Và số công bố của một
mô hình gần như luôn là trên `test` — không dùng trực tiếp để chấm điểm trên `val`.

---

## `LOI-012` — Cụm từ khoá bị BPE-hoá rồi đem dò chuỗi con trong bài gốc

**Ngày:** 2026-08-24 · **Phát hiện bởi:** người viết, khi người dùng yêu cầu truy nguồn từng
con số · **Mức độ:** nghiêm trọng nhất trong dự án — ảnh hưởng cả **huấn luyện** lẫn **đánh giá**

**Chuyện gì xảy ra** — `data.py:127` lưu cụm từ khoá **đã BPE-hoá**, kèm chú thích:

```python
# keywords tokenized to subword tokens (for convenience - not used for matching)
```

Nhưng `data.py:178` truyền **đúng danh sách đó** vào `_keywords_to_bioes_subword`, và hàm này:

```python
if isinstance(kw, list):
    raw_kws.append(" ".join(kw))        # ghep TOKEN bang dau cach
...
idx = text_proc.find(kw_proc)           # roi do CHUOI CON trong bai goc
```

Tokenizer là **ByteLevel BPE** — mã hoá theo byte, nên tiếng Việt có dấu biến dạng:

| cụm vàng | chuỗi thực sự đem đi dò | thấy trong bài? |
|---|---|---|
| `ôn thi tốt nghiệp` | `Ã´n Ġthi Ġtá»ĳt Ġnghiá»ĩp` | ✗ |
| `đạt điểm cao` | `Äĳáº¡t ĠÄĳiá»ĥm Ġcao` | ✗ |

Chuỗi đó **không bao giờ** có trong bài. Chỉ cụm thuần ASCII (số, `ilo`, `trump`) mới lọt.

**Đo trên toàn tập `test`, 27 274 cụm:**

| cách dò | khớp | tỷ lệ |
|---|---|---|
| dùng **cụm gốc** (đúng phải thế) | 17 713 | **64,9%** |
| dùng **chuỗi ghép** (code đang làm) | 2 576 | **9,4%** |

Khớp với `2 463` nhãn thực sự sống sót (`9,1%`); chênh nhỏ do cắt 512 sub-word và cụm chồng nhau.

**Hệ quả — hai tầng:**

1. **Đánh giá.** `tester.py:317` chấm trên chính danh sách đã mất mát. `Keyphrase F1 = 0,4297`
   là chấm trên **2 463** cụm; chấm trên **27 174** cụm thật thì còn **`0,0572`**. Mọi phép so
   giáo viên–học sinh ở nhánh từ khoá đều dựa trên con số này → **đảo dấu kết luận**.
2. **Huấn luyện.** Học sinh **học** từ chính bộ nhãn BIOES đó, nên nó chỉ từng được dạy
   `~9%` số nhãn vàng. Đây nhiều khả năng là giới hạn lớn nhất của nhánh từ khoá — và nó nằm
   ở khâu **chuẩn bị dữ liệu**, không nằm ở kiến trúc, không nằm ở chưng cất.

**Đã sửa** — thêm `keywords_raw` (cụm gốc từ `parse_keywords_field`), `data.py:185` dùng nó
thay cho bản đã BPE-hoá. Kiểm trên 400 bài `test`: giải mã ngược được **58,9%** nhãn vàng,
so với `9,1%` trước khi sửa — đúng bằng trần lý thuyết `57,6%` của tỷ lệ cụm CÓ SẴN.

**Vì sao lỗi này vô hình suốt thời gian dài:**
- **Chú thích ghi đúng ý định** (*"not used for matching"*) nên ai đọc code cũng tin và không
  kiểm chỗ dùng. Chú thích mô tả **ý định**, không mô tả **thực tế**.
- Chỉ số vẫn ra số **trông hợp lý** (`0,43`) vì mẫu số cũng teo lại theo. Precision còn **cao
  hơn** bình thường (`0,61`) — mô hình chỉ dám phát ra cụm dễ.
- Không có phép kiểm nào đối chiếu **số nhãn vàng đem chấm** với **số nhãn vàng trong CSV**.

**Dấu hiệu nhận biết lần sau** — (a) Mọi pipeline biến đổi nhãn qua nhiều bước phải có **phép
kiểm bảo toàn**: đếm nhãn vào so với nhãn ra, báo động nếu hụt quá ngưỡng. Ở đây một dòng
`assert` so `2 463` với `27 174` đã bắt được ngay từ đầu. (b) Không tin chú thích nói một
thành phần "không được dùng" — **grep chỗ dùng**. (c) Chỉ số đẹp không chứng minh mẫu số đúng.
