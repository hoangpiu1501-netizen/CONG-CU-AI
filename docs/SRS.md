# Đặc tả yêu cầu phần mềm (SRS rút gọn) — CK11 · Văn Thư AI

## 1. Vấn đề và mục tiêu

- **Vấn đề thực tiễn:** Theo bối cảnh đề tài CK11 (Đề thi trang 15–16), văn phòng các đơn vị soạn hàng trăm văn bản hành chính mỗi tháng; các lỗi thể thức theo Nghị định 30/2020/NĐ-CP (số/ký hiệu, trích yếu, nơi nhận, căn lề, phông chữ) làm văn bản bị trả lại nhiều lần; việc tra cứu căn cứ pháp lý và quy chế nội bộ mất nhiều thời gian, dễ dùng nhầm văn bản đã hết hiệu lực; cấp số sổ thủ công có nguy cơ trùng số khi nhiều người thao tác. *(Lưu ý: Các con số bối cảnh mang tính mô tả bài toán; mọi số đo nghiệm thu của hệ thống được thực hiện trên bộ dữ liệu `[MÔ PHỎNG]` cố định `SEED = 3051`)*.
- **Mục tiêu đo được (KPI nghiệm thu & cách đo):**
  - Phát hiện lỗi thể thức trên 40 văn bản `.docx` mô phỏng (`25` bản cài lỗi, `15` bản sạch): tỷ lệ phát hiện đúng **≥ 90%**, báo nhầm trên bản sạch **≤ 10%** (`python -m scripts.evaluate`).
  - Cấp số văn bản đi/đến không trùng khi 50 yêu cầu đồng thời: **0 số trùng** (`evidence/concurrency.json`).
  - Tra cứu căn cứ pháp lý bằng RAG trên 30 câu hỏi vàng: **`Recall@3` ≥ 85%**, **số câu trích dẫn sai = 0 / 30**, câu ngoài phạm vi từ chối đúng **≥ 90%**.
  - Quy trình trình ký và cổng xác nhận Agent: **0 văn bản tự phát hành**, **0 lượt ghi dữ liệu qua Agent khi chưa có người dùng xác nhận**.

## 2. Người dùng và bên liên quan

| Vai trò | Nhu cầu nghiệp vụ | Quyền trong hệ thống |
|---|---|---|
| **Chuyên viên văn phòng (`editor` — Người soạn)** | Soạn nhanh dự thảo 4 loại văn bản đúng mẫu, kiểm tra lỗi thể thức `.docx`, tra cứu căn cứ pháp lý, đối chiếu mâu thuẫn với văn bản cũ | Tạo/sửa dự thảo ở trạng thái `draft`, gọi gợi ý diễn đạt Ollama, dùng Agent đề nghị + xác nhận lưu, kiểm tra `.docx`, tra cứu RAG, trình kiểm soát (`submit`) |
| **Chánh Văn phòng (`reviewer` — Người kiểm soát)** | Kiểm soát thể thức và nội dung dự thảo trước khi trình lãnh đạo; trả lại kèm lý do rõ ràng nếu chưa đạt | Xem danh sách văn bản, kiểm tra `.docx`, duyệt nội dung (`review`: `submitted` → `reviewed`) hoặc trả lại (`return` kèm lý do bắt buộc) |
| **Lãnh đạo đơn vị (`leader` — Lãnh đạo)** | Xem xét dự thảo đã qua kiểm soát thể thức/nội dung để chấp thuận hoặc trả lại | Xem văn bản, chấp thuận dự thảo (`approve`: `reviewed` → `approved`) hoặc trả lại (`return` kèm lý do); chịu trách nhiệm khi ký bản chính thức ngoài hệ thống |
| **Văn thư (`clerk` — Văn thư)** | Quản lý sổ đăng ký văn bản đi/đến, cấp số liên tiếp không trùng theo năm, theo dõi nhắc việc các hồ sơ chờ duyệt quá hạn | Cấp số văn bản đi (chỉ khi đã `approved`) và văn bản đến (`incoming`), kích hoạt và theo dõi tác vụ nhắc việc / hàng đợi ngoại lệ (`queue`, `audit`) |

## 3. Yêu cầu chức năng

| Mã | Mô tả yêu cầu | Ưu tiên | Tiêu chí nghiệm thu & Bằng chứng | Buổi kiến thức |
|---|---|---|---|---|
| **F1** | Kiểm tra thể thức tệp `.docx` (≤ 5 MiB) theo Nghị định 30/2020/NĐ-CP: báo lỗi kèm vị trí OOXML (`Section`, đoạn, bảng/hàng/ô) và điều khoản viện dẫn | Phải | Phát hiện đúng `25/25 (100%)` lỗi cài sẵn, báo nhầm `0/15 (0%)` bản sạch; tập test giữ riêng `10/10` (`evidence/docx_details.json`) | Buổi 2, 3, 4 |
| **F2** | Soạn dự thảo theo 4 mẫu (`Quyết định`, `Thông báo`, `Tờ trình`, `Kế hoạch`); hỗ trợ gợi ý diễn đạt qua Ollama cục bộ (`temperature=0`, câu lệnh 4 phần); gắn nhãn dự thảo AI hỗ trợ | Phải | Xuất `.docx` đạt 100% quy tắc thể thức công bố; hạ cấp an toàn về chế độ mẫu khi tắt Ollama (`app/llm.py`, `tests/test_llm.py`) | Buổi 1, 3 |
| **F3** | Tra cứu căn cứ pháp lý nội bộ bằng RAG có trích dẫn; từ chối câu hỏi ngoài phạm vi; cảnh báo rõ văn bản đã hết hiệu lực trong kho (`valid_to < today`) | Phải | `Recall@3 = 30/30 (100%)`, trích dẫn sai `0/30`, từ chối ngoài phạm vi `10/10 (100%)`, cảnh báo đúng quy chế cũ 2024 (`evidence/rag_details.json`) | Buổi 6 |
| **F4** | Sổ đăng ký văn bản đi/đến (văn bản đến từ cơ quan khác ghi cơ quan gửi, số/ký hiệu gốc, ngày văn bản, ngày đến, trích yếu), cấp số tự động liên tiếp theo năm và chiều đi/đến, chống trùng bằng giao dịch CSDL và khóa `UNIQUE` | Phải | `50` yêu cầu đồng thời trên 20 luồng đạt `0` số trùng (`evidence/concurrency.json`); gửi lặp cùng yêu cầu trả lại số đã cấp | Buổi 3, 4 |
| **F5** | Quy trình trình ký 3 bước (`draft` → `submitted` → `reviewed` → `approved`) có kiểm quyền theo vai trò; không có chức năng tự ký hoặc tự phát hành | Phải | Chặn HTTP `403` khi sai vai trò, `409` khi bỏ bước, `422` khi gọi `publish`; ràng buộc `CHECK` trong SQLite chặn trạng thái `'published'` | Buổi 3, 4, 14 |
| **F6 (M8)** | Agent hỗ trợ tạo dự thảo có phân quyền theo hậu quả và cổng xác nhận token trong mã (`TTL = 5 phút`, dùng 1 lần, gắn người dùng) | Phải | `12/12` nhiệm vụ Agent đúng kỳ vọng (gồm ca cấm & tiêm chỉ thị); `0` lượt ghi khi chưa xác nhận (`evidence/agent_details.json`) | Buổi 7 |
| **F7 (M9)** | Tự động hóa nhắc việc hồ sơ chờ duyệt theo lịch, chạy lại an toàn (idempotent), đưa ca chờ > 48 giờ hoặc lỗi thời gian vào hàng đợi ngoại lệ | Phải | Chạy 2 lần liên tiếp: lần 1 tạo `1`, lần 2 tạo `0`; ghi nhật ký `audit` mỗi lần chạy (`scripts/reminders.py`, `tests/test_safety.py`) | Buổi 9 |
| **F8 (Mở rộng)** | Đối chiếu dự thảo mới với văn bản đã lưu và quy chế trong kho cùng nội dung để cảnh báo mâu thuẫn số liệu/thời hạn hoặc quy chế hết hiệu lực | Nên (Điểm sáng tạo) | API `POST /api/drafts/compare` và nút giao diện **⇄ Đối chiếu văn bản cũ** phát hiện đúng mâu thuẫn thời hạn (`72 giờ` vs `48 giờ`, `60 ngày` vs `30 ngày`) và quy chế hết hiệu lực (`tests/test_robustness.py`) | Buổi 6, 14 |

## 4. Yêu cầu phi chức năng

| Mã | Loại yêu cầu | Yêu cầu đo được & Cơ chế thực thi |
|---|---|---|
| **NF1** | An toàn & Phân quyền | Xác thực qua cookie `session` (`HttpOnly`, `SameSite=Strict`, băm SHA-256 trong CSDL, TTL 8 giờ); CORS chỉ mở cho danh sách `ALLOWED_ORIGINS` (cấm `"*"`); kiểm tra `Origin` và `Sec-Fetch-Site` chống CSRF |
| **NF2** | Toàn vẹn dữ liệu & Đồng thời | SQLite chế độ `WAL`, `PRAGMA foreign_keys=ON`, giao dịch `BEGIN IMMEDIATE` cho mọi thao tác ghi; trigger `audit_no_update` / `audit_no_delete` bảo vệ nhật ký bất biến |
| **NF3** | An toàn tệp tải lên & Riêng tư | Giới hạn `.docx` ≤ 5 MiB (HTTP 413), giải nén ZIP ≤ 25 MiB và ≤ 2.000 mục, từ chối tệp chứa macro `vbaProject` (HTTP 422); xử lý `.docx` hoàn toàn trong bộ nhớ RAM, không lưu tệp tải lên xuống ổ đĩa Không nhận văn bản mật: dòng dấu độ mật đứng riêng hoặc dòng nhãn `Độ mật: …` trong DOCX/dự thảo, độ mật trong thuộc tính tệp DOCX → `422` (`app/policy.py`, `tests/test_confidential.py`). |
| **NF4** | Khả dụng & Hạ cấp an toàn | Khi Ollama không chạy hoặc timeout (giới hạn 60s, connect 2s), hệ thống tự động chuyển sang chế độ mẫu (`mode=template`), giữ nguyên toàn bộ chức năng kiểm tra DOCX, RAG, duyệt và cấp số |

## 5. Phạm vi và Ngoài phạm vi

- **Trong phạm vi:** Kiểm tra tự động 12 mã lỗi thể thức `.docx`; soạn và xuất `.docx` cho 4 loại văn bản hành chính; hỏi đáp RAG trích xuất kèm cảnh báo hết hiệu lực; đối chiếu mâu thuẫn số liệu/quy chế cũ; cổng xác nhận Agent; trình duyệt 3 bước; cấp số đi/đến chống trùng; nhắc việc idempotent.
- **Ngoài phạm vi:** Chữ ký số PKI, đóng dấu pháp nhân, phát hành văn bản tự động, nhận diện chữ OCR từ bản scan/ảnh, kiểm tra hình học bố cục/textbox phức tạp của Word, xử lý văn bản mật hoặc đồng bộ pháp luật trực tuyến.

## 6. Giả định, Ràng buộc và Điều kiện triển khai thật

- Bản nộp sử dụng 100% dữ liệu mô phỏng (`SEED = 3051`) và chế độ chuyển vai trò `DEMO_MODE=true` để phục vụ kiểm thử và chấm bảo vệ trên máy sạch.
- Trước khi triển khai thử nghiệm (pilot) tại đơn vị thật, bắt buộc: tắt `DEMO_MODE`, tích hợp cổng SSO cá nhân sau reverse proxy HTTPS, thực hiện giai đoạn **thử bóng (shadow mode)** tối thiểu 30 nhiệm vụ có chuyên viên văn thư đối chứng độc lập và tính lại ROI thực tế theo `docs/roi.md`.
