"""Uji singkat provider LLM yang dikonfigurasi pada file .env lokal."""
from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from plts_assistant.agent import ToolCallingAgent
from plts_assistant.config import settings
from plts_assistant.pipeline import AssistantEngine


def main() -> int:
    if not settings.llm_enabled:
        print("GAGAL: LLM_API_KEY dan LLM_MODEL harus diisi pada .env lokal.")
        return 2
    engine = AssistantEngine(settings)
    if engine.llm_client is None:
        print("GAGAL: klien LLM tidak dapat dibuat dari konfigurasi.")
        return 2

    agent = ToolCallingAgent(engine)
    checks = []
    calculation = agent.ask(
        "Hitung CUF jika energi aktual 720 kWh, kapasitas terpasang 10 kW, "
        "dan periode pengamatan 720 jam."
    )
    calculation_ok = (
        calculation.agent_mode == "tool_calling"
        and "calculate_cuf" in calculation.tool_calls
        and calculation.hasil_perhitungan is not None
        and abs(float(calculation.hasil_perhitungan.get("persen", -999)) - 10.0) < 1e-6
    )
    checks.append(("Function calling kalkulator CUF", calculation_ok, calculation.tool_calls))

    retrieval = agent.ask("Jelaskan pengertian Performance Ratio pada sistem PLTS On-Grid.")
    retrieval_ok = (
        retrieval.agent_mode == "tool_calling"
        and "search_knowledge_base" in retrieval.tool_calls
    )
    checks.append(("Function calling Knowledge Base", retrieval_ok, retrieval.tool_calls))

    for name, passed, tools_used in checks:
        print(f"{'LULUS' if passed else 'GAGAL'} · {name} · tools={tools_used}")
    if all(check[1] for check in checks):
        print("UJI PROVIDER BERHASIL: kalkulator dan retrieval dipanggil melalui provider.")
        return 0
    print("UJI PROVIDER BELUM LULUS: periksa model, endpoint, dan dukungan function calling.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
