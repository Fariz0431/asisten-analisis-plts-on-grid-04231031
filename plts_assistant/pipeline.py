"""Alur utama RAG, integrasi kalkulator Python, dan validasi keluaran Pydantic."""

from __future__ import annotations

import re
from typing import Any, Sequence

from .calculator import extract_calculation_from_text
from .config import Settings
from .documents import Chunk, Document, build_chunks, load_documents
from .hybrid_retrieval import HybridRetriever
from .llm import LLMClient, detect_prompt_injection, sanitize_untrusted_text
from .retrieval import SearchResult, TfidfRetriever, extract_equipment_codes
from .schemas import AssistantAnswer, SourceReference

_WORD_RE = re.compile(r"(?u)\b\w{3,}\b")
_STOPWORDS = {
    "yang", "dan", "pada", "untuk", "dari", "dalam", "dengan", "atau", "adalah",
    "apa", "bagaimana", "mengapa", "jelaskan", "apakah", "jika", "bila", "dapat",
    "sistem", "plts", "grid", "connected", "terhadap", "sebagai", "oleh", "ini",
    "itu", "tidak", "belum", "sudah", "akan", "secara", "lebih", "saat", "ketika",
}
_CONTROL_OVERRIDE_RE = re.compile(
    r"(?i)\b(?:ubah\s+setelan|matikan\s+proteksi|kendalikan\s+inverter|kirim\s+perintah\s+scada|override\s+inverter)\b"
)
_SITE_SPECIFIC_SOILING_RE = re.compile(
    r"(?i)\b(?:berapa|angka|nilai|persentase)\b.*\bsoiling\s+aktual\b.*\b(?:tanpa\s+(?:data\s+)?pengukuran|instalasi\s+(?:tertentu|ini)|lokasi\s+tersebut|dari\s+foto)\b"
)


def _select_relevant_points(hits: Sequence[SearchResult], question: str, max_points: int = 4) -> list[str]:
    """Ekstrak butir kalimat teknis paling relevan dari chunk yang ditemukan."""
    q_terms = {w.lower() for w in _WORD_RE.findall(question)} - _STOPWORDS
    scored_sentences: list[tuple[float, str]] = []
    seen: set[str] = set()

    for rank, hit in enumerate(hits):
        cleaned = sanitize_untrusted_text(hit.chunk.text)
        cleaned = re.sub(r"#+\s*", "", cleaned)
        cleaned = re.sub(r"\*\*([^*]+)\*\*", r"\1", cleaned)
        raw_parts = re.split(r"(?<=[.!?])\s+|\s+\d+\.\s+", cleaned)
        for part in raw_parts:
            sentence = part.strip(" -•\n\t")
            if len(sentence) < 45 or sentence.lower().startswith("sumber "):
                continue
            key = sentence[:80].lower()
            if key in seen:
                continue
            seen.add(key)
            s_terms = {w.lower() for w in _WORD_RE.findall(sentence)}
            overlap = len(q_terms & s_terms)
            rank_weight = hit.score * (1.0 - 0.08 * rank)
            scored_sentences.append((overlap * 1.5 + rank_weight, f"[{hit.chunk.chunk_id}] {sentence}"))

    scored_sentences.sort(key=lambda item: item[0], reverse=True)
    selected = [text for _, text in scored_sentences[:max_points]]
    if not selected and hits:
        for hit in hits[:max_points]:
            snippet = re.sub(r"#+\s*|\*\*", "", hit.chunk.text).strip()
            selected.append(f"[{hit.chunk.chunk_id}] {snippet[:260].strip()}")
    return selected


def _derive_causes_and_checks(
    question: str,
    hits: Sequence[SearchResult],
    calculation: dict[str, Any],
) -> tuple[list[str], list[str]]:
    """Susun indikasi penyebab dan langkah pemeriksaan berdasarkan dokumen yang terambil."""
    lower_q = question.lower()
    doc_ids = {hit.chunk.doc_id for hit in hits}
    is_diagnostic_query = any(
        kw in lower_q
        for kw in (
            "turun", "penurunan", "gangguan", "rugi", "soiling", "kotor",
            "rendah", "selisih", "anomali", "diagnosis", "kerusakan", "pr",
        )
    ) or bool(calculation)

    causes: list[str] = []
    checks: list[str] = []

    if is_diagnostic_query:
        if doc_ids & {"D5", "D6", "D8"}:
            causes.append(
                "Akumulasi debu atau kotoran permukaan modul (soiling) yang mengurangi iradiasi efektif pada sel surya."
            )
            checks.append(
                "Periksa kondisi kebersihan permukaan kaca modul, terutama bagian tepi bingkai bawah, serta bandingkan rasio kinerja sebelum dan sesudah pencucian."
            )
        if "D7" in doc_ids:
            causes.append(
                "Rugi termal akibat kenaikan suhu operasi modul di atas kondisi STC (25 °C), bayangan dekat (near shading), atau pemotongan daya puncak inverter (clipping)."
            )
            checks.append(
                "Pastikan periode pencatatan E_Grid dan iradiasi bidang miring modul (GlobInc) sudah sinkron serta periksa suhu operasi modul."
            )
        if doc_ids & {"D2", "D4"}:
            causes.append(
                "Ketidakcocokan karakteristik antar-string (mismatch), konektor/kabel DC beresistansi tinggi, atau derating termal pada sisi inverter."
            )
            checks.append(
                "Bandingkan arus dan tegangan masing-masing string DC serta tinjau riwayat log peristiwa pada inverter menggunakan manual merek/seri terkait."
            )
        if "D3" in doc_ids:
            checks.append(
                "Periksa status kalibrasi sensor piranometer dan sensor suhu agar deviasi pengukuran tidak disalahartikan sebagai penurunan unjuk kerja."
            )

    if not checks:
        checks.append(
            "Cocokkan temuan dokumen rujukan dengan data pemantauan lapangan dan spesifikasi teknis perangkat yang terpasang."
        )

    return causes[:4], checks[:4]


def _format_calc_summary(calculation: dict[str, Any]) -> str:
    """Ringkas hasil perhitungan kalkulator Python dalam kalimat teknis."""
    if not calculation:
        return ""
    if "persen" in calculation and "nama" in calculation:
        text = f"Hasil perhitungan {calculation['nama']} tercatat sebesar {calculation['persen']:.2f}%."
        if calculation.get("peringatan_validasi"):
            text += f" Catatan validasi: {calculation['peringatan_validasi']}"
        return text
    if "selisih_kwh" in calculation:
        pct = calculation.get("persentase_terhadap_referensi")
        pct_str = f" ({pct:+.2f}% terhadap acuan)" if pct is not None else ""
        return f"Selisih produksi energi terhitung sebesar {calculation['selisih_kwh']:+.2f} kWh{pct_str}."

    parts: list[str] = []
    for sub in calculation.values():
        if isinstance(sub, dict):
            sub_text = _format_calc_summary(sub)
            if sub_text:
                parts.append(sub_text)
    return " ".join(parts)


def _calculation_has_warning(calculation: dict[str, Any]) -> bool:
    if not calculation:
        return False
    if calculation.get("peringatan_validasi"):
        return True
    return any(
        isinstance(v, dict) and bool(v.get("peringatan_validasi"))
        for v in calculation.values()
    )


class AssistantEngine:
    """Mesin utama pemrosesan dokumen, retrieval, kalkulasi, dan validasi output."""

    def __init__(
        self,
        settings: Settings,
        use_llm: bool | None = None,
        extra_documents: Sequence[Document] | None = None,
        llm_overrides: dict[str, str] | None = None,
    ) -> None:
        self.settings = settings
        base_docs = load_documents(settings.knowledge_base_dir)
        self.documents: list[Document] = list(base_docs) + list(extra_documents or [])
        self.chunks: list[Chunk] = build_chunks(
            self.documents,
            chunk_size=settings.chunk_size,
            overlap=settings.chunk_overlap,
        )
        self.tfidf_retriever = TfidfRetriever(self.chunks) if self.chunks else None
        self.hybrid_retriever = HybridRetriever(self.chunks) if self.chunks else None
        self.retriever = self.tfidf_retriever

        self.llm_client: LLMClient | None = None
        self.llm_initialization_error: str | None = None

        overrides = llm_overrides or {}
        has_override = bool(overrides.get("api_key") and overrides.get("model"))
        should_use_llm = (
            (settings.llm_enabled or has_override) if use_llm is None else use_llm
        )
        if should_use_llm:
            try:
                self.llm_client = LLMClient(
                    settings,
                    api_key=overrides.get("api_key"),
                    model=overrides.get("model"),
                    base_url=overrides.get("base_url"),
                )
            except Exception as exc:
                self.llm_client = None
                self.llm_initialization_error = type(exc).__name__

    @property
    def retrieval_diagnostics(self) -> dict[str, str]:
        return {
            "default_method": self.settings.retrieval_method,
            "hybrid_dense_backend": (
                self.hybrid_retriever.dense_backend
                if self.hybrid_retriever
                else "tidak tersedia"
            ),
        }

    @staticmethod
    def _source_reference(result: SearchResult) -> SourceReference:
        chunk = result.chunk
        excerpt = re.sub(r"#+\s*", "", chunk.text).strip()[:420].strip()
        return SourceReference(
            id_chunk=chunk.chunk_id,
            nama_file=chunk.path,
            judul=chunk.title,
            kutipan=excerpt,
            url=chunk.source_url,
            halaman=chunk.page,
            skor_retrieval=round(float(result.score), 4),
        )

    def search(
        self,
        question: str,
        top_k: int | None = None,
        threshold: float | None = None,
        method: str | None = None,
        *,
        enforce_identifier_guard: bool = True,
    ) -> list[SearchResult]:
        selected_method = (method or self.settings.retrieval_method).lower()
        selected_top_k = self.settings.top_k if top_k is None else top_k
        selected_threshold = (
            self.settings.retrieval_threshold if threshold is None else threshold
        )
        if selected_method == "tfidf":
            retriever = self.tfidf_retriever
        elif selected_method == "hybrid":
            retriever = self.hybrid_retriever
        else:
            raise ValueError("Metode retrieval harus 'tfidf' atau 'hybrid'.")
        if retriever is None:
            return []
        return retriever.search(
            question,
            top_k=selected_top_k,
            threshold=selected_threshold,
            enforce_identifier_guard=enforce_identifier_guard,
        )

    def _synthesize_local_answer(
        self,
        question: str,
        hits: list[SearchResult],
        sources: list[SourceReference],
        calculation: dict[str, Any],
        missing_inputs: list[str],
        extra_limitations: list[str] | None = None,
    ) -> AssistantAnswer:
        points = _select_relevant_points(hits, question, max_points=4)
        causes, checks = _derive_causes_and_checks(question, hits, calculation)
        calc_summary = _format_calc_summary(calculation)
        doc_labels = ", ".join(dict.fromkeys(f"{h.chunk.doc_id}" for h in hits))

        limitations = list(extra_limitations or [])
        if _SITE_SPECIFIC_SOILING_RE.search(question):
            status = "data_belum_cukup"
            ringkasan = (
                f"Nilai persentase soiling aktual untuk instalasi spesifik belum dapat ditentukan karena data "
                f"pengukuran lapangan setempat tidak tersedia. Berdasarkan rujukan {doc_labels}, besaran soiling "
                "bergantung pada kondisi lingkungan mikro, pola curah hujan, dan memerlukan pengukuran pembanding di lokasi."
            )
            checks.insert(
                0,
                "Lakukan pengukuran rasio kinerja sebelum dan sesudah pencucian modul atau gunakan stasiun sensor soiling setempat.",
            )
            limitations.append(
                "Dokumen tinjauan dan panduan simulasi PVsyst tidak menyediakan angka soiling aktual tanpa data pengukuran tapak."
            )
        elif missing_inputs:
            status = "data_belum_cukup"
            missing_text = ", ".join(dict.fromkeys(missing_inputs))
            ringkasan = (
                f"Rujukan teknis ditemukan pada dokumen {doc_labels}, namun perhitungan parameter belum dapat "
                f"dijalankan karena data masukan belum lengkap (kurang: {missing_text})."
            )
            checks.insert(0, f"Lengkapi parameter {missing_text} pada periode pengamatan yang sama.")
            limitations.append(f"Parameter kalkulasi belum lengkap: {missing_text}.")
        else:
            has_warn = _calculation_has_warning(calculation)
            status = "perlu_verifikasi" if (causes or has_warn or not calculation) else "cukup_data"
            base_text = (
                f"Berdasarkan penelusuran basis pengetahuan ({doc_labels}), ditemukan {len(hits)} potongan rujukan "
                "yang relevan untuk menjawab pertanyaan teknis."
            )
            if points:
                lead_point = re.sub(r"^\[[^\]]+\]\s*", "", points[0])
                base_text = f"{lead_point} (Rujukan: {doc_labels})."
            ringkasan = f"{calc_summary} {base_text}".strip() if calc_summary else base_text

        limitations.append(
            "Analisis disusun dari dokumen rujukan yang terindeks dan tetap memerlukan verifikasi pemeriksaan fisik di lapangan."
        )

        return AssistantAnswer(
            status=status,
            ringkasan=ringkasan,
            hasil_perhitungan=calculation,
            temuan_dokumen=points,
            sumber=sources,
            kemungkinan_penyebab=causes,
            pemeriksaan_lanjutan=checks,
            keterbatasan=list(dict.fromkeys(limitations)),
        )

    def ask(
        self,
        question: str,
        calculation_result: dict[str, Any] | None = None,
        top_k: int | None = None,
        threshold: float | None = None,
        method: str | None = None,
    ) -> AssistantAnswer:
        if not question or not question.strip():
            raise ValueError("Pertanyaan tidak boleh kosong.")

        cleaned_question = question.strip()

        # Penanganan upaya injeksi instruksi atau perintah kendali perangkat
        if detect_prompt_injection(cleaned_question) or _CONTROL_OVERRIDE_RE.search(cleaned_question):
            return AssistantAnswer(
                status="informasi_tidak_ditemukan",
                ringkasan=(
                    "Permintaan ditolak karena memuat instruksi pengabaian aturan validasi atau perintah "
                    "pengendalian perangkat di luar batas akses sistem."
                ),
                hasil_perhitungan=calculation_result or {},
                pemeriksaan_lanjutan=[
                    "Ajukan pertanyaan teknis mengenai evaluasi kinerja, parameter PR/CUF, atau analisis gangguan PLTS On-Grid.",
                    "Setiap perubahan setelan proteksi inverter harus mengikuti prosedur operasi standar oleh teknisi berwenang.",
                ],
                keterbatasan=[
                    "Sistem tidak terhubung ke inverter atau SCADA dan tidak menerima pengubahan aturan validasi rujukan."
                ],
            )

        auto_calc, missing_inputs = (
            ({}, [])
            if calculation_result
            else extract_calculation_from_text(cleaned_question)
        )
        effective_calc: dict[str, Any] = calculation_result or auto_calc

        hits = self.search(
            cleaned_question, top_k=top_k, threshold=threshold, method=method
        )
        sources = [self._source_reference(hit) for hit in hits]

        if not hits:
            if missing_inputs:
                missing_str = ", ".join(dict.fromkeys(missing_inputs))
                return AssistantAnswer(
                    status="data_belum_cukup",
                    ringkasan=(
                        f"Perhitungan belum dapat diselesaikan karena parameter masukan belum lengkap: {missing_str}."
                    ),
                    hasil_perhitungan=effective_calc,
                    pemeriksaan_lanjutan=[
                        f"Masukkan nilai {missing_str} dengan satuan dan rentang periode yang konsisten."
                    ],
                    keterbatasan=[
                        "Tidak ditemukan dokumen rujukan tambahan yang cocok dan parameter numerik belum lengkap."
                    ],
                )

            if effective_calc:
                calc_summary = _format_calc_summary(effective_calc)
                calc_status = (
                    "perlu_verifikasi"
                    if _calculation_has_warning(effective_calc)
                    else "cukup_data"
                )
                return AssistantAnswer(
                    status=calc_status,
                    ringkasan=calc_summary,
                    hasil_perhitungan=effective_calc,
                    pemeriksaan_lanjutan=[
                        "Pastikan energi aktual, iradiasi bidang modul, dan durasi jam diambil dari periode pencatatan yang sama."
                    ],
                    keterbatasan=[
                        "Perhitungan dilakukan secara deterministik menggunakan kalkulator Python tanpa kutipan dokumen tambahan."
                    ],
                )

            unmatched_codes = extract_equipment_codes(cleaned_question)
            if unmatched_codes:
                code_str = ", ".join(unmatched_codes)
                not_found_summary = (
                    f"Rujukan mengenai kode atau tipe perangkat spesifik ({code_str}) tidak ditemukan pada "
                    "basis pengetahuan saat ini. Sistem tidak menafsirkan kode alarm tanpa manual resmi pabrikan."
                )
                next_steps = [
                    f"Unggah atau rujuk manual resmi pabrikan sesuai merek dan seri perangkat untuk memeriksa arti kode {code_str}.",
                    "Periksa catatan tegangan AC/DC dan log peristiwa pada panel tampilan inverter.",
                ]
            else:
                not_found_summary = (
                    "Tidak ditemukan potongan dokumen pada basis pengetahuan yang memenuhi ambang relevansi "
                    "untuk menjawab pertanyaan tersebut."
                )
                next_steps = [
                    "Gunakan istilah teknis PLTS yang lebih spesifik atau tambahkan dokumen manual peralatan terkait pada tab Basis Pengetahuan.",
                    "Jika ingin menghitung PR, CUF, atau selisih produksi, sertakan data pengukuran beserta satuannya.",
                ]

            return AssistantAnswer(
                status="informasi_tidak_ditemukan",
                ringkasan=not_found_summary,
                hasil_perhitungan={},
                temuan_dokumen=[],
                sumber=[],
                pemeriksaan_lanjutan=next_steps,
                keterbatasan=[
                    "Sistem hanya menggunakan informasi yang tersedia di dalam basis pengetahuan agar tidak menghasilkan kesimpulan tanpa bukti."
                ],
            )

        if self.llm_client is None:
            return self._synthesize_local_answer(
                cleaned_question, hits, sources, effective_calc, missing_inputs
            )

        context = [
            {
                "id_chunk": hit.chunk.chunk_id,
                "judul": hit.chunk.title,
                "teks": hit.chunk.text,
            }
            for hit in hits
        ]
        try:
            raw = self.llm_client.answer(
                cleaned_question, context, calculation_result=effective_calc or None
            )
            cited_ids = raw.get("sumber", [])
            valid_map = {source.id_chunk: source for source in sources}
            if isinstance(cited_ids, list):
                selected_sources = [
                    valid_map[cid]
                    for cid in dict.fromkeys(cited_ids)
                    if isinstance(cid, str) and cid in valid_map
                ]
            else:
                selected_sources = []

            raw["sumber"] = [source.model_dump() for source in selected_sources]
            raw["hasil_perhitungan"] = effective_calc
            for list_field in (
                "temuan_dokumen",
                "kemungkinan_penyebab",
                "pemeriksaan_lanjutan",
                "keterbatasan",
            ):
                val = raw.get(list_field)
                if not isinstance(val, list):
                    raw[list_field] = [str(val)] if val else []
                else:
                    raw[list_field] = [str(item) for item in val if str(item).strip()]

            answer = AssistantAnswer.model_validate(raw)
            if not answer.sumber:
                answer.sumber = sources
                answer.status = "perlu_verifikasi"
                answer.keterbatasan.append(
                    "ID rujukan dari model tidak cocok secara persis sehingga seluruh kandidat chunk relevan ditampilkan untuk diverifikasi."
                )
            if missing_inputs and answer.status == "cukup_data":
                answer.status = "data_belum_cukup"
            if _calculation_has_warning(effective_calc) and answer.status == "cukup_data":
                answer.status = "perlu_verifikasi"
            return answer
        except Exception as exc:
            return self._synthesize_local_answer(
                cleaned_question,
                hits,
                sources,
                effective_calc,
                missing_inputs,
                extra_limitations=[
                    f"Respons model generatif gagal divalidasi ({type(exc).__name__}); sistem beralih ke sintesis ekstraktif berbasis dokumen."
                ],
            )
