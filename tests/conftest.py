import os
os.environ['LLM_MODE'] = 'offline'
os.environ['DEMO_MODE'] = 'true'
import pytest
from fastapi.testclient import TestClient
from app.main import create_app

@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / 'test.sqlite3')) as c:
        yield c

@pytest.fixture
def payload():
    return dict(kind='notice', title='Tập huấn công tác văn thư', agency='TRƯỜNG ĐẠI HỌC MÔ PHỎNG',
                location='Hà Nội', date='2026-11-27', recipient='Các đơn vị',
                body='Tổ chức tập huấn vào ngày 02 tháng 12 năm 2026.', signer='HIỆU TRƯỞNG')

def login(client, role='editor'):
    assert client.post('/api/auth/demo', json={'role': role}).status_code == 200

def draft(client, payload):
    login(client)
    r = client.post('/api/documents', json=payload)
    assert r.status_code == 201
    return r.json()['id']

def approve(client, document_id):
    login(client, 'editor')
    assert client.post(f'/api/documents/{document_id}/transition', json={'action':'submit'}).status_code == 200
    login(client, 'reviewer')
    assert client.post(f'/api/documents/{document_id}/transition', json={'action':'review'}).status_code == 200
    login(client, 'leader')
    assert client.post(f'/api/documents/{document_id}/transition', json={'action':'approve'}).status_code == 200
