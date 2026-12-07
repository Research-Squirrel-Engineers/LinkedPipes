"""Tests of py/record_run.py (run one step, record it only if it worked):  python -m unittest discover -s tests"""
import csv
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "py"))

import lp_pipes as L          # noqa: E402
import record_run as RR       # noqa: E402

SOFT = "https://doi.org/10.5281/zenodo.24950476"


class RecordRun(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "docs" / "pipes_txt").mkdir(parents=True)
        shutil.copy(ROOT / "docs" / "pipes_txt" / "alligator.txt", self.tmp / "docs" / "pipes_txt" / "alligator.txt")
        self.runs = self.tmp / "docs" / "pipes_txt" / "alligator.runs.csv"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def rows(self):
        with self.runs.open(encoding="utf8", newline="") as fh:
            return list(csv.DictReader(fh))

    def run_rr(self, step, *cmd, software=SOFT, extra=()):
        argv = ["alligator", step, *(["--software", software] if software else []), *extra, "--", *cmd]
        return RR.main(argv, root=self.tmp)

    def test_success_is_recorded(self):
        self.assertEqual(self.run_rr("alligatorca", sys.executable, "-c", "pass"), 0)
        rows = self.rows()
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["step"], rows[0]["software"]), ("alligatorca", SOFT))
        self.assertRegex(rows[0]["started"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertLessEqual(rows[0]["started"], rows[0]["ended"])

    def test_second_run_appends_without_a_second_header(self):
        self.run_rr("alligatorca", sys.executable, "-c", "pass")
        self.run_rr("alligator", sys.executable, "-c", "pass")
        self.assertEqual(self.runs.read_text(encoding="utf8").count("step,started"), 1)
        self.assertEqual([r["step"] for r in self.rows()], ["alligatorca", "alligator"])

    def test_failure_records_nothing(self):
        self.assertEqual(self.run_rr("alligator", sys.executable, "-c", "import sys; sys.exit(3)"), 3)
        self.assertFalse(self.runs.exists())

    def test_command_not_found_records_nothing(self):
        self.assertEqual(self.run_rr("amt", "no-such-program-lp"), 127)
        self.assertFalse(self.runs.exists())

    def test_dry_run_runs_nothing(self):
        self.assertEqual(self.run_rr("amt", "no-such-program-lp", extra=["--dry-run"]), 0)
        self.assertFalse(self.runs.exists())

    def test_store_and_unknown_step_are_refused(self):
        for step in ("counts", "nonsense"):
            with self.assertRaises(SystemExit):
                self.run_rr(step, sys.executable, "-c", "pass")
        with self.assertRaises(SystemExit):
            RR.main(["nopipe", "amt", "--", sys.executable, "-c", "pass"], root=self.tmp)
        self.assertFalse(self.runs.exists())

    def test_software_must_be_an_iri(self):
        with self.assertRaises(SystemExit):
            self.run_rr("amt", sys.executable, "-c", "pass", software="v0.7.0")

    def test_the_recorded_run_becomes_a_run_node(self):
        self.run_rr("alligatorca", sys.executable, "-c", "pass")
        p = L.parse("alligator", (self.tmp / "docs" / "pipes_txt" / "alligator.txt").read_text(encoding="utf8"))
        runs = [{k: (v or "").strip() for k, v in r.items()} for r in self.rows()]
        g = L.to_graph(p, L.load_registry(), runs=runs)
        self.assertEqual(len(list(g.subjects(L.RDF.type, L.LP.Run))), 1)
        self.assertEqual(p.warnings, [w for w in p.warnings if "run" not in w])


if __name__ == "__main__":
    unittest.main()
