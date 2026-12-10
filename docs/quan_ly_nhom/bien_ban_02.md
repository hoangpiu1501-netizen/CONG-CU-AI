<div align="center">

## BÁO CÁO BIÊN BẢN HỌP

</div>

### I. Thông tin cuộc họp

| Nội dung | Chi tiết |
|---|---|
| Biên bản họp nhóm | 02 |
| Thời gian | Thứ Ba, ngày 01/12/2026, 20:00 – 21:00 |
| Hình thức | Trực tuyến (Google Meet) |
| Chủ trì | Nguyễn Minh Đức (Trưởng nhóm) |
| Thư ký | Nguyễn Hữu Huy Hoàng |
| Thành viên | Nguyễn Minh Đức - 23110158<br>Nguyễn Hữu Huy Hoàng - 23110339<br>Cao Vũ Khương Duy - 23110163 |

- Thành phần có mặt: Tham gia đầy đủ (3/3 thành viên)
- Vắng: 0

### II. Nội dung cuộc họp

**1. Mục đích cuộc họp**

- Rà soát bản nền đã dựng trong tuần 1 (`spec.md`, test, dữ liệu `SEED=3051`, API, giao diện); đối chiếu với yêu cầu F1–F5 của CK11 để tìm phần còn thiếu; chia việc tuần 2 trước mốc M2 (04/12/2026).

**2. Bằng chứng đã xem và chạy trong buổi họp**

| Bằng chứng | Kết quả | Người chạy |
|---|---|---|
| `python -m pytest -q` (LLM_MODE=offline) trên bản nền commit `664426c` | 51 passed | Nguyễn Minh Đức |
| `python -m scripts.evaluate` | Phát hiện lỗi thể thức 25/25, báo nhầm 0/15; cấp số đồng thời 0 trùng; trích dẫn sai 0/30 | Nguyễn Hữu Huy Hoàng |
| Chạy `run.py`, thử luồng soạn → trình duyệt → ghi sổ trên trình duyệt | Chạy được đầu–cuối; dự thảo mới chỉ có khung chung, chưa tách theo loại văn bản | Cao Vũ Khương Duy |

**3. Phân chia công việc cho từng thành viên**

| Nội dung | Kết luận | Người phụ trách | Hạn |
|---|---|---|---|
| F2 – khung nội dung theo 4 loại văn bản | Quyết định phải có Căn cứ → `QUYẾT ĐỊNH:` → `Điều 1.`; Tờ trình có "Nội dung đề nghị"; Kế hoạch có "Nội dung thực hiện". Viết test trước (`tests/test_draft_templates.py`), sau đó mới sửa mã | Nguyễn Minh Đức (test, `spec.md`)<br>Nguyễn Hữu Huy Hoàng (triển khai) | 04/12/2026 |
| F1 – tệp thiếu khổ giấy/lề | Khi section không khai báo khổ giấy/lề, hệ thống phải báo `PAGE_SIZE`/`MARGIN_*` thay vì lỗi 500 | Nguyễn Hữu Huy Hoàng | 04/12/2026 |
| Quản trị – không đưa văn bản mật vào hệ thống | Bổ sung kiểm tra dấu độ mật trong tệp tải lên, dự thảo và agent, trả về `422` | Nguyễn Minh Đức (test)<br>Nguyễn Hữu Huy Hoàng (mã) | 04/12/2026 |
| F4 – sổ văn bản đến từ cơ quan khác | Thêm `POST /api/registry/incoming`, đo thêm cấp số đến khi đồng thời | Nguyễn Hữu Huy Hoàng | 04/12/2026 |
| Giao diện – biểu mẫu sổ đến, ngày `dd/mm/yyyy` | Bổ sung màn hình nhập văn bản đến; kiểm tra tiêu đề tiếng Việt hiển thị đủ dấu | Cao Vũ Khương Duy | 04/12/2026 |
| M1 – chạy Ollama cục bộ | Cài `qwen2.5:3b`, ghi `evidence/ollama_probe.json`; hệ thống vẫn chạy khi tắt mô hình | Nguyễn Hữu Huy Hoàng | 04/12/2026 |
| Nguồn NĐ 30/2020/NĐ-CP | Lưu Phụ lục I trong `data/sources/` kèm mã băm để kiểm tra khi không có mạng | Nguyễn Minh Đức | 04/12/2026 |

**4. Việc trễ hạn từ buổi trước và cách hỗ trợ**

- Không có việc trễ hạn. Cả nhóm thống nhất mỗi thay đổi đi theo thứ tự: commit `test:` (đỏ) → commit `feat:`/`fix:` (xanh).

### III. Kết thúc cuộc họp

- Cuộc họp kết thúc lúc 21:00 cùng ngày. Biên bản được lập nhằm ghi nhận các nội dung đã trao đổi và thống nhất của cả nhóm trong cuộc họp.
- Vướng mắc cần giảng viên hỗ trợ/giải đáp thắc mắc:
    1. Máy của một thành viên không đủ RAM cho `qwen2.5:3b`; nhóm có được dùng `qwen2.5:1.5b` cho phần demo không ạ?
    2. Phụ lục I Nghị định 30/2020/NĐ-CP được lưu kèm trong kho để kiểm tra ngoại tuyến; như vậy có phù hợp yêu cầu về nguồn dữ liệu không ạ?

<br>

| Chủ trì | Thư ký |
|---|---|
| Nguyễn Minh Đức | Nguyễn Hữu Huy Hoàng |
