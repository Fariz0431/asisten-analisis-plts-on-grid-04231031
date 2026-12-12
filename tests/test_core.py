import pytest
from pydantic import ValidationError

from plts_assistant.calculator import (
    calculate_cuf,
    calculate_energy_difference,
    calculate_performance_ratio,
    extract_calculation_from_text,
)
from plts_assistant.documents import chunk_text, parse_uploaded_document
from plts_assistant.schemas import AssistantAnswer


def test_performance_ratio_known_values():
    result = calculate_performance_ratio(
        energy_grid_kwh=900, glob_inc_kwh_m2=150, installed_power_kwp=10
    )
    assert result["nilai"] == pytest.approx(0.6)
    assert result["persen"] == pytest.approx(60.0)
    assert "peringatan_validasi" not in result


def test_performance_ratio_flags_exceeding_100_percent():
    result = calculate_performance_ratio(
        energy_grid_kwh=1700, glob_inc_kwh_m2=150, installed_power_kwp=10
    )
    assert result["persen"] > 100.0
    assert "peringatan_validasi" in result


def test_cuf_known_values():
    result = calculate_cuf(
        energy_kwh=720, installed_power_kw=10, period_hours=720
    )
    assert result["persen"] == pytest.approx(10.0)


def test_energy_difference():
    result = calculate_energy_difference(
        actual_energy_kwh=900, reference_energy_kwh=1000
    )
    assert result["selisih_kwh"] == pytest.approx(-100)
    assert result["persentase_terhadap_referensi"] == pytest.approx(-10)


def test_energy_difference_reference_zero():
    result = calculate_energy_difference(
        actual_energy_kwh=5, reference_energy_kwh=0
    )
    assert result["persentase_terhadap_referensi"] is None


@pytest.mark.parametrize(
    "args",
    [
        (1, 0, 1),
        (1, 1, 0),
        (-1, 1, 1),
        (float("nan"), 1, 1),
    ],
)
def test_pr_rejects_invalid_inputs(args):
    with pytest.raises(ValueError):
        calculate_performance_ratio(*args)


def test_cuf_rejects_zero_hours():
    with pytest.raises(ValueError):
        calculate_cuf(100, 10, 0)


def test_extract_calculation_from_natural_language():
    calc, missing = extract_calculation_from_text(
        "Hitung PR jika E_Grid 900 kWh, GlobInc 150 kWh/m², dan Pnom 10 kWp."
    )
    assert not missing
    assert calc["persen"] == pytest.approx(60.0)


def test_extract_calculation_detects_missing_parameter():
    calc, missing = extract_calculation_from_text(
        "Hitung PR apabila E_Grid 900 kWh dan Pnom 10 kWp."
    )
    assert calc == {}
    assert any("GlobInc" in item for item in missing)


def test_chunk_text_respects_limit_and_overlap():
    text = "kata " * 900
    chunks = chunk_text(text, chunk_size=300, overlap=50)
    assert len(chunks) > 1
    assert all(len(chunk) <= 300 for chunk in chunks)
    assert all(chunk.strip() for chunk in chunks)


def test_parse_uploaded_markdown_document():
    raw = b"# Manual Inverter SUN2000\nKode alarm E031 menandakan gangguan tegangan grid AC."
    doc = parse_uploaded_document("manual_sun2000.md", raw, fallback_doc_id="M1")
    assert doc.doc_id == "M1"
    assert "SUN2000" in doc.title
    assert "E031" in doc.text


def test_answer_schema_matches_eight_ppt_fields():
    answer = AssistantAnswer(status="perlu_verifikasi", ringkasan="Periksa sumber rujukan.")
    dumped = answer.model_dump()
    assert set(dumped.keys()) == {
        "status",
        "ringkasan",
        "hasil_perhitungan",
        "temuan_dokumen",
        "sumber",
        "kemungkinan_penyebab",
        "pemeriksaan_lanjutan",
        "keterbatasan",
    }
    assert dumped["hasil_perhitungan"] == {}


def test_answer_schema_rejects_extra_and_unknown_status():
    with pytest.raises(ValidationError):
        AssistantAnswer(status="verified", ringkasan="Status tidak dikenal.")
    with pytest.raises(ValidationError):
        AssistantAnswer(
            status="perlu_verifikasi",
            ringkasan="Tes field ekstra.",
            field_luar_scope="ditolak",
        )
