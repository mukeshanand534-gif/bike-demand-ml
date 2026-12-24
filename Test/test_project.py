"""Tests for the generator, selection boundary, exported predictions and CLI."""
import csv
import json
import re
import subprocess
import sys
import unittest
from dataclasses import asdict, replace
from pathlib import Path
from statistics import fmean
from tempfile import TemporaryDirectory
from unittest.mock import patch

from Build import experiment as exp
from Build.model import features, fit
from run import compare_results


class InputTests(unittest.TestCase):
    def test_calendar_boundaries(self):
        for code in range(7):
            self.assertEqual(features(20, 0, code), (20, 0, int(code < 5)))
        self.assertEqual(features(3, 0, 4), (3, 0, 1))
        self.assertEqual(features(27, 1, 5), (27, 1, 0))

    def test_reject_invalid_weather_and_weekdays(self):
        for value in (None, "", "20", True, float("nan"), float("inf"), 2.99, 27.01):
            with self.subTest(temp=value), self.assertRaisesRegex(ValueError, "Temperature"):
                features(value, 0, 1)
        for value in (None, False, -1, 2, 0.5, "0"):
            with self.subTest(rain=value), self.assertRaisesRegex(ValueError, "Rain"):
                features(10, value, 1)
        for value in (None, True, -1, 7, 4.5, "1"):
            with self.subTest(weekday=value), self.assertRaisesRegex(ValueError, "Weekday"):
                features(10, 1, value)

    def test_cli_rejects_missing_input(self):
        result = subprocess.run(
            [sys.executable, str(exp.ROOT / "run.py"), "predict", "--temp", "20", "--rain", "0"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("--weekday", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_data_integrity_checks(self):
        header = "day,weekday,temp,rain,demand\n"
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.csv"
            for bad in ("", "1,1,12,0,51", "2,1,12,0,51", "2,2,12,0,-1",
                        "2,2,,0,30", "2,2,nan,0,30", "2,2,12,3,51"):
                path.write_text(header + "1,1,20,0,85\n" + bad, encoding="utf-8")
                with self.subTest(row=bad), self.assertRaises(ValueError):
                    exp.read_days(path, 2)


class ExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = exp.RAW / "bike_demand.csv"
        cls.days = exp.read_days(cls.raw, 150)
        cls.models = fit(cls.days[:120])

    def test_day_one_and_training_mean(self):
        self.assertEqual(self.days[0].weekday, 1)
        self.assertAlmostEqual(self.days[0].temp, 15.914774132589853)
        self.assertEqual((self.days[0].rain, self.days[0].demand), (1, 60))
        self.assertEqual(sum(d.demand for d in self.days[:120]), 9409)
        self.assertAlmostEqual(self.models[0].predict(15, 1, 4), 9409 / 120)

    def test_training_excludes_future_rows(self):
        for bad in (self.days[:119], self.days[1:121], self.days[:121]):
            with self.assertRaisesRegex(ValueError, "days 1 through 120"):
                fit(bad)

    def test_validation_ignores_unreadable_holdout(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            lines = self.raw.read_text(encoding="utf-8").splitlines()
            (root / self.raw.name).write_text(
                "\n".join(lines[:151] + ["malformed holdout"]), encoding="utf-8"
            )
            with patch.object(exp, "RAW", root):
                _, winner, _ = exp.validate(root)
            exp.check_frozen(winner, exp.load_model())

    def test_frozen_model_mismatch_blocks_test(self):
        altered = replace(exp.load_model(), rain=0)
        with TemporaryDirectory() as tmp, patch.object(exp, "load_model", return_value=altered), \
                patch.object(exp, "regenerate") as regenerate:
            with self.assertRaisesRegex(ValueError, "Test aborted"):
                exp.reproduce(Path(tmp))
            regenerate.assert_not_called()

    def test_manual_mae_example(self):
        # The first two counts are 60 and 82. A constant of 71 misses each by 11.
        rows = exp.score(self.days[:2], [exp.Model("example", 71)])
        self.assertEqual(exp.mae(rows, "example"), 11.0)

    def test_demo_uses_exact_frozen_coefficients(self):
        html = (exp.ROOT / "Final" / "demo.html").read_text(encoding="utf-8")
        data = re.search(r'<script id="model" type="application/json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(data)
        self.assertEqual(json.loads(data.group(1)), asdict(exp.load_model()))

    def test_prediction_example(self):
        model = exp.load_model()
        self.assertAlmostEqual(model.predict(20, 0, 2), 89.9163175886, places=8)
        self.assertAlmostEqual(model.predict(20, 1, 2) - model.predict(20, 0, 2), model.rain)
        self.assertAlmostEqual(model.predict(20, 0, 4) - model.predict(20, 0, 5),
                               model.weekday_lt_5)

    def test_published_predictions_and_scores(self):
        # Recompute errors from the archived per-day estimates, independently of score().
        folder = exp.ROOT / "Test"
        metrics = json.loads((folder / "results.json").read_text(encoding="utf-8"))
        for file, start, stage in [("validation.csv", 121, "validation_mae"),
                                   ("holdout.csv", 151, "test_mae")]:
            with (folder / file).open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([int(r["day"]) for r in rows], list(range(start, start + 30)))
            for model, expected in metrics[stage].items():
                errors = [abs(float(r[model]) - int(r["demand"])) for r in rows]
                self.assertAlmostEqual(fmean(errors), expected)
                for row, error in zip(rows, errors):
                    self.assertAlmostEqual(error, float(row[model + "_ae"]))

    def test_full_reproduction(self):
        before = self.raw.read_bytes()
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            results = exp.reproduce(folder)
            compare_results(results, exp.ROOT / "Test" / "results.json")
            self.assertEqual(results["selected"], "calendar")
            for file in ("validation.csv", "holdout.csv", "slices.csv"):
                with (folder / file).open(encoding="utf-8") as new, \
                        (exp.ROOT / "Test" / file).open(encoding="utf-8") as archived:
                    for actual, reference in zip(csv.reader(new), csv.reader(archived), strict=True):
                        for a, b in zip(actual, reference, strict=True):
                            if a != b:
                                self.assertAlmostEqual(float(a), float(b), delta=1e-6)
        self.assertEqual(before, self.raw.read_bytes())


if __name__ == "__main__":
    unittest.main()
