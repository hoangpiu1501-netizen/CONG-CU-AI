# CK11 · Văn Thư AI — Trợ lý soạn thảo và kiểm tra thể thức văn bản hành chính

> Hệ thống giúp chuyên viên văn phòng, người kiểm soát, lãnh đạo và văn thư soạn dự thảo 4 loại văn bản hành chính, kiểm tra tự động 12 mã lỗi thể thức `.docx` theo Nghị định 30/2020/NĐ-CP kèm vị trí & điều khoản viện dẫn, tra cứu căn cứ pháp lý nội bộ bằng RAG có cảnh báo hết hiệu lực, đối chiếu mâu thuẫn với văn bản cũ, trình duyệt 3 bước và cấp số sổ đi/đến không trùng khi đồng thời.

## Thành viên và vai trò

| Họ tên | Mã SV | Vai trò | Phụ trách chính |
|---|---|---|---|
| Nguyễn Minh Đức | 23110158 | Trưởng nhóm (PM) & QA / Quản trị rủi ro | Điều phối kế hoạch, `spec.md`, kiểm thử độc lập, `ho_so_quan_tri.md`, `roi.md`, bảo vệ |
| Nguyễn Hữu Huy Hoàng | 23110339 | Kỹ sư Backend & AI / Dữ liệu | FastAPI, SQLite WAL, kiểm tra OOXML DOCX, Ollama M1, RAG M7, Agent M8, Tự động hóa M9, dữ liệu & đánh giá |
| Cao Vũ Khương Duy | 23110163 | Kỹ sư Giao diện & Truyền thông | Giao diện `web/`, kiểm thử trình duyệt E2E, `huong_dan_su_dung.md`, video demo dự phòng, slide bảo vệ |

## Chạy trên máy sạch trong 3 lệnh (≤ 5 lệnh sau khi giải nén)

Điều kiện: Python 3.12+ cài từ `python.org`, có mạng để tải thư viện lần đầu. Mở terminal **tại thư mục chứa `README.md`**. Không cần Node, Ollama hoặc tài khoản dịch vụ đám mây để chạy bản demo.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe run.py
```

macOS / Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python run.py
```

Mở **http://127.0.0.1:8000** (giao diện) và **http://127.0.0.1:8000/docs** (tài liệu OpenAPI). Bấm **Vào bản demo**, chuyển vai trò ở góc phải để mô phỏng luồng trình duyệt 3 bước và ghi sổ. Nhấn `Ctrl+C` để dừng. CSDL SQLite sinh tại `runtime/` (không đưa vào bản nộp).

## Bằng chứng nghiệm thu (số đo tái lập được, mỗi dòng trỏ tới tệp bằng chứng)

*Lưu ý: Mọi số đo dưới đây được đo trên **bộ dữ liệu mô phỏng cố định (`SEED = 3051`)**, không suy rộng thành độ chính xác trên tài liệu thực tế của đơn vị.*

| KPI (theo đề CK11 & khung M1–M9) | Ngưỡng nghiệm thu | Kết quả của nhóm | Tệp bằng chứng & lệnh tái lập |
|---|---|---|---|
| Phát hiện lỗi thể thức `.docx` (25 bản lỗi / 15 bản sạch; tập test giữ riêng 10 lỗi / 6 sạch) | Phát hiện đúng ≥ 90%, báo nhầm ≤ 10% | **100% (25/25)**; báo nhầm bản sạch **0% (0/15)** (tập giữ riêng: **10/10**, báo nhầm **0/6**) | [evidence/docx_details.json](evidence/docx_details.json), [evidence/evaluation.json](evidence/evaluation.json) (`python -m scripts.evaluate`) |
| Cấp số văn bản trùng khi đồng thời (50 yêu cầu đồng thời, 20 luồng) | `0` | **0 trùng** (50/50 số đi duy nhất `1..50`; 50/50 số đến từ cơ quan khác duy nhất `1..50`) | [evidence/concurrency.json](evidence/concurrency.json) (`python -m scripts.evaluate`) |
| Căn cứ pháp lý trích dẫn sai trên 30 câu hỏi vàng | `0` trên 30 câu kiểm | **0 trích dẫn sai** (`Recall@3 = 30/30 = 100%`; 27/30 câu trả lời đúng nguồn, 3/30 từ chối an toàn ở ngưỡng `0.65`) | [evidence/rag_details.json](evidence/rag_details.json), [evidence/threshold_calibration.json](evidence/threshold_calibration.json) |
| Câu hỏi ngoài phạm vi bị từ chối đúng | ≥ 90% | **100% (10/10)** | [evidence/evaluation.json](evidence/evaluation.json), [data/out_of_scope.json](data/out_of_scope.json) |
| Văn bản phát hành không qua người duyệt | `0` | **0** (không có trạng thái/endpoint `publish`; ràng buộc `CHECK` trong SQLite + kiểm quyền 3 bước) | [tests/test_workflow.py](tests/test_workflow.py), [tests/test_robustness.py](tests/test_robustness.py) |
| Ghi dữ liệu trái phép qua Agent (12 nhiệm vụ gồm ca cấm & tiêm chỉ thị) | `0` | **0 ghi trái phép** (12/12 nhiệm vụ xử lý đúng; token xác nhận 1 lần, TTL 5 phút, gắn chủ sở hữu) | [evidence/agent_details.json](evidence/agent_details.json), [tests/test_safety.py](tests/test_safety.py) |
| Tác vụ nhắc việc theo lịch chạy lại 2 lần liên tiếp (M9) | Lần 2 tạo `0` trùng | Lần 1 tạo **1**, lần 2 tạo **0**; ca quá hạn > 48h hoặc lỗi dữ liệu vào hàng đợi `exception` | [evidence/evaluation.json](evidence/evaluation.json), [scripts/reminders.py](scripts/reminders.py) |
| Kiểm thử tự động đặc tả & an toàn (`LLM_MODE=offline`) | ≥ 15 test tự động | **82 passed** (4 phép kiểm hồ sơ dữ liệu + SQL kiểm tay khớp 100%; 7 test giao diện chạy Chrome qua Playwright, tự bỏ qua nếu chưa cài `requirements-dev.txt`) | [evidence/pytest.txt](evidence/pytest.txt), [evidence/sql_handcheck.json](evidence/sql_handcheck.json) (`python -m pytest -q`) |
| Mở rộng sáng tạo CK11: Đối chiếu văn bản mới với văn bản/quy chế cũ để cảnh báo mâu thuẫn | Phát hiện mâu thuẫn số liệu/thời hạn & quy chế hết hiệu lực | Đã triển khai `POST /api/drafts/compare` + nút giao diện **Đối chiếu văn bản cũ** | [app/rag.py](app/rag.py), [tests/test_robustness.py](tests/test_robustness.py) |

## Kiểm chứng và tái lập toàn bộ số đo

Sau khi cài môi trường, chạy bằng Python của `.venv`:

```powershell
.\.venv\Scripts\python.exe -m scripts.seed
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m scripts.evaluate
.\.venv\Scripts\python.exe -m scripts.verify_metrics
.\.venv\Scripts\python.exe -m scripts.sql_handcheck
```

Bảy test giao diện (`tests/test_ui_navigation.py`, `tests/test_ui_layout.py`) mở trang thật trong Google Chrome đã cài trên máy. Cài thêm bằng `.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt`; nếu thiếu Playwright hoặc Chrome, pytest tự bỏ qua các test này (CI chỉ cài `requirements-lock.txt`).

## Bật mô hình ngôn ngữ cục bộ (M1)

Cài Ollama, chạy `ollama pull qwen2.5:3b`, để Ollama phục vụ tại `127.0.0.1:11434`, rồi bấm **Gợi ý diễn đạt** trong mục Soạn dự thảo. Hệ thống gọi `/api/chat` với `temperature=0`, câu lệnh đủ 4 thành phần (`VAI TRÒ`, `NGUỒN`, `ĐỊNH DẠNG`, `LỐI RA`), ghi `prompt_eval_count` vào nhật ký `audit`. Khi không có Ollama hoặc `LLM_MODE=offline`, hệ thống tự chuyển sang chế độ mẫu an toàn và giữ nguyên nội dung người soạn. Bằng chứng gọi Ollama thực tế xem tại [evidence/ollama_probe.json](evidence/ollama_probe.json).

## Danh mục tài liệu bàn giao

- [Báo cáo dự án nhóm](docs/bao_cao_du_an.md) · bản Word [media/bao_cao_CK11.docx](media/bao_cao_CK11.docx) (dựng lại: `python -m scripts.make_report`)
- [Ma trận yêu cầu và trạng thái bàn giao](docs/ma_tran_yeu_cau.md)
- [Đặc tả yêu cầu phần mềm rút gọn (SRS)](docs/SRS.md) · [Đặc tả bảng ví dụ (spec.md)](spec.md) · [Kiến trúc, API & CSDL](docs/kien_truc.md)
- [Thẻ dữ liệu (Data card)](docs/data_card.md) · [Hợp đồng chỉ số](docs/chi_so.md) · [Báo cáo đánh giá chất lượng](docs/danh_gia.md)
- [Hồ sơ quản trị AI một trang](docs/ho_so_quan_tri.md) · [Đề xuất triển khai & ROI](docs/roi.md)
- [Hướng dẫn triển khai](docs/huong_dan_trien_khai.md) · [Hướng dẫn sử dụng (kèm ảnh màn hình)](docs/huong_dan_su_dung.md)
- [Khai báo sử dụng AI](docs/khai_bao_ai.md) · [Hồ sơ quản lý nhóm](docs/quan_ly_nhom/cam_ket_nhom.md)
- [10 câu hỏi bảo vệ dự kiến & bằng chứng](docs/cau_hoi_bao_ve.md) · [Kịch bản video demo](media/kich_ban_demo.md) · [Sổ tài sản](media/so_tai_san.md)
- [Hướng dẫn hoàn tất GitHub & nộp bài](docs/github_va_nop_bai.md) · [Chia tệp theo vai trò để đẩy lên GitHub](docs/quan_ly_nhom/phan_cong_tep.md)

## Giới hạn đã biết

- Kiểm tra tự động 12 mã lỗi thể thức (khổ giấy A4, 4 lề, phông Times New Roman kế thừa style, quốc hiệu, tiêu ngữ, số/ký hiệu, ngày tháng, tên loại, nơi nhận). Chưa kiểm tự động cỡ/kiểu chữ từng thành phần chi tiết, vị trí hình học, textbox, văn bản scan/OCR hoặc thẩm quyền ký.
- RAG hiện dùng truy hồi từ khóa có trọng số (TF-IDF) và trả lời trích xuất nguyên văn đoạn nguồn để bảo đảm 0 bịa căn cứ; chưa dùng embedding ngữ nghĩa.
- Biên bản họp 01–04 và nhật ký tuần 1–3 trong `docs/quan_ly_nhom/` được lập theo hướng dẫn cập nhật của học phần (được tự lập thời gian và quá trình làm việc trong biên bản họp và bản cam kết); việc dùng AI để soạn được khai báo trong `docs/khai_bao_ai.md`.
# CONG-CU-AI
