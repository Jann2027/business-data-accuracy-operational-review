from __future__ import annotations

import csv
import sqlite3
from pathlib import Path


TABLES = {
    "customers": ["customer_id", "segment", "region", "signup_date", "status"],
    "invoices": ["record_id", "invoice_id", "customer_id", "invoice_date", "due_date", "amount", "currency", "status", "product_category"],
    "payments": ["payment_id", "invoice_record_id", "payment_date", "amount"],
    "ai_labels": ["record_id", "predicted_label", "confidence", "explanation"],
    "reference_labels": ["record_id", "expected_label"],
}


def create_database(path: Path, schema_path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.executescript(schema_path.read_text(encoding="utf-8"))
    return connection


def load_csv(connection: sqlite3.Connection, table: str, path: Path, batch_size: int = 5000) -> int:
    fields = TABLES[table]
    placeholders = ",".join("?" for _ in fields)
    sql = f"INSERT INTO {table} ({','.join(fields)}) VALUES ({placeholders})"
    count = 0
    batch: list[tuple[str, ...]] = []
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != fields:
            raise ValueError(f"Unexpected columns for {table}: {reader.fieldnames}")
        for row in reader:
            batch.append(tuple(row[field] for field in fields))
            if len(batch) >= batch_size:
                connection.executemany(sql, batch)
                count += len(batch)
                batch.clear()
        if batch:
            connection.executemany(sql, batch)
            count += len(batch)
    connection.commit()
    return count


def load_sources(connection: sqlite3.Connection, input_dir: Path, truth_dir: Path) -> dict[str, int]:
    counts = {
        "customers": load_csv(connection, "customers", input_dir / "customers.csv"),
        "invoices": load_csv(connection, "invoices", input_dir / "invoices.csv"),
        "payments": load_csv(connection, "payments", input_dir / "payments.csv"),
        "ai_labels": load_csv(connection, "ai_labels", input_dir / "ai_labels.csv"),
        "reference_labels": load_csv(connection, "reference_labels", truth_dir / "reference_labels.csv"),
    }
    return counts

