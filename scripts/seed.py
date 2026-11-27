"""Generate 40 reproducible synthetic DOCX files; expected labels are mutation metadata."""
import json
import random
import hashlib
import zipfile
from io import BytesIO
from pathlib import Path
from docx import Document
from docx.shared import Mm
from app.docx_tools import build_docx, paragraphs

ROOT=Path(__file__).resolve().parents[1]
def dump(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def canonical_docx(raw):
    out=BytesIO()
    with zipfile.ZipFile(BytesIO(raw)) as src,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dst:
        for name in sorted(src.namelist()):
            info=zipfile.ZipInfo(name,(2026,11,27,0,0,0)); info.compress_type=zipfile.ZIP_DEFLATED
            dst.writestr(info,src.read(name))
    return out.getvalue()

def generate(seed=3051):
    rng=random.Random(seed); records=[]
    topics=['Tập huấn nghiệp vụ văn thư','Tổ chức tuần lễ đọc sách','Triển khai khảo sát học phần',
            'Bảo trì phòng máy thực hành','Tổ chức sinh hoạt chuyên môn','Rà soát hồ sơ lưu trữ',
            'Tập huấn an toàn thông tin','Kế hoạch thực tập mô phỏng']
    kinds=['decision','notice','proposal','plan']
    errors=['MARGIN_LEFT','FONT','RECIPIENT','NATIONAL','DATE']
    folder=ROOT/'data/samples'; folder.mkdir(parents=True,exist_ok=True)
    for i in range(40):
        p=dict(kind=kinds[i%4],title=topics[rng.randrange(len(topics))]+f' — đợt {i+1}',
          agency='TRƯỜNG ĐẠI HỌC MÔ PHỎNG',location='Hà Nội',date=f'2026-11-{(i%27)+1:02d}',
          recipient='Các đơn vị trực thuộc',signer='HIỆU TRƯỞNG',
          body='Đơn vị tổ chức hoạt động theo kế hoạch đã được người có thẩm quyền xem xét.\nCác đơn vị phối hợp thực hiện và gửi kết quả về Văn phòng. Nội dung này hoàn toàn mô phỏng.')
        d=Document(BytesIO(build_docx(p))); expected=[]
        if i<25:
            code=errors[i%5]; expected=[code]
            if code=='MARGIN_LEFT': d.sections[0].left_margin=Mm(18+rng.randrange(7))
            if code=='FONT': d.styles['Normal'].font.name='Arial'
            for _,para in list(paragraphs(d)):
                if code=='RECIPIENT' and para.text.startswith('Nơi nhận:'): para.clear()
                if code=='NATIONAL' and 'CỘNG HÒA' in para.text: para.text='Độc lập - Tự do - Hạnh phúc'
                if code=='DATE' and ', ngày ' in para.text: para.clear()
        out=BytesIO();d.save(out); raw=canonical_docx(out.getvalue())
        name=f'VB{i+1:03d}.docx';(folder/name).write_bytes(raw)
        split='test' if (i<25 and i>=15) or i>=34 else 'development'
        records.append(dict(id=f'VB{i+1:03d}',file=name,kind=p['kind'],split=split,
                            expected_codes=expected,sha256=hashlib.sha256(raw).hexdigest(),seed=seed))
    dump(ROOT/'data/manifest.json',records)
    print(f'Generated {len(records)} DOCX files (25 mutated, 15 clean), seed={seed}')

if __name__=='__main__': generate()
