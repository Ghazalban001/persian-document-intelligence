# EXP-001 — doc_15 Evaluation

## Objective and scope

Compare existing Native Normalized and OCR outputs against 22 selected
reference facts from two pages. This is a manual text-preservation
assessment, not an automated information extraction benchmark.

## Matching rules

- Score the 19 non-relationship facts separately from the 3 relationships.
- Allow Unicode and Persian/Arabic character normalization, digit conversion,
  spacing and unambiguous numeric separators. Do not repair digit errors
  or reorder date components. Interpret monetary scales only when supported
  by the source text.
- A value-presence match requires the correct value to be visible in its
  annotated page and evidence region. It does not prove correct field or
  table-cell association. Repeated identical amounts are not independent
  proof of their respective field labels.
- Missing, incorrect and ambiguous values do not count as matches.
  All 19 reference values are marked verified in the supplied annotation.
- Assess manual relationship recoverability separately, allowing evidence
  on either page and explicitly recording page-local losses.

## Results by fact

| Fact | Reference field | Native Normalized | OCR |
|---|---|---|---|
| f001 | Issuer name | Present | Present |
| f002 | Fiscal year end | Present | Date component order differs |
| f003 | Meeting date | Present | Present |
| f004 | Shareholder 1 name | Present | Present |
| f005 | Shareholder 1 share count | Present | Not recoverable from row |
| f006 | Shareholder 1 percentage | Present | Not recoverable from row |
| f007 | Shareholder 1 relationship | Manually recoverable | Ambiguous |
| f008 | Shareholder 2 name | Present | Present |
| f009 | Shareholder 2 share count | Present | Not recoverable from row |
| f010 | Shareholder 2 percentage | Present | Not recoverable from row |
| f011 | Shareholder 2 relationship | Manually recoverable | Ambiguous |
| f012 | Total shares (page 1) | Present | Missing |
| f013 | Meeting chair name (page 1) | Present | Missing locally; recovered on page 2 |
| f014 | Meeting chair relationship | Manually recoverable | Manually recoverable on page 2 only |
| f015 | Registered share count (page 2 table) | Present | Missing from table |
| f016 | Nominal share value (page 2 table) | Present | Missing from table; recoverable from prose |
| f017 | Registered capital (page 2 table) | Present | Missing from table |
| f018 | Retained earnings funding | Present; column association uncertain | Missing from table |
| f019 | Capital increase amount | Present; column association uncertain | Missing from table |
| f020 | Capital increase percentage | Present; column association not validated | Missing from table |
| f021 | Approved post-increase capital | Present | Incorrect (10x) |
| f022 | Approved post-increase share count | Present | Present |

## Metrics

| Metric | Native Normalized | OCR |
|---|---:|---:|
| Page 1 reference-region value presence | 11/11 | 4/11 |
| Page 2 reference-region value presence | 8/8 | 1/8 |
| Total reference-region value presence | 19/19 (100%) | 5/19 (26.3%) |
| Correctly recoverable selected shareholder row values (manual; two counts and two percentages) | 4/4 | 0/4 |
| Document-level manually recoverable relationships | 3/3 | 1/3 |

Value presence is the number of reference values visible in their annotated
region divided by the number of verifiable selected reference values.
The row metric counts correct values manually attributable to the selected
shareholder, divided by four reference row values. The relationship metric
counts manually recoverable reference relationships anywhere in the document,
divided by three. Two OCR shareholder relationships remain ambiguous; the
meeting chair relationship is absent on page 1 but recoverable on page 2.
No reference fact is excluded as unverifiable under the supplied annotation.
These scores do not establish automated field assignment or extraction precision.

## Critical financial error

The reference approved capital is 5,000 billion IRR. Native preserves this
value, whereas OCR reports 50,000 billion IRR. OCR also reports pre-increase
capital as 40,000 rather than 4,000 billion IRR. Five billion shares at 1,000
IRR each imply 5 trillion IRR, inconsistent with the OCR approved capital.
However, the ratio of the two erroneous OCR capital amounts still implies a
25% increase. Cross-field checks can flag inconsistencies but cannot uniquely
identify or automatically correct the erroneous field.

## Engineering decision and limitations

- Preserve native text; do not replace it unconditionally with OCR.
- Preserve numeric units, source regions, and the distinction between
  registered and approved capital. Validate row and column associations.
- Consider simple cross-field checks for explicitly related financial facts.
  Flag conflicts rather than silently correcting them.
- The flattened native table does not prove correct column reconstruction;
  identical repeated amounts may be associated with different fields.
- The precise cause of OCR errors is untested. No new OCR experiment was run.
- Results cover selected facts only, not the entire document or corpus.
  The final PDF strategy and automated extraction remain unevaluated.

## Evidence

- Ground truth: experiments/exp_001/doc_15.json
- Existing experiment log: pdf_experiment_results.txt, doc_15 pages 1–2.
- Manual comparison of recorded outputs; no production code changes.
