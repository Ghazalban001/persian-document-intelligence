# Persian Document Intelligence Pipeline

[![CI](https://github.com/Ghazalban001/persian-document-intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/Ghazalban001/persian-document-intelligence/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/Storage-SQLite-003B57?logo=sqlite&logoColor=white)
![Tesseract OCR](https://img.shields.io/badge/OCR-Tesseract%20(fas%2Beng)-4B8BBE)
![Tests](https://img.shields.io/badge/Tests-34%20passing-brightgreen)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

An end-to-end **Data & AI Engineering** pipeline that ingests heterogeneous Persian corporate disclosures and official gazette notices (`TXT`, `DOCX`, `HTML/XLS`, native & scanned `PDF`), normalizes RTL text, extracts structured entities and governance relationships with full raw provenance (`output/*.json`), and resolves historical/spelling variants into an idempotent relational SQLite database (`pipeline.db`).

---

## Architecture

```mermaid
flowchart LR
    A["Corpus (20 Docs: TXT, DOCX, HTML/XLS, PDF)"] --> B["Multi-Format Loader (document_loader.py & pdf_reader.py)"]
    B -->|"Scanned PDF fallback"| C["Tesseract OCR (fas+eng, 300 DPI)"]
    B --> D["Persian Normalizer (text_utils.py: NFKC, Arabic/Persian chars, digits)"]
    C --> D
    D --> E["Entity & Relationship Extractor (extractor.py)"]
    E --> F["Raw Provenance Layer (output/*.json)"]
    E --> G["Idempotent Entity Resolution & SQLite (database.py -> pipeline.db)"]
    G --> H["Cross-Document Query CLI (query_db.py)"]
```

---

## Key Engineering Highlights

- **Multi-Format Ingestion & RTL PDF Reconstruction** ([`src/document_loader.py`](src/document_loader.py), [`src/pdf_reader.py`](src/pdf_reader.py)):
  - Processes `TXT`, `DOCX` (paragraphs + tables in document order), Codal `HTML/XLS` (`doc_03.xls`), and `PDF`.
  - Applies conservative RTL reading-order correction via PyMuPDF `rawdict` span/word ordering and structured PDF table extraction (`find_tables()`).
  - Automatically falls back to **Tesseract OCR (`fas+eng`, 300 DPI)** for scanned PDFs (`doc_08.pdf`).
- **Persian Text Normalization** ([`src/text_utils.py`](src/text_utils.py)):
  - Unicode NFKC normalization, Arabic/Persian character unification (`ي`/`ی`, `ك`/`ک`, `ة`/`ه`, ligatures such as `معاملت` → `معاملات`), Persian/Arabic digit normalization, and canonical organization/person key generation.
- **Structured Entity & Relationship Extraction** ([`src/extractor.py`](src/extractor.py)):
  - Extracts organizations (with 11-digit National IDs, registration numbers, tickers), people (with 10-digit national codes), Jalali dates (normalized to `YYYY/MM/DD`), financial amounts, and explicit person-to-organization and organization-to-organization roles.
- **Idempotent Entity Resolution & Provenance** ([`src/database.py`](src/database.py)):
  - Preserves untouched raw extractions with exact source positions in `output/*.json`.
  - Safe to re-run repeatedly (`run.py`) without duplicating rows in `pipeline.db`.

---

## Verified Extraction Results (20-Document Corpus)

Full document-by-document verification against manual review is documented in [`CHECK.md`](CHECK.md).

| Entity / Record Type | Raw Extractions (`output/*.json`) | De-duplicated SQLite (`pipeline.db`) |
|---|---:|---:|
| `organisation` | 77 | 43 *(73 aliases preserved)* |
| `person` | 27 | 24 |
| `date` | 72 | 70 |
| `amount` | 36 | 30 |
| `relationship` | 63 | 63 |

### Cross-Document Findings (`query_db.py`)
- **Historical Company Name Resolution:** `کارگزاری بورس آثل` (`doc_07.txt`), `کارگزاری بورس اثل` (`doc_10.txt`), and `کارگزاری توسعه معاملات کیان` (`doc_02.txt`, `doc_13.pdf`) resolve into a single canonical organization keyed on National ID `10101548510`, with all variants preserved in `organisation_aliases`.
- **Cross-Company Board Membership:** `منصور سلطانی` (`0035385121`) is linked across both `شرکت تامین سرمایه کاردان (سهامی عام)` (`doc_19.txt`) and `شرکت سرمایه گذاری آتیه اندیشان مس` (`doc_20.txt`).
- **Unattributed Document Handling:** `doc_03.xls` (financial statements without a company/person header) is cleanly flagged as `status = 'unattributed'` while still extracting financial figures and dates.

---

## Project Structure

```text
.
├── .github/workflows/ci.yml   # GitHub Actions CI (pytest + end-to-end smoke test)
├── corpus/                    # 20 Persian corporate disclosures & gazette notices
├── src/
│   ├── document_loader.py     # TXT, DOCX, HTML/XLS, and PDF dispatch + OCR fallback
│   ├── pdf_reader.py          # RTL span/word ordering & table extraction
│   ├── text_utils.py          # Persian normalization & canonical key helpers
│   ├── extractor.py           # Entity, date, amount, and relationship extraction
│   └── database.py            # Idempotent SQLite schema & entity resolution
├── tests/                     # 34 unit, PDF analyzer, and end-to-end idempotency tests
├── output/                    # Raw JSON provenance layer (one file per document)
├── run.py                     # Pipeline CLI entrypoint
├── query_db.py                # Cross-document SQLite inspection CLI
├── Dockerfile                 # Reproducible container with Tesseract (fas+eng)
├── requirements.txt
├── UNDERSTANDING.md           # Problem scope & assumptions
├── DECISIONS.md               # Dated engineering decision log
└── CHECK.md                   # Full 20-document evaluation & known limitations
```

---

## Quickstart

### 1. Local Setup

```bash
pip install -r requirements.txt
```

> **Note:** Tesseract OCR (`fas` and `eng` language packs) is only required for scanned PDF fallback (`doc_08.pdf`). Pass `--no-ocr` to skip OCR.

Run the full pipeline:

```bash
python run.py corpus/
```

Query cross-document entities and relationships:

```bash
python query_db.py
```

### 2. Docker

```bash
docker build -t persian-doc-intelligence .
docker run --rm -v "$(pwd)/output:/app/output" persian-doc-intelligence
```

---

## Testing

Run the full test suite (34 unit, PDF layout, and idempotency tests):

```bash
python -m pytest -v
```

---

## Documentation

- [`UNDERSTANDING.md`](UNDERSTANDING.md) — Problem understanding, schema goals, and scope
- [`DECISIONS.md`](DECISIONS.md) — Dated engineering decision log
- [`CHECK.md`](CHECK.md) — Full 20-document verification, totals, and known limitations
- [`experiments/`](experiments/) — Native vs. OCR and reading-order experiments
- [`ai-chats/`](ai-chats/) — AI-assisted development logs
