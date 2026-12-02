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

## 11 — Arabic Script Ratio Validation

**Date:** 2026-12-02  
**Status:** Validated within the tested scope.

- **Problem:** The original character-based ratio underestimated Arabic-script letters in seven PDF pages.
- **Options:** Manual character lists, Unicode normalization, and Unicode script classification.
- **Decision:** Use NFKC and Unicode Script=Arabic for feature calculation. Exclude Tatweel and non-letter characters. Preserve raw extracted text.
- **Evidence:** The original function passed 13/15 controlled tests, while the revised function passed 15/15. Validation on 10 PDFs containing 11 pages produced ratios between 98% and 100% for all pages with extractable text.
- **Limitation:** A high Arabic-script ratio does not establish language identity, correct word order, or semantic accuracy.
- **Next step:** Validate additional page features independently before implementing the extraction decision engine.

## 11 — Arabic Script Ratio Validation

**Date:** 2026-12-02  
**Status:** Validated within the tested scope.

- **Problem:** The original character-based ratio underestimated Arabic-script letters in seven PDF pages.
- **Decision:** Replace the manual character list with Unicode script classification and apply NFKC only to an analysis copy. Exclude Tatweel and non-letter characters.
- **Evidence:** The original function passed 13/15 controlled tests; the revised function passed 15/15. All 20 permanent analyzer tests and all 28 project tests passed.
- **Corpus validation:** Evaluated 10 PDFs containing 11 pages. Pages with extractable text produced Arabic-script ratios between 98% and 100%.
- **Limitation:** A high Arabic-script ratio does not guarantee correct word order, readability, or semantic accuracy.
- **Next step:** Independently validate additional page features before implementing the decision engine.

## 2026-12-02 — Persian PDF Extraction Experiments

### Problems, Experiments, and Findings

| Problem | Experiment / Solution | Result |
|---|---|---|
| Tesseract was not recognized | Installed Tesseract and configured Windows PATH | Resolved |
| Persian OCR was unavailable | Installed `fas.traineddata` | Persian language recognized |
| Python required access to OCR | Installed `pytesseract` and Pillow | Connection verified |
| Deprecated `fitz` import | Migrated the PDF analyzer to `pymupdf` | Warning resolved in the analyzer |
| Low Arabic-script character ratios | Revised character detection and applied NFKC normalization | Ratios improved; semantic accuracy remains unverified |
| Incorrect Persian reading order | Compared `sort=False` and `sort=True` | Automatic sorting fragmented words in the evaluated page |
| Missing text in scanned PDFs | Applied Tesseract OCR at 300 DPI | Recovered text from `doc_08.pdf`, with recognition errors |
| Missing numerical information in OCR | Compared PSM 3 and PSM 11 | PSM 3 performed better on `doc_04.pdf` |
| Conflicting extraction results | Compared native extraction and OCR across 11 pages | Both methods showed complementary strengths and limitations |

### Evidence

- `doc_04.pdf`: Native extraction preserved numerical values but reversed Persian word order. OCR improved readability but omitted numerical information.
- `doc_06.pdf` and `doc_16.pdf`: CEO details appeared in native extraction but were missing from OCR output.
- `doc_08.pdf`: Native extraction returned no text; OCR recovered readable content with errors.
- `doc_15.pdf`, page 2: Native and OCR outputs showed a tenfold discrepancy in reported capital amounts, requiring source verification.

### Engineering Decision

- Preserve native and OCR outputs separately with document-level and page-level provenance.
- Keep raw text unchanged and normalize separate copies.
- Defer complex quality scoring, arbitrary thresholds, and reading-order metrics until their value is demonstrated.
- Prefer a simple, evidence-based extraction pipeline over unnecessary architectural complexity.
- Flag conflicting or invalid values instead of silently correcting them.

### Reproducibility

- Tesseract: 5.5.3.20260724
- pytesseract: 0.3.13
- Pillow: 13.0.0
- PyMuPDF reported version: 2.2
- OCR language: `fas`
- Resolution: 300 DPI
- Evaluated corpus: 10 PDF documents, 11 pages

### Verification and Limitations

AI-assisted findings were checked against actual extraction outputs. The original page of `doc_04.pdf` was visually inspected. Other documents require further source-level verification before extracted values can be treated as confirmed.

The final PDF extraction strategy remains provisional.

## 2026-12-02 — EXP-001: doc_04 Extraction Evaluation

**Status:** Validated on doc_04 only.

### Findings and Engineering Implications

| Finding | Engineering implication |
|---|---|
| Native extraction preserved numeric values and dates. | Retain native extraction to reduce data loss. |
| Native extraction reversed Persian organization names. | Incorrect reading order may affect entity extraction and entity resolution. |
| OCR improved the recognition of some organization names. | Consider OCR as a complementary extraction method. |
| OCR lost financial values and corrupted some dates. | Unconditional replacement of native extraction with OCR is risky. |

### Evidence

- Native value exact match: 5/8 (62.5%).
- OCR value exact match: 3/8 (37.5%).
- Capital numeric values: Native 2/2, OCR 0/2.
- Organization names: Native 0/3, OCR 2/3.
- Dates: Native 3/3, OCR 1/3.

### Engineering Decision

Reject unconditional replacement of native extraction with OCR.

Preserve raw extraction outputs and prioritize information
accuracy over visual readability.

### Limitations

- Findings apply only to doc_04.pdf.
- Currency and scale remain unspecified.
- Financial relationships require further validation.
- Final PDF extraction architecture remains undecided.

### References

- experiments/exp_001/doc_04.json
- experiments/exp_001/doc_04_evaluation.md


## 2026-12-02 — EXP-001: doc_08 Extraction Evaluation

**Status:** Validated on selected facts from doc_08.

### Findings

- Native extraction returned no text.
- OCR recovered 12 of 16 reference values correctly.
- OCR preserved company identifiers and capital amounts.
- OCR introduced errors in dates and share count.
- Cross-field validation detected a financial inconsistency.

### Evidence

- Native value exact match: 0/16 (0%).
- OCR value exact match: 12/16 (75%).
- Organization names: 3/3.
- Identifiers and registration number: 2/2.
- Dates: 3/6.
- Financial and share-related numeric values: 4/5.

### Engineering Decision

- Consider OCR fallback for pages without extractable text.
- Validate dates and numeric values before SQL insertion.
- Consider cross-field validation for related financial values.
- Flag inconsistent values instead of automatically correcting them.
- Preserve raw extraction outputs and provenance.

### Limitations

- Results apply only to selected facts in doc_08.
- Mathematical consistency does not guarantee factual accuracy.
- Automated information extraction remains unevaluated.
- Final PDF extraction architecture remains undecided.

### References

- experiments/exp_001/doc_08.json
- experiments/exp_001/doc_08_evaluation.md

## 2026-12-02 — EXP-001: Final Findings

**Status:** Completed within the selected evaluation scope.

### Objective

Evaluate information preservation in native PDF
extraction and OCR against manually verified facts.

### Evidence

- Documents evaluated: doc_04, doc_06, doc_08, doc_15.
- Pages evaluated: 5.
- Selected reference facts: 52.
- Native extraction preserved many numeric values
  but introduced Persian reading-order problems.
- OCR recovered information from scanned documents
  but omitted identities and corrupted financial values.
- Cross-field checks exposed numeric inconsistencies
  in doc_08 and doc_15.

### Engineering Decisions

- Reject native-only extraction for the entire corpus.
- Reject unconditional replacement of native text with OCR.
- Preserve raw extraction outputs and provenance.
- Consider native extraction with OCR fallback
  as the simplest baseline candidate.
- Consider financial cross-field validation.
- Defer adaptive scoring and complex image processing
  until their necessity is demonstrated.

### Limitations

- The selected documents are not representative
  of the entire corpus.
- Value preservation does not guarantee correct
  table associations or relationship extraction.
- Evaluation metrics differ across documents.
- No corpus-wide accuracy score is claimed.
- Automated information extraction remains unevaluated.
- Final PDF extraction architecture remains undecided.

### Next Step

Evaluate whether a minimal native reading-order
correction can improve information extraction
without corrupting previously correct values.

### References

- experiments/exp_001/doc_04_evaluation.md
- experiments/exp_001/doc_06_evaluation.md
- experiments/exp_001/doc_08_evaluation.md
- experiments/exp_001/doc_15_evaluation.md