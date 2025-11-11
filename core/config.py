import os
import logging
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = Path(os.getenv("DATA_DIR", "./data"))
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "./data/uploads"))

LOG_DIR = Path(os.getenv("LOG_DIR", "./logs"))
LOG_FILE = f"{LOG_DIR}/app.log"

# Ensure folder exists
UPLOAD_DIR.mkdir(parents=True, exist_ok=True) #upload dir
LOG_DIR.mkdir(parents=True, exist_ok=True) # log dir

# App envs & port
APP_ENV = os.getenv("APP_ENV", "dev")
APP_PORT = int(os.getenv("APP_PORT", 8000))

# Log configure
log_level = logging.DEBUG if APP_ENV == "dev" else logging.INFO

logging.basicConfig(
    level=log_level,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
logger.info(f"Starting Docuflow-AI in {APP_ENV} mode...")