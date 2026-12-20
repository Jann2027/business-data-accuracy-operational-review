import tempfile
import unittest
from pathlib import Path

from bizqa.ai_review import review_ai_labels
from bizqa.store import create_database, load_sources
from bizqa.synthetic import generate_dataset


class AIReviewTests(unittest.TestCase):
    def test_review_routes_errors_and_low_confidence_predictions(self) -> None:
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            generate_dataset(workspace / "demo", 50, 500, 42)
            connection = create_database(workspace / "review.db", root / "sql" / "schema.sql")
            try:
                load_sources(connection, workspace / "demo" / "raw", workspace / "demo" / "ground_truth")
                queue, corrected, metrics = review_ai_labels(connection, 0.8)
            finally:
                connection.close()
            self.assertEqual(len(corrected), 500)
            self.assertGreater(len(queue), 0)
            self.assertGreater(metrics["accuracy"], 0.9)
            self.assertGreater(metrics["macro_f1"], 0.85)
            self.assertGreater(metrics["decisions"]["correct"], 0)
            self.assertGreater(metrics["decisions"]["review"], 0)


if __name__ == "__main__":
    unittest.main()

