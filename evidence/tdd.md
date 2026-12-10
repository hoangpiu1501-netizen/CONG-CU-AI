# Bằng chứng thứ tự spec / test

> Mã commit nhắc trong tệp này (ví dụ `a90a289`, `d2a8a3f`) thuộc lịch sử phát triển gốc trên máy trưởng nhóm (tác giả `Codex AI-assisted` và tài khoản Git `minhducdevelop`), được đẩy lên nhánh lưu trữ `lich-su-goc`. Nhánh `main` trên GitHub do từng thành viên đẩy lại theo vai trò, theo `docs/quan_ly_nhom/phan_cong_tep.md`; trên `main`, test chấp nhận (bước 3) và test giao diện (bước 11) cũng vào trước mã tương ứng.

Commit gốc `5dd3bc3`: `test: define CK11 acceptance cases before implementation`.

Tác giả: Codex AI-assisted <codex@local.invalid>; không đại diện commit của sinh viên.

Ngay sau commit, đã chạy Python venv `-m pytest -q`: thất bại ở import `from app.main import create_app`, `ModuleNotFoundError: No module named 'app'`. Đây là trạng thái đỏ lúc chưa có app. Mã implementation được tạo sau đó. Bộ test bổ sung robustness được thêm để kiểm hành vi an toàn, không nhận là tất cả đều viết trước mã.

Lần kiểm trong giai đoạn triển khai ban đầu vô tình thu thập cả test tham chiếu dưới tmp/ và lỗi import mô-đun mẫu. Đã giới hạn pytest bằng `testpaths=tests`; không sửa/xóa test của dự án để che lỗi.

Kết quả cuối: `evidence/pytest.txt`. CI file chưa được chạy trên GitHub trong phiên này.

## Đợt 04/12/2026 — khung nội dung 4 loại dự thảo, section thiếu thuộc tính trang

Commit `a90a289` (Codex AI-assisted) thêm `tests/test_draft_templates.py` trước mã. Trên mã cũ, 4 test đỏ đúng lý do: Quyết định thiếu dòng `QUYẾT ĐỊNH:` và `Điều 1.`; Tờ trình/Kế hoạch thiếu mục nội dung; `inspect_docx` ném `AttributeError: 'NoneType' object has no attribute 'mm'` khi thiếu `w:pgSz` (qua API là lỗi 500).

Test `test_decision_keeps_legal_grounds_above_the_decision_line` được viết cùng phiên với phần triển khai (Claude AI-assisted), không viết trước mã. Đã kiểm nó đỏ trên mã cũ bằng `git stash push app/docx_tools.py` rồi chạy `python -m pytest -q tests/test_draft_templates.py`: `5 failed, 2 passed`. Sau triển khai: `58 passed` (`evidence/pytest.txt`). Không sửa kỳ vọng của test có sẵn.

`scripts/seed.py` dùng `build_docx`, nên đã chạy lại `python -m scripts.seed` và `python -m scripts.evaluate`. 30 mẫu Quyết định/Tờ trình/Kế hoạch đổi mã băm; mọi chỉ số trong `evidence/evaluation.json` giữ nguyên.

## Đợt 04/12/2026 — chặn văn bản mật

Commit `4df7605` (test, Claude AI-assisted) thêm `tests/test_confidential.py` và `spec.md` dòng 33–35 trước mã. Commit `54a654b` triển khai (`app/policy.py`).

## Đợt 04/12/2026 — sổ văn bản đến từ cơ quan khác

Commit `90fd7a9` (test, Claude AI-assisted) thêm `tests/test_incoming.py` và `spec.md` dòng 36–39 trước mã. Commit `fa48340` triển khai `POST /api/registry/incoming`; `364f7a2` thêm phép đo 50 yêu cầu đồng thời vào `scripts/evaluate.py`.

## Kiểm lại thứ tự đỏ → xanh

Mỗi commit được lấy ra một worktree riêng (`git worktree add --detach <thư mục> <commit>`), chạy `python -m pytest -q <tệp test>` với `LLM_MODE=offline`:

| Commit | Tệp test | Kết quả |
|---|---|---|
| `4df7605` (test) | `tests/test_confidential.py` | `6 failed` |
| `54a654b` (mã) | `tests/test_confidential.py` | `6 passed` |
| `90fd7a9` (test) | `tests/test_incoming.py` | `1 error`: `ImportError: cannot import name 'register_incoming' from 'app.workflow'` |
| `fa48340` (mã) | `tests/test_incoming.py` | `5 passed` |

Không sửa kỳ vọng của test có sẵn. Toàn bộ bộ test sau đợt này: `69 passed` (`evidence/pytest.txt`).

## Đợt 04–07/12/2026 — nhãn độ mật, dữ liệu về muộn, ngày theo giờ địa phương

Mỗi thay đổi có commit test (đỏ) trước commit mã. Hai commit không có test riêng vì không đổi hành vi của ứng dụng: `adc2574` ghi `evidence/concurrency.json` theo thứ tự cố định (kiểm bằng 3 lần chạy `python -m scripts.evaluate`, `git diff evidence/` rỗng cả 3 lần) và `ca72af8` quay lại video demo.

Chạy lại trong worktree riêng như trên, `LLM_MODE=offline`:

| Commit | Tệp test | Kết quả |
|---|---|---|
| `c93b684` (test) | `tests/test_confidential.py` | `5 failed, 7 passed`; mọi lỗi là `assert 200 == 422` |
| `d4b2757` (mã) | `tests/test_confidential.py` | `12 passed` |
| `71d2ce4` (test) | `tests/test_ui_navigation.py` | `1 failed`: `#draft-form` bị Nhật ký về muộn ghi đè |
| `3f104b6` (test) | `tests/test_ui_navigation.py` | `2 failed`; lỗi mới: `Cannot set properties of null (setting 'innerHTML')` |
| `e57f49e` (mã) | `tests/test_ui_navigation.py` | `2 passed` |
| `4b091ca` (test) | `tests/test_ui_navigation.py` | `1 failed, 2 passed`: `assert '2026-12-04' == '2026-12-05'` |
| `7e803f6` (mã) | `tests/test_ui_navigation.py` | `3 passed` |

Ba test giao diện cần `requirements-dev.txt` và Chrome. Khi ẩn Playwright như CI: `75 passed, 1 skipped`. Toàn bộ bộ test sau đợt này: `78 passed` (`evidence/pytest.txt`). Không sửa kỳ vọng của test có sẵn. Lần đầu viết `test_late_view_does_not_overwrite_current_view`, lỗi đầu tiên nằm ở chính test (truyền `list.append` làm route handler, gọi `continue_()` sau `unroute`); đã sửa test trước khi commit, kỳ vọng không đổi.

## Đợt 11/12/2026 — giao diện mới

Test giao diện viết và commit trước (`d2a8a3f`, spec dòng 45–47), sau đó mới sửa CSS/HTML (`e59013c`) và JavaScript (`d8100f0`). Chạy lại trong worktree riêng, `LLM_MODE=offline`, Chrome qua Playwright:

| Commit | Tệp test | Kết quả |
|---|---|---|
| `d2a8a3f` (test) | `tests/test_ui_layout.py` | `4 failed`: chữ `9px` ("TRỢ LÝ VĂN PHÒNG") ở 1440×900 và 390×844; nút điều hướng "Tổng quan" mất tên trên điện thoại; bản xem trước chưa có `[data-part="agency"]` |
| `e59013c` (CSS/HTML) | `tests/test_ui_layout.py`, `tests/test_ui_navigation.py` | `2 failed, 5 passed`: còn thiếu tên nút điều hướng và bản xem trước có cấu trúc |
| `d8100f0` (JS) | `tests/test_ui_layout.py`, `tests/test_ui_navigation.py` | `7 passed` |

Commit `379798f` không có test riêng vì chỉ sửa hiển thị, không đổi hành vi: dòng giới thiệu ở màn hình đăng nhập bị tách cột, và hiệu ứng hiện dần chạy lại mỗi lần vẽ lại màn hình (làm ảnh chụp bị mờ). Kiểm bằng ảnh chụp Playwright ở 1440×900, 1280×720, 1024×768, 390×844 và chạy lại các test giao diện.

Khi ẩn Playwright như CI: `75 passed, 2 skipped` (hai tệp test giao diện tự bỏ qua). Toàn bộ bộ test sau đợt này: `82 passed` (`evidence/pytest.txt`). Không sửa kỳ vọng của test có sẵn; 3 test giao diện cũ vẫn chạy với giao diện mới.

