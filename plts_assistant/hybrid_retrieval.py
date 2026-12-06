"""Hybrid retrieval: BM25 + dense LSA vectors + Reciprocal Rank Fusion.

Dense LSA is deliberately used as the built-in dense backend so the prototype
can run without downloading a large neural embedding model. It is a latent
semantic projection of TF-IDF vectors, not a transformer sentence embedding.
"""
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
from .retrieval import SearchResult


_TOKEN_PATTERN = re.compile(r"(?u)\b\w+\b")
_IDENTIFIER_PATTERN = re.compile(r"\b[A-Z]{1,5}[-_]?\d{2,6}\b")


def _tokens(text: str) -> list[str]:
    return _TOKEN_PATTERN.findall(text.lower())


def _has_unknown_identifier(query: str, chunks: Sequence[Chunk]) -> bool:
    identifiers = _IDENTIFIER_PATTERN.findall(query.upper())
    if not identifiers:
        return False
    corpus = "\n".join(chunk.text.upper() for chunk in chunks)
    return any(identifier not in corpus for identifier in identifiers)


class HybridRetriever:
    """Gabungkan ranking BM25 dan dense LSA menggunakan normalized RRF."""

    def __init__(self, chunks: Sequence[Chunk], rrf_k: int = 60) -> None:
        if not chunks:
            raise ValueError("Hybrid retriever tidak dapat dibuat tanpa chunk dokumen.")
        if rrf_k < 1:
            raise ValueError("rrf_k minimal 1.")
        self.chunks = list(chunks)
        self.rrf_k = rrf_k
        self._build_bm25()
        self._build_dense_lsa()

    def _build_bm25(self) -> None:
        self.tokenized = [_tokens(chunk.text) for chunk in self.chunks]
        self.doc_lengths = np.asarray([len(tokens) for tokens in self.tokenized], dtype=float)
        self.avg_doc_length = float(self.doc_lengths.mean()) if len(self.doc_lengths) else 0.0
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
        self.tfidf_matrix = self.vectorizer.fit_transform([chunk.text for chunk in self.chunks])
        n_docs, n_features = self.tfidf_matrix.shape
        components = min(64, n_docs - 1, n_features - 1)
        self.svd: TruncatedSVD | None = None
        if components >= 2:
            try:
                self.svd = TruncatedSVD(n_components=components, n_iter=7, random_state=42)
                self.dense_matrix = normalize(self.svd.fit_transform(self.tfidf_matrix))
                self.dense_backend = f"LSA ({components} dimensi)"
                return
            except (ValueError, np.linalg.LinAlgError):
                self.svd = None
        # Small corpus fallback is still a dense vector space, but remains lexical.
        self.dense_matrix = normalize(self.tfidf_matrix.toarray())
        self.dense_backend = "dense TF-IDF fallback (korpus kecil)"

    def _bm25_scores(self, query_tokens: list[str], k1: float = 1.5, b: float = 0.75) -> np.ndarray:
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
                denominator = frequency + denominator_norm
                scores[index] += idf * frequency * (k1 + 1.0) / denominator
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
    ) -> list[SearchResult]:
        if not query or not query.strip():
            raise ValueError("Pertanyaan tidak boleh kosong.")
        if top_k < 1:
            raise ValueError("top_k minimal 1.")
        if not 0.0 <= threshold <= 1.0:
            raise ValueError("threshold harus berada pada rentang 0 sampai 1.")
        if _has_unknown_identifier(query, self.chunks):
            return []

        query_tokens = _tokens(query)
        bm25_scores = self._bm25_scores(query_tokens)
        bm25_rank = self._ranking(bm25_scores, min(len(self.chunks), top_k * candidate_multiplier))

        query_tfidf = self.vectorizer.transform([query.strip()])
        if self.svd is not None:
            query_dense = normalize(self.svd.transform(query_tfidf))
        else:
            query_dense = normalize(query_tfidf.toarray())
        if not np.any(query_dense):
            dense_scores = np.zeros(len(self.chunks), dtype=float)
        else:
            dense_scores = cosine_similarity(query_dense, self.dense_matrix).ravel()
        dense_rank = self._ranking(np.maximum(dense_scores, 0.0), min(len(self.chunks), top_k * candidate_multiplier))

        fused: dict[int, float] = {}
        for ranking in (bm25_rank, dense_rank):
            for rank, index in enumerate(ranking, start=1):
                fused[index] = fused.get(index, 0.0) + 1.0 / (self.rrf_k + rank)

        # Normalize so the best possible two-retriever score equals 1.0.
        normalizer = 2.0 / (self.rrf_k + 1.0)
        ranked_fused = sorted(fused.items(), key=lambda item: item[1], reverse=True)
        results: list[SearchResult] = []
        for index, raw_score in ranked_fused:
            # Reserve 1.0 as a strict no-results threshold for diagnostics and tests.
            score = min(0.99, raw_score / normalizer)
            if score < threshold:
                continue
            results.append(SearchResult(chunk=self.chunks[index], score=float(score)))
            if len(results) >= top_k:
                break
        return results
