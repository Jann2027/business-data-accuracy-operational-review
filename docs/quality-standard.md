# Data Quality Standard

The project evaluates accuracy, completeness, consistency, validity, uniqueness and referential integrity.

Each issue must contain:

- Entity type and immutable identifier
- Stable rule identifier
- Severity
- Concrete evidence
- Recommended corrective action

Records are never silently deleted or repaired. Corrections belong in a controlled remediation step followed by a complete rerun. Quality-rule changes require version control and regression tests.

