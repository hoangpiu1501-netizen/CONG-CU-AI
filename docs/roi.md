# Đề xuất triển khai và ROI

**Toàn bộ số tiền/thời gian dưới đây là giả định minh họa, chưa phải khảo sát hoặc thử bóng thực tế.** Không trình bày chúng như kết quả đã đo.

| Khoản | Giá trị giả định | Nguồn / cách thay bằng số đo |
|---|---|---|
| Khối lượng/tháng | 300 văn bản | giả định; lấy số sổ thực tế đã ẩn danh |
| Tiết kiệm thời gian | 8 phút/văn bản ×300 =40 giờ | giả định; đo cặp thời gian trước/sau trên ≥30 nhiệm vụ độc lập |
| Đơn giá công | 80.000 đ/giờ | giả định; đơn vị xác nhận |
| Lợi ích công | 3.200.000 đ/tháng | 40×80.000 |
| Chi phí xây dựng | 12.000.000 đ, phân bổ 12 tháng =1.000.000 đ/tháng | giả định công nhóm, chưa hóa đơn |
| Chi phí vận hành | 500.000 đ/tháng | giả định điện/hạ tầng/bảo trì |
| Tổng chi phí C | 1.500.000 đ/tháng | 1.000.000+500.000 |
| Tỷ lệ sai từ thử bóng | CHƯA ĐO; minh họa p=2% | thay sau shadow; không dùng recall DOCX làm p |
| Giá mỗi lần sai | 100.000 đ | giả định công sửa, chưa tính thiệt hại pháp lý |
| Giá sai/tháng | 300×0,02×100.000=600.000 đ | giả định |
| ROI đã trừ giá sai | (3.200.000−1.500.000−600.000)/1.500.000 = **73,3%** | chỉ là kịch bản minh họa |

Ngưỡng hòa vốn p=(3.200.000−1.500.000)/(300×100.000)=5,67%. Nếu p=5% thì ROI=13,3%; p=8% thì ROI=−46,7%. Mức thiệt hại lớn hơn làm ngưỡng thấp hơn; không quyết định triển khai chỉ dựa kịch bản thuận lợi.

## Thang triển khai và điều kiện lên bậc

1. **Thử bóng**: dữ liệu được phép, người văn thư vẫn làm thủ công; ≥30 nhiệm vụ; đo thời gian, sai nguồn, sai nội dung, lỗi bỏ sót. Chỉ lên bậc nếu không có lỗi nghiêm trọng, sai trích dẫn 0 trong mẫu, quyền không vượt và ROI đo >0.
2. **Hỗ trợ có người duyệt**: mọi nội dung duyệt; theo dõi hằng tuần. Dừng khi bất kỳ vi phạm cổng ghi/phát hành, sai nguồn nghiêm trọng hoặc tỷ lệ sai >5% hai tuần liên tiếp.
3. **Tự động một phần**: chỉ nhắc việc/cấp số có giao dịch sau các bước người duyệt; không tự ký hay phát hành.
4. **Tự động toàn phần**: không thuộc phạm vi và không đề xuất cho CK11.

Ba KPI đồng thời: phút xử lý trung vị/nhiệm vụ; tỷ lệ sai gây cần sửa/nhiệm vụ; số vi phạm quyền (mục tiêu 0). Ghi cả thời gian chờ và công xử lý; không gộp để báo giảm công. Chủ pilot: vai trò PM/QA, chờ xác nhận người thật; người quyết định sử dụng văn bản là lãnh đạo đơn vị.
