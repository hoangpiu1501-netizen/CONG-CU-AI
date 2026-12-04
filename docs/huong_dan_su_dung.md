# Hướng dẫn sử dụng (dành cho người dùng cuối — CK11)

Tài liệu hướng dẫn từng chức năng theo đúng cấu trúc: **Mục đích → Các bước thao tác (kèm ảnh chụp màn hình) → Thông báo lỗi thường gặp và cách xử lý**.

---

## 1. Đăng nhập, Tổng quan và Chuyển vai trò

- **Mục đích:** Truy cập không gian làm việc theo 4 vai trò nghiệp vụ (`Người soạn`, `Người kiểm soát`, `Lãnh đạo`, `Văn thư`) và theo dõi số liệu tổng quan của đơn vị.
- **Các bước thao tác:**
  1. Khởi động ứng dụng theo 3 lệnh trong `README.md` và mở trình duyệt tại `http://127.0.0.1:8000`.
  2. Chọn vai trò làm việc và bấm **Vào bản demo →**.
  3. Tại màn hình **Tổng quan**, xem 4 thẻ số liệu (`Tổng văn bản`, `Đang chờ duyệt`, `Lượt kiểm tra`, `Đã đăng ký sổ`), danh sách văn bản gần đây hoặc chọn nhanh 1 trong 4 mẫu văn bản.
  4. Dùng menu chọn vai trò ở góc phải phía trên để chuyển nhanh giữa `Người soạn`, `Người kiểm soát`, `Lãnh đạo`, `Văn thư` khi trình diễn luồng duyệt.

![Màn hình Tổng quan Văn Thư AI](../evidence/ui-overview.png)

---

## 2. Soạn dự thảo, Gợi ý diễn đạt (M1), Đối chiếu mâu thuẫn và Cổng xác nhận Agent (M8)

- **Mục đích:** Soạn dự thảo theo 4 mẫu chuẩn (`Quyết định`, `Thông báo`, `Tờ trình`, `Kế hoạch`), nhận gợi ý diễn đạt từ Ollama cục bộ, kiểm tra mâu thuẫn với văn bản/quy chế cũ và lưu dự thảo an toàn.
- **Các bước thao tác:**
  1. Ở thanh điều hướng bên trái, chọn **Soạn dự thảo** (vai trò `Người soạn`).
  2. Chọn **Loại văn bản**, nhập **Ngày dự kiến**, **Trích yếu**, **Cơ quan ban hành**, **Địa danh**, **Chức vụ người ký**, **Nơi nhận** và **Nội dung cần soạn**. Khung **Bản xem trước** bên phải cập nhật tức thời kèm nhãn `DỰ THẢO DO AI HỖ TRỢ · CHƯA KÝ, CHƯA PHÁT HÀNH`.
  3. *(Tùy chọn)* Bấm **✦ Gợi ý diễn đạt**: nếu Ollama sẵn sàng, nội dung gợi ý được điền vào ô soạn thảo để bạn rà soát; nếu không có Ollama, hệ thống báo rõ chế độ mẫu và giữ nguyên nội dung của bạn.
  4. *(Tùy chọn — Điểm sáng tạo)* Bấm **⇄ Đối chiếu văn bản cũ**: hệ thống đối chiếu dự thảo đang soạn với các văn bản đã lưu và quy chế trong kho để cảnh báo nếu có chênh lệch số liệu/thời hạn (ví dụ `72 giờ` so với `48 giờ`) hoặc trùng với quy chế đã hết hiệu lực.
  5. Để lưu trực tiếp, bấm **Lưu dự thảo →**. Để thử cổng xác nhận Agent (M8), bấm **Agent đề nghị lưu**, kiểm tra toàn bộ JSON dữ liệu trong hộp thoại xác nhận, rồi bấm **Tôi đã kiểm tra · Xác nhận lưu** trong vòng 5 phút.

---

## 3. Kiểm tra thể thức tệp `.docx` theo Nghị định 30/2020/NĐ-CP (F1)

- **Mục đích:** Phát hiện lỗi thể thức trên tệp `.docx` (tối đa 5 MiB) kèm vị trí cụ thể trong cấu trúc OOXML (`Section`, `đoạn`, `bảng/hàng/ô`) và điều khoản viện dẫn Phụ lục I Nghị định 30/2020/NĐ-CP.
- **Các bước thao tác:**
  1. Chọn mục **Kiểm tra thể thức** ở thanh bên trái.
  2. **Cách 1 (Dùng mẫu có sẵn):** Trong khung *Thử với dữ liệu mẫu (40 DOCX)*, chọn một mẫu (ví dụ `VB001 · Quyết định · Có lỗi cài sẵn`) và bấm **Kiểm tra mẫu** (hoặc **Tải DOCX ↓** để mở xem trên Word).
  3. **Cách 2 (Tải tệp của bạn):** Chọn tệp `.docx` từ máy tính trong khung tải tệp và bấm **✓ Kiểm tra thể thức**.
  4. Xem danh sách lỗi phát hiện được: mỗi thẻ lỗi hiển thị vị trí (`Section 1 · MARGIN_LEFT`), mô tả chi tiết (`Lề trái: 18.0 mm; yêu cầu 30–35 mm`) và liên kết mở trực tiếp văn bản Nghị định 30 gốc.

![Màn hình Kiểm tra thể thức DOCX](../evidence/ui-check.png)

---

## 4. Tra cứu căn cứ pháp lý và Cảnh báo hết hiệu lực (F3 / M7)

- **Mục đích:** Hỏi đáp nhanh quy định thể thức Nghị định 30 và quy chế nội bộ, kèm trích dẫn điều khoản và cảnh báo rõ khi tài liệu liên quan đã hết hiệu lực.
- **Các bước thao tác:**
  1. Chọn mục **Tra cứu căn cứ** ở thanh bên trái.
  2. Nhập câu hỏi vào ô tìm kiếm hoặc bấm vào các thẻ gợi ý:
     - `"Lề trái văn bản bao nhiêu mm?"` → Trả lời trích xuất kèm nguồn `NĐ 30/2020/NĐ-CP, Phụ lục I, Phần I, I.3`.
     - `"Quy chế cũ 2024 hạn duyệt 72 giờ"` → Hiển thị hộp cảnh báo màu vàng: *Quy chế cũ 2024 hạn duyệt 72 giờ: hết hiệu lực theo metadata kho từ 2025-12-31*.
     - Câu hỏi ngoài phạm vi (ví dụ `"Cách nấu phở bò ngon?"`) → Hệ thống trả câu từ chối cố định và yêu cầu chuyển chuyên viên văn thư.

![Màn hình Tra cứu căn cứ pháp lý RAG](../evidence/ui-rag.png)

---

## 5. Trình duyệt 3 bước, Ghi sổ văn bản đi/đến (F4, F5) và Nhắc việc tự động (M9)

- **Mục đích:** Thực hiện quy trình kiểm soát và phê duyệt văn bản có phân quyền chặt chẽ (`Dự thảo` → `Chờ kiểm soát` → `Chờ lãnh đạo` → `Đã chấp thuận`), cấp số sổ đăng ký không trùng và chạy nhắc việc tự động.
- **Các bước thao tác:**
  1. Vào mục **Trình duyệt**:
     - Ở vai trò `Người soạn`: bấm **Mở văn bản ↗** trên dự thảo → bấm **Trình kiểm soát →** (trạng thái chuyển sang `Chờ kiểm soát`).
     - Chuyển góc phải sang vai trò `Người kiểm soát`: mở văn bản → bấm **Duyệt nội dung →** (hoặc **Trả lại** kèm lý do bắt buộc).
     - Chuyển góc phải sang vai trò `Lãnh đạo`: mở văn bản → bấm **Chấp thuận dự thảo →** (trạng thái chuyển sang `Đã chấp thuận`). Có thể bấm **Tải DOCX ↓** bất kỳ lúc nào (tệp luôn giữ nhãn dự thảo, không tự phát hành).
  2. Chuyển góc phải sang vai trò `Văn thư` → vào mục **Sổ văn bản**:
     - Chọn văn bản đã được chấp thuận, chọn chiều **Văn bản đi (cần chấp thuận)** hoặc **Văn bản đến (ghi nhận)**, rồi bấm **Cấp số & ghi sổ**.
     - **Văn bản đến từ cơ quan khác:** ở khung **Ghi sổ văn bản đến từ cơ quan khác**, nhập **Cơ quan gửi**, **Số, ký hiệu gốc**, **Ngày văn bản**, **Ngày đến**, **Trích yếu** rồi bấm **Cấp số đến & ghi sổ**. Ngày đến không được trước ngày văn bản; trích yếu là dấu độ mật bị từ chối. Ghi lại cùng cơ quan gửi, số/ký hiệu và ngày văn bản trả về số đến đã cấp.
     - Bảng **Văn bản đã đăng ký** hiển thị số đăng ký dạng `001/2026`. Nếu bấm cấp số lặp lại cho cùng văn bản và chiều, hệ thống trả lại đúng số đã cấp, không sinh số trùng.
  3. Vào mục **Nhật ký & nhắc việc**:
     - Bấm **↻ Chạy nhắc việc** (vai trò `Văn thư`) để quét các văn bản đang chờ duyệt. Bấm lần 2 liên tiếp sẽ báo `Tạo 0 nhắc việc mới` (chạy lại an toàn).
     - Xem **Biểu đồ phân bố trạng thái** (trục từ 0, ghi rõ `n`), **Hàng đợi nhắc việc** và **Nhật ký hoạt động** (200 mục gần nhất).

![Màn hình Sổ văn bản đi và đến](../evidence/ui-registry.png)

![Giao diện tương thích màn hình di động](../evidence/ui-mobile.png)

---

## 6. Thông báo lỗi thường gặp và Cách xử lý

| Mã / Thông báo lỗi trên giao diện | Nguyên nhân | Cách xử lý |
|---|---|---|
| `401 — Vui lòng đăng nhập` / `Thông tin đăng nhập không đúng` | Phiên đăng nhập đã hết hạn (quá 8 giờ), đã đăng xuất, hoặc nhập sai mật khẩu khi tắt `DEMO_MODE` | Chọn lại vai trò và bấm **Vào bản demo →** (hoặc đăng nhập lại bằng mật khẩu đúng trong biến môi trường) |
| `403 — Vai trò không có quyền thao tác` / `Vai trò không được thực hiện bước này` | Đang ở vai trò không khớp với thao tác (ví dụ: dùng vai trò `Lãnh đạo` để tạo dự thảo, hoặc dùng `Người soạn` để duyệt/cấp số) | Chuyển đúng vai trò ở menu góc trên bên phải (`Người soạn` → `Người kiểm soát` → `Lãnh đạo` → `Văn thư`) |
| `403 — Đề nghị không thuộc người xác nhận` | Token xác nhận Agent được tạo bởi người dùng khác với người đang bấm xác nhận | Đăng nhập lại đúng tài khoản `Người soạn` đã tạo đề nghị hoặc tạo đề nghị mới |
| `409 — Không đúng thứ tự duyệt` / `Văn bản đi chưa được duyệt đầy đủ` | Cố bỏ qua bước `Người kiểm soát` để `Lãnh đạo` duyệt ngay, hoặc cố cấp số văn bản đi khi chưa ở trạng thái `Đã chấp thuận` | Thực hiện tuần tự đủ 3 bước: `Trình kiểm soát` → `Duyệt nội dung` → `Chấp thuận dự thảo` trước khi cấp số văn bản đi |
| `409 — Đề nghị đã dùng, hết hạn hoặc không tồn tại` | Bấm xác nhận lưu Agent quá 5 phút sau khi đề nghị, hoặc token đã được xác nhận trước đó | Đóng hộp thoại và bấm lại **Agent đề nghị lưu** để lấy token xác nhận mới |
| `413 — Giới hạn 5 MiB mỗi tệp` | Tệp `.docx` tải lên để kiểm tra thể thức vượt quá 5 MiB | Giảm dung lượng ảnh nhúng trong tệp `.docx` xuống dưới 5 MiB rồi tải lên lại |
| `422 — Chỉ nhận tệp .docx` / `DOCX không hợp lệ hoặc vượt giới hạn an toàn` / `Cần ghi lý do trả lại` | Tải lên tệp không phải `.docx` chuẩn OOXML, tệp chứa macro VBA (`vbaProject`), giải nén vượt 25 MiB, hoặc bấm trả lại văn bản nhưng để trống lý do | Lưu lại tệp dưới định dạng Word `.docx` chuẩn (không macro); điền đầy đủ các trường bắt buộc và lý do khi trả lại |
| `422 — Hệ thống không nhận văn bản mật (có dấu chỉ độ mật)…` | Tệp hoặc nội dung dự thảo có dòng `MẬT`, `TỐI MẬT` hoặc `TUYỆT MẬT` đứng riêng, dòng nhãn như `Độ mật: Tối mật`, hoặc thuộc tính tệp (File → Info → Properties) ghi độ mật | Không đưa văn bản mật vào hệ thống; xử lý theo quy trình bảo vệ bí mật nhà nước của đơn vị. Nếu đó chỉ là cách diễn đạt (ví dụ "bảo vệ bí mật nhà nước"), đừng để chữ "Mật" đứng riêng một dòng |
| `Ollama chưa sẵn sàng. Đã chuyển sang mẫu và giữ nguyên nội dung đầu vào.` | Chưa bật dịch vụ Ollama tại `127.0.0.1:11434` hoặc đang đặt `LLM_MODE=offline` | Bạn vẫn tiếp tục soạn, lưu, kiểm tra DOCX, tra cứu RAG và duyệt bình thường; nếu muốn dùng LLM sinh câu chữ, chạy `ollama pull qwen2.5:3b` và bật Ollama |
