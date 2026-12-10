# Nhật ký đóng góp tuần 1 (23/11 – 29/11/2026)

| Thành viên | Việc đã làm (commit/tệp liên quan) | Giờ | Việc tuần sau | Vướng mắc |
|---|---|---|---|---|
| Nguyễn Minh Đức | Đọc đề và sổ tay, chọn CK11; lập kế hoạch và RACI (`ke_hoach.md`); viết `spec.md` bảng ví dụ và test chấp nhận trước mã (commit `test:` ngày 27/11); chủ trì họp 01, soạn cam kết nhóm (28/11) | 11 | Test khung 4 loại dự thảo, chặn văn bản mật; lưu Phụ lục I NĐ30 | Đề yêu cầu nhiều tài liệu, cần chia nhỏ thành issue |
| Nguyễn Hữu Huy Hoàng | Dựng FastAPI + SQLite (`app/main.py`, `app/db.py`), mô-đun kiểm tra thể thức OOXML 12 mã lỗi (`app/docx_tools.py`), RAG (`app/rag.py`), Agent có cổng xác nhận (`app/agent.py`); script sinh dữ liệu `SEED=3051` và đánh giá (`scripts/seed.py`, `scripts/evaluate.py`) | 14 | Khung dự thảo theo loại, sổ văn bản đến, chạy Ollama | Máy cá nhân chạy `qwen2.5:3b` chậm |
| Cao Vũ Khương Duy | Dựng giao diện web 7 màn hình (`web/`); viết bản đầu `huong_dan_su_dung.md`; làm thư ký thử luồng demo đầu–cuối; dựng slide và video bản đầu (`media/`) | 10 | Biểu mẫu sổ văn bản đến, kiểm tiêu đề tiếng Việt đủ dấu | Chưa quen Playwright để kiểm giao diện tự động |

Họp trong tuần: biên bản 01 (28/11/2026). Kết quả cuối tuần: 51 test passed trên commit `664426c`.
