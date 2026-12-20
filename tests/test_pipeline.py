import tempfile
import unittest
from pathlib import Path

from bizqa.audit import verify_audit
from bizqa.pipeline import run_pipeline
from bizqa.synthetic import generate_dataset


class PipelineTests(unittest.TestCase):
    def test_end_to_end_run_produces_complete_evidence(self) -> None:
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            generate_dataset(workspace / "demo", 100, 1200, 42)
            output = workspace / "output"
            metrics = run_pipeline(
                workspace / "demo" / "raw",
                workspace / "demo" / "ground_truth",
                output,
                root / "config" / "quality_rules.json",
                root / "sql" / "schema.sql",
            )
            self.assertEqual(metrics["source_counts"]["invoices"], 1200)
            self.assertEqual(metrics["quality_detection"]["recall"], 1.0)
            self.assertTrue(metrics["audit_chain_valid"])
            self.assertTrue((output / "corrected_training_data.csv").exists())
            self.assertTrue((output / "report.html").exists())
            valid, count, _ = verify_audit(output / "audit.jsonl")
            self.assertTrue(valid)
            self.assertGreater(count, 0)


if __name__ == "__main__":
    unittest.main()

