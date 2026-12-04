"""UI: a view whose data arrives late must not overwrite the view the user moved to (spec row 42).

Runs the real page in Chrome through Playwright. Skipped when Playwright or Chrome is missing:
CI installs requirements-lock.txt only; install requirements-dev.txt to run it.
"""
import socket
import threading
import time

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
def page(server):
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel='chrome', headless=True)
        except sync_api.Error as exc:
            pytest.skip(f'Chrome không khả dụng: {exc.message.splitlines()[0]}')
        p = browser.new_page()
        p.set_default_timeout(10000)
        errors = []
        p.on('pageerror', lambda e: errors.append(str(e)))
        p.goto(server)
        p.select_option('#login-role', 'editor')
        p.click('#login-btn')
        p.wait_for_selector('text=Chào bạn, bắt đầu một ngày hiệu quả.')
        yield p
        browser.close()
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
