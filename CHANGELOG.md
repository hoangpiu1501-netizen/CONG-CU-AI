# Changelog

## Chưa phát hành — 04/12/2026

- Dự thảo theo khung từng loại: Quyết định (căn cứ → `QUYẾT ĐỊNH:` → `Điều 1.`…), Tờ trình (`Nội dung đề nghị`), Kế hoạch (`Nội dung thực hiện`); giữ nguyên câu chữ người soạn; xem trước trên giao diện khớp tệp DOCX.
- Kiểm tra thể thức: section thiếu khổ giấy hoặc lề được báo `PAGE_SIZE`/`MARGIN_*` thay vì lỗi 500.
- Sinh lại 40 mẫu (`SEED=3051`) và bằng chứng; chỉ số đánh giá không đổi. 58 test.

## v1.0 — 27/11/2026, bản phần mềm cục bộ

- Ứng dụng CK11 mới: FastAPI, SQLite, UI tiếng Việt; bốn loại dự thảo và xuất DOCX.
- Kiểm tra 12 mã lỗi thể thức, vị trí và nguồn NĐ30; công bố phạm vi chưa hỗ trợ.
- RAG trích xuất, kho theo mục/điều và hiệu lực; chọn ngưỡng bằng tập development.
- Ollama temperature0 và fallback mẫu rõ ràng; agent đề nghị/xác nhận một lần.
- Quy trình duyệt phân vai; số đi/đến đồng thời; audit append-only và nhắc việc idempotent.
- 40 mẫu, test và evidence, hồ sơ kỹ thuật/quản trị, slide/video và biểu mẫu nhóm.

GitHub release, lịch sử đóng góp của sinh viên, mời giảng viên, duyệt PR và biên bản họp thật còn cần nhóm thực hiện. Ngày bản phần mềm không có nghĩa ngày hoàn thành hoạt động nhóm hoặc lịch sử ba tuần.
