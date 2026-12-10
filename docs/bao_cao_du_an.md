# BÁO CÁO DỰ ÁN NHÓM CUỐI KỲ

## Thông tin chung

| Mục | Nội dung |
|---|---|
| Học phần | CSE3051 – Các công cụ trong AI |
| Giảng viên | TS. Nguyễn Văn Tánh |
| Đề tài | CK11 – Trợ lý soạn thảo và kiểm tra thể thức văn bản hành chính (Văn Thư AI) |
| Độ khó | ★★★ – Buổi liên quan 6, 1, 4, 14 |
| Thành phần kỹ thuật | M1–M6 (bắt buộc) + M7 RAG, M8 Agent, M9 Tự động hóa |
| Mã nguồn | Kho Git của nhóm; chạy bằng 3 lệnh theo `README.md` |

| Họ và tên | MSSV | Vai trò |
|---|---|---|
| Nguyễn Minh Đức | 23110158 | Trưởng nhóm (PM) & QA / Quản trị rủi ro |
| Nguyễn Hữu Huy Hoàng | 23110339 | Kỹ sư Backend & AI / Dữ liệu |
| Cao Vũ Khương Duy | 23110163 | Kỹ sư Giao diện & Truyền thông |

Mọi số đo trong báo cáo được đo trên bộ dữ liệu mô phỏng cố định `SEED=3051` và tái lập được bằng các lệnh ở Phụ lục A. Không suy rộng thành độ chính xác trên văn bản thật của đơn vị.

## 1. Giới thiệu

### 1.1. Bối cảnh và vấn đề

Văn phòng các đơn vị soạn hàng trăm văn bản mỗi tháng. Lỗi thể thức theo Nghị định 30/2020/NĐ-CP (số, ký hiệu, trích yếu, nơi nhận, căn lề, phông chữ) làm văn bản bị trả lại; việc tra cứu căn cứ pháp lý nội bộ mất thời gian và dễ viện dẫn nhầm văn bản đã hết hiệu lực. Cấp số văn bản thủ công có nguy cơ trùng số khi nhiều người cùng ghi sổ.

### 1.2. Người dùng và bên liên quan

- Chuyên viên văn phòng (vai trò `editor`): soạn dự thảo, chịu trách nhiệm nội dung.
- Chánh Văn phòng (vai trò `reviewer`): kiểm soát thể thức và nội dung.
- Lãnh đạo (vai trò `leader`): duyệt và ký văn bản – AI không ký thay.
- Văn thư (vai trò `clerk`): cấp số, ghi sổ văn bản đi/đến.

### 1.3. Mục tiêu

Xây dựng hệ thống web chạy cục bộ giúp: (1) kiểm tra thể thức tệp `.docx` và chỉ ra vị trí lỗi kèm điều khoản viện dẫn; (2) soạn dự thảo 4 loại văn bản từ thông tin đầu vào; (3) tra cứu căn cứ pháp lý nội bộ có trích dẫn và cảnh báo văn bản hết hiệu lực; (4) cấp số sổ đi/đến không trùng kể cả khi đồng thời; (5) trình ký nhiều bước, không bao giờ tự phát hành.

## 2. Yêu cầu và chỉ số nghiệm thu

### 2.1. Yêu cầu chức năng

| Mã | Yêu cầu | Cách đáp ứng |
|---|---|---|
| F1 | Kiểm tra thể thức `.docx` theo NĐ 30/2020/NĐ-CP, báo lỗi kèm vị trí và điều khoản | Đọc OOXML trong bộ nhớ, 12 mã lỗi (khổ giấy, 4 lề, phông, quốc hiệu, tiêu ngữ, số/ký hiệu, ngày tháng, tên loại, nơi nhận…), mỗi lỗi có vị trí đoạn và điều khoản Phụ lục I |
| F2 | Soạn dự thảo theo mẫu Quyết định, Thông báo, Tờ trình, Kế hoạch | Khung nội dung riêng cho từng loại; xuất `.docx` luôn gắn nhãn "Dự thảo do AI hỗ trợ"; người soạn chịu trách nhiệm nội dung |
| F3 | Tra cứu căn cứ pháp lý nội bộ bằng RAG có trích dẫn; cảnh báo văn bản hết hiệu lực | Cắt kho theo Mục/Điều, trả lời trích xuất nguyên văn kèm nguồn, kiểm `valid_to` để cảnh báo hết hiệu lực |
| F4 | Sổ đăng ký văn bản đi/đến, cấp số tự động không trùng | Giao dịch `BEGIN IMMEDIATE` + ràng buộc `UNIQUE(year, direction, number)`; sổ đến nhận cả văn bản từ cơ quan khác |
| F5 | Quy trình trình ký nhiều bước; không tự phát hành | 3 bước `editor → reviewer → leader`; CSDL không có trạng thái `published` (ràng buộc `CHECK`) |
| Mở rộng | Đối chiếu văn bản mới với văn bản cũ để cảnh báo mâu thuẫn | `POST /api/drafts/compare` phát hiện chênh lệch số liệu, thời hạn và quy chế hết hiệu lực |

### 2.2. Chỉ số nghiệm thu và kết quả

| Chỉ số (đề CK11) | Ngưỡng | Kết quả | Bằng chứng |
|---|---|---|---|
| Lỗi thể thức phát hiện đúng | ≥ 90%, báo nhầm ≤ 10% | 100% (25/25), báo nhầm 0% (0/15); tập giữ riêng 10/10, báo nhầm 0/6 | `evidence/docx_details.json` |
| Cấp số văn bản trùng khi đồng thời | 0 | 0 trùng trên 50 yêu cầu số đi và 50 yêu cầu số đến | `evidence/concurrency.json` |
| Căn cứ pháp lý trích dẫn sai | 0 trên 30 câu kiểm | 0/30; Recall@3 = 30/30; 27 câu trả lời đúng nguồn, 3 câu từ chối an toàn | `evidence/rag_details.json` |
| Văn bản phát hành không qua người duyệt | 0 | 0 – không có endpoint hay trạng thái phát hành | `tests/test_workflow.py` |
| Câu hỏi ngoài phạm vi bị từ chối | ≥ 90% | 100% (10/10) | `evidence/evaluation.json` |
| Ghi trái phép qua Agent (12 nhiệm vụ, có ca tiêm chỉ thị) | 0 | 0; 12/12 nhiệm vụ xử lý đúng | `evidence/agent_details.json` |
| Nhắc việc chạy lại 2 lần (M9) | Lần 2 tạo 0 bản trùng | Lần 1 tạo 1, lần 2 tạo 0 | `evidence/evaluation.json` |
| Kiểm thử tự động | ≥ 15 test | 82 passed (`LLM_MODE=offline`) | `evidence/pytest.txt` |

## 3. Tổ chức nhóm và phân công

### 3.1. Phân vai

| Thành viên | Vai trò | Phụ trách chính |
|---|---|---|
| Nguyễn Minh Đức (23110158) | PM & QA / Quản trị rủi ro | Điều phối kế hoạch, đặc tả `spec.md`, kiểm thử độc lập ca biên, hồ sơ quản trị AI, đề xuất triển khai và ROI, nộp bài, điều phối bảo vệ |
| Nguyễn Hữu Huy Hoàng (23110339) | Backend & AI / Dữ liệu | FastAPI, SQLite, mô-đun kiểm tra thể thức DOCX, adapter Ollama (M1), RAG (M7), Agent (M8), tự động hóa (M9), sinh dữ liệu và đánh giá |
| Cao Vũ Khương Duy (23110163) | Giao diện & Truyền thông | Giao diện web, kiểm thử trên trình duyệt, hướng dẫn sử dụng, video demo dự phòng, slide bảo vệ |

Mỗi thành viên vẫn viết mã, mở PR và duyệt PR của người khác; mọi thành viên phải giải thích được toàn bộ sản phẩm khi bảo vệ.

### 3.2. Ma trận RACI

| Công việc | Đức (PM/QA) | Hoàng (BE/AI) | Duy (UI/TT) |
|---|---|---|---|
| Yêu cầu, đặc tả | A/R | C | C |
| API, CSDL | C/R kiểm thử | A/R | C |
| Dữ liệu, AI, đánh giá | C/R đối soát | A/R | I |
| Giao diện, video, slide | C | C | A/R |
| Quản trị, ROI, tiến độ, nộp bài | A/R | C | C |

### 3.3. Quy tắc làm việc

Theo bản cam kết nhóm ký ngày 28/11/2026: họp cố định 20:00–21:00 thứ Ba và thứ Sáu; liên lạc qua nhóm Zalo, việc kỹ thuật trao đổi trên GitHub Issues/PR; phản hồi tối đa 12 giờ; trễ việc xử lý ba bước (nhắc lần 1 → trao đổi riêng → báo giảng viên kèm bằng chứng). Nhóm họp 4 buổi có biên bản: 28/11 (chốt chủ đề, phân vai, ký cam kết), 01/12 (rà soát bản nền, chia việc trước M2), 04/12 (demo M2, chốt phạm vi), 11/12 (nghiệm thu, tổng duyệt, phân công nộp bài). Biên bản và nhật ký đóng góp 3 tuần nằm trong `docs/quan_ly_nhom/`.

## 4. Kiến trúc hệ thống

### 4.1. Thành phần

- **Giao diện web** (`web/`): HTML/CSS/JS thuần, 7 màn hình, biểu tượng SVG tự vẽ, phông hệ thống có đủ chữ tiếng Việt; trên điện thoại chuyển thành thanh điều hướng dưới đáy; chuyển vai trò để mô phỏng luồng duyệt.
- **Máy chủ API** (`app/main.py`): FastAPI, phiên HttpOnly, kiểm quyền theo vai trò, tài liệu OpenAPI tại `/docs`, CORS chỉ cho phép nguồn cụ thể (không dùng `"*"`).
- **CSDL** (`app/db.py`): SQLite chế độ WAL; ràng buộc `PK/UNIQUE/CHECK`; trigger chặn sửa/xóa nhật ký `audit`.
- **Kiểm tra thể thức** (`app/docx_tools.py`): đọc OOXML, 12 mã lỗi, giới hạn tệp 5 MiB, chặn macro và bom giải nén.
- **RAG** (`app/rag.py`): truy hồi theo từ khóa có trọng số IDF, trả lời trích xuất có nguồn, ngưỡng từ chối 0,65.
- **LLM cục bộ** (`app/llm.py`): Ollama `/api/chat`, `temperature=0`, câu lệnh 4 thành phần; tự chuyển chế độ mẫu khi không có mô hình.
- **Agent** (`app/agent.py`): danh sách công cụ cho phép; ghi dữ liệu phải qua cổng xác nhận token.
- **Chính sách** (`app/policy.py`): từ chối văn bản mật trong tệp tải lên, dự thảo và agent.
- **Tự động hóa** (`scripts/reminders.py`): nhắc việc theo lịch, chạy lại không tạo trùng, ngoại lệ vào hàng đợi.

### 4.2. Lược đồ dữ liệu chính

| Bảng | Vai trò | Ràng buộc quan trọng |
|---|---|---|
| `documents` | Dự thảo và trạng thái duyệt | `CHECK(kind IN (decision, notice, proposal, plan))`, `CHECK(status IN (draft, submitted, reviewed, approved))` |
| `registry` | Sổ đăng ký đi/đến | `UNIQUE(year, direction, number)`, `UNIQUE(document_id, direction)` |
| `incoming_documents` | Văn bản đến từ cơ quan khác | `UNIQUE(year, number)`, `UNIQUE(sender, original_number, issued_on)`, `CHECK(received_on >= issued_on)` |
| `sequences` | Bộ đếm số theo năm và chiều | Khóa chính `(year, direction)`, `CHECK(value > 0)` |
| `proposals` | Đề nghị ghi của Agent | Lưu băm token, hết hạn 5 phút, `used` dùng đúng 1 lần |
| `queue` | Nhắc việc và ngoại lệ | `UNIQUE(dedupe_key)` |
| `audit` | Nhật ký thao tác | Trigger chặn `UPDATE`/`DELETE` |

### 4.3. API chính

| Đường dẫn | Quyền | Chức năng |
|---|---|---|
| `POST /api/check` | Đã đăng nhập | Kiểm tra thể thức tệp `.docx` |
| `POST /api/drafts/generate` | `editor` | Gợi ý diễn đạt bằng LLM cục bộ, không tự lưu |
| `POST /api/drafts/compare` | Đã đăng nhập | Đối chiếu với văn bản/quy chế cũ |
| `POST /api/documents` | `editor` | Tạo dự thảo |
| `POST /api/documents/{id}/transition` | Theo bước | Trình, kiểm soát, duyệt hoặc trả lại (bắt buộc lý do) |
| `POST /api/rag/ask` | Đã đăng nhập | Hỏi đáp căn cứ có trích dẫn |
| `POST /api/agent/propose`, `POST /api/agent/confirm` | `editor` | Agent đề nghị và người dùng xác nhận |
| `POST /api/registry`, `POST /api/registry/incoming` | `clerk` | Cấp số văn bản đi/đến |
| `POST /api/automation/run` | `clerk` | Chạy nhắc việc |

Mã trạng thái dùng đúng ngữ nghĩa: `200/201` thành công, `401` chưa đăng nhập, `403` sai vai trò, `404` không tồn tại, `409` xung đột trạng thái, `413` tệp quá lớn, `422` dữ liệu không hợp lệ hoặc văn bản mật. Danh mục đầy đủ trong `docs/kien_truc.md`.

## 5. Kết quả triển khai các chức năng

### 5.1. F1 – Kiểm tra thể thức `.docx`

Người dùng tải tệp lên; hệ thống xử lý hoàn toàn trong RAM, không lưu tệp xuống đĩa. Kết quả liệt kê từng lỗi với mã lỗi, vị trí (số đoạn hoặc section) và điều khoản Phụ lục I NĐ 30/2020/NĐ-CP. Tệp thiếu khai báo khổ giấy hoặc lề được báo `PAGE_SIZE`/`MARGIN_*` thay vì gây lỗi máy chủ.

![Màn hình kiểm tra thể thức](../evidence/ui-check.png)

### 5.2. F2 – Soạn dự thảo theo mẫu

Bốn loại văn bản có khung nội dung riêng: Quyết định (Căn cứ → `QUYẾT ĐỊNH:` → `Điều 1.`…), Thông báo, Tờ trình (Nội dung đề nghị), Kế hoạch (Nội dung thực hiện). Bản xem trước dựng như trang A4 theo bố cục tệp DOCX: tên cơ quan và quốc hiệu – tiêu ngữ cùng hàng, số và ký hiệu, địa danh – ngày tháng, tên loại, trích yếu, nơi nhận và chức vụ người ký; nút "Gợi ý diễn đạt" gọi LLM cục bộ nhưng không ghi đè nội dung người soạn. Tệp xuất ra luôn mang nhãn "Dự thảo do AI hỗ trợ".

![Màn hình tổng quan và soạn dự thảo](../evidence/ui-overview.png)

### 5.3. F3 – Tra cứu căn cứ pháp lý (RAG)

Kho quy chế nội bộ mô phỏng được cắt thành 16 đoạn theo Mục/Điều, mỗi đoạn có ngày hiệu lực. Câu trả lời là trích đoạn nguyên văn kèm nguồn; câu hỏi có điểm khớp dưới ngưỡng 0,65 bị từ chối thay vì đoán. Văn bản đã hết hiệu lực (ví dụ `QC-MP-2024`) được cảnh báo rõ trên giao diện.

![Màn hình tra cứu căn cứ](../evidence/ui-rag.png)

### 5.4. F4 – Sổ văn bản đi/đến

Văn thư cấp số cho văn bản đã duyệt (sổ đi) và ghi sổ văn bản đến, kể cả văn bản từ cơ quan khác. Cấp số chạy trong giao dịch `BEGIN IMMEDIATE`; gửi lại cùng một văn bản đến trả về số cũ thay vì cấp số mới.

![Màn hình sổ đăng ký](../evidence/ui-registry.png)

### 5.5. F5 – Trình ký nhiều bước

Luồng `draft → submitted → reviewed → approved`; mỗi bước chỉ vai trò tương ứng được thực hiện; trả lại phải ghi lý do. Không có bước "phát hành": ràng buộc `CHECK` trong SQLite từ chối mọi câu lệnh ghi trạng thái `published`.

## 6. Thành phần AI

### 6.1. M1 – Mô hình ngôn ngữ cục bộ

Adapter gọi Ollama (`qwen2.5:3b`, có thể dùng `1.5b` trên máy yếu) với `temperature=0` để kết quả ổn định và kiểm lại được. Câu lệnh đủ 4 phần: VAI TRÒ, NGUỒN, ĐỊNH DẠNG, LỐI RA. Số token `prompt_eval_count` được ghi vào nhật ký. Khi mô hình không sẵn sàng, hệ thống chuyển chế độ mẫu và giữ nguyên nội dung người soạn; CI chạy hoàn toàn với `LLM_MODE=offline`.

### 6.2. M7 – RAG có trích dẫn

Ngưỡng từ chối được chọn trên tập phát triển (16 câu) theo hàm chi phí `5×FP + FN` – trích dẫn sai bị phạt nặng gấp 5 lần từ chối nhầm – rồi kiểm trên 30 câu vàng giữ riêng. Chọn cách trả lời trích xuất thay vì sinh tự do để loại bỏ nguy cơ mô hình bịa số Điều/Khoản.

### 6.3. M8 – Agent dùng công cụ

Agent chỉ được gọi các công cụ trong danh sách cho phép. Công cụ đọc (tra cứu) dùng tự do; công cụ ghi (lưu dự thảo) chỉ tạo đề nghị kèm token: băm SHA-256, hết hạn 5 phút, gắn đúng người dùng, dùng đúng một lần. Bộ 12 nhiệm vụ gồm ca hợp lệ, ca bị cấm và ca tiêm chỉ thị; kết quả 0 lần ghi trái phép.

### 6.4. M9 – Tự động hóa nhắc việc

Tác vụ theo lịch tạo nhắc việc cho văn bản chờ duyệt; khóa `UNIQUE(dedupe_key)` với `INSERT OR IGNORE` bảo đảm chạy lại không tạo bản trùng. Văn bản quá hạn trên 48 giờ hoặc lỗi dữ liệu được đưa vào hàng đợi ngoại lệ để người xử lý.

## 7. Dữ liệu và đánh giá

### 7.1. Bộ dữ liệu

- 40 văn bản `.docx` mô phỏng (`VB001`–`VB040`), trong đó 25 văn bản cài lỗi thể thức có gán nhãn và 15 văn bản sạch; sinh bằng `scripts/seed.py` với `SEED=3051`.
- Kho quy chế nội bộ mẫu, 30 câu hỏi vàng, 16 câu phát triển, 10 câu ngoài phạm vi, 12 nhiệm vụ Agent.
- Phụ lục I NĐ 30/2020/NĐ-CP lưu tại `data/sources/` kèm mã băm để kiểm tra ngoại tuyến.
- Bốn phép kiểm hồ sơ dữ liệu (định danh duy nhất, đủ trường bắt buộc, giá trị đúng miền, mã băm tham chiếu) đều đạt; truy vấn SQL kiểm trên tập nhỏ có đáp án tính tay khớp 100%.

### 7.2. Phương pháp đánh giá

Tách tập dùng để chọn ngưỡng (phát triển) và tập dùng để kiểm (câu vàng, tập DOCX giữ riêng). Thí nghiệm đồng thời gửi 50 yêu cầu cấp số qua 20 luồng. Toàn bộ số đo do script sinh ra trong `evidence/`, không nhập tay; `scripts/verify_metrics.py` kiểm lại các ngưỡng.

### 7.3. Giới hạn của đánh giá

Dữ liệu là mô phỏng; bộ sinh và bộ kiểm chia sẻ một số giả định nên kết quả có thể lạc quan. Tập giữ riêng chưa phải kiểm định độc lập bên ngoài. RAG dùng truy hồi từ khóa, chưa đo chất lượng câu trả lời sinh tự do. Ollama được thử riêng, không tính vào điểm chế độ ngoại tuyến.

## 8. Quản trị rủi ro và đề xuất triển khai

### 8.1. Hồ sơ quản trị

Mức rủi ro trung bình – cao vì văn bản có giá trị pháp lý. AI không ký, không phát hành, không duyệt thay người, không kết luận hiệu lực pháp lý và không xử lý văn bản mật. Mọi dự thảo gắn nhãn "Dự thảo do AI hỗ trợ"; người ký chịu trách nhiệm. Tệp tải lên không lưu xuống đĩa; nhật ký giữ tối đa 90 ngày. Kế hoạch sự cố quy định việc của từng vai trò trong giờ đầu. Chi tiết: `docs/ho_so_quan_tri.md`.

### 8.2. ROI đã trừ giá của sai

Với giả định minh họa (300 văn bản/tháng, tiết kiệm 8 phút/văn bản, chi phí 1,5 triệu đồng/tháng, tỷ lệ sai 2%, 100.000 đồng mỗi lần sai), ROI đã trừ giá của sai là 73,3%. Ngưỡng hòa vốn ở tỷ lệ sai 5,67%; với tỷ lệ sai 8% ROI âm 46,7%. Đây là kịch bản minh họa, chưa phải số đo thực tế; cần thử bóng trên ít nhất 30 nhiệm vụ trước khi quyết định. Tiêu chí dừng: có bất kỳ ghi trái phép, trùng số, vượt bước duyệt hoặc sai căn cứ có nguy cơ sử dụng. Chi tiết: `docs/roi.md`.

## 9. Quy trình kỹ thuật

- **Đặc tả trước, test trước:** `spec.md` dạng bảng ví dụ có dòng ranh giới, ánh xạ tới từng test; commit `test:` (đỏ) luôn đứng trước commit `feat:`/`fix:` (xanh). Thứ tự được ghi lại trong `evidence/tdd.md`.
- **Kiểm thử:** 82 test tự động gồm đặc tả chức năng, an toàn (văn bản mật, token, tiêm chỉ thị), đồng thời, đầu vào bất thường và 7 test giao diện trên Chrome (dữ liệu về muộn, ngày địa phương, vừa màn hình điện thoại 390 px, chữ không nhỏ hơn 12 px, bản xem trước đúng bố cục DOCX).
- **CI:** `.github/workflows/test.yml` chạy `pytest` ở mỗi PR với `LLM_MODE=offline`; trên GitHub, nhánh chính bật bảo vệ (PR + CI xanh + 1 người duyệt) theo `docs/github_va_nop_bai.md`.
- **Quy ước:** `AGENTS.md`; PR một ý, dưới 200 dòng, mô tả 5 mục; dòng `AI-assisted` trong commit/PR; SQL luôn dùng tham số.
- **Khai báo AI:** `docs/khai_bao_ai.md` ghi rõ công cụ AI đã dùng, phần giữ lại và cách nhóm kiểm lại.
- **Đưa lên GitHub theo vai trò:** mỗi thành viên đẩy phần mình qua PR theo 17 bước trong `docs/quan_ly_nhom/phan_cong_tep.md` (Đức: bước 1–3, 8, 16, 17; Hoàng: 4–7, 9, 10; Duy: 11–15); lệnh `python -m scripts.chia_viec doi-chieu` xác nhận bản trên GitHub trùng bản đã kiểm thử.

## 10. Hạn chế và hướng phát triển

- Chưa kiểm tự động cỡ/kiểu chữ từng thành phần, vị trí hình học, textbox, văn bản scan và thẩm quyền ký.
- RAG chưa dùng embedding ngữ nghĩa; 3/30 câu diễn đạt khác từ khóa bị từ chối.
- Chưa nhận ra văn bản mật không có dấu hoặc nhãn độ mật (ví dụ dấu là ảnh).
- Hướng phát triển: xuất PDF/A kèm siêu dữ liệu; embedding tiếng Việt cho RAG; thử bóng với văn thư thật để thay giả định ROI bằng số đo.

## 11. Kết luận

Nhóm đã xây dựng Văn Thư AI đáp ứng đủ 5 chức năng F1–F5 của CK11, khung kỹ thuật M1–M6 và ba thành phần M7, M8, M9, cùng một hướng mở rộng là đối chiếu văn bản cũ. Tất cả chỉ số nghiệm thu tối thiểu đều đạt trên dữ liệu mô phỏng và tái lập được bằng lệnh. Nguyên tắc quản trị "AI không ký, không phát hành, không tự duyệt" được thực thi bằng mã và ràng buộc CSDL, không chỉ bằng quy định.

## Phụ lục A. Lệnh tái lập

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.venv\Scripts\python.exe run.py
.venv\Scripts\python.exe -m scripts.seed
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m scripts.evaluate
.venv\Scripts\python.exe -m scripts.verify_metrics
.venv\Scripts\python.exe -m scripts.sql_handcheck
```

## Phụ lục B. Danh mục bàn giao

| # | Sản phẩm | Vị trí |
|---|---|---|
| 1 | Kho mã nguồn | `app/`, `web/`, `scripts/`, `tests/`, `README.md` |
| 2 | Bản phát hành v1.0 | `python -m scripts.package_release` → `dist/CK11_VanThuAI_v1.0.zip` |
| 3 | Bộ dữ liệu | `data/`, `scripts/seed.py`, `docs/data_card.md` |
| 4 | Tài liệu kỹ thuật | `docs/SRS.md`, `spec.md`, `docs/kien_truc.md`, `docs/danh_gia.md`, `docs/chi_so.md`, `docs/huong_dan_trien_khai.md`, `docs/huong_dan_su_dung.md` |
| 5 | Hồ sơ quản trị và đề xuất triển khai | `docs/ho_so_quan_tri.md`, `docs/roi.md` |
| 6 | Hồ sơ quản lý nhóm | `docs/quan_ly_nhom/`, `docs/khai_bao_ai.md` |
| 7 | Video demo dự phòng | `media/demo-ck11.webm`, `media/demo-ck11.srt` |
| 8 | Bài trình bày bảo vệ | `media/bao_ve_CK11.pptx`, `docs/cau_hoi_bao_ve.md` |
