
import os
import pymupdf
from docx import Document
from openpyxl import load_workbook
from datetime import datetime


def extract_file_metadata(path):

    file_name = os.path.basename(path)
    extension = os.path.splitext(path)[1].lower()

    pages = 0

    if extension == ".pdf":
        pdf = pymupdf.open(path)
        pages = len(pdf)
        pdf.close()

    elif extension == ".docx":
        doc = Document(path)
        pages = len(doc.sections)

    elif extension == ".xlsx":
        workbook = load_workbook(path, read_only=True)
        pages = len(workbook.sheetnames)
        workbook.close()

    metadata = {
        "file_name": file_name,
        "file_size": os.path.getsize(path),
        "created_date": datetime.fromtimestamp(
            os.path.getctime(path)
        ).isoformat(),
        "pages": pages
    }

    return metadata
