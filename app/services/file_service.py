import aiofiles
import os
import time
from fastapi import UploadFile, HTTPException
from app.core.config import UPLOAD_DIR
from app.core.config import logger


# MIME types
ALLOWED_TYPES = ["application/pdf", "text/plain", "application/msword"]


def sanitize_filename(filename: str) -> str:
    return os.path.basename(filename).replace(" ", "_")


async def upload_and_save_file(file: UploadFile) -> dict:
    filename = sanitize_filename(file.filename)

    if file.content_type not in ALLOWED_TYPES:
        # resp = { "status": 400, "message": f"Unsupported file type: {file.content_type}"}
        # return JSONResponse(resp)
        logger.warning(f"Rejected upload: unsupported type {file.content_type}")
        raise HTTPException(
            status_code=400, detail=f"Unsupported file type: {file.content_type}"
        )

    dest_path = UPLOAD_DIR / filename

    # Avoid overwriting existing files
    if dest_path.exists():
        base, ext = os.path.splitext(filename)
        filename = f"{base}_{int(time.time())}{ext}"
        dest_path = UPLOAD_DIR / filename

    try:
        async with aiofiles.open(dest_path, "wb") as out_file:
            while chunk := await file.read(1024 * 1024):  # 1MB
                await out_file.write(chunk)
    except Exception as e:
        # resp = { "status": 500, "message": f"Error saving file: {e}"}
        # logger.error(resp)
        # return JSONResponse(resp)
        logger.exception(f"Error saving file {filename}: {e}")
        raise HTTPException(status_code=500, detail=f"Error saving file: {e}")

    size = os.path.getsize(dest_path)
    obj = {
        "filename": filename,
        "path": str(dest_path),
        "content_type": file.content_type,
        "size_bytes": size,
    }
    logger.info(obj)
    return obj
