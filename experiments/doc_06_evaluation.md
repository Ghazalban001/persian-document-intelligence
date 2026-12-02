# EXP-001 — doc_06 Evaluation

## Objective

Evaluate information preservation in native PDF extraction
and OCR against manually verified ground truth.

## Results

| Field | Native Normalized | OCR |
|---|---|---|
| Organization name | Incorrect order | Correct |
| Person name | Incorrect order | Missing |
| National code | Correct | Missing |
| Meeting date | Correct | Correct |
| Relationship | Recoverable | Missing |

## Metrics

- Native value exact match: 2/4 (50%).
- OCR value exact match: 2/4 (50%).
- Native identifier exact match: 1/1.
- OCR identifier exact match: 0/1.
- Manually recoverable relationships: Native 1/1, OCR 0/1.

## Findings

- Native extraction preserves identifiers but reverses word order.
- OCR improves reading order but omits the CEO data row.
- Normalization alone does not resolve reading-order errors.
- Readability does not guarantee information preservation.

## Engineering Decision

Retain both methods as experimental candidates.
Do not replace native extraction with OCR unconditionally.

## Limitations

Results apply only to doc_06.pdf.
Table boundaries and automated relationship extraction
have not been validated.

## Next Step

Continue ground truth evaluation on the remaining
selected documents before selecting the PDF strategy.