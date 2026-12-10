"""Chia tệp của dự án cho từng thành viên để mỗi người tự đẩy phần mình lên GitHub.

Kế hoạch 17 bước nằm trong STEPS (một nguồn duy nhất; docs/quan_ly_nhom/phan_cong_tep.md mô tả cùng nội dung).
Thứ tự bước giữ CI xanh: test chấp nhận trước mã, mã trước tệp CI, test giao diện trước giao diện.

  python -m scripts.chia_viec kiem-tra                     mọi tệp trong kho thuộc đúng 1 bước
  python -m scripts.chia_viec ke-hoach                     in bảng các bước (Markdown)
  python -m scripts.chia_viec xuat --ra dist/chia_viec     mỗi thành viên một thư mục + tệp zip
  python -m scripts.chia_viec doi-chieu --dich <kho clone> [--den-buoc N]
                                                           so kho trên máy thành viên với bản gốc
"""
import argparse
import fnmatch
import hashlib
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MEMBERS = {
    'duc': ('Nguyễn Minh Đức', '23110158', 'Trưởng nhóm (PM) & QA / Quản trị rủi ro'),
    'hoang': ('Nguyễn Hữu Huy Hoàng', '23110339', 'Kỹ sư Backend & AI / Dữ liệu'),
    'duy': ('Cao Vũ Khương Duy', '23110163', 'Kỹ sư Giao diện & Truyền thông'),
}
FOLDER = {'duc': 'Duc_23110158', 'hoang': 'Hoang_23110339', 'duy': 'Duy_23110163'}
# (bước, người đẩy, nhánh, người duyệt, thông điệp commit, bằng chứng ghi vào PR, tệp)
STEPS = [
    (1, 'duc', 'main', None, 'chore: khởi tạo kho, quy ước nhóm và cam kết',
     'Đẩy thẳng lên main trước khi bật bảo vệ nhánh; chưa có mã để chạy.',
     ['README.md', 'AGENTS.md', 'LICENSE', '.gitignore', '.env.example', '.github/pull_request_template.md',
      '.github/ISSUE_TEMPLATE/cong_viec.md', 'docs/quan_ly_nhom/cam_ket_nhom.md', 'docs/quan_ly_nhom/ke_hoach.md',
      'docs/quan_ly_nhom/bien_ban_01.md', 'docs/quan_ly_nhom/danh_gia_cheo.md']),
    (2, 'duc', 'docs/yeu-cau', 'hoang', 'docs: SRS rút gọn, nguồn tham khảo, hồ sơ quản trị và ROI',
     'Tài liệu; chưa có mã để chạy.',
     ['docs/SRS.md', 'docs/nguon_tham_khao.md', 'docs/ho_so_quan_tri.md', 'docs/roi.md']),
    (3, 'duc', 'test/dac-ta', 'hoang', 'test: đặc tả bảng ví dụ và test chấp nhận trước khi viết mã',
     'Test viết trước mã (TDD): chạy python -m pytest -q lúc này phải lỗi vì chưa có app/.',
     ['spec.md', 'pytest.ini', 'tests/__init__.py', 'tests/conftest.py', 'tests/test_docx.py',
      'tests/test_draft_templates.py', 'tests/test_workflow.py', 'tests/test_safety.py', 'tests/test_robustness.py',
      'tests/test_confidential.py', 'tests/test_incoming.py', 'tests/test_llm.py']),
    (4, 'hoang', 'feat/csdl-quy-trinh', 'duc', 'feat: CSDL SQLite, mô hình dữ liệu và quy trình trình duyệt',
     'Chưa chạy đủ test vì chưa có app/main.py (bước 7).',
     ['requirements.txt', 'requirements-lock.txt', 'run.py', 'app/__init__.py', 'app/db.py', 'app/models.py',
      'app/workflow.py']),
    (5, 'hoang', 'feat/kiem-tra-the-thuc', 'duc',
     'feat: kiểm tra thể thức DOCX, chặn văn bản mật và 40 văn bản mẫu seed=3051',
     'python -m scripts.seed tái tạo đúng 40 tệp trong data/samples.',
     ['app/policy.py', 'app/docx_tools.py', 'scripts/__init__.py', 'scripts/seed.py', 'scripts/fetch_appendix.py',
      'data/manifest.json', 'data/samples/*.docx', 'data/sources/README.md', 'data/sources/nd30-2020-phu-luc-i.pdf']),
    (6, 'hoang', 'feat/llm-rag-agent', 'duy', 'feat: Ollama cục bộ, RAG có trích dẫn và agent có cổng xác nhận',
     'Chưa chạy đủ test vì chưa có app/main.py (bước 7).',
     ['app/llm.py', 'app/rag.py', 'app/agent.py', 'data/knowledge.json', 'data/rag_config.json',
      'data/gold_questions.json', 'data/development_questions.json', 'data/out_of_scope.json',
      'data/agent_tasks.json', 'scripts/probe_ollama.py']),
    (7, 'hoang', 'feat/api-nhac-viec', 'duy', 'feat: API FastAPI và tác vụ nhắc việc theo lịch',
     'python -m pytest -q: 75 passed (test giao diện chưa có).',
     ['app/main.py', 'scripts/reminders.py']),
    (8, 'duc', 'test/kiem-chung-so-do', 'hoang', 'test: kiểm chứng ngưỡng số đo và đóng gói bản phát hành',
     'Script dùng ở bước CI (9) và khi nộp bài.',
     ['scripts/verify_metrics.py', 'scripts/package_release.py']),
    (9, 'hoang', 'ci/kiem-thu-danh-gia', 'duc', 'ci: chạy test, đánh giá và kiểm số đo ở mỗi PR',
     'CI lần đầu phải xanh: seed → pytest → evaluate → verify_metrics.',
     ['.github/workflows/test.yml', 'scripts/evaluate.py', 'scripts/sql_handcheck.py', 'Dockerfile',
      'docker-compose.yml', '.dockerignore', 'evidence/evaluation.json', 'evidence/docx_details.json',
      'evidence/rag_details.json', 'evidence/agent_details.json', 'evidence/concurrency.json',
      'evidence/threshold_calibration.json', 'evidence/sql_handcheck.json', 'evidence/ollama_probe.json',
      'evidence/chart_docx_errors.svg']),
    (10, 'hoang', 'docs/kien-truc-danh-gia', 'duy',
     'docs: kiến trúc, đánh giá, hợp đồng chỉ số, data card và hướng dẫn triển khai', 'Tài liệu; CI xanh.',
     ['docs/kien_truc.md', 'docs/danh_gia.md', 'docs/chi_so.md', 'docs/data_card.md', 'docs/huong_dan_trien_khai.md']),
    (11, 'duy', 'test/giao-dien', 'duc', 'test: kiểm thử giao diện trên Chrome trước khi làm giao diện',
     'Trên máy có Playwright: test giao diện lỗi vì chưa có web/; CI không cài Playwright nên bỏ qua, vẫn xanh.',
     ['requirements-dev.txt', 'tests/test_ui_navigation.py', 'tests/test_ui_layout.py', 'scripts/browser_demo.py']),
    (12, 'duy', 'feat/giao-dien-web', 'hoang', 'feat: giao diện web 7 màn hình, bản xem trước theo bố cục DOCX',
     'Trên máy có Playwright: python -m pytest -q → 82 passed.',
     ['web/index.html', 'web/style.css', 'web/app.js']),
    (13, 'duy', 'docs/huong-dan-su-dung', 'duc', 'docs: hướng dẫn sử dụng kèm ảnh chụp giao diện',
     'Ảnh chụp bằng python -m scripts.browser_demo.',
     ['docs/huong_dan_su_dung.md', 'evidence/ui-*.png', 'evidence/browser_check.json']),
    (14, 'duy', 'media/video-demo', 'hoang', 'media: video demo dự phòng có phụ đề và kịch bản',
     'Quay bằng python -m scripts.browser_demo --record.',
     ['media/demo-ck11.webm', 'media/demo-ck11.srt', 'media/kich_ban_demo.md', 'evidence/video_check.json']),
    (15, 'duy', 'media/slide-bao-ve', 'duc', 'media: slide bảo vệ và sổ tài sản truyền thông',
     'Dựng bằng node scripts/make_slides.mjs.',
     ['scripts/make_slides.mjs', 'media/bao_ve_CK11.pptx', 'media/so_tai_san.md']),
    (16, 'duc', 'docs/ho-so-nop-bai', 'duy',
     'docs: khai báo AI, ma trận yêu cầu, báo cáo, bằng chứng kiểm thử và CHANGELOG',
     'python -m scripts.make_report dựng media/bao_cao_CK11.docx; python -m scripts.chia_viec kiem-tra.',
     ['docs/khai_bao_ai.md', 'docs/ma_tran_yeu_cau.md', 'docs/cau_hoi_bao_ve.md', 'docs/github_va_nop_bai.md',
      'docs/bao_cao_du_an.md', 'scripts/make_report.py', 'media/bao_cao_CK11.docx', 'CHANGELOG.md',
      'evidence/pytest.txt', 'evidence/tdd.md', 'docs/quan_ly_nhom/phan_cong_tep.md', 'scripts/chia_viec.py']),
    (17, 'duc', 'docs/bien-ban-nhat-ky', 'hoang', 'docs: biên bản họp 02–04 và nhật ký đóng góp 3 tuần',
     'Tài liệu nhóm; CI xanh.',
     ['docs/quan_ly_nhom/bien_ban_02.md', 'docs/quan_ly_nhom/bien_ban_03.md', 'docs/quan_ly_nhom/bien_ban_04.md',
      'docs/quan_ly_nhom/nhat_ky_tuan_1.md', 'docs/quan_ly_nhom/nhat_ky_tuan_2.md',
      'docs/quan_ly_nhom/nhat_ky_tuan_3.md']),
]
SKIP_DIRS = {'.git', '.venv', 'runtime', 'tmp', 'dist', 'node_modules', '__pycache__', '.pytest_cache', '.claude'}


def source_files(root=ROOT):
    """Tệp của bản gốc: theo git nếu có, nếu không thì duyệt thư mục (bản giải nén)."""
    if (root / '.git').exists():
        out = subprocess.run(['git', '-C', str(root), 'ls-files'], capture_output=True, text=True, check=True)
        return sorted(line for line in out.stdout.splitlines() if line)
    return sorted(p.relative_to(root).as_posix() for p in root.rglob('*')
                  if p.is_file() and not SKIP_DIRS & set(p.relative_to(root).parts[:-1])
                  and p.suffix not in ('.pyc',) and '.sqlite3' not in p.name)


def assign(files):
    """Trả về {tệp: bước}; báo lỗi nếu tệp không thuộc bước nào, thuộc hai bước, hoặc mẫu không khớp tệp nào."""
    owner, problems = {}, []
    for number, _, _, _, _, _, patterns in STEPS:
        for pattern in patterns:
            matched = [f for f in files if fnmatch.fnmatchcase(f, pattern)]
            if not matched:
                problems.append(f'bước {number}: mẫu "{pattern}" không khớp tệp nào')
            for f in matched:
                if f in owner:
                    problems.append(f'{f}: thuộc cả bước {owner[f]} và bước {number}')
                owner[f] = number
    problems += [f'{f}: chưa được giao cho bước nào' for f in files if f not in owner]
    return owner, problems


def step(number):
    return next(s for s in STEPS if s[0] == number)


def commit_message(number):
    _, who, _, _, title, _, _ = step(number)
    name = MEMBERS[who][0]
    return (f'{title}\n\nBước {number}/{len(STEPS)} trong docs/quan_ly_nhom/phan_cong_tep.md.\n\n'
            f'AI-assisted: tạo với trợ lý AI (khai báo trong docs/khai_bao_ai.md); {name} rà soát, '
            f'chạy kiểm thử và chịu trách nhiệm phần này.\n')


def pr_body(number, files):
    _, who, branch, reviewer, title, evidence, _ = step(number)
    name = MEMBERS[who][0]
    listed = '\n'.join(f'- `{f}`' for f in files[:25]) + (f'\n- … và {len(files) - 25} tệp cùng loại' if len(files) > 25 else '')
    return (f'## Việc\n{title} (bước {number}/{len(STEPS)}).\n\n{listed}\n\n'
            f'## Vì sao\nPhần việc của {name} theo phân vai trong README và cam kết nhóm.\n\n'
            f'## Bằng chứng\n{evidence}\n\n'
            f'## Phần AI làm\nAI-assisted: nội dung tạo với trợ lý AI và đã khai báo trong `docs/khai_bao_ai.md`. '
            f'{name} đã đọc, chạy lại và giải thích được phần này.\n\n'
            f'## Cần soi kỹ\nNgười duyệt: {MEMBERS[reviewer][0] if reviewer else "—"}. '
            f'Đưa mã có sẵn lên kho nên PR có thể dài hơn 200 dòng; mỗi PR chỉ một phần việc; không bỏ qua CI.\n')


def table():
    owner, _ = assign(source_files())
    rows = ['| Bước | Người đẩy | Nhánh | Người duyệt | Commit | Số tệp |', '|---|---|---|---|---|---|']
    for number, who, branch, reviewer, title, _, _ in STEPS:
        count = sum(1 for f, n in owner.items() if n == number)
        rows.append(f'| {number} | {MEMBERS[who][0]} | `{branch}` | {MEMBERS[reviewer][0] if reviewer else "— (trước khi bật bảo vệ nhánh)"} '
                    f'| `{title}` | {count} |')
    return '\n'.join(rows)


def guide(who, owner):
    name, mssv, role = MEMBERS[who]
    lines = [f'# Hướng dẫn đẩy mã — {name} ({mssv})', '', f'Vai trò: {role}.', '',
             'Làm đúng thứ tự số bước của cả nhóm (xem `docs/quan_ly_nhom/phan_cong_tep.md`). '
             'Chỉ bắt đầu bước của mình khi bước trước đó đã được merge vào `main`.', '',
             'Một lần trên máy: `git clone <URL kho>`, rồi trong thư mục kho chạy',
             '`git config user.name "<tên tài khoản GitHub của bạn>"` và `git config user.email "<email GitHub của bạn>"`.', '']
    for number, w, branch, reviewer, title, evidence, _ in STEPS:
        if w != who:
            continue
        folder = f'buoc_{number:02d}'
        files = sorted(f for f, n in owner.items() if n == number)
        lines += [f'## Bước {number}: {title}', '', f'- Số tệp: {len(files)} (trong thư mục `{folder}`).',
                  f'- Người duyệt: {MEMBERS[reviewer][0] if reviewer else "không cần (đẩy thẳng lên main trước khi bật bảo vệ nhánh)"}.',
                  f'- Bằng chứng ghi vào PR: {evidence}', '', '```powershell']
        if branch == 'main':  # kho GitHub còn trống: chưa có gì để pull
            lines.append('git checkout -b main')
        else:
            lines += ['git checkout main', 'git pull', f'git checkout -b {branch}']
        lines += [f'Copy-Item -Path "<thư mục giải nén>\\{FOLDER[who]}\\{folder}\\*" -Destination . -Recurse -Force',
                  'git add -A', 'git status',
                  f'git commit -F "<thư mục giải nén>\\{FOLDER[who]}\\{folder}_COMMIT.txt"',
                  f'git push -u origin {branch}', '```', '']
        if branch != 'main':
            lines += [f'Trên GitHub: mở Pull Request từ `{branch}` vào `main`, dán nội dung `{folder}_PR.md`, '
                      f'chọn người duyệt; chờ CI xanh (từ bước 9) và được duyệt rồi bấm Merge.', '']
        lines += ['`git status` chỉ được hiện đúng các tệp của bước này. Nếu thấy tệp lạ, dừng lại và hỏi trưởng nhóm.', '']
    return '\n'.join(lines)


def export(dest):
    files = source_files()
    owner, problems = assign(files)
    if problems:
        sys.exit('Kế hoạch chưa đúng:\n' + '\n'.join(problems))
    dest = Path(dest).resolve()
    if dest.exists():
        shutil.rmtree(dest)
    for who, folder in FOLDER.items():
        base = dest / folder
        for number, w, *_ in STEPS:
            if w != who:
                continue
            chosen = sorted(f for f, n in owner.items() if n == number)
            for f in chosen:
                target = base / f'buoc_{number:02d}' / f
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / f, target)
            (base / f'buoc_{number:02d}_COMMIT.txt').write_text(commit_message(number), encoding='utf-8')
            (base / f'buoc_{number:02d}_PR.md').write_text(pr_body(number, chosen), encoding='utf-8')
        (base / 'HUONG_DAN.md').write_text(guide(who, owner), encoding='utf-8')
        archive = dest / f'{folder}.zip'
        with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
            for p in sorted(base.rglob('*')):
                if p.is_file():
                    z.write(p, (Path(folder) / p.relative_to(base)).as_posix())
        print(f'{archive.name}: {sum(1 for f, n in owner.items() if step(n)[1] == who)} tệp')


def digest(path):
    data = path.read_bytes()
    if b'\0' not in data[:8000]:
        data = data.replace(b'\r\n', b'\n')  # Git trên Windows có thể đổi LF thành CRLF khi checkout
    return hashlib.sha256(data).hexdigest()


def compare(clone, up_to):
    files = source_files()
    owner, problems = assign(files)
    if problems:
        sys.exit('Kế hoạch chưa đúng:\n' + '\n'.join(problems))
    clone = Path(clone).resolve()
    expected = [f for f in files if owner[f] <= up_to]
    missing = [f for f in expected if not (clone / f).is_file()]
    changed = [f for f in expected if (clone / f).is_file() and digest(clone / f) != digest(ROOT / f)]
    extra = [f for f in source_files(clone) if f not in owner or owner[f] > up_to]
    for label, items in [('Thiếu', missing), ('Khác bản gốc', changed), ('Thừa so với các bước đã làm', extra)]:
        for f in items:
            print(f'{label}: {f}')
    print(f'Đến bước {up_to}: {len(expected)} tệp cần có, thiếu {len(missing)}, khác {len(changed)}, thừa {len(extra)}.')
    return not (missing or changed or extra)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('kiem-tra')
    sub.add_parser('ke-hoach')
    x = sub.add_parser('xuat'); x.add_argument('--ra', default=str(ROOT / 'dist' / 'chia_viec'))
    c = sub.add_parser('doi-chieu'); c.add_argument('--dich', required=True); c.add_argument('--den-buoc', type=int, default=len(STEPS))
    args = ap.parse_args()
    if args.cmd == 'kiem-tra':
        files = source_files()
        _, problems = assign(files)
        print('\n'.join(problems) or f'Đủ {len(files)} tệp, mỗi tệp thuộc đúng 1 trong {len(STEPS)} bước.')
        sys.exit(1 if problems else 0)
    if args.cmd == 'ke-hoach':
        print(table())
    if args.cmd == 'xuat':
        export(args.ra)
    if args.cmd == 'doi-chieu':
        sys.exit(0 if compare(args.dich, args.den_buoc) else 1)


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    main()
