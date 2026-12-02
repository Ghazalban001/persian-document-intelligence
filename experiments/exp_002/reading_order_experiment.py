from pathlib import Path
import re
import unicodedata
import pymupdf


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = Path(__file__).resolve().parent / "results"
DOCUMENTS = ("doc_04.pdf", "doc_06.pdf", "doc_15.pdf")


def normalize(text):
    return unicodedata.normalize("NFKC", text)


def correct_span(chars):
    raw = "".join(char["c"] for char in chars)
    matches = list(re.finditer(r"\S+", raw))
    words = [match.group() for match in matches]

    # Leave numeric, mixed and single-word spans unchanged.
    if len(words) < 2 or not all(
        all((c.isalpha() and "\u0600" <= c <= "\u06ff") or c == "\u200c"
            for c in normalize(word))
        for word in words
    ):
        return raw

    # Check the horizontal positions of whole words.
    xs = [min(char["origin"][0] for char in chars[m.start():m.end()])
          for m in matches]

    if not all(a < b for a, b in zip(xs, xs[1:])):
        return raw

    # Reverse words only; preserve their characters and whitespace.
    reversed_words = iter(reversed(words))
    return re.sub(r"\S+", lambda _: next(reversed_words), raw)


def compare_page(page):
    baseline_lines, candidate_lines = [], []
    changes = []

    for block in page.get_text("rawdict", sort=False)["blocks"]:
        for line in block.get("lines", []):
            baseline_parts, candidate_parts = [], []

            for span in line["spans"]:
                chars = span["chars"]
                raw = "".join(c["c"] for c in chars)

                corrected = correct_span(
                    chars) if line["dir"] == (1.0, 0.0) else raw

                baseline_parts.append(raw)
                candidate_parts.append(corrected)

                if raw != corrected:
                    changes.append((normalize(raw), normalize(corrected)))

            baseline_lines.append("".join(baseline_parts))
            candidate_lines.append("".join(candidate_parts))

    baseline = normalize(
        "\n".join(baseline_lines) + ("\n" if baseline_lines else "")
    )

    candidate = normalize(
        "\n".join(candidate_lines) + ("\n" if candidate_lines else "")
    )

    # Verify the control matches the original native extraction.
    if baseline != normalize(page.get_text("text", sort=False)):
        raise ValueError("Reconstructed baseline differs from native text.")

    # Ensure numeric sequences remain unchanged.
    if re.findall(r"\d+", baseline) != re.findall(r"\d+", candidate):
        raise ValueError("Numeric sequence changed.")

    return baseline, candidate, changes


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)

    print("PyMuPDF:", pymupdf.VersionBind)

    for name in DOCUMENTS:

        with pymupdf.open(ROOT / "corpus" / name) as document:

            for page in document:

                baseline, candidate, changes = compare_page(page)

                prefix = f"{Path(name).stem}_p{page.number + 1}"

                (OUTPUT / f"{prefix}_baseline.txt").write_text(
                    baseline, encoding="utf-8"
                )

                (OUTPUT / f"{prefix}_candidate.txt").write_text(
                    candidate, encoding="utf-8"
                )

                print(
                    f"\n{prefix}: changed spans={len(changes)}; "
                    "numeric sequence unchanged"
                )

                for before, after in changes:
                    print("BEFORE:", before)
                    print("AFTER: ", after)


if __name__ == "__main__":
    main()
