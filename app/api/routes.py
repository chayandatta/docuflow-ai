from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.file_service import upload_and_save_file
from app.core.config import logger

router = APIRouter()


@router.get("/health")
def health_check():
    """
    [GET] endpoint:`/health`
    API to check health
    """
    resp = {"status": 200, "message": "API backend is healthy"}
    logger.info(resp)
    return JSONResponse(resp)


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
