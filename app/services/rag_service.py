import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.embedding_service import load_faiss_index
from app.core.config import logger, EMBED_MODEL
from app.models.document import DocumentChunk


async def retrieve_chunks(question: str, db, document_id: int, top_k: int = 3):
    """Embed question -> query FAISS -> return top chunks"""
    try:
        index = load_faiss_index()
        query_vector = EMBED_MODEL.encode([question]).astype("float32")
        distances, indices = index.search(query_vector, top_k)

        chunk_ids = [int(i) for i in indices[0] if i >= 0]
        if not chunk_ids:
            logger.warn("No chunk id found")
            return []

        result = await db.execute(
            select(DocumentChunk.text)
            .where(DocumentChunk.document_id == document_id)
            .where(DocumentChunk.id.in_(chunk_ids))
        )

        logger.info(
            f"Retrieving {len(chunk_ids)} chunks for doc_id={document_id}: {chunk_ids}"
        )
        return [r[0] for r in result.fetchall()]
    except Exception as e:
        logger.exception(f"Embedding job crashed for doc_id={document_id}: {e}")


def generate_answer(question: str, context_chunks: list[str]) -> str:
    """Generate answer based on retrieved context"""
    if not context_chunks:
        return "I couldn’t find relevant information in the uploaded documents."

    # Simple context merge
    # can be replaced this with Ollama / llama.cpp
    context = "\n".join(context_chunks[:3])
    answer = f"Based on the documents, here's what I found:\n\n{context}"
    return answer
