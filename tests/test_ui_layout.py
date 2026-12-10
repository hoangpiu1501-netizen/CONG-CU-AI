"""UI layout: every view fits phone and desktop with readable text; nav keeps its names on a phone;
the draft preview follows the layout of the exported DOCX (spec rows 45-47).

Runs the real page in Chrome through Playwright; skipped when Playwright or Chrome is missing
(CI installs requirements-lock.txt only; install requirements-dev.txt to run it).
"""
import pytest

sync_api = pytest.importorskip('playwright.sync_api')

from tests.test_ui_navigation import browser, server  # noqa: E402,F401  (pytest fixtures)

LABELS = {'home': 'Tổng quan', 'draft': 'Soạn dự thảo', 'check': 'Kiểm tra thể thức', 'rag': 'Tra cứu căn cứ',
          'workflow': 'Trình duyệt', 'registry': 'Sổ văn bản', 'audit': 'Nhật ký & nhắc việc'}
MIN_TEXT_PX = 12
MEASURE = """() => {
  let min = Infinity, sample = '';
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const text = walk.currentNode.textContent.trim(), el = walk.currentNode.parentElement;
    if (!text || !el || !el.getClientRects().length) continue;
    const style = getComputedStyle(el);
    if (style.visibility === 'hidden') continue;
    const size = parseFloat(style.fontSize);
    if (size < min) { min = size; sample = text.slice(0, 40); }
  }
  return {overflow: document.documentElement.scrollWidth - window.innerWidth, min, sample};
}"""


def new_page(browser, width, height):
    context = browser.new_context(viewport={'width': width, 'height': height})
    p = context.new_page()
    p.set_default_timeout(10000)
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    return context, p, errors


def login(p, server, role='editor'):
    p.goto(server)
    p.select_option('#login-role', role)
    p.click('#login-btn')
    p.wait_for_selector('text=Chào bạn, bắt đầu một ngày hiệu quả.')


def go(p, view):
    p.click(f'nav button[data-go="{view}"]')
    p.wait_for_function('label => document.querySelector("#crumb").textContent === label', arg=LABELS[view])
    p.wait_for_load_state('networkidle')


@pytest.mark.parametrize('width,height', [(1440, 900), (390, 844)])
def test_every_view_fits_and_text_is_readable(server, browser, width, height):
    context, p, errors = new_page(browser, width, height)
    problems = []

    def measure(where):
        m = p.evaluate(MEASURE)
        if m['overflow'] > 0:
            problems.append(f'{where}: cuộn ngang {m["overflow"]}px')
        if m['min'] < MIN_TEXT_PX:
            problems.append(f'{where}: chữ {m["min"]}px ("{m["sample"]}")')

    p.goto(server)
    p.wait_for_selector('#login-btn')
    measure('đăng nhập')
    login(p, server)
    measure('tổng quan')
    go(p, 'draft')
    measure('soạn dự thảo')
    p.click('#save-draft')
    p.wait_for_selector('[data-doc]')
    measure('trình duyệt')
    p.locator('[data-doc]').first.click()
    p.wait_for_selector('dialog[open]')
    measure('hộp thoại văn bản')
    p.click('#close-modal')
    go(p, 'check')
    p.click('#check-sample')
    p.wait_for_selector('.issue')
    measure('kiểm tra thể thức')
    go(p, 'rag')
    p.fill('#question', 'Lề trái văn bản bao nhiêu mm?')
    p.click('#rag-form button[type=submit]')
    p.wait_for_selector('.source')
    measure('tra cứu căn cứ')
    for view in ['registry', 'audit', 'home']:
        go(p, view)
        measure(LABELS[view])
    context.close()
    assert errors == []
    assert problems == [], f'{width}x{height}: ' + '; '.join(problems)


def test_nav_buttons_keep_their_names_on_a_phone(server, browser):
    context, p, errors = new_page(browser, 390, 844)
    login(p, server)
    for view, label in LABELS.items():
        button = p.locator('nav').get_by_role('button', name=label, exact=True)
        assert button.count() == 1, f'nút điều hướng "{label}" mất tên trên điện thoại'
        assert button.is_visible()
        button.click()
        p.wait_for_function('label => document.querySelector("#crumb").textContent === label', arg=label)
    context.close()
    assert errors == []


def test_draft_preview_follows_the_layout_of_the_exported_docx(server, browser):
    context, p, errors = new_page(browser, 1440, 900)
    login(p, server)
    go(p, 'draft')
    p.select_option('#kind', 'decision')
    p.fill('#body', 'Căn cứ Quy chế công tác văn thư (mô phỏng);\nGiao Văn phòng tổ chức tập huấn.\nCác đơn vị cử người tham dự.')
    part = lambda name: p.locator(f'#preview [data-part="{name}"]')  # noqa: E731
    agency, nation = part('agency').bounding_box(), part('nation').bounding_box()
    assert abs(agency['y'] - nation['y']) < 4 and agency['x'] + agency['width'] <= nation['x'], \
        'tên cơ quan bên trái, quốc hiệu bên phải trên cùng một hàng'
    assert part('agency').inner_text() == 'TRƯỜNG ĐẠI HỌC MÔ PHỎNG'
    assert part('nation').inner_text().split('\n') == ['CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM', 'Độc lập - Tự do - Hạnh phúc']
    assert part('number').inner_text() == 'Số: …/QĐ-ĐHMP'
    assert part('date').inner_text() == 'Hà Nội, ngày 27 tháng 11 năm 2026'
    assert part('kind').inner_text() == 'QUYẾT ĐỊNH'
    assert part('title').inner_text() == 'Tổ chức tập huấn nghiệp vụ văn thư'
    body = [x.strip() for x in part('body').inner_text().split('\n') if x.strip()]
    assert body == ['Căn cứ Quy chế công tác văn thư (mô phỏng);', 'QUYẾT ĐỊNH:',
                    'Điều 1. Giao Văn phòng tổ chức tập huấn.', 'Điều 2. Các đơn vị cử người tham dự.']
    assert part('recipients').inner_text().split('\n') == ['Nơi nhận:', '- Các đơn vị trực thuộc;', '- Lưu: VT.']
    assert part('signer').inner_text().split('\n')[0] == 'HIỆU TRƯỞNG'
    assert 'DỰ THẢO DO AI HỖ TRỢ' in p.inner_text('.document-preview')
    p.select_option('#kind', 'proposal')
    assert part('number').inner_text() == 'Số: …/TTr-ĐHMP'
    assert part('greeting').inner_text() == 'Kính gửi: Các đơn vị trực thuộc'
    p.fill('#date', '2026-02-05')
    assert part('date').inner_text() == 'Hà Nội, ngày 05 tháng 02 năm 2026'
    context.close()
    assert errors == []
