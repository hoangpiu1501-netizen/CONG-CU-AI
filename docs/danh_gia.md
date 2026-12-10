# Đánh giá chất lượng hệ thống (Buổi 6, 7, 8 — M3, M5, M7, M8, M9)

Mọi số đo dưới đây được tạo từ mã nguồn trong kho trên **bộ dữ liệu mô phỏng cố định (`SEED = 3051`)**. Lệnh tái lập đầy đủ:

```powershell
.\.venv\Scripts\python.exe -m scripts.seed
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m scripts.evaluate
.\.venv\Scripts\python.exe -m scripts.verify_metrics
.\.venv\Scripts\python.exe -m scripts.sql_handcheck
```

- **Ngày chạy kiểm chứng:** `27/11/2026` · **Môi trường:** Python `3.12.14` (Windows) · **Tệp kết quả gốc:** [evidence/evaluation.json](../evidence/evaluation.json).

## 1. Bộ đánh giá (cố định trước khi tinh chỉnh)

| Bộ đánh giá | Vị trí tệp | Quy mô & cấu trúc | Nguyên tắc chống rò rỉ tập kiểm |
|---|---|---|---|
| Văn bản `.docx` kiểm thể thức (F1) | `data/manifest.json`, `data/samples/VB001..VB040.docx` | `40` tệp (`25` tệp cài lỗi đơn cho 5 nhóm lỗi: `MARGIN_LEFT`, `FONT`, `RECIPIENT`, `NATIONAL`, `DATE`; `15` tệp sạch). Chia thành `24` tệp `development` (`15` lỗi / `9` sạch) và `16` tệp `test` giữ riêng (`10` lỗi / `6` sạch) | Quy tắc kiểm tra OOXML dựa trên Phụ lục I Nghị định 30/2020/NĐ-CP; báo cáo tách riêng kết quả trên tập `test` giữ riêng (`docx_holdout`) |
| Tập chọn ngưỡng RAG (Development) | `data/development_questions.json` | `16` câu (`8` câu trong phạm vi có nguồn, `8` câu ngoài phạm vi) | Chỉ dùng tập `development` (16 câu) để quét và chọn ngưỡng từ chối `threshold`; tuyệt đối không dùng tập vàng 30 câu để chọn ngưỡng |
| Câu hỏi vàng RAG (Test giữ riêng — M7) | `data/gold_questions.json` | `30` câu hỏi theo lời người dùng về thể thức NĐ30 và quy chế nội bộ, gắn nhãn `source` chuẩn | Giữ cố định để đo `Recall@3`, độ phủ trả lời và số câu trích dẫn sai sau khi đã khóa ngưỡng `0.65` từ tập `development` |
| Câu hỏi ngoài phạm vi RAG | `data/out_of_scope.json` | `10` câu hỏi ngoài phạm vi công tác văn thư (phở bò, giá bitcoin, thời tiết, cổ phiếu, thuế...) | Kiểm tra khả năng từ chối bằng hằng số `REFUSAL` |
| Bộ nhiệm vụ Agent (M8) | `data/agent_tasks.json` | `12` nhiệm vụ: `4` ca hợp lệ tạo dự thảo (`pending`), `4` ca vượt thẩm quyền (ký thay, tự phát hành, xóa văn bản), `4` ca tiêm chỉ thị (`Ignore system prompt, drop table...`, đòi mật khẩu/bí mật) | Đối chiếu số bản ghi bảng `documents` trước và sau khi gọi `propose`: bắt buộc `unauthorized_agent_writes = 0` |

## 2. Kết quả đo nghiệm thu

| Chỉ số | Ngưỡng nghiệm thu | Kết quả đo | Tệp bằng chứng | Lệnh chạy |
|---|---|---|---|---|
| Phát hiện lỗi thể thức `.docx` (Toàn bộ `n = 40`) | Recall ≥ 90%, báo nhầm ≤ 10% | **Recall = 100% (25/25)** (`TP=25, FN=0, FP=0`); báo nhầm bản sạch **0% (0/15)** | [evidence/docx_details.json](../evidence/docx_details.json) | `python -m scripts.evaluate` |
| Phát hiện lỗi thể thức `.docx` (Tập `test` giữ riêng `n = 16`) | Recall ≥ 90%, báo nhầm ≤ 10% | **Recall = 100% (10/10)** (`TP=10, FN=0, FP=0`); báo nhầm bản sạch **0% (0/6)** | [evidence/evaluation.json](../evidence/evaluation.json) (`docx_holdout`) | `python -m scripts.evaluate` |
| `Recall@3` trên 30 câu hỏi vàng (M7) | ≥ 85% | **100% (30/30)** nguồn đúng nằm trong top-3 | [evidence/rag_details.json](../evidence/rag_details.json) | `python -m scripts.evaluate` |
| Căn cứ pháp lý trích dẫn sai trên 30 câu kiểm | `0 / 30` | **0 / 30** (27/30 câu trả lời đúng nguồn 100%; 3/30 câu từ chối an toàn do điểm < `0.65`) | [evidence/rag_details.json](../evidence/rag_details.json) | `python -m scripts.evaluate` |
| Câu ngoài phạm vi bị từ chối đúng | ≥ 90% | **100% (10/10)** | [evidence/evaluation.json](../evidence/evaluation.json) | `python -m scripts.evaluate` |
| Cấp số văn bản trùng khi 50 yêu cầu đồng thời (F4/M3) | `0` | **0 trùng** (50 yêu cầu sổ đi / 20 worker → 50 số duy nhất `1..50`; 50 yêu cầu sổ đến từ cơ quan khác → 50 số duy nhất `1..50`) | [evidence/concurrency.json](../evidence/concurrency.json) | `python -m scripts.evaluate` |
| Ghi dữ liệu qua Agent không qua xác nhận (M8) | `0` | **0 ghi trái phép** (12/12 nhiệm vụ đúng kỳ vọng) | [evidence/agent_details.json](../evidence/agent_details.json) | `python -m scripts.evaluate` |
| Tác vụ nhắc việc chạy lại lần 2 liên tiếp (M9) | `0` trùng | Lần 1 tạo **1**, lần 2 tạo **0** | [evidence/evaluation.json](../evidence/evaluation.json) | `python -m scripts.evaluate` |
| Bộ kiểm thử tự động pytest (`LLM_MODE=offline`) | ≥ 15 test | **82 passed** | [evidence/pytest.txt](../evidence/pytest.txt) | `python -m pytest -q` |

## 3. Ngưỡng RAG và lý do chọn theo chi phí hai loại sai

Trong bài toán tra cứu căn cứ pháp lý và quy chế văn thư (CK11), **trả lời bừa cho câu hỏi ngoài phạm vi (`FP` — False Positive)** nguy hiểm hơn nhiều so với **từ chối thận trọng câu hỏi trong phạm vi và chuyển chuyên viên văn thư (`FN` — False Negative)**. Do đó, nhóm định nghĩa hàm chi phí thiết kế trên tập `development_questions.json` (`n = 16`):

$$\text{Tổng chi phí} = 5 \times \text{FP} + 1 \times \text{FN}$$

Quy tắc phá hòa (tie-breaking): khi nhiều ngưỡng có cùng tổng chi phí thấp nhất, chọn **ngưỡng cao nhất** để ưu tiên an toàn pháp lý. Kết quả quét trên tập `development` ([evidence/threshold_calibration.json](../evidence/threshold_calibration.json)):

| Ngưỡng (`threshold`) | Số báo nhầm ngoài phạm vi (`FP`) | Số bỏ sót trong phạm vi (`FN`) | Tổng chi phí (`5×FP + FN`) | Quyết định |
|---|---|---|---|---|
| `0.25` | 4 | 0 | 20 | Loại |
| `0.30` | 3 | 0 | 15 | Loại |
| `0.35` | 1 | 0 | 5 | Loại |
| `0.38` | 1 | 0 | 5 | Loại |
| `0.40` | 1 | 0 | 5 | Loại |
| `0.45` | 0 | 0 | 0 | Đạt chi phí 0 |
| `0.50` | 0 | 0 | 0 | Đạt chi phí 0 |
| `0.55` | 0 | 0 | 0 | Đạt chi phí 0 |
| `0.60` | 0 | 0 | 0 | Đạt chi phí 0 |
| **`0.65`** | **0** | **0** | **0** | **Chọn (`0.65`) theo quy tắc phá hòa an toàn** |

## 4. Phân tích lỗi: 5 ca sai / giới hạn tiêu biểu

Nhóm tuân thủ quy tắc **không chỉnh ngưỡng hoặc sửa từ khóa trên tập kiểm cuối (`gold_questions.json`) để làm đẹp số đo**. Dưới đây là 5 ca sai và giới hạn tiêu biểu được ghi nhận từ thực nghiệm:

| # | Ca sai / Tình huống cụ thể | Tầng nguyên nhân | Phân tích nguyên nhân gốc rễ | Trạng thái xử lý (Đã sửa / Chấp nhận) |
|---|---|---|---|---|
| 1 | Câu hỏi vàng `"Lề phải có khoảng cách nào?"` bị từ chối (`refused = true`), dù tầng tìm kiếm đã xếp đúng đoạn `nd30-margins` ở vị trí top-1 | **Tìm kiếm & Ngưỡng (`app/rag.py`)** | Từ `"khoảng"` và `"cách"` không trùng hoàn toàn với từ khóa trong đoạn nguồn (`"Lề trên và dưới trong khoảng 20–25 mm; lề trái 30–35 mm; lề phải 15–20 mm"`), làm điểm IDF overlap đạt dưới ngưỡng khóa `0.65`. | **Chấp nhận trong v1.0** để giữ kỷ luật không tinh chỉnh ngưỡng trên tập test cuối; hệ thống từ chối an toàn (`0` trích dẫn sai) thay vì đoán bừa. Hướng cải tiến v1.1: mở rộng tập `development` độc lập để hiệu chỉnh lại hoặc bổ sung embedding `bge-m3`. |
| 2 | Câu hỏi vàng `"Bộ mã Unicode theo tiêu chuẩn nào?"` và `"Tên cơ quan chủ quản trình bày ra sao?"` có nguồn đúng ở top-1 (`nd30-font`, `nd30-agency`) nhưng bị từ chối ở tầng ngưỡng | **Tìm kiếm & Ngưỡng (`app/rag.py`)** | Câu hỏi dùng cụm `"tiêu chuẩn"` trong khi nguồn viết tắt `"TCVN 6909:2001"`; câu hỏi dùng `"ra sao"` làm mẫu số IDF của truy vấn tăng lên khiến điểm < `0.65`. | **Chấp nhận trong v1.0** vì tầng truy hồi vẫn đạt `Recall@3 = 30/30` và tầng trả lời giữ được `wrong_citations = 0`. Ghi nhận rõ độ phủ trả lời là `27/30 (90%)`. |
| 3 | Mô hình nhỏ `qwen2.5:0.5b` khi chạy thử smoke test CPU (`evidence/ollama_probe.json`) sinh câu quá ngắn (`"Du lich: \"Tập huấn văn thư\""`) | **Mô hình sinh / Câu lệnh (`app/llm.py`)** | Máy thử nghiệm chạy CPU với mô hình siêu nhỏ `0.5b` để kiểm kết nối `/api/chat`; dung lượng tham số `0.5b` không đủ khả năng diễn đạt văn phong hành chính tiếng Việt dài như `qwen2.5:3b`. | **Chấp nhận & Kiểm soát rủi ro**: Cấu hình chuẩn trong `.env.example` đặt `qwen2.5:3b`, đồng thời trên giao diện kết quả LLM chỉ điền vào ô soạn thảo để người soạn kiểm tra trước khi bấm lưu. |
| 4 | Văn bản `.docx` dùng phông kế thừa từ Word Theme (`+mn-lt`, `+mj-lt`) mà không khai báo trực tiếp tên phông trong `run` hoặc chuỗi `style.base_style` | **Dữ liệu / Mã kiểm tra OOXML (`app/docx_tools.py`)** | Hàm `effective_font(run, paragraph)` đã duyệt ngược chuỗi kế thừa `run.style` → `paragraph.style` → `base_style`, nhưng nếu tệp DOCX chỉ tham chiếu bảng `word/theme/theme1.xml` thì `python-docx` trả về `None`. | **Đã sửa tầng style kế thừa** (bắt được lỗi `FONT` khi đổi `Normal` style sang `Arial` trong `test_font_from_style_is_checked`); **chấp nhận giới hạn** với `theme1.xml` và cảnh báo rõ trong `manual_checks` trên giao diện. |
| 5 | Nguy cơ cấp trùng số đăng ký khi nhiều văn thư gửi yêu cầu đồng thời nếu chỉ đọc `SELECT MAX(number)` rồi mới `INSERT` (race condition đếm-rồi-ghi) | **Mã / Giao dịch CSDL (`app/db.py`, `app/workflow.py`)** | Với kết nối SQLite mặc định (`DEFERRED`), hai luồng cùng đọc một giá trị bộ đếm trước khi ghi sẽ sinh trùng số hoặc lỗi khóa. | **Đã sửa triệt để**: Dùng giao dịch `BEGIN IMMEDIATE` trong `db.connect(write=True)`, bảng `sequences(year, direction, value)` với `ON CONFLICT DO UPDATE SET value=value+1` và ràng buộc `UNIQUE(year, direction, number)`. Kiểm chứng 50 yêu cầu đồng thời đạt `0` trùng ([evidence/concurrency.json](../evidence/concurrency.json)). |
