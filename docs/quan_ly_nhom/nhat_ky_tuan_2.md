# Nhật ký đóng góp tuần 2 (30/11 – 06/12/2026)

| Thành viên | Việc đã làm (tệp liên quan) | Giờ | Việc tuần sau | Vướng mắc |
|---|---|---|---|---|
| Nguyễn Minh Đức | Viết test trước cho khung 4 loại dự thảo và tệp thiếu khổ giấy/lề (`tests/test_draft_templates.py`), văn bản mật (`tests/test_confidential.py`), sổ văn bản đến (`tests/test_incoming.py`); cập nhật `spec.md`; lưu Phụ lục I NĐ30 kèm mã băm (`data/sources/`); chủ trì họp 02 và 03 | 12 | Hồ sơ TDD, khai báo AI, rà soát ROI và hồ sơ quản trị | Cần thống nhất cách nhận diện nhãn "Độ mật" trong thuộc tính tệp |
| Nguyễn Hữu Huy Hoàng | Triển khai khung dự thảo theo loại (`app/docx_tools.py`), chặn văn bản mật (`app/policy.py`), sổ văn bản đến từ cơ quan khác (`app/workflow.py`, `POST /api/registry/incoming`), đo đồng thời số đến (`scripts/evaluate.py`); sinh lại dữ liệu và bằng chứng (`data/`, `evidence/`); thư ký họp 02 | 15 | Thử `qwen2.5:1.5b`, kiểm lại số đo trước đóng băng | Bằng chứng đồng thời ghi không cố định thứ tự; đã sửa để chạy lại cho tệp giống hệt |
| Cao Vũ Khương Duy | Sửa font tiêu đề tiếng Việt (`web/style.css`); biểu mẫu sổ đến dùng ngày địa phương, hiển thị `dd/mm/yyyy`; phát hiện và kiểm lại lỗi dữ liệu về muộn ghi đè màn hình (`web/app.js`, test `tests/test_ui_navigation.py`); thư ký họp 03 | 11 | Quay lại video demo, cập nhật slide | Chuyển màn hình nhanh gây hiển thị sai, cần test giao diện |

Họp trong tuần: biên bản 02 (01/12/2026), biên bản 03 (04/12/2026). Kết quả cuối tuần: 78 test passed.
