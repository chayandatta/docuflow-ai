from fastapi import APIRouter, UploadFile, File, Depends, BackgroundTasks, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.core.database import get_db
from app.services.file_service import upload_and_save_file
from app.services.rag_service import generate_answer, retrieve_chunks
from app.services.embedding_service import generate_embeddings_for_chunks
from app.models.document import UploadedDocument
from app.core.config import logger

router = APIRouter()


@router.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    """
    [GET] endpoint: `/health`
    Checks API and DB connectivity.
    """
    response = {"status": "ok", "message": "API backend is healthy"}
    db_status = "unknown"

    try:
        # simple check (this can be moved also to utilility func instead of keeping here)
        await db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
        response["status"] = "degraded"
        response["message"] = "Database connection issue"

    response["database"] = db_status
    logger.info(response)

    return JSONResponse(
        content=response, status_code=200 if db_status == "connected" else 503
    )


@router.post("/upload")
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """
    [POST] endpoint:`/upload`
    API to upload the document
    """
    try:
        result = await upload_and_save_file(file, db)
        document_id = result["id"]
        # background embedding generation
        background_tasks.add_task(generate_embeddings_for_chunks, document_id)
        logger.info(f"Background task scheduled for embeddings (doc_id={document_id})")

        return JSONResponse(
            content={"message": "File uploaded successfully", **result}, status_code=200
        )
    except HTTPException as e:
        # unsupported file format
        # resp = { "status": 400, "message": f"Unsupported file format: {e}"}
        # logger.error(resp)
        # return JSONResponse(resp)
        logger.warning(f"Rejected upload: unsupported type {file.content_type}")
        raise HTTPException(
            status_code=400, detail=f"Unsupported file type: {file.content_type}"
        )

    except Exception as e:
        # resp = { "status": 500, "message": f"File upload filed: {e}"}
        # logger.error(resp)
        # return JSONResponse(resp)
        logger.exception(f"Error saving file {file}: {e}")
        raise HTTPException(status_code=500, detail=f"Error saving file: {e}")


@router.post("/query")
async def query_documents(payload: dict, db: AsyncSession = Depends(get_db)):
    """
    Q&A API
    """
    # params
    document_id = payload.get("document_id")
    question = payload.get("question")

    if not document_id:
        raise HTTPException(
            status_code=400, detail="Both 'document_id' and 'question' are required"
        )

    # check document status
    doc = await db.get(UploadedDocument, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    if doc.processing_status != "ready":
        return JSONResponse(
            content={
                "message": f"Document {document_id} is still being processed. Please wait...",
                "status": doc.processing_status,
            },
            status_code=202,
        )
    elif not question:
        return JSONResponse(
            content={
                "message": f"Document {document_id} is processed. You can ask questions now.",
                "status": doc.processing_status,
            },
            status_code=200,
        )

    if question:
        chunks = await retrieve_chunks(question, db, document_id=document_id)
        logger.info(f"chunks are: {chunks}")
        answer = generate_answer(question, chunks)

        return JSONResponse(
            content={
                "document_id": document_id,
                "question": question,
                "chunks": chunks,
                "answer": answer,
            },
            status_code=200,
        )
