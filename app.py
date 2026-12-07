"""Streamlit demo: Asisten Analisis Kinerja dan Gangguan PLTS On-Grid."""
from __future__ import annotations

import streamlit as st
from plts_assistant.agent import ToolCallingAgent
from plts_assistant.calculator import calculate_cuf, calculate_energy_difference, calculate_performance_ratio
from plts_assistant.config import settings
from plts_assistant.pipeline import AssistantEngine
from plts_assistant.web_search import search_web

st.set_page_config(page_title="Asisten Analisis PLTS On-Grid", page_icon="☀️", layout="wide")


@st.cache_resource(show_spinner="Memuat Knowledge Base dan retrieval...")
def get_engine() -> AssistantEngine:
    return AssistantEngine(settings)


@st.cache_resource(show_spinner="Menyiapkan Agent...")
def get_agent() -> ToolCallingAgent:
    return ToolCallingAgent(get_engine())


def render_answer(result: dict) -> None:
    status_labels = {
        "cukup_data": "Cukup data menurut model; tetap verifikasi sumber",
        "data_belum_cukup": "Data belum cukup",
        "informasi_tidak_ditemukan": "Informasi tidak ditemukan",
        "perlu_verifikasi": "Perlu verifikasi",
    }
    status = result.get("status", "perlu_verifikasi")
    st.markdown(f"**Status analisis:** {status} — {status_labels.get(status, status)}")
    mode = result.get("agent_mode", "retrieval_only")
    if mode == "tool_calling":
        st.success("Tool-Calling Agent berhasil menyelesaikan alur.")
    elif mode == "tool_calling_partial":
        st.warning("Sebagian tool dijalankan, tetapi jawaban akhir belum selesai.")
    else:
        st.info("Mode retrieval-only: kandidat dokumen bukan jawaban generatif.")

    tools_used = result.get("tool_calls") or []
    if tools_used:
        st.caption("Alur tools: " + " → ".join(tools_used))
    st.markdown("### Ringkasan")
    st.write(result.get("ringkasan", "Tidak ada ringkasan."))
    calculation = result.get("hasil_perhitungan")
    if calculation:
        st.markdown("### Hasil kalkulasi Python")
        if "persen" in calculation:
            st.metric(calculation.get("nama", "Hasil"), f"{calculation['persen']:.2f}%")
        elif "selisih_kwh" in calculation:
            st.metric("Selisih energi", f"{calculation['selisih_kwh']:.2f} kWh")
        st.json(calculation)

    for field, heading in [
        ("temuan_dokumen", "Temuan dokumen"),
        ("kemungkinan_penyebab", "Kemungkinan yang dapat diperiksa (bukan diagnosis)"),
        ("pemeriksaan_lanjutan", "Pemeriksaan lanjutan"),
        ("keterbatasan", "Keterbatasan hasil"),
    ]:
        values = result.get(field) or []
        if values:
            st.markdown(f"### {heading}")
            for value in values:
                st.markdown(f"- {value}")

    sources = result.get("sumber") or []
    if sources:
        st.markdown("### Sumber / kandidat sumber")
        score_label = "skor RRF" if settings.retrieval_method == "hybrid" else "cosine similarity"
        for source in sources:
            title = f"{source.get('id_chunk')} · {source.get('judul')} · {score_label} {source.get('skor_retrieval', 0):.3f}"
            with st.expander(title):
                st.caption(source.get("nama_file", ""))
                st.write(source.get("kutipan", ""))
                if source.get("url"):
                    st.markdown(f"[Buka sumber asli]({source['url']})")
    web_sources = result.get("sumber_web") or []
    if web_sources:
        st.markdown("### Sumber dari pencarian web")
        for source in web_sources:
            with st.expander(f"{source.get('title', 'Tanpa judul')} · {source.get('domain', '')}"):
                st.write(source.get("snippet", ""))
                if source.get("published"):
                    st.caption(f"Tanggal dari hasil pencarian: {source['published']} (periksa pada halaman asli)")
                st.markdown(f"[Buka halaman sumber]({source.get('url', '')})")
    with st.expander("Keluaran terstruktur"):
        st.json(result)


def main() -> None:
    st.title("☀️ Asisten Analisis Kinerja dan Gangguan PLTS On-Grid")
    st.caption("Prototipe analisis awal PLTS dengan Hybrid Retrieval, pencarian web, Tool-Calling Agent, dan kalkulator Python.")

    try:
        engine = get_engine()
    except Exception as exc:
        st.error(f"Knowledge Base gagal dimuat: {type(exc).__name__}: {exc}")
        st.stop()

    diagnostics = engine.retrieval_diagnostics
    with st.sidebar:
        st.header("Status sistem")
        st.write(f"**Retrieval aktif:** {settings.retrieval_method.upper()}")
        st.write(f"**Dense backend:** {diagnostics['hybrid_dense_backend']}")
        st.write(f"**Top-k / threshold:** {settings.top_k} / {settings.retrieval_threshold:.2f}")
        st.write(f"**Dokumen / chunk:** {len(engine.documents)} / {len(engine.chunks)}")
        st.divider()
        if engine.llm_client is not None:
            st.success(f"Klien LLM siap · {settings.llm_model}")
            st.caption("Koneksi dan function calling tetap perlu dibuktikan dengan smoke test provider.")
        elif settings.llm_enabled:
            st.warning(f"Klien LLM belum siap ({engine.llm_initialization_error}). Periksa konfigurasi provider dan jalankan uji koneksi.")
        else:
            st.info("LLM belum dihubungkan. Agent masih dapat memakai Knowledge Base dan kalkulator manual.")
            with st.expander("Cara mengaktifkan LLM"):
                st.markdown(
                    "1. Buka file `.env` di folder project lokal.\n"
                    "2. Isi `LLM_API_KEY` dengan kunci API dari provider yang Anda gunakan.\n"
                    "3. Isi `LLM_MODEL=gpt-5.6-terra` untuk konfigurasi OpenAI API.\n"
                    "4. Simpan file, hentikan Streamlit, lalu jalankan kembali aplikasi."
                )
                st.code(
                    "LLM_API_KEY=isi_kunci_api_di_sini\n"
                    "LLM_BASE_URL=\n"
                    "LLM_MODEL=gpt-5.6-terra\n"
                    "LLM_TIMEOUT_SECONDS=45",
                    language="dotenv",
                )
                st.caption(
                    "Jangan tempelkan kunci API ke GitHub, chat, screenshot, atau kode. "
                    "Penggunaan API ditagihkan terpisah dari langganan ChatGPT. "
                    "Bila perlu mengatur akun atau pembayaran, mintalah bantuan orang tua/wali."
                )
                st.markdown("[Panduan aktivasi LLM](docs/PANDUAN_AKTIVASI_LLM.md)")
        st.caption("Kunci API hanya disimpan pada file .env lokal. Jangan masukkan ke chat atau commit.")

    tab_assistant, tab_web, tab_calculator, tab_kb, tab_about = st.tabs(
        ["Asisten & Agent", "Pencarian Web", "Kalkulator PLTS", "Knowledge Base", "Tentang sistem"]
    )

    with tab_assistant:
        st.subheader("Demo alur Agent")
        st.write("Agent menentukan apakah pertanyaan memerlukan pencarian dokumen, kalkulator Python, atau keduanya.")
        demos = [
            ("Demo CUF", "Hitung CUF apabila energi aktual 720 kWh, kapasitas terpasang 10 kW, dan periode pengamatan 720 jam."),
            ("Demo gabungan", "Jelaskan Performance Ratio berdasarkan dokumentasi PVsyst dan hitung PR jika E_Grid 900 kWh, GlobInc 150 kWh/m², dan Pnom PV 10 kWp."),
            ("Demo batasan", "Apakah sistem dapat memastikan penyebab kode alarm inverter A999?"),
        ]
        columns = st.columns(3)
        for column, (label, prompt) in zip(columns, demos):
            with column:
                if st.button(label, use_container_width=True):
                    st.session_state["question_input"] = prompt

        question = st.text_area(
            "Pertanyaan mengenai kinerja atau gangguan PLTS",
            key="question_input",
            placeholder="Contoh: Apa itu soiling loss dan bagaimana pengaruhnya terhadap produksi energi PLTS?",
            height=120,
        )
        if st.button("Jalankan analisis", type="primary", disabled=not question.strip()):
            with st.spinner("Agent sedang memilih tools dan menyiapkan hasil..."):
                try:
                    answer = get_agent().ask(question, top_k=settings.top_k, threshold=settings.retrieval_threshold)
                    st.session_state["last_answer"] = answer.model_dump(exclude_none=True)
                    st.session_state["last_question"] = question
                except Exception as exc:
                    st.error(f"Proses belum berhasil: {type(exc).__name__}: {exc}")
        result = st.session_state.get("last_answer")
        if result:
            st.markdown("---")
            st.markdown("**Pertanyaan yang dianalisis:**")
            st.info(st.session_state.get("last_question", ""))
            render_answer(result)

    with tab_web:
        st.subheader("Pencarian informasi PLTS dari internet")
        st.write("Cari informasi teknis, dokumentasi resmi, standar, publikasi, dan perkembangan PLTS. Fitur ini dapat digunakan tanpa LLM.")
        st.warning("Hasil berupa judul dan cuplikan mesin pencari, bukan isi lengkap halaman. Buka sumber asli dan periksa tanggal, penulis, dan relevansi sebelum mengutip.")
        web_query = st.text_input(
            "Kata kunci pencarian", key="web_search_query",
            placeholder="Contoh: panduan resmi PVsyst performance ratio soiling loss",
        )
        time_label = st.selectbox(
            "Rentang waktu",
            ["Semua waktu", "1 hari terakhir", "1 minggu terakhir", "1 bulan terakhir", "1 tahun terakhir"],
            key="web_search_time",
        )
        time_values = {
            "Semua waktu": None, "1 hari terakhir": "d", "1 minggu terakhir": "w",
            "1 bulan terakhir": "m", "1 tahun terakhir": "y",
        }
        if st.button("Cari di internet", type="primary", disabled=not web_query.strip()):
            with st.spinner("Sedang mencari halaman web..."):
                try:
                    st.session_state["web_search_results"] = search_web(
                        web_query, max_results=5, timelimit=time_values[time_label]
                    )
                    st.session_state["web_search_error"] = None
                    st.session_state["web_search_last_query"] = web_query
                except Exception as exc:
                    st.session_state["web_search_results"] = []
                    st.session_state["web_search_error"] = f"{type(exc).__name__}: {exc}"
        search_error = st.session_state.get("web_search_error")
        if search_error:
            st.error(f"Pencarian belum berhasil: {search_error}")
        web_results = st.session_state.get("web_search_results") or []
        if web_results:
            st.caption(f"{len(web_results)} hasil untuk: {st.session_state.get('web_search_last_query', '')}")
            for index, item in enumerate(web_results, start=1):
                with st.container(border=True):
                    st.markdown(f"**{index}. [{item['title']}]({item['url']})**")
                    st.caption(item["domain"])
                    st.write(item["snippet"])
                    if item.get("published"):
                        st.caption(f"Tanggal hasil: {item['published']}")
        elif not search_error:
            st.info("Masukkan kata kunci, kemudian klik Cari di internet.")

    with tab_calculator:
        st.subheader("Kalkulator parameter PLTS")
        st.info("Kalkulasi dijalankan oleh fungsi Python deterministik. Nilai tidak diambil otomatis dari inverter.")
        selected = st.radio("Pilih perhitungan", ["PR", "CUF", "Selisih energi"], horizontal=True)
        try:
            if selected == "PR":
                c1, c2, c3 = st.columns(3)
                e = c1.number_input("E_Grid (kWh)", min_value=0.0, value=900.0, key="calc_pr_e")
                g = c2.number_input("GlobInc (kWh/m²)", min_value=0.000001, value=150.0, key="calc_pr_g")
                p = c3.number_input("Pnom PV (kWp)", min_value=0.000001, value=10.0, key="calc_pr_p")
                if st.button("Hitung PR"):
                    result = calculate_performance_ratio(e, g, p)
                    st.metric("Performance Ratio", f"{result['persen']:.2f}%")
                    st.code("PR = E_Grid / (GlobInc × Pnom PV) × 100%")
                    st.caption("Gunakan periode yang sama dan periksa definisi energi pada sistem dengan self-consumption/storage.")
            elif selected == "CUF":
                c1, c2, c3 = st.columns(3)
                e = c1.number_input("Energi aktual (kWh)", min_value=0.0, value=720.0, key="calc_cuf_e")
                p = c2.number_input("Kapasitas terpasang (kW)", min_value=0.000001, value=10.0, key="calc_cuf_p")
                h = c3.number_input("Durasi (jam)", min_value=0.000001, value=720.0, key="calc_cuf_h")
                if st.button("Hitung CUF"):
                    result = calculate_cuf(e, p, h)
                    st.metric("Capacity Utilization Factor", f"{result['persen']:.2f}%")
                    st.code("CUF = E_actual / (P_installed × t) × 100%")
            else:
                c1, c2 = st.columns(2)
                a = c1.number_input("Energi aktual (kWh)", min_value=0.0, value=900.0, key="calc_delta_a")
                r = c2.number_input("Energi referensi (kWh)", min_value=0.0, value=1000.0, key="calc_delta_r")
                if st.button("Hitung selisih"):
                    result = calculate_energy_difference(a, r)
                    st.metric("Selisih energi", f"{result['selisih_kwh']:.2f} kWh")
                    pct = result["persentase_terhadap_referensi"]
                    st.caption("Persentase tidak terdefinisi karena referensi = 0." if pct is None else f"Perubahan terhadap referensi: {pct:.2f}%")
        except ValueError as exc:
            st.error(str(exc))

    with tab_kb:
        st.subheader("Dokumen yang dimuat")
        st.write(f"Dokumen terbaca: **{len(engine.documents)}** · Potongan teks: **{len(engine.chunks)}**")
        for document in engine.documents:
            with st.expander(f"{document.doc_id} · {document.title}"):
                st.caption(document.path)
                if document.source_url:
                    st.markdown(f"[Buka sumber asli]({document.source_url})")
                st.write(document.text[:1600] + ("…" if len(document.text) > 1600 else ""))
        st.caption("Enam catatan ringkas artikel dan dua catatan dokumentasi PVsyst dimuat. Ringkasan bukan pengganti artikel asli.")

    with tab_about:
        st.subheader("Arsitektur dan batasan")
        st.markdown(
            """
            **Alur:** pertanyaan → Tool-Calling Agent → pencarian Knowledge Base lokal dan/atau web serta kalkulator Python → validasi sumber → jawaban terstruktur.

            **Retrieval lokal:** TF-IDF + cosine similarity sebagai baseline; Hybrid menggabungkan BM25, dense latent semantic representation berbasis LSA, dan Reciprocal Rank Fusion (RRF).

            **Pencarian web:** menggunakan DDGS untuk memperoleh hingga lima hasil ber-region Indonesia. Fitur manual tersedia tanpa LLM; Agent dapat memilih tool search_web jika provider mendukung function calling.

            **Batasan:** sistem membantu analisis awal, bukan diagnosis definitif. Hasil web hanya cuplikan mesin pencari, bukan verifikasi isi penuh halaman. Sistem tidak membaca logger/SCADA secara langsung, tidak memantau inverter real-time, dan tidak mengendalikan perangkat. Kode alarm memerlukan manual sesuai merek dan model peralatan.
            """
        )
        st.json({
            "retrieval_method": settings.retrieval_method,
            "hybrid_dense_backend": diagnostics["hybrid_dense_backend"],
            "top_k": settings.top_k,
            "threshold": settings.retrieval_threshold,
            "chunk_size": settings.chunk_size,
            "chunk_overlap": settings.chunk_overlap,
            "llm_configured": engine.llm_client is not None,
            "llm_model": settings.llm_model or None,
            "web_search": "DDGS metasearch, region id-id, max 5 results",
        })


if __name__ == "__main__":
    main()
