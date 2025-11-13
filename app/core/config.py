import os
import logging
from pathlib import Path
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

# base directory
BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")

# data & upload directory
DATA_DIR = Path(os.getenv("DATA_DIR", "./data"))
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "./data/uploads"))

# make sure upload directory exists
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# app envs & port
APP_ENV = os.getenv("APP_ENV", "dev")
APP_PORT = int(os.getenv("APP_PORT", 8000))

# load embedding model
# EMBED_MODEL = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2") # taking a lot of time to embed
EMBED_MODEL = SentenceTransformer("sentence-transformers/paraphrase-MiniLM-L3-v2")

# path for FAISS index
VECTOR_STORE_PATH = BASE_DIR / "data" / "vector_store.index"

# test directory
TESTS_DIR = BASE_DIR / "tests"

# log
LOG_DIR = Path(os.getenv("LOG_DIR", "./logs"))
LOG_FILE = f"{LOG_DIR}/app.log"

# make sure log dir exists
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Log configure
log_level = logging.DEBUG if APP_ENV == "dev" else logging.INFO

logging.basicConfig(
    level=log_level,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler()],
)

# TODO: moove the log related code into a helper file
logger = logging.getLogger(__name__)
logger.info(f"Starting Docuflow-AI in {APP_ENV} mode...")
