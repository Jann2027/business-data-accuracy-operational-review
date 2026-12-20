from __future__ import annotations

import csv
import random
from contextlib import ExitStack
from datetime import date, timedelta
from pathlib import Path
from typing import Any


CUSTOMER_FIELDS = ["customer_id", "segment", "region", "signup_date", "status"]
INVOICE_FIELDS = ["record_id", "invoice_id", "customer_id", "invoice_date", "due_date", "amount", "currency", "status", "product_category"]
PAYMENT_FIELDS = ["payment_id", "invoice_record_id", "payment_date", "amount"]
AI_FIELDS = ["record_id", "predicted_label", "confidence", "explanation"]
REFERENCE_FIELDS = ["record_id", "expected_label"]
DEFECT_FIELDS = ["entity_type", "entity_id", "rule_id"]


def _writer(stack: ExitStack, path: Path, fields: list[str]) -> csv.DictWriter:
    handle = stack.enter_context(path.open("w", encoding="utf-8", newline=""))
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    return writer


def _reference_label(status: str, amount: float, category: str) -> str:
    if status == "overdue" and amount >= 1000:
        return "high_risk"
    if amount >= 750 or category == "consulting":
        return "review"
    return "normal"


def _flip_label(label: str) -> str:
    return {"normal": "review", "review": "high_risk", "high_risk": "normal"}[label]


def generate_dataset(output: Path, customers: int, invoices: int, seed: int) -> dict[str, Path]:
    if customers < 10 or invoices < 100:
        raise ValueError("Use at least 10 customers and 100 invoices")
    raw = output / "raw"
    truth = output / "ground_truth"
    raw.mkdir(parents=True, exist_ok=True)
    truth.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    regions = ["London", "South East", "North West", "Scotland", "Wales"]
    segments = ["consumer", "small_business", "enterprise"]
    categories = ["software", "hardware", "support", "consulting"]
    currencies = ["GBP", "EUR", "USD"]
    statuses = ["paid", "open", "overdue"]

    paths = {
        "customers": raw / "customers.csv",
        "invoices": raw / "invoices.csv",
        "payments": raw / "payments.csv",
        "ai_labels": raw / "ai_labels.csv",
        "reference_labels": truth / "reference_labels.csv",
        "defects": truth / "defects.csv",
    }
    with ExitStack() as stack:
        customer_writer = _writer(stack, paths["customers"], CUSTOMER_FIELDS)
        invoice_writer = _writer(stack, paths["invoices"], INVOICE_FIELDS)
        payment_writer = _writer(stack, paths["payments"], PAYMENT_FIELDS)
        ai_writer = _writer(stack, paths["ai_labels"], AI_FIELDS)
        reference_writer = _writer(stack, paths["reference_labels"], REFERENCE_FIELDS)
        defect_writer = _writer(stack, paths["defects"], DEFECT_FIELDS)

        for index in range(customers):
            customer_id = f"CUST-{index:07d}"
            region = rng.choice(regions)
            if index and index % 37 == 0:
                region = ""
                defect_writer.writerow({"entity_type": "customer", "entity_id": customer_id, "rule_id": "MISSING_CUSTOMER_REGION"})
            customer_writer.writerow(
                {
                    "customer_id": customer_id,
                    "segment": rng.choice(segments),
                    "region": region,
                    "signup_date": (date(2022, 1, 1) + timedelta(days=index % 1200)).isoformat(),
                    "status": "inactive" if index and index % 41 == 0 else "active",
                }
            )

        for index in range(invoices):
            record_id = f"ROW-{index:09d}"
            invoice_id = f"INV-{index:09d}"
            customer_id = f"CUST-{rng.randrange(customers):07d}"
            invoice_date = date(2026, 1, 1) + timedelta(days=index % 240)
            due_date = invoice_date + timedelta(days=30)
            amount = round(rng.uniform(25.0, 2500.0), 2)
            currency = rng.choice(currencies)
            status = rng.choice(statuses)
            category = rng.choice(categories)
            defects: list[str] = []

            if index and index % 97 == 0:
                customer_id = f"CUST-MISSING-{index:07d}"
                defects.append("ORPHAN_CUSTOMER")
            if index and index % 101 == 0:
                amount = float(50000 + index)
                defects.append("AMOUNT_STATISTICAL_OUTLIER")
            elif index and index % 89 == 0:
                amount = -round(rng.uniform(10.0, 500.0), 2)
                defects.append("NON_POSITIVE_AMOUNT")
            if index and index % 83 == 0:
                due_date = invoice_date - timedelta(days=1)
                defects.append("DUE_DATE_BEFORE_INVOICE_DATE")
            if index and index % 79 == 0:
                currency = "XYZ"
                defects.append("UNSUPPORTED_CURRENCY")
            if index and index % 71 == 0:
                category = ""
                defects.append("MISSING_PRODUCT_CATEGORY")
            if index and index % 73 == 0:
                invoice_id = f"INV-{index - 1:09d}"
                defects.append("DUPLICATE_INVOICE_ID")
                defect_writer.writerow({"entity_type": "invoice", "entity_id": f"ROW-{index - 1:09d}", "rule_id": "DUPLICATE_INVOICE_ID"})

            invoice_writer.writerow(
                {
                    "record_id": record_id,
                    "invoice_id": invoice_id,
                    "customer_id": customer_id,
                    "invoice_date": invoice_date.isoformat(),
                    "due_date": due_date.isoformat(),
                    "amount": amount,
                    "currency": currency,
                    "status": status,
                    "product_category": category,
                }
            )
            for rule_id in sorted(set(defects)):
                defect_writer.writerow({"entity_type": "invoice", "entity_id": record_id, "rule_id": rule_id})

            payment_id = f"PAY-{index:09d}"
            payment_record_id = record_id
            payment_amount = amount
            if index and index % 61 == 0:
                payment_record_id = f"ROW-MISSING-{index:09d}"
                defect_writer.writerow({"entity_type": "payment", "entity_id": payment_id, "rule_id": "ORPHAN_PAYMENT"})
                defect_writer.writerow({"entity_type": "invoice", "entity_id": record_id, "rule_id": "PAYMENT_AMOUNT_MISMATCH"})
            elif index and index % 67 == 0:
                payment_amount = round(amount * 0.5, 2)
                defect_writer.writerow({"entity_type": "invoice", "entity_id": record_id, "rule_id": "PAYMENT_AMOUNT_MISMATCH"})
            payment_writer.writerow(
                {
                    "payment_id": payment_id,
                    "invoice_record_id": payment_record_id,
                    "payment_date": (invoice_date + timedelta(days=10)).isoformat(),
                    "amount": payment_amount,
                }
            )

            expected_label = _reference_label(status, amount, category)
            predicted_label = _flip_label(expected_label) if index and index % 17 == 0 else expected_label
            confidence = 0.62 if index and index % 13 == 0 else round(rng.uniform(0.82, 0.99), 3)
            ai_writer.writerow(
                {
                    "record_id": record_id,
                    "predicted_label": predicted_label,
                    "confidence": confidence,
                    "explanation": f"status={status}; amount_band={'high' if amount >= 1000 else 'standard'}; category={category or 'missing'}",
                }
            )
            reference_writer.writerow({"record_id": record_id, "expected_label": expected_label})
    return paths
