from dataclasses import replace
from pathlib import Path

import app
from plts_assistant.config import settings
from plts_assistant.pipeline import AssistantEngine


def test_app_benchmark_and_helpers_execute_cleanly():
    project_root = Path(__file__).resolve().parents[1]
    engine = AssistantEngine(
        replace(settings, knowledge_base_dir=project_root / "knowledge_base"),
        use_llm=False,
    )
    metrics_map, detail_rows = app.compute_live_benchmark(
        engine, top_k=settings.top_k, threshold=settings.retrieval_threshold
    )
    assert "Baseline Awal (TF-IDF Minggu 8)" in metrics_map
    assert "Hybrid (BM25 + Semantik LSA)" in metrics_map
    assert metrics_map["Baseline Awal (TF-IDF Minggu 8)"]["penolakan_benar"] == 0.0
    assert metrics_map["Hybrid (BM25 + Semantik LSA)"]["penolakan_benar"] == 100.0
    assert metrics_map["Hybrid (BM25 + Semantik LSA)"]["cakupan_target"] == 100.0
    assert len(detail_rows) > 0
    assert app._escape("<script>") == "&lt;script&gt;"
