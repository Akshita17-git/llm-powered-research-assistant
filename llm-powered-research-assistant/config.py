import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY", "")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
MAX_MB = 20
CHUNK_SIZE, OVERLAP, TOP_K = 900, 150, 5
MAX_CONTEXT = 60_000  # characters sent per whole-document task
