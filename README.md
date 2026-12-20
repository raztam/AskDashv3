# Ask Dash

A private, local org knowledge assistant. Week 1 goal: a CLI that answers a question
from a folder of documents and cites its source. Everything runs locally with Ollama.

## Week 1 pipeline

```
docs folder -> load -> chunk -> embed -> store      (askdash index data/docs)
question    -> embed -> search top-k -> prompt LLM -> answer + [citations]   (askdash ask "...")
```

| File | Step |
|---|---|
| `src/askdash/config.py` | Settings: models, paths, chunk size, top-k |
| `src/askdash/loader.py` | Load .md / .txt / .pdf into text with source info |
| `src/askdash/chunker.py` | Split text into overlapping chunks |
| `src/askdash/embedder.py` | Text to vectors via Ollama |
| `src/askdash/store.py` | Save the index, naive cosine search |
| `src/askdash/answer.py` | Prompt with numbered chunks, answer with citations |
| `src/askdash/cli.py` | `index` and `ask` commands |

Put your documents in `data/docs/`.

## Setup

```bash
uv sync
ollama pull nomic-embed-text   # embedding model (~274 MB)
uv run pytest
```
