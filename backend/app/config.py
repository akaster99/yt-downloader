import os
from pathlib import Path

DOWNLOAD_DIR = Path(os.getenv("DOWNLOAD_DIR", "./downloads"))
FILE_TTL_SECONDS = int(os.getenv("FILE_TTL_SECONDS", "7200"))
MAX_WORKERS = int(os.getenv("MAX_WORKERS", "2"))
CLEANUP_INTERVAL_SECONDS = int(os.getenv("CLEANUP_INTERVAL_SECONDS", "3600"))

DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
