from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.core.database import get_db
from app.services.file_service import upload_and_save_file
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
        # simple check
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
async def upload_file(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    """
    [POST] endpoint:`/upload`
    API to upload the document
    """
    try:
        result = await upload_and_save_file(file, db)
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
