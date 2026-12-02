
Loading older messages…
کدوم کد
همین کد زیر را باید داخل فایل src/pdf_analyzer.py قرار بدهی، نه داخل فایل تست و نه داخل ترمینال.

۱. باز کردن فایل
در ترمینال بنویس:

code src/pdf_analyzer.py
۲. جایگزینی کد
وقتی فایل باز شد، داخل محیط کدنویسی Ctrl + A بزن و تمام کد قبلی را با کد زیر جایگزین کن:


import pymupdf as fitz
from pathlib import Path
import unicodedata
import regex


PERSIAN_FORMS = set("پچژگکی")
ARABIC_FORMS = set("كيىة")

ARABIC_SCRIPT = regex.compile(r"\p{Script=Arabic}")


def letter_stats(raw_text, normalize=True):

    # Normalize only the analysis copy
    text = (
        unicodedata.normalize("NFKC", raw_text)
        if normalize else raw_text
    )

    counts = {
        "total": 0,
        "persian": 0,
        "arabic": 0,
        "remaining_arabic_script": 0,
        "english": 0,
        "other": 0
    }

    for char in text:

        # Skip non-letters and Tatweel
        if not char.isalpha() or char == "\u0640":
            continue


۳. ذخیره و اجرای تست
کلید Ctrl + S را بزن و سپس در ترمینال اجرا کن:

python -m pytest tests/test_pdf_analyzer.py -v
کدام فایل‌ها را تغییر بدهیم؟
src

document_loader.py

pdf_analyzer.py

جایگزینی کد
tests

test_document_loader.py

test_pdf_analyzer.py

به فایل‌های تست دست نزن.
خروجی ترمینال را بفرست تا بررسی کنیم که هر ۲۰ تست موفق هستند یا نه. فعلاً Commit نکن.

rootdir: C:\Users\DearUser\Desktop\data-ai-engineer-assessment-main
collected 20 items                                                                                            

tests/test_pdf_analyzer.py::test_letter_stats[Persian] PASSED                                           [  5%]
tests/test_pdf_analyzer.py::test_letter_stats[English] PASSED                                           [ 10%]
tests/test_pdf_analyzer.py::test_letter_stats[Mixed] PASSED                                             [ 15%]
tests/test_pdf_analyzer.py::test_letter_stats[Digits] PASSED                                            [ 20%]
tests/test_pdf_analyzer.py::test_letter_stats[ZWNJ] PASSED                                              [ 25%]
tests/test_pdf_analyzer.py::test_letter_stats[Diacritics] PASSED                                        [ 30%]
tests/test_pdf_analyzer.py::test_letter_stats[Variants] PASSED                                          [ 35%]
tests/test_pdf_analyzer.py::test_letter_stats[Presentation] PASSED                                      [ 40%]
tests/test_pdf_analyzer.py::test_letter_stats[Empty] PASSED                                             [ 45%]
tests/test_pdf_analyzer.py::test_letter_stats[Extended Arabic] PASSED                                   [ 50%]
tests/test_pdf_analyzer.py::test_letter_stats[Tatweel] PASSED                                           [ 55%]
tests/test_pdf_analyzer.py::test_letter_stats[Other scripts] PASSED                                     [ 60%]
tests/test_pdf_analyzer.py::test_letter_stats[Combining hamza] PASSED                                   [ 65%]
tests/test_pdf_analyzer.py::test_letter_stats[No letters] PASSED                                        [ 70%]
tests/test_pdf_analyzer.py::test_letter_stats[Compatibility symbol] PASSED                              [ 75%]
tests/test_pdf_analyzer.py::test_normalization_effect PASSED                                            [ 80%]
tests/test_pdf_analyzer.py::test_analyze_page_preserves_raw_length PASSED                               [ 85%]
tests/test_pdf_analyzer.py::test_analyze_blank_pdf_page PASSED                                          [ 90%]
tests/test_pdf_analyzer.py::test_analyze_native_english_pdf_page PASSED                                 [ 95%]
tests/test_pdf_analyzer.py::test_legacy_function_alias PASSED                                           [100%]

============================================= 20 passed in 0.45s =============================================
…
عالی، هر ۲۰ تست در محیط واقعی پروژه خودت با موفقیت اجرا شدند. ✅

PDF Analyzer — Unit Test Results
20 / 20 Passed
موفق
۲۰
ناموفق
۰
زمان اجرا
0.45s
شمارش حروف فارسی و عربی
شمارش حروف انگلیسی
مدیریت اعداد و نیم‌فاصله
مدیریت اعراب و کشیده
Unicode Presentation Forms
Unicode Normalization
مدیریت صفحه خالی
حفظ طول متن خام
سازگاری با تابع قبلی
مرحله بعد: Regression Testing
قبل از Commit باید مطمئن شویم تغییرات جدید باعث خراب شدن قسمت‌های قبلی پروژه نشده‌اند.

به این کار Regression Testing (تست رگرسیون نرم‌افزار) می‌گویند.

در ترمینال دستور زیر را اجرا کن:

python -m pytest -v
انتظار داریم اگر تعداد تست‌های قبلی تغییر نکرده باشد:

بخش

تعداد تست

Document Loader

۷

PDF Analyzer

۲۰

مجموع

۲۷

سپس برای بررسی عملکرد نسخه جدید روی PDFهای واقعی، دستور زیر را اجرا کن:

python src/pdf_analyzer.py
وضعیت پیشرفت پروژه
نصب و آزمایش OCR

Text Length

Image Count

Unicode Normalization

اعتبارسنجی Arabic Script Ratio

پیاده‌سازی تابع اصلاح‌شده

موفقیت ۲۰ تست دائمی

Regression Testing

مرحله فعلی
اجرای Analyzer روی Corpus

به‌روزرسانی requirements.txt

به‌روزرسانی DECISIONS.md

Commit

Invalid Character Ratio

Image Coverage

Keyword Score

Word Order Score

Quality Scoring

Decision Engine

خروجی هر دو دستور را بفرست. اگر نتایج درست باشند، مستندات را بررسی می‌کنیم و یک Commit حرفه‌ای برای این بخش انجام می‌دهیم.

فعلاً کد دیگری اضافه نکن.

.venv\Lib\site-packages\fitz\__init__.py:17
  C:\Users\DearUser\Desktop\data-ai-engineer-assessment-main\.venv\Lib\site-packages\fitz\__init__.py:17: FutureWarning: The fitz API is deprecated and will be removed in future. Use import pymupdf instead.
    warnings.warn(

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================================= 28 passed, 1 warning in 6.51s ========================================

(.venv) C:\Users\DearUser\Desktop\data-ai-engineer-assessment-main>python src/pdf_analyzer.py
doc_04.pdf 1 {'text_length': 651, 'image_count': 1, 'arabic_script_ratio': 0.991}
doc_06.pdf 1 {'text_length': 356, 'image_count': 0, 'arabic_script_ratio': 1.0}
doc_08.pdf 1 {'text_length': 0, 'image_count': 1, 'arabic_script_ratio': 0.0}
doc_09.pdf 1 {'text_length': 1844, 'image_count': 0, 'arabic_script_ratio': 1.0}
doc_12.pdf 1 {'text_length': 649, 'image_count': 1, 'arabic_script_ratio': 0.991}
doc_13.pdf 1 {'text_length': 1033, 'image_count': 0, 'arabic_script_ratio': 1.0}
doc_14.pdf 1 {'text_length': 1736, 'image_count': 0, 'arabic_script_ratio': 1.0}
doc_15.pdf 1 {'text_length': 1252, 'image_count': 0, 'arabic_script_ratio': 1.0}
doc_15.pdf 2 {'text_length': 2535, 'image_count': 0, 'arabic_script_ratio': 1.0}
doc_16.pdf 1 {'text_length': 351, 'image_count': 0, 'arabic_script_ratio': 1.0}
doc_17.pdf 1 {'text_length': 518, 'image_count': 0, 'arabic_script_ratio': 0.98}

(.venv) C:\Users\DearUser\Desktop\data-ai-engineer-assessment-main>
…
عالی، اکنون ویژگی Arabic Script Ratio در محدوده آزمایش‌های انجام‌شده تأیید شده است.

۱. نتیجه نهایی تست‌ها
Regression Testing
28 / 28 Passed
تست موفق
۲۸
هشدار
۱
زمان اجرا
6.51s
تمام تست‌های فعلی موفق بوده‌اند و تغییرات جدید باعث شکست تست‌های قبلی نشده‌اند.

همچنین خروجی هر ۱۱ صفحه PDF با نتایج اعتبارسنجی قبلی مطابقت دارد.

۲. رفع هشدار FutureWarning
قبل از Commit بهتر است منشأ این هشدار را پیدا کنیم:

The `fitz` API is deprecated
Use `import pymupdf` instead.
در ترمینال این دستور را اجرا کن:

findstr /s /n /c:"import fitz" src\*.py tests\*.py
این دستور مشخص می‌کند در کدام فایل‌ها هنوز از روش قدیمی import استفاده کرده‌ایم.

اگر خط زیر وجود داشت:

import fitz

آن را به این شکل تغییر بده:

import pymupdf as fitz

با این روش نیازی به تغییر سایر خطوط کد نیست.

۳. به‌روزرسانی requirements.txt
فایل requirements.txt را باز کن و مطمئن شو وابستگی‌های جدید زیر در آن ثبت شده‌اند:

regex==2026.11.30
pytesseract==0.3.13
Pillow==13.0.0
اگر قبلاً اضافه شده‌اند، دوباره آن‌ها را ننویس.

۴. به‌روزرسانی DECISIONS.md
متن زیر را به انتهای فایل DECISIONS.md اضافه کن. این نسخه شامل آخرین نتایج واقعی تست‌هاست.

11 — Arabic Script Ratio Validation
Date: 2026-12-02
Status: Validated within the tested scope.

Problem: The original character-based ratio underestimated Arabic-script letters in seven PDF pages.

Decision: Replace the manual character list with Unicode script classification and apply NFKC only to an analysis copy. Exclude Tatweel and non-letter characters.

Evidence: The original function passed 13/15 controlled tests; the revised function passed 15/15. All 20 permanent analyzer tests and all 28 project tests passed.

Corpus validation: Evaluated 10 PDFs containing 11 pages. Pages with extractable text produced Arabic-script ratios between 98% and 100%.

Limitation: A high Arabic-script ratio does not guarantee correct word order, readability, or semantic accuracy.

Next step: Independently validate additional page features before implementing the decision engine.

۵. وضعیت پیشرفت پروژه
نصب و آزمایش OCR

Text Length

Image Count

Unicode Normalization

Arabic Script Ratio

اعتبارسنجی روی اسناد واقعی

۲۰ تست اختصاصی PDF Analyzer

۲۸ تست کل پروژه

رفع هشدار FutureWarning

مرحله فعلی
به‌روزرسانی وابستگی‌ها

مستندسازی تصمیم فنی

Commit

Invalid Character Ratio

Image Coverage

Keyword Score

Word Order Score

Quality Scoring

Decision Engine

فعلاً فقط مرحله رفع هشدار را انجام بده و خروجی دستور زیر را برایم بفرست:

findstr /s /n /c:"import fitz" src\*.py tests\*.py
بعد از رفع هشدار و بررسی نهایی مستندات، Commit می‌کنیم و وارد طراحی و اعتبارسنجی ویژگی Invalid Character Ratio می‌شویم.





⋮⋮⋮⋮
googleGTX is broken
