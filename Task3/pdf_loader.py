
from pypdf import PdfReader
import os


def load_pdf(file_path):
    """
    Load a PDF document and extract its text with metadata.
    """

    reader = PdfReader(file_path)

    documents = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text()

        if text and text.strip():

            document = {
                "text": text,
                "metadata": {
                    "source": os.path.basename(file_path),
                    "file_path": file_path,
                    "file_type": "pdf",
                    "page": page_number
                }
            }

            documents.append(document)

    return documents
