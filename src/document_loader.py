import json
from pathlib import Path
def load_txt(file_path):
    file_path = Path(file_path)
    text = file_path.read_text(encoding="utf-8-sig")
    records = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        records.append({
            "source_file": file_path.name,
            "source_location": line_number,
            "source_text": line
        })
    return records
result=load_txt("corpus/doc_02.txt")
with open("output/doc_02.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=4)
