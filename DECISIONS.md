# Engineering Decision Log

## 2026-12-01 — System Design

- Proposed hybrid extraction with raw JSON provenance storage and normalized SQLite tables.
- Prioritized conservative entity resolution, data validation, deduplication, and error logging.

## 2026-12-02 — Experiments and Validation

- Compared native extraction and Persian OCR across 10 PDFs containing 11 pages.
- Rejected unconditional word reversal because it corrupted previously readable Persian text.
- Improved Arabic-script detection using Unicode normalization and classification (`src/pdf_analyzer.py`).
- All 28 initial unit tests passed.
- `EXP-001` evaluated 52 selected reference facts across four documents; OCR recovered scanned text (`doc_08.pdf`) while native extraction preserved numeric precision.
- `EXP-002` improved `doc_04.pdf` reading order from 5/8 to 8/8 reference values and preserved numeric sequences on 4/4 pages.

## 2026-12-06 — Full Pipeline Integration, Entity Resolution, and Verification

- **Integrated PDF/OCR Reader (`src/pdf_reader.py`)**: Combined `EXP-002` conservative `rawdict` RTL reading-order correction, PyMuPDF `find_tables()` cell extraction with visual-LTR reconstruction, and `EXP-001` Tesseract OCR (`lang="fas+eng"`, 300 DPI) fallback when a page has `< 20` native characters and embedded images (`doc_08.pdf`).
- **Replaced Token-Level Heuristic (`src/extractor.py`)**: Replaced the noisy 15-character-window token matcher (which produced false positives like `عام`, `این`, `پتروشیمی`) with structured extractors for Official Gazette notices, Codal disclosures/tables, DOCX bond notices (`doc_01.docx`), and HTML/XLS financial tables (`doc_03.xls`).
- **Distinguished 10-Digit vs. 11-Digit Identifiers**: Anchored person national codes (`\d{10}(?!\d)`) and corporate national IDs (`\d{11}(?!\d)`) with negative lookahead after observing `doc_20.txt` mis-matching the first 10 digits of an 11-digit corporate ID as a person's national code.
- **Idempotent SQLite Layer (`src/database.py`)**: Implemented normalized `organisations`, `organisation_aliases`, `people`, `documents`, `relationships`, `dates`, and `amounts` tables with unique constraints and `ON CONFLICT` / `INSERT OR IGNORE` semantics. Verified that running `python run.py corpus/` twice produces identical row counts across all 7 tables.
- **Verified Cross-Document Resolution**: Confirmed `منصور سلطانی` (`0035385121`) links `تأمین سرمایه کاردان` and `سرمایه گذاری آتیه اندیشان مس`, and `کارگزاری بورس آثل` + `کارگزاری توسعه معاملات کیان` merge on National ID `10101548510`.
- **Test Suite**: Expanded from 28 to 34 tests (`tests/test_pipeline.py`), all 34 passing.
