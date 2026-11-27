from io import BytesIO
import pytest
from docx import Document
from docx.shared import Mm
from app.docx_tools import build_docx, inspect_docx

@pytest.mark.parametrize('left', [30,35])
def test_margin_boundaries_valid(payload,left):
    d=Document(BytesIO(build_docx(payload)))
    d.sections[0].left_margin=Mm(left)
    b=BytesIO(); d.save(b)
    assert 'MARGIN_LEFT' not in {x['code'] for x in inspect_docx(b.getvalue())['issues']}

@pytest.mark.parametrize('left', [29,36])
def test_margin_outside_boundaries(payload,left):
    d=Document(BytesIO(build_docx(payload))); d.sections[0].left_margin=Mm(left)
    b=BytesIO(); d.save(b)
    issues=inspect_docx(b.getvalue())['issues']
    assert any(x['code']=='MARGIN_LEFT' and x['location'] and x['reference'] for x in issues)

def test_font_from_style_is_checked(payload):
    d=Document(BytesIO(build_docx(payload)))
    d.styles['Normal'].font.name='Arial'
    b=BytesIO(); d.save(b)
    assert any(x['code']=='FONT' for x in inspect_docx(b.getvalue())['issues'])

@pytest.mark.parametrize('kind',['decision','notice','proposal','plan'])
def test_generated_template_passes_declared_rules(payload,kind):
    assert inspect_docx(build_docx({**payload,'kind':kind}))['issues'] == []
