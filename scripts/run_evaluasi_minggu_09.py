"""Bandingkan TF-IDF dan Hybrid pada 20 pertanyaan yang sama."""
from __future__ import annotations
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from plts_assistant.config import settings
from plts_assistant.pipeline import AssistantEngine


def evaluate_method(engine: AssistantEngine, cases: list[dict], method: str):
    rows = []
    expected_total = expected_found = 0
    negative_total = negative_correct = 0
    for case in cases:
        hits = engine.search(case["question"], method=method)
        retrieved_ids = list(dict.fromkeys(hit.chunk.doc_id for hit in hits))
        expected_ids = case.get("expected_doc_ids", [])
        found = [doc_id for doc_id in expected_ids if doc_id in retrieved_ids]
        expect_no_hit = bool(case.get("expect_no_hit", False))
        expected_total += len(expected_ids)
        expected_found += len(found)
        if expect_no_hit:
            negative_total += 1
            negative_correct += int(len(hits) == 0)
        rows.append({
            "retrieval_method": method,
            "id": case["id"],
            "category": case["category"],
            "question": case["question"],
            "expected_doc_ids": ";".join(expected_ids),
            "retrieved_doc_ids": ";".join(retrieved_ids),
            "target_docs_found": ";".join(found),
            "target_hit_any": bool(found),
            "all_target_docs_found": len(found) == len(expected_ids),
            "expect_no_hit": expect_no_hit,
            "no_hit_check_pass": (len(hits) == 0) if expect_no_hit else "",
            "top_score": hits[0].score if hits else 0.0,
            "result_count": len(hits),
            "answer_review": case.get("answer_review", "Belum dinilai"),
        })
    metrics = {
        "question_count": len(cases),
        "expected_target_doc_count": expected_total,
        "found_target_doc_count": expected_found,
        "target_document_coverage": expected_found / expected_total if expected_total else None,
        "negative_no_hit_cases": negative_total,
        "negative_no_hit_correct": negative_correct,
        "negative_no_hit_accuracy": negative_correct / negative_total if negative_total else None,
        "question_hit_rate": sum(row["target_hit_any"] for row in rows) / len(rows) if rows else None,
    }
    return rows, metrics


def main() -> None:
    cases_path = ROOT / "tests" / "test_cases_minggu_09.json"
    output_dir = ROOT / "outputs"
    output_dir.mkdir(parents=True, exist_ok=True)
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    engine = AssistantEngine(settings, use_llm=False)

    all_rows = []
    comparison = {}
    for method in ("tfidf", "hybrid"):
        rows, metrics = evaluate_method(engine, cases, method)
        all_rows.extend(rows)
        comparison[method] = metrics

    csv_path = output_dir / "retrieval_evaluation_minggu_09.csv"
    json_path = output_dir / "retrieval_evaluation_minggu_09.json"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(all_rows[0].keys()))
        writer.writeheader()
        writer.writerows(all_rows)

    summary = {
        "evaluation": "TF-IDF baseline vs BM25 + dense LSA + RRF hybrid",
        "question_count_per_method": len(cases),
        "document_count": len(engine.documents),
        "chunk_count": len(engine.chunks),
        "hybrid_dense_backend": engine.retrieval_diagnostics["hybrid_dense_backend"],
        "top_k": settings.top_k,
        "threshold": settings.retrieval_threshold,
        "methods": comparison,
        "interpretation": (
            "Metrik mengukur cakupan dokumen target dan kemampuan menolak pertanyaan negatif, "
            "bukan kebenaran jawaban generatif, kutipan, atau diagnosis lapangan. "
            "Metode terbaik harus dipilih berdasarkan hasil aktual dan review manual."
        ),
        "csv_file": str(csv_path.relative_to(ROOT)),
    }
    json_path.write_text(
        json.dumps({"summary": summary, "records": all_rows}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Hasil CSV: {csv_path}")
    print(f"Hasil JSON: {json_path}")


if __name__ == "__main__":
    main()
