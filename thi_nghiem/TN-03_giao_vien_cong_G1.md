# TN-03 — BL-7 fine-tune hai giáo viên · **CỔNG G1 (`YC-12`)**

## Thông tin chạy
| Mục | Giá trị |
|---|---|
| Ngày | 2026-08-21 (bắt đầu) |
| Người chạy | Claude, theo yêu cầu người dùng |
| Commit | `8f66fbb` (HEAD repo `hdtrungoi`; `TransMTL_FKD/` chưa vào git) |
| Dữ liệu | `train.csv` để huấn luyện, **`val.csv` để phán xử** (`QD-014`) |
| Seed | 42 |
| Phần cứng | RTX 5090 32 GB (dùng chung), conda `MTL` |
| Thời gian chạy | 2026-08-21 11:43 → 15:10 (~3,5 giờ, gồm 3 lần chạy giáo viên từ khoá + 1 ViT5 + 2 lần chấm toàn tập) |

## Lệnh chạy
```bash
python scripts/train_teacher_key.py --epochs 3 --student-f1 <Key-F1 val của học sinh>
python scripts/train_teacher_sum.py --epochs 2 --student-rl <ROUGE-L val của học sinh>
```

## Giả thuyết kiểm chứng  ← điền TRƯỚC khi chạy

Đây là **cổng GO/NO-GO**, không phải thí nghiệm cải tiến. `YC-12` phát biểu điều kiện cần
của toàn bộ ý tưởng: **không thể chưng cất từ một giáo viên yếu hơn học sinh.**

**GT (cổng G1):** *Nếu* PhoBERT fine-tune cho gán nhãn BIOES và ViT5-base fine-tune cho
tóm tắt thực sự nắm được tín hiệu mà học sinh 35,83M tham số không nắm được, *thì* trên
**cùng tập `val`**, giáo viên từ khoá phải đạt Key-F1 **cao hơn** học sinh và giáo viên
tóm tắt phải đạt ROUGE-L **cao hơn** học sinh, *bởi vì* chúng mang theo tri thức tiền
huấn luyện trên corpus tiếng Việt lớn hơn nhiều lần dữ liệu của dự án.

**Điều gì sẽ bác bỏ giả thuyết này:**

- Giáo viên từ khoá **không** vượt Key-F1 của học sinh trên `val` → không có gì để chưng
  cất cho nhánh từ khoá.
- Giáo viên tóm tắt **không** vượt ROUGE-L của học sinh trên `val` → tương tự cho nhánh
  tóm tắt.
- **Cả hai đều trượt → `YC-12` bắt DỪNG HƯỚNG.** Đây là kết quả hợp lệ và phải được báo
  cáo, không phải thất bại cần giấu.
- **Một trượt một qua** → chưa dừng, nhưng phải thu hẹp phạm vi: chỉ chưng cất nhánh nào
  có giáo viên mạnh hơn, và `B6` phải sửa theo. Bản đồ đồng thuận (`QD-008`) mất ý nghĩa
  nếu chỉ còn một giáo viên hợp lệ — khi đó `GT-3`, `GT-3b` và cả đóng góp chính của đề
  tài phải viết lại.

**Ngưỡng phán xử — chốt TRƯỚC khi chạy giáo viên, 2026-08-21 11:37.**

Đo 3 checkpoint baseline trên `val` (`main.py --mode test --split val`, không chạm test):

| seed | ROUGE-L (val) | Key-F1 (val) |
|---|---|---|
| 42 | 0,3124 | 0,4403 |
| 43 | 0,3032 | 0,4357 |
| 44 | 0,3022 | 0,4432 |
| **trung bình** | **0,3059** | **0,4397** |
| *cao nhất* | *0,3124* | *0,4432* |

**Ngưỡng chính thức của cổng: trung bình 3 seed — Key-F1 0,4397 và ROUGE-L 0,3059.**
Chọn trung bình vì mốc chính thức của TN-02 cũng là trung bình 3 seed; lấy một seed lẻ
làm ngưỡng là dạng chọn số có lợi.

**Kiểm chứng phụ (chặt hơn):** báo cáo thêm việc giáo viên có vượt seed **cao nhất**
(0,4432 / 0,3124) hay không. Nếu giáo viên vượt trung bình nhưng không vượt seed cao nhất,
ghi rõ là **QUA SÁT NGƯỠNG** và phải cân nhắc chạy thêm seed trước khi đầu tư vào TN-03b.

*Ghi chú:* số `val` và số `test` của học sinh gần như trùng nhau (lệch +0,0003 ở ROUGE-L,
+0,0019 ở Key-F1), nên việc đổi sang phán xử trên `val` không làm cổng dễ hay khó đi.

> Ghi trước để khỏi tự nới ngưỡng khi thấy kết quả: cổng này **không có mức "gần đạt"**.
> Vượt là vượt, không vượt là trượt. Nếu giáo viên chỉ ngang học sinh, coi như **trượt** —
> vì chưng cất từ một giáo viên ngang tài thì phần thêm được không đáng công.

## Đối chứng
So với: TN-02 (BL-1), đo lại trên `val` bằng cùng đường chấm điểm.

## Chỉ thay đổi đúng một yếu tố
- **Thay đổi:** mô hình (PhoBERT-base / ViT5-base thay cho học sinh 35,83M).
- **Giữ nguyên:** dữ liệu train/val, đường chấm điểm (Key-F1 micro, ROUGE macro,
  `use_stemmer=False`), cách tách từ khoá BIOES.
- **Lưu ý không so được trực tiếp:** giáo viên có số tham số lớn hơn nhiều và được tiền
  huấn luyện. Đó **là** điểm của phép thử — ta cần biết trần trên, không phải một so sánh
  công bằng về tham số.

## Kết quả — 2026-08-21

Tất cả đo trên **`val` toàn tập 6.504 bài**, cùng đường chấm điểm với học sinh.

| | Học sinh (val) | Giáo viên (val) | Chênh | Kết luận cổng |
|---|---|---|---|---|
| ROUGE-L (ViT5) | 0,3059 | **0,3842** | **+0,0783** | ✅ **QUA** |
| Key-F1 (PhoBERT) | 0,4397 | **0,3047** | **−0,1350** | ❌ **TRƯỢT** |

Giáo viên tóm tắt vượt cả seed cao nhất của học sinh (0,3124), nên **không phải qua sát
ngưỡng** — qua rõ ràng.

### Giáo viên từ khoá: ba cấu hình, ba lần đáp xuống cùng một chỗ

| Lần chạy | Cấu hình | Đỉnh Key-F1 | P | R |
|---|---|---|---|---|
| v1 | cắt cứng 254 subword, không trọng số, 3 epoch | 0,2926 | 0,5389 | 0,2008 |
| v2 | **cửa sổ trượt** (`QD-007`), không trọng số, 5 epoch | 0,3015 | 0,5334 | 0,2102 |
| v3 | cửa sổ trượt + **trọng số lớp 10**, 5 epoch | 0,3047 | 0,2794 | 0,3350 |
| v4 | cửa sổ trượt + **CRF** (đúng lớp của học sinh), 5 epoch | **0,3151** | 0,5257 | 0,2249 |
| — | *học sinh để đối chiếu* | *0,4397* | *0,6251* | *0,3398* |

Quỹ đạo v4 theo epoch: `0,2705 → 0,2875 → 0,3151 → 0,3109 → 0,3097`. Đỉnh ở epoch 3 rồi
tụt — **bão hoà, không phải thiếu epoch.** Cùng dạng với v2 (đỉnh epoch 4) và v3 (đỉnh
epoch 3). Bốn cấu hình, bốn lần đáp xuống vùng 0,29–0,32.

**CRF là yếu tố duy nhất có đóng góp đo được** (+0,0136 so với đỉnh v2), nhưng chỉ lấp
được 11% khoảng cách 0,1246 tới ngưỡng.

### Ba nghi can, ba lần kiểm

| Nghi can | Kiểm thế nào | Kết luận |
|---|---|---|
| Cắt cứng 254 subword (`LOI-003`) | chạy lại với cửa sổ trượt | **Không phải.** v2 epoch 2 = 0,2883 so với v1 = 0,2854, nằm trong nhiễu. Trần recall có tăng 0,539 → 0,595 nhưng recall thực mới 0,21 nên trần chưa hề là ràng buộc |
| Mất cân bằng lớp 99:1 (`LOI-004`) | chạy với trọng số lớp 10 | **Có tác dụng thật nhưng không đủ.** Recall 0,2102 → 0,3350 (gần bằng học sinh), nhưng precision sụp 0,53 → 0,28. F1 chỉ nhích 0,3015 → 0,3047 |
| Hai hàm chuyển nhãn khác nhau | chấm lại **cùng checkpoint** bằng cả hai hàm | **Không phải.** Nhãn I/E lệch chuẩn chỉ 9,7%; chấm bằng hàm khoan dung của học sinh cho F1 **thấp hơn** 0,0077 |
| Thiếu CRF (`HC-009`) | chạy v4 với **đúng lớp `torchcrf.CRF`** học sinh dùng | **Có ảnh hưởng thật nhưng nhỏ.** 0,3015 → 0,3151, lấp được 11% khoảng cách. Không đảo được phán quyết |
| Ít epoch (`HC-009`) | đối chiếu quỹ đạo 5 epoch của cả 3 cấu hình | **Không phải.** Cả ba bão hoà từ epoch 3–4 rồi dao động. Học sinh leo tới epoch 91–95 vì học từ số không; giáo viên tiền huấn luyện hội tụ sớm là đúng bản chất |

**Sau bốn lần kiểm, kết luận thu hẹp lại còn một khả năng:** PhoBERT-base không đủ mạnh
cho nhiệm vụ này trên bộ dữ liệu này. Đó là căn cứ để `QD-015` (XLM-R large) được chạy —
chạy vì đã loại hết các giải thích khác, không phải chạy vì hết cách.

## Kết luận về giả thuyết
- [ ] ỦNG HỘ — cả hai giáo viên vượt → đi tiếp TN-03b
- [ ] BÁC BỎ — cả hai trượt → **DỪNG HƯỚNG** theo `YC-12`
- [x] **CHƯA KẾT LUẬN ĐƯỢC — một qua một trượt → thu hẹp phạm vi, sửa `B6`**

Đây đúng là nhánh đã ghi trước trong mục "Điều gì sẽ bác bỏ giả thuyết này", không phải
cách diễn giải nghĩ ra sau khi thấy số.

## Kết luận về giả thuyết
- [ ] ỦNG HỘ — cả hai giáo viên vượt → đi tiếp TN-03b
- [ ] BÁC BỎ — cả hai trượt → **DỪNG HƯỚNG** theo `YC-12`
- [ ] CHƯA KẾT LUẬN ĐƯỢC — một qua một trượt → thu hẹp phạm vi, sửa `B6`

## Quan sát ngoài dự kiến

### 1. Giáo viên tóm tắt thắng ROUGE phần lớn nhờ CHÉP nhiều hơn

| | nov-1g | nov-2g | nov-3g | ROUGE-L |
|---|---|---|---|---|
| BL-0 lead-3 (chép nguyên văn) | 0,0000 | 0,0000 | 0,0000 | 0,2988 |
| Học sinh BL-1 | 0,3111 | **0,7297** | 0,8797 | 0,3059 |
| Giáo viên ViT5 | 0,0801 | **0,2711** | 0,4202 | 0,3842 |

Tỷ lệ 2-gram mới của giáo viên chỉ bằng **37%** của học sinh. Trên trục chép-hay-diễn-đạt,
nó nằm **gần lead-3 hơn là gần học sinh**. Ghi thành `HC-008`.

Chỉ số này mới được thêm cùng ngày (`QD-013`) và đã bắt được một rủi ro mà ROUGE giấu kín.

### 2. Phép so này KHÔNG phải "PLM mạnh hơn hay mô hình nhỏ mạnh hơn"

Đây là điểm quan trọng nhất rút ra được, và nó làm suy yếu chính kết luận TRƯỢT ở trên:

| | Học sinh | Giáo viên từ khoá |
|---|---|---|
| Kiến trúc đầu ra | Transformer + **CRF** | Lớp tuyến tính + argmax |
| Cơ chế chống sập | **`RESCUE`** (kích hoạt 2–12 lần/lần chạy, `HC-006`) | không có |
| Số epoch | 100 | 5 |
| Tiền huấn luyện | không | có |

Ta đang thay đổi **bốn** yếu tố cùng lúc rồi gán toàn bộ chênh lệch cho yếu tố "tiền huấn
luyện". `HC-006` cho thấy `RESCUE` phải cứu học sinh **2–12 lần mỗi lần chạy** — tức không
có nó thì chính học sinh cũng sập về đoán "O". Giáo viên không có gì tương đương.

Vậy kết luận đúng của TN-03 phần từ khoá là: **PhoBERT-base + đầu phân loại token chuẩn,
fine-tune 5 epoch, không vượt được TransMTL đã tinh chỉnh kỹ cho đúng nhiệm vụ này.** Đó
**không** đồng nghĩa với "không tồn tại giáo viên từ khoá nào mạnh hơn học sinh".

## Hạn chế của thí nghiệm này
- Một seed. Cổng G1 là phép thử thô về khả năng, không cần độ chính xác 3 seed — nhưng
  nếu kết quả sát ngưỡng thì con số một seed không đủ để phán xử.
- Giáo viên tóm tắt chỉ chạy 2 epoch, giáo viên từ khoá 3 epoch (ngân sách `B5`). Nếu
  trượt sát ngưỡng, phải cân nhắc đó là trần thật hay chỉ là chưa huấn luyện đủ.
- **ĐÃ KIỂM 2026-08-21, và kết quả khác dự đoán ban đầu.** Bộ tách từ không phải "không
  nạp được" — `get_segmenter()` là **mã chết, chưa từng được gọi** (`LOI-002`). Truy tiếp
  thì thấy đó là đánh đổi thiết kế có chủ ý chứ không phải sơ suất: `QD-009` đòi lưới từ
  chung lấy từ văn bản thô, tách từ riêng cho PhoBERT sẽ phá cơ chế căn chỉnh.
  **Quyết định: chạy cổng G1 KHÔNG tách từ**, nhất quán giữa lúc huấn luyện giáo viên và
  lúc trích đặc trưng. Giáo viên vì thế yếu hơn tiềm năng (`HC-007`).
  **Ràng buộc ghi trước:** nếu cổng trượt **sát ngưỡng**, KHÔNG được tuyên bố NO-GO trước
  khi thử phương án tách từ + ánh xạ ngược về từ thô. Chỉ được tuyên bố NO-GO khi giáo
  viên thua rõ rệt, vì khi đó tách từ cũng không cứu nổi.

## Xử lý
- [ ] GIỮ    - [ ] LOẠI    - [ ] CHẠY LẠI    - [x] **CẦN THÊM BẰNG CHỨNG**

Cần thêm bằng chứng vì lý do ở "Quan sát ngoài dự kiến" mục 2: phép so hiện tại lẫn lộn
bốn yếu tố. Phép thử tách bạch rẻ nhất là **PhoBERT + CRF** — giữ nguyên tiền huấn luyện,
bỏ đi sự khác biệt về kiến trúc đầu ra. Chưa chạy: người viết đã tự ràng buộc không sửa
cấu hình giáo viên thêm lần nào nữa (`LOI-004`), nên việc này phải do người dùng quyết.

## Dẫn tới
- Nếu qua: TN-03b (trích + cache đặc trưng) → TN-04…TN-08
- Nếu trượt: `D4` (hướng đã loại) + `D5` + viết lại `B6`
