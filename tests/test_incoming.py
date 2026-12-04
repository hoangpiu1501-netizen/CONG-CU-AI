"""F4: văn bản đến từ cơ quan khác vào sổ đến, số đến không trùng (spec rows 36-39)."""
from concurrent.futures import ThreadPoolExecutor

import pytest

from app.db import Database, insert_draft
from app.workflow import register, register_incoming
from .conftest import login, draft

CLERK = {'role': 'clerk', 'user_id': 'clerk'}


@pytest.fixture
def received():
    return dict(sender='Bộ Giáo dục và Đào tạo (mô phỏng)', original_number='125/BGDĐT-GDĐH',
                issued_on='2026-11-20', received_on='2026-11-23',
                subject='V/v hướng dẫn công tác văn thư năm 2027')


def test_external_incoming_gets_number_and_is_listed(client, received):
    login(client, 'clerk')
    response = client.post('/api/registry/incoming', json=received)
    assert response.status_code == 201
    assert response.json()['number'] == 1 and response.json()['sender'] == received['sender']
    rows = client.get('/api/registry').json()
    assert [(r['direction'], r['original_number'], r['title']) for r in rows] == [
        ('incoming', received['original_number'], received['subject'])]


def test_external_incoming_is_idempotent(client, received):
    login(client, 'clerk')
    first = client.post('/api/registry/incoming', json=received)
    again = client.post('/api/registry/incoming', json={**received, 'subject': 'Gửi lại lần hai'})
    assert (first.status_code, again.status_code) == (201, 200)
    assert again.json()['number'] == first.json()['number']
    assert len(client.get('/api/registry').json()) == 1


def test_incoming_number_shared_with_internal_incoming(client, payload, received):
    document_id = draft(client, payload)
    login(client, 'clerk')
    internal = client.post('/api/registry', json={'document_id': document_id, 'direction': 'incoming'}).json()
    external = client.post('/api/registry/incoming', json=received).json()
    assert (internal['number'], external['number']) == (1, 2)


def test_incoming_requires_clerk_and_valid_record(client, received):
    assert client.post('/api/registry/incoming', json=received).status_code == 401
    login(client, 'editor')
    assert client.post('/api/registry/incoming', json=received).status_code == 403
    login(client, 'clerk')
    for bad in [{'sender': '   '}, {'received_on': '2026-11-19'}, {'subject': 'Dòng một\nDòng hai'},
                {'subject': 'MẬT'}, {'original_number': ''}]:
        assert client.post('/api/registry/incoming', json={**received, **bad}).status_code == 422
    assert client.get('/api/registry').json() == []


def test_concurrent_incoming_numbers_unique_across_both_paths(tmp_path, payload, received):
    db = Database(tmp_path / 'incoming.sqlite3')
    with db.connect(write=True) as c:
        documents = [insert_draft(c, payload, 'editor') for _ in range(10)]
    jobs = [lambda i=i: register(db, i, 'incoming', CLERK)['number'] for i in documents]
    jobs += [lambda k=k: register_incoming(db, {**received, 'original_number': f'{k}/TB-MP'}, CLERK)[0]['number']
             for k in range(1, 31)]
    with ThreadPoolExecutor(max_workers=20) as pool:
        numbers = list(pool.map(lambda job: job(), jobs))
    assert sorted(numbers) == list(range(1, 41))
