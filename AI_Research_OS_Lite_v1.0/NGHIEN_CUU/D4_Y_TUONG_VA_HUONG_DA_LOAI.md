> **🟨 D — TRÍ NHỚ** · Claude ghi, bạn xác nhận · **KHÔNG ĐƯỢC XOÁ** · Chỉ thêm mới, không sửa mục cũ

# D4 — Ý TƯỞNG VÀ HƯỚNG ĐÃ LOẠI

Hai loại nội dung trong cùng một file, vì chúng là **cùng một thứ ở hai thời điểm**:
một ý tưởng trước và sau khi được quyết định.

Giá trị lớn nhất của file này: ngăn cùng một ý tưởng được đề xuất lại mỗi ba tháng.

---

## Bảng tổng hợp

| Mã | Ý tưởng | Trạng thái | Ngày | Lý do / điều kiện quay lại |
|---|---|---|---|---|
| YT-01 | **Tầng 0: hai giáo viên kiểm chéo nhau + đồng thuận bổ khuyết nhãn**, trước khi chưng cất | **ĐANG ĐỀ XUẤT** | 2026-08-21 | Chờ kết quả TN-03 (XLM-R). Xem chi tiết bên dưới |
| YT-02 | Đổi giáo viên từ khoá từ **gán nhãn** sang **sinh** từ khoá | **ĐÃ LOẠI** | 2026-08-21 | Học sinh là CRF nên không biểu đạt được cụm ngoài văn bản → tri thức thêm không truyền được. Quay lại nếu học sinh đổi kiến trúc |
| YT-03 | Dùng ChatGPT / Gemini làm hai mô hình kiểm chéo | **ĐÃ LOẠI** | 2026-08-21 | `A3` §6 cấm API trả phí; 65.042 lượt gọi; và phải gửi 32.521 bài ra máy chủ ngoài (`A2` §4) |
| YT-04 | Một giáo viên làm **cả hai** nhiệm vụ (ViT5 dạy cả tóm tắt lẫn từ khoá) | **ĐÃ LOẠI** | 2026-08-21 | Quyết định của người dùng: còn một giáo viên thì kiểm chéo mất nghĩa và `QD-008` mất căn cứ |

---

## YT-01 — Tầng 0: kiểm chéo hai giáo viên + đồng thuận bổ khuyết nhãn

**Ngày** 2026-08-21 · **Nguồn** ý tưởng của người dùng · **Trạng thái** ĐANG ĐỀ XUẤT ·
**Liên quan** `QD-008`, `TN-00b`, `HC-001`, `HC-004`, `HC-009`

### Ý tưởng

Chèn một tầng **trước** toàn bộ pipeline chưng cất: để hai giáo viên kiểm tra chéo nhau
trên cùng dữ liệu, từ đó (a) biết giáo viên nào mạnh ở nhiệm vụ nào, và (b) dùng phần hai
bên **đồng thuận** để bổ khuyết nhãn vàng còn thiếu.

### Ràng buộc thiết kế do người dùng chốt

> **Mỗi giáo viên làm ĐÚNG MỘT nhiệm vụ.** Không dùng một giáo viên cho cả hai — nếu vậy
> thì kiểm chéo mất nghĩa và `QD-008` mất căn cứ. *(Đây là lý do `YT-04` bị loại.)*

### Trở ngại cấu trúc, và cách gỡ

Hai giáo viên hiện tại **không đối xứng**:

| | Tóm tắt | Từ khoá |
|---|---|---|
| ViT5 (seq2seq) | ✅ R-L 0,3842 | ⬜ làm được nhưng chưa đo |
| XLM-R + CRF (chỉ encoder) | ❌ **không sinh được văn bản** | ✅ Key-F1 0,3566 |

Ô "XLM-R × tóm tắt" bị chặn cứng bởi kiến trúc. Ép nó làm tóm tắt trích rút thì rơi vào
`HC-005`/`HC-008` — trích rút chính là chép, mà lead-3 không học gì đã đạt R-L 0,2988.

**Cách gỡ, và nó không cần mô hình mới nào.** Hai giáo viên khác nhiệm vụ vẫn kiểm chéo
được, vì cả hai đều sinh ra **độ nổi bật mức từ trên cùng một lưới từ** (`QD-009`). ViT5
không cần biết trích từ khoá — nó chỉ cần **chấm điểm** cho cụm mà XLM-R đề xuất:

```
XLM-R + CRF  →  đề xuất cụm ứng viên (có vị trí trong văn bản)
ViT5         →  m_sum trên đúng các vị trí đó  →  phiếu bầu
đồng thuận   =  XLM-R đề xuất  ∧  ViT5 chấm cao
```

Giữ nguyên "mỗi giáo viên một nhiệm vụ", giữ nguyên `QD-009`, và **chính là `QD-008` áp ở
tầng dữ liệu thay vì tầng đặc trưng**. Một nguyên lý, hai tầng — điểm mạnh khi viết bài.

### Cơ sở định lượng: nhãn vàng chắc chắn thiếu

`TN-00b` đo được **46,1% từ khoá vàng không tồn tại trong bài** dưới dạng dãy từ liên tiếp,
và `HC-004` ghi nhãn do biên tập viên viết cho mục đích **xuất bản**, không phải gán nhãn
cho bài toán này. Nhãn vừa chứa cụm không có trong bài, vừa **bỏ sót** cụm đúng có trong
bài. Chiều thứ hai là chiều mà `YT-01` nhắm tới.

### Cách đánh giá trên nhãn vàng — CHE NHÃN ĐỂ ĐO

Đây là chỗ khó nhất: ta muốn chứng minh *"cụm này đúng dù nhãn vàng không có"*, mà thước
đo duy nhất lại chính là nhãn vàng. Vòng luẩn quẩn.

**Cách thoát, không cần gán nhãn thủ công:**

> Lấy ngẫu nhiên **30% từ khoá vàng của mỗi bài và giấu đi**. Cho hai giáo viên chạy trên
> phần còn lại. Rồi hỏi: trong số cụm mà **cả hai cùng đề xuất** và **không nằm trong 70%
> còn lại**, bao nhiêu phần trăm rơi trúng vào **30% đã giấu**?

Tỷ lệ đó là **ước lượng tự động cho độ chính xác của nhãn giả**. Nếu đồng thuận khôi phục
được nhãn đã giấu ở tỷ lệ cao, đó là bằng chứng rằng các cụm "đồng thuận ngoài nhãn" khác
cũng có khả năng đúng.

**Bốn con số phải báo cáo cạnh nhau — thiếu một cái là kết luận không đứng:**

| # | Đại lượng | Chặn điều gì |
|---|---|---|
| 1 | Tỷ lệ khôi phục nhãn đã giấu, bằng **đồng thuận** | Đại lượng chính |
| 2 | Cùng đại lượng, bằng **từng giáo viên riêng lẻ** | **Nếu đồng thuận không hơn một mình thì cả ý tưởng kiểm chéo sụp** |
| 3 | Cùng đại lượng, trên **tập cụm ngẫu nhiên** cùng phân bố độ dài | Chặn khả năng số cao chỉ vì đoán bừa nhiều |
| 4 | Số cụm đề xuất trung bình mỗi bài | Chặn việc "khôi phục tốt" đạt được bằng cách đề xuất tràn lan |

**Chỉ giấu nhãn KHỚP ĐƯỢC vào văn bản.** Giấu một cụm vốn không tồn tại trong bài thì
không giáo viên nào khôi phục được, và tỷ lệ sẽ bị kéo xuống một cách vô nghĩa. Dùng
`measure_label_coverage.py` để lọc trước.

**Phép đo cuối cùng, quan trọng nhất:** huấn luyện lại giáo viên trên **nhãn gốc + nhãn
giả**, rồi đo trên **nhãn gốc nguyên vẹn của `val`**. Key-F1 tăng thì nhãn giả có ích thật;
giảm thì nhãn giả chỉ là thiên kiến của mô hình được đóng gói lại — **và điều đó cũng phải
báo cáo, không được giấu**.

### Cách tạo nhãn giả — ghi chi tiết để không quên

1. Chạy giáo viên từ khoá trên `train`, lấy **mọi cụm ứng viên** kèm điểm tin cậy (xác
   suất khác `O`, đã có ở `extract_probs`).
2. Chạy giáo viên tóm tắt, lấy `m_sum` mức từ (**đã có sẵn** trong cache `sum`).
3. Với mỗi cụm ứng viên, tính điểm ViT5 = **trung bình `m_sum`** trên các từ của cụm.
4. **Đồng thuận** = cụm nằm trên ngưỡng của **cả hai**. Ngưỡng chọn trên `val`, không
   phải `test` (`QD-014`).
5. Bỏ cụm đã có trong nhãn vàng → còn lại là **ứng viên nhãn thiếu**.
6. Gán nhãn BIOES cho các cụm này ở đúng vị trí đã khớp, gộp vào nhãn gốc.

**Rủi ro phải lường trước:** nhãn giả mang thiên kiến của giáo viên. Nếu học sinh cuối
cùng được đánh giá trên nhãn vàng gốc mà lại huấn luyện trên nhãn mở rộng, kết quả có thể
**tụt**. Bắt buộc báo cáo cả hai cách đo.

**Rủi ro thứ hai:** thêm một tầng làm bài báo phình thành hai đóng góp. Tạp chí thường
thích một đóng góp được chứng minh kỹ hơn hai đóng góp mỗi cái nửa vời.

### Điều kiện để chuyển sang ĐÃ NHẬN

Làm **một việc trước, một mình nó**: đo ViT5 làm giáo viên từ khoá mạnh cỡ nào (~3–4 giờ
GPU). Kết quả của nó quyết định ba việc còn lại có ý nghĩa hay không:

| Kết quả | Định tuyến | Hệ quả |
|---|---|---|
| ViT5 > 0,4397 | ViT5 dạy cả hai | Cổng G1 qua **nhưng mất `QD-008`** — người dùng đã loại (`YT-04`) |
| 0,3566 < ViT5 < 0,4397 | XLM-R vẫn dạy từ khoá | ViT5 có mang tín hiệu từ khoá → **hợp nhất hai nguồn**, đúng hướng `YT-01` |
| ViT5 < 0,3566 | giữ nguyên | ViT5 không mang tín hiệu từ khoá → **`QD-008` mất một phần cơ sở**, phải xem lại |

---

> Trạng thái **ĐANG ĐỀ XUẤT** không phải chỗ dừng lâu dài. Ý tưởng để nguyên trạng
> thái này quá 2 tháng sẽ được đề xuất lại bởi ai đó, kể cả chính bạn.

---

## YT-XXX — <tên ý tưởng>

**Ý tưởng là gì** — 2–4 câu, viết cho người không có mặt lúc nảy ra ý

**Vì sao có thể hiệu quả** — cơ chế, hoặc dẫn `TL-xx`

**Điều gì phải đúng thì ý tưởng mới chạy** — đây là thứ rẻ nhất để kiểm tra trước

**Cách kiểm chứng rẻ nhất** — thí nghiệm nhỏ nhất cho tín hiệu thật + ước tính chi phí

**Kết luận**

| Mục | Nội dung |
|---|---|
| Trạng thái | |
| Ngày | |
| Người quyết định | |

### Nếu ĐÃ LOẠI — lý do cụ thể *(bắt buộc)*

> "Chưa làm bây giờ" là **TẠM GÁC**, không phải ĐÃ LOẠI.
> Loại mà không ghi lý do thì ý tưởng sẽ quay lại mãi mãi.

### Nếu TẠM GÁC — điều kiện quay lại
*Sự kiện quan sát được: có thêm dữ liệu, có GPU mới, một hướng khác cho kết quả…*

---

---

## `YT-01` — CẬP NHẬT 2026-08-22: lỗi thiết kế đã thừa nhận

Người dùng chỉ ra: *"ViT5 không cần trích từ khoá — nó chỉ cần chấm điểm cho cụm XLM-R
đề xuất, nhưng không có ngược lại XLM-R chấm chi ViT5."*

**Đúng, và chiều ngược không thể tồn tại.** ViT5 là mô hình sinh nên gán được xác suất cho
bất kỳ chuỗi chữ nào có điều kiện là bài báo, kể cả một cụm từ khoá. XLM-R+CRF xuất phân bố
BIOES trên **các từ của bài gốc**; bản tóm tắt là văn bản mới, không phải một cách gán nhãn
cho bài gốc — nên không có gì để XLM-R chấm.

Tín hiệu ngược khả dĩ duy nhất là "độ phủ từ khoá" (các từ XLM-R gán xác suất cao có xuất
hiện trong bản tóm tắt không). Nó **tệ hơn là không có**: nó thưởng cho bản tóm tắt chép
lại nhiều từ nổi bật — đúng cái bẫy `HC-005` đã đo được ở lead-3.

Vậy `YT-01` như đã mô tả **không phải cross-check, mà là bộ lọc một chiều**. Gọi nó là
"hai giáo viên học lẫn nhau" là nói quá.

**Nguyên nhân gốc — hai ràng buộc của dự án mâu thuẫn nhau:**

| Ràng buộc | Hệ quả |
|---|---|
| "Mỗi giáo viên một nhiệm vụ" (lý do loại `YT-04`) | không có năng lực chồng lấn |
| "Hai giáo viên học lẫn nhau" (`YT-01`) | **đòi** năng lực chồng lấn |

Học lẫn nhau đòi hỏi mỗi bên nói được điều gì đó về nhiệm vụ của bên kia. Không thể có cả
hai ở dạng thuần tuý. Lối ra duy nhất: nhiệm vụ **chính** riêng biệt, năng lực **phụ**
chồng lấn — nghĩa là giáo viên từ khoá phải là mô hình **sinh** thì mới chấm được văn bản.
Điều đó nối trực tiếp sang câu hỏi có đổi đầu từ khoá của học sinh sang sinh hay không.

**Trạng thái:** GIỮ nhưng phải viết lại. Không được mô tả là cross-check đối xứng.

### `YT-01` — ĐÍNH CHÍNH 2026-08-22 (cùng ngày, sau khi người dùng làm rõ)

Mục ngay trên kết luận hai ràng buộc của người dùng **mâu thuẫn không gỡ được**. Kết luận
đó **SAI**, và phần bảng "Nguyên nhân gốc" phải đọc kèm đính chính này.

Phân tích cơ chế thì đúng: học chéo đòi hỏi năng lực chồng lấn. Cái sai là tôi giả định
ràng buộc "mỗi giáo viên một nhiệm vụ" áp dụng **mọi lúc**. Người dùng tách nó theo **thời
gian**:

| | Stage 1 (học chéo) | Stage 2 (chưng cất) |
|---|---|---|
| Mỗi giáo viên làm | **cả hai** nhiệm vụ | **một** nhiệm vụ |
| Chồng lấn | có → chấm chéo được | không cần |

Ràng buộc "mỗi giáo viên một nhiệm vụ" áp cho lúc chưng cất, không áp cho lúc học chéo.
Không có mâu thuẫn nào.

**`YT-01` được KHÔI PHỤC hoàn toàn**, không còn là "bộ lọc một chiều". Với hai giáo viên
đều là seq2seq (ViT5 + BARTpho), phép chấm chéo đối xứng ở **cả hai** nhiệm vụ. Xem
`B6_PHUONG_PHAP_DE_XUAT_v2_DE_XUAT.md` §3.

**Bài học cho người viết:** khi người dùng nêu hai ràng buộc trông như mâu thuẫn, hỏi xem
chúng có áp cùng một lúc không **trước khi** kết luận là mâu thuẫn. Ở đây tôi đã ghi hẳn
một bảng "nguyên nhân gốc" cho một mâu thuẫn không tồn tại.
