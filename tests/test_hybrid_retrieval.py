from plts_assistant.documents import Chunk
from plts_assistant.hybrid_retrieval import HybridRetriever


def _chunk(chunk_id: str, text: str) -> Chunk:
    return Chunk(
        chunk_id=chunk_id,
        doc_id=chunk_id.split("-")[0],
        title=chunk_id,
        source_url=None,
        path=f"knowledge_base/{chunk_id}.md",
        text=text,
    )


def test_hybrid_returns_ranked_results_with_normalized_scores():
    chunks = [
        _chunk("D1-C001", "photovoltaic solar panel performance ratio energy yield"),
        _chunk("D2-C001", "battery storage capacity state of charge energy management"),
        _chunk("D3-C001", "solar soiling dust accumulation reduces photovoltaic energy output"),
        _chunk("D4-C001", "wind turbine aerodynamic power generation"),
    ]
    retriever = HybridRetriever(chunks)
    results = retriever.search("photovoltaic panel energy performance", top_k=3, threshold=0.0)
    assert results
    assert results[0].chunk.doc_id == "D1"
    assert all(0.0 <= result.score <= 1.0 for result in results)
    assert "LSA" in retriever.dense_backend or "TF-IDF" in retriever.dense_backend


def test_hybrid_filters_unknown_equipment_identifier():
    retriever = HybridRetriever(
        [
            _chunk("D1-C001", "General inverter fault and photovoltaic maintenance notes."),
            _chunk("D2-C001", "Grid connected solar performance ratio documentation."),
        ]
    )
    assert retriever.search("Apa arti alarm E031 pada inverter?", threshold=0.0) == []


def test_hybrid_rejects_invalid_threshold_and_empty_query():
    retriever = HybridRetriever([_chunk("D1-C001", "photovoltaic solar system")])
    try:
        retriever.search("   ")
    except ValueError:
        pass
    else:
        raise AssertionError("Query kosong harus ditolak.")
    try:
        retriever.search("solar", threshold=1.1)
    except ValueError:
        pass
    else:
        raise AssertionError("Threshold di luar rentang harus ditolak.")
