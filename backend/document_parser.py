import os
from pypdf import PdfReader
try:
    import docx
except ImportError:
    docx = None

def parse_txt(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()

def parse_pdf(file_path):
    reader = PdfReader(file_path)
    text = []
    for i, page in enumerate(reader.pages):
        page_text = page.extract_text() or ""
        if page_text.strip():
            text.append(f"--- PAGE {i+1} ---\n{page_text}")
    return "\n".join(text)

def parse_docx(file_path):
    if docx is None:
        raise ImportError("python-docx is not installed. Please run pip install python-docx")
    doc = docx.Document(file_path)
    text = []
    for para in doc.paragraphs:
        if para.text.strip():
            text.append(para.text)
    
    # Process tables if any
    for table in doc.tables:
        for row in table.rows:
            row_data = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_data:
                text.append(" | ".join(row_data))
                
    return "\n".join(text)

def parse_document(file_path):
    _, ext = os.path.splitext(file_path.lower())
    if ext == '.pdf':
        return parse_pdf(file_path)
    elif ext == '.docx':
        return parse_docx(file_path)
    elif ext in ['.txt', '.md', '.json', '.csv']:
        return parse_txt(file_path)
    else:
        # Fallback to standard text reading
        try:
            return parse_txt(file_path)
        except Exception:
            raise ValueError(f"Unsupported file format: {ext}")
