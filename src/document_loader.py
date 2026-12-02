import json
from pathlib import Path
from docx import Document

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
        # Store paragraph text and its source
        records.append({
            "source_file": file_path.name,
            "source_location": line_number,
            "source_text": line
        })
    return records
def load_docx(file_path):
    #convert to a path object
    file_path=Path(file_path)
    #open the word document
    document=Document(file_path)
    # Initialize the records list
    records=[]
    for paragraph_number, paragraph in enumerate(document.paragraphs,start=1):
        text=paragraph.text
        if not text.strip():
            continue
        #Store paraghraph text and its source
        records.append({
            "source_file":file_path.name,
            "source_location":f"paragraph:{paragraph_number}",
            "source_text":text

        })
    # Iterate through tables
    for table_number, table in enumerate(document.tables, start=1):

        # Iterate through table rows
        for row_number, row in enumerate(table.rows, start=1):

            # Extract text from each cell
            cells = []

            for cell in row.cells:
                cells.append(cell.text)

            # Join cell texts
            text = " | ".join(cells)

            # Skip empty rows
            if not any(cell.strip() for cell in cells):
                continue

            # Store the row and its source
            records.append({
                "source_file": file_path.name,
                "source_location": f"table:{table_number},row:{row_number}",
                "source_text": text
            })

    return records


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
