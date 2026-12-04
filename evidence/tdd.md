# Bằng chứng thứ tự spec / test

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
