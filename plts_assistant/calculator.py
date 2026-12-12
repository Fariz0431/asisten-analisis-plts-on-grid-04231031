"""Kalkulator deterministik parameter kinerja PLTS On-Grid."""

from __future__ import annotations

import math
import re
from typing import Any


def _positive_finite(name: str, value: float, *, allow_zero: bool = False) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} harus berupa angka.") from exc
    if not math.isfinite(number):
        raise ValueError(f"{name} harus bernilai hingga (finite).")
    if number < 0 or (number == 0 and not allow_zero):
        qualifier = "tidak boleh negatif" if allow_zero else "harus lebih besar dari nol"
        raise ValueError(f"{name} {qualifier}.")
    return number


def calculate_performance_ratio(
    energy_grid_kwh: float,
    glob_inc_kwh_m2: float,
    installed_power_kwp: float,
) -> dict[str, Any]:
    """Hitung Performance Ratio (PR) sistem PLTS grid-connected standar.

    Rumus PVsyst: PR = E_Grid / (GlobInc * PnomPV).
    """
    energy = _positive_finite("Energi E_Grid (kWh)", energy_grid_kwh, allow_zero=True)
    irradiation = _positive_finite("Iradiasi bidang modul GlobInc (kWh/m²)", glob_inc_kwh_m2)
    power = _positive_finite("Kapasitas terpasang PnomPV (kWp)", installed_power_kwp)

    energi_teoretis_stc = irradiation * power
    pr = energy / energi_teoretis_stc
    persen = pr * 100.0

    peringatan: str | None = None
    if persen > 100.0:
        peringatan = (
            "Nilai PR melampaui 100%. Periksa kesamaan periode pencatatan E_Grid dan GlobInc, "
            "kalibrasi piranometer bidang modul, serta kesesuaian nilai kapasitas PnomPV."
        )
    elif persen < 50.0:
        peringatan = (
            "Nilai PR berada di bawah 50%, menunjukkan rugi sistem yang sangat besar "
            "atau adanya ketidakcocokan data periode pengukuran."
        )

    payload: dict[str, Any] = {
        "nama": "Performance Ratio (PR)",
        "nilai": round(pr, 6),
        "persen": round(persen, 2),
        "e_grid_kwh": energy,
        "glob_inc_kwh_m2": irradiation,
        "pnom_kwp": power,
        "energi_teoretis_kwh": round(energi_teoretis_stc, 2),
        "formula": "PR = E_Grid / (GlobInc × PnomPV)",
        "catatan": "Periode pengukuran E_Grid dan GlobInc wajib sama pada sistem grid-connected standar.",
    }
    if peringatan:
        payload["peringatan_validasi"] = peringatan
    return payload


def calculate_cuf(
    energy_kwh: float,
    installed_power_kw: float,
    period_hours: float,
) -> dict[str, Any]:
    """Hitung Capacity Utilization Factor (CUF)."""
    energy = _positive_finite("Energi aktual (kWh)", energy_kwh, allow_zero=True)
    power = _positive_finite("Kapasitas terpasang (kW)", installed_power_kw)
    hours = _positive_finite("Durasi periode (jam)", period_hours)

    energi_maksimum = power * hours
    cuf = energy / energi_maksimum
    persen = cuf * 100.0

    peringatan: str | None = None
    if persen > 100.0:
        peringatan = (
            "Nilai CUF melebihi 100% (secara fisis melampaui batas kapasitas terpasang). "
            "Periksa kembali satuan energi, kapasitas daya, dan jumlah jam pengamatan."
        )
    elif persen > 35.0:
        peringatan = (
            "Nilai CUF di atas 35% tergolong tidak lazim untuk PLTS tanpa pelacak matahari. "
            "Pastikan durasi jam periode sudah mencakup seluruh jam dalam rentang hari/bulan (24 jam/hari)."
        )

    payload: dict[str, Any] = {
        "nama": "Capacity Utilization Factor (CUF)",
        "nilai": round(cuf, 6),
        "persen": round(persen, 2),
        "energi_aktual_kwh": energy,
        "kapasitas_kw": power,
        "durasi_jam": hours,
        "energi_kapasitas_penuh_kwh": round(energi_maksimum, 2),
        "formula": "CUF = E_aktual / (P_terpasang × t_jam)",
        "catatan": "Durasi t_jam menggunakan total jam kalender pada periode evaluasi (misalnya 720 jam untuk 30 hari).",
    }
    if peringatan:
        payload["peringatan_validasi"] = peringatan
    return payload


def calculate_energy_difference(
    actual_energy_kwh: float,
    reference_energy_kwh: float,
) -> dict[str, Any]:
    """Hitung selisih produksi energi aktual terhadap energi acuan/target."""
    actual = _positive_finite("Energi aktual (kWh)", actual_energy_kwh, allow_zero=True)
    reference = _positive_finite("Energi acuan (kWh)", reference_energy_kwh, allow_zero=True)

    difference = actual - reference
    percentage = (difference / reference * 100.0) if reference > 0 else None
    return {
        "nama": "Selisih Produksi Energi",
        "energi_aktual_kwh": actual,
        "energi_acuan_kwh": reference,
        "selisih_kwh": round(difference, 2),
        "persentase_terhadap_referensi": round(percentage, 2) if percentage is not None else None,
        "formula": "ΔE = E_aktual − E_acuan",
        "catatan": "Nilai negatif menunjukkan produksi aktual lebih rendah dibandingkan nilai acuan.",
    }


def _parse_number(raw: str) -> float:
    cleaned = raw.strip()
    if "," in cleaned and "." in cleaned:
        if cleaned.rfind(",") > cleaned.rfind("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")
    return float(cleaned)


def extract_calculation_from_text(
    question: str,
) -> tuple[dict[str, Any], list[str]]:
    """Deteksi parameter numerik dari teks pertanyaan apabila pengguna menuliskannya langsung.

    Mengembalikan (hasil_perhitungan, daftar_data_kurang).
    """
    text = question.strip()
    lower = text.lower()
    num_pat = r"(\d+(?:[.,]\d+)?)"

    wants_pr = bool(
        re.search(r"\b(?:hitung|berapa|nilai)\b.*\b(?:pr|performance\s+ratio)\b", lower)
        or re.search(r"\b(?:globinc|iradiasi)\b", lower)
    )
    wants_cuf = bool(
        re.search(r"\b(?:hitung|berapa|nilai)\b.*\b(?:cuf|capacity\s+utilization)\b", lower)
        or re.search(r"\d+(?:[.,]\d+)?\s*jam\b", lower)
    )
    wants_diff = bool(
        re.search(r"\b(?:hitung|berapa)\b.*\bselisih\b", lower)
        and re.search(r"\b(?:referensi|acuan|target)\b", lower)
    )

    if not (wants_pr or wants_cuf or wants_diff):
        return {}, []

    e_match = re.search(
        rf"(?:e_grid|energi(?:\s+aktual|\s+grid|\s+produksi)?)\s*(?:=|:|sebesar)?\s*{num_pat}\s*kwh\b(?!\s*/)",
        lower,
    ) or re.search(rf"\b{num_pat}\s*kwh\b(?!\s*/\s*m)", lower)

    irr_match = re.search(
        rf"(?:globinc|iradiasi(?:\s+bidang\s+modul)?)\s*(?:=|:|sebesar)?\s*{num_pat}\s*kwh\s*/\s*m(?:2|²)?",
        lower,
    ) or re.search(rf"\b{num_pat}\s*kwh\s*/\s*m(?:2|²)\b", lower)

    p_kwp_match = re.search(
        rf"(?:pnom(?:\s*pv)?|kapasitas(?:\s+terpasang)?|daya(?:\s+terpasang)?)\s*(?:=|:|sebesar)?\s*{num_pat}\s*kwp?\b",
        lower,
    ) or re.search(rf"\b{num_pat}\s*kwp\b", lower)

    p_kw_match = p_kwp_match or re.search(rf"\b{num_pat}\s*kw\b", lower)
    hours_match = re.search(
        rf"(?:periode(?:\s+pengamatan)?|durasi|selama|waktu)\s*(?:=|:)?\s*{num_pat}\s*jam\b",
        lower,
    ) or re.search(rf"\b{num_pat}\s*jam\b", lower)

    ref_match = re.search(
        rf"(?:energi\s+)?(?:referensi|acuan|target)\s*(?:=|:|sebesar)?\s*{num_pat}\s*kwh\b",
        lower,
    )

    results: dict[str, Any] = {}
    missing: list[str] = []

    if wants_pr:
        if e_match and irr_match and p_kwp_match:
            results["pr"] = calculate_performance_ratio(
                _parse_number(e_match.group(1)),
                _parse_number(irr_match.group(1)),
                _parse_number(p_kwp_match.group(1)),
            )
        elif re.search(r"\bhitung\b.*\b(?:pr|performance\s+ratio)\b", lower):
            if not e_match:
                missing.append("energi produksi E_Grid (kWh)")
            if not irr_match:
                missing.append("iradiasi bidang modul GlobInc (kWh/m²)")
            if not p_kwp_match:
                missing.append("kapasitas terpasang PnomPV (kWp)")

    if wants_cuf:
        if e_match and p_kw_match and hours_match:
            results["cuf"] = calculate_cuf(
                _parse_number(e_match.group(1)),
                _parse_number(p_kw_match.group(1)),
                _parse_number(hours_match.group(1)),
            )
        elif re.search(r"\bhitung\b.*\b(?:cuf|capacity\s+utilization)\b", lower):
            if not e_match:
                missing.append("energi aktual (kWh)")
            if not p_kw_match:
                missing.append("kapasitas terpasang (kW)")
            if not hours_match:
                missing.append("durasi periode pengamatan (jam)")

    if wants_diff:
        if e_match and ref_match:
            results["selisih_energi"] = calculate_energy_difference(
                _parse_number(e_match.group(1)),
                _parse_number(ref_match.group(1)),
            )
        elif re.search(r"\bhitung\b.*\bselisih\b", lower):
            if not e_match:
                missing.append("energi aktual (kWh)")
            if not ref_match:
                missing.append("energi acuan/referensi (kWh)")

    if len(results) == 1:
        return next(iter(results.values())), missing
    return results, missing
