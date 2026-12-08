# Khai báo sử dụng công cụ AI trong quá trình làm dự án (CK11)

Thực hiện đúng Phụ lục 6 của Sổ tay triển khai dự án cuối kỳ CSE3051 và quy định trong `AGENTS.md`.

## 1. Bảng khai báo sử dụng công cụ AI

| Ngày | Thành viên / Người thực hiện | Công cụ (tên, phiên bản) | Dùng để làm gì | Phần kết quả được giữ lại | Người kiểm tra lại, cách kiểm |
|---|---|---|---|---|---|
| 27/11/2026 | Đại diện nhóm (khởi tạo bản nền dự án CK11) | Trợ lý lập trình AI (Codex / Antigravity AI Assistant) + Python 3.12 + Playwright + Node.js | Phân tích đề thi & sổ tay CSE3051; thiết kế đặc tả `spec.md` và bộ kiểm thử `tests/`; xây dựng backend FastAPI + SQLite (`app/`), giao diện (`web/`), script sinh dữ liệu mô phỏng `SEED=3051` và đánh giá (`scripts/`), bộ tài liệu kỹ thuật (`docs/`), slide bảo vệ và video demo dự phòng (`media/`) | Giữ lại cấu trúc mã nguồn `app/`, `web/`, `scripts/`, `tests/`, bộ dữ liệu mô phỏng `data/`, bằng chứng thực nghiệm `evidence/` và dự thảo tài liệu `docs/` sau khi chạy kiểm chứng thực tế trên máy cục bộ | Cả nhóm (Nguyễn Minh Đức, Nguyễn Hữu Huy Hoàng, Cao Vũ Khương Duy) kiểm tra lại bằng 5 câu hỏi đọc diff của Sổ tay (đúng đặc tả? test có bị sửa để che lỗi không? SQL có dùng tham số `?` không? có lộ bí mật không? có thư viện lạ không?) và chạy lại toàn bộ lệnh trong `README.md` |
| 04–07/12/2026 | Nguyễn Minh Đức (23110158), tài khoản Git `minhducdevelop`, giao việc | Claude Code, mô hình Claude Opus 5.5 (Anthropic) | (1) Triển khai theo test `a90a289`: khung nội dung 4 loại dự thảo; báo `PAGE_SIZE`/`MARGIN_*` khi section thiếu khổ giấy/lề (trước đây lỗi 500). (2) Chặn văn bản mật trong tệp, dự thảo, agent (`app/policy.py`). (3) Sổ văn bản đến từ cơ quan khác (`POST /api/registry/incoming`) và đo đồng thời số đến. (4) Đặc tả `spec.md` dòng 29–39, tài liệu, sinh lại dữ liệu và bằng chứng bằng script. (5) Kiểm giao diện bằng Playwright + Chrome; sửa font tiêu đề thiếu chữ có dấu, chụp lại ảnh `evidence/ui-*.png`. (6) Nhận nhãn "Độ mật: …" và độ mật trong thuộc tính tệp; sửa lỗi dữ liệu về muộn ghi đè màn hình, ngày mặc định theo UTC; ghi bằng chứng đồng thời theo thứ tự cố định; 3 test giao diện (`requirements-dev.txt`); quay lại video demo bằng `scripts.browser_demo --record`. Mỗi tính năng: commit test đỏ trước, rồi commit mã | Toàn bộ thay đổi trong các commit có dòng `AI-assisted: Claude …` từ `79a8239` trở đi; số đo do `scripts.seed`/`scripts.evaluate` sinh, không nhập tay | *(Thành viên duyệt PR điền tên)*. Cách kiểm: chạy `python -m pytest -q`, `python -m scripts.evaluate`, `python -m scripts.verify_metrics`; đọc diff theo 5 câu hỏi của Sổ tay; thử luồng trên giao diện |
| *(Chờ bổ sung)* | Nguyễn Minh Đức – 23110158 (PM & QA) | *(Điền công cụ nếu dùng thêm)* | Rà soát đặc tả, kiểm thử ca biên, hoàn thiện hồ sơ quản trị & ROI | *(Điền PR / commit thật)* | Nguyễn Hữu Huy Hoàng duyệt PR và chạy `python -m pytest -q` |
| *(Chờ bổ sung)* | Nguyễn Hữu Huy Hoàng – 23110339 (Backend & AI/DL) | *(Điền công cụ nếu dùng thêm)* | Tinh chỉnh backend, kiểm thử Ollama cục bộ, đối soát chỉ số RAG/DOCX | *(Điền PR / commit thật)* | Cao Vũ Khương Duy duyệt PR và chạy `python -m scripts.evaluate` |
| *(Chờ bổ sung)* | Cao Vũ Khương Duy – 23110163 (Giao diện & Truyền thông) | *(Điền công cụ nếu dùng thêm)* | Tinh chỉnh giao diện, hướng dẫn sử dụng, slide và video thuyết trình | *(Điền PR / commit thật)* | Nguyễn Minh Đức duyệt PR và kiểm tra giao diện trên trình duyệt |

## 2. Khai báo mô hình AI sử dụng bên trong sản phẩm (M1, M7, M8)

- **Mô hình ngôn ngữ cục bộ (M1 — `app/llm.py`):** Gọi Ollama cục bộ qua `POST /api/chat` (mô hình mặc định `qwen2.5:3b`, hỗ trợ `qwen2.5:0.5b` / `1.5b` trên máy yếu), đặt `temperature = 0`, câu lệnh hệ thống đủ 4 thành phần (`VAI TRÒ`, `NGUỒN`, `ĐỊNH DẠNG`, `LỐI RA`), ghi `prompt_eval_count` vào bảng `audit`. Khi không có Ollama hoặc `LLM_MODE=offline`, hệ thống chuyển sang chế độ mẫu an toàn (`mode = template`) và không tự bịa nội dung.
- **Mô-đun RAG và Đối chiếu mâu thuẫn (M7 & Mở rộng — `app/rag.py`):** Sử dụng truy hồi từ khóa có trọng số IDF và trả lời trích xuất nguyên văn đoạn nguồn kèm kiểm tra ngày hiệu lực (`valid_to`) và đối chiếu chênh lệch số liệu/thời hạn, nhằm đảm bảo `0` trích dẫn căn cứ pháp lý sai.
- **Mô-đun Agent (M8 — `app/agent.py`):** Sử dụng bộ định tuyến danh sách cho phép (`allowlist`) kết hợp cổng xác nhận token băm SHA-256 (`TTL = 5 phút`, dùng đúng 1 lần, gắn `user_id`); không cấp quyền cho mô hình tự gọi SQL hoặc tự ghi dữ liệu.

## 3. Cam kết liêm chính học thuật

- Không tạo giả biên bản họp, chữ ký, nhật ký đóng góp tuần, lịch sử commit của sinh viên hoặc số liệu khảo sát thực tế.
- Mọi commit có sự hỗ trợ của công cụ AI đều gắn dòng `AI-assisted` trong thông điệp commit/PR.
- Cam kết: các thành viên trong nhóm đọc hiểu, kiểm chứng lại bằng lệnh tái lập và giải thích, sửa nhỏ được mọi đoạn mã và nội dung được nộp khi bảo vệ trước giảng viên.
