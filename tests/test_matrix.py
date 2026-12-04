import csv
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build_matrix  # noqa: E402


class MatrixTests(unittest.TestCase):
    def test_matrix_is_consistent(self):
        rows = build_matrix.load_matrix()
        self.assertEqual(build_matrix.validate(rows), [])

    def test_all_domains_present(self):
        domains = {r["domain"] for r in build_matrix.load_matrix()}
        self.assertEqual(domains, {"Доступы", "Изменения", "Эксплуатация", "Расчеты (ITAC)"})

    def test_broken_evidence_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            shutil.copytree(ROOT / "evidence", tmp / "evidence")
            target = tmp / "evidence" / "E02_access_requests.csv"
            with open(target, encoding="utf-8") as f:
                data = list(csv.reader(f))
            data[1][-1] = "yes"
            with open(target, "w", encoding="utf-8", newline="") as f:
                csv.writer(f).writerows(data)
            problems = build_matrix.validate(build_matrix.load_matrix(), root=tmp)
            self.assertTrue(any(p.startswith("R02") for p in problems))


if __name__ == "__main__":
    unittest.main()
