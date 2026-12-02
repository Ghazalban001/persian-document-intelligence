import pytest
from docx import Document
from src.document_loader import load_txt, load_docx, load_html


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


def test_load_docx_paragraphs(tmp_path):

    # Create a temporary Word document
    file_path = tmp_path / "sample.docx"
    document = Document()

    # Add sample paragraphs
    document.add_paragraph("سلام")
    document.add_paragraph("")
    document.add_paragraph("دنیا")

    # Save the Word document
    document.save(file_path)

    # Load the Word document
    records = load_docx(file_path)

    # Validate extracted paragraphs
    assert len(records) == 2
    assert records[0]["source_text"] == "سلام"
    assert records[1]["source_text"] == "دنیا"
    assert records[0]["source_location"] == "paragraph:1"
    assert records[1]["source_location"] == "paragraph:3"
    assert records[0]["source_file"] == "sample.docx"


def test_load_docx_tables(tmp_path):

    # Create a temporary Word document
    file_path = tmp_path / "table.docx"
    document = Document()

    # Create a table
    table = document.add_table(rows=3, cols=2)

    # Add table headers
    table.cell(0, 0).text = "نام"
    table.cell(0, 1).text = "سمت"

    # Add sample data
    table.cell(1, 0).text = "علی احمدی"
    table.cell(1, 1).text = "مدیرعامل"

    # Save the Word document
    document.save(file_path)

    # Load the document
    records = load_docx(file_path)

    # Validate extracted table rows
    assert len(records) == 2
    assert records[0]["source_text"] == "نام | سمت"
    assert records[1]["source_text"] == "علی احمدی | مدیرعامل"
    assert records[0]["source_location"] == "table:1,row:1"
    assert records[1]["source_location"] == "table:1,row:2"
    assert records[0]["source_file"] == "table.docx"


def test_load_docx_content_order(tmp_path):

    # Create a temporary Word document
    file_path = tmp_path / "ordered.docx"
    document = Document()

    # Add the first paragraph
    document.add_paragraph("پاراگراف اول")

    # Add a table
    table = document.add_table(rows=1, cols=1)
    table.cell(0, 0).text = "جدول اول"

    # Add the second paragraph
    document.add_paragraph("پاراگراف دوم")

    # Save the document
    document.save(file_path)

    # Load the document
    records = load_docx(file_path)

    # Verify original content order
    assert len(records) == 3
    assert records[0]["source_text"] == "پاراگراف اول"
    assert records[1]["source_text"] == "جدول اول"
    assert records[2]["source_text"] == "پاراگراف دوم"


def test_load_html(tmp_path):

    # Create a sample HTML file
    file_path = tmp_path / "sample.xls"

    content = """
    <table>
        <tr>
            <th>نام شرکت</th>
            <th>سرمایه</th>
        </tr>
        <tr>
            <td>شرکت نمونه</td>
            <td>5000000</td>
        </tr>
        <tr>
            <td></td>
            <td></td>
        </tr>
    </table>
    """

    file_path.write_text(content, encoding="utf-8")

    # Load the HTML records
    records = load_html(file_path)

    # Check the extracted records
    assert len(records) == 2

    assert records[0]["source_file"] == "sample.xls"

    assert records[1]["source_location"] == "table:1,row:2"

    assert records[1]["source_text"] == "شرکت نمونه | 5000000"
