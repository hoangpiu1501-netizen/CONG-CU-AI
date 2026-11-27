# Quy ước dự án CK11 — Văn Thư AI

Nguồn tham khảo cấu trúc: khung_du_an trong bộ khung CSE3051. Dự án được triển khai mới theo CK11.

- app/: FastAPI, SQLite, AI; web/: giao diện; data/: dữ liệu mô phỏng; scripts/: tái lập; tests/: đặc tả; docs/: hồ sơ.
- Chạy `python -m pytest -q` với LLM_MODE=offline. Không phụ thuộc Ollama để chạy CI.
- Tách thay đổi đặc tả/test và thay đổi tính năng khi làm nhóm. Test được lưu trước phần triển khai; không sửa kỳ vọng để che lỗi.
- SQL dùng tham số. Mọi ghi do agent đề xuất cần token xác nhận gắn người dùng, hết hạn và dùng đúng một lần.
- AI không ký, không phát hành, không tự duyệt. Không đưa dữ liệu thật/bí mật vào repo.
- PR một ý, dưới 200 dòng, mô tả 5 mục; AI-assisted trong commit/PR. Cần người thật duyệt trên GitHub.
- Không tạo biên bản, lịch sử đóng góp hay số đo giả. Mọi số đo phải có lệnh tái lập.
