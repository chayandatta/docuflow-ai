from pathlib import Path
import os
import logging

DATA_DIR = Path("data")
UPLOAD_DIR = DATA_DIR / "uploads"

LOG_DIR = "logs"
LOG_FILE = f"{LOG_DIR}/app.log"

# Ensure folder exists
UPLOAD_DIR.mkdir(parents=True, exist_ok=True) #upload dir
os.makedirs(LOG_DIR, exist_ok=True) # log dir

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()  # still print to console
    ]
)

logger = logging.getLogger(__name__)
logger.info("Log starting...")