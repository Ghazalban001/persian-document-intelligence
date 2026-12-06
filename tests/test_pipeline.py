import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from document_loader import load_document
from extractor import extract_document
from run import run_pipeline
from text_utils import normalize_date, normalize_org_key, normalize_persian, normalize_person_key


def test_normalize_persian_and_digits():
    assert normalize_persian("شركت كيان ١٤٠٢") == "شرکت کیان 1402"
    assert normalize_persian("تأمين\u200cسرمايه") == "تامین سرمایه"


def test_normalize_date_formats():
    assert normalize_date("۱۴۰۲/۰۳/۰۸") == "1402/03/08"
    assert normalize_date("31/01/1402") == "1402/01/31"
    assert normalize_date("25/11/94") == "1394/11/25"


def test_normalize_keys():
    assert normalize_org_key("شركت كارگزاري توسعه معاملات كيان (سهامي خاص)") == normalize_org_key(
        "کارگزاری توسعه معاملات کیان"
    )
    assert normalize_person_key("آقای منصور سلطانی") == "منصور سلطانی"


def test_pdf_reading_order_and_tables():
    recs_06 = load_document(ROOT / "corpus" / "doc_06.pdf", ocr_enabled=False)
    joined_06 = " ".join(r["source_text"] for r in recs_06)
    assert "0010104623" in joined_06
    assert "رمضاني" in joined_06 or "رمضانی" in joined_06

    recs_09 = load_document(ROOT / "corpus" / "doc_09.pdf", ocr_enabled=False)
    table_rows = [r for r in recs_09 if r.get("extraction_method") == "table"]
    assert len(table_rows) >= 8


def test_gazette_extraction_no_false_positives():
    recs = load_document(ROOT / "corpus" / "doc_02.txt")
    res = extract_document(recs, "doc_02.txt")
    org_texts = {e["text"] for e in res["extractions"] if e["type"] == "organisation"}
    person_texts = {e["text"] for e in res["extractions"] if e["type"] == "person"}
    assert "عام" not in org_texts
    assert "این" not in org_texts
    assert "پتروشیمی" not in person_texts
    assert "مونا حاجی علی اصغر" in person_texts
    assert "امیر وفایی" in person_texts


def test_end_to_end_pipeline_and_idempotency(tmp_path: Path):
    out_dir = tmp_path / "output"
    db_path = tmp_path / "test_pipeline.db"

    # Run 1
    run_pipeline(ROOT / "corpus", out_dir, db_path, ocr_enabled=True)

    json_files = list(out_dir.glob("*.json"))
    assert len(json_files) == 20

    # Verify raw JSON provenance schema
    sample = json.loads((out_dir / "doc_19.json").read_text(encoding="utf-8"))
    assert len(sample) > 0
    for item in sample:
        assert {"doc", "type", "text", "position"} <= item.keys()

    def get_counts() -> dict:
        conn = sqlite3.connect(db_path)
        try:
            return {
                t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                for t in ("documents", "organisations", "organisation_aliases", "people", "relationships", "dates", "amounts")
            }
        finally:
            conn.close()

    counts_after_first = get_counts()
    assert counts_after_first["documents"] == 20

    # Run 2 (must not duplicate any data)
    run_pipeline(ROOT / "corpus", out_dir, db_path, ocr_enabled=True)
    counts_after_second = get_counts()
    assert counts_after_second == counts_after_first

    # Verify cross-document resolution queries
    conn = sqlite3.connect(db_path)
    try:
        # 1. Person appearing in more than one organisation
        multi_org = conn.execute(
            """
            SELECT p.national_code, COUNT(DISTINCT r.organisation_id) AS c
            FROM relationships r
            JOIN people p ON p.id = r.person_id
            GROUP BY p.id
            HAVING c > 1
            """
        ).fetchall()
        assert any(nc == "0035385121" for nc, _ in multi_org)

        # 2. Historical name change merged by national_identifier 10101548510
        aliases = conn.execute(
            """
            SELECT a.alias_name
            FROM organisation_aliases a
            JOIN organisations o ON o.id = a.organisation_id
            WHERE o.national_identifier = '10101548510'
            """
        ).fetchall()
        alias_str = " ".join(r[0] for r in aliases)
        assert "آثل" in alias_str or "اثل" in alias_str
        assert "کیان" in alias_str

        # 3. doc_03.xls properly flagged as unattributed
        doc_03 = conn.execute(
            "SELECT status FROM documents WHERE file_name = 'doc_03.xls'"
        ).fetchone()
        assert doc_03 is not None and doc_03[0] == "unattributed"
    finally:
        conn.close()
