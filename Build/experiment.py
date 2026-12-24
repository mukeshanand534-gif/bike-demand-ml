"""Train chronologically and compare a frozen model against the training mean."""
import csv
import json
import math
import shutil
import subprocess
import sys
from dataclasses import asdict
from itertools import islice
from pathlib import Path
from statistics import fmean
from tempfile import TemporaryDirectory

from .model import Day, Model, features, fit

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Brief" / "raw"
FROZEN = ROOT / "Final" / "model.json"
TOLERANCE = 1e-6


def read_days(path: Path, count: int) -> list[Day]:
    """Stop after the requested prefix. Check for extra rows on a full run."""
    rows = []
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader, None) != ["day", "weekday", "temp", "rain", "demand"]:
            raise ValueError("Unexpected CSV header.")
        for expected, fields in enumerate(islice(reader, count), start=1):
            try:
                day, weekday, temp, rain, demand = fields
                row = Day(int(day), int(weekday), float(temp), int(rain), int(demand))
                features(row.temp, row.rain, row.weekday)
                if row.day != expected or row.weekday != expected % 7 or row.demand < 0:
                    raise ValueError("Check day order, weekday and nonnegative demand.")
            except ValueError as exc:
                raise ValueError(f"Invalid data at day {expected}. {exc}") from exc
            rows.append(row)
        if len(rows) != count or (count == 180 and next(reader, None) is not None):
            raise ValueError(f"Expected {count} days.")
    return rows


def regenerate(destination: Path) -> None:
    """Run an isolated copy because the original writes beside its own file."""
    with TemporaryDirectory() as tmp:
        script = Path(tmp) / "generate_data.py"
        shutil.copyfile(RAW / script.name, script)
        subprocess.run([sys.executable, str(script)], check=True, capture_output=True)
        generated = script.with_name("bike_demand.csv")
        for a, b in zip(read_days(RAW / generated.name, 180), read_days(generated, 180)):
            if (a.day, a.weekday, a.rain, a.demand) != (b.day, b.weekday, b.rain, b.demand):
                raise ValueError(f"Generator mismatch on day {a.day}.")
            if abs(a.temp - b.temp) > 1e-12:
                raise ValueError(f"Temperature mismatch on day {a.day}.")
        shutil.copyfile(generated, destination)


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def score(days, models):
    predictions = []
    for row in days:
        record = asdict(row)
        for model in models:
            estimate = model.predict(row.temp, row.rain, row.weekday)
            record[model.name] = estimate
            record[model.name + "_ae"] = abs(estimate - row.demand)
        predictions.append(record)
    return predictions


def mae(predictions, model_name):
    return fmean(row[model_name + "_ae"] for row in predictions)


def slices(predictions):
    """Demand groups are retrospective diagnostics, never features."""
    groups = {}
    for row in predictions:
        keys = [
            "rain=" + str(row["rain"]),
            "weekday=" + str(row["weekday"]),
            "weekday 0-4" if row["weekday"] < 5 else "weekday 5-6",
            "demand <50" if row["demand"] < 50 else
            "demand 50-59" if row["demand"] < 60 else "demand >=60",
        ]
        for key in keys:
            groups.setdefault(key, []).append(row)
    for key, rows in sorted(groups.items()):
        result = {"slice": key, "count": len(rows)}
        for name in ("baseline", "weather", "calendar"):
            result[name + "_mae"] = mae(rows, name)
            result[name + "_bias"] = fmean(r[name] - r["demand"] for r in rows)
        yield result


def validate(output: Path):
    output.mkdir(exist_ok=True, parents=True)
    development = read_days(RAW / "bike_demand.csv", 150)
    models = fit(development[:120])
    predictions = score(development[120:], models)
    metrics = {m.name: mae(predictions, m.name) for m in models}
    # min keeps the first (simpler) model on a tie.
    winner = min(models, key=lambda m: metrics[m.name])
    write_csv(output / "validation.csv", predictions)
    write_csv(output / "slices.csv", list(slices(predictions)))
    write_json(output / "model.json", asdict(winner))
    return models[0], winner, metrics


def check_frozen(candidate: Model, frozen: Model) -> None:
    if candidate.name != frozen.name or any(
        not math.isclose(value, getattr(frozen, key), abs_tol=1e-10, rel_tol=0)
        for key, value in asdict(candidate).items() if key != "name"
    ):
        raise ValueError("The fitted model differs from the frozen model. Test aborted.")


def load_model() -> Model:
    return Model(**json.loads(FROZEN.read_text(encoding="utf-8")))


def reproduce(output: Path):
    baseline, candidate, validation = validate(output)
    frozen = load_model()
    check_frozen(candidate, frozen)
    # Only now do we regenerate all rows and open the held-out outcomes.
    path = output / "bike_demand.csv"
    regenerate(path)
    holdout = score(read_days(path, 180)[150:], [baseline, frozen])
    test = {m.name: mae(holdout, m.name) for m in (baseline, frozen)}
    write_csv(output / "holdout.csv", holdout)
    results = {"selected": frozen.name, "validation_mae": validation, "test_mae": test}
    write_json(output / "results.json", results)
    return results
