import fitz
import io
from docx import Document
from typing import Union, BinaryIO

def parse_pdf(file_bytes: bytes) -> str:
    text = ""
    doc = fitz.open(stream=file_bytes, doc_type="pdf")
    for page in doc:
        text += page.get_text()
    doc.close()
    return text.strip()

def parse_docx(file_bytes: bytes) -> str:
    doc = Document(io.BytesIO(file_bytes))
    text = "\n".join([para.text for para in doc.paragraphs])
    return text.strip()

def parse_contract(file: Union[bytes, BinaryIO], filename: str) -> str:
    if filename.endswith(".pdf"):
        content = file.read() if hasattr(file, 'read') else file
        return parse_pdf(content)
    elif filename.endswith(".docx"):
        content = file.read() if hasattr(file, 'read') else file
        return parse_docx(content)
    elif filename.endswith(".txt"):
        content = file.read() if hasattr(file, 'read') else file
        return content.decode("utf-8").strip()
    else:
        raise ValueError(f"不支持的文件格式: {filename}")
