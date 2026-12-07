"""Pencarian informasi web untuk topik PLTS.
Hasil berupa metadata dan cuplikan mesin pencari, bukan verifikasi isi halaman.
"""
from __future__ import annotations
from typing import Any
from urllib.parse import urlparse

_ALLOWED_TIMELIMITS = {None, "d", "w", "m", "y"}

def normalize_results(raw_results: list[dict[str, Any]], max_results: int = 5) -> list[dict[str, str]]:
    """Normalisasi hasil DDGS menjadi struktur aman dan konsisten."""
    normalized: list[dict[str, str]] = []
    seen_urls: set[str] = set()
    for item in raw_results:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "").strip()
        url = str(item.get("href") or item.get("url") or "").strip()
        snippet = str(item.get("body") or item.get("snippet") or item.get("description") or "").strip()
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc or url in seen_urls:
            continue
        if not title or not snippet:
            continue
        seen_urls.add(url)
        domain = parsed.netloc.lower()
        if domain.startswith("www."):
            domain = domain[4:]
        result = {"title": title[:300], "url": url[:2000], "snippet": snippet[:1200], "domain": domain[:200]}
        published = str(item.get("date") or item.get("published") or "").strip()
        if published:
            result["published"] = published[:100]
        normalized.append(result)
        if len(normalized) >= max_results:
            break
    return normalized

def search_web(query: str, max_results: int = 5, timelimit: str | None = None) -> list[dict[str, str]]:
    """Cari halaman web tanpa mengunduh atau memverifikasi isi penuh halaman."""
    cleaned_query = (query or "").strip()
    if not cleaned_query:
        raise ValueError("Kata kunci pencarian web tidak boleh kosong.")
    if not 1 <= max_results <= 8:
        raise ValueError("max_results harus berada pada rentang 1 sampai 8.")
    if timelimit not in _ALLOWED_TIMELIMITS:
        raise ValueError("timelimit harus None, d, w, m, atau y.")
    try:
        from ddgs import DDGS
    except ImportError as exc:
        raise RuntimeError("Pustaka ddgs belum terpasang. Jalankan: pip install -r requirements.txt") from exc
    try:
        raw_results = DDGS(timeout=12).text(
            query=cleaned_query, region="id-id", safesearch="moderate",
            timelimit=timelimit, max_results=max_results, backend="auto",
        )
    except Exception as exc:
        raise RuntimeError(
            f"Pencarian web gagal ({type(exc).__name__}). Periksa koneksi internet atau coba lagi nanti."
        ) from exc
    return normalize_results(raw_results or [], max_results=max_results)
