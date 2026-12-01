import json
from pathlib import Path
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
