# Persian Document Intelligence Pipeline

## Overview

An experimental Data & AI Engineering pipeline for
processing 20 Persian corporate and official documents,
with a focus on extraction reliability, data provenance,
and evidence-based engineering decisions.

## Implemented Features

- TXT, DOCX, HTML/XLS and PDF document loaders
- Source provenance tracking
- Native PDF and Persian OCR experiments
- Unicode normalization and reading-order correction experiments
- Preliminary rule-based entity extraction
- JSON output and SQLite storage
- Database inspection
- Unit testing

## Installation

pip install -r requirements.txt

## Usage

Run the experimental pipeline:

    python run.py

Inspect the generated database:

    python query_db.py

Run unit tests:

    python -m pytest -v

## Evaluation Results

- 28/28 unit tests passed.
- 20 documents inspected by the loader.
- 200 text records recovered.
- 134 entity candidates extracted.
- 52 selected reference facts evaluated.
- Reading-order correction improved doc_04
  from 5/8 to 8/8 selected reference values.

## Known Limitations

This submission is a partial prototype.

Entity accuracy, relationship extraction, financial
extraction, and database idempotency remain incomplete
or unverified. OCR and reading-order experiments
are not fully integrated into the main pipeline.

## Documentation

- UNDERSTANDING.md — Problem understanding
- DECISIONS.md — Engineering decisions and experiments
- CHECK.md — Evaluation results and observed failures
- experiments/ — Experimental evidence
- ai-chats/ — AI-assisted development record

## AI Transparency

AI tools were used during development, debugging,
experiment design, and documentation. Suggestions
were evaluated against actual execution results
and selected reference facts.