# Engineering Decision Log

## 2026-12-01 — System Design

- Proposed hybrid Regex and LLM extraction.
- Designed raw JSON storage with provenance and
  normalized SQLite tables.
- Prioritized conservative entity resolution,
  data validation, deduplication, and error logging.
- These components remain proposed or incomplete.

## 2026-12-02 — Experiments and Validation

- Compared native extraction and Persian OCR across
  10 PDFs containing 11 pages.
- Rejected unconditional word reversal because it
  corrupted previously readable Persian text.
- Improved Arabic-script detection using Unicode
  normalization and classification.
- All 28 project tests passed at that stage.
- EXP-001 evaluated 52 selected reference facts
  across four documents.
- OCR recovered scanned text but omitted identities
  and introduced financial errors.
- Cross-field checks exposed numeric inconsistencies
  in doc_08 and doc_15.
- EXP-002 improved doc_04 from 5/8 to 8/8 reference
  values and preserved numeric sequences on 4/4 pages.

## Engineering Decisions

- Preserve raw text and source provenance.
- Reject unconditional replacement of native text with OCR.
- Consider OCR fallback for scanned pages.
- Accept conservative reading-order correction
  as an experimental baseline.
- Flag uncertain values instead of guessing.

## AI Transparency and Limitations

AI-assisted suggestions were checked against actual
outputs and manually reviewed reference facts.
Unreliable methods were rejected.

The submission remains a partial prototype.
Final entity extraction, SQLite integration,
table reconstruction, and corpus-wide evaluation
remain incomplete or unverified.

Detailed evidence: experiments/exp_001/
and experiments/exp_002/.

