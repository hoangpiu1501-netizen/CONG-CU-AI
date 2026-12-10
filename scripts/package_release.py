"""Allowlist release packaging. No runtime, credentials, dependencies or reference PDFs."""
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FOLDERS=['app','web','data','scripts','tests','docs','media','evidence','.github']
FILES=['README.md','AGENTS.md','spec.md','requirements.txt','requirements-lock.txt','requirements-dev.txt','.env.example',
       '.gitignore','.dockerignore','Dockerfile','docker-compose.yml','pytest.ini','run.py','LICENSE','CHANGELOG.md']
def package():
    dest=ROOT/'dist';dest.mkdir(exist_ok=True)
    target=dest/'CK11_VanThuAI_v1.0.zip'
    files=[ROOT/f for f in FILES if (ROOT/f).is_file()]
    for folder in FOLDERS:
        files.extend(p for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    if (ROOT/'.git').exists():  # chỉ tệp Git theo dõi: bỏ tệp do công cụ/IDE tạo trong các thư mục trên
        tracked=set(subprocess.run(['git','-C',str(ROOT),'ls-files'],capture_output=True,text=True,check=True).stdout.splitlines())
        files=[p for p in files if p.relative_to(ROOT).as_posix() in tracked]
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(files):
            name=p.relative_to(ROOT).as_posix()
            if p.suffix.lower() in ('.pyc','.sqlite3','.db') or p.name=='.env':raise RuntimeError('Unsafe archive member: '+name)
            z.write(p,name)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        names=z.namelist()
        for banned in ['.venv/','node_modules/','runtime/','.git/','tmp/']:
            assert not any(n.startswith(banned) for n in names)
        assert 'media/demo-ck11.webm' in names
        assert 'media/bao_ve_CK11.pptx' in names
        assert len([n for n in names if n.startswith('data/samples/') and n.endswith('.docx')])==40
    result={'file':target.name,'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'members':len(names),'excluded':['.venv','node_modules','runtime','.env','.git','tmp','course references']}
    (dest/'SHA256.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':package()
