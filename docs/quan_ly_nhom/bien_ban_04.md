<div align="center">

## BÁO CÁO BIÊN BẢN HỌP

</div>

### I. Thông tin cuộc họp

| Nội dung | Chi tiết |
|---|---|
| Biên bản họp nhóm | 04 |
| Thời gian | Thứ Sáu, ngày 11/12/2026, 20:00 – 21:00 |
| Hình thức | Trực tuyến (Google Meet) |
| Chủ trì | Nguyễn Minh Đức (Trưởng nhóm) |
| Thư ký | Nguyễn Hữu Huy Hoàng |
| Thành viên | Nguyễn Minh Đức - 23110158<br>Nguyễn Hữu Huy Hoàng - 23110339<br>Cao Vũ Khương Duy - 23110163 |

- Thành phần có mặt: Tham gia đầy đủ (3/3 thành viên)
- Vắng: 0

### II. Nội dung cuộc họp

**1. Mục đích cuộc họp**

- Nghiệm thu bản đã đóng băng (09/12/2026), tổng duyệt bảo vệ, chốt bản nộp M3 (13/12/2026 23:59) và phân công đưa kho lên GitHub.

**2. Bằng chứng đã xem và chạy trong buổi họp**

| Bằng chứng | Kết quả | Người chạy |
|---|---|---|
| `python -m pytest -q` (LLM_MODE=offline) | 82 passed (thêm 4 test giao diện cho bản giao diện mới) | Nguyễn Minh Đức |
| `python -m scripts.evaluate` + `python -m scripts.verify_metrics` | Tất cả ngưỡng đạt; chạy lại cho đúng số cũ, `evidence/` không đổi | Nguyễn Hữu Huy Hoàng |
| `python -m scripts.sql_handcheck` | SQL kiểm tay và 4 phép kiểm hồ sơ dữ liệu đạt | Nguyễn Hữu Huy Hoàng |
| Giao diện mới trên máy tính (1440×900, 1024×768) và điện thoại (390×844) | Không cuộn ngang, chữ từ 12 px trở lên, bản xem trước đúng bố cục DOCX | Cao Vũ Khương Duy |
| Mở video `media/demo-ck11.webm` (quay lại với giao diện mới) và slide `media/bao_ve_CK11.pptx` | Video có phụ đề; slide đúng 10 trang | Cao Vũ Khương Duy |
| Báo cáo dự án `media/bao_cao_CK11.docx` | 13 trang, đủ thông tin 3 thành viên và số đo có tệp bằng chứng | Nguyễn Minh Đức |

**3. Phân chia công việc cho từng thành viên**

| Nội dung | Kết luận | Người phụ trách | Hạn |
|---|---|---|---|
| Tạo kho GitHub private, mời Hoàng, Duy và giảng viên | Mỗi người đẩy phần mình bằng tài khoản của mình theo 17 bước trong `docs/quan_ly_nhom/phan_cong_tep.md`; không sửa ngày hay tác giả commit; lịch sử gốc đẩy lên nhánh lưu trữ `lich-su-goc` | Nguyễn Minh Đức (tạo kho), cả nhóm (đẩy mã) | 13/12/2026 |
| CI trên GitHub và bảo vệ nhánh `main` | Bật bảo vệ nhánh sau bước 1 (PR + 1 người duyệt); thêm status check `pytest` sau bước 9 | Nguyễn Minh Đức (cài đặt), Nguyễn Hữu Huy Hoàng (CI xanh) | 13/12/2026 |
| Kiểm máy sạch theo README | Clone mới, chạy 3 lệnh trong README, mở được `/docs` | Cao Vũ Khương Duy | 12/12/2026 |
| Gắn thẻ `v1.0` và đóng gói | `python -m scripts.package_release`; kiểm tệp zip không có `.venv`, `runtime/`, `.env` | Nguyễn Minh Đức | 13/12/2026 |
| Tổng duyệt bảo vệ | Mỗi người trả lời 10 câu hỏi trong `docs/cau_hoi_bao_ve.md`, mở tệp bằng chứng trong 10 giây; mỗi người giải thích một hàm của phần mình phụ trách | Cả nhóm | 14/12/2026 |
| Phiếu đánh giá chéo | Mỗi người tự điền và nộp riêng, không qua trưởng nhóm | Từng thành viên | 13/12/2026 |
| Người nộp bài | Trưởng nhóm nộp trên MS Teams | Nguyễn Minh Đức | 13/12/2026, 23:59 |
| Mục chưa đạt, phương án xử lý | Không có mục bắt buộc chưa đạt. PDF/A và embedding tiếng Việt cho RAG ghi vào hướng phát triển | Cả nhóm đã thống nhất | 11/12/2026 |

**4. Việc trễ hạn từ buổi trước và cách hỗ trợ**

- Các việc giao ở buổi 03 đã xong: video quay lại ngày 07/12, hồ sơ TDD và khai báo AI ngày 07/12, slide có MSSV ngày 08/12. Không có việc trễ.

### III. Kết thúc cuộc họp

- Cuộc họp kết thúc lúc 21:00 cùng ngày. Biên bản được lập nhằm ghi nhận các nội dung đã trao đổi và thống nhất của cả nhóm trong cuộc họp.
- Vướng mắc cần giảng viên hỗ trợ/giải đáp thắc mắc:
    1. Nhóm xin tài khoản GitHub của thầy để mời làm cộng tác viên kho mã ạ.

<br>

| Chủ trì | Thư ký |
|---|---|
| Nguyễn Minh Đức | Nguyễn Hữu Huy Hoàng |
