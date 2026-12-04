
import pandas as pd
import os


def load_csv(file_path):
    """
    Load CSV data and convert each row into text.
    """

    dataframe = pd.read_csv(file_path)

    documents = []

    for index, row in dataframe.iterrows():

        row_text = ", ".join(
            f"{column}: {value}"
            for column, value in row.items()
        )

        document = {
            "text": row_text,
            "metadata": {
                "source": os.path.basename(file_path),
                "file_path": file_path,
                "file_type": "csv",
                "row": index + 1
            }
        }

        documents.append(document)

    return documents
