import tempfile
import unittest
from pathlib import Path

from bizqa.quality import load_rules, run_quality_checks
from bizqa.store import create_database, load_sources
from bizqa.synthetic import generate_dataset


class QualityTests(unittest.TestCase):
    def test_seeded_defects_are_detected(self) -> None:
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            generate_dataset(workspace / "demo", 100, 1000, 42)
            connection = create_database(workspace / "review.db", root / "sql" / "schema.sql")
            try:
                load_sources(connection, workspace / "demo" / "raw", workspace / "demo" / "ground_truth")
                findings = run_quality_checks(connection, load_rules(root / "config" / "quality_rules.json"))
            finally:
                connection.close()
            rules = {item["rule_id"] for item in findings}
            self.assertTrue(
                {
                    "MISSING_CUSTOMER_REGION",
                    "DUPLICATE_INVOICE_ID",
                    "ORPHAN_CUSTOMER",
                    "NON_POSITIVE_AMOUNT",
                    "DUE_DATE_BEFORE_INVOICE_DATE",
                    "UNSUPPORTED_CURRENCY",
                    "MISSING_PRODUCT_CATEGORY",
                    "ORPHAN_PAYMENT",
                    "PAYMENT_AMOUNT_MISMATCH",
                    "AMOUNT_STATISTICAL_OUTLIER",
                }
                <= rules
            )


if __name__ == "__main__":
    unittest.main()

