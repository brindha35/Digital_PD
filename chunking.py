
import os
import re
import pymupdf
from datetime import datetime
from docx import Document
from openpyxl import load_workbook


def create_chunks(path):

    file_name = os.path.basename(path)
    extension = os.path.splitext(path)[1].lower()

    creation_date = datetime.fromtimestamp(
        os.path.getctime(path)
    ).isoformat()

    chunks = []

    if extension == ".pdf":

        pdf = pymupdf.open(path)

        for page_number, page in enumerate(pdf, start=1):

            text = page.get_text()
            current_heading = "General"
            section_text = []

            for line in text.splitlines():

                line = line.strip()

                if not line:
                    continue

                if re.match(r"^\d+\.\s+", line):

                    if section_text:
                        chunks.append({
                            "text": "\n".join(section_text),
                            "metadata": {
                                "source": file_name,
                                "page": page_number,
                                "section_heading": current_heading,
                                "creation_date": creation_date
                            }
                        })

                    current_heading = line
                    section_text = [line]

                else:
                    section_text.append(line)

            if section_text:
                chunks.append({
                    "text": "\n".join(section_text),
                    "metadata": {
                        "source": file_name,
                        "page": page_number,
                        "section_heading": current_heading,
                        "creation_date": creation_date
                    }
                })

        pdf.close()

    elif extension == ".docx":

        doc = Document(path)
        current_heading = "General"

        for paragraph in doc.paragraphs:

            if paragraph.style.name.startswith("Heading"):
                current_heading = paragraph.text

            elif paragraph.text.strip():

                chunks.append({
                    "text": paragraph.text,
                    "metadata": {
                        "source": file_name,
                        "page": 1,
                        "section_heading": current_heading,
                        "creation_date": creation_date
                    }
                })

    elif extension == ".xlsx":

        workbook = load_workbook(path, read_only=True)

        for sheet in workbook.worksheets:

            for row in sheet.iter_rows(values_only=True):

                text = " | ".join(
                    str(value) for value in row
                    if value is not None
                )

                if text.strip():

                    chunks.append({
                        "text": text,
                        "metadata": {
                            "source": file_name,
                            "page": sheet.title,
                            "section_heading": sheet.title,
                            "creation_date": creation_date
                        }
                    })

        workbook.close()

    return chunks


