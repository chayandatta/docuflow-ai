import uvicorn
from fastapi import FastAPI
from app.api.routes import router as api_router
from app.core.config import APP_ENV, APP_PORT, logger, EMBED_MODEL
from app.core.database import init_db

app = FastAPI(title="Docuflow-ai", version="0.1.0", description="RAG Q&A system")

# All API routes
app.include_router(api_router, prefix="/api")


@app.on_event("startup")
async def startup_event():
    await init_db()
    # warming up the embedding model
    # because first time it is taking quite a long time
    _ = EMBED_MODEL.encode(["test"])
    logger.info("Embedding model warmed up")


if __name__ == "__main__":
    # uvicorn main:app --reload --port 8000
    logger.info(f"Running on port {APP_PORT}")
    uvicorn.run("main:app", host="0.0.0.0", port=APP_PORT, reload=(APP_ENV == "dev"))
