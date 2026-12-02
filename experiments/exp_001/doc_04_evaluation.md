# EXP-001 — doc_04 Evaluation

## Objective

Evaluate Persian reading order and information
preservation against manually verified ground truth.

## Results

| Field | Native Normalized | OCR |
|---|---|---|
| Organization 1 | Incorrect order | Correct |
| Organization 2 | Incorrect order | Incorrect spelling |
| Organization 3 | Incorrect order | Correct |
| Registered capital | Correct | Incorrect |
| Unregistered capital | Correct | Missing |
| Fiscal year end | Correct | Correct |
| Change date | Correct | Incomplete |
| Previous notice date | Correct | Incomplete |

## Metrics

- Native value exact match: 5/8 (62.5%).
- OCR value exact match: 3/8 (37.5%).
- Organization names: Native 0/3, OCR 2/3.
- Capital numeric values: Native 2/2, OCR 0/2.
- Dates: Native 3/3, OCR 1/3.

## Findings

- Native extraction preserves numbers and dates
  but reverses Persian organization names.
- OCR improves reading order but loses financial
  values and introduces recognition errors.
- Unicode normalization alone does not resolve
  reading-order problems.

## Engineering Decision

Reject unconditional replacement of native text with OCR.
Keep both methods as experimental candidates.

## Limitations

- Results apply only to doc_04.pdf.
- Currency and scale are unspecified.
- Financial relationships remain unscored.
- Automated entity extraction and table associations
  have not been validated.

## Next Step

Evaluate the remaining selected documents before
selecting the final PDF extraction strategy.