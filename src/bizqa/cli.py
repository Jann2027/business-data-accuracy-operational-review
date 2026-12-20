from __future__ import annotations

import argparse
import json
from pathlib import Path

from .audit import verify_audit
from .pipeline import run_pipeline
from .synthetic import generate_dataset


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bizqa", description="Business data quality and AI review platform")
    subparsers = parser.add_subparsers(dest="command", required=True)
    generate = subparsers.add_parser("generate", help="Generate deterministic synthetic business data")
    generate.add_argument("--output", type=Path, required=True)
    generate.add_argument("--customers", type=int, default=1000)
    generate.add_argument("--invoices", type=int, default=25000)
    generate.add_argument("--seed", type=int, default=42)

    run = subparsers.add_parser("run", help="Load, validate, reconcile and review AI classifications")
    run.add_argument("--input", type=Path, required=True)
    run.add_argument("--ground-truth", type=Path, required=True)
    run.add_argument("--output", type=Path, required=True)
    run.add_argument("--rules", type=Path, required=True)
    run.add_argument("--schema", type=Path, required=True)

    verify = subparsers.add_parser("verify-audit", help="Verify the append-only audit hash chain")
    verify.add_argument("--audit", type=Path, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "generate":
        paths = generate_dataset(args.output, args.customers, args.invoices, args.seed)
        print(json.dumps({key: str(value) for key, value in paths.items()}, indent=2, sort_keys=True))
        return 0
    if args.command == "run":
        metrics = run_pipeline(args.input, args.ground_truth, args.output, args.rules, args.schema)
        print(json.dumps(metrics, indent=2, sort_keys=True))
        return 0
    valid, count, error = verify_audit(args.audit)
    print(json.dumps({"valid": valid, "entries": count, "error": error}, indent=2, sort_keys=True))
    return 0 if valid else 1

