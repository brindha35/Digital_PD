import pymupdf
import json
import os
import time


pdf_path = "data/policy.pdf"

doc = pymupdf.open(pdf_path)

print("Total Pages:", len(doc))

# Step 1: Extract text page by page
for page_number, page in enumerate(doc):

    start_time = time.perf_counter()

    text = page.get_text()

    end_time = time.perf_counter()

    extraction_time = end_time - start_time

    print(f"\n--- Page {page_number + 1} ---")
    print(text)

    print(f"Extraction Time: {extraction_time:.4f} seconds")

# Step 2: Extract first 3 layout blocks
page = doc[0]

blocks = page.get_text("blocks")

print("\nFirst 3 Blocks of Page 1:")

for block in blocks[:3]:
    print(block)


# Step 3: Detect headings
headings = []

for page_number, page in enumerate(doc):

    data = page.get_text("dict")

    for block in data["blocks"]:

        if "lines" in block:

            for line in block["lines"]:

                for span in line["spans"]:

                    if span["size"] >= 18:

                        heading = span["text"].strip()

                        if heading:
                            headings.append(
                                (heading, page_number + 1)
                            )

print("\nDetected Headings:")
print(headings)




# Step 4: Save each page as JSON

os.makedirs("output", exist_ok=True)

for page_number, page in enumerate(doc):

    page_text = page.get_text()

    page_headings = [
        heading
        for heading, heading_page in headings
        if heading_page == page_number + 1
    ]

    page_data = {
        "source": os.path.basename(pdf_path),
        "page": page_number + 1,
        "text": page_text,
        "headings": page_headings
    }

    file_path = f"output/page_{page_number + 1}.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(page_data, file, indent=4, ensure_ascii=False)

print("\nJSON files saved successfully!")

# Close PDF at the end
doc.close()