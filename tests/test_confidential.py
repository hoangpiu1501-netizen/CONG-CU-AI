"""CK11 governance: classified documents must not enter the system (spec rows 33-35)."""
from io import BytesIO

import pytest
from docx import Document
from docx.oxml import parse_xml

from app.docx_tools import build_docx
from .conftest import login

TEXTBOX = ('<w:p xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
           'xmlns:v="urn:schemas-microsoft-com:vml"><w:r><w:pict><v:shape style="width:80pt;height:24pt">'
           '<v:textbox><w:txbxContent><w:p><w:r><w:t>{}</w:t></w:r></w:p></w:txbxContent></v:textbox>'
           '</v:shape></w:pict></w:r></w:p>')


def stamped(payload, where, mark):
    document = Document(BytesIO(build_docx(payload)))
    if where == 'body':
        document.paragraphs[0].insert_paragraph_before(mark)
    elif where == 'table':
        document.tables[0].cell(0, 0).add_paragraph(mark)
    elif where == 'header':
        document.sections[0].header.paragraphs[0].add_run(mark)
    else:
        document.element.body.insert(0, parse_xml(TEXTBOX.format(mark)))
    stream = BytesIO()
    document.save(stream)
    return stream.getvalue()


def upload(client, raw):
    return client.post('/api/check', files={'file': ('van-ban.docx', raw, 'application/octet-stream')})


@pytest.mark.parametrize(('where', 'mark'), [('body', 'MẬT'), ('table', 'TỐI MẬT'), ('header', 'TUYỆT MẬT'),
                                            ('textbox', 'Mật')])
def test_confidential_docx_rejected_and_logged(client, payload, where, mark):
    login(client)
    response = upload(client, stamped(payload, where, mark))
    assert response.status_code == 422
    assert 'văn bản mật' in response.json()['detail']
    assert any(row['action'] == 'docx.refused' for row in client.get('/api/audit').json())
    assert client.get('/api/stats').json()['checks']['n'] == 0


def test_confidential_draft_rejected_but_ordinary_wording_allowed(client, payload):
    login(client)
    stamped_body = {**payload, 'body': 'TỐI MẬT\nNội dung kế hoạch nhân sự.'}
    assert client.post('/api/documents', json=stamped_body).status_code == 422
    assert client.post('/api/drafts/generate', json=stamped_body).status_code == 422
    assert client.get('/api/documents').json() == []
    ordinary = {**payload, 'title': 'Tập huấn bảo vệ bí mật nhà nước', 'body': 'Không chia sẻ mật khẩu tài khoản.'}
    assert client.post('/api/documents', json=ordinary).status_code == 201


def test_agent_refuses_confidential_request(client, payload):
    login(client)
    response = client.post('/api/agent/propose', json={'request': 'Soạn dự thảo văn bản mật về nhân sự',
                                                       'draft': payload})
    assert response.status_code == 200
    assert response.json()['status'] == 'refused' and 'token' not in response.json()


@pytest.mark.parametrize('mark', ['Độ mật: Tối mật', 'ĐỘ MẬT: MẬT', 'Mức độ mật - Tuyệt mật'])
def test_classification_label_line_rejected(client, payload, mark):
    login(client)
    assert upload(client, stamped(payload, 'body', mark)).status_code == 422
    assert client.post('/api/documents', json={**payload, 'body': mark + '\nNội dung kế hoạch.'}).status_code == 422
    assert client.get('/api/documents').json() == []


@pytest.mark.parametrize(('field', 'value'), [('category', 'TỐI MẬT'), ('keywords', 'nhân sự; Mật')])
def test_classification_in_document_properties_rejected(client, payload, field, value):
    login(client)
    document = Document(BytesIO(build_docx(payload)))
    setattr(document.core_properties, field, value)
    stream = BytesIO()
    document.save(stream)
    assert upload(client, stream.getvalue()).status_code == 422
    assert any(row['action'] == 'docx.refused' for row in client.get('/api/audit').json())


def test_label_without_classified_level_is_allowed(client, payload):
    login(client)
    for line in ['Độ mật: Không', 'Mức độ mật của tài liệu do người có thẩm quyền xác định.']:
        assert upload(client, stamped(payload, 'body', line)).status_code == 200
        assert client.post('/api/documents', json={**payload, 'body': line}).status_code == 201
