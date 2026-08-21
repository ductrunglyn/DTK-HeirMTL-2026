> **🟪 E — VẬT LIỆU BÀI BÁO** · Claude tổng hợp từ `C_` và `D_` · Bạn dùng khi viết bài · Mọi con số phải truy được về một `TN-xx`

# E6 — TÀI LIỆU THAM KHẢO

> ⚠️ **Trạng thái file này (2026-08-17, Bước 2): DANH SÁCH ỨNG VIÊN, CHƯA PHẢI THƯ MỤC.**
> Claude **chưa đọc toàn văn** bất kỳ tài liệu nào dưới đây và **cố ý không viết sẵn khối
> BibTeX** — theo đúng cảnh báo của chính mẫu này, trích dẫn phải chép từ nhà xuất bản
> hoặc DOI, không được dựng lại từ trí nhớ. Phần rà soát công trình liên quan đầy đủ
> thuộc Bước 7.

---

## Sổ tài liệu

| Mã | Tên viết tắt | Năm | Nơi công bố | Vai trò | **Đã đọc thật chưa** | Dùng ở mục |
|---|---|---|---|---|---|---|
| TL-01 | ViT5 | 2022 | arXiv 2205.06457 | công cụ (giáo viên tóm tắt) | [ ] | METHOD, SETUP |
| TL-02 | VNDS / Vietnews | 2019–2020 | *(cần tra)* | nền tảng (rủi ro rò rỉ) | [ ] | SETUP, DISCUSSION |
| TL-03 | PhoBERT | 2020 | Findings of EMNLP | công cụ (giáo viên từ khoá) | [ ] | METHOD, SETUP |
| TL-04 | KD gốc (Hinton) | 2015 | *(cần tra)* | nền tảng (logit-based KD) | [ ] | INTRO, RELATED |
| TL-05 | FitNets | 2015 | *(cần tra)* | **đối thủ trực tiếp** (feature-based KD) | [ ] | RELATED, METHOD |
| TL-06 | TinyBERT | 2020 | *(cần tra)* | **đối thủ trực tiếp** (feature KD cho Transformer) | [ ] | RELATED, METHOD |
| TL-07 | Multi-teacher KD | *(cần tra)* | *(cần tra)* | **đối thủ trực tiếp** | [ ] | RELATED |
| TL-08 | RKD (relational KD) | 2019 | *(cần tra)* | liên quan (KD không cần căn chỉnh token) | [ ] | METHOD |
| TL-09 | CRD (contrastive KD) | 2020 | *(cần tra)* | liên quan (mất mát tương phản trong KD) | [ ] | METHOD |
| TL-10 | MMoE | 2018 | KDD | nền tảng (kiến trúc học sinh) | [ ] | METHOD |
| TL-11 | PCGrad | 2020 | *(cần tra)* | nền tảng (cân bằng đa nhiệm) | [ ] | METHOD |
| TL-12 | Pointer-Generator | 2017 | ACL | nền tảng (cơ chế sao chép) | [ ] | METHOD |
| TL-13 | BARTpho | 2022 | *(cần tra)* | baseline ngoài tiềm năng | [ ] | RELATED |
| TL-14 | **OntoKG-TransMTL** | 2026 | *(công trình của chính nhóm)* | **công trình gần nhất** | [x] — chính tác giả viết | INTRO, RELATED, RESULT |

> Cột **"Đã đọc thật chưa"** không phải hình thức. Trích dẫn một bài chỉ đọc tóm tắt
> là cách sai sót lọt vào bài báo. Bài chưa đọc chỉ được trích ở vai trò "nền tảng".
>
> **Hệ quả cho dự án này:** `TL-05`, `TL-06`, `TL-07` đang ở vai trò **đối thủ trực tiếp**
> — theo quy tắc trên, chúng **bắt buộc phải đọc toàn văn** trước khi nộp bài, vì bài báo
> sẽ phải nói rõ đóng góp của ta khác chúng ở chỗ nào.

---

## TL-01 — ViT5

**Trích dẫn đầy đủ** *(chưa chép — cần lấy từ arXiv 2205.06457 hoặc kỷ yếu chính thức)*

```bibtex
% CHƯA ĐIỀN — không dựng lại từ trí nhớ
```

**Đã đọc:** [ ] toàn văn — mới đọc phần mô tả công khai qua tra cứu ngày 2026-08-17

**Họ khẳng định điều gì** — ViT5 là mô hình text-to-text tiền huấn luyện cho tiếng Việt;
ViT5-base và ViT5-large đạt kết quả tốt nhất tại thời điểm công bố trên tóm tắt ở hai
corpus Wikilingua và Vietnews, và ViT5-base vượt BARTpho.

**Số liệu họ báo cáo** — *(chưa trích; cần đọc toàn văn rồi điền)*

| Chỉ số | Giá trị | Dữ liệu | Điều kiện |
|---|---|---|---|
| *(chưa điền)* | | | |

> Đây là **số của họ, dưới giao thức của họ**. Không bao giờ đặt chung bảng với số của
> ta mà không ghi rõ.

**Liên quan gì đến nghiên cứu của ta** — Ứng viên làm **giáo viên nhánh tóm tắt**.
ViT5-base khoảng 270M tham số cho cả encoder-decoder.

**Ta lấy gì từ đây / cố ý không lấy gì** — Lấy: checkpoint `vit5-base` **gốc**, tự
fine-tune trên `train.csv`. **Cố ý KHÔNG lấy:** checkpoint
`vit5-base-vietnews-summarization`, vì lý do ở `TL-02`.

**Chỗ ta không đồng ý, hoặc bối cảnh khác nhau** — Không có bất đồng; khác bối cảnh ở chỗ
ta dùng nó làm giáo viên chứ không làm mô hình đích.

**Đã thử tái lập chưa** — chưa

---

## TL-02 — VNDS / Vietnews *(quan trọng vì lý do rò rỉ dữ liệu)*

**Trích dẫn đầy đủ** *(chưa chép — cần tra bản chính)*

```bibtex
% CHƯA ĐIỀN
```

**Đã đọc:** [ ] toàn văn — mới đọc mô tả công khai qua tra cứu ngày 2026-08-17

**Họ khẳng định điều gì** — Vietnews là bộ dữ liệu tóm tắt trừu tượng đơn văn bản tiếng
Việt gồm **150.704 bài**, thu thập từ **tuoitre.vn, vnexpress.net và nguoiduatin.vn**, đã
loại các bài dạng khảo sát, bình luận phân tích và dự báo thời tiết.

**Liên quan gì đến nghiên cứu của ta** — **Đây là căn cứ của `YC-07` và `RR-08`.** Dữ liệu
của dự án này cũng crawl từ ~15 báo Việt Nam, trong đó **có vnexpress**. Nghĩa là checkpoint
`vit5-*-vietnews-summarization` đã fine-tune trên corpus **trùng nguồn** với dữ liệu của ta
và học đúng quy ước "sapo làm tóm tắt".

**Ta lấy gì từ đây / cố ý không lấy gì** — Không dùng dữ liệu này, cũng không dùng
checkpoint fine-tune trên nó. Chỉ dùng làm **bằng chứng biện minh** cho quyết định tự
fine-tune giáo viên.

**Chỗ ta không đồng ý, hoặc bối cảnh khác nhau** — Khoảng thời gian khác nhau đáng kể:
VNDS thu thập quanh 2019–2020, dữ liệu của ta là 2025 (`B3` mục 3). Nên khả năng trùng
**đúng bài** là thấp; rủi ro thật nằm ở **trùng phân phối và trùng tác vụ**, không phải
trùng mẫu.

**Đã thử tái lập chưa** — không áp dụng

---

## Bản đồ công trình liên quan

*Nhóm theo **giả định** hoặc **cách tiếp cận**, không nhóm theo năm.*

### Nhóm A — Chưng cất theo đầu ra (logit-based)

| `TL-xx` | Cách tiếp cận | Giả định của họ | Hạn chế ta khắc phục |
|---|---|---|---|
| TL-04 | Khớp phân phối mềm ở lớp cuối | Phân phối đầu ra chứa đủ "tri thức tối" để truyền | Với nhánh gán nhãn chỉ có 5 lớp BIOES, phân phối đầu ra quá nghèo — xem `LL-03` |

**Câu định vị cho nhóm này:** *(chờ số của `TN-04` — nếu logit-KD ngang bằng feature-KD thì
câu định vị này phải viết ngược lại)*

### Nhóm B — Chưng cất theo đặc trưng (feature-based)

| `TL-xx` | Cách tiếp cận | Giả định của họ | Hạn chế ta khắc phục |
|---|---|---|---|
| TL-05 | Khớp biểu diễn tầng giữa qua lớp chiếu | Học sinh và giáo viên chia sẻ được không gian sau khi chiếu | *(cần đọc rồi điền)* |
| TL-06 | Khớp nhiều tầng + ma trận chú ý cho Transformer | Học sinh và giáo viên **cùng bộ tokenizer** | **Ta không có giả định đó**: ba bộ tokenizer khác nhau, phải căn chỉnh qua offset ký tự |
| TL-08 | Khớp **quan hệ giữa các mẫu** thay vì từng mẫu | Cấu trúc quan hệ quan trọng hơn giá trị tuyệt đối | Miễn nhiễm với lệch tokenizer — ứng viên cho cơ chế hoà giải ở `B6` |

**Câu định vị cho nhóm này:** *(chờ Bước 3)*

### Nhóm C — Nhiều giáo viên

| `TL-xx` | Cách tiếp cận | Giả định của họ | Hạn chế ta khắc phục |
|---|---|---|---|
| TL-07 | Gộp tri thức nhiều giáo viên (trung bình / có trọng số) | Các giáo viên **cùng tác vụ**, gộp để giảm phương sai | **Ta khác căn bản**: hai giáo viên **khác tác vụ**, mỗi người dạy một nhánh, và ta thêm bước hoà giải giữa hai không gian |

**Câu định vị cho nhóm này:** đây là chỗ đóng góp mới của bài nằm — cần đọc kỹ `TL-07`
trước khi khẳng định "chưa ai làm".

### Nhóm D — Nền tảng kiến trúc học sinh

| `TL-xx` | Vai trò |
|---|---|
| TL-10 | MMoE — định tuyến chuyên gia theo tác vụ |
| TL-11 | PCGrad — xử lý xung đột gradient đa nhiệm |
| TL-12 | Pointer-generator — cơ chế sao chép cho tóm tắt |

---

## Công trình gần nhất với ta

| `TL-xx` | Họ làm gì | Khác biệt chính xác là gì | Bằng chứng cho khác biệt |
|---|---|---|---|
| **TL-14** OntoKG-TransMTL | Cùng kiến trúc học sinh, cùng dữ liệu, cùng hai tác vụ; tăng cường bằng **đồ thị tri thức tự xây** + gated fusion + cô lập gradient | Ta **bỏ hoàn toàn đồ thị tri thức**, thay nguồn tri thức bằng **đặc trưng của hai mô hình tiền huấn luyện**, và tri thức đi vào qua **hàm mất mát** chứ không qua **đường truyền tiến**. Hệ quả: không cần xây và duy trì hạ tầng KG | `TN-02` (baseline chạy lại) và `TN-08` sẽ cho số so sánh trực tiếp trên cùng tập test |

> **Đây là công trình ta phải định vị rõ nhất.** Cùng tác giả, cùng dữ liệu, cùng backbone —
> reviewer sẽ hỏi ngay "khác gì bài trước". Câu trả lời phải là: **nguồn tri thức khác
> (PLM thay vì KG), đường vào khác (mất mát thay vì fusion), và chi phí vận hành khác
> (không hạ tầng KG)**.

---

## Việc cần làm trước Bước 7

1. Tra và chép BibTeX chính thức cho `TL-01` … `TL-13` từ nhà xuất bản/DOI.
2. **Đọc toàn văn** `TL-05`, `TL-06`, `TL-07` — ba đối thủ trực tiếp.
3. Trả lời dứt điểm câu hỏi treo ở `A2` §6: bộ dữ liệu công khai nào gần nhất với
   VN-News-MTL, và ta có nên đánh giá thêm trên đó không.
4. Cập nhật `TAI_LIEU.bib` cho khớp bảng này.

---

## Kiểm tra trước khi nộp

- [ ] Mọi tài liệu được trích đều có mã `TL-xx`
- [ ] Mọi tài liệu ở vai trò baseline / đối thủ đều đã đọc toàn văn
- [ ] Không có trích dẫn nào lấy từ danh mục của bài khác
- [ ] Số của người khác đều được đánh dấu rõ
- [ ] File `.bib` khớp với bảng này
