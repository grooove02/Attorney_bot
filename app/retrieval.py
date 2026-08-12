from __future__ import annotations

from dataclasses import dataclass
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass(slots=True)
class SearchHit:
    document_name: str
    page: int | None
    chunk_index: int
    score: float
    text: str


def retrieve(query: str, rows: list[tuple], top_k: int = 6) -> list[SearchHit]:
    if not rows:
        return []

    texts = [row[4] for row in rows]

    # A lightweight local retrieval layer. This keeps the demo reproducible
    # without requiring a hosted vector database.
    vectorizer = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        max_features=12000,
        stop_words="english",
    )

    matrix = vectorizer.fit_transform(texts)
    query_vector = vectorizer.transform([query])
    scores = cosine_similarity(query_vector, matrix).ravel()

    ranked = np.argsort(scores)[::-1][:top_k]
    return [
        SearchHit(
            document_name=rows[i][1],
            page=rows[i][2],
            chunk_index=rows[i][3],
            score=float(scores[i]),
            text=rows[i][4],
        )
        for i in ranked
        if scores[i] > 0
    ]
