import os
import nltk
from pypdf import PdfReader
from docx import Document as DocxDocument
from app.models.document import DocumentChunk
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import logger

# natural language toolkit
# with punkt sentence tokenizer
# https://www.nltk.org/api/nltk.tokenize.punkt.html#module-nltk.tokenize.punkt
nltk.download("punkt", quiet=True)

# characters per chunk (approx ~200 tokens)
CHUNK_SIZE = 800
OVERLAP = 200


async def extract_text_from_file(file_path: str, content_type: str) -> str:
    """Extract raw text from different content_type file"""

    text = ""

    # this supports 3 types of contents for now
    if content_type == "application/pdf":
        reader = PdfReader(file_path)
        text = "\n".join([page.extract_text() or "" for page in reader.pages])
    elif (
        content_type
        == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    ):
        doc = DocxDocument(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
    elif content_type == "text/plain":
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    else:
        raise ValueError(f"Unsupported content type: {content_type}")

    return text.strip()


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = OVERLAP):
    """split texts into overlapping chunks"""

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks


async def process_and_store_chunks(
    document_id: int, file_path: str, content_type: str, db: AsyncSession
):
    """Extract -> chunk -> save into database"""
    logger.info(f"Extracting text from: {file_path}")

    text = await extract_text_from_file(file_path, content_type)
    chunks = chunk_text(text)

    for idx, chunk in enumerate(chunks):
        doc_chunk = DocumentChunk(document_id=document_id, chunk_index=idx, text=chunk)
        db.add(doc_chunk)

    await db.commit()
    logger.info(f"Stored {len(chunks)} chunks for document_id={document_id}")

    return len(chunks)
