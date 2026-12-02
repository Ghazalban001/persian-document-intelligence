import pymupdf
import pytest

from src.pdf_analyzer import (
    analyze_page,
    letter_stats,
    calculate_arabic_script_ratio,
    calculate_persian_ratio
)


# Controlled Unicode test cases
CASES = [
    ("Persian", "شرکت", (4, 1, 0, 3, 0, 0)),
    ("English", "Bank", (4, 0, 0, 0, 4, 0)),
    ("Mixed", "شرکت ABC", (7, 1, 0, 3, 3, 0)),
    ("Digits", "شرکت ۱۲۳ 456", (4, 1, 0, 3, 0, 0)),
    ("ZWNJ", "می\u200cروم", (5, 1, 0, 4, 0, 0)),
    ("Diacritics", "سَلَام", (4, 0, 0, 4, 0, 0)),
    ("Variants", "کی كي", (4, 2, 2, 0, 0, 0)),
    ("Presentation", "\ufe91\ufefb A", (4, 0, 0, 3, 1, 0)),
    ("Empty", "", (0, 0, 0, 0, 0, 0)),
    ("Extended Arabic", "ٱ ڤ ٹ A", (4, 0, 0, 3, 1, 0)),
    ("Tatweel", "ب\u0640ا A", (3, 0, 0, 2, 1, 0)),
    ("Other scripts", "ب A Ω é", (4, 0, 0, 1, 1, 2)),
    ("Combining hamza", "ا\u0654 A", (2, 0, 0, 1, 1, 0)),
    ("No letters", "۱۲ 34 ! \u200c", (0, 0, 0, 0, 0, 0)),
    ("Compatibility symbol", "\ufdfa A", (16, 0, 2, 13, 1, 0)),
]


# Expected statistic keys
KEYS = (
    "total",
    "persian",
    "arabic",
    "remaining_arabic_script",
    "english",
    "other"
)


@pytest.mark.parametrize(
    "name, raw, expected",
    CASES,
    ids=[case[0] for case in CASES]
)
def test_letter_stats(name, raw, expected):

    # Calculate letter statistics
    stats = letter_stats(raw)

    # Validate letter counts
    assert tuple(stats[key] for key in KEYS) == expected

    total, persian, arabic, remaining, english, other = expected

    # Calculate the expected ratio
    expected_ratio = (
        (persian + arabic + remaining) / total
        if total else 0.0
    )

    # Validate the calculated ratio
    assert stats["arabic_script_ratio"] == pytest.approx(
        expected_ratio
    )

    assert calculate_arabic_script_ratio(raw) == pytest.approx(
        expected_ratio
    )

    # Verify count consistency
    assert sum(stats[key] for key in KEYS[1:]) == stats["total"]


def test_normalization_effect():

    raw = "\ufe91\ufefb A"

    before = letter_stats(raw, normalize=False)
    after = letter_stats(raw)

    assert before["total"] == 3
    assert after["total"] == 4

    assert before["arabic_script_ratio"] == pytest.approx(2 / 3)
    assert after["arabic_script_ratio"] == pytest.approx(3 / 4)

    # Verify the original text
    assert raw == "\ufe91\ufefb A"


def test_analyze_page_preserves_raw_length():

    # Simulate a PDF page
    class SamplePage:

        def get_text(self, mode):
            assert mode == "text"
            return "\ufe91\ufefb A"

        def get_image_info(self):
            return [{}]

    assert analyze_page(SamplePage()) == {
        "text_length": 4,
        "image_count": 1,
        "arabic_script_ratio": 0.75
    }


def test_analyze_blank_pdf_page():

    # Create an empty PDF page
    with pymupdf.open() as doc:

        page = doc.new_page()

        assert analyze_page(page) == {
            "text_length": 0,
            "image_count": 0,
            "arabic_script_ratio": 0.0
        }


def test_analyze_native_english_pdf_page():

    # Create a PDF page with native text
    with pymupdf.open() as doc:

        page = doc.new_page()

        page.insert_text((72, 72), "Bank")

        original = page.get_text("text")

        assert analyze_page(page) == {
            "text_length": 4,
            "image_count": 0,
            "arabic_script_ratio": 0.0
        }

        # Verify that source text remains unchanged
        assert page.get_text("text") == original


def test_legacy_function_alias():

    # Verify backward compatibility
    assert calculate_persian_ratio(
        "شرکت ABC"
    ) == pytest.approx(4 / 7)
