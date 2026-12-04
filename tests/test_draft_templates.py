from io import BytesIO

import pytest
from docx import Document
from docx.oxml.ns import qn

from app.docx_tools import build_docx, inspect_docx


@pytest.mark.parametrize(('kind', 'heading'), [
    ('decision', 'QUYẾT ĐỊNH:'),
    ('notice', 'THÔNG BÁO'),
    ('proposal', 'Nội dung đề nghị'),
    ('plan', 'Nội dung thực hiện'),
])
def test_template_keeps_authored_content_and_uses_the_selected_structure(payload, kind, heading):
    body = 'Tổ chức buổi tập huấn.\nGiữ nguyên số lượng 17 người.'
    document = Document(BytesIO(build_docx({**payload, 'body': body, 'kind': kind})))
    lines = [paragraph.text for paragraph in document.paragraphs]
    assert heading in lines
    assert all(any(line in paragraph for paragraph in lines) for line in body.splitlines())
    if kind == 'decision':
        assert any(line.startswith('Điều 1.') for line in lines)


def test_decision_respects_existing_articles(payload):
    lines = ['Điều 1. Thành lập tổ công tác.', 'Điều 2. Tổ công tác lập báo cáo.']
    document = Document(BytesIO(build_docx({**payload, 'kind': 'decision', 'body': '\n'.join(lines)})))
    paragraphs = [p.text for p in document.paragraphs]
    assert all(paragraphs.count(line) == 1 for line in lines)
    assert len([line for line in paragraphs if line.startswith('Điều 1.')]) == 1


def test_decision_keeps_legal_grounds_above_the_decision_line(payload):
    grounds = ['Căn cứ Quy chế tổ chức và hoạt động của Trường;', 'Theo đề nghị của Chánh Văn phòng.']
    body = '\n'.join([*grounds, 'Thành lập tổ công tác.'])
    paragraphs = [p.text for p in Document(BytesIO(build_docx({**payload, 'kind': 'decision', 'body': body}))).paragraphs]
    decide = paragraphs.index('QUYẾT ĐỊNH:')
    assert all(paragraphs.index(line) < decide for line in grounds)
    assert paragraphs[decide + 1] == 'Điều 1. Thành lập tổ công tác.'


def test_missing_section_properties_are_reported_without_server_error(payload):
    document = Document(BytesIO(build_docx(payload)))
    section = document.sections[0]._sectPr
    section.remove(section.find(qn('w:pgSz')))
    del section.find(qn('w:pgMar')).attrib[qn('w:left')]
    stream = BytesIO()
    document.save(stream)
    result = inspect_docx(stream.getvalue())
    assert not result['passed']
    assert {'PAGE_SIZE', 'MARGIN_LEFT'} <= {issue['code'] for issue in result['issues']}
    assert all(issue['location'] == 'Section 1' and issue['reference'] for issue in result['issues'])
