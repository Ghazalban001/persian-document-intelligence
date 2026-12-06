# Persian Document Intelligence Pipeline

## Overview

A Data & AI Engineering pipeline for processing 20 Persian corporate disclosures and official gazette notices (`corpus/`), preserving raw extractions with provenance in JSON (`output/`) and building a de-duplicated, idempotent SQLite database (`pipeline.db`) for entity and relationship querying.

## Implemented Features

- **Multi-format Document Loaders** (`src/document_loader.py`, `src/pdf_reader.py`):
  - TXT, DOCX (paragraphs + tables in document order), HTML/XLS (`doc_03.xls`), and PDF.
  - Conservative RTL reading-order correction (`rawdict` span/word ordering) and structured PDF table extraction (`find_tables()`).
  - Automatic Tesseract OCR (`fas+eng`, 300 DPI) fallback for scanned PDFs (`doc_08.pdf`).
- **Persian Normalization** (`src/text_utils.py`): Unicode NFKC normalization, Arabic/Persian character unification (`ي`/`ی`, `ك`/`ک`, `ة`/`ه`), digit normalization, and canonical org/person key generation.
- **Structured Entity & Relationship Extraction** (`src/extractor.py`): Extracts organisations (with 11-digit National IDs, registration numbers, symbols), people (with 10-digit national codes), dates (day-first & year-first normalized to `YYYY/MM/DD`), financial amounts, and explicit person-to-organisation and organisation-to-organisation relationships.
- **Raw Provenance Layer** (`output/*.json`): One JSON file per document containing untouched original text, entity type, and source position.
- **Idempotent SQLite Layer** (`src/database.py`, `pipeline.db`):
  - `documents`: Tracks all 20 corpus files and attribution status (`doc_03.xls` marked `unattributed`).
  - `organisations` & `organisation_aliases`: Keyed by `national_identifier` / `normalized_name`, preserving historical/spelling variants (e.g., `کارگزاری بورس آثل` and `کارگزاری توسعه معاملات کیان` merged on `10101548510`).
  - `people`: Keyed by `national_code` / `normalized_name`.
  - `relationships`: Person-to-organisation (with role, represented organisation, date) and organisation-to-organisation connections (board members, shareholders, auditors, bond roles).
  - `dates` & `amounts`: Normalized dates and extracted financial values.
- **Query CLI** (`query_db.py`) & **Test Suite** (`tests/`): 34 unit and end-to-end idempotency tests.

## Installation

```bash
pip install -r requirements.txt
```

Tesseract OCR (`fas` and `eng` language packs) is required only for scanned PDF fallback (`doc_08.pdf`); use `--no-ocr` to skip OCR.

## Usage

Run the full pipeline (reads `corpus/`, writes `output/*.json`, builds `pipeline.db`):

```bash
python run.py corpus/
```

Inspect the database and run cross-document queries:

```bash
python query_db.py
```

Run the test suite:

```bash
python -m pytest -v
```

## Documentation

- [UNDERSTANDING.md](UNDERSTANDING.md) — Problem understanding and scope
- [DECISIONS.md](DECISIONS.md) — Dated engineering decision log
- [CHECK.md](CHECK.md) — Full 20-document verification, totals, and known limitations
- [experiments/](experiments/) — Native vs. OCR and reading-order experiments
- [ai-chats/](ai-chats/) — AI-assisted development logs
