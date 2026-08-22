# TN-03c — Giáo viên từ khoá dạng SINH (BARTpho), chạy lại cổng G1

**Lập ngày:** 2026-08-22 — **TRƯỚC KHI CHẠY**
**Người duyệt hướng:** người dùng, 2026-08-22 (chọn phương án "thử giáo viên sinh")

## Vì sao thí nghiệm này tồn tại

`TN-03` kết luận nhánh giáo viên từ khoá TRƯỢT cổng G1: đỉnh `0,3566` so với học sinh
`0,4397`, qua 5 cấu hình và 2 họ mô hình. Nhưng **cả 5 cấu hình đều là bộ gán nhãn BIOES**,
và `TN-00c` đo được BIOES bị chặn trên ở **57,5% Recall** bởi chính cách gắn nhãn của
corpus. XLM-R đạt `R 0,2696` = 47% của trần đó.

Bộ **sinh** không chịu trần ấy: trần của nó là 71,9% nếu chỉ dùng copy, 100% nếu tự do.
Câu hỏi chưa ai trả lời: dư địa đó có biến thành Key-F1 thật không?

**Thí nghiệm này trả lời HAI câu hỏi bằng một lần chạy:**
1. Có giáo viên từ khoá nào qua được cổng G1 không? (quyết định `B6`)
2. Sinh từ khoá có khả thi trên corpus này không? (quyết định kiến trúc học sinh)

Câu 2 có được là nhờ lập luận chặn: nếu một mô hình **400M đã tiền huấn luyện** mà sinh
từ khoá không vượt được `0,4397`, thì học sinh **35,83M** chắc chắn không. Đây là phép thử
rẻ hơn nhiều so với việc đổi kiến trúc học sinh rồi mới biết.

## Cấu hình

| | |
|---|---|
| Mô hình | `vinai/bartpho-syllable` (~400M) |
| Đầu vào | `content`, cắt ở 1024 token |
| Đầu ra | các cụm từ khoá nối bằng ` ; ` |
| Giải mã | beam 4, khử trùng lặp sau khi tách |
| Chấm điểm | `evaluate_keyphrase_lists` — **đúng hàm học sinh dùng** |
| Tập | huấn luyện `train`, chọn trên `val`. KHÔNG chạm `test` |
| Ngân sách | 5 epoch, `--patience 2` |

**Vì sao `-syllable` chứ không `-word`:** bản `-word` đòi tách từ bằng VnCoreNLP. `QD-009`
quy định lưới từ chung lấy từ văn bản thô, và `HC-007` đã ghi nhận tách từ riêng sẽ phá cơ
chế căn chỉnh. Chọn `-syllable` là để nhất quán, không phải tuỳ tiện.

**Rò rỉ dữ liệu:** BARTpho được tiền huấn luyện trên corpus tin tức tiếng Việt, nên bài
trong tập test của ta **có thể** nằm trong dữ liệu tiền huấn luyện của nó. `A1` §8 cấm dùng
checkpoint đã **fine-tune trên nhiệm vụ** với corpus chứa test (`vit5-*-vietnews-summarization`);
đây là chồng lấn ở mức **tiền huấn luyện**, cùng loại rủi ro mà ViT5 và XLM-R đã mang sẵn
và không tránh được. Ghi nhận, không coi là vi phạm. Phải nêu trong bài báo.

## Dự đoán ghi TRƯỚC

1. **Recall sẽ CAO hơn XLM-R** (`0,2696`), vì không còn trần 57,5%.
2. **Precision sẽ THẤP hơn XLM-R** (`0,5264`), vì khớp chuỗi chính xác không tha thứ cho
   một mô hình đang sinh tự do.
3. **Mô hình sẽ học phát ra `tin nóng`** cho nhiều bài, và điều đó sẽ **thổi phồng F1**.
   `tin nóng` chiếm 5,9% toàn bộ nhãn vàng (`TN-00d`).

Dự đoán 3 là lý do bắt buộc phải đo hai lần — xem dưới.

## Hai con số phải báo cáo, không phải một

| Chỉ số | Ý nghĩa |
|---|---|
| `Key-F1` đầy đủ | so trực tiếp với `0,4397` của học sinh |
| `Key-F1` **đã bỏ nhóm thẻ chuyên mục** | năng lực trích xuất thật |

Nhóm thẻ chuyên mục = top-10 chuỗi B2 của `TN-00d` (`tin nóng`, `ý kiến`, `tin`, `mỹ`,
`hồ sơ phá án`, `tp hcm`, `dân sinh`, `trung quốc`, `chiến sự nga – ukraine`,
`kinh tế việt nam`). Danh sách này chốt **từ train**, không nhìn val/test.

Nếu chỉ báo cáo con số đầu, ta lặp lại đúng lỗi `HC-005` đã bắt được ở lead-3.

## Ngưỡng ghi trước

| Kết quả trên `val` | Kết luận |
|---|---|
| `Key-F1 > 0,4397` | **QUA CỔNG G1.** Có hai giáo viên hợp lệ. Viết lại `B6` theo hướng cross-check đối xứng |
| `0,3566 < Key-F1 ≤ 0,4397` | **Trượt cổng, nhưng sinh CÓ dư địa.** Đủ căn cứ để xét đổi kiến trúc học sinh sang sinh — bàn tiếp, không tự quyết |
| `Key-F1 ≤ 0,3566` | **Sinh không mua được gì trên corpus này.** Lùi về phương án một giáo viên; học sinh GIỮ BIOES. Câu hỏi kiến trúc đóng lại |

Ba ngưỡng này chốt trước khi chạy. Không được sửa sau khi thấy số.

## Điều gì bác bỏ lập luận nền của thí nghiệm

Lập luận nền: "BIOES thua vì bị trần 57,5% chặn". Nếu BARTpho cũng cho Recall quanh
`0,27` **dù không chịu trần đó**, thì trần không phải nguyên nhân — nguyên nhân là bài
toán khó, và toàn bộ `HC-010` phải được đọc lại.

## Hạn chế biết trước

- Một seed. Cổng G1 là phép thử thô; nếu kết quả sát ngưỡng thì một seed không đủ phán xử.
- 5 epoch. `TN-03` cho thấy XLM-R bão hoà ở epoch 4, nhưng mô hình sinh có thể cần lâu hơn.
  Nếu đường cong còn dốc ở epoch 5, **không** được kết luận trần — phải chạy tiếp.
- `LOI-005` chưa sửa. Nếu phải resume, phải lưu `best`/patience/optimizer, hoặc lặp lại
  đúng lỗi cũ.

## Xử lý

- [ ] QUA CỔNG  - [ ] TRƯỢT, CÓ DƯ ĐỊA  - [ ] TRƯỢT HẲN

*(điền sau khi chạy)*
