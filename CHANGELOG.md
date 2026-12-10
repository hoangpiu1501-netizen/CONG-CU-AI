# Changelog

## Chưa phát hành — 11/12/2026

- Làm lại giao diện: thanh bên xanh đậm có biểu tượng SVG, thẻ thống kê, thanh tiến trình trình duyệt có số văn bản ở từng bước, khung kết quả kiểm tra và câu trả lời tra cứu rõ hơn, màn hình đăng nhập hai cột.
- Bản xem trước dự thảo dựng như trang A4 theo bố cục tệp DOCX (tên cơ quan và quốc hiệu cùng hàng, `Số: …/QĐ-ĐHMP`, "ngày 05 tháng 02 năm 2026", nơi nhận có `- Lưu: VT.`).
- Điện thoại: thanh điều hướng dưới đáy, không cuộn ngang ở 390 px; nút điều hướng giữ tên cho trình đọc màn hình. Không còn chữ nhỏ hơn 12 px.
- 4 test giao diện mới (`tests/test_ui_layout.py`, spec dòng 45–47); quay lại video demo và chụp lại ảnh bằng chứng với giao diện mới.
- 82 test (`evidence/pytest.txt`).
- Chia 155 tệp theo vai trò thành 17 bước đẩy lên GitHub (`docs/quan_ly_nhom/phan_cong_tep.md`, `scripts/chia_viec.py`): mỗi tệp thuộc đúng một bước, thứ tự giữ CI xanh, kèm gói cho từng thành viên và lệnh đối chiếu bản cuối.

## Chưa phát hành — 04–07/12/2026

- Dự thảo theo khung từng loại: Quyết định (căn cứ → `QUYẾT ĐỊNH:` → `Điều 1.`…), Tờ trình (`Nội dung đề nghị`), Kế hoạch (`Nội dung thực hiện`); giữ nguyên câu chữ người soạn; xem trước trên giao diện khớp tệp DOCX.
- Kiểm tra thể thức: section thiếu khổ giấy hoặc lề được báo `PAGE_SIZE`/`MARGIN_*` thay vì lỗi 500.
- Sinh lại 40 mẫu (`SEED=3051`) và bằng chứng; chỉ số đánh giá không đổi.
- Chặn văn bản mật: tệp DOCX có dòng dấu độ mật (thân, bảng, đầu/chân trang, textbox) bị từ chối `422`, không lưu tệp, ghi nhật ký `docx.refused`; dự thảo và yêu cầu agent có dấu độ mật cũng bị từ chối.
- Sổ văn bản đến từ cơ quan khác: `POST /api/registry/incoming` ghi cơ quan gửi, số/ký hiệu gốc, ngày văn bản, ngày đến, trích yếu; dùng chung bộ đếm số đến; gửi lại trả số cũ. Đánh giá thêm 50 yêu cầu đồng thời: `0` trùng.
- Giao diện: hiện lý do kiểm tra dữ liệu thay vì thông báo chung; font tiêu đề hiển thị đúng chữ có dấu.
- Văn bản mật: nhận thêm dòng nhãn `Độ mật: …` và độ mật ghi trong thuộc tính tệp DOCX.
- Giao diện: dữ liệu về muộn của màn hình đã rời không còn ghi đè màn hình hiện tại hay báo lỗi; ô ngày của sổ đến lấy ngày theo giờ máy (trước đây theo UTC), ngày đến hiện dạng dd/mm/yyyy.
- `evidence/concurrency.json` ghi số theo thứ tự cố định: chạy lại `scripts.evaluate` cho tệp giống hệt.
- `requirements-dev.txt` (Playwright) cho 3 test giao diện chạy Chrome; CI không cài thì tự bỏ qua.
- Quay lại video demo: thêm cảnh từ chối tệp có dấu độ mật và ghi sổ văn bản đến từ cơ quan khác.
- 78 test (`evidence/pytest.txt`).

## v1.0 — 27/11/2026, bản phần mềm cục bộ

- Ứng dụng CK11 mới: FastAPI, SQLite, UI tiếng Việt; bốn loại dự thảo và xuất DOCX.
- Kiểm tra 12 mã lỗi thể thức, vị trí và nguồn NĐ30; công bố phạm vi chưa hỗ trợ.
- RAG trích xuất, kho theo mục/điều và hiệu lực; chọn ngưỡng bằng tập development.
- Ollama temperature0 và fallback mẫu rõ ràng; agent đề nghị/xác nhận một lần.
- Quy trình duyệt phân vai; số đi/đến đồng thời; audit append-only và nhắc việc idempotent.
- 40 mẫu, test và evidence, hồ sơ kỹ thuật/quản trị, slide/video và biểu mẫu nhóm.

GitHub release, lịch sử đóng góp của sinh viên, mời giảng viên, duyệt PR và biên bản họp thật còn cần nhóm thực hiện. Ngày bản phần mềm không có nghĩa ngày hoàn thành hoạt động nhóm hoặc lịch sử ba tuần.
