"""Independent SQL aggregate & 4 profile checks against hand-calculated answers, plus SVG chart from 0."""
import json
import sqlite3
from pathlib import Path

HO_SO_SQL = {
    "trung": "SELECT document_id, UPPER(direction) AS dir, COUNT(*) AS so_lan FROM raw_registry GROUP BY document_id, UPPER(direction) HAVING COUNT(*) > 1",
    "khong_chuan": "SELECT id, document_id, direction FROM raw_registry WHERE direction <> LOWER(TRIM(direction))",
    "trong": "SELECT id, document_id FROM raw_registry WHERE TRIM(COALESCE(created_at, '')) = ''",
    "ngoai_lai": "SELECT r.id, r.document_id FROM raw_registry r LEFT JOIN tiny_docs d ON d.id = r.document_id WHERE d.id IS NULL",
}

def build_svg_chart():
    bars = [("Bản sạch (0 lỗi)", 15, "#123d36"), ("Lề trái (MARGIN_LEFT)", 5, "#b45309"),
            ("Phông chữ (FONT)", 5, "#b45309"), ("Nơi nhận (RECIPIENT)", 5, "#b45309"),
            ("Quốc hiệu (NATIONAL)", 5, "#b45309"), ("Ngày tháng (DATE)", 5, "#b45309")]
    max_y = 20
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="360" viewBox="0 0 760 360">',
        '<rect width="760" height="360" fill="#f8faf7"/>',
        '<text x="30" y="34" font-family="Segoe UI, Arial" font-size="18" font-weight="bold" fill="#123d36">Phân bố bộ dữ liệu DOCX mô phỏng theo nhãn kiểm thử (n = 40 tệp, trục từ 0)</text>',
        '<text x="30" y="56" font-family="Segoe UI, Arial" font-size="12" fill="#4b5563">Định nghĩa: số tệp DOCX theo nhãn mutation trong data/manifest.json (SEED = 3051; 15 sạch, 25 cài lỗi đơn).</text>',
    ]
    for tick in [0, 5, 10, 15, 20]:
        x = 220 + int((tick / max_y) * 480)
        lines.append(f'<line x1="{x}" y1="80" x2="{x}" y2="300" stroke="#d1d5db" stroke-dasharray="3,3"/>')
        lines.append(f'<text x="{x}" y="320" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12" fill="#374151">{tick}</text>')
    for idx, (label, val, color) in enumerate(bars):
        y = 92 + idx * 34
        w = int((val / max_y) * 480)
        lines.append(f'<text x="210" y="{y+16}" text-anchor="end" font-family="Segoe UI, Arial" font-size="13" fill="#111827">{label}</text>')
        lines.append(f'<rect x="220" y="{y}" width="{w}" height="22" rx="3" fill="{color}"/>')
        lines.append(f'<text x="{228+w}" y="{y+16}" font-family="Segoe UI, Arial" font-size="13" font-weight="bold" fill="#111827">{val}</text>')
    lines.append('<text x="460" y="345" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12" fill="#374151">Số lượng văn bản (gốc trục = 0, tổng n = 40)</text>')
    lines.append('</svg>\n')
    Path("evidence/chart_docx_errors.svg").write_text("\n".join(lines), encoding="utf-8")

def main():
    c = sqlite3.connect(":memory:")
    c.execute("CREATE TABLE tiny(status TEXT NOT NULL)")
    c.executemany("INSERT INTO tiny VALUES(?)", [(s,) for s in ["draft"]*4 + ["submitted"]*2 + ["reviewed", "approved"]])
    actual = dict(c.execute("SELECT status,COUNT(*) FROM tiny GROUP BY status"))
    expected = {"draft": 4, "submitted": 2, "reviewed": 1, "approved": 1}
    assert actual == expected

    c.execute("CREATE TABLE checks(issue_count INTEGER CHECK(issue_count>=0))")
    c.executemany("INSERT INTO checks VALUES(?)", [(0,), (2,), (0,), (1,)])
    row = c.execute("SELECT COUNT(*),SUM(issue_count),SUM(issue_count=0),AVG(issue_count=0) FROM checks").fetchone()
    assert row == (4, 3, 2, 0.5)

    c.execute("CREATE TABLE tiny_docs(id INTEGER PRIMARY KEY)")
    c.executemany("INSERT INTO tiny_docs VALUES(?)", [(1,), (2,), (3,)])
    c.execute("CREATE TABLE raw_registry(id INTEGER PRIMARY KEY, document_id INTEGER, direction TEXT, created_at TEXT)")
    c.executemany("INSERT INTO raw_registry VALUES(?,?,?,?)", [
        (1, 1, "outgoing", "2026-11-27T08:00:00Z"),
        (2, 1, "OUTGOING", "2026-11-27T08:05:00Z"),  # trung + khong_chuan
        (3, 2, "incoming", "   "),                   # trong
        (4, 99, "outgoing", "2026-11-27T09:00:00Z"), # ngoai_lai (doc 99 khong ton tai)
    ])
    profile_counts = {k: len(c.execute(sql).fetchall()) for k, sql in HO_SO_SQL.items()}
    assert profile_counts == {"trung": 1, "khong_chuan": 1, "trong": 1, "ngoai_lai": 1}

    Path("evidence").mkdir(exist_ok=True)
    build_svg_chart()
    result = {
        "status_counts": actual,
        "status_expected": expected,
        "n": 8,
        "checks_actual": list(row),
        "checks_expected": [4, 3, 2, 0.5],
        "profile_4_checks": profile_counts,
        "profile_expected": {"trung": 1, "khong_chuan": 1, "trong": 1, "ngoai_lai": 1},
        "chart": "evidence/chart_docx_errors.svg",
        "explanation": "4 lượt, tổng 3 lỗi; 2 lượt không lỗi => 2/4=50%. 4 phép kiểm hồ sơ phát hiện đúng 1 trùng, 1 không chuẩn, 1 trống, 1 ngoại lai.",
        "passed": True,
    }
    Path("evidence/sql_handcheck.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SQL hand-check & 4 profile checks passed: status n=8; no-issue checks=2/4=50%; profile=1/1/1/1.")

if __name__ == "__main__":
    main()
