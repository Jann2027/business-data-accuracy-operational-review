# Business Data & AI Quality Review

**SQL-based business-data validation, reconciliation and human-in-the-loop AI label assurance.**

[![CI](https://github.com/gbadedata/business-data-ai-quality-review/actions/workflows/ci.yml/badge.svg)](https://github.com/gbadedata/business-data-ai-quality-review/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Data](https://img.shields.io/badge/Data-Synthetic%20only-6f42c1)

Business Data & AI Quality Review is a reproducible Python and SQLite workflow for validating customer, invoice and payment data before it is used for reporting or AI training. It combines SQL quality controls, financial reconciliation, anomaly detection, model-label evaluation and risk-based human review in one auditable pipeline.

The repository uses deterministic synthetic data. Its results demonstrate pipeline and evaluation mechanics; they are not claims about a deployed model or live customer records.

## The problem

High-volume data review is not a single accuracy check. Reliable decisions require evidence across completeness, validity, uniqueness, consistency, referential integrity and model behaviour. Failed records must remain traceable, corrections must be separated from source predictions, and low-confidence outcomes must reach a reviewer instead of being silently accepted.

This project implements that control loop end to end.

## Architecture

```mermaid
flowchart TD
    A["Synthetic CRM and billing files"] --> B["Batched SQLite staging"]
    B --> C["SQL quality controls"]
    B --> D["Invoice-payment reconciliation"]
    B --> E["AI label evaluation"]
    C --> F["Issue register"]
    D --> F
    E --> G["Risk-based review queue"]
    G --> H["Corrected training labels"]
    F --> I["Metrics, report and audit"]
    G --> I
```

The generator writes source files incrementally. The loader validates exact column contracts and inserts rows in bounded batches of 5,000. SQLite keeps the demonstration portable while preserving explicit schemas, indexes, joins and reconciliation logic.

## Core capabilities

| Capability | Implementation | Evidence |
| --- | --- | --- |
| Data ingestion | Strict CSV contracts and batched relational loading | Source row counts and SQLite database |
| Data quality | Ten SQL-backed checks across six quality dimensions | Evidence-linked issue register |
| Reconciliation | Invoice value compared with aggregated payments to a 0.01-unit tolerance | Mismatch finding and corrective action |
| Anomaly detection | Configurable high-value transaction threshold | Routed outlier findings |
| AI evaluation | Accuracy, macro F1, per-label metrics and override rate | Machine-readable metrics and HTML report |
| Human review | Incorrect or low-confidence predictions are escalated | Review queue with evidence and feedback |
| Correction | Reference-supported final labels remain separate from predictions | Corrected training-data export |
| Auditability | SHA-256 hash chain covers loads, findings and review decisions | Verifiable audit history |

## Verified benchmark

The committed implementation was executed on 19 September 2026 using a deterministic benchmark of 5,000 customers and 50,000 linked invoices, payments and AI predictions.

| Measure | Verified result |
| --- | ---: |
| Customers | 5,000 |
| Invoices / payments / AI predictions | 50,000 each |
| Quality findings evaluated | 7,379 |
| Quality-rule precision / recall | 1.0000 / 1.0000 |
| AI classification accuracy | 0.9412 |
| AI macro F1 | 0.9315 |
| Predictions accepted | 43,439 |
| Predictions corrected | 2,941 |
| Low-confidence predictions reviewed | 3,620 |
| Total records in AI review queue | 6,561 |
| Verified audit entries | 13,945 |
| Audit-chain status | Valid |

Quality findings are measured against defects planted by the deterministic generator. AI results compare generated predictions with deterministic reference labels. These figures verify the implemented control logic; they do not estimate performance on uncontrolled production data. See [`evidence/verified-demo.md`](evidence/verified-demo.md).

## Quality-control framework

The default policy evaluates:

| Quality dimension | Included checks |
| --- | --- |
| Completeness | Missing customer region; missing product category |
| Uniqueness | Duplicate invoice identifier |
| Validity | Non-positive amount; unsupported currency; invalid date ordering |
| Referential integrity | Orphan customer; orphan payment |
| Consistency | Invoice-to-payment amount mismatch |
| Plausibility | Amount above the configured outlier threshold |

Each finding includes the affected entity, immutable identifier, rule ID, severity, concrete evidence and recommended corrective action. Rules and thresholds are stored in [`config/quality_rules.json`](config/quality_rules.json).

## AI review policy

Source predictions and reference labels are stored separately. Each prediction receives one of three decisions:

| Decision | Condition | Action |
| --- | --- | --- |
| `accept` | Label matches reference and confidence is at least 0.80 | Retain prediction |
| `review` | Label matches reference but confidence is below 0.80 | Send to a human reviewer |
| `correct` | Label does not match reference | Replace with reference-supported label and record feedback |

The threshold is configurable. The report includes overall accuracy, macro F1, per-label precision/recall/F1, high-confidence accuracy and override rate.

## Quick start

### Requirements

- Python 3.11 or 3.12
- SQLite 3 through Python's standard library
- Linux, macOS or Windows with WSL
- No cloud service or external database

### Install and test

```bash
git clone https://github.com/gbadedata/business-data-ai-quality-review.git
cd business-data-ai-quality-review

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e .

python -m unittest discover -s tests -v
```

### Run the reproducible demonstration

```bash
python -m bizqa generate \
  --output data/demo \
  --customers 1000 \
  --invoices 25000 \
  --seed 42

python -m bizqa run \
  --input data/demo/raw \
  --ground-truth data/demo/ground_truth \
  --output data/output \
  --rules config/quality_rules.json \
  --schema sql/schema.sql

python -m bizqa verify-audit \
  --audit data/output/audit.jsonl
```

Equivalent shortcuts:

```bash
make test
make demo
```

Increase `--invoices` to exercise a larger batch. Generated files remain outside version control.

## Output contract

| File | Purpose |
| --- | --- |
| `review.db` | Reproducible SQLite staging and review database |
| `quality_issues.csv` | Failed rules with evidence, severity and corrective action |
| `ai_review_queue.csv` | Incorrect or low-confidence predictions requiring intervention |
| `corrected_training_data.csv` | Reference-supported final labels and review decisions |
| `metrics.json` | Quality-detection and AI-evaluation metrics |
| `audit.jsonl` | SHA-256 hash-chained operational events |
| `manifest.json` | Inputs, reference data, schema, rules and outputs |
| `report.html` | Portable stakeholder summary |

Example quality finding:

```csv
entity_type,entity_id,rule_id,severity,evidence,recommended_action
invoice,ROW-000000067,PAYMENT_AMOUNT_MISMATCH,high,invoice=2050.48; payments=1025.24,Reconcile invoice and payment values
```

## Testing and continuous integration

The automated suite covers:

- Deterministic source and defect generation
- SQL detection of seeded data-quality failures
- Confidence and error-based AI review routing
- End-to-end output, metrics and audit verification

GitHub Actions runs compilation, tests and an end-to-end command-line smoke test on Python 3.11 and 3.12 for every push and pull request.

## Repository structure

```text
.
├── .github/workflows/ci.yml       # Python 3.11/3.12 CI and smoke test
├── config/quality_rules.json      # Thresholds, allow-lists and severities
├── docs/                          # Architecture, contracts and review policy
├── evidence/verified-demo.md      # Reproducible benchmark boundary
├── sql/schema.sql                 # Relational schema and indexes
├── src/bizqa/                     # Ingestion, checks, evaluation and reporting
├── tests/                         # Unit and end-to-end tests
├── Dockerfile
├── Makefile
└── pyproject.toml
```

## Design decisions

- **SQLite instead of a managed warehouse:** keeps the repository reproducible and free to run while retaining real SQL schemas, joins and indexes.
- **Generated reference data kept separate:** prevents predictions from silently becoming their own ground truth.
- **Rule configuration separated from code:** thresholds and severities can be reviewed without rewriting pipeline logic.
- **No silent repairs:** the pipeline preserves evidence and emits recommended actions instead of hiding defects.
- **Deterministic seed:** defects and evaluation results can be independently reproduced.
- **Bounded loading:** source files are generated incrementally and loaded in fixed-size batches.

## Security and production boundary

All included data is synthetic and contains no real PII. Generated data, databases and reports are excluded from Git. See [`SECURITY.md`](SECURITY.md) and [`docs/quality-standard.md`](docs/quality-standard.md).

This is a local reference implementation, not a deployed service. Production hardening would require managed storage, encryption, identity-based access, secrets management, orchestration, observability, lineage, retention controls, schema migration, concurrency handling, recovery testing and organisation-specific privacy review. SQLite is appropriate for this reproducible demonstration but not for distributed concurrent workloads. The audit chain also requires an externally anchored final hash or expected entry count to detect tail truncation.

## Documentation

- [Architecture](docs/architecture.md)
- [Data contract](docs/data-contract.md)
- [Quality standard](docs/quality-standard.md)
- [AI review protocol](docs/ai-review-protocol.md)
- [Verified demonstration](evidence/verified-demo.md)

## License

Released under the [MIT License](LICENSE).
