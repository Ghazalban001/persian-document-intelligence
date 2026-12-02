# Data & AI Engineer Assessment

## Project Overview

A document processing and information extraction pipeline
for Persian corporate and official documents.

The project aims to extract entities and relationships
while preserving data provenance and ensuring data quality.

## Current Progress

- [x] Corpus analysis
- [x] TXT Loader
- [x] DOCX Loader
- [x] HTML/XLS Loader
- [x] Initial PDF Loader
- [ ] PDF extraction quality improvement
- [ ] OCR
- [ ] Data normalization
- [ ] Entity extraction
- [ ] Entity resolution
- [ ] SQLite storage
- [ ] Evaluation and reporting

## Known Limitations

- Initial inspection revealed Persian text ordering and
  Unicode issues in 7 of 10 PDF documents.
- Two PDF documents produced relatively readable text,
  but their layout requires further validation.
- The scanned document (doc_08.pdf) requires OCR.
- Alternative PDF extraction methods will be evaluated
  before proceeding to entity extraction.
