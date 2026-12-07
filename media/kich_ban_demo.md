# Kịch bản video dự phòng 3–5 phút

Quay trực tiếp giao diện cục bộ với dữ liệu mô phỏng. Bản ghi tự động có phụ đề hiển thị trong khung hình và tệp SRT cùng tên; không giả lời nói hay hoạt động của thành viên. Không có giọng đọc; phụ đề dẫn thao tác. Nhóm có thể quay lại với giọng thuyết trình của mình.

| Thời gian tương đối | Cảnh | Thông điệp |
|---|---|---|
| 0:00–0:19 | Tổng quan | CK11; dữ liệu mô phỏng |
| 0:19–0:47 | Soạn mẫu và gợi ý | 4 loại; offline rõ ràng |
| 0:47–1:15 | Agent đề nghị/xác nhận | xem trước; chỉ lưu sau đồng ý |
| 1:15–1:30 | DOCX cài lỗi | vị trí lỗi, căn cứ, giới hạn kiểm |
| 1:30–1:44 | DOCX có dấu độ mật | từ chối trước khi kiểm, không lưu tệp, có nhật ký |
| 1:44–2:12 | RAG nguồn và hết hiệu lực | không suy đoán ngoài kho |
| 2:12–2:57 | Ba bước duyệt | đổi vai trò demo; server kiểm quyền |
| 2:57–3:12 | Sổ đi | cấp số sau duyệt; không phát hành |
| 3:12–3:27 | Sổ đến từ cơ quan khác | số/ký hiệu gốc, ngày đến; gửi lại không cấp số mới |
| 3:27–3:41 | Nhắc việc/audit | idempotent, ngoại lệ, log |
| 3:41–3:58 | Tổng quan/kết | bằng chứng mô phỏng, giới hạn |

Mốc trong bảng lấy từ `demo-ck11.srt` của bản quay ngày 07/12/2026 (ghi theo đồng hồ lúc thao tác; tệp video dài 3:54 vì bắt đầu ghi sau đồng hồ vài giây). Khi quay, script nâng thông báo (toast) của ứng dụng lên trên thanh phụ đề để người xem đọc được; giao diện ứng dụng không đổi. Script: `python -m scripts.browser_demo --record`, cần Playwright/Chrome và FFmpeg của Playwright; xem đầu script. Ghi video dùng DB demo riêng `APP_DB=runtime/demo.sqlite3`, `LLM_MODE=offline` để không đợi model trong bản dự phòng. M1 live cần log riêng.
