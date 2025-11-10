from fastapi import FastAPI
from app.api.routes import router as api_router

app = FastAPI(
    title="Docuflow-ai",
    version="0.1.0",
    description="RAG Q&A system"
)

# All API routes
app.include_router(api_router, prefix="/api")
