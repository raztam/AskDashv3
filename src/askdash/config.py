"""Settings in one place: Ollama models, folders, chunking and retrieval.

Every value can be overridden with an environment variable, e.g.
    ASKDASH_CHAT_MODEL=llama3.2 uv run askdash ask "..."
"""

import os
from pathlib import Path

# --- Ollama -----------------------------------------------------------------
# Where the local Ollama server listens (the default Ollama port).
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

# The LLM that writes the answer. gemma4 is ~8B params, supports "thinking".
CHAT_MODEL = os.getenv("ASKDASH_CHAT_MODEL", "gemma4")

# gemma4 can "think" (reason) before answering. Slower, sometimes better.
# Pass this as `think=` to ollama.chat(). Start with False for speed.
CHAT_THINK = os.getenv("ASKDASH_CHAT_THINK", "false").lower() == "true"

# Low temperature = less creative, more faithful to the retrieved docs.
CHAT_TEMPERATURE = float(os.getenv("ASKDASH_CHAT_TEMPERATURE", "0.1"))

# The model that turns text into vectors. gemma4 can't do embeddings,
# so this must be a dedicated embedding model: `ollama pull nomic-embed-text`
EMBED_MODEL = os.getenv("ASKDASH_EMBED_MODEL", "nomic-embed-text")

# nomic-embed-text was trained with task prefixes: documents and questions
# get different prefixes. Prepend these before embedding.
EMBED_DOC_PREFIX = "search_document: "
EMBED_QUERY_PREFIX = "search_query: "

# --- Paths ------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DOCS_DIR = Path(os.getenv("ASKDASH_DOCS_DIR", PROJECT_ROOT / "data" / "docs"))

# --- Vector database ----------------------------------------------------------
# Postgres with pgvector, from docker-compose.yml (`docker compose up -d`).
# "postgresql+psycopg" = SQLAlchemy URL for the psycopg 3 driver.
DATABASE_URL = os.getenv(
    "ASKDASH_DATABASE_URL", "postgresql+psycopg://askdash:askdash@localhost:5433/askdash"
)

# File types the loader should read.
SUPPORTED_EXTENSIONS = {".md", ".txt", ".pdf"}

# --- Chunking ---------------------------------------------------------------
# Sizes in characters (~4 chars per token). nomic-embed-text handles long
# inputs, but smaller chunks make search more precise.
CHUNK_SIZE = int(os.getenv("ASKDASH_CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.getenv("ASKDASH_CHUNK_OVERLAP", "150"))

# --- Retrieval --------------------------------------------------------------
# How many chunks to put in the prompt.
TOP_K = int(os.getenv("ASKDASH_TOP_K", "4"))

# How to find chunks: "semantic" (embeddings), "keyword" (BM25), or "hybrid"
# (both, merged with Reciprocal Rank Fusion).
SEARCH_MODE = os.getenv("ASKDASH_SEARCH_MODE", "hybrid")

# In hybrid mode, how many results each search hands to the fusion step.
# More than TOP_K, so a chunk ranked 6th by one search can still win overall.
SEARCH_CANDIDATES = int(os.getenv("ASKDASH_SEARCH_CANDIDATES", "20"))

# The k in RRF's 1 / (k + rank). 60 is the value from the original paper:
# larger k flattens the gap between rank 1 and rank 10.
RRF_K = int(os.getenv("ASKDASH_RRF_K", "60"))
