"""CK11 governance in code: classified documents do not enter the system.

A security-classification stamp ("MẬT", "TỐI MẬT", "TUYỆT MẬT") is a line on its own, so only a
whole line counts. Ordinary wording such as "bảo vệ bí mật nhà nước" or "mật khẩu" is allowed.
"""
import unicodedata

MARKS = {'mật', 'tối mật', 'tuyệt mật'}
TERMS = ('văn bản mật', 'tài liệu mật', 'tối mật', 'tuyệt mật', 'độ mật')
MESSAGE = ('Hệ thống không nhận văn bản mật (có dấu chỉ độ mật). '
           'Xử lý theo quy trình bảo vệ bí mật nhà nước của đơn vị, ngoài hệ thống này.')


def fold(text):
    return ' '.join(unicodedata.normalize('NFC', text).casefold().split())


def confidential_mark(lines):
    """Return the first line that is a classification stamp on its own, else None."""
    for line in lines:
        if fold(line).strip('*"\'“”«»()[]:. ') in MARKS:
            return line.strip()
    return None


def mentions_confidential(text):
    folded = fold(text)
    return any(term in folded for term in TERMS)
