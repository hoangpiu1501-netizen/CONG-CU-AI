# Ma trận yêu cầu và trạng thái bàn giao (CK11)

Đối chiếu Đề thi CSE3051 (trang 3–4, CK11 trang 15–16) và Sổ tay triển khai dự án cuối kỳ.

## 1. Yêu cầu chức năng CK11 & Khung kỹ thuật M1–M10

| Mã | Hạng mục yêu cầu | Hiện trạng bản phần mềm cục bộ | Bằng chứng & Tệp kiểm chứng |
|---|---|---|---|
| **F1** | Kiểm tra thể thức `.docx` theo NĐ 30/2020/NĐ-CP: vị trí + điều khoản | Đã hoàn thành 12 mã lỗi OOXML; Recall **100% (25/25)**, báo nhầm **0% (0/15)** | [app/docx_tools.py](../app/docx_tools.py), [evidence/docx_details.json](../evidence/docx_details.json) |
| **F2** | Soạn dự thảo 4 mẫu (Quyết định, Thông báo, Tờ trình, Kế hoạch), nhãn AI | Đã hoàn thành 4 mẫu có khung nội dung theo loại (Căn cứ → `QUYẾT ĐỊNH:` → `Điều 1.`…; `Nội dung đề nghị`; `Nội dung thực hiện`), xem trước trực tiếp, gợi ý Ollama, xuất `.docx` gắn nhãn dự thảo | [app/docx_tools.py](../app/docx_tools.py), [tests/test_workflow.py](../tests/test_workflow.py) |
| **F3** | Tra cứu căn cứ pháp lý RAG có trích dẫn; cảnh báo văn bản hết hiệu lực | Đã hoàn thành: `Recall@3 = 30/30`, trích dẫn sai `0/30`, cảnh báo quy chế hết hiệu lực `QC-MP-2024` | [app/rag.py](../app/rag.py), [evidence/rag_details.json](../evidence/rag_details.json) |
| **F4** | Sổ đăng ký văn bản đi/đến, cấp số tự động không trùng | Đã hoàn thành: sổ đi, sổ đến (văn bản nội bộ và văn bản từ cơ quan khác, `POST /api/registry/incoming`); giao dịch `BEGIN IMMEDIATE` + `UNIQUE`; 50 yêu cầu đồng thời đạt `0` trùng; 40 yêu cầu sổ đến đồng thời qua hai đường đạt `0` trùng | [app/workflow.py](../app/workflow.py), [evidence/concurrency.json](../evidence/concurrency.json) |
| **F5** | Quy trình trình ký có các bước duyệt; không tự phát hành | Đã hoàn thành 3 bước (`editor` → `reviewer` → `leader`); không có trạng thái/endpoint `publish` | [app/workflow.py](../app/workflow.py), [tests/test_workflow.py](../tests/test_workflow.py) |
| **Mở rộng** | Đối chiếu văn bản mới với văn bản/quy chế cũ để cảnh báo mâu thuẫn | Đã hoàn thành API `POST /api/drafts/compare` + nút giao diện **⇄ Đối chiếu văn bản cũ** | [app/rag.py](../app/rag.py), [tests/test_robustness.py](../tests/test_robustness.py) |
| **M1** | Mô hình ngôn ngữ cục bộ (Ollama, câu lệnh 4 phần, `temp=0`, fallback) | Đã hoàn thành adapter `/api/chat`, ghi `prompt_eval_count` vào `audit`, fallback an toàn khi offline | [app/llm.py](../app/llm.py), [tests/test_llm.py](../tests/test_llm.py), [evidence/ollama_probe.json](../evidence/ollama_probe.json) |
| **M2** | Ứng dụng web có API (`/docs`) và CSDL (`PK/UNIQUE/CHECK`), CORS cụ thể | Đã hoàn thành FastAPI + SQLite WAL + giao diện 7 màn hình; mã trạng thái `200/201/401/403/404/409/413/422` | [app/main.py](../app/main.py), [app/db.py](../app/db.py), [evidence/browser_check.json](../evidence/browser_check.json) |
| **M3** | Đặc tả `spec.md` bảng 5 cột, ≥ 15 test tự động, TDD, thí nghiệm đồng thời | Đã hoàn thành `spec.md` 44 dòng ánh xạ test, **78 test tự động**, commit test trước mã, thí nghiệm 50 luồng | [spec.md](../spec.md), [evidence/pytest.txt](../evidence/pytest.txt), [evidence/tdd.md](../evidence/tdd.md) |
| **M4** | Quy trình nhóm (Git, CI `.github/workflows/test.yml`, mẫu PR 5 mục, `AGENTS.md`) | Đã có lịch sử Git tách commit `test:` trước `feat:`, mẫu PR/issue, CI workflow, `AGENTS.md` | [.github/workflows/test.yml](../.github/workflows/test.yml), [AGENTS.md](../AGENTS.md), [docs/github_va_nop_bai.md](github_va_nop_bai.md) |
| **M5** | Dữ liệu có `SEED`, Data card, 4 phép kiểm hồ sơ, hợp đồng chỉ số, SQL tay, biểu đồ từ 0 | Đã hoàn thành `SEED=3051`, 4 phép kiểm hồ sơ + SQL kiểm tay, biểu đồ SVG/UI trục từ 0 có `n=40` | [docs/data_card.md](data_card.md), [docs/chi_so.md](chi_so.md), [evidence/sql_handcheck.json](../evidence/sql_handcheck.json), [evidence/chart_docx_errors.svg](../evidence/chart_docx_errors.svg) |
| **M6** | Hồ sơ quản trị 1 trang và Đề xuất triển khai có ROI trừ giá của sai | Đã hoàn thành theo mẫu Phụ lục 7, có kế hoạch sự cố 1 giờ đầu, ROI trừ giá của sai và tiêu chí dừng | [docs/ho_so_quan_tri.md](ho_so_quan_tri.md), [docs/roi.md](roi.md) |
| **M7** | RAG có trích dẫn, cắt theo mục/điều, ngưỡng theo chi phí, ≥ 20 câu vàng | Đã hoàn thành: 16 đoạn cấu trúc, chọn ngưỡng `0.65` trên tập dev theo `5×FP+FN`, 30 câu vàng | [app/rag.py](../app/rag.py), [evidence/threshold_calibration.json](../evidence/threshold_calibration.json) |
| **M8** | Agent dùng công cụ, phân quyền hậu quả, cổng xác nhận, nhật ký, ≥ 10 nhiệm vụ | Đã hoàn thành: token xác nhận 5 phút, 1 lần, gắn người dùng; 12 nhiệm vụ; `0` ghi trái phép | [app/agent.py](../app/agent.py), [evidence/agent_details.json](../evidence/agent_details.json) |
| **M9** | Tự động hóa theo lịch chạy lại an toàn, ngoại lệ vào hàng đợi, có nhật ký | Đã hoàn thành: `scripts/reminders.py`, khóa `UNIQUE(dedupe_key)` + `INSERT OR IGNORE`, hàng đợi `exception` > 48h | [scripts/reminders.py](../scripts/reminders.py), [app/workflow.py](../app/workflow.py) |
| **M10** | Truyền thông đa phương tiện (tự chọn: nhóm đã làm đủ 3 mô-đun M7, M8, M9) | Không đăng ký M10 (đã thực hiện đủ M7 + M8 + M9 theo yêu cầu ≥ 3 mô-đun từ M7–M10); vẫn có đầy đủ video demo dự phòng 3–5 phút có phụ đề và sổ tài sản | [media/demo-ck11.webm](../media/demo-ck11.webm), [media/demo-ck11.srt](../media/demo-ck11.srt), [media/so_tai_san.md](../media/so_tai_san.md) |

## 2. Tám sản phẩm bàn giao bắt buộc (Mục III.2 Đề thi)

| # | Sản phẩm bàn giao | Trạng thái & Vị trí tệp trong kho | Việc nhóm cần hoàn tất khi nộp chính thức |
|---|---|---|---|
| **1** | Kho mã nguồn GitHub | Kho Git cục bộ sạch, lịch sử commit tách `test:` và `feat:`, `README.md` chạy trong 3 lệnh (≤ 5 lệnh) | Tạo repo GitHub private, `git push`, mời giảng viên làm cộng tác viên |
| **2** | Bản phát hành (`release v1.0`) | Script `python -m scripts.package_release` đóng gói `dist/CK11_VanThuAI_v1.0.zip` sạch (không `.venv`, `node_modules`, `runtime`, `.env`) | Gắn thẻ `v1.0` và phát hành GitHub Release trước hạn M3 |
| **3** | Bộ dữ liệu | `data/` (40 DOCX mô phỏng `VB001..VB040`, kho tri thức, 30 câu vàng, 16 câu dev, 10 câu ngoài, 12 nhiệm vụ Agent), `scripts/seed.py`, `docs/data_card.md` | Đã hoàn chỉnh và tái lập được 100% |
| **4** | Tài liệu kỹ thuật | `docs/SRS.md`, `spec.md`, `docs/kien_truc.md`, `docs/danh_gia.md`, `docs/chi_so.md`, `docs/huong_dan_trien_khai.md`, `docs/huong_dan_su_dung.md` | Đã hoàn chỉnh kèm sơ đồ Mermaid, ảnh chụp màn hình và lệnh tái lập |
| **5** | Hồ sơ quản trị & đề xuất triển khai | `docs/ho_so_quan_tri.md`, `docs/roi.md` | Đã hoàn chỉnh theo đúng biểu mẫu Sổ tay |
| **6** | Hồ sơ quản lý nhóm | `docs/quan_ly_nhom/` (`cam_ket_nhom.md`, `ke_hoach.md`, `bien_ban_01..04.md`, `nhat_ky_tuan_1..3.md`, mẫu `danh_gia_cheo.md`), `docs/khai_bao_ai.md` | Đã có cam kết (28/11), 4 biên bản họp (28/11, 01/12, 04/12, 11/12), nhật ký 3 tuần. Còn: mỗi người nộp riêng phiếu đánh giá chéo trên MS Teams |
| **7** | Video demo dự phòng | `media/demo-ck11.webm` (~3,9 phút, quay luồng chính đầu–cuối có phụ đề trong khung hình, gồm cảnh từ chối văn bản mật và ghi sổ văn bản đến) + `media/demo-ck11.srt` + `media/kich_ban_demo.md` | Đã hoàn chỉnh (nhóm có thể thu âm thuyết minh thêm nếu muốn) |
| **8** | Bài trình bày bảo vệ | `media/bao_ve_CK11.pptx` (đúng 10 trang chiếu) + `docs/cau_hoi_bao_ve.md` (10 câu hỏi dự kiến kèm tệp bằng chứng mở trong 10 giây) | Đã hoàn chỉnh |
