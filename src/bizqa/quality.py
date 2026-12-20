from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any


def load_rules(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("Quality rules must be a JSON object")
    return value


def run_quality_checks(connection: sqlite3.Connection, rules: dict[str, Any]) -> list[dict[str, Any]]:
    severity = rules["severity"]
    findings: list[dict[str, Any]] = []

    def add_rows(rule_id: str, entity_type: str, query: str, parameters: tuple[Any, ...] = ()) -> None:
        for row in connection.execute(query, parameters):
            findings.append(
                {
                    "entity_type": entity_type,
                    "entity_id": str(row["entity_id"]),
                    "rule_id": rule_id,
                    "severity": severity[rule_id],
                    "evidence": str(row["evidence"]),
                    "recommended_action": str(row["recommended_action"]),
                }
            )

    add_rows(
        "MISSING_CUSTOMER_REGION",
        "customer",
        "SELECT customer_id AS entity_id, 'region is empty' AS evidence, 'Confirm and populate the customer region' AS recommended_action FROM customers WHERE region IS NULL OR TRIM(region) = ''",
    )
    add_rows(
        "DUPLICATE_INVOICE_ID",
        "invoice",
        "SELECT i.record_id AS entity_id, i.invoice_id AS evidence, 'Resolve the duplicate business identifier' AS recommended_action FROM invoices i JOIN (SELECT invoice_id FROM invoices GROUP BY invoice_id HAVING COUNT(*) > 1) d ON i.invoice_id = d.invoice_id",
    )
    add_rows(
        "ORPHAN_CUSTOMER",
        "invoice",
        "SELECT i.record_id AS entity_id, i.customer_id AS evidence, 'Resolve or quarantine the unknown customer reference' AS recommended_action FROM invoices i LEFT JOIN customers c ON i.customer_id = c.customer_id WHERE c.customer_id IS NULL",
    )
    add_rows(
        "NON_POSITIVE_AMOUNT",
        "invoice",
        "SELECT record_id AS entity_id, amount AS evidence, 'Correct the source amount and rerun validation' AS recommended_action FROM invoices WHERE amount <= 0",
    )
    add_rows(
        "DUE_DATE_BEFORE_INVOICE_DATE",
        "invoice",
        "SELECT record_id AS entity_id, invoice_date || ' > ' || due_date AS evidence, 'Correct the invoice or due date' AS recommended_action FROM invoices WHERE due_date < invoice_date",
    )
    currency_placeholders = ",".join("?" for _ in rules["allowed_currencies"])
    add_rows(
        "UNSUPPORTED_CURRENCY",
        "invoice",
        f"SELECT record_id AS entity_id, currency AS evidence, 'Map to an approved currency or quarantine' AS recommended_action FROM invoices WHERE currency NOT IN ({currency_placeholders})",
        tuple(rules["allowed_currencies"]),
    )
    add_rows(
        "MISSING_PRODUCT_CATEGORY",
        "invoice",
        "SELECT record_id AS entity_id, 'product_category is empty' AS evidence, 'Assign a valid product category' AS recommended_action FROM invoices WHERE product_category IS NULL OR TRIM(product_category) = ''",
    )
    add_rows(
        "ORPHAN_PAYMENT",
        "payment",
        "SELECT p.payment_id AS entity_id, p.invoice_record_id AS evidence, 'Resolve or quarantine the orphan payment' AS recommended_action FROM payments p LEFT JOIN invoices i ON p.invoice_record_id = i.record_id WHERE i.record_id IS NULL",
    )
    add_rows(
        "PAYMENT_AMOUNT_MISMATCH",
        "invoice",
        "SELECT i.record_id AS entity_id, printf('invoice=%.2f; payments=%.2f', i.amount, COALESCE(SUM(p.amount), 0)) AS evidence, 'Reconcile invoice and payment values' AS recommended_action FROM invoices i LEFT JOIN payments p ON i.record_id = p.invoice_record_id GROUP BY i.record_id, i.amount HAVING ABS(i.amount - COALESCE(SUM(p.amount), 0)) > 0.01",
    )
    add_rows(
        "AMOUNT_STATISTICAL_OUTLIER",
        "invoice",
        "SELECT record_id AS entity_id, amount AS evidence, 'Review the extreme amount against source evidence' AS recommended_action FROM invoices WHERE amount > ?",
        (float(rules["amount_outlier_threshold"]),),
    )
    unique = {(item["entity_type"], item["entity_id"], item["rule_id"]): item for item in findings}
    return sorted(unique.values(), key=lambda item: (item["rule_id"], item["entity_id"]))

