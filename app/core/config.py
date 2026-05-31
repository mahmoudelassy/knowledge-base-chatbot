from pathlib import Path

BASE_DIR=Path(__file__).resolve().parent.parent.parent

DATA_DIR=BASE_DIR / "data"
PDF_PATH= DATA_DIR / "Mahmoud-Elassy-Backend-Engineer-2026.pdf"

CHUNK_SIZE=500
CHUNK_OVERLAP=50

EMBEDDING_MODEL_NALE="text-embedding-3-large"

TOP_K=3