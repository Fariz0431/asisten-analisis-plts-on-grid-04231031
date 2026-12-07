import json
from types import SimpleNamespace

import pytest

from plts_assistant.agent import AGENT_TOOLS, ToolCallingAgent
from plts_assistant.documents import Chunk
from plts_assistant.retrieval import SearchResult


class DummyEngine:
    def __init__(self, return_hits=True):
        self.llm_client = None
        self.settings = SimpleNamespace(top_k=4, retrieval_threshold=0.12)
        self.return_hits = return_hits
        self.chunk = Chunk(
            chunk_id="D7-C001",
            doc_id="D7",
            title="Performance Ratio menurut PVsyst",
            source_url="https://www.pvsyst.com/help/project-design/results/performance-ratio-pr.html",
            path="knowledge_base/07_pvsyst_performance_ratio.md",
            text="PR = E_Grid / (GlobInc x PnomPV).",
        )

    def search(self, query, top_k=4, threshold=0.12):
        if not self.return_hits:
            return []
        return [SearchResult(chunk=self.chunk, score=0.8)][:top_k]


class FakeCompletions:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


def _tool_call(call_id, name, arguments):
    return SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(name=name, arguments=json.dumps(arguments)),
    )


def _response(message):
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def _attach_fake_llm(engine, responses):
    completions = FakeCompletions(responses)
    engine.llm_client = SimpleNamespace(
        client=SimpleNamespace(chat=SimpleNamespace(completions=completions)),
        model="fake-function-calling-model",
    )
    return completions


def _final_json(status="cukup_data", summary="Analisis selesai.", source_ids=None):
    return json.dumps({
        "status": status,
        "ringkasan": summary,
        "temuan_dokumen": [],
        "sumber": source_ids or [],
        "kemungkinan_penyebab": [],
        "pemeriksaan_lanjutan": [],
        "keterbatasan": [],
    })


def test_agent_exposes_retrieval_and_three_calculator_tools():
    names = {item["function"]["name"] for item in AGENT_TOOLS}
    assert names == {
        "search_knowledge_base",
        "search_web",
        "calculate_performance_ratio",
        "calculate_cuf",
        "calculate_energy_difference",
    }


def test_agent_cuf_tool_returns_deterministic_result():
    agent = ToolCallingAgent(DummyEngine())
    payload, hits, calculation = agent._execute_tool(
        "calculate_cuf",
        {"energy_kwh": 720, "installed_power_kw": 10, "period_hours": 720},
        top_k=4,
        threshold=0.12,
    )
    assert payload["persen"] == pytest.approx(10.0)
    assert calculation["persen"] == pytest.approx(10.0)
    assert hits == []


def test_agent_pr_tool_returns_deterministic_result():
    agent = ToolCallingAgent(DummyEngine())
    payload, _, _ = agent._execute_tool(
        "calculate_performance_ratio",
        {"energy_grid_kwh": 900, "glob_inc_kwh_m2": 150, "installed_power_kwp": 10},
        top_k=4,
        threshold=0.12,
    )
    assert payload["persen"] == pytest.approx(60.0)


def test_agent_retrieval_tool_returns_document_chunks():
    agent = ToolCallingAgent(DummyEngine())
    payload, hits, calculation = agent._execute_tool(
        "search_knowledge_base",
        {"query": "performance ratio PVsyst"},
        top_k=4,
        threshold=0.12,
    )
    assert payload["jumlah_hasil"] == 1
    assert payload["hasil"][0]["id_chunk"] == "D7-C001"
    assert len(hits) == 1
    assert calculation is None


def test_agent_unknown_tool_is_rejected():
    agent = ToolCallingAgent(DummyEngine())
    with pytest.raises(ValueError):
        agent._execute_tool("unknown_tool", {}, top_k=4, threshold=0.12)


def test_agent_without_llm_is_explicitly_retrieval_only():
    answer = ToolCallingAgent(DummyEngine()).ask("Apa itu Performance Ratio?")
    assert answer.agent_mode == "retrieval_only"
    assert answer.status == "perlu_verifikasi"
    assert answer.tool_calls == []
    assert answer.sumber[0].id_chunk == "D7-C001"


def test_agent_without_llm_reports_missing_retrieval():
    answer = ToolCallingAgent(DummyEngine(return_hits=False)).ask("Apa arti kode alarm A999?")
    assert answer.agent_mode == "retrieval_only"
    assert answer.status == "informasi_tidak_ditemukan"
    assert answer.sumber == []


def test_agent_end_to_end_calls_cuf_tool_then_returns_answer():
    engine = DummyEngine()
    completions = _attach_fake_llm(engine, [
        _response(SimpleNamespace(
            content=None,
            tool_calls=[_tool_call(
                "call_cuf", "calculate_cuf",
                {"energy_kwh": 720, "installed_power_kw": 10, "period_hours": 720},
            )],
        )),
        _response(SimpleNamespace(
            content=_final_json(summary="CUF yang dihitung adalah 10%."),
            tool_calls=None,
        )),
    ])

    answer = ToolCallingAgent(engine).ask("Hitungkan CUF PLTS.")

    assert answer.agent_mode == "tool_calling"
    assert answer.tool_calls == ["calculate_cuf"]
    assert answer.hasil_perhitungan["persen"] == pytest.approx(10.0)
    assert len(completions.calls) == 2
    assert completions.calls[1]["messages"][-1]["role"] == "tool"


def test_agent_can_call_retrieval_and_calculator_for_combined_question():
    engine = DummyEngine()
    completions = _attach_fake_llm(engine, [
        _response(SimpleNamespace(
            content=None,
            tool_calls=[
                _tool_call("call_search", "search_knowledge_base", {"query": "Performance Ratio PVsyst"}),
                _tool_call(
                    "call_pr", "calculate_performance_ratio",
                    {"energy_grid_kwh": 900, "glob_inc_kwh_m2": 150, "installed_power_kwp": 10},
                ),
            ],
        )),
        _response(SimpleNamespace(
            content=_final_json(
                summary="PR sebesar 60% berdasarkan data dan rumus PVsyst.",
                source_ids=["D7-C001"],
            ),
            tool_calls=None,
        )),
    ])

    answer = ToolCallingAgent(engine).ask("Jelaskan dan hitungkan PR PLTS.")

    assert answer.agent_mode == "tool_calling"
    assert set(answer.tool_calls) == {"search_knowledge_base", "calculate_performance_ratio"}
    assert answer.hasil_perhitungan["persen"] == pytest.approx(60.0)
    assert [source.id_chunk for source in answer.sumber] == ["D7-C001"]


def test_agent_keeps_calculation_if_final_llm_response_fails():
    engine = DummyEngine()
    _attach_fake_llm(engine, [
        _response(SimpleNamespace(
            content=None,
            tool_calls=[_tool_call(
                "call_cuf", "calculate_cuf",
                {"energy_kwh": 720, "installed_power_kw": 10, "period_hours": 720},
            )],
        )),
        RuntimeError("provider timeout"),
    ])

    answer = ToolCallingAgent(engine).ask("Hitungkan CUF PLTS.")

    assert answer.agent_mode == "tool_calling_partial"
    assert answer.hasil_perhitungan["persen"] == pytest.approx(10.0)
    assert answer.tool_calls == ["calculate_cuf"]
    assert any("jawaban akhir" in item for item in answer.keterbatasan)


def test_agent_keeps_data_insufficient_status_without_calling_tools():
    engine = DummyEngine()
    completions = _attach_fake_llm(engine, [
        _response(SimpleNamespace(
            content=_final_json(
                status="data_belum_cukup",
                summary="Masukkan energi aktual, kapasitas, dan durasi pengamatan.",
            ),
            tool_calls=None,
        ))
    ])

    answer = ToolCallingAgent(engine).ask("Hitungkan CUF PLTS saya.")

    assert answer.status == "data_belum_cukup"
    assert answer.tool_calls == []
    assert len(completions.calls) == 1


def test_agent_search_web_tool_returns_results():
    fake_results = [{
        "title": "PVsyst official documentation",
        "url": "https://www.pvsyst.com/help/example.html",
        "snippet": "Official documentation excerpt.",
        "domain": "pvsyst.com",
    }]
    agent = ToolCallingAgent(DummyEngine(), web_search_fn=lambda **kwargs: fake_results)
    payload, hits, calculation = agent._execute_tool(
        "search_web", {"query": "PVsyst PR"}, top_k=4, threshold=0.12
    )
    assert payload["jumlah_hasil"] == 1
    assert payload["hasil"][0]["url"] == fake_results[0]["url"]
    assert hits == []
    assert calculation is None


def test_agent_end_to_end_returns_web_sources_from_search_tool():
    url = "https://www.pvsyst.com/help/example.html"
    fake_results = [{
        "title": "PVsyst official documentation", "url": url,
        "snippet": "Official documentation excerpt.", "domain": "pvsyst.com",
    }]
    engine = DummyEngine()
    _attach_fake_llm(engine, [
        _response(SimpleNamespace(
            content=None,
            tool_calls=[_tool_call("call_web", "search_web", {"query": "PVsyst PR"})],
        )),
        _response(SimpleNamespace(
            content=json.dumps({
                "status": "cukup_data", "ringkasan": "Hasil pencarian menemukan dokumentasi yang relevan.",
                "temuan_dokumen": [], "sumber": [], "sumber_web": [url],
                "kemungkinan_penyebab": [], "pemeriksaan_lanjutan": [], "keterbatasan": [],
            }),
            tool_calls=None,
        )),
    ])
    answer = ToolCallingAgent(engine, web_search_fn=lambda **kwargs: fake_results).ask(
        "Cari dokumentasi PVsyst tentang PR."
    )
    assert answer.tool_calls == ["search_web"]
    assert len(answer.sumber_web) == 1
    assert answer.sumber_web[0].url == url
    assert answer.status == "perlu_verifikasi"
