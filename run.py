#!/usr/bin/env python3
"""Persian document extraction pipeline.

Reads a corpus directory, saves raw extractions with provenance as JSON files,
and builds an idempotent, de-duplicated SQLite database.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from database import init_db, persist_document_extractions
from document_loader import load_document
from extractor import extract_document


def run_pipeline(
    corpus_dir: Path,
    output_dir: Path,
    db_path: Path,
    ocr_enabled: bool = True,
) -> Dict[str, Dict]:
    """Execute the full extraction and SQLite persistence pipeline."""
    corpus_dir = Path(corpus_dir)
    output_dir = Path(output_dir)
    db_path = Path(db_path)

    if not corpus_dir.is_dir():
        raise FileNotFoundError(f"Corpus directory not found: {corpus_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)
    conn = init_db(db_path)
    results: Dict[str, Dict] = {}

    try:
        for file_path in sorted(corpus_dir.iterdir()):
            if not file_path.is_file():
                continue

            records = load_document(file_path, ocr_enabled=ocr_enabled)
            doc_result = extract_document(records, file_path.name)

            raw_json_path = output_dir / f"{file_path.stem}.json"
            raw_json_path.write_text(
                json.dumps(doc_result["extractions"], ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

            persist_document_extractions(conn, doc_result)
            results[file_path.name] = doc_result
            print(f"{file_path.name}: {len(doc_result['extractions'])} raw extractions")
    finally:
        conn.close()

    return results


def parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description="Extract entities and relationships from Persian corporate documents."
    )
    parser.add_argument(
        "corpus",
        nargs="?",
        default=str(base_dir / "corpus"),
        help="Path to the corpus directory (default: ./corpus)",
    )
    parser.add_argument(
        "--output",
        default=str(base_dir / "output"),
        help="Directory for raw extraction JSON files (default: ./output)",
    )
    parser.add_argument(
        "--db",
        default=str(base_dir / "pipeline.db"),
        help="Path to SQLite database file (default: ./pipeline.db)",
    )
    parser.add_argument(
        "--no-ocr",
        action="store_true",
        help="Disable Tesseract OCR fallback for scanned PDFs",
    )
    return parser.parse_args(argv)


def main(argv: List[str] | None = None) -> None:
    args = parse_args(argv)
    run_pipeline(
        corpus_dir=Path(args.corpus),
        output_dir=Path(args.output),
        db_path=Path(args.db),
        ocr_enabled=not args.no_ocr,
    )
    print(f"Done - database at {Path(args.db)}")


if __name__ == "__main__":
    main()
