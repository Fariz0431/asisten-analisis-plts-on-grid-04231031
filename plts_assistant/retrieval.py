"""Retrieval leksikal menggunakan TF-IDF dan cosine similarity."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Sequence

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .documents import Chunk

_ALLOWED_TECH_TOKENS = {"PM10", "PM25", "CO2", "STC25", "DC24", "AC220", "AC380"}
_EQUIPMENT_CODE_RE = re.compile(r"\b[A-Z]{1,5}[-_]?\d{2,6}\b")


@dataclass(frozen=True)
class SearchResult:
    chunk: Chunk
    score: float


def extract_equipment_codes(query: str) -> list[str]:
    """Ambil kode spesifik seperti kode alarm (E031, A999) atau seri perangkat (SUN2000)."""
    candidates = _EQUIPMENT_CODE_RE.findall(query.upper())
    return [
        code
        for code in candidates
        if code not in _ALLOWED_TECH_TOKENS
        and not re.fullmatch(r"D\d{1,2}(?:-C\d{3})?", code)
    ]


def has_unmatched_equipment_code(query: str, chunks: Sequence[Chunk]) -> bool:
    """Periksa apakah query menanyakan kode alarm/model spesifik yang tidak ada di korpus."""
    codes = extract_equipment_codes(query)
    if not codes:
        return False
    corpus_upper = "\n".join(
        f"{chunk.title}\n{chunk.text}".upper() for chunk in chunks
    )
    return any(code not in corpus_upper for code in codes)


class TfidfRetriever:
    """Baseline retrieval TF-IDF sesuai rancangan sistem."""

    def __init__(self, chunks: Sequence[Chunk]) -> None:
        if not chunks:
            raise ValueError("Retriever membutuhkan minimal satu chunk dokumen.")
        self.chunks = list(chunks)
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            strip_accents="unicode",
            ngram_range=(1, 2),
            sublinear_tf=True,
            max_features=50000,
            token_pattern=r"(?u)\b\w\w+\b",
        )
        corpus = [f"{chunk.title} {chunk.text}" for chunk in self.chunks]
        self.matrix = self.vectorizer.fit_transform(corpus)

    def search(
        self,
        query: str,
        top_k: int = 4,
        threshold: float = 0.12,
        *,
        enforce_identifier_guard: bool = True,
    ) -> list[SearchResult]:
        if not query or not query.strip():
            raise ValueError("Pertanyaan tidak boleh kosong.")
        if top_k < 1:
            raise ValueError("top_k minimal bernilai 1.")
        if not 0.0 <= threshold <= 1.0:
            raise ValueError("threshold harus berada pada rentang 0 sampai 1.")

        if enforce_identifier_guard and has_unmatched_equipment_code(query, self.chunks):
            return []

        query_vector = self.vectorizer.transform([query.strip()])
        scores = cosine_similarity(query_vector, self.matrix).ravel()
        ranked_indices = scores.argsort()[::-1]

        results: list[SearchResult] = []
        for index in ranked_indices:
            score = float(scores[index])
            if score < threshold:
                continue
            results.append(SearchResult(chunk=self.chunks[int(index)], score=score))
            if len(results) >= top_k:
                break
        return results
