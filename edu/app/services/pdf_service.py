import fitz
import os

def extract_text_from_pdf(file_path):
    """
    Extracts all text from a PDF file using PyMuPDF (fitz).
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF file not found at: {file_path}")

    try:
        doc = fitz.open(file_path)
        text = ""
        for page in doc:
            page_text = page.get_text()
            if page_text:
                text += page_text + "\n"
        doc.close()
        return text.strip()
    except Exception as e:
        # Log error or return empty string
        print(f"Error extracting PDF text: {e}")
        return ""
