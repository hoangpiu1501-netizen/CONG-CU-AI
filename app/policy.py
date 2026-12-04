"""CK11 governance in code: classified documents do not enter the system.

A security-classification stamp ("MẬT", "TỐI MẬT", "TUYỆT MẬT") is a line on its own, or a label line
such as "Độ mật: Tối mật". Only a whole line counts, so ordinary wording such as "bảo vệ bí mật nhà nước",
"mật khẩu" or "mức độ mật của tài liệu" is allowed, and so is "Độ mật: Không".
"""
import re
import unicodedata

MARKS = {'mật', 'tối mật', 'tuyệt mật'}
LABEL = re.compile(r'(?:mức )?độ mật\s*[:\-–—]\s*(.+)')
EDGES = '*"\'“”«»()[]:. '
TERMS = ('văn bản mật', 'tài liệu mật', 'tối mật', 'tuyệt mật', 'độ mật')
MESSAGE = ('Hệ thống không nhận văn bản mật (có dấu chỉ độ mật). '
           'Xử lý theo quy trình bảo vệ bí mật nhà nước của đơn vị, ngoài hệ thống này.')


def fold(text):
    return ' '.join(unicodedata.normalize('NFC', text).casefold().split())


def is_mark(line):
    folded = fold(line).strip(EDGES)
    label = LABEL.fullmatch(folded)
    return (label.group(1).strip(EDGES) if label else folded) in MARKS


def confidential_mark(lines):
    """Return the first line that is a classification stamp or label, else None."""
    for line in lines:
        if is_mark(line):
            return line.strip()
    return None


def mentions_confidential(text):
    folded = fold(text)
    return any(term in folded for term in TERMS)
