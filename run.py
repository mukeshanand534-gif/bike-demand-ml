"""Run from the project directory. Use --help to list commands."""
import argparse
import json
import math
from pathlib import Path

from Build.experiment import ROOT, TOLERANCE, load_model, reproduce, validate


def compare_results(results, reference: Path):
    expected = json.loads(reference.read_text(encoding="utf-8"))
    if results["selected"] != expected["selected"]:
        raise ValueError("The model choice changed.")
    for stage in ("validation_mae", "test_mae"):
        for name, value in expected[stage].items():
            if not math.isclose(results[stage][name], value, abs_tol=TOLERANCE, rel_tol=0):
                raise ValueError(f"Unexpected {stage} for {name}.")


def main():
    parser = argparse.ArgumentParser(description="Same-day synthetic bike rental demand")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate", help="Fit and compare on days 1-150 only")
    commands.add_parser("reproduce", help="Verify the frozen model and replay the study")
    predict = commands.add_parser("predict", help="Estimate one synthetic day")
    predict.add_argument("--temp", required=True, type=float)
    predict.add_argument("--rain", required=True, type=int)
    predict.add_argument("--weekday", required=True, type=int)
    args = parser.parse_args()
    output = ROOT / "runs"
    try:
        if args.command == "predict":
            value = load_model().predict(args.temp, args.rain, args.weekday)
            print(f"Estimated same-day rentals: {value:.2f}")
        elif args.command == "validate":
            _, best, metrics = validate(output)
            print("Validation MAE:", json.dumps(metrics, indent=2))
            print("Selected:", best.name)
        else:
            results = reproduce(output)
            compare_results(results, ROOT / "Test" / "results.json")
            print(json.dumps(results, indent=2))
            print("PASS: all 180 rows reproduced. Frozen model and MAEs verified.")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
