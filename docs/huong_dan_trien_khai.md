# Triển khai và vận hành

## Cục bộ

Theo ba lệnh trong README. SQLite tự tạo schema; seed chỉ sinh tệp mô phỏng, không xóa dữ liệu runtime. Chạy ở 127.0.0.1, không mở port Internet. Python3.12 là phiên bản đã kiểm thử. Pin đầy đủ ở requirements-lock.txt; requirements.txt nêu khoảng hỗ trợ.

Các biến môi trường: LLM_MODE=offline/auto; OLLAMA_URL; OLLAMA_MODEL; APP_DB; DEMO_MODE; ALLOWED_ORIGINS (phân cách phẩy, không có `*`); SESSION_SECURE; EDITOR_PASSWORD, REVIEWER_PASSWORD, LEADER_PASSWORD, CLERK_PASSWORD. Không tự nạp .env; export biến hoặc dùng hệ thống quản lý secret. Không ghi password vào câu lệnh lưu lịch sử hoặc repo.

## Docker

`docker compose up --build -d`; mở 127.0.0.1:8000. Tải model vào service Ollama bằng `docker compose exec ollama ollama pull qwen2.5:3b`. Volume app-data giữ SQLite, ollama-data giữ model. Container non-root. Docker là cấu hình bàn giao; nếu không có Docker trên máy kiểm, ghi rõ chưa thử Docker trong biên bản nghiệm thu.

## Tác vụ theo lịch M9

Từ thư mục dự án chạy `python -m scripts.reminders`. Linux cron: `0 * * * * cd /duong-dan/du-an && .venv/bin/python -m scripts.reminders`. Windows Task Scheduler: chương trình là Python venv, đối số `-m scripts.reminders`, “Start in” là thư mục dự án, lặp mỗi giờ, không chạy instance mới nếu instance cũ chưa kết thúc. Đây là cấu hình hướng dẫn, chưa tự cài lịch vào máy người dùng.

Mỗi ngày tạo một queue item / document / status; quá 48h là exception. Không gửi email. Log mỗi lượt trong audit. Chạy lại an toàn; nếu scheduler bỏ lỡ giờ, lượt kế tiếp xử lý các bản đang chờ. Queue hiện dùng để xem và xử lý thủ công; chưa có giao diện đóng hàng đợi.

## Sao lưu / khôi phục

Dùng SQLite backup API khi app chạy để có snapshot nhất quán (không copy riêng file .sqlite3 mà bỏ WAL). Mã minh họa: `sqlite3.connect(source).backup(sqlite3.connect(destination))`; đặt đích vào vùng sao lưu được phân quyền, không đưa vào Git. Kiểm `PRAGMA integrity_check` bản sao. Dừng app trước thay DB khi khôi phục. Chạy lại test và đối soát số gần nhất. Diễn tập phục hồi trước pilot, ghi biên bản thật.

## Trước khi đưa lên hạ tầng đơn vị

Tắt DEMO_MODE, dùng mật khẩu mạnh qua secret store, SESSION_SECURE=true sau HTTPS; thay tài khoản dùng chung bằng SSO cá nhân và phân vùng đơn vị; giới hạn truy cập mạng, kích thước request tại reverse proxy; bổ sung rate limit login/model/upload. Kiểm quyền theo từng tài liệu, theo dõi tài nguyên, rà soát retention/xóa dữ liệu và backup. Cấu hình hiện tại chưa đủ cho đa đơn vị công khai.

Theo dõi health, audit, số ngoại lệ và dung lượng DB. Khi luật hoặc mẫu thay đổi: lưu phiên bản kho, hiệu lực; thêm test độc lập; hiệu chỉnh chỉ trên development; chạy lại evaluation; người phụ trách văn thư duyệt trước dùng. Model và image Docker nên được cố định digest trong lần triển khai thực được nghiệm thu.
