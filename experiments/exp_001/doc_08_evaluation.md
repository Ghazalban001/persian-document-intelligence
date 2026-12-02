# EXP-001 — doc_08 Evaluation

## Objective

Evaluate information preservation on a scanned PDF against 17 manually reviewed reference facts: 16 independent values and one relationship.

## Method

Compare existing native and OCR outputs with doc_08.json. Normalize digit scripts, equivalent Persian/Arabic letters, whitespace, and valid date formatting only. Do not repair incorrect digits or infer missing values. Both native outputs are empty.

## Results

| Field | Native | OCR |
|---|---|---|
| Organization name (company) | Missing | Correct |
| Registration number | Missing | Correct |
| National ID | Missing | Correct |
| Securities and Exchange Organization | Missing | Correct |
| Iran Zamin Bank | Missing | Correct |
| Document receipt date | Missing | Incorrect |
| Issue date | Missing | Incorrect |
| Board meeting date | Missing | Correct |
| Extraordinary general meeting date | Missing | Correct |
| Regulatory approval date | Missing | Incomplete |
| Payment certificate date | Missing | Correct |
| Capital before increase | Missing | Correct |
| Capital after increase | Missing | Correct |
| Share count | Missing | Incorrect |
| Share nominal value | Missing | Correct |
| Payment amount | Missing | Correct |
| Bank certificate relationship | Missing | Manually recoverable |

## Metrics

- Value exact match (correct values / 16 reference values): Native 0/16 (0%); OCR 12/16 (75%).
- Organization names: Native 0/3; OCR 3/3.
- Identifiers and registration number: Native 0/2; OCR 2/2.
- Dates: Native 0/6; OCR 3/6.
- Financial and share numeric values: Native 0/5; OCR 4/5.
- Manually recoverable relationships: Native 0/1; OCR 1/1.
- OCR value errors: three incorrect values and one incomplete value.
- Unverifiable reference values in the selected set: 0.

## Findings

- Native extraction recovered no text from this page.
- OCR recovered useful information but introduced date and share-count errors.
- Receipt date: reference 1399/12/23; OCR 1399/13/23.
- Issue date: reference 1400/01/29; OCR 1400/011/29 (invalid format and incorrect month).
- Regulatory approval date: incomplete in OCR.
- Share count: reference 2380000000; OCR 22380000000.
- The reference share count multiplied by the nominal share value (1000 IRR) equals the reported final capital (2380000000000 IRR); the OCR share count fails this check.

## Engineering Decision

OCR is useful as a fallback for this empty native page. Preserve raw outputs. Consider cross-field validation for detecting financial inconsistencies; flag conflicts rather than automatically changing values. No additional OCR preprocessing experiment is required at this stage.

## Limitations

Results apply to this page and selected reference facts only. Relationship recoverability is a manual assessment, not automated relationship extraction accuracy. Precision, corpus-wide performance, and the final PDF extraction architecture remain unvalidated. Cross-field consistency does not prove which value is correct.

## Next Step

Evaluate doc_15, including both pages and monetary discrepancies, before comparing extraction strategies.
