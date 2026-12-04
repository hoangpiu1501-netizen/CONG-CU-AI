# Nguồn ngoại tuyến cho CK11

Mở [Phụ lục I của Nghị định 30/2020/NĐ-CP](nd30-2020-phu-luc-i.pdf) để đối chiếu quy định về thể thức, kỹ thuật trình bày văn bản hành chính và bản sao. Chính phủ ban hành Nghị định ngày **05/03/2020**. Cổng Thông tin điện tử Chính phủ cung cấp [hồ sơ văn bản](https://chinhphu.vn/?docid=199378&pageid=27160) và [bản PDF ký gốc](https://datafiles.chinhphu.vn/cpp/files/vbpq/2020/03/30.signed.pdf).

| Tệp | Phạm vi | SHA-256 |
|---|---|---|
| `30.signed.pdf` ở nguồn chính thức | 76 trang, 3.027.818 byte | `be2514460c953141923579e4a0ddd0249c611643a59514976790dc1d90589178` |
| `nd30-2020-phu-luc-i.pdf` trong bộ nộp | Trang 21–36 của PDF gốc, đủ 16 trang, 785.163 byte | `72d7ecc6575a31ebdcdb5a9b355cbf7719bceaff5fc7759054d357b75d366606` |

Số trang tính từ 1 theo trình xem PDF. Trang 21 mở đầu Phụ lục I. Trang 35 mở đầu phần trình bày bản sao. Trang 37 đã sang Phụ lục II. Để kiểm bản ký điện tử, dùng toàn bộ tệp gốc của Chính phủ. Bản ngoại tuyến giữ nguyên nội dung trang trích. Dữ liệu hiệu lực của kho được quản lý riêng và cần rà soát khi có sửa đổi.

**Tái lập** bằng Python từ gốc kho. Các lệnh này chỉ dành cho người cập nhật nguồn, ứng dụng đã có sẵn phụ lục.

```text
python -m pip install pypdf==6.21.4
python -m scripts.fetch_appendix
```

Nếu đã tải bản ký, dùng `python -m scripts.fetch_appendix --source duong-dan/30.signed.pdf`. Script kiểm mã băm bản gốc trước khi trích. Ngày 04/12/2026, cả 16 trang trích đã được dựng ở cùng kích thước với 16 trang tương ứng trong bản gốc và cho hình ảnh giống nhau.
