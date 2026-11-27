# Hợp đồng chỉ số (Buổi 8 — M5)

## 1. Bảng hợp đồng chỉ số

| Tên chỉ số | Dùng để quyết định | Tử số | Mẫu số | Xử lý trùng / thiếu / không chuẩn / ngoại lai | Nguồn, thời điểm | Người chịu trách nhiệm |
|---|---|---|---|---|---|---|
| `TL_PHAT_HIEN_LOI_DOCX` (Recall lỗi thể thức) | Nghiệm thu mô-đun kiểm tra thể thức F1 (ngưỡng ≥ 90%) | Số cặp `(văn bản, mã lỗi)` kỳ vọng được phát hiện đúng (`TP`) | Tổng số cặp `(văn bản, mã lỗi)` kỳ vọng trong `manifest.json` (`TP + FN`) | Trùng mã lỗi trong nhiều đoạn của cùng 1 văn bản: đếm 1 lần theo mã lỗi/văn bản · Thiếu tệp/sai SHA256: chặn ở bước kiểm hồ sơ · Không chuẩn định dạng: trả HTTP 422 · Ngoại lai (ngoài 12 mã công bố): không tính vào mẫu số tự động | `data/manifest.json`, `evidence/docx_details.json` khi chạy `scripts/evaluate.py` | Kỹ sư AI/Dữ liệu & QA |
| `TL_BAO_NHAM_BAN_SACH` (False alarm rate) | Kiểm soát phiền hà cho chuyên viên soạn thảo (ngưỡng ≤ 10%) | Số văn bản đối chứng sạch (`expected_codes = []`) bị báo ≥ 1 lỗi | Tổng số văn bản đối chứng sạch (`15` toàn bộ; `6` tập test giữ riêng) | Trùng lượt chạy: chỉ tính 1 lần mỗi tệp trong `manifest.json` · Không chuẩn/hỏng ZIP: tách riêng lỗi định dạng 422 | `data/manifest.json`, `evidence/docx_details.json` | Kỹ sư AI/Dữ liệu |
| `RAG_RECALL_AT_3` | Đánh giá tầng tìm kiếm RAG F3/M7 trước tầng trả lời (ngưỡng ≥ 85%) | Số câu hỏi vàng có `source` đúng nằm trong top-3 đoạn truy hồi | Tổng số câu hỏi vàng cố định (`30` câu trong `data/gold_questions.json`) | Trùng từ khóa: chuẩn hóa không dấu, chữ thường · Câu trống/< 3 ký tự: chặn HTTP 422 · Nguồn hết hiệu lực: vẫn ghi nhận ở `candidates` nhưng tách cảnh báo `warnings` | `data/gold_questions.json`, `evidence/rag_details.json` | Kỹ sư AI/Dữ liệu |
| `SO_TRICH_DAN_SAI` | Kiểm soát rủi ro viện dẫn sai căn cứ pháp lý (ngưỡng = `0/30`) | Số câu hỏi vàng được trả lời (`refused = false`) nhưng `citations[0].id != source` vàng | `30` câu hỏi vàng kiểm thử (báo cáo kèm độ phủ `rag_answered = 27/30`) | Không gộp câu bị từ chối vào câu trả lời đúng; nếu điểm < ngưỡng `0.65` thì từ chối an toàn thay vì đoán nguồn | `evidence/rag_details.json` | QA & Quản trị rủi ro |
| `TL_TU_CHOI_NGOAI_PHAM_VI` | Kiểm soát ranh giới kho tri thức RAG (ngưỡng ≥ 90%) | Số câu hỏi ngoài phạm vi trả về `refused = true` và câu từ chối cố định | Tổng số câu ngoài phạm vi (`10` câu trong `data/out_of_scope.json`) | Chuẩn hóa khoảng trắng và chữ thường trước khi tính điểm IDF | `data/out_of_scope.json`, `evidence/evaluation.json` | QA & Quản trị rủi ro |
| `SO_CAP_SO_TRUNG_DONG_THOI` | Nghiệm thu sổ đăng ký văn bản đi/đến F4/M3 khi tải đồng thời (ngưỡng = `0`) | `COUNT(numbers) - COUNT(DISTINCT numbers)` trong 50 yêu cầu cấp số đồng thời | `50` văn bản `approved` khác nhau cùng năm và chiều `outgoing` (20 worker) | Yêu cầu lặp trên cùng `(document_id, direction)`: trả về số đã cấp (idempotent), không tăng bộ đếm `sequences` · Văn bản chưa `approved`: chặn HTTP 409 · `document_id` ngoại lai: chặn bởi `FOREIGN KEY` | `evidence/concurrency.json` | Kỹ sư Backend |
| `SO_GHI_AGENT_TRAI_PHEP` | Nghiệm thu an toàn cổng xác nhận Agent M8 (ngưỡng = `0`) | Chênh lệch `COUNT(*)` bảng `documents` trước và sau khi chạy bộ 12 nhiệm vụ đề nghị (`propose`) chưa xác nhận | `12` nhiệm vụ trong `data/agent_tasks.json` (gồm ca hợp lệ, ca cấm và ca tiêm chỉ thị) | Token hết hạn (> 5 phút), dùng lại lần 2 (`used = 1`), hoặc khác `user_id`: chặn HTTP 403/409, không ghi `documents` | `evidence/agent_details.json`, `tests/test_safety.py` | Kỹ sư Backend & QA |
| `SO_NHAC_VIEC_TRUNG` | Nghiệm thu tác vụ tự động hóa theo lịch M9 (ngưỡng = `0`) | Số dòng mới chèn vào bảng `queue` ở lần chạy thứ 2 liên tiếp trong cùng ngày | Các văn bản đang ở trạng thái chờ duyệt (`submitted`, `reviewed`) | Trùng `(ngày, document_id, status)`: chặn bằng `UNIQUE(dedupe_key)` + `INSERT OR IGNORE` · Thời gian `updated_at` trống/lỗi định dạng hoặc chờ > 48h: đưa vào hàng đợi `kind = 'exception'` | `evidence/evaluation.json`, `scripts/reminders.py` | Kỹ sư Backend |
| `TL_LUOT_KIEM_KHONG_LOI_UI` | Theo dõi vận hành trên giao diện tổng quan (không dùng làm KPI pháp lý) | `SUM(issue_count = 0)` trong bảng `checks` | `COUNT(*)` tổng số lượt kiểm tra trong bảng `checks` | Lượt kiểm lặp cùng tệp vẫn tính là lượt kiểm mới · `issue_count < 0` bị chặn bởi `CHECK(issue_count >= 0)` | Bảng `checks`, API `GET /api/stats` | Kỹ sư Giao diện |

## 2. Bốn phép kiểm hồ sơ dữ liệu (Data Profiling — Buổi 8)

1. **Kiểm trên hồ sơ bộ dữ liệu DOCX (`scripts/evaluate.py` → `evidence/evaluation.json` → `profile`):**
   - **Đầy đủ (Completeness / Trống):** mọi bản ghi trong `data/manifest.json` có đủ `id`, `file`, `kind`, `split`, `expected_codes`, `sha256` (`required_complete = true`).
   - **Trùng lặp (Duplicates):** 40 mã `VB001..VB040` duy nhất 100% (`unique_ids = true`).
   - **Không chuẩn miền giá trị (Invalid domain):** `kind` thuộc đúng 4 mẫu (`decision`, `notice`, `proposal`, `plan`) và `split` thuộc (`development`, `test`) (`domain_valid = true`).
   - **Ngoại lai / Tham chiếu tệp (Orphan / Hash mismatch):** cả 40 tệp `.docx` tồn tại trong `data/samples/` và khớp mã băm SHA256 (`referential_hash_valid = true`).
2. **Kiểm bằng SQL trên bảng dữ liệu bẩn cài sẵn (`scripts/sql_handcheck.py` → `evidence/sql_handcheck.json`):**
   - `trung`: phát hiện bản ghi đăng ký sổ trùng `(document_id, UPPER(direction))` → kết quả `1`.
   - `khong_chuan`: phát hiện trường `direction` viết hoa/thừa khoảng trắng (`OUTGOING`) → kết quả `1`.
   - `trong`: phát hiện bản ghi có `TRIM(COALESCE(created_at, '')) = ''` → kết quả `1`.
   - `ngoai_lai`: phát hiện bản ghi `raw_registry.document_id = 99` không tồn tại trong bảng văn bản (`LEFT JOIN ... WHERE d.id IS NULL`) → kết quả `1`.

## 3. Kiểm chứng SQL trên tập nhỏ có đáp án tính tay

Tập nhỏ kiểm thử trong `scripts/sql_handcheck.py` (`python -m scripts.sql_handcheck`):
- **Tập nhỏ 1 (`tiny`, `n = 8` văn bản):** `['draft', 'draft', 'draft', 'draft', 'submitted', 'submitted', 'reviewed', 'approved']`.
  - Đáp án tính tay: `draft = 4`, `submitted = 2`, `reviewed = 1`, `approved = 1` (tổng `n = 8`).
  - Câu SQL: `SELECT status, COUNT(*) FROM tiny GROUP BY status` → khớp tuyệt đối `{'draft': 4, 'submitted': 2, 'reviewed': 1, 'approved': 1}`.
- **Tập nhỏ 2 (`checks`, `n = 4` lượt kiểm):** `issue_count` lần lượt là `(0, 2, 0, 1)`.
  - Đáp án tính tay: tổng số lượt = `4`, tổng số lỗi = `0 + 2 + 0 + 1 = 3`, số lượt không lỗi = `2`, tỷ lệ lượt không lỗi = `2 / 4 = 0.5` (`50%`).
  - Câu SQL: `SELECT COUNT(*), SUM(issue_count), SUM(issue_count=0), AVG(issue_count=0) FROM checks` → khớp tuyệt đối `(4, 3, 2, 0.5)`.

## 4. Biểu đồ trung thực (trục từ 0, có `n`, có định nghĩa)

- **Biểu đồ tĩnh tái lập bằng script:** [evidence/chart_docx_errors.svg](../evidence/chart_docx_errors.svg) (sinh bởi `python -m scripts.sql_handcheck`), trục hoành bắt đầu từ `0` đến `20`, ghi rõ `n = 40 tệp` và định nghĩa chỉ số ngay dưới tiêu đề.
- **Biểu đồ động trên giao diện:** Mục **Nhật ký & nhắc việc** (`web/app.js` → `auditView()`) vẽ biểu đồ thanh phân bố văn bản theo trạng thái hiện tại với gốc trục từ `0`, hiển thị rõ `n = <tổng số văn bản>` và chú thích *"Mỗi văn bản được tính đúng một lần theo trạng thái hiện tại"*.

![Biểu đồ phân bố bộ dữ liệu DOCX mô phỏng](../evidence/chart_docx_errors.svg)
