import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import BASE_DIR
from app.core.config import logger

# TODO: get the db paths from config
DB_PATH = os.path.join(BASE_DIR, "data", "rag.db")
DATABASE_URL = f"sqlite+aiosqlite:///{DB_PATH}"

# async engine
engine = create_async_engine(DATABASE_URL, echo=False, future=True)

# local session
AsyncSessionLocal = sessionmaker(
    bind=engine, class_=AsyncSession, expire_on_commit=False
)

# base class for models
Base = declarative_base()


async def get_db():
    """Dependency for FastAPI routes."""
    async with AsyncSessionLocal() as session:
        yield session


async def init_db():
    """Create database tables if they don't exist."""
    import app.models.document  # models should be registered before running for SQLAlchemy

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialized successfully")
