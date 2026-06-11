from pypdf import PdfReader


def extract_text_from_pdf(file):
    """Extract and return text from an uploaded PDF file."""
    # Create a PDF reader object using the uploaded file.
    reader = PdfReader(file)

    # Store text from each page in this list.
    text_parts = []

    # Go through every page and extract its text.
    for page in reader.pages:
        page_text = page.extract_text()

        # Some PDF pages may not contain readable text.
        if page_text:
            text_parts.append(page_text)

    # Join all page text into one string and return it.
    return "\n".join(text_parts)
