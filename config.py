from pathlib import Path
from dotenv import load_dotenv
import os

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

load_dotenv()

# ── Paths ──────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"          # Drop your PDFs here

# ── Ollama ─────────────────────────────────────────────────────────────────
OLLAMA_BASE_URL   = "http://localhost:11434"
# LLM_MODEL         = "qwen2.5:3b"  
LLM_MODEL = "gpt-4o-mini"     # Main reasoning model
EMBEDDING_MODEL   = "nomic-embed-text" # For PDF chunk embeddings
EMBEDDING_DIM     = 768                # nomic-embed-text output dimension

# ── Qdrant ─────────────────────────────────────────────────────────────────
QDRANT_HOST       = "localhost"
QDRANT_PORT       = 6333
QDRANT_URL        = f"http://{QDRANT_HOST}:{QDRANT_PORT}"

# Collections
DRUG_COLLECTION   = "drug_knowledge"   # PDF chunks live here
MEM0_COLLECTION   = "mem0_memories"    # Managed by Mem0 — do not write directly

# ── Chunking ───────────────────────────────────────────────────────────────
CHUNK_SIZE        = 600   # Characters per chunk
CHUNK_OVERLAP     = 80    # Overlap between consecutive chunks
TOP_K             = 4     # Number of chunks to retrieve per query

# ── Tavily ─────────────────────────────────────────────────────────────────
TAVILY_API_KEY    = os.getenv("TAVILY_API_KEY")

# ── FastAPI ────────────────────────────────────────────────────────────────
API_HOST          = "0.0.0.0"
API_PORT          = 8000

# ── Mem0 user ──────────────────────────────────────────────────────────────
# A fixed user ID so Mem0 accumulates memories across all sessions.
DEFAULT_USER_ID   = "drug_agent_user"