# Phân công tệp và thứ tự đẩy mã lên GitHub

Mỗi thành viên đẩy phần việc của mình bằng tài khoản GitHub của chính mình, theo 17 bước dưới đây. Phân vai lấy từ `README.md` và bản cam kết nhóm. Kế hoạch nằm trong `scripts/chia_viec.py`. Lệnh `python -m scripts.chia_viec xuat` tạo cho mỗi người một thư mục và một tệp zip, gồm các tệp của từng bước, thông điệp commit, nội dung PR và hướng dẫn riêng (`HUONG_DAN.md`).

## 1. Nguyên tắc

- Mỗi người commit và push bằng tài khoản của mình (`git config user.name`, `git config user.email` trong kho của mình). Không dùng tài khoản người khác, không sửa ngày hay tác giả commit.
- Giữ dòng `AI-assisted` trong commit và mục "Phần AI làm" trong PR. Mã và tài liệu được tạo với trợ lý AI và đã khai báo trong `docs/khai_bao_ai.md`.
- Trước khi đẩy, đọc hiểu các tệp của mình: khi bảo vệ, mỗi người phải mở mã và giải thích được phần mình phụ trách.
- Mỗi PR một phần việc, có một thành viên khác duyệt. Từ bước 9 trở đi, CI phải xanh mới được merge.
- Không sửa nội dung tệp khi chép, để bản cuối trùng bản đã kiểm thử (82 test, số đo trong `evidence/`). Muốn sửa gì thì mở PR riêng sau bước 17.

## 2. Mỗi người phụ trách tệp nào

| Thành viên | Tệp phụ trách | Bước |
|---|---|---|
| **Nguyễn Minh Đức** – 23110158<br>PM & QA / Quản trị rủi ro | `README.md`, `AGENTS.md`, `LICENSE`, `.gitignore`, `.env.example`, mẫu PR/issue trong `.github/`<br>`spec.md`, `pytest.ini`, `tests/` (trừ 2 tệp test giao diện)<br>`docs/SRS.md`, `docs/ho_so_quan_tri.md`, `docs/roi.md`, `docs/nguon_tham_khao.md`, `docs/khai_bao_ai.md`, `docs/ma_tran_yeu_cau.md`, `docs/cau_hoi_bao_ve.md`, `docs/github_va_nop_bai.md`, `docs/bao_cao_du_an.md`, `docs/quan_ly_nhom/` (cam kết, kế hoạch, biên bản, nhật ký, phiếu đánh giá chéo mẫu, tệp này)<br>`scripts/verify_metrics.py`, `scripts/package_release.py`, `scripts/make_report.py`, `scripts/chia_viec.py`<br>`media/bao_cao_CK11.docx`, `evidence/pytest.txt`, `evidence/tdd.md`, `CHANGELOG.md` | 1, 2, 3, 8, 16, 17 |
| **Nguyễn Hữu Huy Hoàng** – 23110339<br>Backend & AI / Dữ liệu | `app/` (FastAPI, SQLite, quy trình, kiểm tra DOCX, chặn văn bản mật, Ollama M1, RAG M7, agent M8)<br>`run.py`, `requirements.txt`, `requirements-lock.txt`, `Dockerfile`, `docker-compose.yml`, `.dockerignore`, `.github/workflows/test.yml`<br>`data/` (40 văn bản mẫu, kho tri thức, câu hỏi vàng, nhiệm vụ agent, Phụ lục I NĐ 30)<br>`scripts/seed.py`, `evaluate.py`, `sql_handcheck.py`, `reminders.py` (M9), `probe_ollama.py`, `fetch_appendix.py`<br>bằng chứng đánh giá trong `evidence/` (`*.json` đánh giá, `chart_docx_errors.svg`)<br>`docs/kien_truc.md`, `docs/danh_gia.md`, `docs/chi_so.md`, `docs/data_card.md`, `docs/huong_dan_trien_khai.md` | 4, 5, 6, 7, 9, 10 |
| **Cao Vũ Khương Duy** – 23110163<br>Giao diện & Truyền thông | `web/` (`index.html`, `style.css`, `app.js`)<br>`tests/test_ui_navigation.py`, `tests/test_ui_layout.py`, `requirements-dev.txt`, `scripts/browser_demo.py`<br>`docs/huong_dan_su_dung.md`, ảnh `evidence/ui-*.png`, `evidence/browser_check.json`, `evidence/video_check.json`<br>`media/demo-ck11.webm`, `media/demo-ck11.srt`, `media/kich_ban_demo.md`, `media/bao_ve_CK11.pptx`, `media/so_tai_san.md`, `scripts/make_slides.mjs` | 11, 12, 13, 14, 15 |

Danh sách đầy đủ từng tệp nằm trong `STEPS` của `scripts/chia_viec.py`. Lệnh `python -m scripts.chia_viec kiem-tra` xác nhận mỗi tệp của kho thuộc đúng một bước.

## 3. Thứ tự 17 bước

| Bước | Người đẩy | Nhánh | Người duyệt | Commit | Số tệp |
|---|---|---|---|---|---|
| 1 | Nguyễn Minh Đức | `main` | — (trước khi bật bảo vệ nhánh) | `chore: khởi tạo kho, quy ước nhóm và cam kết` | 11 |
| 2 | Nguyễn Minh Đức | `docs/yeu-cau` | Nguyễn Hữu Huy Hoàng | `docs: SRS rút gọn, nguồn tham khảo, hồ sơ quản trị và ROI` | 4 |
| 3 | Nguyễn Minh Đức | `test/dac-ta` | Nguyễn Hữu Huy Hoàng | `test: đặc tả bảng ví dụ và test chấp nhận trước khi viết mã` | 12 |
| 4 | Nguyễn Hữu Huy Hoàng | `feat/csdl-quy-trinh` | Nguyễn Minh Đức | `feat: CSDL SQLite, mô hình dữ liệu và quy trình trình duyệt` | 7 |
| 5 | Nguyễn Hữu Huy Hoàng | `feat/kiem-tra-the-thuc` | Nguyễn Minh Đức | `feat: kiểm tra thể thức DOCX, chặn văn bản mật và 40 văn bản mẫu seed=3051` | 48 |
| 6 | Nguyễn Hữu Huy Hoàng | `feat/llm-rag-agent` | Cao Vũ Khương Duy | `feat: Ollama cục bộ, RAG có trích dẫn và agent có cổng xác nhận` | 10 |
| 7 | Nguyễn Hữu Huy Hoàng | `feat/api-nhac-viec` | Cao Vũ Khương Duy | `feat: API FastAPI và tác vụ nhắc việc theo lịch` | 2 |
| 8 | Nguyễn Minh Đức | `test/kiem-chung-so-do` | Nguyễn Hữu Huy Hoàng | `test: kiểm chứng ngưỡng số đo và đóng gói bản phát hành` | 2 |
| 9 | Nguyễn Hữu Huy Hoàng | `ci/kiem-thu-danh-gia` | Nguyễn Minh Đức | `ci: chạy test, đánh giá và kiểm số đo ở mỗi PR` | 15 |
| 10 | Nguyễn Hữu Huy Hoàng | `docs/kien-truc-danh-gia` | Cao Vũ Khương Duy | `docs: kiến trúc, đánh giá, hợp đồng chỉ số, data card và hướng dẫn triển khai` | 5 |
| 11 | Cao Vũ Khương Duy | `test/giao-dien` | Nguyễn Minh Đức | `test: kiểm thử giao diện trên Chrome trước khi làm giao diện` | 4 |
| 12 | Cao Vũ Khương Duy | `feat/giao-dien-web` | Nguyễn Hữu Huy Hoàng | `feat: giao diện web 7 màn hình, bản xem trước theo bố cục DOCX` | 3 |
| 13 | Cao Vũ Khương Duy | `docs/huong-dan-su-dung` | Nguyễn Minh Đức | `docs: hướng dẫn sử dụng kèm ảnh chụp giao diện` | 7 |
| 14 | Cao Vũ Khương Duy | `media/video-demo` | Nguyễn Hữu Huy Hoàng | `media: video demo dự phòng có phụ đề và kịch bản` | 4 |
| 15 | Cao Vũ Khương Duy | `media/slide-bao-ve` | Nguyễn Minh Đức | `media: slide bảo vệ và sổ tài sản truyền thông` | 3 |
| 16 | Nguyễn Minh Đức | `docs/ho-so-nop-bai` | Cao Vũ Khương Duy | `docs: khai báo AI, ma trận yêu cầu, báo cáo, bằng chứng kiểm thử và CHANGELOG` | 12 |
| 17 | Nguyễn Minh Đức | `docs/bien-ban-nhat-ky` | Nguyễn Hữu Huy Hoàng | `docs: biên bản họp 02–04 và nhật ký đóng góp 3 tuần` | 6 |

Vì sao theo thứ tự này:

- Test chấp nhận (bước 3) vào trước mã (bước 4–7), và test giao diện (bước 11) vào trước giao diện (bước 12), đúng quy ước test trước mã trong `AGENTS.md`.
- CI (bước 9) vào khi đã đủ mọi thứ nó gọi: `scripts.seed`, test, `scripts.evaluate` và `scripts.verify_metrics` (bước 8). Vì vậy lần chạy đầu tiên đã xanh, và mọi PR sau đó đều phải giữ CI xanh.
- Sau bước 7, `python -m pytest -q` cho `75 passed`. Sau bước 12, trên máy có Playwright và Chrome, kết quả là `82 passed`. CI không cài Playwright nên bỏ qua 2 tệp test giao diện.

## 4. Cách làm một bước

1. Đợi bước trước đó được merge vào `main`.
2. Giải nén gói của mình và mở `HUONG_DAN.md` trong đó; mỗi bước có sẵn khối lệnh.
3. Trong thư mục kho: chạy `git checkout main` và `git pull`, rồi tạo nhánh của bước (bước 1 đẩy thẳng lên `main`).
4. Chép nội dung thư mục `buoc_XX` vào gốc kho.
5. Chạy `git add -A` và `git status`. Lệnh `git status` chỉ được hiện đúng các tệp của bước.
6. Commit bằng tệp `buoc_XX_COMMIT.txt`, push nhánh, rồi mở PR với nội dung `buoc_XX_PR.md`.
7. Người duyệt đọc diff theo 5 câu hỏi của Sổ tay và chạy lại lệnh trong mục "Bằng chứng". Duyệt xong mới bấm Merge.

## 5. Việc của trưởng nhóm trên GitHub

- **Trước bước 1:**
  - Tạo kho private `ck11-van-thu-ai`, để trống: không tạo README, `.gitignore` hay license trên GitHub.
  - Mời Hoàng và Duy với quyền Write, và mời giảng viên làm cộng tác viên.
- **Sau bước 1:** vào Settings → Branches, thêm quy tắc cho `main`:
  - yêu cầu Pull Request trước khi merge, có 1 lượt duyệt;
  - không cho bỏ qua quy tắc, kể cả quản trị viên.
- **Sau bước 9 (CI đã chạy lần đầu):** thêm "Require status checks to pass", chọn `pytest`, và bật "Require branches to be up to date".
- **Sau bước 17:**
  - Lệnh `python -m scripts.chia_viec doi-chieu --dich <thư mục kho>` (chạy trong bản gốc) phải báo thiếu 0, khác 0, thừa 0.
  - Chạy thử README trên máy sạch.
  - Gắn thẻ `v1.0`, chạy `python -m scripts.package_release` và tạo GitHub Release trước hạn nộp.

Gợi ý lịch: 11/12 làm bước 1–3; 12/12 làm bước 4–10; 13/12 làm bước 11–17, rồi gắn thẻ `v1.0` trước 23:59.

## 6. Lịch sử phát triển gốc

Các mã commit nhắc tới trong `evidence/tdd.md` và `docs/khai_bao_ai.md` thuộc lịch sử phát triển gốc trên máy trưởng nhóm (tài khoản Git `minhducdevelop`, commit có dòng AI-assisted). Lịch sử này có thứ tự test đỏ → mã xanh của từng tính năng.

Để người chấm tra được các mã commit đó, nên đẩy lịch sử gốc lên một nhánh lưu trữ và không merge vào `main`:

```powershell
git push origin claude/admin-document-assistant-f1c4ac:refs/heads/lich-su-goc
```

Nếu nhóm không đẩy nhánh này, cần ghi rõ trong khai báo AI rằng các mã commit đó chỉ có trên máy trưởng nhóm.
