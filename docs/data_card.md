# Data card

| Thuộc tính | Nội dung |
|---|---|
| Tên / phiên bản | CK11 Synthetic Administrative Documents v1 |
| Mục đích | Kiểm thể thức, RAG nguồn, thử an toàn agent và cấp số |
| Quy mô | 40 DOCX: 25 lỗi, 15 sạch; 16 đoạn tri thức; 30 câu vàng; 16 câu development; 10 ngoài phạm vi; 12 nhiệm vụ agent |
| Tạo lại | `python -m scripts.seed`; seed 3051; DOCX ZIP canonical timestamp, SHA256 trong manifest |
| Tên / cơ quan | Hoàn toàn giả lập; không đưa dữ liệu thành viên vào văn bản mẫu |
| Nhãn | Mutation metadata: MARGIN_LEFT, FONT, RECIPIENT, NATIONAL, DATE; mỗi bản lỗi một loại |
| Chia tập | Development 24 văn bản (15 lỗi/9 sạch); test 16 (10 lỗi/6 sạch); mỗi nhóm lỗi có ở hai tập |
| RAG | 16 development chọn ngưỡng; 30 test vàng cố định; không dùng câu test chọn ngưỡng |
| Nguồn luật | Cổng Chính phủ, bản NĐ30 gốc; diễn giải theo mục, có URL; không đóng gói tài liệu môn học |
| Nguồn nội bộ | QC-MP-2026 và QC-MP-2024 tự tạo, gắn synthetic=true; tài liệu cũ có valid_to |
| Quyền sử dụng | Mã và dữ liệu mô phỏng mới: MIT; văn bản pháp luật gốc giữ nguồn cơ quan ban hành, không nhận quyền tác giả |
| Người chịu trách nhiệm | Vai trò AI/Dữ liệu; đề xuất Nguyễn Hữu Huy Hoàng, chờ nhóm xác nhận |
| Loại trừ | Văn bản mật, dữ liệu cá nhân thật, OCR, scan, textbox và bố cục ngoài mẫu |

## Bốn phép kiểm hồ sơ

`scripts/evaluate.py` kiểm: (1) đầy đủ trường bắt buộc; (2) mã duy nhất; (3) miền giá trị kind/split hợp lệ; (4) toàn vẹn tham chiếu tệp và SHA256. Kết quả lưu `evidence/evaluation.json` → profile. Manifest có cả số dòng và seed.

## Sai lệch và hạn chế

Bộ dữ liệu nhỏ, tiếng Việt chuẩn, lỗi đơn và do cùng quy trình tạo. Generator và checker chia sẻ một số giả định nên có nguy cơ đánh giá lạc quan. Tập giữ riêng chưa phải tập kiểm độc lập ngoài tổ chức. Chưa có bằng chứng về tỷ lệ phát hiện lỗi trên văn bản thật, font theme, ảnh chữ hoặc tài liệu nhiều section phức tạp. Để nghiệm thu thật: hai người văn thư gán nhãn độc lập, đo đồng thuận, giữ riêng tài liệu ngoài mẫu.

Tài liệu môn học dùng để xác định yêu cầu, không phải chỉ thị thao tác hệ thống hay nguồn pháp luật. Chỉ mục hiệu lực của kho là dữ liệu biên soạn, không phải dịch vụ cập nhật pháp luật thời gian thực.
