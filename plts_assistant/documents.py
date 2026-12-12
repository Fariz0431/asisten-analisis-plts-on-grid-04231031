"""Ekstraksi teks dokumen teknis, pembacaan metadata, dan pemotongan chunk."""

from __future__ import annotations

import io
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

SUPPORTED_EXTENSIONS = {".md", ".txt", ".pdf"}
_METADATA_LINE_RE = re.compile(
    r"(?im)^(?:DOC_ID|SOURCE_URL|URL|Sumber URL):\s*.+?\s*$"
)
_PAGE_MARKER_RE = re.compile(r"\[Halaman\s+(\d+)\]")


@dataclass(frozen=True)
class Document:
    doc_id: str
    title: str
    source_url: str | None
    path: str
    text: str


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    title: str
    source_url: str | None
    path: str
    text: str
    page: int | None = None


def _extract_pdf_pages(stream_or_path: str | io.BytesIO) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(
            "Pustaka pypdf belum terpasang. Jalankan: pip install -r requirements.txt"
        ) from exc

    reader = PdfReader(stream_or_path)
    pages: list[str] = []
    for index, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        if page_text.strip():
            pages.append(f"[Halaman {index}]\n{page_text.strip()}")
    return "\n\n".join(pages)


def _extract_metadata(path_stem: str, text: str) -> tuple[str, str, str | None, str]:
    doc_match = re.search(r"(?im)^DOC_ID:\s*(.+?)\s*$", text)
    title_match = re.search(r"(?m)^#\s+(.+?)\s*$", text)
    url_match = re.search(
        r"(?im)^(?:SOURCE_URL|URL|Sumber URL):\s*(https?://\S+)\s*$", text
    )
    doc_id = doc_match.group(1).strip() if doc_match else path_stem.upper()
    title = (
        title_match.group(1).strip()
        if title_match
        else path_stem.replace("_", " ").replace("-", " ").strip()
    )
    source_url = url_match.group(1).strip() if url_match else None
    cleaned_body = _METADATA_LINE_RE.sub("", text).strip()
    return doc_id, title, source_url, cleaned_body


def parse_uploaded_document(
    filename: str, raw_bytes: bytes, fallback_doc_id: str
) -> Document:
    """Ekstrak dokumen tambahan (MD, TXT, atau PDF) yang diunggah pengguna."""
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Format file {suffix or 'tanpa ekstensi'} belum didukung.")

    if suffix == ".pdf":
        raw_text = _extract_pdf_pages(io.BytesIO(raw_bytes))
    else:
        try:
            raw_text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            raw_text = raw_bytes.decode("latin-1")

    if not raw_text.strip():
        raise ValueError(
            "Dokumen tidak memiliki lapisan teks yang dapat dibaca (kemungkinan hasil pindai gambar)."
        )

    doc_id, title, source_url, cleaned_body = _extract_metadata(
        fallback_doc_id, raw_text
    )
    if not re.search(r"(?im)^DOC_ID:\s*", raw_text):
        doc_id = fallback_doc_id.upper()
        title_match = re.search(r"(?m)^#\s+(.+?)\s*$", raw_text)
        if not title_match:
            title = Path(filename).stem.replace("_", " ").replace("-", " ").strip()

    return Document(
        doc_id=doc_id,
        title=title,
        source_url=source_url,
        path=f"unggah/{Path(filename).name}",
        text=cleaned_body,
    )


def load_documents(directory: Path) -> list[Document]:
    """Baca seluruh dokumen Markdown, TXT, dan PDF pada folder basis pengetahuan."""
    directory = Path(directory)
    if not directory.exists():
        raise FileNotFoundError(f"Folder basis pengetahuan tidak ditemukan: {directory}")

    documents: list[Document] = []
    for path in sorted(directory.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        if path.name.lower() == "readme.md":
            continue
        try:
            raw_text = (
                _extract_pdf_pages(str(path))
                if path.suffix.lower() == ".pdf"
                else path.read_text(encoding="utf-8")
            )
        except (OSError, UnicodeDecodeError) as exc:
            raise RuntimeError(f"Gagal membaca file {path.name}: {exc}") from exc
        if not raw_text.strip():
            continue
        doc_id, title, source_url, cleaned_body = _extract_metadata(
            path.stem, raw_text
        )
        if not cleaned_body:
            continue
        documents.append(
            Document(
                doc_id=doc_id,
                title=title,
                source_url=source_url,
                path=str(path.relative_to(directory.parent)).replace("\\", "/"),
                text=cleaned_body,
            )
        )
    return documents


def chunk_text(text: str, chunk_size: int = 1100, overlap: int = 160) -> list[str]:
    """Bagi teks menjadi potongan sepanjang maksimum chunk_size dengan overlap karakter."""
    if chunk_size < 100:
        raise ValueError("chunk_size minimal 100 karakter.")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap harus bernilai >= 0 dan lebih kecil dari chunk_size.")

    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []
    if len(normalized) <= chunk_size:
        return [normalized]

    chunks: list[str] = []
    start = 0
    text_length = len(normalized)
    while start < text_length:
        end = min(start + chunk_size, text_length)
        if end < text_length:
            boundary = normalized.rfind(" ", start + chunk_size // 2, end)
            if boundary > start:
                end = boundary
        piece = normalized[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= text_length:
            break
        start = max(end - overlap, start + 1)
    return chunks


def build_chunks(
    documents: Iterable[Document], chunk_size: int = 1100, overlap: int = 160
) -> list[Chunk]:
    """Bangun daftar Chunk lengkap dengan ID dan nomor halaman bila tersedia."""
    chunks: list[Chunk] = []
    for document in documents:
        pieces = chunk_text(document.text, chunk_size=chunk_size, overlap=overlap)
        last_page: int | None = None
        for index, piece in enumerate(pieces, start=1):
            page_matches = _PAGE_MARKER_RE.findall(piece)
            if page_matches:
                last_page = int(page_matches[0])
            clean_piece = _PAGE_MARKER_RE.sub("", piece).strip()
            chunks.append(
                Chunk(
                    chunk_id=f"{document.doc_id}-C{index:03d}",
                    doc_id=document.doc_id,
                    title=document.title,
                    source_url=document.source_url,
                    path=document.path,
                    text=clean_piece or piece,
                    page=last_page,
                )
            )
    return chunks
