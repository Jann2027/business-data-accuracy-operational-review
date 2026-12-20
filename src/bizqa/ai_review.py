from __future__ import annotations

import csv
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


LABELS = ["normal", "review", "high_risk"]


def review_ai_labels(connection: sqlite3.Connection, threshold: float) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    rows = connection.execute(
        "SELECT a.record_id, a.predicted_label, a.confidence, a.explanation, r.expected_label FROM ai_labels a JOIN reference_labels r ON a.record_id = r.record_id ORDER BY a.record_id"
    ).fetchall()
    review_queue: list[dict[str, Any]] = []
    corrected: list[dict[str, Any]] = []
    confusion: dict[str, Counter[str]] = defaultdict(Counter)
    correct = 0
    high_confidence_correct = 0
    high_confidence_total = 0
    decision_counts: Counter[str] = Counter()

    for row in rows:
        predicted = str(row["predicted_label"])
        expected = str(row["expected_label"])
        confidence = float(row["confidence"])
        is_correct = predicted == expected
        correct += int(is_correct)
        confusion[expected][predicted] += 1
        if confidence >= threshold:
            high_confidence_total += 1
            high_confidence_correct += int(is_correct)
        if not is_correct:
            decision = "correct"
            feedback = f"Predicted {predicted}; reference review supports {expected}. Correct the label and inspect the error category."
        elif confidence < threshold:
            decision = "review"
            feedback = "Prediction agrees with the reference label but confidence is below the review threshold."
        else:
            decision = "accept"
            feedback = "Prediction agrees with the reference label and exceeds the confidence threshold."
        decision_counts[decision] += 1
        result = {
            "record_id": str(row["record_id"]),
            "predicted_label": predicted,
            "reference_label": expected,
            "confidence": confidence,
            "decision": decision,
            "feedback": feedback,
            "evidence": str(row["explanation"]),
        }
        corrected.append({"record_id": str(row["record_id"]), "final_label": expected, "decision": decision, "feedback": feedback})
        if decision != "accept":
            review_queue.append(result)

    per_label: dict[str, dict[str, float]] = {}
    f1_values: list[float] = []
    for label in LABELS:
        true_positive = confusion[label][label]
        false_positive = sum(confusion[actual][label] for actual in LABELS if actual != label)
        false_negative = sum(confusion[label][predicted] for predicted in LABELS if predicted != label)
        precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
        recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        f1_values.append(f1)
        per_label[label] = {"precision": round(precision, 4), "recall": round(recall, 4), "f1": round(f1, 4)}
    total = len(rows)
    metrics = {
        "records_evaluated": total,
        "accuracy": round(correct / total, 4) if total else 0.0,
        "macro_f1": round(sum(f1_values) / len(f1_values), 4),
        "high_confidence_accuracy": round(high_confidence_correct / high_confidence_total, 4) if high_confidence_total else None,
        "review_threshold": threshold,
        "decisions": dict(sorted(decision_counts.items())),
        "override_rate": round(decision_counts["correct"] / total, 4) if total else 0.0,
        "per_label": per_label,
    }
    return review_queue, corrected, metrics


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)

