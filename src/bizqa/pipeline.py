from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .ai_review import review_ai_labels, write_csv
from .audit import verify_audit, write_audit
from .quality import load_rules, run_quality_checks
from .report import write_report
from .store import create_database, load_sources


def _load_truth(path: Path) -> set[tuple[str, str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return {(row["entity_type"], row["entity_id"], row["rule_id"]) for row in csv.DictReader(handle)}


def _quality_score(predicted: set[tuple[str, str, str]], expected: set[tuple[str, str, str]]) -> dict[str, Any]:
    true_positives = len(predicted & expected)
    false_positives = len(predicted - expected)
    false_negatives = len(expected - predicted)
    precision = true_positives / len(predicted) if predicted else 0.0
    recall = true_positives / len(expected) if expected else None
    return {
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "precision": round(precision, 4),
        "recall": round(recall, 4) if recall is not None else None,
    }


def run_pipeline(input_dir: Path, truth_dir: Path, output: Path, rules_path: Path, schema_path: Path) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    database_path = output / "review.db"
    if database_path.exists():
        database_path.unlink()
    connection = create_database(database_path, schema_path)
    try:
        source_counts = load_sources(connection, input_dir, truth_dir)
        rules = load_rules(rules_path)
        findings = run_quality_checks(connection, rules)
        review_queue, corrected, ai_metrics = review_ai_labels(connection, float(rules["human_review_confidence_threshold"]))
    finally:
        connection.close()

    write_csv(
        output / "quality_issues.csv",
        findings,
        ["entity_type", "entity_id", "rule_id", "severity", "evidence", "recommended_action"],
    )
    write_csv(
        output / "ai_review_queue.csv",
        review_queue,
        ["record_id", "predicted_label", "reference_label", "confidence", "decision", "feedback", "evidence"],
    )
    write_csv(
        output / "corrected_training_data.csv",
        corrected,
        ["record_id", "final_label", "decision", "feedback"],
    )

    expected = _load_truth(truth_dir / "defects.csv")
    predicted = {(item["entity_type"], item["entity_id"], item["rule_id"]) for item in findings}
    quality_metrics = _quality_score(predicted, expected)
    issue_entities = {(item["entity_type"], item["entity_id"]) for item in findings}
    total_entities = source_counts["customers"] + source_counts["invoices"] + source_counts["payments"]
    data_quality_score = max(0.0, 1.0 - len(issue_entities) / total_entities)

    audit_actions = [
        ("source_loaded", table, {"row_count": count}) for table, count in sorted(source_counts.items())
    ]
    audit_actions.extend(
        ("quality_issue_recorded", item["entity_id"], {"rule_id": item["rule_id"], "severity": item["severity"]})
        for item in findings
    )
    audit_actions.extend(
        ("ai_review_decision", item["record_id"], {"decision": item["decision"], "reference_label": item["reference_label"]})
        for item in review_queue
    )
    write_audit(output / "audit.jsonl", audit_actions)
    audit_valid, audit_entries, audit_error = verify_audit(output / "audit.jsonl")

    metrics: dict[str, Any] = {
        "run_completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_counts": source_counts,
        "quality_issue_count": len(findings),
        "quality_detection": quality_metrics,
        "data_quality_score": round(data_quality_score, 4),
        "ai_review_queue_size": len(review_queue),
        "ai_review": ai_metrics,
        "audit_chain_valid": audit_valid,
        "audit_entries": audit_entries,
        "audit_error": audit_error,
        "contains_real_pii": False,
    }
    (output / "metrics.json").write_text(json.dumps(metrics, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest = {
        "inputs": sorted(path.name for path in input_dir.iterdir() if path.is_file()),
        "ground_truth": sorted(path.name for path in truth_dir.iterdir() if path.is_file()),
        "rules": str(rules_path),
        "schema": str(schema_path),
        "outputs": sorted(path.name for path in output.iterdir() if path.is_file()),
        "privacy_statement": "All generated customer and transaction records are synthetic.",
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(output / "report.html", metrics)
    return metrics

