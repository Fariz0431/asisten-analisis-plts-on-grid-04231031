
from plts_assistant.web_search import normalize_results


def test_normalize_results_keeps_valid_http_sources_and_deduplicates():
    raw = [
        {"title": "Official PVsyst", "href": "https://www.pvsyst.com/help/", "body": "Documentation excerpt.", "date": "2026-12-01"},
        {"title": "Duplicate", "href": "https://www.pvsyst.com/help/", "body": "Duplicate entry."},
        {"title": "Invalid protocol", "href": "javascript:alert(1)", "body": "Do not keep this URL."},
        {"title": "Second source", "url": "https://example.org/pv", "snippet": "Another excerpt."},
    ]
    results = normalize_results(raw, max_results=5)
    assert len(results) == 2
    assert results[0]["domain"] == "pvsyst.com"
    assert results[0]["published"] == "2026-12-01"
    assert results[1]["url"] == "https://example.org/pv"


def test_normalize_results_obeys_max_results():
    raw = [{"title": f"Source {i}", "href": f"https://example{i}.org/", "body": "Text"} for i in range(6)]
    assert len(normalize_results(raw, max_results=3)) == 3


def test_normalize_results_returns_empty_for_invalid_result_shape():
    assert normalize_results([None, {}, {"href": "https://example.com"}]) == []
