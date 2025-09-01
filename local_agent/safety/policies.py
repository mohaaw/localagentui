from __future__ import annotations

from typing import List


def is_destructive_text(text: str, keywords: List[str]) -> bool:
    """Quick heuristic: presence of destructive keywords."""
    tl = text.lower()
    for k in keywords:
        if k.strip().lower() in tl:
            return True
    return False

