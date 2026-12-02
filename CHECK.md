# Extraction Evaluation Report

## 1. Evaluation Scope

This report documents the observed performance of
the current experimental extraction pipeline.

The corpus contains 20 Persian documents.
Detailed reference-based evaluation was completed
for four selected PDF documents.

Full manual verification of all 20 documents
remains incomplete.

## 2. Unit Tests

- Total tests: 28
- Passed: 28
- Failed: 0
- Document Loader tests: 8/8
- PDF Analyzer tests: 20/20

These tests do not establish entity extraction
or relationship accuracy.

## 3. Document-Level Results

The following counts represent extraction candidates,
not verified entities.

| Document | Loaded records | Organisations | People | Dates | Amounts |
|---|---:|---:|---:|---:|---:|
| doc_01.docx | 20 | 20 | 8 | 0 | 0 |
| doc_02.txt | 3 | 10 | 2 | 2 | 0 |
| doc_03.xls | 146 | 0 | 24 | 0 | 0 |
| doc_04.pdf | 1 | 0 | 0 | 0 | 0 |
| doc_05.txt | 3 | 0 | 0 | 1 | 0 |
| doc_06.pdf | 1 | 0 | 0 | 0 | 0 |
| doc_07.txt | 3 | 3 | 0 | 3 | 0 |
| doc_08.pdf | 0 | 0 | 0 | 0 | 0 |
| doc_09.pdf | 1 | 0 | 0 | 0 | 0 |
| doc_10.txt | 3 | 0 | 0 | 2 | 0 |
| doc_11.txt | 3 | 7 | 0 | 2 | 0 |
| doc_12.pdf | 1 | 0 | 0 | 0 | 0 |
| doc_13.pdf | 1 | 0 | 0 | 0 | 0 |
| doc_14.pdf | 1 | 0 | 0 | 0 | 0 |
| doc_15.pdf | 2 | 6 | 18 | 3 | 0 |
| doc_16.pdf | 1 | 0 | 0 | 0 | 0 |
| doc_17.pdf | 1 | 0 | 0 | 0 | 0 |
| doc_18.txt | 3 | 4 | 0 | 2 | 0 |
| doc_19.txt | 3 | 6 | 0 | 2 | 0 |
| doc_20.txt | 3 | 7 | 0 | 2 | 0 |
| TOTAL | 200 | 63 | 52 | 19 | 0 |

## 4. Reference-Based Evaluation

| Document | Reference content | Current pipeline findings |
|---|---|---|
| doc_04 | Organisation names, dates, capital values | All selected facts missed |
| doc_06 | Company, CEO, identifier, meeting date and role | All selected facts missed |
| doc_08 | Company identifiers, dates and financial values | No text recovered by the main loader |
| doc_15 | Shareholders, meeting roles, dates and financial values | Entity candidates recovered; amounts missed; exact entity accuracy unverified |

Full fact-level comparison for the remaining
16 documents was not completed.

### EXP-001: Native Extraction vs OCR

- Four documents and five pages evaluated.
- 52 selected reference facts.
- Native extraction preserved important numeric values.
- OCR recovered scanned text but introduced recognition
  errors and omitted some identities.
- Financial consistency checks exposed OCR errors.

### EXP-002: Persian Reading Order

- doc_04 improved from 5/8 to 8/8 selected values.
- doc_06 remained at 2/4 selected values.
- doc_15 remained unchanged.
- Numeric sequences were preserved on 4/4 tested pages.

These experiments were conducted independently
of the main extraction pipeline.

Detailed evidence is available in:

- experiments/exp_001/
- experiments/exp_002/

## 5. SQLite Inspection

The existing database snapshot contained:

| Table | Stored records |
|---|---:|
| organisations | 21 |
| people | 19 |
| relationships | 0 |

Database connection and SELECT queries were successful.

The stored counts do not represent verified entities.
The database snapshot and current extraction counts
were inspected separately.

## 6. Three Observed Extraction Errors

| Incorrect value | Assigned type | Reason |
|---|---|---|
| عام | Organisation | Keyword proximity without entity boundaries |
| این | Organisation | Common word incorrectly classified as an entity |
| پتروشیمی | Person | Context-insensitive classification |

These errors demonstrate the limitations of
token-level keyword matching.

## 7. Additional Findings

- The date pattern does not reliably capture
  year-first Persian dates.
- No financial amounts were recovered by the
  current entity extractor.
- The relationship table is empty.
- Co-occurrence does not establish a valid relationship.
- Missing source locations may cause relationship
  inserts to be silently ignored.
- Existing JSON outputs contain 190 untyped
  text records across 10 documents.
- Typed JSON output generation and complete
  pipeline reproducibility remain unverified.
- Identifier-based entity resolution and
  idempotency remain unverified.

## 8. Conclusion

The current submission is a partial prototype.

Document loading, PDF analysis, experimental
extraction, and SQLite inspection were implemented.

Reliable entity extraction, relationship extraction,
financial extraction, and full corpus validation
remain incomplete.

Corpus-wide precision, recall and F1 scores
are not reported because comprehensive reference
annotations are unavailable.