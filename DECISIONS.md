# Engineering Decision Log

## Decision 01 — Hybrid Information Extraction

**Date:** 2026-12-01

**Status:** Proposed, not yet tested.

### Problem

The corpus contains Persian corporate documents with both predictable patterns and complex semantic relationships.

### Alternatives Considered

- Rule-based extraction using Regex.
- LLM-based extraction.
- Hybrid extraction combining Regex and LLM.

### Decision

Use a hybrid approach combining Regex and LLM-based extraction.

### Rationale

Regex is suitable for structured patterns such as national identifiers, registration numbers, dates, and candidate financial amounts. LLMs are suitable for extracting organization names, person names, roles, and contextual relationships.

Combining these methods is intended to improve extraction reliability while reducing unsupported outputs.

### Risks and Limitations

- Inconsistent document formatting.
- Incorrect or unsupported LLM outputs.
- Missing entities and relationships.
- Increased implementation complexity.

### Validation Plan

Compare extracted information against manually reviewed source documents and verify that each extracted fact has supporting evidence.



---



## Decision 02 — Dual-Layer Storage

**Date:** 2026-12-01

**Status:** Proposed, not yet tested.

### Problem

Extracted information must remain traceable while supporting structured queries and cross-document analysis.

### Alternatives Considered

- JSON-only storage.
- SQLite-only storage.
- Dual-layer storage using JSON and SQLite.

### Decision

Store raw extraction results in JSON and validated, normalized, and resolved information in SQLite.

### Rationale

JSON preserves original extracted values, supporting evidence, and source locations. SQLite supports structured queries, relational integrity, and duplicate prevention.

Separating these layers allows extraction errors to be investigated and data processing decisions to be revised without altering the original evidence.

### Risks and Limitations

- Additional storage and processing complexity.
- Potential inconsistencies between JSON and SQLite outputs.
- Incorrect mapping of raw extractions to structured records.

### Validation Plan

Verify that structured records can be traced back to their original JSON extractions and source documents. Confirm that rejected or invalid extractions remain available for inspection.


---

## Decision 02 — Dual-Layer Storage

**Date:** 2026-12-01

**Status:** Proposed, not yet tested.

### Problem

Extracted information must remain traceable while supporting structured queries and cross-document analysis.

### Alternatives Considered

- JSON-only storage.
- SQLite-only storage.
- Dual-layer storage using JSON and SQLite.

### Decision

Store raw extraction results in JSON and validated, normalized, and resolved information in SQLite.

### Rationale

JSON preserves original extracted values, supporting evidence, and source locations. SQLite supports structured queries, relational integrity, and duplicate prevention.

Separating these layers allows extraction errors to be investigated and data processing decisions to be revised without altering the original evidence.

### Risks and Limitations

- Additional storage and processing complexity.
- Potential inconsistencies between JSON and SQLite outputs.
- Incorrect mapping of raw extractions to structured records.

### Validation Plan

Verify that structured records can be traced back to their original JSON extractions and source documents. Confirm that rejected or invalid extractions remain available for inspection.

---

## Decision 03 — Relational Database Design

**Date:** 2026-12-01

**Status:** Proposed, not yet tested.

### Problem

People and organizations appear across multiple documents and may have different roles and relationships over time. Storing all information in a single table can introduce unnecessary duplication and inconsistencies.

### Alternatives Considered

- A single flat table.
- A normalized relational database design.

### Decision

Use a normalized relational database design in SQLite, with separate tables for people, organizations, and relationships.

Use primary keys and foreign keys to connect records and preserve relationship history, dates, and source evidence.

### Rationale

This design reduces unnecessary data duplication, improves data consistency, and supports many-to-many relationships.

It also enables cross-document queries, such as identifying people associated with multiple organizations.

### Risks and Limitations

- Increased database design complexity.
- Additional SQL joins for some queries.
- Incorrect entity resolution may cause false merges.
- Missing identifiers may make entity matching difficult.

### Validation Plan

Verify that confirmed duplicate entities are represented by a single record, relationships reference valid entities, historical relationships remain available, and cross-document queries return manually verified results.

---

## Decision 04 — Data Provenance

**Date:** 2026-12-01

**Status:** Proposed, not yet tested.

### Problem

Extracted information must be verifiable against the original documents, especially when using LLM-based extraction.

### Alternatives Considered

- Store extracted values without source information.
- Store extracted values with source file names.
- Store extracted values with source files, supporting text, and source locations.

### Decision

Preserve data provenance for each extracted fact using:

- source_file
- source_text
- source_location

Maintain links between structured database records and their supporting extraction evidence.

### Rationale

Data provenance improves traceability, supports human verification, helps identify unsupported LLM outputs, and makes extraction errors easier to investigate.

Preserving original evidence also allows extraction and entity resolution decisions to be reviewed without modifying the source information.

### Risks and Limitations

- Increased storage requirements.
- Difficulty locating information in complex tables and scanned documents.
- Text normalization may affect character offsets.
- Supporting text alone does not guarantee extraction accuracy.

### Validation Plan

Manually verify that extracted facts can be traced back to their original documents and that the supporting evidence matches the extracted information.


---

## Decision 05 — Entity Resolution

**Date:** 2026-12-01

**Status:** Proposed, not yet tested.

### Problem

The same person or organization may appear across multiple documents with different spellings, historical names, legal forms, or missing identifiers.

### Alternatives Considered

- Exact name matching.
- Identifier-based matching.
- Fuzzy name matching.
- Contextual matching.
- Hybrid entity resolution.

### Decision

Use a hybrid entity resolution approach, prioritizing validated national identifiers.

When identifiers are unavailable, compare normalized names and contextual evidence. Keep uncertain matches separate until sufficient evidence is available.

Preserve original names, historical aliases, relationship history, and supporting evidence.

### Rationale

Identifier-based matching provides strong identity evidence, while name normalization and contextual matching help resolve entities with incomplete information.

A conservative matching strategy reduces the risk of false merges and incorrect relationship attribution.

### Risks and Limitations

- Missing or incorrectly extracted identifiers.
- Similar names belonging to different entities.
- False merges and false splits.
- Historical changes in company names and legal forms.

### Validation Plan

Manually verify confirmed and uncertain entity matches using source documents. Test cases involving identical identifiers, missing identifiers, conflicting identifiers, and historical name variations.


---

## Decision 06 — Data Normalization

**Date:** 2026-12-01

**Status:** Proposed, not yet tested.

### Problem

The corpus contains inconsistent Persian characters, spacing, digit formats, dates, financial units, and role descriptions.

### Alternatives Considered

- Process extracted values without normalization.
- Normalize extracted values while preserving original evidence.

### Decision

Apply data normalization to a working copy of the extracted information while preserving original values and supporting evidence.

Normalize Persian characters, whitespace, digits, dates, identifiers, financial units, and role descriptions.

Preserve unknown or ambiguous values without unsupported assumptions.

### Rationale

Normalization improves data consistency, facilitates entity matching, reduces unnecessary duplication, and supports reliable database queries.

### Risks and Limitations

- Aggressive normalization may remove meaningful information.
- Incorrect financial unit conversion may produce inaccurate amounts.
- Ambiguous dates may be interpreted incorrectly.
- Text normalization may affect source offsets.
- Similar normalized names may belong to different entities.

### Validation Plan

Test normalization rules using real examples from the corpus. Verify that original values remain available and that normalization preserves the intended meaning of the extracted information.


---

## Decision 07 — Data Validation

**Date:** 2026-12-01

**Status:** Proposed, not yet tested.

### Problem

Extracted information may contain invalid identifiers, incorrect dates, ambiguous financial units, and unsupported relationships.

### Alternatives Considered

- Store extracted information without validation.
- Validate information before structured storage.

### Decision

Apply rule-based and evidence-based validation before storing extracted facts in SQLite.

Validate identifiers, dates, financial amounts, and relationships using appropriate rules and supporting evidence.

Classify extraction results as valid, invalid, or uncertain. Preserve rejected and uncertain values in JSON with their validation status and rejection reasons.

### Rationale

Validation improves data quality, reduces the risk of unsupported information entering the database, and supports transparent error analysis.

### Risks and Limitations

- Strict validation rules may reject correct information.
- Valid identifiers do not necessarily confirm entity ownership.
- Complex relationships may require human verification.
- Incomplete source information may prevent definitive validation.

### Validation Plan

Test validation rules using valid, invalid, missing, and ambiguous values from the corpus. Verify that rejected information remains traceable and that unsupported facts are not stored as confirmed records.


---

## Decision 09 — Error Handling and Logging

**Date:** 2026-12-01

**Status:** Proposed, not yet tested.

### Problem

The corpus contains heterogeneous file formats, scanned documents, inconsistent data, and potentially unsupported extraction results. Processing failures may interrupt the pipeline or cause silent data loss.

### Alternatives Considered

- Stop the pipeline when an error occurs.
- Ignore processing errors.
- Handle recoverable errors and maintain structured logs.

### Decision

Implement controlled error handling and structured logging throughout the pipeline.

Handle recoverable document-level failures without interrupting the processing of other documents. Use appropriate fallback methods where available.

Record file names, processing stages, timestamps, error types, error messages, and processing statuses.

Stop processing when critical failures threaten data integrity. Avoid recording sensitive information unnecessarily.

### Rationale

Error handling improves pipeline robustness, while logging supports debugging, transparency, and reproducibility.

Recording processing failures prevents silent data loss and enables accurate reporting of incomplete results.

### Risks and Limitations

- Excessive logging may increase storage requirements.
- Incorrect exception handling may hide important failures.
- Logs may expose sensitive information.
- Fallback methods may produce inaccurate results.

### Validation Plan

Test the pipeline using unsupported files, missing text layers, invalid extraction results, and simulated processing failures.

Verify that recoverable errors are logged, unaffected documents continue processing, and critical database failures do not leave inconsistent records.


---

## Decision 10 — Evaluation Strategy

**Date:** 2026-12-01

**Status:** Proposed, not yet tested.

### Problem

Successful pipeline execution does not guarantee accurate entity extraction, relationship extraction, or entity resolution.

### Alternatives Considered

- Evaluate successful program execution only.
- Perform manual verification only.
- Combine manual verification with quantitative evaluation metrics.

### Decision

Evaluate extraction results using manually reviewed source documents as reference data.

Measure Precision, Recall, and F1-Score for relevant extraction categories.

Evaluate entity resolution, relationship accuracy, provenance, database integrity, and idempotency separately.

Document correct, incorrect, and missed extractions, processing failures, and limitations in CHECK.md.

### Rationale

Combining quantitative metrics with manual verification provides a more reliable understanding of extraction quality and helps identify specific failure patterns.

### Risks and Limitations

- Manual reference data may contain errors.
- Human verification requires time.
- Aggregate metrics may hide category-specific weaknesses.
- Ambiguous source information may prevent definitive evaluation.

### Validation Plan

Compare extracted facts against manually verified references for each document.

Define consistent matching and counting rules, calculate evaluation metrics, investigate extraction errors, and document limitations without overstating system performance.

