> **🟩 A — BẠN ĐIỀN** · Bước 0 · Claude chỉ được đọc, **không được tự điền** · Chưa biết thì ghi `CHƯA BIẾT`

> ⚠️ **BẢN NHÁP DO CLAUDE SOẠN THEO YÊU CẦU TRỰC TIẾP CỦA NGƯỜI DÙNG (2026-08-17).**
> Claude **không tick ô ☑ ở cuối**. Phần cứng và công cụ là số đo thật trên máy hôm nay;
> phần thời gian / nhân lực / ngân sách chỉ bạn trả lời được.
>
> **Ký hiệu:** `✅` đo thật trên máy 2026-08-17 · `🟡` cần xác nhận · `❓` chưa biết · `💡` đề xuất

# A3 — GIỚI HẠN VÀ TÀI NGUYÊN

File này ngăn Claude đề xuất những thứ bạn không thể chạy được.

---

## 1. Phần cứng

| Mục | Trả lời |
|---|---|
| GPU (loại, số lượng, VRAM) | ✅ **1× NVIDIA GeForce RTX 5090, 32.607 MiB (~32 GB)**. Lúc kiểm tra đang rảnh hoàn toàn (2 MiB đã dùng) |
| Dùng chung hay riêng | ✅ dùng chung. Khi nào có thời gian rảnh thì tôi sẽ báo bạn sau, phụ thuộc thực tế vào ngày chúng ta chạy training, nhưng chắc chắn khi training thì chúng ta sẽ sử dụng full được 32Gb VRAM |
| RAM | ✅ **60 GB tổng, ~52 GB khả dụng** |
| Dung lượng đĩa trống | ⚠️ ✅ **93 GB trống / 1,9 TB (đã dùng 95%)** — đây là ràng buộc thật. Nếu cache đặc trưng giáo viên ở mức token cho 19.513 bài × 512 token × 768 chiều fp16 thì mất ~15 GB **mỗi** giáo viên (~30 GB cho cả hai). Gộp về mức từ sẽ nhỏ hơn nhiều |
| Có dùng cloud không | ✅ Không |

---

## 2. Thời gian

| Mục | Trả lời |
|---|---|
| Bao lâu nữa phải có kết quả | ✅ Khoảng 2 tháng là phải xong toàn bộ và có kết quả thực nghiệm, kết quả thực hiện cho ít nhất 5 kịch bản thực nghiệm chứ không chỉ chạy mỗi kết quả của mô hình chính là xong. Đây sẽ là các bảng kết quả để đưa vào bài báo. |
| Mỗi tuần bạn dành được bao nhiêu giờ | ✅ Mỗi tuần tôi dành được 3 ngày để thực hiện rà xoát và kiểm tra tiến độ và thực hiện các công việc. Còn 4 ngày sẽ là thời gian chạy và training model và chạy các kịch bản thực nghiệm (tôi hằng ngày vẫn vào kiểm tra và rà xoát) |
| Có hạn nộp bài báo không (hội nghị, ngày) | ✅ Chưa có hạn cụ thể nhưng tôi cần thực hiện trong 2 tháng phải xong để nộp sớm nhất có thể |
| Có mốc bắt buộc nào khác | ✅ Không |

> Đây là bốn ô quyết định quy mô thí nghiệm. Ví dụ cụ thể: chạy 7 cấu hình ablation × 3 seed
> là 21 lần huấn luyện — có khả thi hay không phụ thuộc hoàn toàn vào bốn ô này cộng với
> thời gian một lần chạy (xem mục 4).

---

## 3. Nhân lực

| Mục | Trả lời |
|---|---|
| Mình bạn hay có nhóm | ✅ Chỉ có 1 mình tôi làm |
| Ai gán nhãn được | ✅ Không cần gán nhãn mới: nhãn đã có sẵn trong CSV. Chỉ cần người gán nếu muốn có tập con đa người gán để đo độ đồng thuận (xem `A2` mục 5) |
| Ai review chuyên môn được | ✅ PGS.TS trực tiếp hướng dẫn tôi, còn sau khi nộp bài báo thì sẽ có các reviewer của tạp chí |
| Có giáo viên hướng dẫn / cố vấn không | ✅ PGS.TS trực tiếp hướng dẫn tôi |

---

## 4. Mã nguồn và công cụ đã có

**Trả lời:** ✅ *(kiểm chứng trực tiếp trên máy)*

**a) Mã nguồn tái sử dụng — nền tảng của cả nghiên cứu**

`/home/hoangtrung/hdtrungoi/TransMTL_OntoKG/` — **chỉ lấy phần TransMTL base, bỏ toàn bộ
OntoKG** (theo yêu cầu của bạn).

| File | Nội dung | Dùng lại thế nào |
|---|---|---|
| `transmtl/model.py` (675 dòng) | `TransformerMTL`: encoder 4 tầng, MMoE 4 chuyên gia 2 cổng, decoder + pointer-generator, đầu CRF BIOES, greedy + beam search | Giữ nguyên; thêm điểm gắn chưng cất |
| `transmtl/train.py` (652 dòng) | Vòng huấn luyện: PCGrad bất đối xứng, trọng số tác vụ học được có sàn, cơ chế RESCUE cho nhánh CRF, guard chọn checkpoint | Giữ nguyên; thêm hạng mất mát KD |
| `transmtl/data.py` (384 dòng) | Dataset BPE + sinh nhãn BIOES, **`token_offsets_list` và `token_to_word_maps`** | Rất quan trọng: đây là sẵn có để căn chỉnh 3 bộ tokenizer khác nhau |
| `transmtl/losses.py`, `evaluation.py`, `preprocessing.py`, `tester.py` | Hàm mất mát, chấm điểm keyphrase, tiền xử lý, chạy test | Giữ nguyên |
| `conf.py` | `D_MODEL=300`, `NUM_LAYER=4`, `NUM_HEADS=6`, `DFF=1024`, `DROPOUT=0.3`, `LEN_IN=512`, `LEN_OUT=128`, `SIZE_VOCAB=40000`, `BATCH_SIZE=24` | Giữ nguyên để so sánh được với số cũ |
| `transmtl/fusion.py`, `bridge.py`, `OntoKG/` | Thành phần đồ thị tri thức | **Không dùng** trong nghiên cứu này |

**b) Môi trường** — conda env `MTL`: `/home/hoangtrung/miniconda3/envs/MTL/bin/python`

✅ Đã có: `torch 2.8.0+cu128` · `transformers 4.57.0` · `tokenizers 0.22.1` ·
`torchcrf 0.7.2` · `torch_geometric 2.7.0` · `underthesea 8.2.0` · `datasets 4.1.1` ·
`rouge_score`

⚠️ **Còn thiếu, phải cài trước khi bắt đầu:** `sentencepiece` (bắt buộc cho tokenizer ViT5) ·
`accelerate` · `py_vncorenlp` (nếu chọn tách từ đúng chuẩn PhoBERT thay vì dùng underthesea)

**c) Mô hình tiền huấn luyện**

| Mô hình | Trạng thái | Thông số |
|---|---|---|
| `vinai/phobert-base` | ✅ đã có trong cache HF (1,1 GB) | 768 chiều, 12 tầng, **`max_position_embeddings=258` → chỉ nhận 256 token** |
| `vinai/phobert-base-v2` | ✅ đã có trong cache (1,1 GB) | như trên |
| `xlm-roberta-base` | ✅ đã có trong cache (1,1 GB) | 768 chiều, **514 vị trí → nhận đủ 512 token** |
| `VietAI/vit5-*` | ⚠️ **chưa tải**; đã kiểm tra kết nối HuggingFace hoạt động | cần tải + cần `sentencepiece` |

**d) Embedding khởi tạo cho mô hình học sinh**

✅ FastText tiếng Việt có sẵn tại
`/home/hoangtrung/hdtrungoi/CoKhanh/TransMTL_K-Fold/word_embedding_pretrain/cc.vi.300.bin`
(đường dẫn mặc định trong `pipeline_config.py`).

**e) ✅ Một lần huấn luyện TransMTL mất bao lâu trên máy này?** - Mỗi lần chạy mất thưởng 6-8 tiếng.

---

## 5. Ràng buộc kỹ thuật cứng
*Những thứ không thể thương lượng.*

> Ví dụ: "phải chạy được trên CPU khi triển khai" · "không được dùng API trả phí" ·
> "phải viết bằng PyTorch vì nhóm dùng chung"

**Trả lời:** 🟡

1. **PyTorch.** Toàn bộ mã nguồn tái sử dụng là PyTorch; không đổi framework.
2. **Mô hình học sinh phải chạy độc lập lúc suy luận** — không nạp PhoBERT, không nạp ViT5,
   không hạ tầng KG. Các lớp chiếu dùng cho chưng cất phải bỏ đi được sau huấn luyện.
3. **Giữ nguyên kiến trúc lõi và siêu tham số của TransMTL** (`conf.py`) cùng cách chia
   dữ liệu và vocab BPE 40k — nếu đổi thì mọi so sánh với số đã công bố trước đây đều hỏng.
4. **PhoBERT chỉ nhận 256 token trong khi đầu vào của học sinh là 512.** Đây là ràng buộc
   kỹ thuật cứng của mô hình giáo viên, không thương lượng được; chỉ chọn được cách xử lý
   (cắt / cửa sổ trượt / đổi sang XLM-R).
5. ✅ **Không có quyền sudo** trên máy — chỉ cài gói trong môi trường conda của người dùng.
6. ✅ **Không sử dụng API trả phí**.

---

## 6. Ngân sách

| Mục | Trả lời |
|---|---|
| Có kinh phí cho compute không | ✅ Không có, mọi thí nghiệm phải nằm gọn trên 1 GPU sẵn có |
| Có kinh phí cho gán nhãn không | ✅ Không có (liên quan tới đề xuất đo độ đồng thuận ở `A2` mục 5) |
| Có kinh phí cho API / dịch vụ không | ✅Không có. Ghi chú: thiết kế hiện tại **không cần API trả phí** — cả hai giáo viên đều là mô hình mã nguồn mở chạy cục bộ |

---

## ☑ Xác nhận

- [x] Tôi đã điền xong file này
- [x] Con số về GPU và thời gian là **thật**, không phải mong muốn

Ngày: ______

> *Claude để trống hai ô này. Số về GPU/RAM/đĩa là đo thật hôm nay; nhưng phần **thời gian**
> Claude không có dữ liệu nên vẫn để `CHƯA BIẾT` — bạn phải điền trước khi tick.*
