"""Retrieval hibrida: penggabungan BM25 leksikal dan proyeksi semantik LSA dengan RRF."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Sequence

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize

from .documents import Chunk
from .retrieval import SearchResult, has_unmatched_equipment_code

_TOKEN_PATTERN = re.compile(r"(?u)\b\w+\b")


def _tokens(text: str) -> list[str]:
    return _TOKEN_PATTERN.findall(text.lower())


class HybridRetriever:
    """Gabungkan peringkat BM25 dan kemiripan semantik laten (LSA) melalui RRF."""

    def __init__(self, chunks: Sequence[Chunk], rrf_k: int = 60) -> None:
        if not chunks:
            raise ValueError("Hybrid retriever membutuhkan minimal satu chunk dokumen.")
        if rrf_k < 1:
            raise ValueError("rrf_k minimal bernilai 1.")
        self.chunks = list(chunks)
        self.rrf_k = rrf_k
        self._corpus = [f"{chunk.title} {chunk.text}" for chunk in self.chunks]
        self._build_bm25()
        self._build_dense_lsa()

    def _build_bm25(self) -> None:
        self.tokenized = [_tokens(text) for text in self._corpus]
        self.doc_lengths = np.asarray(
            [len(tokens) for tokens in self.tokenized], dtype=float
        )
        self.avg_doc_length = (
            float(self.doc_lengths.mean()) if len(self.doc_lengths) else 0.0
        )
        self.term_frequencies = [Counter(tokens) for tokens in self.tokenized]
        document_frequency: Counter[str] = Counter()
        for tokens in self.tokenized:
            document_frequency.update(set(tokens))
        total_docs = len(self.chunks)
        self.idf = {
            term: math.log(1.0 + (total_docs - frequency + 0.5) / (frequency + 0.5))
            for term, frequency in document_frequency.items()
        }

    def _build_dense_lsa(self) -> None:
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            strip_accents="unicode",
            ngram_range=(1, 2),
            sublinear_tf=True,
            max_features=50000,
            token_pattern=r"(?u)\b\w\w+\b",
        )
        self.tfidf_matrix = self.vectorizer.fit_transform(self._corpus)
        n_docs, n_features = self.tfidf_matrix.shape
        components = min(64, n_docs - 1, n_features - 1)
        self.svd: TruncatedSVD | None = None
        if components >= 2:
            try:
                self.svd = TruncatedSVD(
                    n_components=components, n_iter=7, random_state=42
                )
                self.dense_matrix = normalize(
                    self.svd.fit_transform(self.tfidf_matrix)
                )
                self.dense_backend = f"Semantik LSA ({components} dimensi)"
                return
            except (ValueError, np.linalg.LinAlgError):
                self.svd = None
        self.dense_matrix = normalize(self.tfidf_matrix.toarray())
        self.dense_backend = "Vektor TF-IDF Terpadu"

    def _bm25_scores(
        self, query_tokens: list[str], k1: float = 1.5, b: float = 0.75
    ) -> np.ndarray:
        scores = np.zeros(len(self.chunks), dtype=float)
        if not query_tokens or self.avg_doc_length <= 0:
            return scores
        for index, frequencies in enumerate(self.term_frequencies):
            doc_length = self.doc_lengths[index]
            denominator_norm = k1 * (1.0 - b + b * doc_length / self.avg_doc_length)
            for term in query_tokens:
                frequency = frequencies.get(term, 0)
                if frequency == 0:
                    continue
                idf = self.idf.get(term, 0.0)
                scores[index] += (
                    idf * frequency * (k1 + 1.0) / (frequency + denominator_norm)
                )
        return scores

    @staticmethod
    def _ranking(scores: np.ndarray, top_n: int) -> list[int]:
        ranked = np.argsort(scores)[::-1]
        return [int(index) for index in ranked[:top_n] if scores[index] > 0.0]

    def search(
        self,
        query: str,
        top_k: int = 4,
        threshold: float = 0.12,
        candidate_multiplier: int = 4,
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

        query_tokens = _tokens(query)
        pool_size = min(len(self.chunks), top_k * candidate_multiplier)
        bm25_scores = self._bm25_scores(query_tokens)
        bm25_rank = self._ranking(bm25_scores, pool_size)

        query_tfidf = self.vectorizer.transform([query.strip()])
        if self.svd is not None:
            query_dense = normalize(self.svd.transform(query_tfidf))
        else:
            query_dense = normalize(query_tfidf.toarray())

        if not np.any(query_dense):
            dense_scores = np.zeros(len(self.chunks), dtype=float)
        else:
            dense_scores = cosine_similarity(query_dense, self.dense_matrix).ravel()
        dense_rank = self._ranking(np.maximum(dense_scores, 0.0), pool_size)

        fused: dict[int, float] = {}
        for ranking in (bm25_rank, dense_rank):
            for rank, index in enumerate(ranking, start=1):
                fused[index] = fused.get(index, 0.0) + 1.0 / (self.rrf_k + rank)

        normalizer = 2.0 / (self.rrf_k + 1.0)
        ranked_fused = sorted(fused.items(), key=lambda item: item[1], reverse=True)
        results: list[SearchResult] = []
        for index, raw_score in ranked_fused:
            score = min(0.99, raw_score / normalizer)
            if score < threshold:
                continue
            results.append(SearchResult(chunk=self.chunks[index], score=float(score)))
            if len(results) >= top_k:
                break
        return results
