# Kế hoạch thực hiện và RACI đề xuất

Lịch đề có chữ “đề xuất”; nhóm cần xác nhận lịch thực tế với giảng viên. Mốc tài liệu: M1 29/11/2026 23:59; M2 04/12; đóng băng 09/12; M3 13/12 23:59; bảo vệ 15–17/12. Không coi đây là hạn người dùng đã xác nhận.

| Giai đoạn | Công việc cần nhóm làm thật | Đầu ra |
|---|---|---|
| 27–29/11 | Đọc hiểu bản nền, xác nhận phân vai, tạo repo private, mời GV, bật CI, xem test/spec | M1; PR review; cam kết có xác nhận |
| 30/11–04/12 | Chia module thành issue nhỏ; bổ sung test độc lập; chạy Ollama; demo giảng viên | M2; biên bản góp ý; log model |
| 05–09/12 | Thử người dùng; bổ sung nguồn/nếu có phép; sửa UX/lỗi; đóng băng | Số đo phiên bản cố định |
| 10–13/12 | Shadow nếu có điều kiện; thay giả định ROI; quay lại demo; bảo vệ thử; tag/nộp | v1.0, zip, slide, phiếu chéo riêng |

| Công việc | Đức (PM/QA) | Hoàng (BE/AI) | Duy (UI/TT) |
|---|---|---|---|
| Yêu cầu, spec | A/R | C | C |
| API, CSDL | C/R kiểm thử | A/R | C |
| Dữ liệu, AI, đánh giá | C/R đối soát | A/R | I |
| UI, video, slide | C | C | A/R |
| Quản trị, ROI, tiến độ/nộp | A/R | C | C |

Mỗi việc đúng một A. Đây là phân công dự kiến, không được dùng để chấm đóng góp trước khi có PR và bằng chứng thực.
