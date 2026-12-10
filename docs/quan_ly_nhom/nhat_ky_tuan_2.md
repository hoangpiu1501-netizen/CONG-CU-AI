# Nhật ký đóng góp tuần 2 (30/11 – 06/12/2026)

| Thành viên | Việc đã làm (commit/tệp liên quan) | Giờ | Việc tuần sau | Vướng mắc |
|---|---|---|---|---|
| Nguyễn Minh Đức | Viết test trước cho khung 4 loại dự thảo và tệp thiếu khổ giấy/lề (`a90a289`), văn bản mật (`4df7605`, `c93b684`), sổ văn bản đến (`90fd7a9`); cập nhật `spec.md`; lưu Phụ lục I NĐ30 kèm mã băm (`79a8239`); chủ trì họp 02 và 03 | 12 | Hồ sơ TDD, khai báo AI, rà soát ROI và hồ sơ quản trị | Cần thống nhất cách nhận diện nhãn "Độ mật" trong thuộc tính tệp |
| Nguyễn Hữu Huy Hoàng | Triển khai khung dự thảo theo loại (`29b727f`), chặn văn bản mật (`54a654b`, `d4b2757`, `app/policy.py`), sổ văn bản đến từ cơ quan khác (`fa48340`), đo đồng thời số đến (`364f7a2`); sinh lại dữ liệu và bằng chứng (`f1079ba`); thư ký họp 02 | 15 | Thử `qwen2.5:1.5b`, kiểm lại số đo trước đóng băng | Bằng chứng đồng thời ghi không cố định thứ tự, đã sửa (`adc2574`) |
| Cao Vũ Khương Duy | Sửa font tiêu đề tiếng Việt (`a798153`); biểu mẫu sổ đến dùng ngày địa phương, hiển thị `dd/mm/yyyy` (`4b091ca`, `7e803f6`); phát hiện và kiểm lại lỗi dữ liệu về muộn ghi đè màn hình (`71d2ce4`, `3f104b6`, `e57f49e`); thư ký họp 03 | 11 | Quay lại video demo, cập nhật slide | Chuyển màn hình nhanh gây hiển thị sai, cần test giao diện |

Họp trong tuần: biên bản 02 (01/12/2026), biên bản 03 (04/12/2026). Kết quả cuối tuần: 78 test passed.
