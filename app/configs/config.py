from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

UPLOAD_DIR = BASE_DIR / "app" / "data" / "uploads"
MAX_FILE_SIZE_MB = 100

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
