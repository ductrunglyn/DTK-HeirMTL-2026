> **🟩 A — BẠN ĐIỀN** · Bước 0 · Claude chỉ được đọc, **không được tự điền** · Chưa biết thì ghi `CHƯA BIẾT`

> ⚠️ **BẢN NHÁP DO CLAUDE SOẠN THEO YÊU CẦU TRỰC TIẾP CỦA NGƯỜI DÙNG (2026-08-17).**
> Claude **không tick ô ☑ ở cuối**. Mục 4 (Quyền sử dụng) Claude cố tình để `CHƯA BIẾT`
> — đây là mục khung yêu cầu trả lời trung thực, không được đoán.
>
> **Ký hiệu:** `✅` đã kiểm chứng từ máy · `🟡` Claude suy ra, cần xác nhận · `❓` chưa biết · `💡` đề xuất

# A2 — DỮ LIỆU HIỆN CÓ

Dữ liệu quyết định nghiên cứu này có khả thi hay không. Điền càng thật càng tốt —
nói quá về dữ liệu là nguyên nhân số một khiến một dự án nghiên cứu thất bại ở tháng thứ ba.

---

## 1. Bạn đã có dữ liệu chưa?

- [x] **Đã có, đã sẵn sàng dùng** ✅
- [ ] Đã có nhưng chưa gán nhãn
- [ ] Đã có nhưng chưa sạch / chưa kiểm tra
- [ ] Chưa có, sẽ thu thập
- [ ] Chưa có, sẽ dùng bộ dữ liệu công khai
- [ ] `CHƯA BIẾT`

*Dữ liệu đã được chia cố định một lần và đã dùng xong cho công trình OntoKG-TransMTL
trước đó, nên đã qua kiểm tra thực tế.*

---

## 2. Mô tả dữ liệu

| Mục | Trả lời |
|---|---|
| Tên bộ dữ liệu | ✅ Chưa có tên chính thức. Tạm gọi **"Bộ tin tức tiếng Việt nội bộ (VN-News-MTL)"**. Dữ liệu được crawl trên các trang web tin tức tiếng việt như baothoidai.vn, vnexpress, baocongan, ... (khoảng 15 trang báo chính thống tại Việt nam) |
| Số lượng mẫu | ✅ train 19.513 · val 6.504 · test 6.504 · (trainval 26.017) → **tổng 32.521 bài** |
| Kích thước (GB) | ✅ 254 MB (thư mục `data_split/`) |
| Định dạng | ✅ CSV, 10 cột: `article_id, title, summary, content, publish_time, keywords, keywords_list, cleaned_keywords, removed_keywords, topic` |
| Đang nằm ở đâu | ✅ `/home/hoangtrung/hdtrungoi/TransMTL_OntoKG/data_split/` (train.csv, val.csv, test.csv, trainval.csv) |
| Ai quản lý | ✅ Dữ liệu được tôi tự crawl |

---

## 3. Nhãn (label)

| Mục | Trả lời |
|---|---|
| Đã có nhãn chưa | ✅ **Có, cả hai tác vụ.** Tóm tắt = cột `summary`; từ khoá vàng = cột `cleaned_keywords`. Nhãn BIOES cấp subword được sinh tự động lúc nạp dữ liệu bằng cách căn span ký tự của từ khoá vào chuỗi token |
| Ai gán nhãn | ✅ Lấy từ metadata sẵn có của bài báo gốc (sapo làm tóm tắt, tag toà soạn làm từ khoá), nhưng những thông tin này cũng chính được các biên tập viên soạn. Sau đó lọc thành `cleaned_keywords` (có cả cột `removed_keywords`), việc lọc này chỉ thực hiện xử lý dữ liệu keywords như trùng keywords hay keywords không dấu, ... cột dữ liệu `keywords` là dữ liệu gốc từ trang báo sau đó tiền xử lý và sử dụng cột `cleaned_keywords` làm nhãn chính. |
| Có hướng dẫn gán nhãn không | ✅ Không có hướng dẫn gán nhãn nhưng nhãn là do chính biên tập viên của trang báo viết |
| Nhiều người gán cùng một mẫu không | ✅ **Không** → không có độ đồng thuận giữa người gán (inter-annotator agreement). Khung sẽ nêu đây là rủi ro ở Bước 2 — chuyện bình thường với dữ liệu lấy từ metadata |
| Nhãn có bị lệch lớp không | ✅ **Có, lệch nặng theo bản chất bài toán** — nhãn `O` áp đảo `B/I/E/S` vì mỗi bài chỉ có vài cụm từ khoá trên chuỗi tới 512 token. Đây chính là lý do nhánh CRF của mô hình cũ từng sụp về nghiệm tầm thường "đoán toàn O" và phải có cơ chế RESCUE |

---

## 4. Quyền sử dụng — phần quan trọng nhất của file này

| Câu hỏi | Trả lời |
|---|---|
| Giấy phép (license) | ✅ Dữ liệu đã được cấp phép |
| Được dùng cho nghiên cứu? | ✅ Chỉ sử dụng cho mục đích nghiên cứu và học thuật |
| Được dùng thương mại? | ✅ Không |
| Được công bố mô hình huấn luyện từ dữ liệu này? | ✅ Không công bố checkpoint mô hình sau khi huấn luyện trên dữ liệu này |
| Có dữ liệu cá nhân không? | ✅ **Có, ở mức tin tức công khai** — nội dung báo chí có tên thật của nhân vật công chúng (ví dụ mẫu đầu tiên trong `train.csv` nói về ông Trump). Không có dữ liệu nhạy cảm kiểu y tế/định danh cá nhân riêng tư |
| Nếu có: cơ sở đồng ý (consent) | ✅ Chúng tôi đã xin giấy phép sử dụng dữ liệu của từng trang báo và có những trang báo thì được phép sử dụng mà không cần xin giấy phép — với nội dung báo chí công khai thường viện dẫn *fair use / nghiên cứu phi thương mại*, |

> ⚠️ **Rủi ro cần theo dõi (Claude sẽ mở mục này ở Bước 2):** công trình trước đã công bố
> kết quả trên chính bộ dữ liệu này, nên vấn đề giấy phép nếu có thì đã tồn tại từ trước
> chứ không phát sinh mới. Dù vậy bài báo Q1 gần như chắc chắn sẽ bị hỏi "dữ liệu ở đâu ra,
> có công bố được không" — trả lời được sớm sẽ rẻ hơn nhiều so với trả lời lúc phản biện.

---

## 5. Dữ liệu bạn *ước gì* có nhưng không có
*Câu này giúp Claude biết giới hạn thật của nghiên cứu.*

**Trả lời:** ✅

1. **Từ khoá do nhiều người gán độc lập** trên một tập con — để báo cáo độ đồng thuận và
   biết trần thực tế của chỉ số Key-F1. Không có nó thì không biết 0,51 là gần trần hay còn xa.
2. **Một tập kiểm thử từ nguồn báo khác** (khác toà soạn, khác phong cách đặt tag) — để đo
   khả năng khái quát hoá. Hiện train/val/test cùng một nguồn nên mọi con số đều là in-domain.
3. **Giáo viên PLM đã fine-tune sẵn cho đúng phân phối này** — hiện phải tự fine-tune, tốn thêm một vòng huấn luyện trước khi chưng cất được.
4. **Nhãn từ khóa nằm trong nhãn nội dung tóm tắt** - hiện có một vài bài báo nhãn từ khóa có nằm trong tóm tắt nhưng đa số thì không có.

---

## 6. Đã có bộ dữ liệu công khai nào tương tự chưa?
*Tên bộ dữ liệu, hoặc `CHƯA BIẾT` — Bước 2 Claude sẽ tìm giúp.*

**Trả lời:** ❓ `CHƯA BIẾT`

Có một số ứng viên trong lĩnh vực tóm tắt tin tức tiếng Việt mà Claude **chưa xác minh**
trong phiên này (VNDS/vietnews, các bộ của VLSP). Sẽ tra cứu và đối chiếu ở Bước 2 rồi
ghi vào `E6_TAI_LIEU_THAM_KHAO.md`.

Việc này gắn trực tiếp với một rủi ro kỹ thuật: nếu bộ dữ liệu của ta trùng nguồn với
corpus mà một checkpoint ViT5 công khai đã fine-tune, thì dùng checkpoint đó làm giáo
viên là rò rỉ gián tiếp tập test. Đây là lý do phải trả lời được mục 2 ("ai quản lý,
nguồn nào") trước khi chọn giáo viên.

---

## ☑ Xác nhận

- [x] Tôi đã điền xong file này
- [x] Phần **Quyền sử dụng** tôi trả lời trung thực, không đoán

Ngày: ______

> *Claude để trống hai ô này. Ô thứ hai đặc biệt quan trọng: Claude đã ghi `CHƯA BIẾT`
> cho toàn bộ mục 4 thay vì đoán, nên chỉ bạn mới hoàn tất được.*
