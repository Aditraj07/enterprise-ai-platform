from pathlib import Path

def parse_document(file_path: str) -> dict:
    path = Path(file_path)
    ext = path.suffix.lower()
    if ext == ".pdf":
        return _parse_pdf(file_path)
    elif ext == ".docx":
        return _parse_docx(file_path)
    elif ext in [".txt", ".md", ".py", ".js"]:
        return _parse_txt(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

def _parse_pdf(file_path):
    import fitz
    doc = fitz.open(file_path)
    text = "".join([page.get_text() for page in doc])
    return {"filename": Path(file_path).name, "extension": ".pdf", "content": text.strip(), "page_count": len(doc)}

def _parse_docx(file_path):
    from docx import Document
    doc = Document(file_path)
    text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
    return {"filename": Path(file_path).name, "extension": ".docx", "content": text.strip(), "page_count": 1}

def _parse_txt(file_path):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
    return {"filename": Path(file_path).name, "extension": Path(file_path).suffix.lower(), "content": text.strip(), "page_count": 1}

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list:
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunks.append(" ".join(words[i:i + chunk_size]))
        i += chunk_size - overlap
    return chunks
