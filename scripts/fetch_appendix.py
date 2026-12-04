"""Recreate the offline Appendix I from the publisher's exact PDF.

Optional authoring tool. Install pypdf==6.21.4 before rebuilding. The
application and its tests read the bundled data and do not require pypdf.
"""

import argparse
import hashlib
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

SOURCE_URL = 'https://datafiles.chinhphu.vn/cpp/files/vbpq/2020/03/30.signed.pdf'
SOURCE_SHA256 = 'be2514460c953141923579e4a0ddd0249c611643a59514976790dc1d90589178'
SOURCE_PAGES = 76
FIRST_PAGE, LAST_PAGE = 21, 36  # PDF viewer numbering, inclusive and one-based.
TARGET = Path(__file__).resolve().parents[1] / 'data/sources/nd30-2020-phu-luc-i.pdf'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, help='An already-downloaded original PDF')
    args = parser.parse_args()

    from pypdf import PdfReader, PdfWriter

    if args.source:
        original = args.source.read_bytes()
    else:
        with urlopen(SOURCE_URL, timeout=35) as response:
            original = response.read()

    if hashlib.sha256(original).hexdigest() != SOURCE_SHA256:
        raise SystemExit('Original PDF hash differs. Review the source before rebuilding.')

    reader = PdfReader(BytesIO(original))
    if len(reader.pages) != SOURCE_PAGES:
        raise SystemExit('Unexpected page count in original PDF.')

    writer = PdfWriter()
    for page in reader.pages[FIRST_PAGE - 1:LAST_PAGE]:
        writer.add_page(page)
    writer.add_metadata({'/Title': 'Nghị định 30/2020/NĐ-CP — Phụ lục I', '/Subject': 'Trích trang PDF 21–36 từ bản ký ngày 05/03/2020'})
    result = BytesIO()
    writer.write(result)
    data = result.getvalue()
    if len(PdfReader(BytesIO(data)).pages) != LAST_PAGE - FIRST_PAGE + 1:
        raise RuntimeError('Incorrect number of extracted pages')
    TARGET.parent.mkdir(exist_ok=True, parents=True)
    TARGET.write_bytes(data)
    print(f'{TARGET.name}: {LAST_PAGE-FIRST_PAGE+1} pages, {len(data)} bytes, sha256={hashlib.sha256(data).hexdigest()}')


if __name__ == '__main__':
    main()
