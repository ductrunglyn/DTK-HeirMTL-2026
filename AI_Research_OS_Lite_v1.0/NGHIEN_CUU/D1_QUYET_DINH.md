> **🟨 D — TRÍ NHỚ** · Claude ghi, bạn xác nhận · **KHÔNG ĐƯỢC XOÁ** · Chỉ thêm mới, không sửa mục cũ

# D1 — NHẬT KÝ QUYẾT ĐỊNH

File quan trọng nhất trong thư mục trí nhớ.

Sáu tháng sau, khi có người hỏi *"vì sao hồi đó chọn cách này?"* — hoặc chính bạn quên —
câu trả lời nằm ở đây. Không có file này, mọi lựa chọn cũ trở thành bí ẩn và bạn sẽ
tranh luận lại đúng những gì đã tranh luận rồi.

**Ghi ngay lúc quyết định.** Ghi lại sau một tuần là dựng lại từ trí nhớ, không phải bản ghi.

---

## QD-001 — Chỉ số chính là Combined = (ROUGE-L + Key-F1)/2, kèm hai sàn cứng

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Trạng thái | **BỊ THAY THẾ bởi `QD-006`** (cùng ngày, khi duyệt `B4`) |
| Người quyết định | hdtrung (tác giả) |

**Bối cảnh** — Bộ khung bắt buộc chỉ được có **một** chỉ số chính, để khi hai cấu hình
cho kết quả trái chiều thì vẫn có luật khách quan phân xử. Nhưng đây là bài toán đa nhiệm
và tác giả yêu cầu tường minh phải cải thiện **cả hai** nhánh: "tôi muốn cân bằng được
hiệu năng của cả 2 nhánh chứ không chỉ 1" (`A4` §2). Giữ hai chỉ số chính song song sẽ
rơi đúng vào bẫy mà quy tắc một-chỉ-số sinh ra để tránh: khi cấu hình A hơn về ROUGE-L
còn B hơn về Key-F1, việc chọn cấu hình nào sẽ diễn ra **sau** khi đã thấy kết quả.

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | Combined = (R-L + F1)/2, kèm sàn cứng cho từng nhánh | Một chỉ số duy nhất đúng luật khung; không thể ăn gian bằng cách hy sinh một nhánh; chính là ý "chỉ số Combine" tác giả nêu | Trọng số bằng nhau là một lựa chọn cần biện minh | 0 |
| B | Combined có trọng số nghiêng tóm tắt (0,6·R-L + 0,4·F1) | Phản ánh ưu tiên "nhánh tóm tắt cần nâng cao hơn" | Trọng số tuỳ ý, reviewer sẽ hỏi vì sao 0,6/0,4 và rất khó trả lời | 0 |
| C | Giữ hai chỉ số chính song song | Không phải quy đổi gì | Không có luật phân xử khi hai chỉ số đi ngược chiều | 0 |
| D | không làm gì (giữ một chỉ số Key-F1 như đề xuất ban đầu của Claude) | Đơn giản, giống công trình trước | Bỏ rơi nhánh tóm tắt — trái mục tiêu tác giả và trái tinh thần đa nhiệm | 0 |

**Quyết định** — Dùng **Combined = (ROUGE-L + Key-F1)/2** làm chỉ số chính duy nhất, kèm
hai sàn cứng: ROUGE-L ≥ 0,3113 **và** Key-F1 ≥ 0,5085. Cấu hình vi phạm bất kỳ sàn nào bị
loại bất kể Combined cao đến đâu.

**Lý do** — Thoả đồng thời quy tắc khung (một chỉ số) và yêu cầu của tác giả (cân bằng hai
nhánh). Trọng số bằng nhau không cần biện minh tuỳ ý. Hai sàn cứng chặn được kiểu cải thiện
giả: đẩy Key-F1 lên bằng cách thả ROUGE-L xuống.

**Bằng chứng** — `A4` §2 và §3 (yêu cầu của tác giả); quy tắc "chỉ được có một chỉ số chính"
trong `Pipeline_template.md` Bảng 4 Bước 2.

**Hệ quả**
- Được gì: một luật phân xử khách quan, ghi trước khi chạy thí nghiệm đầu tiên.
- Mất gì: không thể tuyên bố thắng lợi khi chỉ một nhánh cải thiện.
- Điều gì trở nên khó thay đổi: mọi bảng kết quả trong `C3` và bài báo sẽ báo cáo theo
  Combined; đổi công thức về sau là phải tính lại toàn bộ.

**Khi nào cần xem lại** — Nếu giáo viên hoá ra chỉ giúp được đúng một nhánh và nhánh kia
bất động qua ≥ 3 cấu hình, thì phải quyết định lại: đổi câu chuyện bài báo, hay đổi chỉ số.

---

## QD-002 — Ngưỡng "vượt 5%" hiểu là 5% TƯƠNG ĐỐI, áp cho cả hai chỉ số

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Trạng thái | ĐANG DÙNG |
| Người quyết định | hdtrung (tác giả) |

**Bối cảnh** — `A4` §6 đặt điều kiện dừng: "sau 3 tuần vẫn không vượt được OntoKG-TransMTL
quá 5% ở cả 2 chỉ số là F1 và Rouge-L thì cần phải đổi hướng". Chữ "5%" mơ hồ giữa tương
đối và tuyệt đối, mà hai cách hiểu cho hai mục tiêu cách nhau rất xa.

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | 5% tương đối → R-L ≥ 0,3269 · Key-F1 ≥ 0,5339 | Tham vọng nhưng còn nằm trong vùng có thể hình dung | R-L +5% chưa từng đạt được ở công trình trước bằng bất kỳ can thiệp nào | — |
| B | 5% tuyệt đối → R-L ≥ 0,3613 · Key-F1 ≥ 0,5585 | Mục tiêu rất mạnh nếu đạt | Key-F1 0,5585 đòi recall ~0,56 trên trần đo được 0,60 (93% trần); R-L 0,3613 gần như ngoài tầm mô hình 36M | — |
| C | Nới thành 5% tương đối chỉ trên Combined | Mềm hơn, cho phép đường đi thực tế (một nhánh tăng mạnh, nhánh kia tăng nhẹ) | Lỏng hơn ý định gốc của tác giả | — |
| D | không làm gì (để nguyên chữ "5%" mơ hồ) | — | Đến lúc đánh giá sẽ diễn giải theo hướng có lợi cho kết quả đã thấy — đúng cái bẫy `A4` cảnh báo | — |

**Quyết định** — "5%" là **5% tương đối**, áp cho **cả hai** chỉ số: ROUGE-L ≥ 0,3269 **và**
Key-F1 ≥ 0,5339. Không đạt sau 3 tuần (hoặc sau 10 lần thử phương pháp đề xuất) thì đổi hướng.

**Lý do** — Tác giả chọn phương án A sau khi đã được trình bày đầy đủ bằng chứng phản đối
(dải ROUGE-L 0,3091–0,3118 của 8 biến thể ở công trình trước; trần recall 60,3%). Đây là
quyết định có nhận thức về rủi ro, không phải do thiếu thông tin.

**Bằng chứng** — Đo dữ liệu 2026-08-17 (trần recall 60,3% train / 60,5% test);
`PAPER_SPEC.md` Bảng 2 và Bảng 4 của công trình trước (dải ROUGE-L của 8 biến thể).

**Hệ quả**
- Được gì: một tiêu chí dừng rõ ràng, không thể diễn giải lại sau khi thấy kết quả.
- Mất gì / trả giá: rủi ro cao là dự án tự tuyên bố "trượt" ở tuần thứ 3 dù kết quả thực
  tế có thể vẫn đáng công bố (ví dụ R-L 0,320 và Key-F1 0,545 — vượt OntoKG rõ rệt nhưng
  không đủ 5% ở nhánh tóm tắt).
- Điều gì trở nên khó thay đổi: nới ngưỡng sau khi đã thấy kết quả sẽ phải ghi một quyết
  định mới ở đây và sẽ để lại vết trong nhật ký — đúng như thiết kế của khung.

**Khi nào cần xem lại** — Đúng mốc 3 tuần kể từ lần chạy phương pháp đề xuất đầu tiên,
hoặc khi ROUGE-L vẫn nằm trong dải 0,310–0,315 sau 3 cấu hình khác nhau.

---

## QD-003 — Giảm LEN_OUT từ 128 xuống 96

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Trạng thái | ĐANG DÙNG |
| Người quyết định | hdtrung (tác giả) |

**Bối cảnh** — `A3` §5.3 đặt ràng buộc giữ nguyên `conf.py` để so sánh được với số đã công
bố. Nhưng `A1` §5 lại yêu cầu phân tích lại độ dài đầu ra cho phù hợp dữ liệu. Đo thực tế
cho thấy `LEN_OUT=128` thừa hơn ba lần: tóm tắt vàng trung bình 37 token, p99 = 75, và
**không một bài nào** trong 26.017 bài train+test vượt 128 token.

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | Giảm còn 96 | Phủ trên 99,5% tóm tắt vàng; cắt ~25% chi phí giải mã trên mọi lần chạy | Khác `conf.py` cũ nên phải chạy lại baseline để so sánh công bằng | 1 lần chạy baseline (dù sao cũng bắt buộc theo Bước 4) |
| B | Giữ 128 | So sánh trực tiếp được với số đã công bố | Tiêu ~25% thời gian decoder cho vùng token không bài nào chạm tới, nhân với hơn 20 lần chạy | Nhiều giờ GPU |
| C | không làm gì | — | Chính là phương án B | — |

**Quyết định** — Đặt `LEN_OUT = 96` cho **mọi** cấu hình trong dự án này, kể cả baseline
TransMTL chạy lại.

**Lý do** — Thời gian GPU là tài nguyên khan hiếm nhất của dự án (2 tháng, 6–8 giờ/lần chạy,
trên 20 lần chạy dự kiến). Việc chạy lại baseline vốn đã bắt buộc theo quy tắc "mọi con số
phải truy về một `TN-xx`", nên cái giá của phương án A gần như bằng không.

**Bằng chứng** — Đo 2026-08-17 trên `train.csv` và `test.csv` bằng đúng tokenizer BPE 40k
của dự án: mean 37,4 / p90 47 / p95 56 / p99 73–75 token; 0,0% bài vượt 128.

**Hệ quả**
- Được gì: khoảng 25% thời gian decoder trên mỗi lần chạy.
- Mất gì: **không** so sánh trực tiếp được với số 0,3108 / 0,4331 đã công bố; mọi mốc phải
  lấy từ lần chạy lại trong dự án này. Đây là ngoại lệ có chủ ý đối với `A3` §5.3.
- Điều gì trở nên khó thay đổi: đổi lại `LEN_OUT` về sau là phải chạy lại toàn bộ.

**Khi nào cần xem lại** — Nếu baseline chạy lại với `LEN_OUT=96` cho kết quả lệch quá 1
điểm so với số đã công bố, phải điều tra nguyên nhân trước khi đi tiếp.

---

## QD-004 — Giữ nguyên LEN_IN = 512, chấp nhận trần recall 60,3%

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Trạng thái | ĐANG DÙNG |
| Người quyết định | hdtrung (tác giả) |

**Bối cảnh** — Đo được rằng chỉ 60,3% từ khoá vàng nằm trong 512 token đầu, trong khi đọc
toàn bài thì con số là 65,2%. Tức `LEN_IN=512` đang tự đặt một trần cứng lên recall của
nhánh từ khoá. 70,2% bài dài hơn 512 token.

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | Giữ 512 | Giữ so sánh với công trình trước; chi phí attention không đổi | Trần recall 60,3% | 0 |
| B | Nâng lên 1024 | Trần recall lên 65,2% (+4,9 điểm) | Attention tốn ~4 lần → mỗi lần chạy có thể lên 20+ giờ; 21 lần chạy sẽ không kịp 2 tháng; mất so sánh với số cũ | Rất cao |
| C | không làm gì | Chính là phương án A | — | — |

**Quyết định** — Giữ `LEN_IN = 512`. Ghi trần recall 60,3% vào bài báo như một **giới hạn
của dữ liệu**, không phải khuyết điểm của mô hình.

**Lý do** — Đổi 4,9 điểm trần recall lấy chi phí gấp bốn lần là không đáng khi thời gian
GPU đang là ràng buộc chính. Quan trọng hơn: con số này giải thích được vì sao Key-F1
không thể tiến gần 1,0 — đó là một luận điểm có giá trị cho phần thảo luận.

**Bằng chứng** — Đo 2026-08-17: từ khoá có mặt trong 512 token đầu 60,3% (train) / 60,5%
(test); trong toàn bài 65,2% (cả hai tập).

**Hệ quả**
- Được gì: giữ được ngân sách thí nghiệm và khả năng so sánh.
- Mất gì: Key-F1 bị chặn trên; mục tiêu 0,5339 của `QD-002` phải đạt được trong khoảng
  hẹp còn lại (recall 0,53 trên trần 0,60).
- Điều gì trở nên khó thay đổi: đây là ràng buộc chung cho mọi cấu hình, đổi về sau là
  chạy lại toàn bộ.

**Khi nào cần xem lại** — Nếu recall của cấu hình đầy đủ chạm ngưỡng 0,57–0,60 (tức sát
trần) mà vẫn chưa đạt `YC-03`, thì trần đầu vào trở thành nút thắt thật và đáng cân nhắc lại.

---

## QD-005 — Hạn "10 lần training" chỉ đếm các lần thử phương pháp đề xuất

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Trạng thái | ĐANG DÙNG |
| Người quyết định | hdtrung (tác giả) |

**Bối cảnh** — `A4` §6 đặt hạn "sau 10 lần training không đạt được quá 5% ở cả 2 chỉ số"
thì đổi hướng. Nhưng `A3` §2 lại yêu cầu "ít nhất 5 kịch bản thực nghiệm", và riêng yêu
cầu tối thiểu của khung (baseline tầm thường + baseline chính ×3 seed + logit-KD + đề xuất
×3 seed + giáo viên) đã ngốn 9 lần chạy trước khi có được dù một ablation. Hiểu theo nghĩa
đen thì dự án bị tuyên bố dừng trước khi kịp trả lời câu hỏi nghiên cứu. Xem `QA-002`.

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | Chỉ đếm các lần thử **phương pháp đề xuất** (cấu hình FKD khác nhau) | Giữ được tinh thần "không sa đà tinh chỉnh vô hạn" mà vẫn cho phép chạy đủ baseline và ablation | Phải định nghĩa rõ thế nào là "một cấu hình FKD khác nhau" | 0 |
| B | Đếm mọi lần training | Đơn giản, không cần định nghĩa gì | Mâu thuẫn trực tiếp với `A3` §2; dừng dự án trước khi có kết quả | 0 |
| C | Bỏ hạn số lần, chỉ giữ hạn 3 tuần | Không mâu thuẫn với kế hoạch | Mất một lớp bảo vệ chống sa đà tinh chỉnh | 0 |
| D | không làm gì (để nguyên chữ mơ hồ) | — | Đến lúc đánh giá sẽ diễn giải theo hướng có lợi cho kết quả đã thấy | 0 |

**Quyết định** — Hạn 10 lần **chỉ đếm số cấu hình FKD khác nhau đã thử**. Không đếm:
baseline tầm thường, baseline TransMTL, fine-tune giáo viên, chưng cất logit, các ablation
một-giáo-viên, đối chứng hoán vị, và các lần lặp lại chỉ khác seed.

**Lý do** — Tác giả chọn phương án A. Hạn này sinh ra để chặn việc tinh chỉnh vô hạn một
phương pháp không hiệu quả, chứ không phải để chặn việc đo đối chứng — mà đo đối chứng
chính là thứ quy tắc toàn vẹn của khung bắt buộc phải có.

**Bằng chứng** — `A3` §2 (≥5 kịch bản); `A4` §6; phép đếm trong `QA-002`; ngân sách thực
tế ~100 giờ GPU trên tổng quỹ 4 ngày máy × 8 tuần (`B5` mục 1).

**Hệ quả**
- Được gì: kế hoạch `B5` (13 lần chạy) trở nên khả thi mà vẫn giữ được kỷ luật dừng.
- Mất gì: cần đếm và ghi rõ trong `C2` mỗi khi thử một cấu hình FKD mới. `B5` mục 1 đã
  đếm: kế hoạch dùng **5/10** suất, còn 5 suất dự phòng.
- Điều gì trở nên khó thay đổi: cách đếm này phải giữ nguyên tới cuối dự án; đổi giữa
  chừng là mất ý nghĩa của tiêu chí dừng.

**Khi nào cần xem lại** — Khi đã tiêu hết 8/10 suất mà chưa đạt mục tiêu `QD-002`: lúc đó
phải quyết định tường minh là dừng hay xin thêm suất, và ghi vào đây.

---

## QD-006 — HAI chỉ số chính (ROUGE-L và Key-F1); Combined là chỉ số dẫn xuất — thay thế QD-001

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Trạng thái | ĐANG DÙNG · **thay thế `QD-001`** |
| Người quyết định | hdtrung (tác giả), khi duyệt `B4` |

**Bối cảnh** — `QD-001` (ghi cùng ngày, vài giờ trước) đặt Combined làm chỉ số chính duy
nhất kèm hai sàn cứng, để tuân quy tắc "chỉ một chỉ số chính" của khung. Khi duyệt `B4`,
tác giả đổi ý và ghi trực tiếp vào ô duyệt: *"Combined sẽ không là chỉ số chính duy nhất
và hai sàn cứng. Combine chỉ được tính ra sau khi 2 chỉ số chính là Rouge-L và F1 đã có."*

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | **Hai chỉ số chính (R-L, Key-F1); Combined tính sau, chỉ để báo cáo** | Phản ánh đúng bản chất đa nhiệm: cả hai tác vụ đều là đích, không tác vụ nào là phụ. Đọc bảng kết quả trực tiếp hơn — không phải giải mã một con số tổng hợp | Lệch quy tắc "một chỉ số chính" của khung; khi hai cấu hình đi ngược chiều thì không có luật phân xử tự động | 0 |
| B | Giữ `QD-001` (Combined là chính, hai sàn cứng) | Có luật phân xử khách quan ghi trước | Tác giả thấy nó che mất bản chất hai tác vụ ngang hàng | 0 |
| C | không làm gì (không ghi lại, cứ thế chạy) | — | Đổi tiêu chí đánh giá mà không có bản ghi — đúng thứ `A4` cảnh báo là sai lầm khó nhận ra nhất | 0 |

**Quyết định** — **ROUGE-L và Key-F1 là hai chỉ số chính ngang hàng.** Mỗi chỉ số có ngưỡng
riêng theo `QD-002`. Combined = (R-L + Key-F1)/2 vẫn được tính và báo cáo, nhưng là **đại
lượng dẫn xuất** tính sau, không phải tiêu chí quyết định.

**Điều kiện thành công** trở thành phép **VÀ** trên hai chỉ số:

| Mức | ROUGE-L | Key-F1 | Combined *(dẫn xuất)* |
|---|---|---|---|
| Tối thiểu | > 0,3108 | > 0,4331 | ~0,3720 |
| Kỳ vọng | ≥ 0,3113 | ≥ 0,5085 | ~0,4099 |
| Mục tiêu (`QD-002`) | ≥ 0,3269 | ≥ 0,5339 | ~0,4304 |

**Luật phân xử khi hai cấu hình đi ngược chiều** — Vì bỏ chỉ số chính duy nhất, phải có
luật thay thế ghi **trước** khi thấy kết quả, nếu không sẽ rơi vào chỗ chọn theo cảm tính
sau khi đã biết số:

> Nếu cấu hình X hơn về ROUGE-L còn cấu hình Y hơn về Key-F1, và **cả hai đều đạt hoặc
> cùng không đạt** mức ngưỡng đang xét, thì **Combined dẫn xuất là căn cứ xếp hạng**. Nếu
> chỉ một cấu hình đạt đủ **cả hai** ngưỡng thì cấu hình đó thắng, bất kể Combined.

**Lý do** — Quyết định của tác giả, và nó có cơ sở khoa học thật: đây là bài toán học đa
nhiệm, việc nén hai tác vụ vào một số trung bình có thể che giấu chính hiện tượng cần
nghiên cứu (chưng cất giúp nhánh nào, hại nhánh nào). Quy tắc "một chỉ số chính" của khung
sinh ra để chống chọn-sau-khi-thấy-kết-quả; ở đây mục tiêu đó vẫn được bảo toàn bằng luật
phân xử ghi trước ở trên.

**Bằng chứng** — `A4` §2–3 (tác giả nêu ngay từ đầu là muốn cân bằng hai nhánh); ô duyệt
`B4` ngày 2026-08-17.

**Hệ quả**
- Được gì: bảng kết quả phản ánh đúng bản chất đa nhiệm; mỗi nhánh có tiếng nói riêng.
- Mất gì / trả giá: mất luật phân xử tự động; phải dựa vào luật thay thế ở trên. Nếu luật
  đó cũng không phân xử được một trường hợp cụ thể, phải ghi một quyết định mới ở đây —
  **không được quyết định miệng sau khi đã thấy số**.
- Điều gì trở nên khó thay đổi: `B1` `YC-01` `YC-02` `YC-03` giữ nguyên ngưỡng nhưng đổi
  vai: `YC-02` và `YC-03` từ "sàn cứng" thành **hai chỉ số chính**; `YC-01` từ "chỉ số
  chính" thành **chỉ số dẫn xuất**. Các giả thuyết `GT-1`, `GT-2`, `GT-3` trong `B2` phát
  biểu ngưỡng theo Combined vẫn **kiểm chứng được nguyên vẹn** (vì Combined vẫn được tính),
  nhưng khi kết luận phải báo cáo thêm Δ của **từng** chỉ số.

**Khi nào cần xem lại** — Nếu gặp một trường hợp mà luật phân xử ở trên vẫn không quyết
được, hoặc nếu tới Bước 6 thấy việc có hai chỉ số chính khiến bảng kết quả không kể được
câu chuyện mạch lạc.

---

## QD-007 — Giáo viên: PhoBERT-base (cửa sổ trượt 2 cửa) và ViT5-base gốc

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Trạng thái | ĐANG DÙNG |
| Người quyết định | hdtrung (tác giả) |

**Bối cảnh** — PhoBERT nhận tối đa 256 token (`max_position_embeddings=258`) trong khi học
sinh đọc 512. Phải chọn cách xử lý khoảng lệch này trước khi viết mã trích đặc trưng.

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | PhoBERT + cửa sổ trượt 2 cửa (0–255, 224–511, chồng 32) | Phủ đủ 512 token; giữ mô hình mạnh nhất cho tiếng Việt | 2 lần forward; cần py_vncorenlp | Cache 1 lần, không ảnh hưởng thời gian huấn luyện |
| B | PhoBERT chỉ 256 token đầu | Đơn giản nhất | Mất 7,3 điểm phủ từ khoá (12% tương đối); nửa sau chuỗi không có mục tiêu chưng cất | 0 |
| C | XLM-R-base 512 token | Một lần forward, không cần tách từ, đã có sẵn | Đa ngữ nên thường yếu hơn PhoBERT trên tiếng Việt → nguy cơ trượt cổng G1 | 0 |
| D | không làm gì (không dùng giáo viên từ khoá) | — | Mất một nửa phương pháp | — |

**Quyết định** — **Giáo viên từ khoá: `vinai/phobert-base` + CRF, cửa sổ trượt 2 cửa chồng
lấn 32 token.** **Giáo viên tóm tắt: `VietAI/vit5-base` gốc**, tự fine-tune trên `train.csv`.

**Lý do** — Đo được ngày 2026-08-17: 256 token đầu chỉ chứa **53,0%** (train) / **52,8%**
(test) từ khoá vàng, so với 60,3% / 60,5% trong 512 token. Chọn phương án B là tự nguyện vứt
7,3 điểm tín hiệu giám sát của giáo viên. Vì giáo viên bị đóng băng và đặc trưng được cache
một lần, chi phí 2 lần forward không đụng tới thời gian huấn luyện học sinh.

Về ViT5: không dùng bản `vietnews-summarization` vì corpus Vietnews lấy từ tuoitre.vn,
**vnexpress.net**, nguoiduatin.vn — trùng nguồn với dữ liệu dự án (`TL-02`, `QA-004`, `YC-07`).

**Bằng chứng** — Phép đo phủ từ khoá 256 vs 512 (2026-08-17); config PhoBERT đọc trên máy;
tra cứu nguồn corpus Vietnews.

**Hệ quả**
- Được gì: giáo viên phủ trọn chuỗi đầu vào của học sinh; không rò rỉ qua checkpoint.
- Mất gì: phải cài `py_vncorenlp`; phải tự fine-tune ViT5 (thêm ~4–6 giờ GPU).
- Điều gì trở nên khó thay đổi: định dạng cache đặc trưng gắn với lưới từ 512 vị trí.

**Khi nào cần xem lại** — Nếu cổng G1 (`YC-12`) cho thấy PhoBERT-base yếu hơn học sinh;
khi đó cân nhắc PhoBERT-large (`TH-3`) hoặc XLM-R, tiêu một suất trong hạn `QD-005`.

---

## QD-008 — Cơ chế hoà giải: bản đồ đồng thuận từ độ nổi bật của hai giáo viên

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Trạng thái | ĐANG DÙNG |
| Người quyết định | hdtrung (tác giả) |

**Bối cảnh** — `RR-04` và `QA-003` treo từ đầu dự án: nếu hai giáo viên đóng băng thì mất
mát tương phản không cập nhật được tham số nào của họ, nên "hai giáo viên kiểm tra chéo
nhau" là ẩn dụ chứ chưa phải cơ chế. Phải biến nó thành một vật thể tính được, hoặc bỏ.

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | **Bản đồ đồng thuận**: mỗi giáo viên cho một bản đồ độ nổi bật trên cùng chuỗi nguồn; lấy `min` làm trọng số cho hai mất mát chưng cất | Tính được từ giáo viên đóng băng → giải `RR-04`; **0 tham số thêm** → ablation khớp tham số tuyệt đối; `GT-3b` kiểm chứng trực tiếp; vẽ được thành hình cho bài báo | Là cơ chế "trọng số hoá", nhẹ hơn ý tưởng ban đầu | 0 |
| B | Không gian hoà giải học được (2 lớp chiếu + InfoNCE) | Gần ý tưởng gốc nhất; là "không gian chung" thật | Thêm tham số → ablation lệch; `GT-3b` khó kiểm chứng; khó vẽ hình | +2 lớp chiếu |
| C | Làm cả hai, so sánh | Bảng ablation mạnh nhất | Tiêu 2 suất trong hạn 10 của `QD-005`, +7h GPU | 1 lần chạy |
| D | không làm gì (bỏ hoà giải, chỉ chưng cất song song) | Đơn giản | Mất đóng góp mới nhất của bài — chính là `BL-5` | — |

**Quyết định** — Dùng **bản đồ đồng thuận**: $A(i) = \mathrm{norm}\big(\min(m_{key}(i), m_{sum}(i))\big)$,
với $m_{key}$ từ phân phối nhãn BIOES của PhoBERT và $m_{sum}$ từ **cross-attention của
decoder ViT5** trên cùng chuỗi nguồn. Trọng số mất mát $\omega_i = 1 + \lambda_A A(i)$.

**Lý do** — Ba tính chất quyết định: (1) biến "kiểm tra chéo" thành vật thể tính được từ
giáo viên đóng băng, nên bài báo mô tả đúng cơ chế thật; (2) **không thêm tham số nào**,
nên `BL-5` ($\lambda_A=0$) và cấu hình đầy đủ khớp tham số tuyệt đối — thoả điều kiện
khắt khe nhất của khung ở Bước 6 và là mục người phản biện kiểm tra đầu tiên; (3) `GT-3b`
kiểm chứng được cơ chế chứ không chỉ kiểm chứng kết quả.

Việc lấy cross-attention thay vì chỉ lấy trạng thái encoder là có chủ ý: câu hỏi gốc của
nghiên cứu — "bản tóm tắt có bao hàm các thực thể từ khoá không" — là câu hỏi về việc
*nhìn vào đâu*, và cross-attention là đại lượng đo đúng điều đó.

**Bằng chứng** — `HC-002` (43,3% từ khoá có trong tóm tắt); `RR-04`; quy tắc khớp tham số
của `Pipeline_template.md` Bước 6.

**Hệ quả**
- Được gì: cơ chế thật thay cho ẩn dụ; ablation sạch; hình minh hoạ dễ vẽ.
- Mất gì: nhẹ hơn ý tưởng "hai giáo viên tác động lẫn nhau" ban đầu — bài báo phải phát
  biểu là **agreement-gated distillation**, không được viết là hai giáo viên cập nhật nhau.
- Điều gì trở nên khó thay đổi: ghi chú ở `B4` §3 về lệch tham số giữa `BL-5` và cấu hình
  đầy đủ **không còn áp dụng** — nhờ chính lựa chọn này.

**Khi nào cần xem lại** — Nếu phép đo độ chồng lấn giữa $m_{key}$ và $m_{sum}$ (chạy trước
`TN-08`) cho thấy hai bản đồ gần như không giao nhau: khi đó `A(i)` gần phẳng, $\lambda_A$
vô nghĩa, và phải chuyển sang phương án B hoặc bỏ hẳn hoà giải.

---

## QD-009 — Căn chỉnh ba tokenizer ở mức TỪ

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Trạng thái | ĐANG DÙNG |
| Người quyết định | hdtrung (tác giả) |

**Bối cảnh** — Học sinh dùng ByteLevelBPE 40k tự huấn luyện, PhoBERT dùng BPE trên văn bản
đã tách từ, ViT5 dùng SentencePiece. Chưng cất theo đặc trưng bắt buộc phải có ánh xạ giữa
ba không gian vị trí này.

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | Gộp về **mức từ** qua offset ký tự | Tái dùng `token_to_word_maps` + `token_offsets_list` đã có sẵn trong `data.py:84-112`; chắc chắn, dễ viết test kiểm chứng | Mất thông tin nội bộ từ ghép | Thấp |
| B | Token-to-token qua ma trận chồng lấn span | Giữ độ phân giải mịn hơn | Phức tạp; lệch căn chỉnh âm thầm rất khó phát hiện | Vừa |
| C | Không căn chỉnh (RKD, khớp quan hệ giữa các bài) | Miễn nhiễm với lệch tokenizer | Mất thông tin **vị trí** — mà nhánh từ khoá cần biết chính xác *từ nào* là từ khoá | Thấp |
| D | không làm gì | — | Không thể chưng cất theo đặc trưng | — |

**Quyết định** — Gộp cả ba về **lưới từ chung** bằng offset ký tự, dùng trung bình cộng
trên các subword thuộc cùng một từ.

**Lý do** — Hạ tầng đã có sẵn trong mã (không phải xây mới), và mức từ là mức thấp nhất mà
cả ba tokenizer đều đồng ý về ranh giới. Phương án C bị loại vì bài toán từ khoá về bản
chất là bài toán vị trí.

**Bằng chứng** — `transmtl/data.py:84-112` (`token_offsets_list`, `token_to_word_maps` đã
tồn tại); `transmtl/preprocessing.py` (`get_word_spans`).

**Hệ quả**
- Được gì: đường căn chỉnh ngắn, kiểm chứng được bằng test đơn vị.
- Mất gì: độ phân giải dừng ở mức từ, không xuống subword.
- Điều gì trở nên khó thay đổi: định dạng cache đặc trưng là ma trận `M × 768` theo lưới từ.

**Khi nào cần xem lại** — Nếu chưng cất không có tác dụng và nghi ngờ nguyên nhân là độ
phân giải quá thô (mục 8.2 của `B6`).

---

## QD-010 — Gắn mất mát chưng cất SAU MMoE, mỗi nhánh một giáo viên

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Trạng thái | ĐANG DÙNG |
| Người quyết định | hdtrung (tác giả) |

**Bối cảnh** — Phải chọn điểm trong kiến trúc học sinh để áp mất mát chưng cất. Công trình
trước đã có một bài học đắt ở đúng câu hỏi này: đưa tri thức vào backbone chung làm ROUGE-1
tụt từ 0,53 xuống 0,46, phải phát minh cơ chế cô lập gradient mới thoát ra.

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | Sau MMoE: `enc_out_key` học PhoBERT, `enc_out_sum` học ViT5 | Đúng tinh thần MMoE (mỗi cổng định tuyến cho một tác vụ); cô lập rủi ro giữa hai nhánh | Không định hình trực tiếp backbone chung | 0 |
| B | Backbone chung (`enc_out_shared`) | Tác động mạnh nhất lên biểu diễn nền | Đúng chỗ công trình trước đã vấp; nguy cơ vi phạm `YC-02` | 0 |
| C | Cả hai tầng, mỗi tầng một hệ số | Đầy đủ nhất về lý thuyết | Thêm 2 siêu tham số phải dò, tốn suất trong hạn `QD-005` | Cao |
| D | không làm gì | — | Không có phương pháp | — |

**Quyết định** — Gắn **sau MMoE**, mỗi nhánh học giáo viên chuyên biệt của nó. Hai mất mát
chưng cất được **cộng vào mất mát tác vụ tương ứng trước khi backward**, giữ nguyên cấu
trúc hai lần backward của PCGrad bất đối xứng.

**Lý do** — Tránh lặp lại ngõ cụt đã biết của công trình trước, đồng thời tôn trọng thiết
kế MMoE vốn sinh ra để tách biểu diễn theo tác vụ. Việc gộp trước khi backward là chi tiết
quan trọng: nếu tách thành tác vụ thứ ba thì mỗi batch phải backward ba lần thay vì hai,
đội chi phí huấn luyện lên đáng kể.

**Bằng chứng** — `transmtl/train.py:140-182` (cấu trúc PCGrad hiện có);
`transmtl/model.py:393-400` (`enc_out_sum`, `enc_out_key` sau MMoE); bài học ROUGE-1
0,53 → 0,46 của công trình trước.

**Hệ quả**
- Được gì: hai nhánh cô lập; chi phí huấn luyện không đổi so với baseline.
- Mất gì: backbone chung chỉ nhận tín hiệu chưng cất gián tiếp qua MMoE.
- Điều gì trở nên khó thay đổi: nếu sau này muốn thử phương án C thì phải sửa vòng huấn
  luyện, không chỉ đổi siêu tham số.

**Khi nào cần xem lại** — Nếu `TN-05`/`TN-06` cho thấy chưng cất gần như không tác dụng,
nghi phạm đầu tiên là điểm gắn quá xa backbone; khi đó thử phương án C, tiêu một suất
trong hạn `QD-005`.

---

## QD-011 — Bỏ hạn "10 lần training"; tiêu chí dừng chỉ còn mốc 3 tuần — thay thế QD-005

| Mục | Nội dung |
|---|---|
| Ngày | 2026-08-17 |
| Trạng thái | ĐANG DÙNG · **thay thế `QD-005`** |
| Người quyết định | hdtrung (tác giả), khi duyệt `B6` |

**Bối cảnh** — `QD-005` (ghi cùng ngày) diễn giải hạn "10 lần training" của `A4` §6 là
"10 cấu hình FKD khác nhau". Khi duyệt `B6`, tác giả ghi vào ô duyệt: *"bỏ đi tất cả những
phần nào nói đến sau 10 lần chạy thì đổi hướng, mà chỉ còn là sau 3 tuần… để các thực
nghiệm có thể chạy thoải mái hơn và tìm ra hướng đi tốt hơn."*

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | **Bỏ hẳn hạn số lần, chỉ giữ mốc 3 tuần** | Không gò bó số cấu hình được thử; ngân sách GPU thực tế (~100 giờ trên quỹ 4 ngày máy × 8 tuần) vốn dư rộng nên hạn số lần là ràng buộc giả | Mất một lớp bảo vệ chống sa đà tinh chỉnh vô hạn | 0 |
| B | Giữ `QD-005` (10 cấu hình FKD) | Có kỷ luật dừng theo số lần | Có thể chặn đúng lúc đang tìm ra hướng tốt | 0 |
| C | Nới lên 20 lần | Trung dung | Con số vẫn tuỳ ý, không dựa trên gì | 0 |

**Quyết định** — Tiêu chí dừng của dự án **chỉ còn một**: sau **3 tuần** kể từ lần chạy
phương pháp đề xuất đầu tiên mà chưa đạt ngưỡng `QD-002` (ROUGE-L ≥ 0,3269 **và**
Key-F1 ≥ 0,5339) thì xem xét đổi hướng. **Không còn giới hạn số lần chạy.**

**Lý do** — Quyết định của tác giả. Có cơ sở thực tế: mốc thời gian vốn đã là ràng buộc
chặt hơn (3 tuần ≈ 12 ngày máy ≈ tối đa ~40 lần chạy), nên hạn 10 lần chỉ chặn thêm mà
không bảo vệ thêm điều gì.

**Bằng chứng** — Ô duyệt `B6` ngày 2026-08-17; tính toán ngân sách ở `B5` mục 1.

**Hệ quả**
- Được gì: tự do thử nhiều biến thể FKD trong cửa sổ 3 tuần.
- Mất gì: không còn cơ chế đếm để cảnh báo sớm việc sa đà tinh chỉnh; phải dựa vào mốc
  thời gian và vào việc `C2` ghi đủ mọi lần chạy.
- Cần sửa theo: mọi chỗ nhắc "10 lần" / "5 suất còn lại" trong `B5` mục 1, `B6` mục 8,
  `QD-007`, `QD-008`, `QD-010` nay **không còn hiệu lực** — đọc chúng thì bỏ qua vế số lần,
  giữ vế thời gian. *(Không sửa file cũ theo quy tắc "chỉ thêm mới, không sửa mục cũ".)*

**Khi nào cần xem lại** — Đúng mốc 3 tuần kể từ lần chạy FKD đầu tiên.

---

## QD-012 — Ngưỡng nhiễu của dự án: ROUGE-L 0,0059 · Key-F1 0,0085

**Ngày** 2026-08-20 · **Nguồn** TN-02 · **Điền vào** `B4` mục 1.4 (vốn để `CHƯA BIẾT`)

**Bối cảnh** — `B4` mục 1.4 chốt trước quy tắc "chênh lệch nhỏ hơn độ lệch chuẩn giữa 3
seed của baseline thì không được gọi là cải thiện", nhưng để trống con số vì chưa đo.
TN-02 chạy đủ 3 seed ngày 2026-08-20 nên nay điền được.

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | **Dùng độ lệch riêng của từng chỉ số chính** (R-L 0,0059 · Key-F1 0,0085) | Khớp với `QD-006` vốn coi hai chỉ số là ngang hàng; mỗi chỉ số bị phán xét bằng nhiễu của chính nó | Hai ngưỡng phải nhớ thay vì một | 0 |
| B | Dùng độ lệch Combined 0,0028 cho tất cả | Một con số duy nhất, đúng nguyên văn `B4` mục 1.4 | **Sai về thống kê.** Combined nhỏ hơn cả hai thành phần vì hai sai số triệt tiêu nhau; lấy nó phán xét R-L sẽ cho phép tuyên bố cải thiện ở mức thực chất là nhiễu | 0 |
| C | Tăng số seed để ước lượng chính xác hơn | Ước lượng từ n=3 rất nhiễu | Mỗi seed ~8 giờ GPU; chưa đáng ở giai đoạn baseline | ~24 giờ GPU |

**Quyết định** — Phương án **A**. Ngưỡng phán xử: **ROUGE-L 0,0059** và **Key-F1 0,0085**.
Combined 0,0028 chỉ ghi để tham khảo, **không** dùng phân xử. **ROUGE-2 (độ lệch 0,0134,
biên độ 0,0250) không được dùng để phân xử bất cứ điều gì** — nó nhiễu hơn cả khoảng cách
giữa hai công trình trước.

**Lý do** — `QD-006` đã bỏ Combined khỏi vai trò chỉ số quyết định, nên ngưỡng cũng phải
theo hai chỉ số chính. Chọn B sẽ tạo ra một lỗ hổng cụ thể: một cải thiện ROUGE-L cỡ
0,004 sẽ "vượt ngưỡng 0,0028" trong khi nằm gọn trong nhiễu seed của chính chỉ số đó.

**Bằng chứng** — TN-02, 3 seed, `thi_nghiem/TN-02_baseline_3seed.md`. Số thô ở
`souce_code/checkpoints/base_s{42,43,44}_test_results.txt`.

**Hệ quả**
- Được gì: `QD-002` (5% tương đối = 0,0186 trên Combined) gấp 6,6 lần nhiễu → vẫn dùng
  được, không phải thiết kế lại cách so sánh.
- Mất gì: các số này là **chặn trên** của nhiễu seed thuần tuý, vì huấn luyện không tái
  lập từng bit dù cố định seed (đo 2026-08-19: cùng seed 42, ROUGE1 epoch 1 ra 0,1520 rồi
  0,1523). Nhiễu phần cứng đã lẫn vào.
- Cần sửa theo: `B4` mục 1.4 đã điền. Mọi so sánh từ TN-04 trở đi phải đối chiếu hai
  ngưỡng này **trước** khi gọi bất cứ thứ gì là cải thiện, và vẫn phải kèm paired
  bootstrap theo `YC-08`/`YC-09`.

**Khi nào cần xem lại** — Khi TN-08 chạy xong 3 seed của cấu hình đầy đủ: gộp 6 lần chạy
sẽ cho ước lượng nhiễu tốt hơn n=3.

---

## QD-013 — Bổ sung tỷ lệ n-gram mới làm chỉ số phụ; loại BERTScore vì vòng luẩn quẩn

**Ngày** 2026-08-21 · **Người quyết** người dùng · **Điền vào** `B4` mục 2.1

**Bối cảnh** — TN-01 và TN-02 cho thấy ROUGE thưởng việc chép nguyên văn trên corpus tin
tức: BL-0 lead-3 (không huấn luyện) đạt ROUGE-2 0,2177, **vượt** BL-1 (0,1716) và vượt cả
hai công trình trước. Thêm nữa độ lệch giữa seed của ROUGE-2 (0,0134) lớn hơn khoảng cách
giữa hai công trình trước. Cần một đại lượng đo được việc "diễn đạt lại" thay vì "chép".

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | **Tỷ lệ n-gram mới** | Phép đếm thuần, không dùng mô hình nào → không có xung đột lợi ích; rẻ; có mốc neo tuyệt đối (lead-3 = 0,0000 theo định nghĩa, đã đo đúng) | Không đo được ngữ nghĩa; sinh bừa cũng đạt 1,00 nên phải đọc kèm ROUGE | ~0 |
| B | BERTScore | Đo được tương đồng ngữ nghĩa | **Vòng luẩn quẩn**: BERTScore tiếng Việt chạy trên PLM tiếng Việt, lựa chọn tự nhiên là PhoBERT — **chính là giáo viên từ khoá** (`QD-007`). Chấm điểm học sinh vừa chưng cất từ PhoBERT bằng chính PhoBERT thì chênh lệch đo được không tách khỏi hiệu ứng đó | tải mô hình + chậm |
| C | Cả hai | Đầy đủ | Vẫn dính nhược điểm của B | cao |

**Quyết định** — Phương án **A**. Thêm `novel-1/2/3-gram` vào `B4` mục 2 với tư cách
**chỉ số phụ**. Hai chỉ số chính theo `QD-006` (ROUGE-L, Key-F1) **không đổi**. Chỉ số mới
**không dùng để phân xử thắng thua**, chỉ dùng để diễn giải.

**Lý do** — Quyết định của người dùng ("Có bổ sung tỷ lệ n-gram mới hoặc BERTScore vào
B4"). Chọn A trong hai lựa chọn vì lập luận vòng luẩn quẩn ở trên: nếu dùng B, một phản
biện có thể bác toàn bộ phần cải thiện ngữ nghĩa bằng đúng một câu.

**Bằng chứng** — TN-01 (`C2`), TN-02 (`C3`), `HC-005`. Cài đặt đã kiểm chứng: chạy trên
300 bài `val` cho `novel-1/2/3gram = 0,0000` đúng như dự đoán lý thuyết cho lead-3.

**Hệ quả**
- Được gì: có cách phân biệt "hiểu" với "chép"; chặn trước một câu phản biện chắc chắn sẽ
  có ở mục tóm tắt.
- Mất gì: chưa có ngưỡng nhiễu cho chỉ số này (sẽ có khi TN-08 chạy 3 seed).
- Cần sửa theo: `transmtl/evaluation.py` (`evaluate_novel_ngrams`), `transmtl/tester.py`
  (báo cáo + ghi vào dump để bootstrap được ở TN-10), `scripts/baseline_trivial.py`.
  **Các kết quả TN-02 đã có KHÔNG có số này** — muốn có phải chạy lại `--mode test` trên
  3 checkpoint đã lưu (~10 phút), và đó là một lần chạm `test.csv` nữa.

**Khi nào cần xem lại** — Nếu về sau vẫn muốn BERTScore, bắt buộc dùng PLM **ngoài** tập
giáo viên (ví dụ `xlm-roberta`) và nói rõ lý do.

---

## QD-014 — Kỷ luật chạm test từ TN-03: chọn cấu hình trên `val`, đo test đúng một lần

**Ngày** 2026-08-21 · **Người quyết** người dùng · **Liên quan** `C2` bảng cuối, `A1` §8

**Bối cảnh** — Bảng "Số lần đã dùng test set" trong `C2` cảnh báo ở mốc 3 dòng; sau TN-01
và TN-02 đã là 4 dòng. Không lần nào là tinh chỉnh trên test (một phép đo sàn, một phép đo
mốc 3 seed), nhưng ngân sách đã hết và còn 8 thí nghiệm phía trước.

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | **Chọn cấu hình trên `val`, đo test đúng một lần cho mỗi cấu hình đã chốt** | Chặn được đúng cơ chế làm lạc quan hoá kết quả; `val` không giới hạn nên không mất gì về khả năng thử nghiệm | Phải kỷ luật hơn, không được "xem thử test rồi chỉnh" | 0 |
| B | Không ràng buộc thêm, cứ ghi vào `C2` | Linh hoạt | Rủi ro lạc quan hoá tăng dần theo số lần chạm; đúng thứ `A1` §8 cấm | 0 |

**Quyết định** — Phương án **A**. Từ TN-03 trở đi: mọi so sánh, chọn siêu tham số và quyết
định GO/NO-GO làm **trên `val`**. Chỉ chạm `test.csv` khi cấu hình đã chốt, mỗi cấu hình
**một lần**, và phải ghi lý do vào bảng cuối `C2`.

**Lý do** — Quyết định của người dùng. `A1` §8 vốn đã cấm "dùng tập test để tinh chỉnh lặp
lại"; đây là việc biến điều cấm đó thành một quy trình cụ thể thay vì một lời hứa.

**Bằng chứng** — `C2` bảng cuối (4 dòng); `A1` §8.

**Hệ quả**
- Được gì: con số cuối cùng trong bài báo giữ được ý nghĩa thống kê.
- Mất gì: không được "nhìn thử" test giữa chừng, kể cả khi tò mò.
- Cần sửa theo: cổng **G1** ở TN-03 phải phán xử trên `val`, không phải test. Ngưỡng so
  sánh tương ứng cũng phải là số `val` của học sinh chứ không phải số test 0,4378/0,3056.
  **Điều này khác với cách `HUONG_DAN_CHAY.md` §5 đang mô tả — phải sửa hướng dẫn.**

**Khi nào cần xem lại** — Không. Ràng buộc này giữ tới hết dự án.

---

## QD-015 — Giáo viên từ khoá dự phòng: XLM-R large + CRF

**Ngày** 2026-08-21 · **Người quyết** người dùng · **Điều kiện** chỉ thi hành nếu
v4 (PhoBERT + CRF) không vượt Key-F1 0,4397 trên `val` · **Liên quan** `HC-009`, `QD-007`

**Bối cảnh** — TN-03 cổng G1: giáo viên từ khoá PhoBERT-base thua học sinh qua ba cấu
hình (0,2926 · 0,3015 · 0,3047 so với 0,4397). `HC-009` chỉ ra phép so lẫn bốn yếu tố;
v4 đang chạy để tách bạch yếu tố CRF. Người dùng đặt câu hỏi vì sao giáo viên chỉ được
3–5 epoch trong khi học sinh có 100, và đề xuất đổi mô hình nếu v4 vẫn không đủ.

**Về số epoch — trả lời để lưu lại.** Con số 3/5 đặt theo hai căn cứ: quy ước fine-tune
PLM (2–5 epoch, quá thì dễ quá khớp) và ngân sách 6 giờ GPU của `B5` cho TN-03. Đó là
đặt theo quy ước và ngân sách, **không** theo bằng chứng. Bằng chứng thu được sau đó lại
xác nhận epoch không phải nút thắt:

| epoch | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| v2 (argmax) | 0,2078 | 0,2883 | 0,2855 | **0,3015** | 0,2996 |
| v3 (trọng số 10) | 0,2950 | 0,2754 | **0,3047** | 0,2906 | 0,2933 |

Cả hai bão hoà từ epoch 3–4 rồi dao động, không phải đang leo dở. Học sinh thì leo tới
epoch 91–95 mới đạt đỉnh vì nó học từ số không. Vậy "100 so với 5 epoch" trong `HC-009`
là chênh lệch **có thật nhưng không phải nguyên nhân** — với hai cấu hình này.

**Các phương án đã cân nhắc**

| # | Phương án | Ưu | Nhược | Chi phí |
|---|---|---|---|---|
| A | **XLM-R large + CRF** | 560M tham số, 24 tầng, 1024 chiều ẩn. **514 vị trí → 510 subword trong MỘT cửa**, phủ nhiều hơn cả 2 cửa ghép của PhoBERT (476) mà không cần khâu ghép. Tiền huấn luyện CC-100, không dính `YC-07`. Xuất đặc trưng mức từ dễ, khớp `QD-009` sẵn | Đa ngữ nên có thể kém PhoBERT ở sắc thái tiếng Việt; chiều ẩn 1024 khác 768 nên lớp chiếu FKD phải đổi kích thước | ~2–3 giờ GPU |
| B | PhoBERT-large + CRF | Cùng họ, đổi ít mã nhất, so sánh sạch nhất với kết quả hiện có | **Cùng dữ liệu tiền huấn luyện với base** nên nhiều khả năng lặp lại đúng giới hạn cũ; vẫn chỉ 258 vị trí | ~2 giờ GPU |
| C | LLM sinh từ khoá (Qwen/SeaLLM + LoRA) | Tiềm năng cao nhất | Đổi bài toán từ gán nhãn sang sinh văn bản → phải viết lại cách trích đặc trưng mức từ, `QD-009` phải sửa | cao nhất |
| D | Dùng ViT5 làm giáo viên cho cả hai nhánh | Rẻ nhất, ViT5 đã qua cổng | Chỉ còn **một** giáo viên → mất bản đồ đồng thuận (`QD-008`), tức mất đóng góp chính của đề tài | ~0 |

**Quyết định** — Phương án **A**, thi hành **có điều kiện**: chỉ chạy nếu v4 trượt.

**Lý do** — Quyết định của người dùng. Có cơ sở cấu trúc chứ không chỉ là "mô hình to
hơn": lợi thế 510-subword-một-cửa giải quyết luôn vấn đề phủ ngữ cảnh mà `LOI-003` phải
vá bằng cửa sổ trượt, và loại bỏ khâu ghép cửa vốn là một nguồn lỗi.

**Hệ quả**
- Cần sửa theo: `--model` đã thêm vào `train_teacher_key.py`, độ dài cửa đọc **từ config**
  của mô hình chứ không hardcode (tránh lặp lại `LOI-001`). Lớp chiếu FKD trong
  `fkd/trainer.py` phải nhận chiều 1024 thay vì 768 — **chưa kiểm**.
- Mất gì: nếu XLM-R qua cổng, hai giáo viên sẽ thuộc hai họ khác nhau (XLM-R đa ngữ +
  ViT5 tiếng Việt). Bản đồ đồng thuận vẫn tính được vì nó chỉ cần độ nổi bật trên lưới
  từ chung, nhưng phải nói rõ trong bài báo rằng hai giáo viên không cùng họ.

**Khi nào cần xem lại** — Ngay khi v4 xong.

---

---

## `QD-016` — Chọn trên `val`, `test` chỉ để báo cáo (Stage 1)

**Ngày:** 2026-08-22 · **Người quyết:** người dùng

**Bối cảnh.** Thiết kế Stage 1 của người dùng có bước *"đánh giá lại trên tập test... chọn
ra model tốt nhất cho từng task vụ"*. Việc **chọn** trên test là model selection trên test —
`A1` §8 cấm, và `C2` đã ở 4/3 dòng cảnh báo.

**Ba phương án đã trình.** Chọn trên `val` · chọn trên `test` và ghi nhận hạn chế · chia đôi
`test`.

**Quyết định: chọn trên `val`.**

| Bước | Tập |
|---|---|
| Chọn epoch tốt nhất, mỗi nhiệm vụ mỗi giáo viên | `val` |
| Chọn giáo viên nào thắng nhiệm vụ nào | `val` |
| Kịch bản A (chưa học chéo) vs B (đã học chéo) | `test`, đo **đúng một lần** |

**Vì sao.** Người dùng vẫn thấy đúng bảng so sánh A/B trên test như mong muốn; chỉ khác là
test không tham gia vào việc chọn. Phương án chia đôi test bị loại vì `A1` §8 cấm đổi cách
chia dữ liệu, và 6504 bài chia đôi sẽ nới dải nhiễu Key-F1 từ 0,0085 lên khoảng 0,0120 —
đủ để nuốt mất chính hiệu ứng cần đo.

**Hệ quả.** `C2` sẽ tăng từ 4 lên 5 dòng khi đo kịch bản A, và 6 khi đo kịch bản B. Hai lần
chạm này là **báo cáo**, không phải tinh chỉnh — phải ghi rõ như vậy trong `C2`.

---

## `QD-017` — Ngưỡng nhiễu `QD-012` chỉ là mốc thô; bước chọn dùng paired bootstrap

**Ngày:** 2026-08-22 · **Người quyết:** người dùng (điều kiện kèm khi duyệt `B6` v2)

**Bối cảnh.** Người dùng hỏi ngưỡng `R-L 0,0059 · Key-F1 0,0085` lấy từ đâu. Truy lại:
độ lệch chuẩn mẫu (ddof=1) giữa 3 seed của baseline TN-02 trên test —
R-L {0,3124 · 0,3016 · 0,3028}, Key-F1 {0,4297 · 0,4370 · 0,4467}. Số thô ở
`checkpoints/base_s{42,43,44}_test_results.txt`. Điểm tốt của quy trình: `B4` §1.4 chốt
**luật** trước, để ô số `CHƯA BIẾT`, TN-02 chỉ điền vào chỗ đã hẹn.

**Hai sai lệch phát hiện khi truy lại.**

1. `QD-012` ghi "ước lượng từ n=3 rất nhiễu" nhưng **không định lượng**. Định lượng
   (chi-bình phương, 2 bậc tự do): KTC 95% của σ thật là **R-L [0,0031 – 0,0372]** và
   **Key-F1 [0,0044 – 0,0536]** — rộng gấp **12 lần**.
2. Đó là độ lệch của **MỘT hệ**, không phải của **HIỆU giữa hai hệ**. `SE(hiệu)` với 3 seed
   mỗi bên `= s·√(2/3)` = 0,0048 · 0,0070; tiêu chí ~95% cần ~2·SE = **0,0096 · 0,0140**.
   Ngưỡng đang dùng **dễ dãi hơn** một phép thử ý nghĩa thật.

**Quyết định.**

| Phép so | Công cụ |
|---|---|
| Teacher A vs teacher B (chọn Stage 1) | **paired bootstrap 10.000 lần trên `val`** |
| Teacher vs student (cổng G1) | ngưỡng seed `QD-012`, ghi rõ là **mốc THÔ** |
| Cấu hình FKD vs baseline (TN-04+) | cả hai (`B4` §1.4 + `YC-08`/`YC-09`) |

Mọi lần nêu ngưỡng seed **phải kèm KTC 95% của chính nó**. Nêu `0,0059` như hằng số là
trình bày sai độ chắc chắn.

**Không huỷ `QD-012`.** `QD-012` vẫn đúng trong phạm vi nó được lập ra (so cấu hình FKD với
baseline, cùng kiến trúc student). `QD-017` giới hạn phạm vi áp dụng, không thay số.

**Cần sửa theo.** `B6` v2 §6.5 (đã sửa) · `scripts/bootstrap_compare.py` cần thêm chế độ so
hai teacher trên `val` · `D5`/`HC-011`.


---

## `QD-018` — Mốc baseline là `TransMTL_v2`; `OntoKG-TransMTL` ngoài phạm vi

**Ngày:** 2026-08-22 · **Người quyết:** người dùng

**Mốc:** `TransMTL_v2` — ROUGE-L **0,3108** · Key-F1 **0,4331** (P 0,5932 R 0,3410), 36,0M.

**`OntoKG-TransMTL` (F1 0,5085) KHÔNG dùng để so sánh.** Người dùng: *"đây là bài độc lập,
không cần so sánh với OntoKG+TransMTL"*. Không mở lại, kể cả khi nó là mốc cao hơn.

**Hệ quả cho các con số đã ghi.** Trước quyết định này Claude dùng bản tái lập `TN-02`
(Key-F1 0,4378 test / 0,4397 val) làm mốc. Chênh với số công bố là `+0,0047`, **trong dải
nhiễu 0,0085** — mọi phán xử cổng G1 đã ghi **không đổi**:

| giáo viên | Key-F1 | so với `TransMTL_v2` 0,4331 |
|---|---|---|
| XLM-R large + CRF | 0,3566 | −0,0765 |
| BARTpho sinh (`TN-03c`) | 0,3662 | −0,0669 |

**Câu hỏi đã huỷ.** Claude từng nêu: *"OntoKG có xuất được cụm vắng qua liên kết tri thức
không?"* — không cần trả lời nữa, xoá khỏi `E7`.

---

## `QD-019` — Cả hai giáo viên BẮT BUỘC phải vượt học sinh ở nhiệm vụ được gán

**Ngày:** 2026-08-23 · **Người quyết:** người dùng (nêu 2 lần, lần này chốt là bắt buộc)

**Quyết định.** Không phải mục tiêu — **điều kiện cứng**. Cả hai giáo viên phải vượt học sinh
`TransMTL_v2` ở nhiệm vụ được gán cho mình thì mới sang Stage 2.

| teacher → nhiệm vụ | teacher | student v2 | chênh | |
|---|---|---|---|---|
| BARTpho → tóm tắt | 0,3956 | 0,3108 | +0,0848 | **đã thoả** |
| ViT5 → từ khoá | 0,3841 | 0,4331 | **−0,0490** | **chưa thoả** |

Ngưỡng phải vượt: `0,4331 + 0,0085 = 0,4416`. Khoảng cách `0,0490` = **5,8 lần ngưỡng nhiễu**.

**Người viết đã nêu quan ngại** rằng yêu cầu này khó đạt (8 cấu hình đã thử, cao nhất
0,3841). Người dùng chốt lại là bắt buộc. Ghi nhận và thực hiện.

**Hai đòn bẩy sẽ dùng, kết hợp:**

| | bằng chứng | chi phí |
|---|---|---|
| Học chéo + nhãn giả ngoài mẫu | chưa đo | ~8,7 h (đang chạy) + 11,6 h |
| Cỡ mô hình — `VietAI/vit5-large` (~866M, gấp 3,8 lần base) | đo được `+0,0415` khi PhoBERT-base → XLM-R-large | ~15 h |

Thứ tự: sinh nhãn giả trước, rồi huấn luyện ViT5-large **trên train + nhãn giả** — ăn cả hai
đòn bẩy thay vì một. Trước khi cam kết 15 h, chạy **4 epoch thăm dò** để xem quỹ đạo có
trong tầm không.

**Hệ quả vận hành nếu không đạt.** Điều kiện cứng nghĩa là: không đạt thì **dừng nhánh từ
khoá và báo cáo kết quả âm tính**, KHÔNG nới ngưỡng cho vừa. Người viết đã nêu rõ điều này
trước khi chạy để nó không trở thành cuộc thương lượng sau khi thấy số.

**Chưa xác nhận:** người dùng có thể có ý "cố hết sức, không đạt thì vẫn đi tiếp với một
giáo viên". Đó là ràng buộc khác. Nếu vậy phải sửa mục này.
