import aiofiles
import os
import time
from fastapi import UploadFile, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.document import UploadedDocument
from app.core.config import UPLOAD_DIR
from app.core.config import logger
from app.services.text_extraction_service import process_and_store_chunks

# TODO: move to a constant file
# MIME types
ALLOWED_TYPES = ["application/pdf", "text/plain", "application/msword"]


# TODO: move to a helper file
def sanitize_filename(filename: str) -> str:
    return os.path.basename(filename).replace(" ", "_")


# This can be seperated as per concern (seperation of concern)
# upload_file and save_file
# which can be extended as different types of files to save
# and different places to upload (if needed)
async def upload_and_save_file(file: UploadFile, db: AsyncSession) -> dict:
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
            while chunk := await file.read(1024 * 1024):  # break into 1MB chunks
                await out_file.write(chunk)
    except Exception as e:
        # resp = { "status": 500, "message": f"Error saving file: {e}"}
        # logger.error(resp)
        # return JSONResponse(resp)
        logger.exception(f"Error saving file {filename}: {e}")
        raise HTTPException(status_code=500, detail=f"Error saving file: {e}")

    size = os.path.getsize(dest_path)

    new_doc = UploadedDocument(
        filename=filename,
        content_type=file.content_type,
        size_bytes=size,
        file_path=str(dest_path),
    )

    # TODO: extract the common calls & move into an utility function
    db.add(new_doc)
    await db.commit()
    await db.refresh(new_doc)

    num_chunks = await process_and_store_chunks(
        document_id=new_doc.id,
        file_path=str(dest_path),
        content_type=file.content_type,
        db=db,
    )

    new_doc.num_chunks = num_chunks
    await db.commit()

    logger.info(f"File uploaded and saved to DB: {filename}")

    return {
        "id": new_doc.id,
        "filename": new_doc.filename,
        "content_type": new_doc.content_type,
        "size_bytes": new_doc.size_bytes,
        "path": new_doc.file_path,
        "created_at": str(new_doc.created_at),
    }
