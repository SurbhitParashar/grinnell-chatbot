from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[3]
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
INDEX_FILE = PROCESSED_DATA_DIR / "index.json"

CHUNK_SIZE = 700
CHUNK_OVERLAP = 120
TOP_K = 4

for folder in (RAW_DATA_DIR, PROCESSED_DATA_DIR):
    folder.mkdir(parents=True, exist_ok=True)
