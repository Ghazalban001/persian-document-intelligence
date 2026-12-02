# Engineering Decision Log

This log records design decisions, experiments, failures, and validation plans. Proposed decisions are not presented as verified results.

## 01 — Hybrid Information Extraction

**Date:** 2026-12-01  
**Status:** Proposed; not yet tested.

- **Options:** Regex only, LLM only, or a hybrid approach.
- **Decision:** Use Regex for identifiers, registration numbers, dates, and candidate amounts; use an LLM for names, roles, and contextual relationships.
- **Reason:** Pattern matching and semantic extraction address different types of information.
- **Risk:** Missed facts, unsupported LLM outputs, and inconsistent document formats.
- **Validation plan:** Compare extracted facts against manually reviewed documents and verify their supporting evidence.

## 02 — Dual-Layer Storage

**Date:** 2026-12-01  
**Status:** Proposed; not yet tested.

- **Options:** JSON only, SQLite only, or both.
- **Decision:** Store raw extractions and source evidence in JSON; store validated, normalized, and resolved records in SQLite.
- **Reason:** Preserve evidence independently of cleaning and entity resolution while supporting structured queries.
- **Risk:** Inconsistent mappings between the two layers.
- **Validation plan:** Trace database records back to raw JSON and source documents; confirm rejected extractions remain available for inspection.

## 03 — Relational Database Design

**Date:** 2026-12-01  
**Status:** Proposed; not yet tested.

- **Options:** A flat table or a normalized relational schema.
- **Decision:** Use separate SQLite tables for people, organizations, and relationships, linked through primary and foreign keys. Preserve relationship dates and source evidence.
- **Reason:** Reduce duplication, maintain referential integrity, and support many-to-many and historical queries.
- **Risk:** Incorrect entity resolution may create false merges; missing identifiers complicate matching.
- **Validation plan:** Check duplicate prevention, foreign-key integrity, relationship history, and cross-document queries against manually verified facts.

## 04 — Data Provenance

**Date:** 2026-12-01  
**Status:** Proposed; fact-level validation pending.

- **Options:** No provenance, file names only, or source files with supporting text and locations.
- **Decision:** Preserve `source_file`, `source_text`, and `source_location` for each extracted fact and link structured records to their evidence.
- **Reason:** Enable verification, debugging, and investigation of unsupported LLM outputs.
- **Risk:** Scans and complex tables complicate source locations; normalization may change character offsets.
- **Validation plan:** Verify extracted facts against the original documents and confirm that their evidence supports the claimed values.

## 05 — Entity Resolution

**Date:** 2026-12-01  
**Status:** Proposed; not yet tested.

- **Options:** Exact names, identifiers, fuzzy matching, or contextual matching.
- **Decision:** Prioritize validated national identifiers. When identifiers are missing, compare normalized names and context. Keep uncertain matches separate and retain original names, aliases, relationship history, and evidence.
- **Reason:** A conservative strategy reduces false merges and incorrect relationship attribution.
- **Risk:** Missing or incorrect identifiers, similar names, false splits, and historical name changes.
- **Validation plan:** Manually check matches involving identical, missing, and conflicting identifiers, as well as historical name variations.

## 06 — Data Normalization

**Date:** 2026-12-01  
**Status:** Proposed; pipeline-level validation pending.

- **Options:** Use raw values directly or normalize a separate working copy.
- **Decision:** Normalize Persian characters, whitespace, digits, dates, identifiers, financial units, and role descriptions without overwriting original evidence.
- **Reason:** Improve consistency, matching, and database queries.
- **Risk:** Incorrect date or unit conversions, changed offsets, and loss of meaningful distinctions.
- **Validation plan:** Test rules on corpus examples, preserve original values, and avoid unsupported assumptions for ambiguous or unknown data.

## 07 — Data Validation

**Date:** 2026-12-01  
**Status:** Proposed; not yet tested.

- **Options:** Store all extracted values or validate them before structured storage.
- **Decision:** Validate identifiers, dates, amounts, and relationships against applicable rules and evidence. Classify results as valid, invalid, or uncertain; retain rejected and uncertain results in JSON with reasons.
- **Reason:** Reduce unsupported or incorrect facts entering SQLite.
- **Risk:** Strict rules may reject correct facts; valid identifier formats do not establish ownership.
- **Validation plan:** Test valid, invalid, missing, and ambiguous values and check that unsupported facts are not treated as confirmed records.

## 08 — Error Handling and Logging

**Date:** 2026-12-01  
**Status:** Proposed; not yet tested.

- **Options:** Stop on every error, ignore errors, or handle recoverable errors with structured logs.
- **Decision:** Continue processing after recoverable document-level failures; stop on critical failures that threaten data integrity. Record file, stage, timestamp, error type, message, and status.
- **Reason:** Prevent silent data loss and make incomplete processing visible.
- **Risk:** Hidden failures, inaccurate fallback results, and unnecessary exposure of sensitive data in logs.
- **Validation plan:** Test unsupported files, missing text layers, invalid results, and simulated failures; verify that other documents continue processing and database integrity is preserved.

## 09 — Evaluation Strategy

**Date:** 2026-12-01  
**Status:** Proposed; not yet tested.

- **Options:** Execution checks only, manual verification only, or manual verification with quantitative metrics.
- **Decision:** Compare extraction results with manually reviewed source documents. Measure precision, recall, and F1 where applicable; check entity resolution, relationships, provenance, database integrity, and idempotency separately.
- **Reason:** Successful execution alone does not establish extraction accuracy.
- **Risk:** Manual reference errors and aggregate scores hiding category-specific failures.
- **Validation plan:** Define matching and counting rules; record correct, incorrect, and missed facts, processing failures, and limitations in `CHECK.md`.

## 10 — Persian PDF Extraction

**Date:** 2026-12-02  
**Status:** Experiments completed on selected pages; final strategy and OCR pending.

### Problem

Initial pypdf extraction returned text for 9 of 10 PDFs. Several outputs had reversed Persian characters or words. The scanned `doc_08.pdf` returned no text.

### Experiments and findings

| Method tried | Observed result |
| --- | --- |
| pypdf direct extraction | Incorrect Persian character and word order in several documents. |
| PyMuPDF direct extraction | Improved character order in doc_04, but word order remained incorrect. |
| Word-level coordinates | Split Persian words and sometimes joined unrelated fields. |
| Span-level extraction and NFKC | Improved readability in doc_04; did not resolve all ordering issues. |
| Word reversal and RTL span sorting | Improved selected phrases but corrupted previously readable text in doc_13 and doc_15. |
| Field separation using a 40-point gap | Helped separate fields in doc_04; reliable table reconstruction across documents was not established. |

### Validation and AI verification

- Ran the initial loader on the PDF corpus and inspected text previews.
- Saved experimental results as UTF-8 text and inspected them in Notepad to distinguish extraction issues from terminal rendering issues.
- Tested AI-suggested correction methods on the first pages of doc_04, doc_06, doc_09, doc_13, and doc_15.
- Observed that names, identifiers, and table fields could remain incorrectly ordered or joined. For example, `بسمه تعالی` became `تعالی بسمه` in doc_13.
- Rejected unconditional word reversal after inspecting the results. The experimental correction was not integrated into the main loader.

### Decision and next steps

- Preserve raw extracted text separately from any corrected version.
- Evaluate a hybrid PDF extraction strategy with OCR fallback for scanned or unreliable text.
- Validate extraction against the original documents before using it for entity and relationship extraction.
- OCR quality, full-page coverage, and table reconstruction have not yet been validated.
