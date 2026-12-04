"""Declared subset of ND30: page, margins, inherited font, mandatory components.

Locations are OOXML paragraph/table paths, not guessed page numbers.
"""
import re
import zipfile
from datetime import datetime
from io import BytesIO
from docx import Document
from docx.shared import Mm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from .policy import MESSAGE, confidential_mark

SOURCE='https://datafiles.chinhphu.vn/cpp/files/vbpq/2020/03/30.signed.pdf'
KINDS={'decision':('QUYẾT ĐỊNH','QĐ'),'notice':('THÔNG BÁO','TB'),
       'proposal':('TỜ TRÌNH','TTr'),'plan':('KẾ HOẠCH','KH')}
LABEL='DỰ THẢO DO AI HỖ TRỢ — CHƯA KÝ, CHƯA PHÁT HÀNH'
ARTICLE=re.compile(r'Điều\s+\d+\s*\.')
PREAMBLE=('Căn cứ','Theo đề nghị','Xét đề nghị')
SECTION_HEADING={'proposal':'Nội dung đề nghị','plan':'Nội dung thực hiện'}

class ConfidentialDocument(ValueError):
    """Raised before any checking: the system does not process classified documents."""

def all_paragraph_texts(d):
    """Every w:p in the body (tables and textboxes included), headers and footers."""
    roots=[d.element.body]+[part.element for part in d.part.package.iter_parts()
                            if re.search(r'/word/(header|footer)\d*\.xml$',str(part.partname))]
    for root in roots:
        for para in root.iter(qn('w:p')): yield ''.join(t.text or '' for t in para.iter(qn('w:t')))

def property_texts(d):
    """File properties where a classification may be recorded; keywords split on ; and ,."""
    p=d.core_properties
    yield from (p.title or '',p.subject or '',p.category or '',p.content_status or '')
    yield from re.split(r'[;,]',p.keywords or '')

def outline(kind,body):
    """Return [(text, role)] for the body. Adds structure only; the author's lines are kept verbatim.

    Decision: leading 'Căn cứ…/Theo đề nghị…' lines stay above 'QUYẾT ĐỊNH:'; the rest become
    'Điều 1.', 'Điều 2.' … unless the author already numbered articles.
    """
    lines=[x.strip() for x in body.splitlines() if x.strip()]
    if kind=='decision':
        n=0
        while n<len(lines) and lines[n].startswith(PREAMBLE): n+=1
        rest=lines[n:]
        if not any(ARTICLE.match(x) for x in rest): rest=[f'Điều {i}. {x}' for i,x in enumerate(rest,1)]
        return [(x,'body') for x in lines[:n]]+[('QUYẾT ĐỊNH:','decide')]+[(x,'body') for x in rest]
    heading=SECTION_HEADING.get(kind)
    return ([(heading,'heading')] if heading else [])+[(x,'body') for x in lines]

def build_docx(p):
    d=Document(); s=d.sections[0]
    s.page_width=Mm(210); s.page_height=Mm(297)
    s.top_margin=Mm(20); s.bottom_margin=Mm(20); s.left_margin=Mm(30); s.right_margin=Mm(15)
    n=d.styles['Normal']; n.font.name='Times New Roman'; n.font.size=Pt(13)
    n.paragraph_format.space_after=Pt(6); n.paragraph_format.line_spacing=1.15
    n._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
    table=d.add_table(rows=1,cols=2); table.autofit=False
    table.columns[0].width=Mm(65); table.columns[1].width=Mm(100)
    for col,text in enumerate([p['agency'].upper(),'CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM\nĐộc lập - Tự do - Hạnh phúc']):
        table.cell(0,col).width=Mm(65 if col==0 else 100)
        para=table.cell(0,col).paragraphs[0]; para.alignment=WD_ALIGN_PARAGRAPH.CENTER
        r=para.add_run(text); r.bold=True; r.font.size=Pt(12 if col==1 else 13)
    a=d.add_paragraph('Số: …/'+KINDS[p['kind']][1]+'-ĐHMP')
    date=datetime.strptime(str(p['date']),'%Y-%m-%d')
    month=f'{date.month:02d}' if date.month<3 else str(date.month)
    a=d.add_paragraph(f"{p['location']}, ngày {date.day:02d} tháng {month} năm {date.year}")
    a.alignment=WD_ALIGN_PARAGRAPH.RIGHT; a.runs[0].italic=True
    a=d.add_paragraph(KINDS[p['kind']][0]); a.alignment=WD_ALIGN_PARAGRAPH.CENTER
    a.runs[0].bold=True; a.runs[0].font.size=Pt(14)
    a=d.add_paragraph(p['title']); a.alignment=WD_ALIGN_PARAGRAPH.CENTER; a.runs[0].bold=True
    if p['kind']=='proposal': d.add_paragraph('Kính gửi: '+p['recipient'])
    for text,role in outline(p['kind'],p['body']):
        a=d.add_paragraph()
        if role=='decide':
            a.alignment=WD_ALIGN_PARAGRAPH.CENTER; a.add_run(text).bold=True; continue
        a.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY; a.paragraph_format.first_line_indent=Mm(10)
        head=ARTICLE.match(text)
        if role=='heading' or head: a.add_run(text if role=='heading' else head.group()).bold=True
        if role!='heading': a.add_run(text[head.end():] if head else text)
    a=d.add_paragraph('Nơi nhận:'); a.runs[0].bold=True; a.runs[0].italic=True
    d.add_paragraph('- '+p['recipient']+';\n- Lưu: VT.')
    a=d.add_paragraph(p['signer'].upper()); a.alignment=WD_ALIGN_PARAGRAPH.RIGHT; a.runs[0].bold=True
    a=d.add_paragraph('(Người có thẩm quyền ký sau khi duyệt)'); a.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    s.different_first_page_header_footer=True
    for footer in [s.footer,s.first_page_footer]:
        a=footer.paragraphs[0]; a.alignment=WD_ALIGN_PARAGRAPH.CENTER
        a.add_run(LABEL).font.size=Pt(9)
    a=s.header.paragraphs[0]; a.alignment=WD_ALIGN_PARAGRAPH.CENTER
    field=OxmlElement('w:fldSimple'); field.set(qn('w:instr'),'PAGE'); a._p.append(field)
    d.core_properties.author='CK11 — Dữ liệu mô phỏng'
    d.core_properties.created=datetime(2026,11,27)
    d.core_properties.modified=datetime(2026,11,27)
    b=BytesIO(); d.save(b); return b.getvalue()

def paragraphs(container,prefix='Nội dung'):
    for i,p in enumerate(container.paragraphs,1): yield f'{prefix} / đoạn {i}',p
    for ti,t in enumerate(container.tables,1):
        seen=set()
        for ri,row in enumerate(t.rows,1):
            for ci,cell in enumerate(row.cells,1):
                if cell._tc in seen: continue
                seen.add(cell._tc)
                yield from paragraphs(cell,f'{prefix} / bảng {ti}, hàng {ri}, ô {ci}')

def effective_font(run,paragraph):
    if run.font.name: return run.font.name
    for start in [run.style,paragraph.style]:
        style=start; seen=set()
        while style is not None and style.style_id not in seen:
            seen.add(style.style_id)
            if style.font.name: return style.font.name
            style=style.base_style
    return None

def inspect_docx(raw):
    if len(raw)>5*1024*1024: raise ValueError('Tệp vượt 5 MiB')
    try:
        with zipfile.ZipFile(BytesIO(raw)) as z:
            if len(z.infolist())>2000 or sum(i.file_size for i in z.infolist())>25*1024*1024:
                raise ValueError('DOCX giải nén vượt giới hạn')
            if 'word/document.xml' not in z.namelist(): raise ValueError('Không phải DOCX')
            if any('vbaProject' in x for x in z.namelist()): raise ValueError('Không nhận macro')
        d=Document(BytesIO(raw))
    except Exception as exc:
        raise ValueError('DOCX không hợp lệ hoặc vượt giới hạn an toàn') from exc
    if confidential_mark(all_paragraph_texts(d)) or confidential_mark(property_texts(d)): raise ConfidentialDocument(MESSAGE)
    issues=[]
    def add(code,location,message,reference):
        issues.append(dict(code=code,location=location,message=message,reference=reference,source_url=SOURCE,severity='error'))
    for i,s in enumerate(d.sections,1):
        loc=f'Section {i}'
        # A missing w:pgSz / w:pgMar attribute leaves the value to the viewing application: report it, never guess.
        if s.page_width is None or s.page_height is None:
            add('PAGE_SIZE',loc,'Section không khai báo khổ giấy; yêu cầu A4 (210 × 297 mm).','Phụ lục I, Phần I, I.1')
        elif sorted([round(s.page_width.mm,1),round(s.page_height.mm,1)])!=[210.0,297.0]:
            add('PAGE_SIZE',loc,'Khổ giấy phải là A4 (210 × 297 mm).','Phụ lục I, Phần I, I.1')
        for side,lo,hi,label in [('top',20,25,'trên'),('bottom',20,25,'dưới'),('left',30,35,'trái'),('right',15,20,'phải')]:
            margin=getattr(s,side+'_margin')
            value=None if margin is None else round(margin.mm,1)
            if value is None: add('MARGIN_'+side.upper(),loc,f'Lề {label}: không khai báo; yêu cầu {lo}–{hi} mm.','Phụ lục I, Phần I, I.3')
            elif not lo<=value<=hi: add('MARGIN_'+side.upper(),loc,f'Lề {label}: {value} mm; yêu cầu {lo}–{hi} mm.','Phụ lục I, Phần I, I.3')
    ps=list(paragraphs(d))
    for i,s in enumerate(d.sections,1):
        for label,part in [('đầu trang',s.header),('chân trang',s.footer),('đầu trang đầu',s.first_page_header),('chân trang đầu',s.first_page_footer)]:
            ps+=list(paragraphs(part,f'Section {i} / {label}'))
    for loc,p in ps:
        names={effective_font(r,p) for r in p.runs if r.text.strip()}
        wrong=sorted(x for x in names if x and x.lower()!='times new roman')
        if wrong: add('FONT',loc,'Phông khác Times New Roman: '+', '.join(wrong),'Phụ lục I, Phần I, I.4')
    text='\n'.join(p.text for _,p in ps)
    required=[('NATIONAL','CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM','quốc hiệu','II.1'),
      ('MOTTO','Độc lập - Tự do - Hạnh phúc','tiêu ngữ','II.1'),
      ('NUMBER','Số:','số, ký hiệu','II.3'),('RECIPIENT','Nơi nhận:','nơi nhận','II.9')]
    normalized=' '.join(text.split()).replace('–','-').replace('HOÀ','HÒA')
    for code,needle,label,ref in required:
        if needle not in normalized: add(code,'Toàn văn (thành phần bị thiếu)',f'Không tìm thấy {label}.','Phụ lục I, Phần I, '+ref)
    if not re.search(r'ngày\s+\d{1,2}\s+tháng\s+\d{1,2}\s+năm\s+\d{4}',text):
        add('DATE','Toàn văn','Chưa tìm thấy ngày tháng năm theo thể thức.','Phụ lục I, Phần I, II.4')
    if not any(name in text for name,_ in KINDS.values()):
        add('TYPE','Toàn văn','Chưa tìm thấy tên loại trong 4 mẫu được hỗ trợ.','Phụ lục I, Phần I, II.5')
    return {'issues':issues,'issue_count':len(issues),'passed':not issues,
      'scope':'Kiểm tra tự động 12 mã lỗi: khổ giấy, 4 lề, phông, quốc hiệu, tiêu ngữ, số, ngày, tên loại, nơi nhận.',
      'manual_checks':['Cỡ/kiểu chữ từng thành phần; màu chữ; giãn dòng; vị trí, đường kẻ; trích yếu; thẩm quyền ký; nội dung và hiệu lực pháp lý.',
                       'Không xác nhận tuân thủ toàn bộ Nghị định 30. Textbox, hình ảnh chữ và văn bản scan cần kiểm tra trực quan.'],
      'preview':text[:12000]}
