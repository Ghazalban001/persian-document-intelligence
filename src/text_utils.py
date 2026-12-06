"""Persian text normalization and key-canonicalization helpers."""

import re
import unicodedata

_PERSIAN_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
_CHAR_MAP = str.maketrans({
    "ي": "ی",
    "ى": "ی",
    "ك": "ک",
    "ة": "ه",
    "ھ": "ه",
    "ۀ": "ه",
    "أ": "ا",
    "إ": "ا",
    "ؤ": "و",
    "ئ": "ی",
    "\u0640": "",  # tatweel
})

_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670]")
_LEGAL_SUFFIX_RE = re.compile(
    r"\s*\(?\s*(?:سهامی\s+عام|سهامی\s+خاص|با\s+مسئولیت\s+محدود|مسئولیت\s+محدود)\s*\)?\s*"
)


def normalize_digits(text: str) -> str:
    """Convert Persian and Arabic-Indic digits to ASCII digits."""
    return text.translate(_PERSIAN_DIGITS)


def normalize_persian(text: str) -> str:
    """Normalize Unicode, Arabic/Persian letter variants, digits, and whitespace."""
    if not text:
        return ""
    s = unicodedata.normalize("NFKC", text)
    s = _DIACRITICS_RE.sub("", s)
    s = s.translate(_CHAR_MAP)
    s = normalize_digits(s)
    s = s.replace("\u200c", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def normalize_org_key(name: str) -> str:
    """Produce a canonical comparison key for organisation names."""
    s = normalize_persian(name)
    s = _LEGAL_SUFFIX_RE.sub(" ", s)
    s = re.sub(r"^(?:شرکت|موسسه)\s+", "", s)
    # Collapse spaces around common compound words (e.g. سرمایه گذاری / سرمایهگذاری)
    s = re.sub(r"\s+", "", s)
    return s.lower()


def normalize_person_key(name: str) -> str:
    """Produce a canonical comparison key for person names."""
    s = normalize_persian(name)
    s = re.sub(r"^(?:آقای|خانم|آقای/خانم|جناب\s+آقای|سرکار\s+خانم)\s+", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s.lower()


def normalize_date(raw: str) -> str:
    """Normalize a Persian date string into YYYY/MM/DD (zero-padded where 4-digit year)."""
    s = normalize_digits(unicodedata.normalize("NFKC", raw)).strip()
    parts = re.split(r"[/\-.]", s)
    if len(parts) != 3:
        return s
    p0, p1, p2 = [p.strip() for p in parts]
    # Year-first: YYYY/M/D
    if len(p0) == 4:
        year, month, day = p0, p1.zfill(2), p2.zfill(2)
    # Day-first: D/M/YYYY or D/M/YY
    elif len(p2) in (2, 4):
        day, month = p0.zfill(2), p1.zfill(2)
        year = f"13{p2}" if len(p2) == 2 else p2
    else:
        return s
    return f"{year}/{month}/{day}"
