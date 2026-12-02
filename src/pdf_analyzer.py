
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

        counts["total"] += 1

        # Classify letter forms
        if char in PERSIAN_FORMS:
            counts["persian"] += 1

        elif char in ARABIC_FORMS:
            counts["arabic"] += 1

        elif ARABIC_SCRIPT.fullmatch(char):
            counts["remaining_arabic_script"] += 1

        elif char.isascii():
            counts["english"] += 1

        else:
            counts["other"] += 1

    # Count Arabic-script letters
    arabic_script_count = (
        counts["persian"]
        + counts["arabic"]
        + counts["remaining_arabic_script"]
    )

    # Calculate script ratio
    counts["arabic_script_ratio"] = (
        arabic_script_count / counts["total"]
        if counts["total"] else 0.0
    )

    return counts


def calculate_arabic_script_ratio(text):

    return letter_stats(text)["arabic_script_ratio"]


def calculate_persian_ratio(text):

    # Maintain backward compatibility
    return calculate_arabic_script_ratio(text)


def analyze_page(page):

    # Extract native text
    raw_text = page.get_text("text")

    # Count raw text characters
    text_length = len(raw_text.strip())

    # Count displayed images
    image_count = len(page.get_image_info())

    # Calculate Arabic script ratio
    arabic_script_ratio = calculate_arabic_script_ratio(
        raw_text
    )

    # Return page features
    return {
        "text_length": text_length,
        "image_count": image_count,
        "arabic_script_ratio": round(arabic_script_ratio, 3)
    }


if __name__ == "__main__":

    for file_path in sorted(Path("corpus").glob("*.pdf")):

        with fitz.open(file_path) as document:

            for page in document:

                features = analyze_page(page)

                print(
                    file_path.name,
                    page.number + 1,
                    features
                )
