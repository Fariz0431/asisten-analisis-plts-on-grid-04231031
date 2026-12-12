"""Skrip evaluasi perbandingan retrieval sebelum dan sesudah perbaikan."""

from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from plts_assistant.config import settings  # noqa: E402
from plts_assistant.pipeline import AssistantEngine  # noqa: E402


def _evaluate_configuration(
    engine: AssistantEngine,
    cases: list[dict[str, Any]],
    config_name: str,
    method: str,
    enforce_guard: bool,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    expected_total = 0
    expected_found = 0
    positive_cases = 0
    positive_full_hits = 0
    negative_cases = 0
    negative_rejected = 0

    for case in cases:
        results = engine.search(
            case["question"],
            top_k=settings.top_k,
            threshold=settings.retrieval_threshold,
            method=method,
            enforce_identifier_guard=enforce_guard,
        )
        retrieved_docs = list(dict.fromkeys(r.chunk.doc_id for r in results))
        expected_docs = case.get("expected_doc_ids", [])
        found_docs = [doc_id for doc_id in expected_docs if doc_id in retrieved_docs]
        expect_no_hit = bool(case.get("expect_no_hit", False))

        expected_total += len(expected_docs)
        expected_found += len(found_docs)

        if expect_no_hit:
            negative_cases += 1
            rejected = len(results) == 0
            negative_rejected += int(rejected)
            target_full = None
        else:
            positive_cases += 1
            target_full = len(found_docs) == len(expected_docs)
            positive_full_hits += int(target_full)
            rejected = None

        rows.append(
            {
                "configuration": config_name,
                "method": method,
                "identifier_guard": enforce_guard,
                "id": case["id"],
                "category": case["category"],
                "question": case["question"],
                "expected_doc_ids": ";".join(expected_docs),
                "retrieved_doc_ids": ";".join(retrieved_docs),
                "retrieved_chunk_ids": ";".join(r.chunk.chunk_id for r in results),
                "top_score": round(results[0].score, 4) if results else 0.0,
                "result_count": len(results),
                "all_expected_found": target_full,
                "negative_properly_rejected": rejected,
            }
        )

    metrics = {
        "question_count": len(cases),
        "target_document_coverage_pct": round(
            (expected_found / expected_total * 100.0) if expected_total else 0.0, 2
        ),
        "positive_full_match_pct": round(
            (positive_full_hits / positive_cases * 100.0) if positive_cases else 0.0, 2
        ),
        "negative_rejection_accuracy_pct": round(
            (negative_rejected / negative_cases * 100.0) if negative_cases else 0.0, 2
        ),
    }
    return rows, metrics


def main() -> int:
    case_path = ROOT / "tests" / "test_cases.json"
    cases = json.loads(case_path.read_text(encoding="utf-8"))
    engine = AssistantEngine(settings, use_llm=False)

    configurations = [
        ("sebelum_perbaikan_tfidf_awal", "tfidf", False),
        ("sesudah_perbaikan_tfidf_terfilter", "tfidf", True),
        ("sesudah_perbaikan_hybrid_lsa", "hybrid", True),
    ]

    all_rows: list[dict[str, Any]] = []
    summary_by_config: dict[str, Any] = {}
    for cfg_name, method, guard in configurations:
        rows, metrics = _evaluate_configuration(engine, cases, cfg_name, method, guard)
        all_rows.extend(rows)
        summary_by_config[cfg_name] = metrics

    output_dir = ROOT / "outputs"
    output_dir.mkdir(exist_ok=True)
    csv_path = output_dir / "retrieval_evaluation.csv"
    json_path = output_dir / "retrieval_evaluation.json"

    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(all_rows[0].keys()))
        writer.writeheader()
        writer.writerows(all_rows)

    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "document_count": len(engine.documents),
        "chunk_count": len(engine.chunks),
        "top_k": settings.top_k,
        "threshold": settings.retrieval_threshold,
        "comparison": summary_by_config,
        "records": all_rows,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Dokumen terindeks: {len(engine.documents)} | Total chunk: {len(engine.chunks)}")
    for cfg_name, metrics in summary_by_config.items():
        print(
            f"- {cfg_name}: cakupan target={metrics['target_document_coverage_pct']}%, "
            f"ketepatan penuh={metrics['positive_full_match_pct']}%, "
            f"penolakan benar={metrics['negative_rejection_accuracy_pct']}%"
        )
    print(f"File CSV: {csv_path}")
    print(f"File JSON: {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
