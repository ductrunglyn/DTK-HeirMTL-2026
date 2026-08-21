# HƯỚNG DẪN CHẠY — TransMTL-FKD

Cập nhật 2026-08-17. Mọi lệnh trong file này chạy từ thư mục `souce_code/`.

Đặc tả nghiên cứu đầy đủ ở `../AI_Research_OS_Lite_v1.0/NGHIEN_CUU/`. File này chỉ trả
lời câu hỏi **"gõ gì để chạy"**.

> **Đọc §14 trước khi tin bất kỳ lệnh nào.** Ở đó ghi rõ lệnh nào đã chạy thật và lệnh
> nào mới chỉ viết ra chứ chưa chạy ở quy mô đầy đủ.

---

## §0. Môi trường

Dùng đúng Python của conda env `MTL`:

```bash
PY=/home/hoangtrung/miniconda3/envs/MTL/bin/python
cd /home/hoangtrung/hdtrungoi/TransMTL_FKD/souce_code
```

Kiểm tra một phát:

```bash
$PY -c "
import torch, transformers, sentencepiece, accelerate, py_vncorenlp, underthesea
print('torch', torch.__version__, '| cuda', torch.cuda.is_available())
print('transformers', transformers.__version__)
"
$PY tests/test_alignment.py          # phải ra: TAT CA DAT (9 test)
```

**Đã cài sẵn ngày 2026-08-17:** `sentencepiece 0.2.2` · `accelerate 1.14.0` ·
`py_vncorenlp 0.1.4` (Java 21 đã có) · `VietAI/vit5-base` đã tải về cache HF (1,7 GB).

---

## §1. Bản đồ toàn bộ luồng

```
   ┌─ CHUẨN BỊ ────────────────────────────────────────────────┐
   │  check_leak.py        kiểm rò rỉ giữa 3 tập               │
   │  profile_data.py      đo đặc trưng dữ liệu (TN-00)        │
   └────────────────────────┬──────────────────────────────────┘
                            v
   ┌─ MỐC SO SÁNH ─────────────────────────────────────────────┐
   │  TN-01  baseline tầm thường (lead-3 + cụm danh từ)  ~5 ph │
   │  TN-02  TransMTL baseline × 3 seed                  ~21 h │  <- ngưỡng nhiễu
   └────────────────────────┬──────────────────────────────────┘
                            v
   ┌─ GIÁO VIÊN ───────────────────────────────────────────────┐
   │  TN-03   fine-tune PhoBERT + ViT5                    ~6 h │
   │          ╔══ CỔNG G1 ══╗ giáo viên PHẢI mạnh hơn học sinh │
   │          ╚═ không thì DỪNG HƯỚNG (YC-12) ═╝               │
   │  TN-03b  trích + cache đặc trưng                     ~3 h │
   │  check_agreement_overlap.py   phép kiểm rẻ          ~1 ph │  <- bác bỏ GT-3 sớm
   └────────────────────────┬──────────────────────────────────┘
                            v
   ┌─ CHƯNG CẤT ───────────────────────────────────────────────┐
   │  TN-04  logit-KD          TN-05/06  một giáo viên         │
   │  TN-07  hai gv, λ_A=0     TN-08  ĐẦY ĐỦ × 3 seed          │
   │  TN-09  đối chứng hoán vị                                 │
   │          ╔══ CỔNG G2 ══╗ QD-002 + GT-4                    │
   └────────────────────────┬──────────────────────────────────┘
                            v
   ┌─ KẾT LUẬN ────────────────────────────────────────────────┐
   │  TN-10  bootstrap_compare.py + phân tích nhóm A/B         │
   └───────────────────────────────────────────────────────────┘
```

---

## §2. Chuẩn bị và kiểm tra dữ liệu

Dữ liệu **không được copy** vào dự án — đọc thẳng từ bộ đã chia cố định
(`fkd_config.DATA_DIR`). Đổi cách chia là vi phạm `KL-2`.

```bash
$PY scripts/check_leak.py       # article_id + trùng nội dung + thời gian + chủ đề
$PY scripts/profile_data.py     # trần recall, độ dài, phân bố từ khoá
```

Kết quả mong đợi (đã chạy 2026-08-17): `article_id` giao nhau = 0; trùng nội dung
9/6.504 = 0,14% tập test (đã chấp nhận, `B3` §4 phương án A); trần recall 60,3%.

---

## §3. TN-01 — baseline tầm thường (BL-0)

Chạy **trước tiên**, không cần GPU. Nó cho biết bao nhiêu điểm là *miễn phí* từ cấu
trúc bài báo — tin tức viết theo hình tháp ngược nên lead-3 thường mạnh bất ngờ.

```bash
$PY scripts/baseline_trivial.py --split test
```

Kết quả ghi vào `results/TN-01_trivial_test.txt`.

---

## §4. TN-02 — baseline TransMTL × 3 seed (BL-1)

Đây là **mốc chính thức** của dự án. Số 0,3108 / 0,4331 của công trình trước **không**
dùng làm mốc được vì `LEN_OUT` đã đổi 128 → 96 (`QD-003`).

```bash
for S in 42 43 44; do
  $PY main.py --mode train --tag base_s$S --seed $S
  $PY main.py --mode test  --tag base_s$S --dump-preds results/preds_base_s$S.pkl
done
```

Mỗi seed ~6–8 giờ. **Độ lệch chuẩn giữa 3 seed chính là ngưỡng nhiễu** — từ đó về sau,
chênh lệch nhỏ hơn con số này **không được gọi là cải thiện** (`B4` §1.4).

Ghi lại hai số của seed 42 để dùng cho cổng G1 ở bước sau: `ROUGE-L` và `Key-F1`.

---

## §5. TN-03 — hai giáo viên · **CỔNG G1**

Đây là phép thử rẻ nhất có thể giết cả dự án. Chạy **trước** mọi mã chưng cất.

> **`QD-014` (2026-08-21) đổi cách phán xử cổng này.** Hai script giáo viên vốn đã đánh
> giá trên `val`, nên **con số đối chiếu cũng phải là số `val` của học sinh**, không phải
> số test 0,4378 / 0,3056 của TN-02. So val với test là khập khiễng. Lấy số `val` của học
> sinh trước:
>
> ```bash
> $PY main.py --mode test --tag base_s42 --split val
> # -> checkpoints/base_s42_val_results.txt
> ```

```bash
# giáo viên từ khoá — PhoBERT + BIOES, cửa sổ trượt 2 cửa
$PY scripts/train_teacher_key.py --epochs 3 --student-f1 <Key-F1 VAL của học sinh>

# giáo viên tóm tắt — ViT5-base GỐC, tự fine-tune
$PY scripts/train_teacher_sum.py --epochs 2 --student-rl <ROUGE-L VAL của học sinh>
```

Chạy thử nhanh trước khi chạy thật:

```bash
$PY scripts/train_teacher_key.py --limit 60 --epochs 1 --batch-size 4
$PY scripts/train_teacher_sum.py --limit 60 --epochs 1 --batch-size 2
```

**Đọc dòng kết luận cổng G1 ở cuối output.** Nếu giáo viên không mạnh hơn học sinh thì
chưng cất từ nó là vô nghĩa — theo `YC-12` phải dừng hướng hoặc đổi giáo viên
(PhoBERT-large, XLM-R, ViT5-large).

> **Vì sao không dùng `vit5-base-vietnews-summarization` cho nhanh.** Corpus Vietnews
> lấy từ tuoitre.vn, **vnexpress.net**, nguoiduatin.vn — trùng nguồn với dữ liệu dự án.
> Dùng nó là rò rỉ gián tiếp (`YC-07`, `QA-004`). Bắt buộc dùng `vit5-base` gốc.

---

## §6. TN-03b — trích và cache đặc trưng giáo viên

Giáo viên đóng băng nên đặc trưng bất biến qua mọi epoch và mọi cấu hình: trích **một
lần**, dùng lại cho cả 6 cấu hình FKD.

```bash
for SPLIT in train val; do
  $PY scripts/extract_teacher.py --split $SPLIT --teacher key \
      --ckpt checkpoints/teacher_key.pt
  $PY scripts/extract_teacher.py --split $SPLIT --teacher sum \
      --ckpt checkpoints/teacher_sum
done
```

**Không trích cho `test`** — tập test chỉ đi qua học sinh.

Dung lượng: ~10,5 GB mỗi giáo viên cho tập train. Đĩa còn ~83 GB (`RR-09`) — đủ, nhưng
kiểm `df -h` trước khi chạy.

---

## §7. Phép kiểm rẻ **trước** TN-08

```bash
$PY scripts/check_agreement_overlap.py --split train --n 2000
```

Chạy vài giây, và có thể **bác bỏ `GT-3` mà không tốn một suất huấn luyện nào**:

| Kết quả | Nghĩa là | Phải làm gì |
|---|---|---|
| `flatness` < 0,05 | `A(i)` gần như phẳng | `λ_A` vô nghĩa → xem lại `QD-008` phương án B |
| `pearson` > 0,85 | hai bản đồ trùng nhau | phép `min` không lọc được gì |
| `pearson` < 0,05 và `jaccard` < 0,15 | hai bản đồ độc lập | phần giao quá thưa, đối chiếu `HC-002` |
| còn lại | vùng lành mạnh | chạy tiếp `TN-08` |

---

## §8. Các cấu hình chưng cất

**Tất cả dùng chung một mã nguồn, chỉ khác cờ dòng lệnh.** `BL-5` và cấu hình đầy đủ
khác nhau **đúng một vô hướng `--lambda-a`** — chung số tham số, nên ablation khớp tham
số tuyệt đối (`LL-07`).

| TN | Cấu hình | Lệnh |
|---|---|---|
| TN-04 | BL-2 logit-KD | `$PY main.py --mode train --tag logit_s42 --kd logit` (cần cache `keylogit` trước, xem §14) |
| TN-05 | BL-3 một gv (từ khoá) | `$PY main.py --mode train --tag kd_key_s42 --kd feature --teachers key` |
| TN-06 | BL-4 một gv (tóm tắt) | `$PY main.py --mode train --tag kd_sum_s42 --kd feature --teachers sum` |
| TN-07 | BL-5 hai gv, không hoà giải | `$PY main.py --mode train --tag bl5_s42 --kd feature --teachers both --lambda-a 0` |
| **TN-08** | **ĐẦY ĐỦ** | `$PY main.py --mode train --tag full_s42 --kd feature --teachers both --lambda-a 1` |
| TN-09 | BL-6 đối chứng hoán vị | `$PY main.py --mode train --tag shuf_s42 --kd feature --teachers both --lambda-a 1 --shuffle-teacher` |

`TN-08` chạy 3 seed:

```bash
for S in 42 43 44; do
  $PY main.py --mode train --tag full_s$S --seed $S \
      --kd feature --teachers both --lambda-a 1.0
done
```

Cờ tinh chỉnh khác: `--beta` (hệ số chưng cất, mặc định 1,0) · `--warmup` (số epoch tăng
dần β, mặc định 5 — `RR-06`).

**Theo dõi trong log:** mỗi epoch in một dòng `FKD: beta=… kd_key=… kd_sum=…`. Nếu
`kd_key`/`kd_sum` không giảm sau vài epoch thì giáo viên chưa truyền được gì — dấu hiệu
sớm của `B6` §8.

---

## §9. TN-10 — đánh giá và kiểm định thống kê

```bash
# sinh dự đoán từng mẫu cho mọi cấu hình cần so
for T in base_s42 logit_s42 bl5_s42 full_s42 shuf_s42; do
  $PY main.py --mode test --tag $T --dump-preds results/preds_$T.pkl
done

# YC-08 — feature-KD phải hơn logit-KD (GT-2)
$PY scripts/bootstrap_compare.py results/preds_full_s42.pkl results/preds_logit_s42.pkl \
    --name-a "FKD đầy đủ" --name-b "logit-KD"

# YC-09 — cải thiện đến từ tri thức, không phải tham số thêm (GT-4)
$PY scripts/bootstrap_compare.py results/preds_full_s42.pkl results/preds_shuf_s42.pkl \
    --name-a "FKD đầy đủ" --name-b "đối chứng hoán vị"

# GT-3 — bước hoà giải có đóng góp riêng
$PY scripts/bootstrap_compare.py results/preds_full_s42.pkl results/preds_bl5_s42.pkl \
    --name-a "FKD đầy đủ" --name-b "BL-5 không hoà giải"

# GT-1 — so với baseline
$PY scripts/bootstrap_compare.py results/preds_full_s42.pkl results/preds_base_s42.pkl \
    --name-a "FKD đầy đủ" --name-b "TransMTL baseline"
```

---

## §10. Bảng tra tổng

| Kịch bản `B5` | Thí nghiệm | Kiểm chứng | Bảng bài báo |
|---|---|---|---|
| KB-1 so sánh chính | TN-01, TN-02, TN-03, TN-08 | GT-1 | Bảng 1 |
| KB-2 thang ablation | TN-04 → TN-08 | GT-2, GT-3 | Bảng 2 |
| KB-3 kiểm định thống kê | TN-10 | YC-08, YC-09 | Bảng 3 |
| KB-4 đối chứng + cơ chế | TN-09, TN-10 | GT-4, GT-3b | Bảng 4 |
| KB-5 chi phí suy luận | TN-08 | YC-04, YC-05 | Bảng 5 |
| KB-6 độ bền đa seed | TN-02, TN-08 | YC-10 | Bảng 6 |

---

## §11. Ngân sách

| Việc | Thời gian | Đĩa |
|---|---|---|
| TN-01 | ~5 phút, CPU | — |
| TN-02 (3 seed) | ~21 giờ GPU | ~450 MB |
| TN-03 giáo viên | ~6 giờ GPU | ~2,5 GB |
| TN-03b trích cache | ~3 giờ GPU | **~21 GB** |
| Mỗi cấu hình FKD | ~7 giờ GPU | ~150 MB |
| TN-10 | ~1 giờ | — |
| **Tổng kế hoạch** | **~100 giờ GPU** | **~25 GB** |

Đĩa còn ~83 GB. `QD-011` đã **bỏ hạn 10 lần chạy** — tiêu chí dừng duy nhất là mốc
**3 tuần** kể từ lần chạy FKD đầu tiên.

---

## §12. Kỷ luật tập test

1. **Mỗi lần chạm `test.csv` phải ghi vào `C2`** (bảng "Số lần đã dùng test set").
2. Không tinh chỉnh siêu tham số dựa trên test — dùng `val.csv`.
3. Ghi giả thuyết vào `C2` **trước** khi chạy, không phải sau.
4. Kết quả xấu vẫn ghi. Thí nghiệm hỏng đánh dấu `HỎNG` kèm lý do, **không xoá**.

---

## §13. Xử lý sự cố

**`CUDA error: device-side assert triggered` ở LayerNorm của embeddings (PhoBERT)**
Chuỗi vượt giới hạn vị trí. PhoBERT ghi `max_position_embeddings=258` nhưng RoBERTa dịch
chỉ số vị trí thêm 2, nên chuỗi tối đa là **256 token kể cả `<s>`/`</s>`** → chỉ 254
subword nội dung. `fkd/teachers.py` đã đặt `PHOBERT_MAX = 254`. Thông báo lỗi **không hề
chỉ ra nguyên nhân này** — đã gặp thật ngày 2026-08-17.

**`FileNotFoundError: Thieu cache giao vien`**
Chưa chạy §6, hoặc `FKD_CACHE_DIR` trỏ sai chỗ. Kiểm: `ls cache/`.

**`RuntimeError: Checkpoint con ... tham so lop chieu FKD`**
Checkpoint còn lớp chiếu → vi phạm `YC-04`. Bình thường `train.py` tự gỡ khi lưu; nếu
gặp lỗi này nghĩa là checkpoint được lưu bằng đường khác. Dùng `fkd.trainer.strip_checkpoint()`.

**Key-F1 val sụp về 0 giữa chừng**
Nhánh CRF sập về nghiệm tầm thường "toàn O". Cơ chế RESCUE trong `train.py` sẽ khôi phục
tự động (log in `[RESCUE]`). Nếu lặp lại nhiều lần: giảm `--beta`, tăng `--warmup`. Ghi
vào `C4`. Xem `RR-06`.

**`FKD: ... THIEU cache N bai`**
Một số `article_id` không có trong cache. Kiểm tra đã trích đúng split chưa.

**Giáo viên từ khoá cho F1 = 0**
Bình thường ở vài epoch đầu hoặc khi chạy `--limit` nhỏ — lệch lớp nặng, mô hình đoán
toàn `O`. Chạy đủ dữ liệu và ≥3 epoch.

---

## §14. Trạng thái kiểm chứng — đọc mục này trước

**Đã chạy thật và xác nhận đúng (2026-08-17):**

| Hạng mục | Bằng chứng |
|---|---|
| 9 test căn chỉnh | `TAT CA DAT` |
| Dựng học sinh với vocab 40k thật | **35,83M** tham số |
| `YC-04`: strip lớp chiếu | +0,46M lúc train → +0 lúc suy luận, nạp lại thiếu 0/thừa 0 |
| Nạp dữ liệu thật + forward | `LEN_OUT=96`, `branch_key (B,512,300)` |
| Vòng huấn luyện giáo viên từ khoá | chạy 60 bài × 1 epoch, kết thúc sạch |
| Trích + ghi + đọc lại cache | 40 bài, `feats (119,768)`, độ phủ 1,00 |
| Bản đồ đồng thuận | `A(i)` ∈ [0,1], `overlap_stats` chạy |
| `bootstrap_compare.py` | dữ liệu giả lập có sai lệch cài sẵn → bắt đúng |

**Đã chạy thật, có số** *(cập nhật 2026-08-21)*:
`TN-00` `TN-01` `TN-02` (3 seed, 100 epoch mỗi seed) `TN-03` (cổng G1).

**Chưa chạy:** `TN-03b` … `TN-10`.

**`--kd logit` (TN-04 / BL-2) — ĐÃ CÀI ĐẶT 2026-08-21.** Trước đây báo
`NotImplementedError`. Cách chạy:

```bash
# 1. cache phan bo nhan cua giao vien (dim=5, khong phai 768)
$PY scripts/extract_teacher.py --split train --teacher keylogit \
      --ckpt checkpoints/teacher_key.pt

# 2. huan luyen
$PY main.py --mode train --tag logit_s42 --kd logit --kd-temperature 2.0
```

Ba điều cần biết về nhánh này:

- **Nó bỏ nhánh tóm tắt**, có ghi cảnh báo. Chưng cất logit chỉ có nghĩa cho nhánh từ
  khoá (5 nhãn BIOES); nhánh tóm tắt sinh chuỗi trên từ vựng 40k nên không cache mục tiêu
  mềm được, và đó cũng không phải thứ `B6` đang so.
- **Nó gắn 0 tham số thêm** — học sinh đã sẵn sinh ra 5 emission, so thẳng với phân bố
  giáo viên, không cần lớp chiếu. Nhờ vậy không thể bị phản biện rằng feature-KD thắng
  chỉ vì nó có thêm tham số.
- **Cùng lưới từ, cùng cách cắt** với nhánh đặc trưng (`QD-009`), nên `GT-2` so đúng một
  thứ: chưng cất ở không gian **nhãn** hay ở không gian **biểu diễn**.

Kiểm chứng: `tests/test_logit_kd.py`, 7 test — KL bằng 0 khi trùng khớp, dương khi lệch,
mask hoạt động, giữ được autograd khi không có vị trí hợp lệ, và **không gắn tham số nào**.

**Không có `py_vncorenlp` thì sao?** Đã cài, và mô hình VnCoreNLP đã tải về `~/vncorenlp`.
Cần **JDK thật** — JRE không đủ, `py_vncorenlp` đòi `javac` (`conda install -c conda-forge
openjdk=21`). Nhưng `get_segmenter()` hiện **cố ý chưa được dùng ở đâu**: tách từ sẽ làm
lưới từ của PhoBERT lệch khỏi lưới của học sinh và phá `QD-009`. Xem `LOI-002`, `HC-007`.
