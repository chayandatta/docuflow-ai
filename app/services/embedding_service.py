import faiss
import numpy as np
import os
from sqlalchemy import text as sql_text
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal
from app.models.document import DocumentChunk
from app.core.config import BASE_DIR
from app.core.config import logger, VECTOR_STORE_PATH, EMBED_MODEL
from app.models.document import UploadedDocument


async def generate_embeddings_for_chunks(document_id: int):
    """Fetch all chunks w/o embeddings -> embed them -> store in FAISS & in database"""

    try:
        logger.info(f"Starting embedding generation for doc_id={document_id}")
        async with AsyncSessionLocal() as db:
            doc = await db.get(UploadedDocument, document_id)
            if not doc:
                logger.error(f"Document ID {document_id} not found.")
                return

            doc.processing_status = "processing"
            await db.commit()

            result = await db.execute(
                sql_text(
                    "SELECT id, text FROM document_chunks WHERE document_id = :doc_id AND embedding IS NULL"
                ),
                {"doc_id": document_id},
            )

            rows = result.fetchall()

            if not rows:
                logger.info(f"No new chunks to embed for {document_id}")
                doc.processing_status = "ready"
                await db.commit()
                return

            vectors = []
            ids = []

            for chunk_id, text in rows:
                embedding = EMBED_MODEL.encode(text)
                vectors.append(embedding)
                ids.append(chunk_id)
                # Store embedding in DB
                chunk = await db.get(DocumentChunk, chunk_id)
                chunk.embedding = embedding.tobytes()
                db.add(chunk)

            await db.commit()

            # Save to FAISS
            vectors_np = np.array(vectors, dtype=np.float32)
            # https://www.pinecone.io/learn/series/faiss/faiss-tutorial/
            index = faiss.IndexFlatL2(vectors_np.shape[1])
            index.add(vectors_np)
            faiss.write_index(index, str(VECTOR_STORE_PATH))

            doc.processing_status = "ready"
            await db.commit()

            logger.info(f"Embeddings generated for document_id={document_id}")
    except Exception as e:
        logger.exception(f"Embedding job crashed for doc_id={document_id}: {e}")


def load_faiss_index():
    """Load FAISS index from disk"""
    if not os.path.exists(VECTOR_STORE_PATH):
        raise FileNotFoundError("FAISS index not found. Run embedding first.")
    return faiss.read_index(str(VECTOR_STORE_PATH))
