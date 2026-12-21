"""The command line entry point.

Two commands:
  askdash index [folder]   load -> chunk -> embed -> save
  askdash ask "<question>" embed question -> search -> answer with citations

This file only wires the pipeline steps together. Each step lives in its own
module, built on LangChain: chunks are Documents, search is a retriever, and
the answer is a prompt | model | parser chain.
"""

import argparse
import sys
from pathlib import Path

import ollama
import sqlalchemy.exc

from askdash import answer, chunker, config, hybrid, loader, store


def cmd_index(args: argparse.Namespace) -> int:
    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"error: {folder} is not a folder", file=sys.stderr)
        return 1

    # Step 1: Load. -> Documents with {"source", "page"} metadata
    docs = loader.load_documents(folder)
    print(f"Loaded {len(docs)} documents from {folder}")
    if not docs:
        print("Nothing to index.", file=sys.stderr)
        return 1

    # Step 2: Chunk. -> smaller Documents, same metadata
    chunks = chunker.chunk_documents(docs)
    print(f"Split into {len(chunks)} chunks")

    # Steps 3 + 4: Embed every chunk and store it in Postgres.
    store.build_index(chunks)
    print(f"Embedded with {config.EMBED_MODEL} and stored in Postgres "
          f"table {store.table_name()}")
    return 0


def cmd_ask(args: argparse.Namespace) -> int:
    if args.no_rag:
        # Skip retrieval: just the model and the bare question, for comparison.
        print(answer.answer_without_context(args.question))
        return 0

    # Step 4a: Load what `index` saved.
    try:
        vector_store = store.load_index()
    except store.IndexNotFoundError:
        print("error: no index found. Run `askdash index` first.", file=sys.stderr)
        return 1

    # Step 4b: Search -> Documents, best first. Semantic search embeds the
    # question, keyword search matches its words, hybrid does both.
    retriever = hybrid.build_retriever(args.mode, vector_store, top_k=args.top_k)
    hits = retriever.invoke(args.question)

    # Step 5: Answer. -> (answer text, list of cited chunks)
    text, sources = answer.answer_question(args.question, hits)

    print(text)
    if sources:
        print("\nSources:")
        for i, src in enumerate(sources, start=1):
            page = f", page {src.metadata['page']}" if src.metadata.get("page") else ""
            print(f"  [{i}] {src.metadata['source']}{page}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="askdash", description="Ask questions about your org's docs."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_index = sub.add_parser("index", help="Build the search index from a folder of docs")
    p_index.add_argument(
        "folder", nargs="?", default=config.DOCS_DIR,
        help=f"Folder of .md/.txt/.pdf files (default: {config.DOCS_DIR})",
    )
    p_index.set_defaults(func=cmd_index)

    p_ask = sub.add_parser("ask", help="Ask a question about the indexed docs")
    p_ask.add_argument("question", help="Your question, in quotes")
    p_ask.add_argument(
        "-k", "--top-k", type=int, default=config.TOP_K,
        help=f"How many chunks to retrieve (default: {config.TOP_K})",
    )
    p_ask.add_argument(
        "--no-rag", action="store_true",
        help="Ask the model directly, without searching the docs (to compare)",
    )
    p_ask.add_argument(
        "--mode", choices=hybrid.MODES, default=config.SEARCH_MODE,
        help=f"How to search the docs (default: {config.SEARCH_MODE})",
    )
    p_ask.set_defaults(func=cmd_ask)

    return parser


def main() -> None:
    args = build_parser().parse_args()
    try:
        sys.exit(args.func(args))
    except ollama.ResponseError as e:
        if e.status_code == 404:
            sys.exit(f"error: an Ollama model is missing ({e.error}). "
                     f"Pull it with: ollama pull <model>")
        raise
    except ConnectionError:
        sys.exit(f"error: can't reach Ollama at {config.OLLAMA_HOST}. Is it running?")
    except sqlalchemy.exc.OperationalError:
        sys.exit("error: can't reach Postgres. Start it with: docker compose up -d")


if __name__ == "__main__":
    main()
