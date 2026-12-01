import pytest
from src.document_loader import load_txt


def test_load_txt(tmp_path):
    file_path = tmp_path/"sample.txt"
    file_path.write_text("سلام\n\nدنیا", encoding="utf-8")
    records = load_txt(file_path)
    assert len(records) == 2
    assert records[0]["source_text"] == "سلام"
    assert records[1]["source_text"] == "دنیا"
    assert records[0]["source_location"] == 1
    assert records[1]["source_location"] == 3
    assert records[0]["source_file"] == "sample.txt"


def test_load_empty_txt(tmp_path):

    # Create an empty text file
    file_path = tmp_path / "empty.txt"
    file_path.write_text("", encoding="utf-8")

    # Load the empty file
    records = load_txt(file_path)

    # Expect an empty list
    assert records == []


def test_load_txt_with_bom(tmp_path):

    # Create a text file with BOM
    file_path = tmp_path / "bom.txt"
    file_path.write_text("سلام", encoding="utf-8-sig")

    # Load the text file
    records = load_txt(file_path)

    # Validate text without BOM
    assert len(records) == 1
    assert records[0]["source_text"] == "سلام"


def test_load_missing_txt(tmp_path):

    # Define a nonexistent file path
    file_path = tmp_path / "missing.txt"

    # Expect a file not found error
    with pytest.raises(FileNotFoundError):
        load_txt(file_path)
