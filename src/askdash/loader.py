"""Step 1: Load. Read every .md / .txt / .pdf file in a folder into plain text.

Returns a list of documents shaped like:
    {"text": "...", "source": "handbook.md", "page": None}

Text files become one document each. PDFs become one document per page, with
the page number (counted from 1) so answers can cite "security-training.pdf,
page 3".
"""

import sys
from pathlib import Path

from pypdf import PdfReader

from askdash import config


def load_documents(folder: Path) -> list[dict]:
    """Read every supported file under `folder`, subfolders included."""
    folder = Path(folder)
    docs = []
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in config.SUPPORTED_EXTENSIONS:
            continue
        if any(part.startswith(".") for part in path.relative_to(folder).parts):
            continue  # skip hidden files and folders like .git

        # Cite files by their path inside the docs folder, e.g. "hr/handbook.md".
        source = path.relative_to(folder).as_posix()
        try:
            if path.suffix.lower() == ".pdf":
                docs.extend(_load_pdf(path, source))
            else:
                docs.extend(_load_text(path, source))
        except Exception as e:  # one broken file shouldn't stop the whole index
            print(f"warning: skipped {source}: {e}", file=sys.stderr)
    return docs


def _load_text(path: Path, source: str) -> list[dict]:
    # errors="replace" turns any bytes that aren't valid UTF-8 into "?"
    # instead of crashing on them.
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.strip():
        return []
    return [{"text": text, "source": source, "page": None}]


def _load_pdf(path: Path, source: str) -> list[dict]:
    docs = []
    for number, page in enumerate(PdfReader(path).pages, start=1):
        text = page.extract_text() or ""
        if text.strip():  # scanned pages have no text layer: skip them
            docs.append({"text": text, "source": source, "page": number})
    return docs
