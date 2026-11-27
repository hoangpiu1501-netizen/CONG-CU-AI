"""One-command local demo after installing requirements."""
from pathlib import Path
import os

if __name__=='__main__':
    os.chdir(Path(__file__).resolve().parent)
    if not Path('data/manifest.json').exists():
        from scripts.seed import generate
        generate()
    import uvicorn
    print('Van Thu AI: http://127.0.0.1:8000  |  API: http://127.0.0.1:8000/docs')
    uvicorn.run('app.main:app',host='127.0.0.1',port=8000)
