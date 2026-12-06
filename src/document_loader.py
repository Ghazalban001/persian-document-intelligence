import json
from pathlib import Path
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
from bs4 import BeautifulSoup
from pypdf import PdfReader


def load_txt(file_path):

    # Convert to a Path object
    file_path = Path(file_path)

    # Read the text file
    text = file_path.read_text(encoding="utf-8-sig")

    # Initialize the records list
    records = []

    # Iterate through each line
    for line_number, line in enumerate(text.splitlines(), start=1):

        # Skip empty lines
        if not line.strip():
            continue

        # Store the text and its source
        records.append({
            "source_file": file_path.name,
            "source_location": line_number,
            "source_text": line
        })

    return records

def load_docx(file_path):

    # Convert to a Path object
    file_path = Path(file_path)

    # Open the Word document
    document = Document(file_path)

    # Initialize the records list
    records = []

    # Initialize source counters
    paragraph_number = 0
    table_number = 0

    # Iterate through content in document order
    for block in document.iter_inner_content():

        # Process paragraphs
        if isinstance(block, Paragraph):

            paragraph_number += 1
            text = block.text

            if not text.strip():
                continue

            records.append({
                "source_file": file_path.name,
                "source_location": f"paragraph:{paragraph_number}",
                "source_text": text
            })

        # Process tables
        elif isinstance(block, Table):

            table_number += 1

            for row_number, row in enumerate(block.rows, start=1):

                cells = []

                for cell in row.cells:
                    cells.append(cell.text)

                if not any(cell.strip() for cell in cells):
                    continue

                text = " | ".join(cells)

                records.append({
                    "source_file": file_path.name,
                    "source_location": f"table:{table_number},row:{row_number}",
                    "source_text": text
                })

    return records


def load_html(file_path):

    # Convert to a path object
    file_path = Path(file_path)

    # Read the file content
    content = file_path.read_bytes()

    # Parse the HTML content
    soup = BeautifulSoup(content, "html.parser")

    records = []

    # Iterate through tables
    for table_number, table in enumerate(soup.find_all("table"), start=1):

        # Iterate through table rows
        for row_number, row in enumerate(table.find_all("tr"), start=1):

            # Extract cell texts
            cells = [
                cell.get_text(" ", strip=True)
                for cell in row.find_all(["td", "th"], recursive=False)
            ]

            # Skip empty rows
            if not any(cells):
                continue

            text = " | ".join(cells)

            # Store the row and its source
            records.append({
                "source_file": file_path.name,
                "source_location": f"table:{table_number},row:{row_number}",
                "source_text": text
            })

    return records


def load_pdf(file_path):

    # Convert to a path object
    file_path = Path(file_path)

    # Open the PDF document
    reader = PdfReader(file_path)

    # Initialize the records list
    records = []

    # Iterate through PDF pages
    for page_number, page in enumerate(reader.pages, start=1):

        # Extract page text
        text = page.extract_text() or ""

        # Skip empty pages
        if not text.strip():
            continue

        # Store page text and its source
        records.append({
            "source_file": file_path.name,
            "source_location": f"page:{page_number}",
            "source_text": text
        })

    return records


def load_document(file_path, ocr_enabled: bool = True):
    """Load any supported corpus document (.txt, .docx, .html/.xls, .pdf)."""
    from pdf_reader import load_pdf_smart

    file_path = Path(file_path)
    suffix = file_path.suffix.lower()
    if suffix == ".txt":
        return load_txt(file_path)
    if suffix == ".docx":
        return load_docx(file_path)
    if suffix in (".html", ".xls"):
        return load_html(file_path)
    if suffix == ".pdf":
        return load_pdf_smart(file_path, ocr_enabled=ocr_enabled)
    return []

if __name__ == "__main__":

    # Iterate through all TXT files
    for file_path in sorted(Path("corpus").glob("*.txt")):

        # Load the file records
        records = load_txt(file_path)

        # Build the output file path
        output_path = Path("output") / (file_path.stem + ".json")

        # Save records as JSON
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=4)

        # Display the processing result
        print(file_path.name, len(records))
    # Load the Word document
    records = load_docx("corpus/doc_01.docx")

    # Save Word records as JSON
    with open("output/doc_01.json", "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=4)

    # Display the processing result
    print("doc_01.docx", len(records))



    # Process HTML files with XLS extension
    for file_path in sorted(Path("corpus").glob("*.xls")):

        records = load_html(file_path)

        output_path = Path("output") / (file_path.stem + ".json")

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=4)

        print(file_path.name, len(records))

    # Iterate through all PDF files
    for file_path in sorted(Path("corpus").glob("*.pdf")):

        # Load the PDF records
        records = load_pdf(file_path)

        print(file_path.name, len(records))

        # Preview extracted text
        if records:
            print(records[0]["source_text"][:500])
