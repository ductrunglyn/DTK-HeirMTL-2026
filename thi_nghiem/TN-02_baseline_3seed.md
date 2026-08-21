# TN-02 — BL-1 TransMTL baseline ×3 seed (mốc chính thức của dự án)

## Thông tin chạy
| Mục | Giá trị |
|---|---|
| Ngày | 2026-08-19 (bắt đầu) |
| Người chạy | Claude, theo yêu cầu trực tiếp của người dùng |
| Commit | `8f66fbb` (HEAD của repo `hdtrungoi`; `TransMTL_FKD/` hiện **chưa được theo dõi bởi git** — xem "Hạn chế") |
| Dữ liệu + phiên bản | `TransMTL_OntoKG/data_split/{train,val,test}.csv`, cố định từ TN-00 |
| Cách chia tập | Chia sẵn theo `article_id`, đã kiểm rò rỉ ở TN-00 (0,14% trùng nội dung) |
| Seed | 42, 43, 44 |
| Phần cứng | RTX 5090 32 GB (dùng chung), conda `MTL` |
| Thời gian chạy | 2026-08-19 20:09 → 2026-08-20 21:16 (24,9 giờ cho cả 3 seed, gồm cả test) |

## Lệnh chạy
```bash
for S in 42 43 44; do
  python main.py --mode train --tag base_s$S --seed $S
  python main.py --mode test  --tag base_s$S --dump-preds results/preds_base_s$S.pkl
done
```

## Giả thuyết kiểm chứng  ← điền TRƯỚC khi chạy

TN-02 **không kiểm chứng một `GT-xx` nào**. Đây là thí nghiệm thiết lập mốc: nó tạo ra
hai thứ mà mọi `TN` về sau đều phụ thuộc.

**Dự đoán ghi trước (để sau này biết mình đã đoán đúng hay sai):**

1. **Mốc.** Với `LEN_OUT=96` thay cho 128 (`QD-003`), Key-F1 sẽ nằm trong khoảng
   **0,42–0,45** và ROUGE-L trong khoảng **0,30–0,32**, tức xấp xỉ số công bố
   (0,4331 / 0,3108). Lý do: `QD-003` đo được p99 = 75 token nên việc cắt từ 128 xuống
   96 gần như không chạm vào tóm tắt vàng nào.
2. **Ngưỡng nhiễu.** Độ lệch chuẩn Combined giữa 3 seed sẽ **nhỏ hơn 0,01**.

**Điều gì sẽ bác bỏ dự đoán 1:** Key-F1 hoặc ROUGE-L lệch quá ±0,02 so với số công bố.
Nếu xảy ra thì `LEN_OUT` không phải yếu tố trung tính như `QD-003` giả định, hoặc việc
gỡ 122 chỗ tham chiếu OntoKG đã làm hỏng thứ gì đó — phải truy trước khi chạy tiếp.

**Điều gì sẽ bác bỏ dự đoán 2:** độ lệch chuẩn ≥ 0,01. Nếu xảy ra thì ngưỡng "cải thiện
5% tương đối" của `QD-002` nằm lọt trong nhiễu, và toàn bộ kế hoạch so sánh phải thiết
kế lại (tăng số seed, hoặc đổi sang chỉ dùng paired bootstrap).

> Lưu ý về hướng: dự đoán 2 **không phải** dự đoán ta mong đúng. Ngưỡng nhiễu là số đo,
> không phải mục tiêu. Ghi trước để tránh việc nhìn thấy độ lệch lớn rồi tự thuyết phục
> rằng "thế cũng bình thường".

## Đối chứng
So với: TN-01 (sàn tầm thường). Số công bố của TransMTL/OntoKG chỉ là **tham chiếu ngoài**,
không phải đối chứng — chúng đo ở `LEN_OUT=128` và không truy về `TN-xx` nào trong dự án này.

## Chỉ thay đổi đúng một yếu tố
- **Thay đổi:** seed (42 → 43 → 44). Ngoài ra không đổi gì giữa ba lần chạy.
- **Giữ nguyên:** `LEN_IN=512`, `LEN_OUT=96`, vocab BPE 40k đã cố định, kiến trúc học sinh
  4 tầng + MMoE + pointer-generator + CRF, `BATCH_SIZE=24`, lịch LR, **không** chưng cất
  (`--kd none`), **không** OntoKG.

## Kết quả
| Chỉ số | TN-01 (sàn) | seed 42 | seed 43 | seed 44 | Trung bình | Độ lệch (n−1) |
|---|---|---|---|---|---|---|
| ROUGE-1 | 0,4642 | 0,5068 | 0,4992 | 0,5056 | 0,5039 | 0,0041 |
| ROUGE-2 | **0,2177** | 0,1868 | 0,1618 | 0,1661 | 0,1716 | **0,0134** |
| ROUGE-L | 0,2988 | 0,3124 | 0,3016 | 0,3028 | **0,3056** | 0,0059 |
| Key-P | — | 0,6112 | 0,6029 | 0,6110 | 0,6084 | 0,0047 |
| Key-R | — | 0,3313 | 0,3427 | 0,3520 | 0,3420 | 0,0104 |
| Key-F1 | 0,1104 | 0,4297 | 0,4370 | 0,4467 | **0,4378** | 0,0085 |
| Combined | 0,2046 | 0,3710 | 0,3693 | 0,3748 | 0,3717 | **0,0028** |
| *(lần `RESCUE`)* | — | *2* | *12* | *5* | — | — |

Thời gian: seed 42 10,03 giờ · seed 43 8,53 giờ · seed 44 6,36 giờ. Cả ba chạy đủ
100/100 epoch, không seed nào early-stop, cả sáu lần chạy (train+test) đều `rc=0`.
Tổng 20/08 21:16 xong. `best val_score`: 1,4538 · 1,3963 · 1,4330.

**Seed 42 — đã xong 2026-08-20 06:18.** Chạy đủ 100/100 epoch, không early-stop.
Tổng 36.117 giây = **10,03 giờ**, trung bình 361,2 giây/epoch. `best val_score = 1,4538`.
GPU đỉnh ~9,6 GiB. Kết quả thô: `souce_code/checkpoints/base_s42_test_results.txt`.

### Đối chiếu với dự đoán ghi trước

| | Dự đoán (ghi trước khi chạy) | Seed 42 đo được | |
|---|---|---|---|
| Key-F1 | 0,42–0,45 | **0,4297** | ✅ trong khoảng |
| ROUGE-L | 0,30–0,32 | **0,3124** | ✅ trong khoảng |
| Lệch so với số công bố | phải trong ±0,02 | R-1 +0,0003 · R-2 +0,0023 · R-L +0,0016 · Key-F1 −0,0034 | ✅ lệch lớn nhất 0,0034 |

**Dự đoán 1 được ỦNG HỘ, và mạnh hơn mức cần thiết.** Bốn chỉ số đều tái lập số công bố
trong phạm vi 0,0034 — nhỏ hơn ngưỡng ±0,02 tự đặt gần sáu lần. Hai hệ quả:

1. `QD-003` (`LEN_OUT` 128 → 96) đúng là trung tính. Việc cắt 32 token không chạm vào
   tóm tắt vàng nào có ý nghĩa, đúng như phép đo p99 = 75 token ở TN-00 dự báo.
2. Việc gỡ **122 chỗ tham chiếu OntoKG** khỏi `transmtl/` không làm hỏng gì. Đây là bằng
   chứng mạnh hơn mọi bài test đơn vị: mô hình đã gỡ tái lập được đúng số của bản gốc.

### Dự đoán 2 — ngưỡng nhiễu

**Độ lệch chuẩn Combined giữa 3 seed = 0,0028.** Dự đoán ghi trước là "< 0,01" → **ỦNG HỘ**.

Hệ quả cho `B4` mục 1.4 (đang để `CHƯA BIẾT`):

> **Ngưỡng nhiễu = 0,0028 trên Combined.** Chênh lệch nhỏ hơn con số này không được gọi
> là cải thiện.

Ngưỡng "5% tương đối" của `QD-002` quy ra 0,0186 trên Combined — **gấp 6,6 lần nhiễu**,
nên `QD-002` vẫn dùng được, không phải thiết kế lại như tình huống xấu đã lường trước.

**Cảnh báo khi dùng con số này.** Ước lượng độ lệch từ n = 3 rất nhiễu; 0,0028 là ước
lượng thô, không phải hằng số. Ngoài ra huấn luyện **không tái lập từng bit** dù cố định
seed (đo được 2026-08-19: cùng seed 42, ROUGE1 epoch 1 ra 0,1520 rồi 0,1523), nên 0,0028
gộp cả nhiễu seed lẫn nhiễu phần cứng — nó là **chặn trên**, không phải ảnh hưởng thuần
của seed.

**Cả hai chỉ số chính đều nhiễu hơn Combined:** ROUGE-L 0,0059 và Key-F1 0,0085. Vì
`QD-006` đã bỏ Combined khỏi vai trò chỉ số quyết định, ngưỡng thực tế phải dùng khi so
sánh là **0,0059 cho ROUGE-L** và **0,0085 cho Key-F1**. Combined nhỏ hơn cả hai chỉ vì
hai sai số triệt tiêu nhau — dùng riêng 0,0028 để phán xét ROUGE-L sẽ là sai lầm.

**ROUGE-2 là chỉ số bất ổn nhất** (độ lệch 0,0134, biên độ 0,0250 — lớn hơn cả khoảng
cách giữa hai công trình trước). Không được dùng ROUGE-2 để phân xử bất cứ điều gì.

## Kết luận về giả thuyết
- [x] **ỦNG HỘ** — cả hai dự đoán ghi trước đều đúng
- [ ] BÁC BỎ
- [ ] CHƯA KẾT LUẬN ĐƯỢC

Mốc chính thức của dự án: **ROUGE-L 0,3056 · Key-F1 0,4378** (trung bình 3 seed).

## Quan sát ngoài dự kiến

### 1. Seed 42 là seed may — báo cáo nó một mình là lạc quan hoá

Khi seed 42 xong, tôi ghi rằng nó "tái lập số công bố trong 0,0034 ở cả bốn chỉ số". Đúng
với seed 42, nhưng nó là seed **tốt nhất** trong ba. Trung bình 3 seed lệch nhiều hơn:
R-1 −0,0026 · R-2 −0,0129 · R-L −0,0052 · Key-F1 +0,0047. Vẫn nằm trong ±0,02 nên kết
luận không đổi, nhưng con số 0,0034 không phải con số đại diện.

**Bài học:** không tuyên bố "tái lập được" từ một seed. Ghi thành `BH-003`.

### 2. `RESCUE` kích hoạt rất khác nhau giữa các seed: 2 / 12 / 5 lần

Cùng cấu hình, chỉ khác seed. Seed 43 sập nhánh CRF 12 lần, có lúc Key-F1 rơi xuống
0,0102. Đây là tính chất của `TransMTL` **gốc**, không phải của phần chưng cất. Ghi
thành `HC-006`.

Điều đáng chú ý: **số lần sập không làm hỏng Key-F1 cuối cùng.** Seed 43 sập 12 lần vẫn
kết thúc ở 0,4370, cao hơn seed 42 (2 lần sập, 0,4297). Cơ chế `RESCUE` làm đúng việc.

### 3. Nghi vấn: sập nhiều thì tóm tắt kém đi — nhưng n = 3, chưa kết luận được

| seed | lần `RESCUE` | ROUGE-L | ROUGE-2 |
|---|---|---|---|
| 42 | 2 | 0,3124 | 0,1868 |
| 44 | 5 | 0,3028 | 0,1661 |
| 43 | 12 | 0,3016 | 0,1618 |

Thứ hạng khớp hoàn hảo trên cả hai chỉ số tóm tắt. Cơ chế có thể có: `RESCUE` chỉ khôi
phục **tham số nhánh key** và chỉ xoá trạng thái AdamW của riêng nhánh key (đã đọc mã:
`train.py` khoảng dòng 606–612), nên nó không đụng trực tiếp vào nhánh tóm tắt — nhưng
seed nào nhánh key vật vã nhiều thì bộ mã hoá dùng chung cũng bị gradient key kéo nhiều
hơn, và tóm tắt chịu thiệt.

**Ba điểm dữ liệu thì tương quan hạng hoàn hảo xảy ra ngẫu nhiên với xác suất 1/6.**
Không kết luận gì. Ghi lại để kiểm khi TN-08 có thêm seed.

## Hạn chế của thí nghiệm này
- `TransMTL_FKD/` **chưa được đưa vào git**, nên trường "Commit" không định danh được
  đúng phiên bản mã đã chạy. Phải commit trước khi kết quả này vào bài báo.
- Ba seed là số tối thiểu để có độ lệch chuẩn; ước lượng độ lệch từ n=3 bản thân nó rất
  nhiễu. Con số thu được là ước lượng thô của ngưỡng nhiễu, không phải giá trị chính xác.
- Mỗi seed chạm `test.csv` một lần → ghi vào bảng cuối `C2`.

## Xử lý
- [x] **GIỮ** — dùng làm mốc chính thức
- [ ] LOẠI    - [ ] CHẠY LẠI    - [ ] CẦN THÊM BẰNG CHỨNG

## Dẫn tới
- Quyết định: `QD-012` — ngưỡng nhiễu cho `B4` mục 1.4 (R-L 0,0059 · Key-F1 0,0085 ·
  Combined 0,0028); `B4` mục 1.4 đã điền
- Hạn chế: `HC-006` (nhánh CRF bất ổn giữa seed); củng cố `HC-005` (sàn tóm tắt cao)
- Bài học: `BH-003` (không tuyên bố tái lập từ một seed)
- Đầu vào bắt buộc cho: cổng **G1** ở TN-03 (`YC-12`) — giáo viên phải vượt
  **Key-F1 0,4378** và **ROUGE-L 0,3056**
- Bảng/hình: KB-1 (Bảng 1), KB-6 (Bảng 6)
- Kết quả đã đưa vào `C3`
