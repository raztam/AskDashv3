# Ask Dash

A private, local org knowledge assistant. Week 1 goal: a CLI that answers a question
from a folder of documents and cites its source. Everything runs locally with Ollama.

## Pipeline (LangChain)

```
docs folder -> load -> chunk -> embed -> store      (askdash index)
question    -> search top-k -> prompt LLM -> answer + [citations]   (askdash ask "...")
```

The pipeline is built on LangChain since week 2. The hand-written week 1 version
(numpy search, own chunker) is kept on the `pre-langchain` branch.

| File | Step | LangChain part |
|---|---|---|
| `src/askdash/config.py` | Settings: models, paths, chunk size, top-k, search mode | |
| `src/askdash/loader.py` | Load .md / .txt / .pdf into Documents with source and page | `Document` |
| `src/askdash/chunker.py` | Split into overlapping chunks | `RecursiveCharacterTextSplitter` |
| `src/askdash/embedder.py` | Text to vectors via Ollama, with nomic task prefixes | `OllamaEmbeddings` (subclassed) |
| `src/askdash/store.py` | Vector store: Postgres + pgvector (HNSW index), one table per embedding model | `PGVectorStore` (langchain-postgres) |
| `src/askdash/keyword_search.py` | BM25 keyword search (bm25s) | custom `BaseRetriever` |
| `src/askdash/hybrid.py` | Retriever per mode: semantic, keyword, hybrid (RRF) | `EnsembleRetriever` |
| `src/askdash/answer.py` | Prompt with numbered chunks, answer with citations | `ChatPromptTemplate \| ChatOllama \| StrOutputParser` |
| `src/askdash/metrics.py` | MAP@K, MRR for the eval | |
| `src/askdash/cli.py` | `index` and `ask` commands | |

`uv run askdash ask "..." --mode {hybrid,semantic,keyword}` picks the search, `--no-rag`
asks the model without documents.

## Eval

`uv run python scripts/compare_modes.py <label>` runs the questions in
`scripts/eval_questions.py` through every mode and writes `eval/<label>.md` and `.json`
(MAP@K, MRR, hit rates, answer correctness). Add `--retrieval-only` to skip the LLM.

Put your documents in `data/docs/`.

## Setup

```bash
uv sync
ollama pull nomic-embed-text   # embedding model (~274 MB)
docker compose up -d           # Postgres + pgvector on localhost:5433
uv run askdash index
uv run pytest
```
