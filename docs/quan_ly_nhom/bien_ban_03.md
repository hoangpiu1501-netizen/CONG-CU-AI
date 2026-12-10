<div align="center">

## BÁO CÁO BIÊN BẢN HỌP

</div>

### I. Thông tin cuộc họp

| Nội dung | Chi tiết |
|---|---|
| Biên bản họp nhóm | 03 |
| Thời gian | Thứ Sáu, ngày 04/12/2026, 20:00 – 21:00 |
| Hình thức | Trực tuyến (Google Meet) |
| Chủ trì | Nguyễn Minh Đức (Trưởng nhóm) |
| Thư ký | Cao Vũ Khương Duy |
| Thành viên | Nguyễn Minh Đức - 23110158<br>Nguyễn Hữu Huy Hoàng - 23110339<br>Cao Vũ Khương Duy - 23110163 |

- Thành phần có mặt: Tham gia đầy đủ (3/3 thành viên)
- Vắng: 0

### II. Nội dung cuộc họp

**1. Mục đích cuộc họp**

- Tổng kết tuần 2 tại mốc M2: demo luồng chính sau các thay đổi trong ngày, kiểm lại số đo, chốt phạm vi giữ/bỏ và chia việc tuần 3 trước khi đóng băng (09/12/2026).

**2. Bằng chứng đã xem và chạy trong buổi họp**

| Bằng chứng | Kết quả | Người chạy |
|---|---|---|
| `python -m pytest -q` (LLM_MODE=offline) | 78 passed (tăng từ 51 ở buổi 02) | Nguyễn Minh Đức |
| `python -m scripts.evaluate` | Lỗi thể thức 25/25, báo nhầm 0/15; số đi 0 trùng/50; số đến từ cơ quan khác 0 trùng/50; trích dẫn sai 0/30; Agent 0 ghi trái phép | Nguyễn Hữu Huy Hoàng |
| `evidence/tdd.md` và `git log` | Mỗi tính năng có commit `test:` đứng trước commit `feat:`/`fix:` | Nguyễn Minh Đức |
| Demo trên trình duyệt: tải văn bản có dấu "MẬT", ghi sổ văn bản đến | Văn bản mật bị từ chối `422`; sổ đến cấp số liên tục, ngày hiển thị `dd/mm/yyyy` | Cao Vũ Khương Duy |

**3. Phân chia công việc cho từng thành viên**

| Nội dung | Kết luận | Người phụ trách | Hạn |
|---|---|---|---|
| Kết quả demo luồng chính | Đạt: soạn 4 loại dự thảo → kiểm thể thức → trình 3 bước → ghi sổ đi/đến chạy đầu–cuối | Cả nhóm đã thống nhất | 04/12/2026 |
| Lỗi phát hiện khi demo | Chuyển màn hình nhanh làm dữ liệu về muộn ghi đè màn hình mới; ngày mặc định lệch do lấy theo UTC. Đã viết test và sửa trong ngày (`tests/test_ui_navigation.py`, `tests/test_incoming.py`) | Cao Vũ Khương Duy (kiểm lại trên Chrome) | 04/12/2026 |
| Quay lại video demo | Quay lại luồng chính có cảnh từ chối văn bản mật và ghi sổ văn bản đến; phụ đề `.srt`; 3–5 phút | Cao Vũ Khương Duy | 07/12/2026 |
| Cập nhật slide bảo vệ | Giữ tối đa 10 trang, thêm số đo mới, ghi MSSV | Cao Vũ Khương Duy | 08/12/2026 |
| Hồ sơ TDD, khai báo AI, CHANGELOG | Ghi thứ tự test → mã của đợt 04–07/12 vào `evidence/tdd.md`; cập nhật `docs/khai_bao_ai.md` | Nguyễn Minh Đức | 07/12/2026 |
| Thử mô hình nhỏ | Kiểm `qwen2.5:1.5b` trên máy yếu; bảo đảm hệ thống vẫn an toàn khi tắt Ollama | Nguyễn Hữu Huy Hoàng | 07/12/2026 |
| Phạm vi giữ hoặc bỏ | Giữ M7, M8, M9 và phần mở rộng đối chiếu văn bản cũ; không làm M10 và chưa làm xuất PDF/A, ghi vào mục giới hạn | Cả nhóm đã thống nhất | 04/12/2026 |

**4. Việc trễ hạn từ buổi trước và cách hỗ trợ**

- Tất cả việc giao ở buổi 02 đã xong đúng hạn 04/12/2026. Không có việc trễ.

### III. Kết thúc cuộc họp

- Cuộc họp kết thúc lúc 21:00 cùng ngày. Biên bản được lập nhằm ghi nhận các nội dung đã trao đổi và thống nhất của cả nhóm trong cuộc họp.
- Vướng mắc cần giảng viên hỗ trợ/giải đáp thắc mắc:
    1. Nhóm làm M7, M8, M9 và không làm M10; video demo dự phòng vẫn có phụ đề. Như vậy đã đủ yêu cầu tối thiểu 03 thành phần từ M7–M10 chưa ạ?

<br>

| Chủ trì | Thư ký |
|---|---|
| Nguyễn Minh Đức | Cao Vũ Khương Duy |
