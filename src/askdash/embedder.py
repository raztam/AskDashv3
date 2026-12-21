"""Step 3: Embed. Turn text into vectors with a local Ollama embedding model.

Chunks and questions are embedded with different prefixes (see config): the
nomic-embed-text model was trained that way, and search is worse without them.

Every vector is normalized to length 1, so the store can get cosine similarity
with a plain dot product.
"""

import numpy as np
import ollama

from askdash import config

# How many texts to send to Ollama in one request.
BATCH_SIZE = 32

_client = ollama.Client(host=config.OLLAMA_HOST)


def embed_texts(texts: list[str]) -> np.ndarray:
    """Embed document chunks. Returns an array of shape (len(texts), dim)."""
    prefixed = [config.EMBED_DOC_PREFIX + t for t in texts]
    vectors = []
    for i in range(0, len(prefixed), BATCH_SIZE):
        vectors.extend(_embed(prefixed[i : i + BATCH_SIZE]))
    return _normalize(np.array(vectors, dtype=np.float32))


def embed_query(question: str) -> np.ndarray:
    """Embed one question. Returns a vector of shape (dim,)."""
    vectors = _embed([config.EMBED_QUERY_PREFIX + question])
    return _normalize(np.array(vectors, dtype=np.float32))[0]


def _embed(batch: list[str]) -> list[list[float]]:
    try:
        return _client.embed(model=config.EMBED_MODEL, input=batch).embeddings
    except ollama.ResponseError as e:
        if e.status_code == 404:
            raise SystemExit(
                f"error: embedding model {config.EMBED_MODEL!r} not found. "
                f"Run: ollama pull {config.EMBED_MODEL}"
            ) from e
        raise
    except ConnectionError as e:
        raise SystemExit(
            f"error: can't reach Ollama at {config.OLLAMA_HOST}. Is it running?"
        ) from e


def _normalize(vectors: np.ndarray) -> np.ndarray:
    """Scale each row to length 1 (leaving all-zero rows alone)."""
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors / np.where(norms == 0, 1, norms)
