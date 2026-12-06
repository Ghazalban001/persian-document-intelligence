# Extraction Evaluation Report

## 1. Evaluation Scope

This report documents the verified output of the completed pipeline (`python run.py corpus/`) across all 20 Persian documents in `corpus/`, comparing ground-truth document contents against raw JSON extractions (`output/*.json`) and the de-duplicated SQLite database (`pipeline.db`).

## 2. Unit & Integration Tests

- Total tests: 34 (`python -m pytest -v`)
- Passed: 34 / Failed: 0
- Document Loader tests: 8/8
- PDF Analyzer tests: 20/20
- End-to-End Pipeline, Normalization, & Idempotency tests: 6/6

## 3. Document-by-Document Verification (All 20 Documents)

| Document | Actual Content (Manual Review) | Program Output (Raw Counts) | Missed / Incorrect / Notes |
|---|---|---|---|
| `doc_01.docx` | Lease bond issuance notice for **گروه پتروشیمی تابان فردا** via **واسط مالی شهریور پنجم**; 25,000,000M IRR; underlying shares **صنایع پتروشیمی خلیج فارس**; guarantor **بانک تجارت**; auditor **حافظ گام**; underwriters & market makers (**تأمین سرمایه کاردان**, **تأمین سرمایه سپهر**, **صندوق کاردان**); sales agent **کارگزاری بانک تجارت**; payment agent **سپرده گذاری مرکزی**. | org=12, person=0, date=0, amount=4, rel=11 | All 11 org-to-org roles and bond amounts extracted. Month-year `آذرماه 1384` (no day) not captured as `YYYY/MM/DD`. |
| `doc_02.txt` | Gazette notice for **کارگزاری توسعه معاملات کیان** (NID `10101548510`, Reg `111128`); 3 board members (**مونا حاجی علی اصغر**, **محمد رضا دم ثنا** rep. **گروه مالی کیان**, **امیر وفایی** rep. **گروه مالی گسترش سرمایه کیان**); dates `31/01/1402`, `09/02/1402`, `21/08/1403`, `1402/03/08`. | org=4, person=3, date=4, amount=0, rel=3 | All 3 people, 3 relationships, 4 dates, and primary/represented orgs extracted. |
| `doc_03.xls` | Codal HTML financial statements (balance sheet, income statement, cash flows, investments) for periods ending `1405/06/31`, `1404/06/31`, `1404/12/29`, `1405/12/29`. **No company or person name in file.** | org=0, person=0, date=16, amount=21, rel=0 | Correctly flagged as `unattributed` in `documents` table; key financial totals and dates extracted. |
| `doc_04.pdf` | Codal disclosure for **گروه پتروشیمی تابان فردا** (`تابان`); registered capital `300,000,000`; dates `1406/02/31`, `1405/08/24`, `1405/08/18`; mentions **پترو پالایش کنگان** and **ملی نفت کش ایران**. | org=5, person=0, date=3, amount=0, rel=0 | Primary org and mentioned orgs + 3 dates extracted. `300000000` lacks an explicit currency unit in the PDF cell so it was not captured as an amount. |
| `doc_05.txt` | Gazette notice for **نیرو گستران پارمیدا** (NID `10380485509`, Reg `33371`); 3 board members (**علی رمضانی خوزستانی**, **حامد مهذب رحیم زاده**, **علیرضا سرخوش**); dates `20/10/1401`, `1401/12/10`. (Standalone/unconnected company.) | org=1, person=3, date=2, amount=0, rel=3 | Fully extracted. |
| `doc_06.pdf` | Codal CEO appointment for **پخش دارویی اکسیر** (`داکسیر`); CEO **محمدمهدی رمضانی پور** (`0010104623`); date `1403/10/22`. (Standalone/unconnected company.) | org=1, person=1, date=1, amount=0, rel=1 | Fully extracted via RTL table reconstruction. |
| `doc_07.txt` | Gazette notice for **کارگزاری بورس آثل** (NID `10101548510`, Reg `111128` — historical name of **کیان**); auditors **آرمان راه برد** (`10100643383`) & **آرمان نوین رسیدگی** (`10103013428`); dates `23/10/1394`, `25/11/94`, `31/6/94`, `1395/02/04`. | org=4, person=0, date=4, amount=0, rel=2 | Merged with `کیان` on NID `10101548510`; both auditor relationships extracted. |
| `doc_08.pdf` | Scanned Gazette PDF for **توسعه اقتصادی آرین** (NID `10320504669`, Reg `399331`); capital increase `1,400B -> 2,380B` IRR; dates in `1399`–`1400`. | org=2, person=0, date=4, amount=0, rel=0 | OCR (`fas+eng`) recovered org, NID, reg no, and 4 dates. Amounts missed because Tesseract OCR rendered `ریال` as `JL,` / `Jl,`. |
| `doc_09.pdf` | Codal board composition for **تأمین سرمایه کاردان** (`تکاردان`); 7 legal board members & 7 representative people; dates `1403/04/24`, `1404/07/01`. | org=8, person=7, date=2, amount=0, rel=14 | All 7 legal members, 7 people, and 14 relationships (7 person-org + 7 org-org) extracted. |
| `doc_10.txt` | Gazette notice for **کارگزاری بورس اثل** (NID `10101548510`, Reg `111128`); auditors **هشیار ممیز** (`10100439645`) & **مظفر شفیعی** (`1260776471`); dates `28/10/92`, `31/6/92`, `1393/04/31`. | org=2, person=1, date=3, amount=0, rel=2 | Merged with `کیان` on NID `10101548510`; both auditors extracted. |
| `doc_11.txt` | Gazette notice for **سرمایه گذاری آتیه اندیشان مس** (NID `10102835234`, Reg `242818`); capital increase `3000B -> 4000B` IRR (`4B` shares @ `1000` IRR); dates `27/11/1399`, `5/12/99`, `1400/01/19`. | org=2, person=0, date=3, amount=3, rel=0 | Fully extracted. |
| `doc_12.pdf` | Updated Codal disclosure for **گروه پتروشیمی تابان فردا** (`تابان`); dates `1406/02/31`, `1405/08/24`; mentions **پترو پالایش کنگان** & **ملی نفت کش ایران**. | org=5, person=0, date=3, amount=0, rel=0 | Orgs and dates extracted; same unitless `300000000` capital note as `doc_04.pdf`. |
| `doc_13.pdf` | Codal AGM invitation for **کارگزاری توسعه معاملات کیان** (NID `10101548510`); dates `1401/12/29`, `1402/03/23`, `1402/03/13`. | org=1, person=0, date=4, amount=0, rel=0 | Ligature `معاملت` normalized to `معاملات` and merged on NID `10101548510`. |
| `doc_14.pdf` | Earlier Codal board composition for **تأمین سرمایه کاردان** (`تکاردان`); 7 legal board members & 7 representative people (incl. **منصور سلطانی**); dates `1401/02/21`, `1402/11/14`. | org=8, person=1, date=2, amount=0, rel=8 | All 7 legal orgs extracted, but 6 of 7 people missed in table parser because their national codes were omitted in the source PDF (`نماینده فاقد` / blank column). |
| `doc_15.pdf` | Codal EGM summary (2 pages) for **سرمایه گذاری آتیه اندیشان مس** (`وندیش`); 6 corporate shareholders, 4 presidium members, capital increase `4000B -> 5000B` IRR. | org=7, person=0, date=7, amount=8, rel=6 | All 6 corporate shareholders and capital amounts extracted. Presidium members on page 2 were missed because `page:2` RTL line reconstruction separated their national codes from their names. |
| `doc_16.pdf` | Codal CEO appointment for **گروه پتروشیمی تابان فردا** (`تابان`); CEO **امیر قرنلی** (`0074788892`); date `1403/05/13`. | org=1, person=1, date=1, amount=0, rel=1 | Fully extracted. |
| `doc_17.pdf` | Codal capital increase registration for **تأمین سرمایه کاردان** (`تکاردان`); `25,000,000 -> 30,000,000`M IRR (`5,000,000`M IRR from retained earnings); dates `1403/08/26`, `1403/09/19`, `1403/11/01`. | org=1, person=0, date=3, amount=0, rel=0 | Org and 3 dates extracted; amounts missed due to RTL word-ordering (`ریال میلیون 30,000,000 مبلغ`). |
| `doc_18.txt` | Gazette notice for **تأمین سرمایه کاردان** (NID `14003835315`, Reg `448271`); auditors **بیات رایان** (`10100168482`) & **آزمون پرداز ایران مشهود** (`10861687625`); dates `02/03/1398`, `16/04/98`, `29/12/1397`, `1399/01/06`. | org=4, person=0, date=4, amount=0, rel=2 | Fully extracted. |
| `doc_19.txt` | Gazette notice for **تأمین سرمایه کاردان** (NID `14003835315`, Reg `448271`); 5 board members (**منصور سلطانی** `0035385121`, **مریم ابراهیمی**, **بهرنگ اسدی**, **کیومرث شریفی**, **یوسف علی شریفی**); dates `22/02/1398`, `19/11/98`, `1399/01/06`. | org=2, person=5, date=3, amount=0, rel=5 | All 5 people and 5 relationships extracted; `منصور سلطانی` linked across `تأمین سرمایه کاردان` and `آتیه اندیشان مس`. |
| `doc_20.txt` | Gazette notice for **سرمایه گذاری آتیه اندیشان مس** (NID `10102835234`, Reg `242818`); 5 board members (**محمد جواد شیخ**, **آرمان اسدی**, **محمود خاقانی**, **فرهاد زمانی**, **منصور سلطانی** `0035385121`); dates `5/09/1392`, `17/02/1393`, `1393/04/16`. | org=7, person=5, date=3, amount=0, rel=5 | All 5 people, represented orgs, and 5 relationships extracted. |

### Totals by Entity Type (Raw JSON vs. De-duplicated SQLite)

| Entity Type | Raw Extractions (`output/*.json`) | De-duplicated SQLite (`pipeline.db`) |
|---|---:|---:|
| `organisation` | 77 | 43 (73 aliases) |
| `person` | 27 | 24 |
| `date` | 72 | 70 |
| `amount` | 36 | 30 |
| `relationship` | 63 | 63 |

## 4. Key Cross-Document Findings (SQLite Queries)

- **Person appearing in more than one organisation:** `منصور سلطانی` (`0035385121`) appears in both `شرکت تامین سرمایه کاردان (سهامی عام)` (`doc_19.txt`) and `شرکت سرمایه گذاری آتیه اندیشان مس` (`doc_20.txt`).
- **Historical company name resolution:** `شرکت کارگزاری بورس آثل` (`doc_07.txt`, `doc_10.txt`) and `شرکت کارگزاری توسعه معاملات کیان` (`doc_02.txt`, `doc_13.pdf`) merge into one organisation row keyed on National ID `10101548510`, with all 3 spelling/name variants preserved in `organisation_aliases`.
- **Unattributed document:** `doc_03.xls` contains financial statements with no named company or person and is recorded with `status = 'unattributed'`.

## 5. Three Observed Extraction Errors (with Reasons)

The baseline token-level extractor in the initial prototype produced the following errors (resolved in the current structured extractor, and documented here as required):

| Incorrect Value | Assigned Type | Reason for Failure |
|---|---|---|
| `عام` | `organisation` | Token-level keyword proximity matched the legal form adjective `عام` next to `سهامی` without phrase boundaries. |
| `این` | `organisation` | Common Persian demonstrative pronoun appeared within 15 characters of `شرکت` and was misclassified as an entity. |
| `پتروشیمی` | `person` | Context-insensitive window matching classified a corporate sector noun as a person name. |

Additionally, in the current pipeline, three remaining extraction limitations are observed:
1. **`doc_08.pdf` amounts missed:** Tesseract OCR rendered `ریال` as `JL,` / `Jl,`, causing regex amount matching to skip the capital increase values (`1,400B -> 2,380B`).
2. **`doc_14.pdf` 6/7 people missed in table:** The PDF table omits 10-digit national codes for 6 of the 7 representatives, so the national-code-anchored table rule only extracted the 1 row that included a national code (`حسین بهادری جهرمی`).
3. **`doc_15.pdf` page-2 presidium people missed:** On page 2 of `doc_15.pdf`, visual-LTR line splitting separated 10-digit national codes from their adjacent person names.
