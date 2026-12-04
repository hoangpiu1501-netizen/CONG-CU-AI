# Kiến trúc hệ thống, API và Cơ sở dữ liệu (CK11)

## 1. Sơ đồ thành phần (Mermaid)

```mermaid
flowchart LR
  U["Người dùng (4 vai trò phiên HttpOnly)"] --> W["Giao diện Web (HTML / CSS / JS)"]
  W -- "HTTP / JSON + Cookie" --> A["FastAPI + Kiểm quyền & Ràng buộc"]
  A --> D[("SQLite WAL (PK / UNIQUE / CHECK / Trigger)")]
  A --> C["Mô-đun Kiểm tra OOXML DOCX (12 mã lỗi NĐ30)"]
  A --> R["Mô-đun RAG Trích xuất & Đối chiếu mâu thuẫn"]
  R --> K[("Kho tri thức JSON theo Mục/Điều & Hiệu lực")]
  A --> L["Adapter Ollama Cục bộ (/api/chat, temp=0)"]
  L -. "Hạ cấp an toàn khi offline" .-> T["Chế độ Mẫu (Giữ nguyên đầu vào)"]
  A --> G["Agent Đề nghị (Allowlist)"]
  G --> H["Cổng xác nhận Token (5 phút, 1 lần, gắn chủ sở hữu)"]
  H --> D
  S["Tác vụ theo lịch (cron / Task Scheduler)"] --> Q["Nhắc việc Idempotent & Hàng đợi Ngoại lệ"]
  Q --> D
```

Máy chủ không cấp quyền cho LLM truy cập trực tiếp CSDL hoặc tự gọi công cụ ghi. Agent chỉ là bộ định tuyến có danh sách cho phép (`allowlist`) cố định; mọi thao tác tạo dự thảo qua Agent phải đi qua cổng xác nhận token trong mã (`app/agent.py`). Mô-đun RAG trả lời trích xuất trực tiếp từ kho đã biên soạn để đảm bảo không bịa đặt căn cứ pháp lý.

## 2. Luồng chính (sequenceDiagram — khớp mã nguồn `app/`)

```mermaid
sequenceDiagram
  actor Editor as Người soạn (editor)
  actor Reviewer as Người kiểm soát (reviewer)
  actor Leader as Lãnh đạo (leader)
  actor Clerk as Văn thư (clerk)
  participant UI as web/app.js
  participant API as app/main.py
  participant AI as app/llm.py & rag.py & agent.py
  participant WF as app/workflow.py & docx_tools.py
  participant DB as app/db.py (SQLite WAL)

  Editor->>UI: Nhập dự thảo, bấm "Gợi ý diễn đạt" / "Đối chiếu văn bản cũ"
  UI->>API: POST /api/drafts/generate & POST /api/drafts/compare
  API->>AI: llm.generate(payload) [temp=0] & Retriever().compare_draft()
  AI-->>API: Gợi ý + prompt_eval_count + cảnh báo mâu thuẫn
  API->>DB: audit(c, 'editor', 'draft.generate' / 'draft.compare')
  Editor->>UI: Bấm "Agent đề nghị lưu" -> Xem modal -> Bấm "Xác nhận lưu"
  UI->>API: POST /api/agent/propose -> POST /api/agent/confirm
  API->>AI: agent.propose() [tạo token 5 phút] -> agent.confirm(token, confirmed=True)
  AI->>DB: BEGIN IMMEDIATE -> UPDATE proposals SET used=1 -> insert_draft()
  Editor->>UI: Tải DOCX & Kiểm tra thể thức
  UI->>API: POST /api/check (multipart .docx <= 5 MiB)
  API->>WF: inspect_docx(raw) [12 mã lỗi NĐ30 + vị trí OOXML]
  Editor->>API: POST /api/documents/{id}/transition (action='submit')
  Reviewer->>API: POST /api/documents/{id}/transition (action='review')
  Leader->>API: POST /api/documents/{id}/transition (action='approve')
  Clerk->>API: POST /api/registry (document_id, direction='outgoing')
  API->>WF: register(db, doc_id, 'outgoing', user)
  WF->>DB: BEGIN IMMEDIATE -> UPSERT sequences -> INSERT registry -> audit()
```

## 3. Danh mục API

| Phương thức & Đường dẫn | Quyền yêu cầu | Chức năng chính | Mã trạng thái trả về |
|---|---|---|---|
| `GET /api/health` | Công khai | Kiểm tra trạng thái cấu hình máy chủ (`demo`, `llm_mode`) | `200` |
| `POST /api/auth/demo` | Công khai (chỉ khi `DEMO_MODE=true`) | Đăng nhập mô phỏng theo vai trò (`editor`, `reviewer`, `leader`, `clerk`) | `200`, `403` (khi tắt demo), `422` |
| `POST /api/auth/login` | Công khai | Đăng nhập bằng mật khẩu cấu hình từ biến môi trường | `200`, `401`, `422` |
| `GET /api/auth/me`, `POST /api/auth/logout` | Đã đăng nhập | Xem thông tin phiên hiện tại / Hủy phiên đăng nhập | `200`, `401` |
| `POST /api/drafts/generate` | `editor` | Gọi Ollama cục bộ (`temperature=0`) gợi ý diễn đạt hoặc fallback mẫu; không tự lưu | `200`, `401`, `403`, `422` |
| `POST /api/drafts/compare` | Đã đăng nhập | Đối chiếu dự thảo mới với văn bản đã lưu & quy chế nội bộ để cảnh báo mâu thuẫn | `200`, `401`, `422` |
| `GET /api/documents`, `POST /api/documents` | Đọc: mọi vai trò; Ghi: `editor` | Lấy danh sách văn bản / Tạo mới dự thảo ở trạng thái `draft` | `200`, `201`, `401`, `403`, `422` |
| `GET /api/documents/{id}`, `PUT /api/documents/{id}` | Đọc: mọi vai trò; Sửa: `editor` sở hữu khi `status='draft'` | Xem chi tiết / Cập nhật dự thảo chưa trình | `200`, `401`, `403`, `404`, `409`, `422` |
| `POST /api/documents/{id}/transition` | Theo bước (`editor` / `reviewer` / `leader`) | Chuyển bước `submit` → `review` → `approve` hoặc `return` (bắt buộc ghi lý do) | `200`, `401`, `403`, `404`, `409`, `422` |
| `GET /api/documents/{id}/download` | Đã đăng nhập | Xuất tệp `.docx` theo thể thức NĐ30, luôn gắn nhãn dự thảo AI hỗ trợ | `200`, `401`, `404` |
| `POST /api/check` | Đã đăng nhập | Kiểm tra thể thức tệp `.docx` tải lên (≤ 5 MiB) trong bộ nhớ, trả vị trí & điều khoản; từ chối `422` tệp có dấu độ mật (ghi `docx.refused`) | `200`, `401`, `413`, `422` |
| `POST /api/rag/ask`, `GET /api/knowledge` | Đã đăng nhập | Hỏi đáp căn cứ pháp lý có trích dẫn, từ chối ngoài phạm vi, cảnh báo hết hiệu lực | `200`, `401`, `422` |
| `POST /api/agent/propose` | `editor` | Agent kiểm tra allowlist và tạo đề nghị lưu dự thảo kèm token xác nhận 5 phút | `200`, `401`, `422` |
| `POST /api/agent/confirm` | `editor` (đúng chủ đề nghị) | Xác nhận token 1 lần để thực sự tạo bản ghi dự thảo trong CSDL | `201`, `401`, `403`, `409`, `422` |
| `GET /api/registry`, `POST /api/registry` | Đọc: mọi vai trò; Ghi: `clerk` | Xem sổ đăng ký (gồm văn bản đến từ ngoài) / Cấp số tự động văn bản đi (cần `approved`) và văn bản đến nội bộ | `200`, `401`, `403`, `404`, `409`, `422` |
| `POST /api/registry/incoming` | `clerk` | Ghi sổ văn bản đến từ cơ quan khác (cơ quan gửi, số/ký hiệu gốc, ngày văn bản, ngày đến, trích yếu); số đến dùng chung bộ đếm `incoming`; gửi lại cùng văn bản trả số cũ | `201`, `200` (đã có), `401`, `403`, `422` |
| `POST /api/automation/run` | `clerk` | Chạy tác vụ nhắc việc idempotent theo ngày/văn bản/bước; quá 48h vào `exception` | `200`, `401`, `403` |
| `GET /api/queue`, `GET /api/audit`, `GET /api/stats` | Đã đăng nhập | Xem hàng đợi nhắc việc/ngoại lệ, nhật ký bất biến và thống kê biểu đồ | `200`, `401` |
| `GET /api/samples`, `GET /api/samples/{name}` | Đã đăng nhập | Danh sách và tải tệp trong 40 văn bản `.docx` mô phỏng (`VB001..VB040`) | `200`, `401`, `404` |

Tài liệu OpenAPI tương tác: `/docs`; lược đồ JSON: `/openapi.json`. CORS chỉ cho phép danh sách nguồn cụ thể trong `ALLOWED_ORIGINS` (cấm dùng `"*"`, mã sẽ dừng ngay nếu cấu hình chứa `"*"`).

## 4. Lược đồ dữ liệu và ràng buộc CSDL (`app/db.py`)

```mermaid
erDiagram
  DOCUMENTS ||--o{ REGISTRY : registered
  DOCUMENTS ||--o{ QUEUE : reminds
  SEQUENCES ||--o{ INCOMING_DOCUMENTS : numbers
  DOCUMENTS {
    int id PK
    text kind "CHECK in (decision,notice,proposal,plan)"
    text title "CHECK length(trim(title))>0"
    text payload
    text status "CHECK in (draft,submitted,reviewed,approved)"
    text owner
    text created_at
    text updated_at
  }
  REGISTRY {
    int id PK
    int document_id FK "UNIQUE(document_id,direction)"
    int year
    text direction "CHECK in (incoming,outgoing)"
    int number "CHECK number>0, UNIQUE(year,direction,number)"
    text created_at
  }
  INCOMING_DOCUMENTS {
    int id PK
    int year "CHECK between 2000 and 2200"
    int number "CHECK number>0, UNIQUE(year,number)"
    text sender "CHECK length(trim)>0"
    text original_number "UNIQUE(sender,original_number,issued_on)"
    text issued_on
    text received_on "CHECK received_on>=issued_on"
    text subject
    text created_by
    text created_at
  }
  SEQUENCES {
    int year PK "CHECK between 2000 and 2200"
    text direction PK "CHECK in (incoming,outgoing)"
    int value "CHECK value>0"
  }
  PROPOSALS {
    text token_hash PK
    text user_id
    text payload
    real expires_at
    int used "CHECK in (0,1)"
  }
  QUEUE {
    int id PK
    text dedupe_key "UNIQUE (day:doc_id:status)"
    int document_id FK
    text kind "CHECK in (reminder,exception)"
    text message
    text created_at
    int resolved "CHECK in (0,1)"
  }
  AUDIT {
    int id PK
    text at
    text actor
    text action
    text entity
    text detail
  }
```

- **Chống cấp trùng số khi đồng thời:** `Database.connect(write=True)` mở giao dịch `BEGIN IMMEDIATE` để khóa ghi trước khi đọc/cập nhật bảng `sequences(year, direction, value)` và chèn vào `registry` có ràng buộc `UNIQUE(year, direction, number)` và `UNIQUE(document_id, direction)`. Văn bản đến từ cơ quan khác vào bảng `incoming_documents` nhưng lấy số từ cùng bộ đếm `(year, 'incoming')` trong cùng giao dịch, nên hai đường ghi sổ đến không thể trùng số (`tests/test_incoming.py`: 40 yêu cầu đồng thời → 40 số duy nhất).
- **Chống phát hành trái phép ở tầng CSDL:** Cột `documents.status` có `CHECK(status IN ('draft','submitted','reviewed','approved'))`; mọi câu lệnh SQL cố ghi trạng thái `'published'` đều bị SQLite từ chối với `IntegrityError`.
- **Nhật ký bất biến (Append-only Audit):** Hai trigger `audit_no_update` và `audit_no_delete` chặn mọi câu lệnh `UPDATE` và `DELETE` trên bảng `audit`.

## 5. Quyết định kiến trúc (ADR: Bối cảnh → Lựa chọn → Lý do → Hệ quả)

| Mã ADR | Bối cảnh | Lựa chọn kiến trúc | Lý do chọn | Hệ quả & Giới hạn |
|---|---|---|---|---|
| **ADR-01** | Kiểm tra thể thức văn bản hành chính theo Nghị định 30/2020/NĐ-CP đòi hỏi vị trí lỗi chính xác và không được đoán bừa | Kiểm tra trực tiếp cây XML của `.docx` (OOXML qua `python-docx`) cho 12 mã lỗi định lượng; chỉ dùng LLM Ollama (`temperature=0`) để gợi ý câu chữ phần thân | LLM không thể đo chính xác kích thước lề theo milimét từ văn bản thô; OOXML cho kết quả tất định 100% và chỉ rõ `Section / đoạn / ô bảng` | Đạt 100% trên 12 mã lỗi công bố; các quy tắc trình bày hình học phức tạp hoặc văn bản scan vẫn cần người kiểm soát rà soát theo danh sách `manual_checks` |
| **ADR-02** | CK11 yêu cầu `0` trích dẫn căn cứ pháp lý sai trên 30 câu hỏi kiểm thử và chạy ổn định cả khi máy không có GPU | Dùng RAG truy hồi từ khóa có trọng số IDF kết hợp trả lời trích xuất nguyên văn đoạn nguồn, ngưỡng `0.65` tối ưu theo hàm chi phí `5×FP + FN` trên tập `development` | Trả lời trích xuất nguyên đoạn đã biên soạn loại bỏ hoàn toàn nguy cơ LLM tự bịa số Điều/Khoản; chạy tức thời dưới 10 ms không cần GPU | `Recall@3 = 30/30`, `wrong_citations = 0/30`; 3 câu hỏi cách diễn đạt khác từ khóa bị từ chối an toàn ở ngưỡng `0.65` (độ phủ trả lời 27/30) |
| **ADR-03** | Nhiều văn thư hoặc luồng yêu cầu có thể bấm cấp số cùng lúc; Agent có thể bị tiêm chỉ thị yêu cầu tự duyệt/tự phát hành | Giao dịch `BEGIN IMMEDIATE` + bảng `sequences` + `UNIQUE` cho cấp số; cổng xác nhận token băm SHA-256 (`TTL = 5 phút`, `used IN (0,1)`, gắn `user_id`) cho Agent | Đảm bảo tính nguyên tử (atomicity) ngay trong SQLite mà không cần dịch vụ khóa ngoài; tách hoàn toàn bước đề nghị (`propose`) khỏi bước ghi (`confirm`) | 50 yêu cầu đồng thời có `0` số trùng; 16 luồng xác nhận cùng 1 token chỉ tạo đúng `1` văn bản; `0` ghi trái phép trên toàn bộ ca tiêm chỉ thị |
