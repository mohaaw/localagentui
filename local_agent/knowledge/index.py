from __future__ import annotations

import re
from typing import List
from local_agent.knowledge.loader import load_texts


class KnowledgeIndex:
    """
    Simple keyword-scoring retriever over local text files (no external deps).
    """

    def __init__(self, paths: list[str]):
        self.docs = load_texts(paths)

    def search(self, query: str, top_k: int = 5) -> List[str]:
        if not self.docs:
            return []
        terms = [t for t in re.split(r"[^a-z0-9]+", query.lower()) if t]
        scores = []
        for doc in self.docs:
            dl = doc.lower()
            score = sum(dl.count(t) for t in terms)
            scores.append((score, doc))
        scores.sort(key=lambda x: x[0], reverse=True)
        return [doc for s, doc in scores[:top_k] if s > 0]

