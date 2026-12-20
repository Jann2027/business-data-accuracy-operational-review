from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any


def write_report(path: Path, metrics: dict[str, Any]) -> None:
    cards = []
    for label, value in [
        ("Customers", metrics["source_counts"]["customers"]),
        ("Invoices", metrics["source_counts"]["invoices"]),
        ("Quality issues", metrics["quality_issue_count"]),
        ("AI accuracy", metrics["ai_review"]["accuracy"]),
    ]:
        cards.append(f"<section><h2>{html.escape(label)}</h2><p>{html.escape(str(value))}</p></section>")
    detail = html.escape(json.dumps(metrics, indent=2, sort_keys=True))
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Business Data and AI Quality Report</title><style>body{{font-family:Arial,sans-serif;margin:2rem;color:#111}}main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:1rem}}section{{border:1px solid #d9d9d9;padding:1rem}}h2{{font-size:1rem;margin:0}}section p{{font-size:1.8rem;font-weight:bold;margin:.5rem 0}}pre{{white-space:pre-wrap;background:#f5f7fa;padding:1rem;border:1px solid #d9d9d9}}</style></head>
<body><h1>Business Data and AI Quality Report</h1><p>Data-quality findings, reconciliations and human review of synthetic AI classifications.</p><main>{''.join(cards)}</main><h2>Run evidence</h2><pre>{detail}</pre></body></html>"""
    path.write_text(page, encoding="utf-8")

