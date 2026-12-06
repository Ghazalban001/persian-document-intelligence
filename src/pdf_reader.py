"""Smart PDF reader combining reading-order correction, table extraction, and OCR fallback."""

import io
import os
import re
import shutil
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pymupdf as fitz
import pytesseract
from PIL import Image


def _configure_tesseract() -> Optional[str]:
    """Locate tesseract executable if not already on PATH."""
    cmd = shutil.which("tesseract")
    if cmd:
        return cmd
    win_default = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
    if win_default.is_file():
        pytesseract.pytesseract.tesseract_cmd = str(win_default)
        return str(win_default)
    return None


def _is_persian_word(word: str) -> bool:
    norm = unicodedata.normalize("NFKC", word)
    return bool(norm) and all(
        (c.isalpha() and "\u0600" <= c <= "\u06ff") or c == "\u200c"
        for c in norm
    )


def correct_span(chars: List[Dict]) -> str:
    """Conservatively reverse word order in visual-LTR Persian spans (EXP-002)."""
    raw = "".join(char["c"] for char in chars)
    matches = list(re.finditer(r"\S+", raw))
    words = [m.group() for m in matches]

    if len(words) < 2 or not all(_is_persian_word(w) for w in words):
        return raw

    xs = [min(char["origin"][0] for char in chars[m.start():m.end()]) for m in matches]
    if not all(a < b for a, b in zip(xs, xs[1:])):
        return raw

    reversed_words = iter(reversed(words))
    return re.sub(r"\S+", lambda _: next(reversed_words), raw)


def _extract_line_rtl(line: Dict) -> str:
    """Reconstruct a single rawdict line with conservative RTL span/word ordering."""
    spans = line.get("spans", [])
    if not spans:
        return ""
    dir_vec = line.get("dir", (1.0, 0.0))
    parts: List[Tuple[float, str]] = []
    for span in spans:
        chars = span.get("chars", [])
        if not chars:
            txt = span.get("text", "")
            x0 = span.get("bbox", (0.0,))[0]
        else:
            txt = correct_span(chars) if dir_vec == (1.0, 0.0) else "".join(c["c"] for c in chars)
            x0 = min(c["origin"][0] for c in chars)
        if txt:
            parts.append((x0, txt))

    if len(parts) > 1 and dir_vec == (1.0, 0.0):
        # Check if multiple Persian spans on the same line are ordered left-to-right
        xs = [p[0] for p in parts]
        if all(a <= b for a, b in zip(xs, xs[1:])):
            persian_spans = sum(
                1 for _, t in parts if any("\u0600" <= c <= "\u06ff" for c in unicodedata.normalize("NFKC", t))
            )
            if persian_spans >= 2:
                parts = list(reversed(parts))

    return " ".join(t.strip() for _, t in parts if t.strip())


def extract_native_page_text(page: fitz.Page) -> str:
    """Extract native PDF page text with reading-order correction."""
    lines_out: List[str] = []
    rawdict = page.get_text("rawdict", sort=False)
    for block in rawdict.get("blocks", []):
        for line in block.get("lines", []):
            line_text = _extract_line_rtl(line)
            if line_text.strip():
                lines_out.append(unicodedata.normalize("NFKC", line_text))
    return "\n".join(lines_out)


def _reverse_visual_ltr_cell(cell_text: str) -> str:
    """Fix PyMuPDF find_tables() cell text when stored in reversed character order."""
    if not cell_text:
        return ""
    norm = unicodedata.normalize("NFKC", cell_text).strip()
    # Keep numeric-only or mixed LTR tokens intact; reverse pure Persian visual-LTR segments
    # In PyMuPDF find_tables(), Persian cells like 'نایسابرک يدھم' are character-reversed.
    # Detect by checking if reversing produces common Persian endings/words or if Arabic presentation forms were reversed.
    lines = []
    for sub in norm.splitlines():
        sub = sub.strip()
        if not sub:
            continue
        # Only reverse if the line contains Persian letters and no ASCII letters
        has_persian = any("\u0600" <= c <= "\u06ff" for c in sub)
        has_ascii_alpha = any("a" <= c.lower() <= "z" for c in sub)
        if has_persian and not has_ascii_alpha:
            # Reverse characters, then un-reverse any digit sequences so numbers stay LTR
            rev = sub[::-1]
            rev = re.sub(r"\d+(?:[.,/]\d+)*", lambda m: m.group(0)[::-1], rev)
            lines.append(rev)
        else:
            lines.append(sub)
    return " ".join(lines)


def extract_page_tables(page: fitz.Page) -> List[List[str]]:
    """Extract tables from a native PDF page, fixing visual-LTR Persian cell text."""
    rows_out: List[List[str]] = []
    try:
        tables = page.find_tables()
    except Exception:
        return rows_out

    for table in tables.tables:
        raw_rows = table.extract()
        for row in raw_rows:
            if not row or not any(c and c.strip() for c in row):
                continue
            # Reverse column order (RTL tables have rightmost column first)
            cleaned = [_reverse_visual_ltr_cell(c or "") for c in reversed(row)]
            if any(cleaned):
                rows_out.append(cleaned)
    return rows_out


def ocr_page(page: fitz.Page, dpi: int = 300, lang: str = "fas+eng") -> str:
    """Run Tesseract OCR on a PDF page rendered as a PNG image."""
    if _configure_tesseract() is None:
        return ""
    pix = page.get_pixmap(dpi=dpi)
    img = Image.open(io.BytesIO(pix.tobytes("png")))
    text = pytesseract.image_to_string(img, lang=lang)
    return unicodedata.normalize("NFKC", text)


def load_pdf_smart(file_path: Path, ocr_enabled: bool = True) -> List[Dict]:
    """Load a PDF into records with reading-order correction, table rows, and OCR fallback."""
    file_path = Path(file_path)
    records: List[Dict] = []

    with fitz.open(file_path) as document:
        for page in document:
            page_num = page.number + 1
            raw_native = page.get_text("text") or ""
            image_count = len(page.get_image_info())

            if len(raw_native.strip()) < 20 and image_count > 0 and ocr_enabled:
                text = ocr_page(page)
                if text.strip():
                    records.append({
                        "source_file": file_path.name,
                        "source_location": f"page:{page_num}:ocr",
                        "source_text": text,
                        "extraction_method": "ocr",
                    })
                continue

            text = extract_native_page_text(page)
            if text.strip():
                records.append({
                    "source_file": file_path.name,
                    "source_location": f"page:{page_num}",
                    "source_text": text,
                    "extraction_method": "native_rtl",
                })

            table_rows = extract_page_tables(page)
            for row_idx, cells in enumerate(table_rows, start=1):
                row_text = " | ".join(c for c in cells if c)
                if row_text.strip():
                    records.append({
                        "source_file": file_path.name,
                        "source_location": f"page:{page_num},table_row:{row_idx}",
                        "source_text": row_text,
                        "cells": cells,
                        "extraction_method": "table",
                    })

    return records
