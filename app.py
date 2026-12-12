"""Antarmuka aplikasi Asisten Analisis Kinerja dan Gangguan PLTS On-Grid."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

import streamlit as st

from plts_assistant.calculator import (
    calculate_cuf,
    calculate_energy_difference,
    calculate_performance_ratio,
)
from plts_assistant.config import settings
from plts_assistant.documents import Document, parse_uploaded_document
from plts_assistant.pipeline import AssistantEngine

st.set_page_config(
    page_title="Asisten Analisis PLTS On-Grid",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .block-container {
        padding-top: 1.6rem;
        padding-bottom: 2.5rem;
        max-width: 1260px;
    }

    /* Hero Banner */
    .hero-card {
        background: linear-gradient(135deg, #0F1A2E 0%, #13263E 55%, #0D2E3A 100%);
        border: 1px solid rgba(6, 182, 212, 0.32);
        border-radius: 16px;
        padding: 1.55rem 1.8rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
    }
    .hero-eyebrow {
        display: inline-block;
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: #22D3EE;
        background: rgba(6, 182, 212, 0.14);
        border: 1px solid rgba(34, 211, 238, 0.3);
        padding: 0.24rem 0.68rem;
        border-radius: 999px;
        margin-bottom: 0.65rem;
    }
    .hero-title {
        font-size: 1.82rem;
        font-weight: 800;
        color: #F8FAFC;
        margin: 0 0 0.35rem 0;
        line-height: 1.25;
    }
    .hero-subtitle {
        font-size: 0.95rem;
        color: #94A3B8;
        margin: 0 0 1.05rem 0;
        line-height: 1.5;
    }
    .kpi-strip {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
        gap: 0.75rem;
        margin-top: 0.6rem;
    }
    .kpi-pill {
        background: rgba(11, 17, 32, 0.62);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 11px;
        padding: 0.65rem 0.9rem;
    }
    .kpi-label {
        font-size: 0.73rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94A3B8;
        margin-bottom: 0.18rem;
    }
    .kpi-value {
        font-size: 0.96rem;
        font-weight: 700;
        color: #E2E8F0;
    }

    /* Pipeline Stepper */
    .pipeline-bar {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: 0.55rem;
        margin: 0.75rem 0 1.1rem 0;
    }
    .pipe-step {
        background: #131D31;
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 10px;
        padding: 0.58rem 0.75rem;
        font-size: 0.81rem;
        color: #94A3B8;
    }
    .pipe-step.active {
        border-color: rgba(6, 182, 212, 0.55);
        background: rgba(6, 182, 212, 0.11);
        color: #E2E8F0;
    }
    .pipe-step.skipped {
        border-color: rgba(148, 163, 184, 0.14);
        opacity: 0.68;
    }
    .pipe-num {
        font-weight: 700;
        color: #22D3EE;
        margin-right: 0.3rem;
    }

    /* Status Badges */
    .status-banner {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.5rem;
        padding: 0.88rem 1.15rem;
        border-radius: 12px;
        margin-bottom: 1rem;
        font-size: 0.92rem;
    }
    .status-cukup_data {
        background: rgba(16, 185, 129, 0.13);
        border: 1px solid rgba(16, 185, 129, 0.45);
        color: #A7F3D0;
    }
    .status-perlu_verifikasi {
        background: rgba(245, 158, 11, 0.13);
        border: 1px solid rgba(245, 158, 11, 0.45);
        color: #FDE68A;
    }
    .status-data_belum_cukup {
        background: rgba(56, 189, 248, 0.13);
        border: 1px solid rgba(56, 189, 248, 0.45);
        color: #BAE6FD;
    }
    .status-informasi_tidak_ditemukan {
        background: rgba(239, 68, 68, 0.13);
        border: 1px solid rgba(239, 68, 68, 0.45);
        color: #FECACA;
    }
    .status-code {
        font-family: monospace;
        font-size: 0.8rem;
        padding: 0.18rem 0.55rem;
        border-radius: 6px;
        background: rgba(15, 23, 42, 0.6);
    }

    /* Section Cards */
    .panel-card {
        background: #131D31;
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 13px;
        padding: 1.15rem 1.3rem;
        margin-bottom: 1rem;
    }
    .panel-title {
        font-size: 0.98rem;
        font-weight: 700;
        color: #38BDF8;
        margin: 0 0 0.65rem 0;
        letter-spacing: 0.01em;
    }
    .panel-list {
        margin: 0;
        padding-left: 1.15rem;
        color: #E2E8F0;
        font-size: 0.91rem;
        line-height: 1.58;
    }
    .panel-list li {
        margin-bottom: 0.42rem;
    }

    /* Metric & Gauge Card */
    .calc-card {
        background: linear-gradient(145deg, #132038 0%, #101A2D 100%);
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 13px;
        padding: 1.1rem 1.25rem;
        margin-bottom: 0.95rem;
    }
    .calc-header {
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .calc-name {
        font-size: 0.86rem;
        font-weight: 600;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .calc-big {
        font-size: 1.75rem;
        font-weight: 800;
        color: #22D3EE;
    }
    .meter-track {
        width: 100%;
        height: 10px;
        background: #0B1120;
        border-radius: 999px;
        overflow: hidden;
        margin: 0.65rem 0 0.5rem 0;
        border: 1px solid rgba(148, 163, 184, 0.16);
    }
    .meter-fill {
        height: 100%;
        border-radius: 999px;
    }
    .formula-tag {
        display: inline-block;
        font-family: monospace;
        font-size: 0.81rem;
        color: #CBD5E1;
        background: rgba(11, 17, 32, 0.7);
        border: 1px solid rgba(148, 163, 184, 0.2);
        padding: 0.2rem 0.55rem;
        border-radius: 6px;
        margin-top: 0.25rem;
    }

    /* Source Reference Card */
    .source-card {
        background: #121C2E;
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-left: 4px solid #06B6D4;
        border-radius: 11px;
        padding: 0.95rem 1.15rem;
        margin-bottom: 0.75rem;
    }
    .source-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.45rem;
        margin-bottom: 0.45rem;
    }
    .chunk-badge {
        font-family: monospace;
        font-size: 0.8rem;
        font-weight: 700;
        color: #22D3EE;
        background: rgba(6, 182, 212, 0.14);
        padding: 0.16rem 0.52rem;
        border-radius: 6px;
    }
    .score-badge {
        font-size: 0.78rem;
        color: #94A3B8;
        background: rgba(15, 23, 42, 0.75);
        padding: 0.16rem 0.52rem;
        border-radius: 6px;
        border: 1px solid rgba(148, 163, 184, 0.18);
    }
    .source-title {
        font-weight: 700;
        font-size: 0.93rem;
        color: #F1F5F9;
        margin-bottom: 0.35rem;
    }
    .source-excerpt {
        font-size: 0.87rem;
        color: #CBD5E1;
        line-height: 1.55;
    }

    /* Architecture Flow */
    .arch-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
        gap: 0.8rem;
        margin: 0.8rem 0;
    }
    .arch-node {
        background: #131D31;
        border: 1px solid rgba(6, 182, 212, 0.28);
        border-radius: 12px;
        padding: 0.95rem 1.05rem;
    }
    .arch-step {
        font-size: 0.73rem;
        font-weight: 700;
        color: #22D3EE;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 0.25rem;
    }
    .arch-name {
        font-size: 0.96rem;
        font-weight: 700;
        color: #F8FAFC;
        margin-bottom: 0.3rem;
    }
    .arch-desc {
        font-size: 0.84rem;
        color: #94A3B8;
        line-height: 1.48;
    }
</style>
"""

STATUS_META: dict[str, tuple[str, str]] = {
    "cukup_data": (
        "Data Mencukupi",
        "Parameter perhitungan dan rujukan teknis telah tercukupi.",
    ),
    "perlu_verifikasi": (
        "Perlu Verifikasi Lapangan",
        "Rujukan relevan ditemukan; lakukan pemeriksaan fisik pada instalasi sebelum tindakan teknis.",
    ),
    "data_belum_cukup": (
        "Data Belum Lengkap",
        "Sebagian parameter pengukuran lapangan belum tersedia untuk menetapkan hasil numerik.",
    ),
    "informasi_tidak_ditemukan": (
        "Rujukan Tidak Ditemukan",
        "Basis pengetahuan tidak memuat dokumen yang sesuai dengan pertanyaan atau kode perangkat tersebut.",
    ),
}


@st.cache_resource(show_spinner="Menyiapkan basis pengetahuan dan indeks dokumen...")
def build_cached_engine(
    extra_docs_tuple: tuple[Document, ...],
    api_key: str,
    model: str,
    base_url: str,
) -> AssistantEngine:
    overrides = {"api_key": api_key, "model": model, "base_url": base_url}
    return AssistantEngine(
        settings,
        extra_documents=list(extra_docs_tuple),
        llm_overrides=overrides if (api_key and model) else None,
    )


def _escape(value: Any) -> str:
    return html.escape(str(value or ""))


def _render_single_calc_card(calc: dict[str, Any]) -> None:
    nama = calc.get("nama", "Parameter Kinerja")
    formula = calc.get("formula", "")
    catatan = calc.get("catatan", "")
    peringatan = calc.get("peringatan_validasi")

    if "persen" in calc:
        persen = float(calc["persen"])
        bar_width = max(0.0, min(100.0, persen))
        if "Performance Ratio" in nama:
            bar_color = (
                "#EF4444"
                if (persen > 100.0 or persen < 60.0)
                else ("#F59E0B" if persen < 75.0 else "#10B981")
            )
            detail = (
                f"E_Grid: {calc.get('e_grid_kwh', '-')} kWh · "
                f"GlobInc: {calc.get('glob_inc_kwh_m2', '-')} kWh/m² · "
                f"PnomPV: {calc.get('pnom_kwp', '-')} kWp "
                f"(Energi STC teoretis: {calc.get('energi_teoretis_kwh', '-')} kWh)"
            )
        else:
            bar_color = "#EF4444" if persen > 100.0 else "#06B6D4"
            detail = (
                f"Energi aktual: {calc.get('energi_aktual_kwh', '-')} kWh · "
                f"Kapasitas: {calc.get('kapasitas_kw', '-')} kW · "
                f"Durasi: {calc.get('durasi_jam', '-')} jam"
            )
        value_display = f"{persen:.2f}%"
    else:
        selisih = float(calc.get("selisih_kwh", 0.0))
        pct = calc.get("persentase_terhadap_referensi")
        actual = float(calc.get("energi_aktual_kwh", 0.0))
        ref = float(calc.get("energi_acuan_kwh", 0.0))
        ratio = (actual / ref * 100.0) if ref > 0 else 100.0
        bar_width = max(0.0, min(100.0, ratio))
        bar_color = "#10B981" if selisih >= 0 else "#F59E0B"
        pct_label = f" ({pct:+.2f}%)" if pct is not None else ""
        value_display = f"{selisih:+.2f} kWh{pct_label}"
        detail = f"Energi aktual: {actual:.2f} kWh · Energi acuan: {ref:.2f} kWh"

    st.markdown(
        f"""
        <div class="calc-card">
            <div class="calc-header">
                <span class="calc-name">{_escape(nama)}</span>
                <span class="calc-big">{_escape(value_display)}</span>
            </div>
            <div class="meter-track">
                <div class="meter-fill" style="width:{bar_width:.1f}%; background:{bar_color};"></div>
            </div>
            <div style="font-size:0.84rem; color:#CBD5E1; margin-bottom:0.35rem;">{_escape(detail)}</div>
            <span class="formula-tag">{_escape(formula)}</span>
            <div style="font-size:0.79rem; color:#94A3B8; margin-top:0.4rem;">{_escape(catatan)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if peringatan:
        st.warning(peringatan)


def render_calculation_cards(calculation: dict[str, Any]) -> None:
    if not calculation:
        return
    if "nama" in calculation:
        _render_single_calc_card(calculation)
        return
    sub_dicts = [v for v in calculation.values() if isinstance(v, dict) and "nama" in v]
    if len(sub_dicts) > 1:
        cols = st.columns(len(sub_dicts))
        for col, item in zip(cols, sub_dicts):
            with col:
                _render_single_calc_card(item)
    elif len(sub_dicts) == 1:
        _render_single_calc_card(sub_dicts[0])


def render_list_panel(title: str, items: list[str], empty_note: str | None = None) -> None:
    if not items and not empty_note:
        return
    if items:
        li_html = "".join(f"<li>{_escape(item)}</li>" for item in items)
        body = f'<ul class="panel-list">{li_html}</ul>'
    else:
        body = f'<div style="font-size:0.88rem; color:#94A3B8;">{_escape(empty_note)}</div>'
    st.markdown(
        f"""
        <div class="panel-card">
            <div class="panel-title">{_escape(title)}</div>
            {body}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_analysis_output(
    result: dict[str, Any],
    retrieval_method: str,
    llm_active: bool,
) -> None:
    status = result.get("status", "perlu_verifikasi")
    label, desc = STATUS_META.get(status, (status, ""))
    has_sources = bool(result.get("sumber"))
    has_calc = bool(result.get("hasil_perhitungan"))

    synth_label = "AI Generatif" if llm_active else "Sintesis Rujukan"
    st.markdown(
        f"""
        <div class="pipeline-bar">
            <div class="pipe-step active"><span class="pipe-num">1</span>Validasi Input</div>
            <div class="pipe-step active"><span class="pipe-num">2</span>Retrieval ({_escape(retrieval_method.upper())})</div>
            <div class="pipe-step {'active' if has_calc else 'skipped'}"><span class="pipe-num">3</span>Kalkulator Python</div>
            <div class="pipe-step {'active' if (has_sources or has_calc) else 'skipped'}"><span class="pipe-num">4</span>{_escape(synth_label)}</div>
            <div class="pipe-step active"><span class="pipe-num">5</span>Validasi Skema & Sumber</div>
        </div>
        <div class="status-banner status-{_escape(status)}">
            <div><strong>{_escape(label)}</strong> — {_escape(desc)}</div>
            <span class="status-code">status: {_escape(status)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="panel-card" style="border-color: rgba(6, 182, 212, 0.35);">
            <div class="panel-title">Ringkasan Analisis</div>
            <div style="font-size:0.95rem; color:#F1F5F9; line-height:1.62;">
                {_escape(result.get("ringkasan", ""))}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    calculation = result.get("hasil_perhitungan") or {}
    if calculation:
        render_calculation_cards(calculation)

    col_left, col_right = st.columns(2)
    with col_left:
        render_list_panel("Temuan Dokumen Rujukan", result.get("temuan_dokumen") or [])
        render_list_panel("Indikasi Penyebab yang Perlu Diperiksa", result.get("kemungkinan_penyebab") or [])
    with col_right:
        render_list_panel("Langkah Pemeriksaan Lanjutan", result.get("pemeriksaan_lanjutan") or [])
        render_list_panel("Batasan Analisis", result.get("keterbatasan") or [])

    sources = result.get("sumber") or []
    if sources:
        st.markdown("#### Dokumen Rujukan yang Digunakan")
        score_name = "Skor RRF" if retrieval_method == "hybrid" else "Cosine Similarity"
        for src in sources:
            page_info = f" · Hal. {src['halaman']}" if src.get("halaman") else ""
            link_html = (
                f'<div style="margin-top:0.45rem;"><a href="{_escape(src["url"])}" target="_blank" '
                f'style="color:#38BDF8; font-size:0.83rem; text-decoration:none;">Buka tautan publikasi / dokumentasi asli ↗</a></div>'
                if src.get("url")
                else ""
            )
            st.markdown(
                f"""
                <div class="source-card">
                    <div class="source-top">
                        <span class="chunk-badge">{_escape(src.get("id_chunk"))}</span>
                        <span class="score-badge">{_escape(src.get("nama_file"))}{_escape(page_info)} · {score_name}: {float(src.get("skor_retrieval", 0.0)):.3f}</span>
                    </div>
                    <div class="source-title">{_escape(src.get("judul"))}</div>
                    <div class="source-excerpt">{_escape(src.get("kutipan"))}</div>
                    {link_html}
                </div>
                """,
                unsafe_allow_html=True,
            )

    with st.expander("Lihat Struktur JSON Tervalidasi (Skema Pydantic)"):
        st.json(result)


def render_inline_measurement_inputs() -> dict[str, Any] | None:
    calc_mode = st.selectbox(
        "Mode perhitungan data operasional PLTS",
        [
            "Tanpa input tabel (deteksi otomatis bila angka ditulis di pertanyaan)",
            "Performance Ratio (PR)",
            "Capacity Utilization Factor (CUF)",
            "Selisih Produksi Energi",
            "Evaluasi Lengkap (PR + CUF + Selisih Produksi)",
        ],
    )
    if calc_mode.startswith("Tanpa input"):
        return None

    try:
        if calc_mode == "Performance Ratio (PR)":
            c1, c2, c3 = st.columns(3)
            e_grid = c1.number_input("E_Grid (kWh)", min_value=0.0, value=900.0, step=10.0, key="in_pr_e")
            glob_inc = c2.number_input("GlobInc bidang modul (kWh/m²)", min_value=0.01, value=150.0, step=5.0, key="in_pr_g")
            pnom = c3.number_input("Kapasitas PnomPV (kWp)", min_value=0.01, value=10.0, step=1.0, key="in_pr_p")
            return calculate_performance_ratio(e_grid, glob_inc, pnom)

        if calc_mode == "Capacity Utilization Factor (CUF)":
            c1, c2, c3 = st.columns(3)
            e_act = c1.number_input("Energi aktual (kWh)", min_value=0.0, value=720.0, step=10.0, key="in_cuf_e")
            p_inst = c2.number_input("Kapasitas terpasang (kW)", min_value=0.01, value=10.0, step=1.0, key="in_cuf_p")
            hours = c3.number_input("Durasi periode (jam)", min_value=1.0, value=720.0, step=24.0, key="in_cuf_h")
            return calculate_cuf(e_act, p_inst, hours)

        if calc_mode == "Selisih Produksi Energi":
            c1, c2 = st.columns(2)
            actual = c1.number_input("Energi aktual (kWh)", min_value=0.0, value=900.0, step=10.0, key="in_diff_a")
            ref = c2.number_input("Energi acuan / simulasi (kWh)", min_value=0.0, value=1050.0, step=10.0, key="in_diff_r")
            return calculate_energy_difference(actual, ref)

        c1, c2, c3, c4, c5 = st.columns(5)
        e_grid = c1.number_input("E_Grid aktual (kWh)", min_value=0.0, value=900.0, step=10.0, key="in_all_e")
        glob_inc = c2.number_input("GlobInc (kWh/m²)", min_value=0.01, value=150.0, step=5.0, key="in_all_g")
        pnom = c3.number_input("PnomPV (kWp)", min_value=0.01, value=10.0, step=1.0, key="in_all_p")
        hours = c4.number_input("Durasi (jam)", min_value=1.0, value=720.0, step=24.0, key="in_all_h")
        ref = c5.number_input("Energi acuan (kWh)", min_value=0.0, value=1050.0, step=10.0, key="in_all_r")
        return {
            "pr": calculate_performance_ratio(e_grid, glob_inc, pnom),
            "cuf": calculate_cuf(e_grid, pnom, hours),
            "selisih_energi": calculate_energy_difference(e_grid, ref),
        }
    except ValueError as exc:
        st.error(str(exc))
        return None


def compute_live_benchmark(engine: AssistantEngine, top_k: int, threshold: float) -> tuple[dict[str, dict[str, float]], list[dict[str, Any]]]:
    """Hitung perbandingan metrik retrieval sebelum dan sesudah perbaikan pada kasus uji."""
    cases_path = settings.project_root / "tests" / "test_cases.json"
    cases = json.loads(cases_path.read_text(encoding="utf-8"))

    modes = [
        ("Baseline Awal (TF-IDF Minggu 8)", "tfidf", False),
        ("TF-IDF + Filter Kode Perangkat", "tfidf", True),
        ("Hybrid (BM25 + Semantik LSA)", "hybrid", True),
    ]
    summary_metrics: dict[str, dict[str, float]] = {}
    detail_rows: list[dict[str, Any]] = []

    for label, method, guard in modes:
        expected_total = 0
        expected_found = 0
        cross_total = 0
        cross_hit = 0
        neg_total = 0
        neg_pass = 0

        for case in cases:
            hits = engine.search(
                case["question"],
                top_k=top_k,
                threshold=threshold,
                method=method,
                enforce_identifier_guard=guard,
            )
            got_docs = list(dict.fromkeys(h.chunk.doc_id for h in hits))
            exp_docs = case.get("expected_doc_ids", [])
            found = [d for d in exp_docs if d in got_docs]
            expected_total += len(exp_docs)
            expected_found += len(found)

            if case["category"] == "cross_document":
                cross_total += 1
                cross_hit += int(len(found) == len(exp_docs))
            if case.get("expect_no_hit"):
                neg_total += 1
                neg_pass += int(len(hits) == 0)

            if method == "hybrid" or not guard:
                detail_rows.append(
                    {
                        "Konfigurasi": "Sebelum Perbaikan (TF-IDF Awal)" if not guard else "Sesudah Perbaikan (Hybrid)",
                        "ID": case["id"],
                        "Kategori": case["category"],
                        "Target": ", ".join(exp_docs) if exp_docs else "(Tolak / Kosong)",
                        "Terambil": ", ".join(got_docs) if got_docs else "(Kosong)",
                        "Skor Tertinggi": round(hits[0].score, 3) if hits else 0.0,
                        "Hasil": (
                            ("Lulus" if len(hits) == 0 else "False Positive")
                            if case.get("expect_no_hit")
                            else ("Lengkap" if len(found) == len(exp_docs) else "Sebagian/Gagal")
                        ),
                    }
                )

        summary_metrics[label] = {
            "cakupan_target": round((expected_found / expected_total * 100.0) if expected_total else 0.0, 1),
            "lintas_dokumen": round((cross_hit / cross_total * 100.0) if cross_total else 0.0, 1),
            "penolakan_benar": round((neg_pass / neg_total * 100.0) if neg_total else 0.0, 1),
        }

    return summary_metrics, detail_rows


def main() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    if "uploaded_docs" not in st.session_state:
        st.session_state["uploaded_docs"] = ()
    if "session_api_key" not in st.session_state:
        st.session_state["session_api_key"] = ""
    if "session_model" not in st.session_state:
        st.session_state["session_model"] = settings.llm_model or "openai/gpt-4o-mini"
    if "session_base_url" not in st.session_state:
        st.session_state["session_base_url"] = (
            settings.llm_base_url or "https://openrouter.ai/api/v1"
        )

    with st.sidebar:
        st.markdown("### Parameter Retrieval")
        method_choice = st.selectbox(
            "Metode pencarian dokumen",
            options=["hybrid", "tfidf"],
            index=0 if settings.retrieval_method == "hybrid" else 1,
            format_func=lambda m: (
                "Hybrid (BM25 + Semantik LSA)" if m == "hybrid" else "Baseline TF-IDF (Cosine)"
            ),
        )
        top_k = st.slider(
            "Jumlah potongan dokumen (Top-k)",
            min_value=1,
            max_value=8,
            value=settings.top_k,
        )
        threshold = st.slider(
            "Ambang skor relevansi",
            min_value=0.0,
            max_value=0.60,
            value=float(settings.retrieval_threshold),
            step=0.01,
        )

        st.divider()
        st.markdown("### Model AI Generatif")
        try:
            engine = build_cached_engine(
                st.session_state["uploaded_docs"],
                st.session_state["session_api_key"],
                st.session_state["session_model"],
                st.session_state["session_base_url"],
            )
        except Exception as exc:
            st.error(f"Gagal memuat basis pengetahuan: {exc}")
            st.stop()

        active_model_name = (
            engine.llm_client.model if engine.llm_client is not None else None
        )
        if active_model_name:
            st.success(f"Terhubung: {active_model_name}")
        elif engine.llm_initialization_error:
            st.warning(f"Koneksi model belum aktif ({engine.llm_initialization_error}).")
        else:
            st.info("Mode aktif: Sintesis Ekstraktif Rujukan (tanpa API eksternal).")

        with st.expander("Konfigurasi Endpoint Model (Opsional)"):
            provider_preset = st.selectbox(
                "Preset penyedia endpoint",
                [
                    "OpenRouter",
                    "Google Gemini (OpenAI-compatible)",
                    "OpenAI API",
                    "Kustom / Lokal",
                ],
            )
            if provider_preset == "OpenRouter":
                default_url = "https://openrouter.ai/api/v1"
                default_mdl = (
                    st.session_state["session_model"]
                    if "/" in st.session_state["session_model"]
                    else "openai/gpt-4o-mini"
                )
            elif provider_preset.startswith("Google"):
                default_url = "https://generativelanguage.googleapis.com/v1beta/openai/"
                default_mdl = "gemini-2.5-flash"
            elif provider_preset == "OpenAI API":
                default_url = ""
                default_mdl = "gpt-4o-mini"
            else:
                default_url = st.session_state["session_base_url"]
                default_mdl = st.session_state["session_model"]

            in_key = st.text_input("API Key sesi ini", type="password", value=st.session_state["session_api_key"])
            in_mdl = st.text_input(
                "Nama model",
                value=default_mdl,
                help="Contoh OpenRouter: openai/gpt-4o-mini, google/gemini-2.5-flash, atau meta-llama/llama-3.3-70b-instruct:free",
            )
            in_url = st.text_input("Base URL (kosongkan untuk OpenAI standar)", value=default_url)
            col_a, col_b = st.columns(2)
            if col_a.button("Terapkan", use_container_width=True):
                st.session_state["session_api_key"] = in_key.strip()
                st.session_state["session_model"] = in_mdl.strip()
                st.session_state["session_base_url"] = in_url.strip()
                st.rerun()
            if col_b.button("Reset", use_container_width=True):
                st.session_state["session_api_key"] = ""
                st.rerun()

        st.divider()
        st.markdown("### Batas Akses Sistem")
        st.caption(
            "• Tidak terhubung langsung ke SCADA atau inverter.\n\n"
            "• Tidak mengubah setelan proteksi peralatan.\n\n"
            "• Pemeriksaan fisik tetap diverifikasi oleh teknisi berwenang."
        )

    method_badge = "Hybrid BM25 + LSA" if method_choice == "hybrid" else "TF-IDF Cosine"
    mode_badge = f"Generatif ({active_model_name})" if active_model_name else "Ekstraktif Terverifikasi"

    st.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-eyebrow">Sistem Pendukung Analisis Teknis · Fariz Ridhwan (04231031)</div>
            <h1 class="hero-title">Asisten Analisis Kinerja dan Gangguan PLTS On-Grid</h1>
            <p class="hero-subtitle">
                Analisis penurunan kinerja sistem fotovoltaik terhubung jaringan melalui penelusuran dokumen teknis (RAG),
                kalkulator deterministik Python (PR, CUF, dan selisih produksi), serta validasi rujukan terstruktur.
            </p>
            <div class="kpi-strip">
                <div class="kpi-pill">
                    <div class="kpi-label">Basis Pengetahuan</div>
                    <div class="kpi-value">{len(engine.documents)} Dokumen · {len(engine.chunks)} Chunk</div>
                </div>
                <div class="kpi-pill">
                    <div class="kpi-label">Metode Retrieval</div>
                    <div class="kpi-value">{_escape(method_badge)}</div>
                </div>
                <div class="kpi-pill">
                    <div class="kpi-label">Konfigurasi Pencarian</div>
                    <div class="kpi-value">Top-{top_k} · Ambang {threshold:.2f}</div>
                </div>
                <div class="kpi-pill">
                    <div class="kpi-label">Mode Penyusunan</div>
                    <div class="kpi-value">{_escape(mode_badge)}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_analisis, tab_kalkulator, tab_kb, tab_evaluasi = st.tabs(
        [
            "⚡ Analisis Kinerja & Gangguan",
            "📐 Kalkulator Parameter PLTS",
            "📚 Basis Pengetahuan",
            "📊 Evaluasi & Rancangan Sistem",
        ]
    )

    with tab_analisis:
        st.markdown("#### Contoh Skenario Pengujian")
        presets = [
            (
                "Penurunan PR & Soiling",
                "Produksi energi PLTS mengalami penurunan pada musim kemarau. Jelaskan kaitan Performance Ratio dengan soiling loss menurut dokumentasi PVsyst dan hitung PR jika E_Grid 900 kWh, GlobInc 150 kWh/m², serta Pnom 10 kWp.",
            ),
            (
                "Metode AI & Data Kinerja",
                "Apa metode AI yang dibahas untuk diagnosis gangguan PLTS grid-connected dan mengapa penurunan data produksi saja belum cukup memastikan penyebab tunggal gangguan?",
            ),
            (
                "Evaluasi CUF Bulanan",
                "Hitung nilai CUF apabila energi aktual yang dihasilkan 720 kWh, kapasitas terpasang 10 kW, dan periode pengamatan 720 jam.",
            ),
            (
                "Uji Kode Alarm Inverter (E031)",
                "Apa arti kode alarm E031 pada inverter Huawei SUN2000?",
            ),
        ]
        p_cols = st.columns(4)
        for col, (p_label, p_text) in zip(p_cols, presets):
            with col:
                if st.button(p_label, use_container_width=True):
                    st.session_state["question_box"] = p_text

        question = st.text_area(
            "Pertanyaan Teknis PLTS On-Grid",
            key="question_box",
            height=115,
            placeholder="Contoh: Mengapa kalibrasi sensor penting pada deteksi gangguan berbasis model dan data apa yang diperlukan saat PR turun?",
        )

        with st.expander("Data Pengukuran Operasional PLTS (Opsional)", expanded=False):
            manual_calc = render_inline_measurement_inputs()

        col_btn, col_clear = st.columns([3, 1])
        run_clicked = col_btn.button(
            "Jalankan Analisis Sistem",
            type="primary",
            use_container_width=True,
            disabled=not question.strip(),
        )
        if col_clear.button("Bersihkan Hasil", use_container_width=True):
            st.session_state.pop("last_result", None)
            st.session_state.pop("last_query", None)
            st.rerun()

        if run_clicked:
            with st.spinner("Menelusuri dokumen rujukan, menjalankan kalkulasi, dan memvalidasi output..."):
                try:
                    answer = engine.ask(
                        question,
                        calculation_result=manual_calc,
                        top_k=top_k,
                        threshold=threshold,
                        method=method_choice,
                    )
                    st.session_state["last_result"] = answer.model_dump()
                    st.session_state["last_query"] = question.strip()
                    st.session_state["last_method"] = method_choice
                except Exception as exc:
                    st.error(f"Terjadi kesalahan saat memproses analisis: {exc}")

        saved_result = st.session_state.get("last_result")
        if saved_result:
            st.divider()
            st.caption(f"Pertanyaan yang dianalisis: **{st.session_state.get('last_query', '')}**")
            render_analysis_output(
                saved_result,
                retrieval_method=st.session_state.get("last_method", method_choice),
                llm_active=engine.llm_client is not None,
            )

    with tab_kalkulator:
        st.markdown("#### Kalkulator Parameter Kinerja PLTS")
        st.caption(
            "Seluruh perhitungan dieksekusi oleh fungsi Python secara deterministik untuk menjaga ketepatan angka dan satuan."
        )

        calc_tab1, calc_tab2, calc_tab3 = st.tabs(
            [
                "Performance Ratio (PR)",
                "Capacity Utilization Factor (CUF)",
                "Selisih Produksi Energi",
            ]
        )

        with calc_tab1:
            c1, c2, c3 = st.columns(3)
            pr_e = c1.number_input("Energi ke Jaringan E_Grid (kWh)", min_value=0.0, value=960.0, step=10.0, key="tab_pr_e")
            pr_g = c2.number_input("Iradiasi Bidang Modul GlobInc (kWh/m²)", min_value=0.01, value=150.0, step=5.0, key="tab_pr_g")
            pr_p = c3.number_input("Daya Puncak STC PnomPV (kWp)", min_value=0.01, value=8.0, step=0.5, key="tab_pr_p")
            try:
                pr_res = calculate_performance_ratio(pr_e, pr_g, pr_p)
                render_calculation_cards(pr_res)
                st.latex(r"PR = \frac{E_{Grid}}{GlobInc \times P_{nom,PV}} \times 100\%")
            except ValueError as exc:
                st.error(str(exc))

        with calc_tab2:
            c1, c2, c3 = st.columns(3)
            cuf_e = c1.number_input("Energi Aktual (kWh)", min_value=0.0, value=1080.0, step=10.0, key="tab_cuf_e")
            cuf_p = c2.number_input("Kapasitas Terpasang (kW)", min_value=0.01, value=10.0, step=0.5, key="tab_cuf_p")
            cuf_h = c3.number_input("Durasi Evaluasi (jam)", min_value=1.0, value=720.0, step=24.0, key="tab_cuf_h")
            try:
                cuf_res = calculate_cuf(cuf_e, cuf_p, cuf_h)
                render_calculation_cards(cuf_res)
                st.latex(r"CUF = \frac{E_{aktual}}{P_{terpasang} \times t_{jam}} \times 100\%")
            except ValueError as exc:
                st.error(str(exc))

        with calc_tab3:
            c1, c2 = st.columns(2)
            d_act = c1.number_input("Energi Aktual Terukur (kWh)", min_value=0.0, value=920.0, step=10.0, key="tab_d_a")
            d_ref = c2.number_input("Energi Acuan / Target Simulasi (kWh)", min_value=0.0, value=1050.0, step=10.0, key="tab_d_r")
            try:
                diff_res = calculate_energy_difference(d_act, d_ref)
                render_calculation_cards(diff_res)
                st.latex(r"\Delta E = E_{aktual} - E_{acuan}")
            except ValueError as exc:
                st.error(str(exc))

    with tab_kb:
        st.markdown("#### Korpus Dokumen Rujukan & Grounding")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Dokumen Aktif", len(engine.documents))
        m2.metric("Total Chunk", len(engine.chunks))
        m3.metric("Ukuran Maks. Chunk", f"{settings.chunk_size} kar")
        m4.metric("Overlap Chunk", f"{settings.chunk_overlap} kar")

        with st.expander("Tambahkan Dokumen Manual Peralatan Sementara (.pdf / .md / .txt)"):
            st.caption(
                "Gunakan fitur ini untuk menambahkan manual resmi sesuai merek dan seri inverter pada sesi aktif (misalnya daftar kode proteksi/alarm)."
            )
            uploaded = st.file_uploader(
                "Pilih file manual atau dokumen teknis",
                type=["pdf", "md", "txt"],
                key="kb_uploader",
            )
            u_col1, u_col2 = st.columns([2, 1])
            if u_col1.button("Indeks Dokumen Tambahan", disabled=uploaded is None, use_container_width=True):
                if uploaded is not None:
                    try:
                        next_idx = len(engine.documents) + 1
                        new_doc = parse_uploaded_document(
                            uploaded.name,
                            uploaded.getvalue(),
                            fallback_doc_id=f"M{next_idx}",
                        )
                        existing = list(st.session_state["uploaded_docs"])
                        existing = [d for d in existing if d.path != new_doc.path]
                        existing.append(new_doc)
                        st.session_state["uploaded_docs"] = tuple(existing)
                        st.success(f"Dokumen {new_doc.doc_id} ({new_doc.title}) berhasil diindeks.")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Gagal memproses dokumen: {exc}")
            if u_col2.button(
                "Hapus Dokumen Tambahan",
                disabled=not st.session_state["uploaded_docs"],
                use_container_width=True,
            ):
                st.session_state["uploaded_docs"] = ()
                st.rerun()

        filter_kw = st.text_input(
            "Filter dokumen atau kata kunci teknis",
            placeholder="Ketik kata kunci, misalnya: soiling, PVsyst, kalibrasi, inverter...",
        )
        doc_chunk_counts: dict[str, int] = {}
        for ch in engine.chunks:
            doc_chunk_counts[ch.doc_id] = doc_chunk_counts.get(ch.doc_id, 0) + 1

        for doc in engine.documents:
            if filter_kw and filter_kw.lower() not in f"{doc.doc_id} {doc.title} {doc.text}".lower():
                continue
            category = (
                "Dokumentasi Teknis PVsyst"
                if "pvsyst" in doc.path.lower()
                else ("Manual Tambahan" if doc.path.startswith("unggah/") else "Artikel Jurnal Ilmiah")
            )
            chunk_n = doc_chunk_counts.get(doc.doc_id, 0)
            with st.expander(f"{doc.doc_id} · {doc.title}  [{category} · {chunk_n} chunk]"):
                st.caption(f"Lokasi sumber: `{doc.path}`")
                if doc.source_url:
                    st.markdown(f"Tautan referensi: [{doc.source_url}]({doc.source_url})")
                st.markdown(doc.text)

    with tab_evaluasi:
        st.markdown("#### Rancangan Alur Sistem")
        st.markdown(
            """
            <div class="arch-grid">
                <div class="arch-node">
                    <div class="arch-step">Tahap 1 · Basis Pengetahuan</div>
                    <div class="arch-name">Ekstraksi & Chunking</div>
                    <div class="arch-desc">Membaca jurnal teknis, dokumentasi PVsyst, dan manual PDF/MD menjadi potongan 1.100 karakter (overlap 160) beserta metadata ID chunk.</div>
                </div>
                <div class="arch-node">
                    <div class="arch-step">Tahap 2 · Pencarian Konteks</div>
                    <div class="arch-name">Retrieval & Seleksi Kode</div>
                    <div class="arch-desc">Mencari Top-4 chunk memakai TF-IDF atau Hybrid (BM25 + LSA) serta menolak pencocokan palsu pada kode alarm perangkat yang tidak dikenal.</div>
                </div>
                <div class="arch-node">
                    <div class="arch-step">Tahap 3 · Komputasi Numerik</div>
                    <div class="arch-name">Kalkulator Python</div>
                    <div class="arch-desc">Menghitung PR, CUF, dan selisih produksi secara deterministik lengkap dengan pemeriksaan batas kewajaran fisis dan kesamaan periode.</div>
                </div>
                <div class="arch-node">
                    <div class="arch-step">Tahap 4 · Kendali Output</div>
                    <div class="arch-name">Sintesis & Validasi Pydantic</div>
                    <div class="arch-desc">Memastikan format JSON sesuai skema 8 field, memverifikasi kecocokan ID chunk yang dikutip, dan menerapkan fallback aman saat sumber kosong.</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()
        st.markdown("#### Evaluasi Perbandingan Retrieval: Sebelum vs Sesudah Perbaikan")
        st.caption(
            "Pengujian langsung terhadap 11 skenario uji pada `tests/test_cases.json` (pertanyaan sumber tunggal, lintas dokumen, nilai lokasi tanpa data ukur, serta kode alarm spesifik seperti E031 dan A999)."
        )

        metrics_map, detail_rows = compute_live_benchmark(engine, top_k=top_k, threshold=threshold)
        cols = st.columns(3)
        for col, (cfg_name, m_vals) in zip(cols, metrics_map.items()):
            with col:
                st.markdown(
                    f"""
                    <div class="panel-card">
                        <div class="panel-title">{_escape(cfg_name)}</div>
                        <div style="font-size:0.86rem; color:#CBD5E1; margin-bottom:0.35rem;">
                            Cakupan Dokumen Target: <strong style="color:#22D3EE;">{m_vals['cakupan_target']:.1f}%</strong>
                        </div>
                        <div class="meter-track"><div class="meter-fill" style="width:{m_vals['cakupan_target']:.1f}%; background:#06B6D4;"></div></div>
                        <div style="font-size:0.86rem; color:#CBD5E1; margin:0.5rem 0 0.35rem 0;">
                            Pertanyaan Lintas Dokumen: <strong style="color:#10B981;">{m_vals['lintas_dokumen']:.1f}%</strong>
                        </div>
                        <div class="meter-track"><div class="meter-fill" style="width:{m_vals['lintas_dokumen']:.1f}%; background:#10B981;"></div></div>
                        <div style="font-size:0.86rem; color:#CBD5E1; margin:0.5rem 0 0.35rem 0;">
                            Penolakan Benar Kode Alarm: <strong style="color:#F59E0B;">{m_vals['penolakan_benar']:.1f}%</strong>
                        </div>
                        <div class="meter-track"><div class="meter-fill" style="width:{m_vals['penolakan_benar']:.1f}%; background:#F59E0B;"></div></div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with st.expander("Rincian Hasil Per Pertanyaan Uji (Sebelum vs Sesudah Perbaikan)"):
            st.dataframe(detail_rows, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
