# Hồ sơ quản trị AI — CK11

| Mục | Nội dung |
|---|---|
| Hệ thống, mục đích, người dùng | Văn Thư AI hỗ trợ văn thư: kiểm thể thức giới hạn, gợi ý diễn đạt, tra cứu có nguồn, theo dõi duyệt. Dùng trước hết trong môi trường mô phỏng. |
| Mức rủi ro và lý do | Trung bình–cao nếu dùng thật: căn cứ sai hoặc nội dung sai có thể ảnh hưởng quyền/lợi ích người nhận. Bản demo giảm hậu quả bằng dữ liệu giả lập và không có phát hành. |
| AI không được quyết định | Không ký, phát hành, duyệt thay người, kết luận hiệu lực pháp lý, sửa tài liệu tự động, tự chọn người chịu trách nhiệm hoặc xử lý văn bản mật. Chặn trong mã ([app/policy.py](../app/policy.py)): DOCX hoặc dự thảo có dòng dấu độ mật đứng riêng (`MẬT`, `TỐI MẬT`, `TUYỆT MẬT`, kể cả trong bảng, textbox, đầu trang) hoặc dòng nhãn `Độ mật: …`, và DOCX ghi độ mật trong thuộc tính tệp (Title, Subject, Category, Keywords, Status) bị từ chối `422`, ghi nhật ký `docx.refused`; agent từ chối yêu cầu soạn văn bản mật. Giới hạn: không nhận ra văn bản mật không có dấu hoặc nhãn độ mật (ví dụ dấu là ảnh scan); người dùng vẫn chịu trách nhiệm không tải lên. |
| Dữ liệu, mục đích, thời hạn, người xem | DOCX upload: bộ nhớ theo request, không lưu file. Dự thảo mô phỏng: phục vụ duyệt, tối đa 30 ngày theo vận hành. Audit: tối đa 90 ngày. Phiên: 8h; proposal: 5 phút. Trong demo các vai trò đọc chung. Chưa có tác vụ tự xóa DB theo thời hạn; vận hành phải kiểm tra và thay DB môi trường thử đúng lịch. |
| Trách nhiệm cuối cùng | Nội dung: người soạn; thể thức: người kiểm soát; quyết định sử dụng: lãnh đạo; số và lưu trữ: văn thư; kỹ thuật: backend; nguồn/kho: AI-DL; sự cố: PM/QA. Các cá nhân trong đơn vị thật chưa chỉ định. |
| Công bằng | Kiểm recall/báo nhầm theo 4 loại văn bản trong docx_details; không chấm người dùng. Chưa kiểm tiếng Việt không dấu, khuyết tật đọc, văn bản ngoài mẫu; không suy diễn công bằng thực tế. |
| Quyền được biết, khiếu nại | Nhãn AI trên mọi dự thảo; nguồn và phạm vi kiểm trong UI. Bản demo: phản hồi qua issue riêng của nhóm; phải gỡ dữ liệu cá nhân khỏi issue. Kênh đơn vị thật cần bổ sung trước pilot. |
| Sự cố trong 1 giờ đầu | Phát hiện sai nguồn/rò rỉ: PM/QA dừng pilot và chặn truy cập; backend cô lập DB, giữ bằng chứng truy cập; AI-DL khóa đoạn sai; văn thư xác định văn bản bị ảnh hưởng; PM thông báo người có trách nhiệm qua kênh tổ chức. Chỉ khôi phục sau test hồi quy và người phụ trách duyệt. |
| Căn cứ và phạm vi | Đề yêu cầu NĐ30/2020 về thể thức, NĐ13/2023 và Luật An ninh mạng 2018 về dữ liệu/bảo mật. Đây là nguồn yêu cầu học phần, không kết luận chúng là danh mục pháp luật đầy đủ còn hiệu lực tại ngày triển khai. Nhóm phải rà soát văn bản hiện hành và quy định nội bộ trước pilot thật. |

Điều kiện dừng: có bất kỳ ghi agent trái phép, trùng số hoặc vượt bước duyệt; sai căn cứ có nguy cơ sử dụng; xuất hiện dữ liệu mật/thật chưa được phép. Dừng tự động hóa, chuyển thủ công, ghi incident. Không dùng điểm test mô phỏng làm chứng nhận sẵn sàng sản xuất.
