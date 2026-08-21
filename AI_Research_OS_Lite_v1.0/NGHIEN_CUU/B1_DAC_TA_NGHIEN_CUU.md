> **🟦 B — CLAUDE SOẠN → BẠN DUYỆT** · Claude soạn từ file `A_`. **Bạn phải đọc và duyệt** trước khi đi tiếp.
> Trạng thái: `NHÁP` → `ĐÃ DUYỆT` · **Chỉ bạn mới được đổi sang ĐÃ DUYỆT**

# B1 — ĐẶC TẢ NGHIÊN CỨU

Nguồn: `A1`, `A2`, `A3`, `A4` + phỏng vấn ở Bước 1 (2026-08-17) + đo dữ liệu thực tế.
Đây là **bản cam kết** của dự án. Sau khi duyệt, mọi thay đổi phải ghi vào `D1_QUYET_DINH.md`.

---

## 1. Tóm tắt một đoạn

Nghiên cứu xây dựng **TransMTL-FKD**: một mô hình đa nhiệm 36M tham số vừa tóm tắt bài
báo tiếng Việt vừa trích cụm từ khoá, được tăng cường bằng **chưng cất tri thức dựa trên
đặc trưng** từ hai mô hình tiền huấn luyện — một chuyên về từ khoá (PhoBERT), một chuyên
về tóm tắt (ViT5) — kèm một bước **hoà giải hai không gian biểu diễn của giáo viên** trước
khi truyền tri thức xuống học sinh. Điểm mấu chốt: giáo viên chỉ đóng vai trò *mục tiêu
giám sát lúc huấn luyện*, không phải đầu vào; sau huấn luyện chúng bị rút bỏ hoàn toàn.
Đo trên 6.504 bài kiểm thử bằng chỉ số **Combined = (ROUGE-L + Key-F1)/2**, đối chứng với
chính TransMTL không chưng cất và với OntoKG-TransMTL — công trình liền trước dùng đồ thị
tri thức. Sản phẩm: một bài báo và một chương luận văn.

## 2. Câu hỏi nghiên cứu chính

> **Chưng cất đặc trưng từ hai giáo viên chuyên biệt, có bước hoà giải hai không gian
> biểu diễn trước khi dạy, có nâng đồng thời ROUGE-L và Key-F1 của mô hình đa nhiệm 36M
> so với chính nó không chưng cất — trong khi mô hình vẫn chạy độc lập, không cần nạp
> mô hình tiền huấn luyện lúc suy luận?**

**Điều gì sẽ bác bỏ câu hỏi này** *(bắt buộc phải ghi trước khi chạy)*:
- Combined của cấu hình đầy đủ **không** vượt Combined của TransMTL baseline với biên độ
  lớn hơn độ lệch chuẩn giữa các seed; **hoặc**
- Combined tăng nhưng **một trong hai** nhánh tụt xuống dưới sàn của baseline (tức chỉ là
  đánh đổi nhánh này lấy nhánh kia, không phải cải thiện thật); **hoặc**
- Cấu hình đầy đủ **không** vượt được đối chứng nhiễu (đặc trưng giáo viên bị hoán vị giữa
  các bài) một cách có ý nghĩa thống kê — khi đó cải thiện đến từ hiệu ứng điều hoà của
  tham số thêm chứ không từ tri thức của giáo viên.

## 3. Phạm vi

### Có làm

| # | Nội dung |
|---|---|
| CL-1 | Tái sử dụng TransMTL base từ `TransMTL_OntoKG/transmtl/` (encoder 4 tầng + MMoE + decoder pointer-generator + CRF), **loại bỏ toàn bộ thành phần OntoKG** |
| CL-2 | Fine-tune hai giáo viên trên chính `train.csv`: một mô hình mã hoá cho từ khoá, một mô hình sinh cho tóm tắt |
| CL-3 | Chưng cất **dựa trên đặc trưng** từ hai giáo viên vào học sinh, giáo viên chỉ là mục tiêu giám sát |
| CL-4 | Cơ chế hoà giải hai không gian biểu diễn giáo viên trước khi truyền xuống (đóng góp mới của bài) |
| CL-5 | Chưng cất **dựa trên logit** làm nhánh đối chứng bắt buộc |
| CL-6 | Tối thiểu 5 kịch bản thực nghiệm cho bảng kết quả bài báo (`A3` §2) |
| CL-7 | Đối chứng nhiễu: hoán vị đặc trưng giáo viên giữa các bài |
| CL-8 | Kiểm tra rò rỉ dữ liệu tự động (giao nhau `article_id` giữa ba tập) |
| CL-9 | Đo chi phí suy luận: số tham số và thông lượng, chứng minh học sinh chạy độc lập |

### Không làm

| # | Nội dung | Vì sao |
|---|---|---|
| KL-1 | Đồ thị tri thức, R-GCN, GATv2, Neo4j | Phạm vi công trình trước; bạn yêu cầu tường minh chỉ lấy TransMTL base |
| KL-2 | Đổi cách chia dữ liệu hoặc vocab BPE 40k | `A1` §8.5 — đổi là mất khả năng so sánh với số đã công bố |
| KL-3 | Nâng `LEN_IN` lên 1024 | Chỉ thu thêm 4,9 điểm trần recall nhưng chi phí attention gấp ~4, không kịp 2 tháng (`QD-004`) |
| KL-4 | Thu thập hoặc gán nhãn dữ liệu mới | Không có kinh phí (`A3` §6), không có nhân lực (`A3` §3) |
| KL-5 | Công bố checkpoint mô hình | `A2` §4 — giấy phép dữ liệu không cho phép |
| KL-6 | Dùng API trả phí hoặc cloud | `A3` §5.6 và §6 |
| KL-7 | Đổi kiến trúc lõi của học sinh (số tầng, số head, d_model) | `A3` §5.3 — chỉ *thêm* điểm gắn chưng cất, không sửa xương sống |

### Tạm hoãn

| # | Nội dung | Điều kiện để làm lại |
|---|---|---|
| TH-1 | Đo độ đồng thuận giữa nhiều người gán nhãn từ khoá | Khi có kinh phí và nhân lực gán nhãn (`A2` §5.1) |
| TH-2 | Tập kiểm thử từ nguồn báo khác để đo khái quát hoá | Khi có thêm dữ liệu ngoài 15 trang báo hiện tại (`A2` §5.2) |
| TH-3 | Giáo viên cỡ large (PhoBERT-large 1024 chiều) | Nếu bản base chứng minh được hướng đi đúng và còn thời gian |

## 4. Yêu cầu — mỗi yêu cầu có mã YC-xx

| Mã | Yêu cầu | Đo bằng cách nào | Ngưỡng | Nguồn |
|---|---|---|---|---|
| **YC-01** | **Chỉ số chính: Combined** | `(ROUGE-L + Key-F1) / 2` trên `test.csv` (6.504 bài), beam 3 | **Tối thiểu** > 0,3720 · **Kỳ vọng** ≥ 0,4099 · **Mục tiêu** ≥ 0,4304 | `A4` §2–3, `QD-001` |
| **YC-02** | Sàn cứng nhánh tóm tắt | ROUGE-L trên test | ≥ 0,3113 (không được thấp hơn OntoKG) | `A4` §3, `QD-001` |
| **YC-03** | Sàn cứng nhánh từ khoá | Key-F1 cấp từ, khớp chính xác, trên test | ≥ 0,5085 (không được thấp hơn OntoKG) | `A4` §3, `QD-001` |
| **YC-04** | Độc lập lúc suy luận | Đếm tham số nạp lúc chạy test; xác nhận không import PhoBERT/ViT5 trong đường suy luận | **0** tham số giáo viên; tổng ≤ 38,0M | `A1` §8.1, `A3` §5.2 |
| **YC-05** | Không chậm hơn công trình trước | Thông lượng suy luận trên cùng GPU | ≥ 1,1 bài/giây | `A1` §2 |
| **YC-06** | Không rò rỉ giữa các tập | Script tự động kiểm giao nhau `article_id` giữa train/val/test | Giao nhau = **rỗng**, chạy tự động mỗi lần nạp dữ liệu | `A1` §8.3, quy tắc khung |
| **YC-07** | Không rò rỉ qua giáo viên | Giáo viên phải được fine-tune từ checkpoint **chưa** thấy corpus tin tức tiếng Việt của ta | Ghi rõ checkpoint gốc trong `C2` | `A1` §8.2 |
| **YC-08** | Chưng cất đặc trưng phải hơn chưng cất logit | Paired bootstrap 10.000 lần trên Combined | p < 0,05 | `A4` §2 mức "vượt mong đợi" |
| **YC-09** | Cải thiện đến từ tri thức giáo viên | So cấu hình đầy đủ với đối chứng hoán vị đặc trưng, paired bootstrap | p < 0,05 | `A4` §4 baseline #6 |
| **YC-10** | Ổn định qua seed | Chạy ≥ 3 seed cho cấu hình chính và cho baseline | Biên độ cải thiện > độ lệch chuẩn giữa seed | Quy tắc khung |
| **YC-11** | Đủ vật liệu cho bài báo | Số kịch bản thực nghiệm có bảng kết quả | ≥ 5 kịch bản | `A3` §2 |
| **YC-12** | Điều kiện go/no-go của giáo viên | Đo giáo viên sau fine-tune trên chính chỉ số nhánh tương ứng | Giáo viên **phải vượt** học sinh, nếu không thì dừng hướng | `A4` §6 |
| **YC-13** | Độ dài chuỗi cố định | `LEN_IN` = 512, `LEN_OUT` = 96 | Cố định cho mọi cấu hình kể cả baseline chạy lại | `QD-003`, `QD-004` |

**Diễn giải ngưỡng YC-01** *(quy đổi từ `A4` §2 và §6, dùng mốc OntoKG-TransMTL R-L 0,3113 / Key-F1 0,5085 → Combined 0,4099)*:

| Mức | ROUGE-L | Key-F1 | Combined | Ý nghĩa |
|---|---|---|---|---|
| Tối thiểu chấp nhận được | > 0,3108 | > 0,4331 | > 0,3720 | Vượt TransMTL baseline ở cả hai nhánh |
| Kỳ vọng | ≥ 0,3113 | ≥ 0,5085 | ≥ 0,4099 | Bằng OntoKG **mà không cần hạ tầng KG** |
| Mục tiêu / điều kiện không-dừng | ≥ 0,3269 | ≥ 0,5339 | ≥ 0,4304 | Vượt OntoKG 5% **tương đối ở cả hai** |

## 5. Thông tin đã xác nhận vs giả định

| Nội dung | Loại | Nguồn |
|---|---|---|
| Dữ liệu 19.513 / 6.504 / 6.504 bài, 254 MB, tự crawl từ ~15 báo chính thống VN | ĐÃ XÁC NHẬN | `A2` §2, đo trên máy |
| Nhãn do biên tập viên toà soạn viết (sapo → tóm tắt, tag → từ khoá), không có đa người gán | ĐÃ XÁC NHẬN | `A2` §3 |
| Giấy phép: chỉ nghiên cứu/học thuật, không thương mại, **không công bố checkpoint** | ĐÃ XÁC NHẬN | `A2` §4 |
| GPU 1× RTX 5090 32 GB dùng chung, RAM 60 GB, đĩa trống 93 GB, không cloud | ĐÃ XÁC NHẬN | `A3` §1, đo trên máy |
| Một lần huấn luyện TransMTL mất 6–8 giờ | ĐÃ XÁC NHẬN | `A3` §4e |
| Ngân sách thời gian: 2 tháng, 4 ngày/tuần dành cho chạy máy | ĐÃ XÁC NHẬN | `A3` §2 |
| Chỉ 60,3% (train) / 60,5% (test) từ khoá vàng nằm trong 512 token đầu → **trần recall** | ĐÃ XÁC NHẬN | Đo 2026-08-17, xem `LL-01` |
| Chỉ 43,3% từ khoá vàng xuất hiện trong tóm tắt vàng; 83,8% bài có ≥1 từ khoá | ĐÃ XÁC NHẬN | Đo 2026-08-17, xem `LL-02` |
| Tóm tắt vàng: trung bình 37 token, p99 = 75, **0%** vượt 128 | ĐÃ XÁC NHẬN | Đo 2026-08-17 |
| 70,2% bài dài hơn 512 token BPE (bị cắt) | ĐÃ XÁC NHẬN | Đo 2026-08-17 |
| Số của TransMTL (0,3108 / 0,4331) và OntoKG (0,3113 / 0,5085) | **CHƯA BIẾT trong dự án này** — là số của công trình trước, **bắt buộc đo lại** ở Bước 4 trước khi dùng làm mốc chính thức | `A4` §2 |
| PhoBERT nhận tối đa 256 token, ViT5 chưa tải về | ĐÃ XÁC NHẬN | Đo trên máy 2026-08-17 |
| Bộ dữ liệu công khai tương tự (VNDS/vietnews, VLSP) | CHƯA BIẾT — tra ở Bước 2, ghi vào `E6` | `A2` §6 |
| Tạp chí đích và hạn nộp cụ thể | CHƯA BIẾT — không chặn Bước 2–5 | `A4` §1 |

> **Không còn dòng GIẢ ĐỊNH nào.** Mọi mục trước đây ở trạng thái giả định đã được bạn
> xác nhận trong vòng phỏng vấn hoặc đã chuyển thành `CHƯA BIẾT` kèm mốc thời điểm giải quyết.

## 6. Rủi ro đã nhận diện

| Mã | Rủi ro | Khả năng | Hậu quả | Dấu hiệu sớm | Cách giảm |
|---|---|---|---|---|---|
| **RR-01** | **Mục tiêu Key-F1 0,5339 đòi recall ~0,53 trên trần đo được 0,60 — tức phải bắt đúng 88% số từ khoá có mặt trong văn bản** | cao | cao | Recall cấu hình đầy đủ dừng quanh 0,50 qua nhiều cấu hình | Ghi trần 60,3% vào bài báo như giới hạn dữ liệu; cân nhắc bổ sung chỉ số khớp mềm (partial match) làm chỉ số phụ |
| **RR-02** | **ROUGE-L gần như bất động**: ở công trình trước, cả 8 biến thể huấn luyện đều rơi trong dải 0,3091–0,3118 (rộng 0,9%). Mục tiêu +5% tương đối là chưa từng đạt được bằng bất kỳ can thiệp nào đã thử | cao | cao | Sau 2–3 cấu hình đầu, R-L vẫn nằm trong dải 0,310–0,312 | Giáo viên ViT5 là đòn bẩy khác hẳn KG nên vẫn có cơ sở; nếu sau 3 cấu hình không nhúc nhích thì kích hoạt thảo luận điều chỉnh mục tiêu qua `D1` |
| **RR-03** | **Tiền đề của cơ chế kiểm tra chéo chỉ đúng với 43,3% từ khoá** — dưới một nửa từ khoá vàng có mặt trong tóm tắt vàng | cao | vừa | — (đã đo, là sự thật của dữ liệu) | Không dùng ràng buộc cứng; thiết kế mất mát mềm có trọng số, và giới hạn cơ chế vào 83,8% bài có ít nhất một từ khoá trong tóm tắt |
| **RR-04** | **Cơ chế "hai giáo viên kiểm tra chéo" chưa có nền tảng** nếu cả hai bị đóng băng: mất mát tương phản khi đó chỉ huấn luyện các lớp chiếu, không cập nhật giáo viên | cao | cao | — (vấn đề thiết kế, phải giải trước khi code) | Chốt ở Bước 3 (`B6`): hoặc phát biểu lại thành "học không gian hoà giải", hoặc cho giáo viên học qua adapter |
| **RR-05** | PhoBERT chỉ giám sát được 256/512 token của học sinh | cao | vừa | — (ràng buộc cứng đã biết) | Chọn một trong: cửa sổ trượt · chỉ giám sát nửa đầu · thay bằng XLM-R (514 vị trí, đã có sẵn) |
| **RR-06** | Nhánh CRF vốn mỏng manh (công trình trước phải có cơ chế RESCUE chống sụp về "toàn O"); thêm lực kéo chưng cất có thể làm nó sụp lại | vừa | cao | Key-F1 val sụt quá nửa đỉnh trong lúc huấn luyện | Giữ nguyên RESCUE; đưa hệ số chưng cất vào từ từ (warmup) thay vì bật hết từ epoch 1 |
| **RR-07** | **Mâu thuẫn ngân sách**: 7 cấu hình × 3 seed = 21 lần chạy × 6–8 giờ ≈ 126–168 giờ GPU, trong khi `A4` §6 đặt hạn "10 lần training" | vừa | cao | Hết tuần thứ 4 mà chưa xong baseline | Diễn giải: hạn 10 lần áp cho **các lần thử phương pháp đề xuất**, không tính baseline và ablation — **cần bạn xác nhận** (xem `QA-002`) |
| **RR-08** | Rò rỉ gián tiếp nếu chọn checkpoint giáo viên đã fine-tune trên corpus tin tức VN trùng nguồn | vừa | cao | Kết quả giáo viên tốt bất thường trên test | Chỉ dùng checkpoint gốc chưa fine-tune cho tóm tắt, tự fine-tune trên `train.csv` (YC-07) |
| **RR-09** | Đĩa chỉ còn 93 GB; cache đặc trưng hai giáo viên ở mức token tốn ~30 GB | vừa | vừa | — | Gộp đặc trưng về mức từ trước khi lưu; lưu fp16; dọn cache sau mỗi cấu hình |
| **RR-10** | Chỉ có một người làm, GPU dùng chung | vừa | vừa | Tiến độ tuần trượt so với kế hoạch `B5` | Ưu tiên chạy baseline sớm; xếp các lần chạy dài vào 4 ngày máy rảnh |

## 7. Thuật ngữ dùng riêng trong dự án

| Thuật ngữ | Nghĩa trong dự án này | Không được hiểu là |
|---|---|---|
| **Giáo viên (teacher)** | Mô hình tiền huấn luyện cung cấp **mục tiêu giám sát** lúc huấn luyện, bị rút bỏ sau đó | Không phải thành phần của mô hình cuối; không có mặt lúc suy luận |
| **Học sinh (student)** | TransMTL 36M — chính là mô hình được công bố và đo | |
| **FKD** | Feature-based Knowledge Distillation — khớp **biểu diễn trung gian** | Không phải logit-based KD (khớp phân phối đầu ra) |
| **Kiểm tra chéo (cross-check)** | Bước hoà giải hai không gian biểu diễn giáo viên trước khi truyền xuống học sinh | **Không** có nghĩa hai giáo viên tự cập nhật tham số của nhau, trừ khi Bước 3 chốt phương án cho giáo viên học |
| **Combined** | `(ROUGE-L + Key-F1)/2` — chỉ số chính duy nhất | Không phải `val_score` trong mã nguồn cũ (`2·ROUGE-1 + Key-F1`), vốn dùng để chọn checkpoint |
| **Trần recall** | 60,3% — tỉ lệ từ khoá vàng thật sự xuất hiện trong 512 token đầu | Không phải lỗi mô hình; là giới hạn của dữ liệu và độ dài đầu vào |
| **Nội hoá (internalization)** | Tri thức giáo viên được nén vào trọng số học sinh lúc huấn luyện | Không phải nén mô hình (pruning/quantization) |

---

## ☑ DUYỆT

- [x] Tôi đã đọc toàn bộ file này
- [ x] Mục 4 (yêu cầu) phản ánh đúng điều tôi muốn
- [ x] Mục 5 không còn dòng GIẢ ĐỊNH nào chưa được tôi xác nhận
- [ x] **ĐÃ DUYỆT** — cho phép sang Bước 2

Người duyệt: ______ · Ngày: ______

> **Ba điểm cần bạn để ý khi duyệt:**
> 1. `RR-07` — cách diễn giải hạn "10 lần training". Nếu hiểu theo nghĩa đen thì kế hoạch
>    thí nghiệm không thể thực hiện được. => Diễn dải của tôi là 10 lần training nghĩa là 10 lần training TransMTL-FKD để lấy ra kết quả và so sánh với TransMTL baseline và OntoKG-TransMTL.
> 2. `RR-01` và `RR-02` — hai mục tiêu bạn đặt ở `A4` §6 là tham vọng thật sự, đặc biệt là
>    ROUGE-L. Số liệu đã ghi trong bảng để sau này đối chiếu chứ không phải để can bạn.
> 3. Mục 5 dòng về số của công trình trước: chúng **chưa** phải mốc chính thức cho đến khi
>    được đo lại ở Bước 4.
