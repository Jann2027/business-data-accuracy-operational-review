import tempfile
import unittest
from pathlib import Path

from bizqa.synthetic import generate_dataset


class SyntheticDataTests(unittest.TestCase):
    def test_generation_is_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            first = generate_dataset(Path(directory) / "first", 20, 200, 42)
            second = generate_dataset(Path(directory) / "second", 20, 200, 42)
            for key in first:
                self.assertEqual(first[key].read_bytes(), second[key].read_bytes(), key)


if __name__ == "__main__":
    unittest.main()

