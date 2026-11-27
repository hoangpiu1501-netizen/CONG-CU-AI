# Bằng chứng thứ tự spec / test

Commit gốc `5dd3bc3`: `test: define CK11 acceptance cases before implementation`.

Tác giả: Codex AI-assisted <codex@local.invalid>; không đại diện commit của sinh viên.

Ngay sau commit, đã chạy Python venv `-m pytest -q`: thất bại ở import `from app.main import create_app`, `ModuleNotFoundError: No module named 'app'`. Đây là trạng thái đỏ lúc chưa có app. Mã implementation được tạo sau đó. Bộ test bổ sung robustness được thêm để kiểm hành vi an toàn, không nhận là tất cả đều viết trước mã.

Lần kiểm trong giai đoạn triển khai ban đầu vô tình thu thập cả test tham chiếu dưới tmp/ và lỗi import mô-đun mẫu. Đã giới hạn pytest bằng `testpaths=tests`; không sửa/xóa test của dự án để che lỗi.

Kết quả cuối: `evidence/pytest.txt`. CI file chưa được chạy trên GitHub trong phiên này.
