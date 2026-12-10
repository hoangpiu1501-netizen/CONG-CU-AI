# 10 câu hỏi dự kiến và bằng chứng mở trong 10 giây

| # | Câu hỏi | Điểm trả lời | Bằng chứng |
|---|---|---|---|
| 1 | Vì sao phải kết hợp luật và LLM? | OOXML kiểm kích thước chắc chắn; LLM chỉ diễn đạt, cần người xem | app/docx_tools.py; app/llm.py |
| 2 | Có Ollama thật không, mất model thì sao? | /api/chat temperature0; bốn thành phần prompt; fallback template rõ ràng; phân biệt log live/offline | app/llm.py; evidence/ollama_probe.json nếu đã chạy |
| 3 | Kiểm hết NĐ30 chưa? | Chưa, 12 mã lỗi; thiếu bố cục/cỡ chữ phức tạp; không chứng nhận pháp lý | docs/data_card.md; API check.manual_checks |
| 4 | RAG đo thế nào, vì sao từ chối? | 30 câu giữ riêng, Recall@3 và citation/coverage riêng; dev chọn chi phí5FP+FN | evidence/rag_details.json; threshold_calibration.json |
| 5 | Ngăn cấp trùng khi 50 request? | BEGIN IMMEDIATE + UPSERT counter + UNIQUE; rollback cùng giao dịch | app/workflow.py; evidence/concurrency.json |
| 6 | Prompt injection có ghi được không? | Model không được SQL; allowlist; token owner/TTL/one-use; mọi create cần confirm | app/agent.py; tests/test_safety.py; evidence/agent_details.json |
| 7 | Ai được duyệt, AI phát hành được không? | Server kiểm role+state; thiếu publish; tệp luôn dự thảo; demo chưa chứng minh danh tính thật | app/workflow.py; tests/test_workflow.py |
| 8 | Tác vụ lịch chạy lại có gửi trùng? | UNIQUE ngày/document/status; insert-or-ignore; chỉ queue nội bộ; quá48h ngoại lệ | app/workflow.py; scripts/reminders.py; evaluation.json |
| 9 | ROI73,3% có thật không? | Chỉ kịch bản giả định; chưa shadow; p hòa vốn5,67%; đo thật trước pilot | docs/roi.md; docs/ho_so_quan_tri.md |
| 10 | Nhóm đã làm gì, AI đã làm gì? | Phân vai theo cam kết; việc từng người theo nhật ký tuần 1–3; phần AI soạn (bản nền, báo cáo, biên bản 02–04) đều khai báo | docs/khai_bao_ai.md; docs/quan_ly_nhom/nhat_ky_tuan_*.md; Git log |

Gợi ý phân trình bày 10 phút: Đức vấn đề/quản trị2 phút; Hoàng kiến trúc/AI/số đo3 phút; Duy demo4 phút; Đức giới hạn và kết1 phút. Chỉ là đề xuất, cả ba phải hiểu toàn bộ luồng và sửa nhỏ được phần mình nhận.
