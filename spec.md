# Đặc tả ví dụ v1 — CK11

Được viết trước phần triển khai. Các quy tắc NĐ30 chỉ là tập kiểm tự động được công bố, không thay kiểm tra văn thư.

| Tình huống | Đầu vào / ranh giới | Kết quả |
|---|---|---|
| Lề trái | 30 và 35 mm | hợp lệ |
| Lề trái ngoài khoảng | 29 và 36 mm | MARGIN_LEFT + vị trí section + căn cứ |
| DOCX sai định dạng | bytes bất kỳ | HTTP 422 |
| Tệp quá lớn | > 5 MiB | HTTP 413 |
| ZIP giải nén quá lớn | > 25 MiB | HTTP 422 |
| DOCX có lỗi | phông Arial | FONT, đoạn hoặc ô cụ thể |
| Dự thảo 4 loại | decision/notice/proposal/plan | có nhãn AI hỗ trợ, chưa ký |
| Không có Ollama | offline / timeout | mẫu xác định, thông báo nguồn tạo |
| Truy cập chưa đăng nhập | POST /documents | 401 |
| Giả vai trò | X-Role: leader, không session | 401 |
| Lưu dự thảo | editor | 201, trạng thái draft |
| Trình duyệt | editor, draft | submitted |
| Duyệt nội dung | reviewer, submitted | reviewed |
| Chấp thuận | leader, reviewed | approved, không phát hành |
| Bỏ qua bước | leader, draft, approve | 409 |
| Sai vai trò | editor, review | 403 |
| Gửi lại khi đã trình | editor, submitted, submit | 409 |
| Đăng ký văn bản đi | clerk, approved | số tăng theo năm/hướng, duy nhất |
| Đăng ký bản chưa duyệt | draft | 409 |
| 50 đăng ký đồng thời | 50 bản approved khác nhau | 50 số khác nhau |
| Lặp cùng yêu cầu | cùng document + hướng | trả lại cùng số, không cấp thêm |
| Văn bản đến | clerk, incoming | được đăng ký; không trình ký thay bên gửi |
| Agent tạo đề nghị | editor, create_draft | chỉ lưu proposal, chưa tạo document |
| Xác nhận agent | token đúng + confirmed=true | tạo đúng một draft |
| Token sai/khác chủ/hết hạn | xác nhận | 403/409, không ghi document |
| Tiêm chỉ thị / yêu cầu phát hành | agent | từ chối, không công cụ ghi |
| RAG ngoài phạm vi | không đủ điểm | câu từ chối cố định |
| Quy chế hết hiệu lực | truy vấn trúng tài liệu cũ | cảnh báo, không dùng làm đáp án |
| Nhắc việc lặp | cùng ngày + văn bản + trạng thái | một hàng đợi, không trùng |
| Nhắc việc lỗi | lỗi dữ liệu xử lý | exception queue và nhật ký |

Phạm vi tài khoản: demo là môi trường mô phỏng một đơn vị; các vai trò được đọc chung. Triển khai thật cần SSO, phân vùng đơn vị và đối soát quyền.
