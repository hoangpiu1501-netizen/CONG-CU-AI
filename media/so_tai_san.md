# Sổ tài sản demo

| Tài sản | Nguồn | Cách tái tạo | Quyền / kiểm |
|---|---|---|---|
| UI | HTML/CSS/JS do AI hỗ trợ tạo cho CK11; biểu tượng là nét SVG tự vẽ trong `web/app.js`, không lấy từ thư viện biểu tượng | run.py | mã MIT; không logo/hình người thật |
| Ảnh chụp ứng dụng | Playwright chụp máy chủ local | python -m scripts.browser_demo | dữ liệu mô phỏng; kiểm chữ và kích thước |
| Video dự phòng | ghi màn hình luồng thao tác thực bằng Playwright | python -m scripts.browser_demo --record | không giọng/khuôn mặt thật; phụ đề trong khung và SRT |
| Slide bảo vệ | nội dung dự án, số đo evidence | scripts/make_slides.mjs | chữ và hình khối tự tạo; tên thành viên do người dùng cung cấp |
| Font | Segoe UI/Arial/Cambria/Times New Roman có sẵn trên máy (tiêu đề dùng Cambria vì đủ chữ tiếng Việt có dấu) | font hệ thống | không đóng gói hay cấp lại giấy phép font |

Kiểm chéo của thành viên: **chờ nhóm ghi tên, ngày và phát hiện thật**. Các kiểm bằng script không được ghi là kiểm chéo của người thật. M10 không được nhận trong ma trận; video này là sản phẩm demo dự phòng chung, không phải video TTS theo yêu cầu riêng M10.
