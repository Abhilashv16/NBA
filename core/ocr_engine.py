"""Optional OCR placeholder.

Install Tesseract separately and add pytesseract + Pillow if scanned CV PDFs
must be supported. The current PDF parser intentionally raises a clear error
rather than silently returning empty candidate data.
"""
def ocr_pdf(_pdf_bytes: bytes) -> str:
    raise NotImplementedError("OCR is not configured. Install Tesseract and implement this adapter.")
