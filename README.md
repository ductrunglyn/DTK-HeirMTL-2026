# TransMTL-FKD

Chưng cất đặc trưng đa giáo viên có cổng đồng thuận cho **tóm tắt + trích xuất từ khoá
tiếng Việt** (Agreement-Gated Multi-Teacher Feature Distillation).

Ý tưởng: hai mô hình ngôn ngữ tiền huấn luyện (PhoBERT cho từ khoá, ViT5 cho tóm tắt)
kiểm tra chéo nhau qua một **bản đồ đồng thuận** tính từ độ nổi bật của cả hai trên cùng
văn bản nguồn; tri thức được chưng cất ở **tầng đặc trưng** vào mô hình học sinh 35,83M
tham số. Học sinh **chạy độc lập hoàn toàn lúc suy luận** — không PLM, không đồ thị tri
thức, không thêm một tham số nào so với baseline.

> **Đây là kho mã của một nghiên cứu đang tiến hành, không phải thư viện dùng được ngay.**
> Trạng thái và mọi con số ở mục "Tiến độ" bên dưới đều truy được về một mã `TN-xx`.

## Tiến độ (cập nhật 2026-08-21)

| Thí nghiệm | Nội dung | Trạng thái |
|---|---|---|
| TN-00 | Đo đặc trưng dữ liệu + kiểm rò rỉ | ✅ xong |
| TN-01 | BL-0 baseline tầm thường (lead-3) | ✅ xong |
| TN-02 | BL-1 TransMTL baseline ×3 seed | ✅ xong |
| TN-03 | **Cổng G1** — fine-tune 2 giáo viên | ⚠️ **một qua một trượt** |
| TN-03b… | Trích cache, chưng cất, ablation | ⬜ chưa chạy |

**Kết quả chính hiện có** (test, trung bình 3 seed):

| | ROUGE-L | Key-F1 | novel-2gram |
|---|---|---|---|
| BL-0 lead-3 (không huấn luyện) | 0,2988 | 0,1104 | 0,0000 |
| BL-1 TransMTL baseline | 0,3056 ±0,0059 | 0,4378 ±0,0085 | 0,7297 |

Hai phát hiện đáng chú ý, cả hai đều là kết quả âm tính và đều được ghi lại đầy đủ:

- **Sàn tóm tắt rất cao.** Lead-3 đạt ROUGE-2 0,2177, **vượt** cả baseline lẫn hai công
  trình trước. Baseline chỉ hơn lead-3 2,3% ở ROUGE-L. Nhưng nó **diễn đạt lại** (73%
  bigram không có trong nguồn) chứ không chép — điều mà chỉ riêng ROUGE không cho thấy.
  Xem `HC-005`.
- **Cổng G1 chỉ qua một nửa.** Giáo viên ViT5 vượt học sinh +0,0783 ROUGE-L. Giáo viên
  PhoBERT **thua** −0,1350 Key-F1 qua ba cấu hình. Nhưng phép so lẫn bốn yếu tố nên kết
  luận chỉ đúng trong phạm vi hẹp — xem `HC-009`.

## Cấu trúc

```
TransMTL_FKD/
├── souce_code/                mã nguồn — xem souce_code/README.md
│   └── HUONG_DAN_CHAY.md      hướng dẫn chạy từng kịch bản
├── thi_nghiem/                bản ghi từng thí nghiệm (giả thuyết ghi TRƯỚC khi chạy)
└── AI_Research_OS_Lite_v1.0/
    └── NGHIEN_CUU/            đặc tả, quyết định, hạn chế, nhật ký lỗi
```

Vào `NGHIEN_CUU/` nếu muốn hiểu **vì sao** mã nguồn được viết như vậy:

| File | Nội dung |
|---|---|
| `B1`…`B6` | đặc tả, giả thuyết, chia tập, baseline, kế hoạch, phương pháp |
| `C2` `C3` `C4` | sổ thí nghiệm · kết quả tổng hợp · **nhật ký lỗi** |
| `D1` `D2` `D5` | quyết định (`QD-xx`) · bài học · **hạn chế đã biết** (`HC-xx`) |

`C4` và `D5` là hai file đáng đọc nhất — chúng ghi lại những chỗ đã sai và những chỗ kết
quả không đẹp, gồm cả bốn lỗi khiến một phán quyết cổng bị vô hiệu.

## Dữ liệu và checkpoint — KHÔNG có trong kho này

Bộ dữ liệu chỉ dùng cho **mục đích nghiên cứu và học thuật**, và ràng buộc của dự án là
**không công bố checkpoint đã huấn luyện trên dữ liệu này** (`A2` mục 4). Vì vậy
`.gitignore` loại trừ:

- `souce_code/checkpoints/*.pt` và `checkpoints/teacher_sum/` — checkpoint đã huấn luyện
- `souce_code/vocab_subword/corpus.txt` — văn bản gốc của bộ dữ liệu
- `souce_code/results/*.pkl` — chứa văn bản nguồn và tóm tắt sinh ra
- `souce_code/cache/` — kho đặc trưng giáo viên

**Vẫn giữ lại** để kiểm chứng được: log huấn luyện đầy đủ, mọi file kết quả dạng số, và
`vocab.json` + `merges.txt` + `corpus.sha256` của BPE 40k.

Muốn chạy lại: cần bộ dữ liệu riêng ở dạng CSV với ba cột `content`, `summary`,
`cleaned_keywords`, rồi trỏ `DATA_DIR` trong `souce_code/fkd_config.py` vào đó.

## Môi trường

```bash
conda create -n MTL python=3.10 && conda activate MTL
pip install -r souce_code/requirements.txt
conda install -c conda-forge openjdk=21     # py_vncorenlp cần JDK, JRE không đủ
```

Xem `souce_code/HUONG_DAN_CHAY.md` cho thứ tự chạy và ngân sách GPU từng bước.

## Giấy phép

Mã nguồn dùng cho mục đích nghiên cứu và học thuật. Bộ dữ liệu **không** kèm theo.
