# PIPELINE — BẢN ĐỒ VÀ TRẠNG THÁI DỰ ÁN

> **CLAUDE ĐỌC FILE NÀY ĐẦU TIÊN, TRƯỚC MỌI FILE KHÁC.**
>
> File này cho biết dự án đang ở đâu và cần đọc đúng những file nào để tiếp tục.
> **Không được đọc cả thư mục `NGHIEN_CUU/`.** Chỉ đọc những file mà Bảng 3 chỉ định
> cho bước hiện tại. Cuối phiên làm việc, bắt buộc cập nhật lại Bảng 1.

---

# BẢNG 1 — TRẠNG THÁI HIỆN TẠI

*Đây là phần duy nhất thay đổi thường xuyên. Claude cập nhật cuối mỗi phiên.*

```
TÊN DỰ ÁN        : TransMTL-FKD — chưng cất đặc trưng hai giáo viên có kiểm tra chéo
NGÀY BẮT ĐẦU     : 2026-08-17
CẬP NHẬT LẦN CUỐI: 2026-08-22

BƯỚC HIỆN TẠI    : 5 — CHẠY THÍ NGHIỆM CHÍNH (cổng G1 đã xử xong)
TRẠNG THÁI BƯỚC  : BỊ CHẶN — cần người dùng duyệt hướng đi mới
ĐANG LÀM FILE    : B6 (phải viết lại), C3, thi_nghiem/

ĐANG CHỜ AI      : NGƯỜI DÙNG — 2 quyết định kiến trúc, xem ĐANG VƯỚNG

CHỜ VIỆC GÌ      : 1. TN-01 XONG 2026-08-18 -> R-L 0,2935 · Key-F1 0,1104.
                      Sàn tóm tắt rất cao, lead-3 vượt cả hai công trình trước
                      ở ROUGE-2. Xem HC-005 + BH-002.
                   2. TN-02 XONG 2026-08-20. MỐC CHÍNH THỨC:
                        ROUGE-L 0,3056 ±0,0059 | Key-F1 0,4378 ±0,0085
                        s42 0,3124/0,4297 | s43 0,3016/0,4370 | s44 0,3028/0,4467
                      KẾT QUẢ ÂM TÍNH: R-L chỉ hơn sàn 2,3%; R-2 THUA sàn 21,2%.
                   3. TN-03 CỔNG G1 XONG 2026-08-22 — KẾT QUẢ CHIA ĐÔI:
                        Nhánh tóm tắt  ĐẠT   ViT5 +0,0783 ROUGE-L
                        Nhánh từ khoá  TRƯỢT đỉnh 0,3566 so với 0,4397 (-0,0831)
                      5 cấu hình, 2 họ mô hình (PhoBERT-base 135M, XLM-R large
                      560M). Bão hoà từ epoch 4/8. 3 trong 4 nhiễu loạn của
                      HC-009 đã bị loại bằng đo đạc. Điều kiện NO-GO ghi trước
                      đã thoả -> nhánh giáo viên từ khoá LOẠI.
                      Báo cáo dùng max trên cả 8 epoch, không dùng đỉnh của
                      riêng lần chạy tiếp (LOI-005).
                   4. TN-00b/c/d XONG 2026-08-22 — TRẦN CỦA BÀI TOÁN:
                        BIOES           57,5%   <- kiến trúc hiện tại
                        Sinh + copy     71,9%   (B1 = 14,4 điểm)
                        Sinh tự do     100%     (B2 = 28,1 điểm)
                      Học sinh 0,4397 = 76,5% CỦA TRẦN, không phải 44%.
                      B2 là hỗn hợp: thẻ chuyên mục (tin nóng = 5,9% toàn bộ
                      nhãn vàng), tên riêng thiếu phần đầu, đuôi dài thật.
                      TN-00c/d KHÔNG chạm test — đây là quyết định kiến trúc.

VIỆC TIẾP THEO   : Chờ người dùng chốt. Không khởi động thí nghiệm mới.

MÔI TRƯỜNG       : ĐÃ XONG 2026-08-17. Python: conda env MTL
                   (/home/hoangtrung/miniconda3/envs/MTL/bin/python).
                   Hướng dẫn chạy: souce_code/HUONG_DAN_CHAY.md

ĐANG VƯỚNG       : CẦN NGƯỜI DÙNG QUYẾT (1) — QD-008 giả định HAI giáo viên,
                   nay chỉ còn MỘT hợp lệ (ViT5, nhánh tóm tắt). B6 phải viết
                   lại. Ba phương án đã soạn, chờ chọn. Claude KHÔNG tự duyệt.

                   CẦN NGƯỜI DÙNG QUYẾT (2) — có đổi đầu từ khoá của học sinh
                   sang SINH hay không. B1 = 14,4 điểm rơi đúng VÙNG XÁM của
                   luật ghi trước (10-20). Rào cản thật là RESCUE: nếu nhánh
                   từ khoá dùng chung bộ giải mã với tóm tắt thì khôi phục nó
                   sẽ phá nhánh tóm tắt. Xem TN-00c.

                   Ý tưởng cross-check (YT-01) có LỖI THIẾT KẾ đã thừa nhận:
                   ViT5 chấm được cụm của XLM-R, nhưng XLM-R KHÔNG chấm được
                   bản tóm tắt của ViT5. Đó là bộ lọc một chiều, không phải
                   học lẫn nhau. Tín hiệu ngược duy nhất khả dĩ (độ phủ từ
                   khoá) sẽ đẩy ViT5 về phía chép — đúng bẫy HC-005.

                   CHƯA CÀI ĐẶT nhưng không chặn:
                   - Vòng huấn luyện FKD đầy đủ chưa chạy lần nào (cache/ rỗng)
                   - --kd logit ĐÃ cài xong 2026-08-21, 7 test đạt
                   - LOI-005 (resume làm hỏng best/patience) chưa sửa thật
                   Còn treo, tới Bước 7 mới cần:
                   - E6 BibTeX chính thức · A2 §6 bộ dữ liệu công khai
                   - A4 §1 tạp chí đích
                   - E7: hai công trình so sánh có tính thẻ chuyên mục vào
                     Key-F1 của họ không? Chưa kiểm được.
```

## Bước 0 — đã xong (2026-08-17)

4 file `A_` đã được người dùng rà soát và tick ☑. Ngoại lệ quy trình: Claude soạn bản
nháp theo yêu cầu trực tiếp, người dùng sửa và tự xác nhận.

## Bước 1 — đã soạn xong, chờ duyệt (2026-08-17)

Đã đo dữ liệu thực tế (thay vì hỏi) và phát hiện 3 điều làm đổi thiết kế:
trần recall 60,3% · tóm tắt vàng p99=75 token nên `LEN_OUT=128` thừa 3,4 lần ·
chỉ 43,3% từ khoá vàng có trong tóm tắt vàng.

Đã ghi: `B1` (13 yêu cầu YC, 10 rủi ro RR) · `QD-001..004` · `QA-001..005` ·
`LL-01..05` · `HC-001..004`. `B1` **ĐÃ DUYỆT** 2026-08-17.

## Bước 2 — đã soạn xong, chờ duyệt (2026-08-17)

Đã chạy kiểm rò rỉ thật (`check_leak.py`): `article_id` sạch, nhưng có **9 bài trên 6.504
của test trùng nội dung** với train/val (0,14%) — mức nằm dưới nhiễu seed. Thời gian ba
tập chồng lấn (chia ngẫu nhiên, không theo thời gian); phân bố chủ đề khớp nhau.

Đã tra và xác nhận **Vietnews/VNDS lấy từ tuoitre.vn, vnexpress.net, nguoiduatin.vn** →
`RR-08` có bằng chứng cụ thể → không dùng checkpoint `vit5-*-vietnews-summarization`.

Đọc mã phát hiện: Key-F1 là **micro**, ROUGE-L là **macro**, và `use_stemmer` **bất nhất**
giữa `validate()` (False) và `evaluate_summaries()` (True).

Đã ghi: `B2` (5 giả thuyết + `GT-3b` kiểm chứng cơ chế) · `B3` · `B4` (8 baseline) ·
`B5` (13 lần chạy, lịch 8 tuần, 2 cổng G1/G2) · `QD-005` · `E6`.
`B2` `B3` `B4` `B5` **ĐÃ DUYỆT** 2026-08-17.

## Bước 3 — đã soạn xong, chờ duyệt (2026-08-17)

Tên phương pháp: **TransMTL-FKD — Chưng cất đặc trưng đa giáo viên có cổng đồng thuận**
(Agreement-Gated Multi-Teacher Feature Distillation).

Bốn quyết định thiết kế đã chốt: `QD-007` (PhoBERT cửa sổ trượt 2 cửa + ViT5-base gốc) ·
`QD-008` (bản đồ đồng thuận từ độ nổi bật hai giáo viên) · `QD-009` (căn chỉnh mức từ) ·
`QD-010` (gắn sau MMoE, mỗi nhánh một giáo viên).

`QD-006` thay thế `QD-001`: **hai** chỉ số chính ngang hàng (ROUGE-L và Key-F1), Combined
là đại lượng dẫn xuất, kèm luật phân xử ghi trước.

Đo thêm: 256 token đầu chỉ chứa **53,0%** từ khoá vàng so với 60,3% trong 512 → biện minh
cho cửa sổ trượt.

Đã ghi: `B6` · `QD-006` … `QD-010` · `LL-06` `LL-07` `LL-08`.
`B6` **ĐÃ DUYỆT** 2026-08-17, kèm `QD-011` (bỏ hạn 10 lần chạy, chỉ giữ mốc 3 tuần).

## Bước 4 — mã đã dựng xong, chưa chạy thí nghiệm (2026-08-17)

Mã ở `souce_code/`: `transmtl/` (học sinh, đã gỡ 122 chỗ tham chiếu OntoKG) ·
`fkd/` (6 module chưng cất) · `scripts/` (5 script) · `tests/` (9 test căn chỉnh).

Đã kiểm chứng chạy thật: 9/9 test căn chỉnh đạt · học sinh **35,83M tham số** với vocab
40k thật · lớp chiếu FKD **+0,46M lúc huấn luyện, +0 lúc suy luận** · `strip_checkpoint`
+ chặn ở `tester.py` thi hành `YC-04` · nạp dữ liệu thật và forward end-to-end đạt.

Phát hiện ở bước này: `evaluate_summaries()` là **mã chết**, đường chấm điểm test thật
(`tester.py:173`) vốn đã dùng `use_stemmer=False` → đã đính chính `B4` mục 1.2, ghi `BH-001`.

Đã ghi: `C2` (TN-00 + 11 TN đã lên lịch) · `C5` (v0.1–v0.7) · `D2/BH-001` · `QD-011`.

**Ghi chú ngoại lệ (2026-08-17).** Khung quy định Claude không tự điền file `A_`
(Bảng 6 mục 1). Người dùng đã yêu cầu tường minh nên Claude soạn **bản nháp** có đánh
dấu trạng thái từng mục (`✅` đã kiểm chứng từ code/máy · `🟡` cần xác nhận ·
`❓` chưa biết · `💡` đề xuất) và **không tick ô ☑ nào**. Bước 0 chỉ kết thúc khi
người dùng tự tick.

**Giá trị hợp lệ**

| Trường | Giá trị |
|---|---|
| `TRẠNG THÁI BƯỚC` | `CHƯA BẮT ĐẦU` · `ĐANG LÀM` · `CHỜ DUYỆT` · `XONG` · `BỊ CHẶN` |
| `ĐANG CHỜ AI` | `NGƯỜI DÙNG` · `CLAUDE` · `KHÔNG AI` |

---

# BẢNG 2 — TIẾN ĐỘ 9 BƯỚC

*Claude đánh dấu `[x]` khi một bước hoàn tất và được người dùng duyệt.*

| | Bước | Tên | Ai làm chính | Kết quả phải có | Trạng thái |
|---|---|---|---|---|---|
| [ ] | **0** | Chuẩn bị | 🟩 Người dùng | 4 file `A_` đã điền | CHƯA BẮT ĐẦU |
| [ ] | **1** | Làm rõ bài toán | 🟦 Claude hỏi → bạn duyệt | `B1` ĐÃ DUYỆT | |
| [ ] | **2** | Thiết kế nghiên cứu | 🟦 Claude soạn → bạn duyệt | `B2` `B3` `B4` `B5` ĐÃ DUYỆT | |
| [ ] | **3** | Phương pháp đề xuất | 🟦 Claude soạn → bạn duyệt | `B6` ĐÃ DUYỆT | |
| [ ] | **4** | Chạy baseline | ⬜ Claude | `C2` `C3` có số baseline | |
| [ ] | **5** | Thí nghiệm chính | ⬜ Claude | `C2` `C3` `C5` + trí nhớ `D_` | |
| [ ] | **6** | Phân tích và ablation | ⬜🟪 Claude | `C3` ablation + `E1` `E4` | |
| [ ] | **7** | Viết bài báo | 🟪 Claude tổng hợp → bạn viết | `E2` `E3` `E5` `E6` `E7` | |
| [ ] | **8** | Tổng kết | 🟨 Cả hai | `D5` đầy đủ + bàn giao | |

**Bước 6 có thể bỏ** nếu không viết bài báo.
**Bước 4 không được bỏ** — không có baseline thì mọi con số về sau đều vô nghĩa.

---

# BẢNG 3 — ĐỊNH TUYẾN ĐỌC FILE ★

**Đây là bảng quan trọng nhất của file này.**
Claude tra bước hiện tại ở Bảng 1, rồi chỉ đọc đúng những file ở cột "ĐỌC".

| Bước | ĐỌC (chỉ những file này) | GHI | Xong khi |
|---|---|---|---|
| **0** | `00_DOC_FILE_NAY_TRUOC.md` | *(không ghi gì — người dùng tự điền)* | 4 file `A_` có dấu ☑ xác nhận |
| **1** | `A1` `A2` `A3` `A4` | `B1`, `D3` (câu hỏi quan trọng) | `B1` có dấu **ĐÃ DUYỆT** |
| **2** | `A2` `A4` `B1` | `B2` `B3` `B4` `B5`, `D1` (quyết định), `E6` (tài liệu) | Cả 4 file `B` có **ĐÃ DUYỆT** |
| **3** | `B1` `B2` `B4` + `E6` | `B6`, `D1`, `E1` (lập luận cho Method) | `B6` có **ĐÃ DUYỆT** |
| **4** | `B3` `B4` `B5` | `C1` `C2` `C3`, `C4` nếu có lỗi | Baseline đã có số trong `C3` |
| **5** | `B2` `B5` `B6` + `C3` + `D1` `D2` `D4` | `C1` `C2` `C3` `C4` `C5`, `D1` `D2` `D4` `D5`, `E1` | Đã trả lời được các giả thuyết trong `B2` |
| **6** | `B2` `B5` + `C3` `C5` + `E2` | `C3` (ablation), `E1` `E4`, `D5` | Ablation xong, `E4` đã điền |
| **7** | `B1` `B2` `B6` + `C3` + `D5` + `E1` `E2` `E6` | `E2` `E3` `E4` `E5` `E7`, `E6` | `E5` có dàn ý đủ và bảng truy vết số liệu |
| **8** | `C3` `D1` `D2` `D4` `D5` | `D5`, `E5`, bàn giao | Người khác dựng lại được kết quả |

**Quy tắc đọc**

1. Không đọc file ngoài cột "ĐỌC" của bước hiện tại, trừ khi người dùng chỉ đích danh.
2. Trước khi mở một file, nói rõ vì sao: *"Đọc `B4` vì Bước 5 cần biết chỉ số chính."*
3. Không bao giờ đọc cả thư mục. Không bao giờ đọc `MAU_*` trừ khi đang tạo bản ghi mới.
4. File `D1` `D2` `D4` nên đọc trước khi giải quyết bất cứ vấn đề nào — **có thể vấn
   đề đó đã được giải quyết hoặc đã bị loại trước đây rồi.**

---

# BẢNG 4 — CHI TIẾT TỪNG BƯỚC

## Bước 0 — CHUẨN BỊ 🟩 người dùng làm

Claude **không** làm gì ở bước này ngoài việc trả lời câu hỏi nếu được hỏi.

Người dùng điền: `A1_BAI_TOAN` → `A2_DU_LIEU_HIEN_CO` → `A3_GIOI_HAN_VA_TAI_NGUYEN`
→ `A4_KY_VONG_KET_QUA`.

Chưa biết thì ghi `CHƯA BIẾT` — đó là câu trả lời hợp lệ, Claude sẽ hỏi ở Bước 1.

**Xong khi:** cả 4 file có dấu ☑ ở cuối.

---

## Bước 1 — LÀM RÕ BÀI TOÁN 🟦

**Claude làm:**
1. Đọc `A1`–`A4`.
2. Liệt kê những chỗ còn thiếu, mơ hồ, hoặc mâu thuẫn.
3. Hỏi **từng câu một**. Mỗi câu: một vấn đề, nêu vì sao cần biết, giới hạn độ dài câu
   trả lời, kèm một ví dụ.
4. Sau mỗi câu trả lời: tóm tắt tối đa 3 ý, ghi rõ đâu là điều người dùng xác nhận,
   đâu là suy đoán của Claude.
5. Soạn `B1_DAC_TA_NGHIEN_CUU.md`.
6. Câu hỏi nào quan trọng thì ghi vào `D3`.

**Không được làm:** viết code · chọn mô hình · tự điền vào file `A_`.

**Xong khi:** người dùng đánh dấu **ĐÃ DUYỆT** ở cuối `B1`.

---

## Bước 2 — THIẾT KẾ NGHIÊN CỨU 🟦

**Claude soạn 4 file:** `B2` (câu hỏi + giả thuyết) · `B3` (dữ liệu + chia tập) ·
`B4` (baseline + chỉ số) · `B5` (kế hoạch thí nghiệm).

**Yêu cầu bắt buộc**
- Mỗi giả thuyết phải **có thể bị bác bỏ**, và ghi rõ điều gì sẽ bác bỏ nó.
- Phải có **ít nhất 2 baseline**, trong đó một baseline tầm thường (đoán lớp đa số).
- Chỉ được có **một** chỉ số chính.
- Phải có kiểm tra rò rỉ dữ liệu **tự động**, không phải lời hứa cẩn thận.
- Khi có nhiều lựa chọn khoa học hợp lý: trình bày tối đa 3 phương án dạng bảng, khuyến
  nghị một, **chờ người dùng chọn**. Chọn xong ghi vào `D1`.

**Xong khi:** cả `B2` `B3` `B4` `B5` đều **ĐÃ DUYỆT**.

---

## Bước 3 — PHƯƠNG PHÁP ĐỀ XUẤT 🟦

**Claude soạn** `B6_PHUONG_PHAP_DE_XUAT.md`.

Song song, mọi lời giải thích *vì sao phương pháp này có thể hiệu quả* phải được chép
vào `E1_SO_TAY_LAP_LUAN.md` với nhãn `METHOD`. Đây chính là phần Method của bài báo về sau.

**Xong khi:** `B6` **ĐÃ DUYỆT**.

---

## Bước 4 — CHẠY BASELINE ⬜

**Chạy baseline tầm thường TRƯỚC TIÊN.** Nó chỉ tốn vài phút và cho biết chỉ số "sàn".

> Ví dụ: mô hình đoán toàn lớp đa số có thể đạt 91% accuracy trên dữ liệu lệch 91/9.
> Không chạy nó, cả nhóm sẽ tưởng 92% là kết quả tốt.

**Claude làm:** viết code baseline · chạy · ghi `C2` (một dòng mỗi thí nghiệm) ·
ghi `C3` · lỗi nào mất >30 phút thì ghi `C4`.

**Xong khi:** `C3` có số của cả hai baseline, và đã chạy đủ số seed quy định ở `B4`.

---

## Bước 5 — THÍ NGHIỆM CHÍNH ⬜🟨

Đây là bước dài nhất. Vòng lặp:

```
chọn giả thuyết từ B2
   → tạo bản ghi TN-xx từ MAU_THI_NGHIEM (ghi giả thuyết TRƯỚC khi chạy)
   → chạy
   → ghi kết quả vào C2 + C3
   → chạy KIỂM TRA TRÍ NHỚ (xem Bảng 5)
   → lặp
```

**Quy tắc**
- Mỗi thí nghiệm chỉ đổi **một** yếu tố so với đối chứng.
- Giả thuyết ghi **trước** khi chạy. Ghi sau là tự lừa mình.
- Kết quả xấu vẫn ghi. Thí nghiệm hỏng đánh dấu `HỎNG` kèm lý do, **không xoá**.
- Mỗi lần chạm test set phải ghi vào bảng cuối `C2`.
- Trước khi thử một ý tưởng: đọc `D4` — có thể nó đã bị loại rồi.

**Xong khi:** các giả thuyết trong `B2` đều đã có kết luận `ỦNG HỘ` / `BÁC BỎ` /
`CHƯA KẾT LUẬN ĐƯỢC`. Cả ba đều là kết quả hợp lệ.

---

## Bước 6 — PHÂN TÍCH VÀ ABLATION ⬜🟪

**Claude làm:** chạy ablation theo `B5` · phân tích lỗi · điền `E4` · chép mọi lập
luận đáng giá vào `E1`.

**Quy tắc quan trọng nhất:** khi bỏ một thành phần, phải **khớp lại số tham số**, nếu
không thì phần chênh lệch bị gán nhầm cho ý tưởng thay vì cho kích thước mô hình.
Người phản biện kiểm tra mục này đầu tiên.

**Xong khi:** `C3` có bảng ablation, `E4` đã điền, mỗi ablation gắn với một đóng góp ở `E2`.

---

## Bước 7 — VIẾT BÀI BÁO 🟪

**Nguyên tắc: bài báo được LẮP GHÉP từ những gì đã ghi, không phải nghĩ ra lúc viết.**

| Mục bài báo | Lấy từ |
|---|---|
| Introduction | `B1` `B2` + `E1` nhãn `INTRO` |
| Related Work | `E6` |
| Method | `B6` + `E1` nhãn `METHOD` |
| Experimental Setup | `B3` `B4` |
| Results | `C3` → `E3` |
| Ablation | `C3` + `E1` nhãn `ABLATION` |
| Discussion | `E4` + `E1` nhãn `DISCUSSION` |
| Limitations | `D5` |
| Future Work | `D4` các mục `TẠM GÁC` |

Nếu một mục **không lắp ghép được**, đó là lỗ hổng trong nghiên cứu chứ không phải
trong cách viết. Claude phải báo rõ điều đó thay vì viết bù bằng văn.

**Xong khi:** `E5` có dàn ý đủ và **bảng truy vết mọi con số về `TN-xx`**.

---

## Bước 8 — TỔNG KẾT 🟨

**Claude làm:** hoàn thiện `D5` · rà `D4` để không còn ý tưởng ở trạng thái
`ĐANG ĐỀ XUẤT` · viết hướng dẫn tái lập · kiểm tra người khác có dựng lại được kết quả không.

**Xong khi:** một người chưa từng tham gia có thể đọc repo và tái lập kết quả chính.

---

# BẢNG 5 — KIỂM TRA TRÍ NHỚ 🟨

**Chạy sau mỗi task, mỗi thí nghiệm, mỗi lần sửa lỗi, và cuối mỗi phiên làm việc.**

Trả lời **cả 9 câu**, kể cả khi câu trả lời là "không". Bỏ qua bảng này là lỗi quy trình.

| # | Câu hỏi | Nếu CÓ thì ghi vào |
|---|---|---|
| 1 | Có quyết định nào ràng buộc công việc về sau không? | `D1_QUYET_DINH.md` |
| 2 | Có lỗi nào mất hơn 30 phút để tìm không? | `C4_NHAT_KY_LOI.md` |
| 3 | Có điều gì lần sau sẽ làm khác không? | `D2_BAI_HOC.md` |
| 4 | Có thí nghiệm nào vừa chạy không? | `C2` + `C3` |
| 5 | Có cải tiến hoặc thay đổi mô hình không? | `C5_LICH_SU_CAI_TIEN_MO_HINH.md` |
| 6 | Có câu hỏi nào sẽ được hỏi lại không? | `D3_HOI_DAP_QUAN_TRONG.md` |
| 7 | Có ý tưởng mới, hoặc hướng nào vừa bị loại không? | `D4_Y_TUONG_VA_HUONG_DA_LOAI.md` |
| 8 | **Có lập luận nào đáng đưa vào bài báo không?** | `E1_SO_TAY_LAP_LUAN.md` |
| 9 | Có phát hiện ranh giới nào không gỡ được không? | `D5_HAN_CHE_DA_BIET.md` |

**Cách báo cáo** *(bắt buộc, ngắn gọn)*

```
KIỂM TRA TRÍ NHỚ
1 quyết định  CÓ  -> QD-004 chọn macro-F1 làm chỉ số chính
2 lỗi         không
3 bài học     CÓ  -> BH-002 phải assert train/test không giao nhau
4 thí nghiệm  CÓ  -> TN-007 xong
5 mô hình     không
6 hỏi đáp     không
7 ý tưởng     CÓ  -> YT-003 TẠM GÁC, chờ có nhãn confidence
8 lập luận    CÓ  -> LL-005 vì sao accuracy đánh lừa ở dữ liệu lệch
9 hạn chế     không
```

Câu 8 là câu hay bị bỏ qua nhất và cũng là câu có giá trị lâu dài nhất.

---

# BẢNG 6 — QUY TẮC CHO CLAUDE

## Ba điều tuyệt đối không được làm

1. **Không tự điền file `A_`.** Đó là phần của người dùng. Thiếu thì hỏi.
2. **Không tự đánh dấu ĐÃ DUYỆT cho file `B_`.** Chỉ người dùng duyệt được.
3. **Không xoá bất cứ thứ gì trong `D_` hay `C2`.** Thí nghiệm hỏng và ý tưởng bị loại
   là những bản ghi có giá trị nhất — chúng ngăn dự án đi lại ngõ cụt cũ.

## Quy tắc trung thực

- Phân biệt rõ: **ĐÃ XÁC NHẬN** / **GIẢ ĐỊNH** / **ĐỀ XUẤT** / **CHƯA BIẾT**.
- Không bao giờ biến một giả định thành yêu cầu chính thức.
- Không bịa: tài liệu, số liệu, kết quả, tên dataset, câu trích dẫn.
- Không báo là lệnh đã chạy thành công nếu chưa thực sự chạy.
- Mọi con số trong `E_` phải truy về được một `TN-xx` trong `C2`.
- Không gọi kết quả là tốt nếu chưa so với baseline.
- Chênh lệch nhỏ hơn độ nhiễu giữa các seed thì không phải cải thiện.
- Kết quả âm tính vẫn phải ghi, ghi rõ ràng như kết quả dương tính.

## Quy tắc tiết kiệm ngữ cảnh

- Chỉ đọc file mà Bảng 3 chỉ định cho bước hiện tại.
- Nói rõ vì sao mở mỗi file.
- Không đọc lại file đã đọc trong cùng phiên.
- Không đọc cả thư mục.

## Kết thúc mỗi phiên làm việc

1. Chạy **Bảng 5** và báo cáo đủ 9 câu.
2. **Cập nhật Bảng 1** của file này.
3. Kết thúc bằng một trạng thái: `SẴN_SÀNG_REVIEW` · `BỊ_CHẶN` · `HOÀN_THÀNH`.

Nếu Claude quên bước 2, người dùng chỉ cần gõ: **"Cập nhật Pipeline_template.md"**.

---

# BẢNG 7 — DÙNG CHO DỰ ÁN MỚI

Bộ khung này dùng lại được cho nhiều dự án. Với mỗi dự án mới:

```
1. Copy  Pipeline_template.md  +  NGHIEN_CUU/  +  CLAUDE.md   vào thư mục dự án
2. Xoá trắng Bảng 1 (điền lại tên dự án, ngày, bước 0)
3. Bỏ hết dấu [x] ở Bảng 2
4. Điền 4 file A_
5. Mở Claude Code, gõ:  Đọc Pipeline_template.md và bắt đầu
```

Không cần sửa gì khác. Bảng 3 đến Bảng 6 giống nhau ở mọi dự án — đó là phần "khung",
còn phần "nội dung" nằm trong `NGHIEN_CUU/`.

---

# CÂU LỆNH NGƯỜI DÙNG CẦN NHỚ

Chỉ có bốn câu:

| Muốn gì | Gõ |
|---|---|
| Bắt đầu, hoặc quay lại sau nhiều ngày | `Đọc Pipeline_template.md và tiếp tục` |
| Biết đang ở đâu | `Đọc Bảng 1 trong Pipeline_template.md và tóm tắt` |
| Ghi lại những gì vừa xảy ra | `Chạy Kiểm tra trí nhớ` |
| Cập nhật trạng thái | `Cập nhật Pipeline_template.md` |
