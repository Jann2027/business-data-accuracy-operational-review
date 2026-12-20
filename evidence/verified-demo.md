# Verified Demonstration

The repository was independently executed on 19 September 2026 with 5,000 synthetic customers, 50,000 synthetic invoices, 50,000 synthetic payments and 50,000 deterministic AI classifications.

## Verification results

- Unit and end-to-end tests: 4 passed
- Quality findings evaluated: 7,379
- Quality-rule precision: 1.0000
- Quality-rule recall: 1.0000
- AI classification accuracy: 0.9412
- AI macro F1: 0.9315
- AI decisions accepted: 43,439
- AI decisions corrected: 2,941
- Low-confidence decisions reviewed: 3,620
- Audit entries: 13,945
- Audit chain valid: yes
- Real PII used: no

The quality results are measured against deterministically planted defects. The AI results describe generated predictions against deterministic reference labels. These figures verify the pipeline and review logic; they are not production-model claims.

