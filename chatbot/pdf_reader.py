import pymupdf

def extract_text_from_pdf(file_path):
    with pymupdf.open(file_path) as document:
        extracted_text = ""

        for page in document:
            extracted_text += page.get_text()

    return extracted_text

if __name__ == "__main__":
    text = extract_text_from_pdf("sample.pdf")
    print(text)