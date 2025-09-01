from __future__ import annotations
from pathlib import Path
from typing import List


def load_texts(paths: list[str]) -> List[str]:
    """Load .md and .txt files as raw strings from directories."""
    docs: List[str] = []
    for p in paths:
        base = Path(p)
        if not base.exists():
            continue
        if base.is_file() and base.suffix.lower() in {".md", ".txt"}:
            docs.append(base.read_text(encoding="utf-8", errors="ignore"))
        else:
            for fp in base.rglob("*"):
                if fp.is_file() and fp.suffix.lower() in {".md", ".txt"}:
                    docs.append(fp.read_text(encoding="utf-8", errors="ignore"))
    return docs

