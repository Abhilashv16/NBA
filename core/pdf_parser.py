import fitz

def extract_pdf(data: bytes) -> str:
    doc = fitz.open(stream=data, filetype="pdf")
    pages = []
    for index, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        if text:
            pages.append(f"[Page {index}]\n{text}")
    if not pages:
        raise ValueError("No selectable text found. This may be a scanned PDF; OCR support is not configured yet.")
    return "\n\n".join(pages)
