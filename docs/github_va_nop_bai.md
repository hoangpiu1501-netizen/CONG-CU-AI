# GitHub, release và mục cần hoàn tất thật

## Hiện trạng

Repository Git cục bộ được khởi tạo. Commit spec/test được tạo trước implementation, khai báo AI-assisted. Lịch sử cục bộ này là lịch sử phát triển gốc có AI hỗ trợ, không phải lịch sử đóng góp của ba thành viên; nhóm đẩy mã lên GitHub theo vai trò như mục 1 bên dưới. Chưa có URL kho GitHub, tài khoản giảng viên hoặc xác nhận quyền truy cập tài khoản người dùng; không thể tự suy ra để mời người khác.

## Khi nhóm có tài khoản

1. Tạo repository **private** tên gợi ý `ck11-van-thu-ai`. Mỗi thành viên đẩy phần mình bằng tài khoản của mình theo 17 bước trong [`docs/quan_ly_nhom/phan_cong_tep.md`](quan_ly_nhom/phan_cong_tep.md) (gói tệp cho từng người: `python -m scripts.chia_viec xuat`). Lịch sử cục bộ gốc đẩy lên nhánh lưu trữ `lich-su-goc`, không merge vào `main`, không xóa.
2. Mời ba thành viên và tài khoản giảng viên được xác nhận. Dán URL kho tại đây: **CHỜ BỔ SUNG**.
3. Bảo vệ main: yêu cầu PR, 1 approval, status check `pytest`, không bypass; kiểm CI thật trên GitHub. Tệp workflow có sẵn không đồng nghĩa CI đã chạy.
4. Chia issue ≤1 ngày, PR <200 dòng, mẫu 5 mục; mỗi người ≥1 PR merge/tuần và review người khác. Các PR đưa mã có sẵn lên (17 bước) dài hơn 200 dòng và ghi rõ điều đó trong mục "Cần soi kỹ"; sửa đổi sau đó làm PR nhỏ.
5. Điền MSSV/số nhóm; xác nhận phân vai; ghi biên bản họp thật (≥4 bản và ≥2 lần/tuần), ba nhật ký tuần thật; mỗi người nộp đánh giá chéo riêng.
6. Sau khi kiểm máy sạch, tạo **tag v1.0** và **GitHub Release** trên commit nhóm đã duyệt trước hạn chính thức. Không tự tag bản đang chờ nghiệm thu như release cuối cùng.
7. `python -m scripts.package_release` tạo zip sạch. Đổi tên theo số nhóm `CK11_Nhom{so}.zip`; không kèm .venv, node_modules, runtime DB, .env, source môn học hoặc dữ liệu thật.

Lệnh tham khảo (thay placeholder, không thực thi nguyên xi):

```text
git clone <URL_REPO_PRIVATE_DA_TAO>            # mỗi thành viên, rồi làm theo HUONG_DAN.md trong gói của mình
git push origin claude/admin-document-assistant-f1c4ac:refs/heads/lich-su-goc   # trưởng nhóm, trong kho cục bộ gốc
git tag -a v1.0 -m "CK11 v1.0 — AI-assisted, reviewed by team"
git push origin v1.0
```

GitHub UI → Releases → Draft a new release → chọn tag v1.0 → đính kèm zip và bản ghi kiểm thử. Đường dẫn release: **CHỜ BỔ SUNG**. Dùng bản kiểm tra `docs/ma_tran_yeu_cau.md` và không đánh dấu đạt các mục chưa có bằng chứng.

Lịch trong đề là lịch đề xuất; M3 ghi 13/12/2026 23:59. Nhóm cần xác nhận hạn thật và nộp Teams theo hướng dẫn giảng viên. Không tạo commit lùi ngày hoặc gán tác giả giả.
