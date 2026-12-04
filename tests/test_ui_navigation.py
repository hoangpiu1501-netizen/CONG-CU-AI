"""UI: a view whose data arrives late must not overwrite the view the user moved to (spec row 42).

Runs the real page in Chrome through Playwright. Skipped when Playwright or Chrome is missing:
CI installs requirements-lock.txt only; install requirements-dev.txt to run it.
"""
import socket
import threading
import time
from datetime import datetime, timezone

import pytest

sync_api = pytest.importorskip('playwright.sync_api')
import uvicorn  # noqa: E402

from app.main import create_app  # noqa: E402


@pytest.fixture
def server(tmp_path, monkeypatch):
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        port = s.getsockname()[1]
    base = f'http://127.0.0.1:{port}'
    monkeypatch.setenv('ALLOWED_ORIGINS', base)
    srv = uvicorn.Server(uvicorn.Config(create_app(tmp_path / 'ui.sqlite3'), host='127.0.0.1', port=port,
                                        log_level='warning'))
    thread = threading.Thread(target=srv.run, daemon=True)
    thread.start()
    deadline = time.monotonic() + 10
    while not srv.started and time.monotonic() < deadline:
        time.sleep(0.05)
    yield base
    srv.should_exit = True
    thread.join(10)


@pytest.fixture
def browser(server):
    with sync_api.sync_playwright() as pw:
        try:
            chrome = pw.chromium.launch(channel='chrome', headless=True)
        except sync_api.Error as exc:
            pytest.skip(f'Chrome không khả dụng: {exc.message.splitlines()[0]}')
        yield chrome
        chrome.close()


def open_app(p, server, role='editor'):
    errors = []
    p.set_default_timeout(10000)
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.goto(server)
    p.select_option('#login-role', role)
    p.click('#login-btn')
    p.wait_for_selector('text=Chào bạn, bắt đầu một ngày hiệu quả.')
    return errors


@pytest.fixture
def page(server, browser):
    p = browser.new_page()
    errors = open_app(p, server)
    yield p
    assert errors == []


def test_late_view_does_not_overwrite_current_view(page):
    held = []

    def hold(route):
        held.append(route)

    page.route('**/api/audit', hold)
    page.click('nav button[data-go="audit"]')
    deadline = time.monotonic() + 5
    while not held and time.monotonic() < deadline:
        page.wait_for_timeout(50)
    assert held, 'màn hình Nhật ký phải đang chờ dữ liệu'
    page.click('nav button[data-go="draft"]')
    page.wait_for_selector('#draft-form')
    for route in held:
        route.continue_()
    page.unroute('**/api/audit', hold)
    page.wait_for_load_state('networkidle')
    page.wait_for_timeout(300)
    assert page.locator('#draft-form').count() == 1
    assert page.text_content('#crumb') == 'Soạn dự thảo'
    assert page.locator('text=Nhật ký rõ ràng').count() == 0


def test_late_answer_after_leaving_view_shows_no_error(page):
    held = []

    def hold(route):
        held.append(route)

    page.route('**/api/rag/ask', hold)
    page.click('nav button[data-go="rag"]')
    page.fill('#question', 'Lề trái của văn bản là bao nhiêu?')
    page.evaluate("document.querySelector('#rag-form').requestSubmit()")
    deadline = time.monotonic() + 5
    while not held and time.monotonic() < deadline:
        page.wait_for_timeout(50)
    assert held, 'câu hỏi phải đang chờ trả lời'
    page.click('nav button[data-go="draft"]')
    page.wait_for_selector('#draft-form')
    for route in held:
        route.continue_()
    page.unroute('**/api/rag/ask', hold)
    page.wait_for_load_state('networkidle')
    page.wait_for_timeout(300)
    assert page.locator('#draft-form').count() == 1
    assert page.locator('#toast.error').count() == 0, page.text_content('#toast')


def test_incoming_form_uses_local_date_and_vietnamese_format(server, browser):
    context = browser.new_context(timezone_id='Asia/Ho_Chi_Minh')
    p = context.new_page()
    p.clock.set_fixed_time(datetime(2026, 12, 4, 23, 0, tzinfo=timezone.utc))  # 06:00 ngày 05/12 giờ Việt Nam
    errors = open_app(p, server, 'clerk')
    p.click('nav button[data-go="registry"]')
    p.wait_for_selector('#incoming-form')
    assert p.input_value('#in-issued_on') == '2026-12-05'
    assert p.input_value('#in-received_on') == '2026-12-05'
    for key, value in [('sender', 'Sở Nội vụ (mô phỏng)'), ('original_number', '125/SNV-VP'),
                       ('issued_on', '2026-11-20'), ('received_on', '2026-11-23'), ('subject', 'V/v thử ngày đến')]:
        p.fill(f'#in-{key}', value)
    p.click('#register-incoming')
    p.wait_for_selector('text=125/SNV-VP · Sở Nội vụ')
    assert 'ngày đến 23/11/2026' in p.text_content('#content')
    context.close()
    assert errors == []
