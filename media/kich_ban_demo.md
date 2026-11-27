# Kịch bản video dự phòng 3–5 phút

Quay trực tiếp giao diện cục bộ với dữ liệu mô phỏng. Bản ghi tự động có phụ đề hiển thị trong khung hình và tệp SRT cùng tên; không giả lời nói hay hoạt động của thành viên. Không có giọng đọc; phụ đề dẫn thao tác. Nhóm có thể quay lại với giọng thuyết trình của mình.

| Thời gian tương đối | Cảnh | Thông điệp |
|---|---|---|
| 0:00–0:14 | Tổng quan | CK11; dữ liệu mô phỏng |
| 0:14–0:42 | Soạn mẫu và gợi ý | 4 loại; offline rõ ràng |
| 0:42–1:10 | Agent đề nghị/xác nhận | xem trước; chỉ lưu sau đồng ý |
| 1:10–1:24 | DOCX cài lỗi | vị trí lỗi, căn cứ, giới hạn kiểm |
| 1:24–1:52 | RAG nguồn và hết hiệu lực | không suy đoán ngoài kho |
| 1:52–2:34 | Ba bước duyệt | đổi vai trò demo; server kiểm quyền |
| 2:34–2:48 | Sổ đi/đến | cấp số sau duyệt; không phát hành |
| 2:48–3:02 | Nhắc việc/audit | idempotent, ngoại lệ, log |
| 3:02–3:20+ | Tổng quan/kết | bằng chứng mô phỏng, giới hạn |

Mốc thật trong `demo-ck11.srt` được ghi theo đồng hồ lúc thao tác, có thể dài hơn bảng do phản hồi UI. Script: `python -m scripts.browser_demo --record`, cần Playwright/Chrome và FFmpeg của Playwright; xem đầu script. Ghi video dùng DB demo riêng `APP_DB=runtime/demo.sqlite3`, `LLM_MODE=offline` để không đợi model trong bản dự phòng. M1 live cần log riêng.
