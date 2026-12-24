"""Profile only the first 120 synthetic days and rebuild the two EDA figures."""

import csv
import math
from itertools import islice
from pathlib import Path
from statistics import correlation, mean, median
from typing import NamedTuple
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "Brief" / "raw" / "bike_demand.csv"
TRAIN_DAYS = 120
INK, TEAL, ORANGE = "#193048", "#00766B", "#B94416"


class Day(NamedTuple):
    day: int
    weekday: int
    temp: float
    rain: int
    demand: int


def read_training(source=SOURCE):
    rows = []
    with source.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader, []) != list(Day._fields):
            raise ValueError("Expected day,weekday,temp,rain,demand")
        for i, values in enumerate(islice(reader, TRAIN_DAYS), 1):
            day, weekday, temp, rain, demand = values
            row = Day(int(day), int(weekday), float(temp), int(rain), int(demand))
            if row.day != i or row.weekday != i % 7:
                raise ValueError(f"Expected day {i} with weekday {i % 7}")
            if not math.isfinite(row.temp) or row.rain not in (0, 1) or row.demand < 0:
                raise ValueError(f"Invalid weather or demand on day {i}")
            rows.append(row)
    if len(rows) != TRAIN_DAYS:
        raise ValueError("Incomplete training window")
    return rows


def summarize(rows):
    temp = [r.temp for r in rows]
    demand = [r.demand for r in rows]
    print(f"Demand range {min(demand)} to {max(demand)}, median {median(demand):g}")
    print(f"Temperature range {min(temp):.2f} to {max(temp):.2f}")
    print(f"Temperature and demand correlation {correlation(temp, demand):.3f}")
    print(f"Baseline {sum(demand)} / {len(rows)} = {mean(demand):.8f} rentals per day")
    groups = {
        "All training": rows,
        "Dry": [r for r in rows if not r.rain],
        "Rainy": [r for r in rows if r.rain],
        "Codes 0-4": [r for r in rows if r.weekday < 5],
        "Codes 5-6": [r for r in rows if r.weekday >= 5],
    }
    for i in range(0, TRAIN_DAYS, 30):
        groups[f"Days {i + 1}-{i + 30}"] = rows[i:i + 30]
    print(f"{'Group':<16}{'Days':>6}{'Mean temp':>12}{'Mean demand':>14}")
    for name, sample in groups.items():
        t = mean(r.temp for r in sample)
        d = mean(r.demand for r in sample)
        print(f"{name:<16}{len(sample):>6}{t:>12.2f}{d:>14.2f}")


def label(x, y, text, size=17, anchor="start", bold=False, color=INK):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
        f'font-weight="{700 if bold else 400}" fill="{color}">{escape(str(text))}</text>'
    )


def save_svg(filename, height, title, description, elements):
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="920" height="{height}" '
        f'viewBox="0 0 920 {height}" role="img" aria-labelledby="title description" '
        'font-family="Arial, sans-serif">',
        f'<title id="title">{escape(title)}</title>',
        f'<desc id="description">{escape(description)}</desc>',
        '<rect width="100%" height="100%" fill="white"/>',
        *elements,
        '</svg>',
    ]
    (HERE / filename).write_text("\n".join(svg) + "\n", encoding="utf-8", newline="\n")


def split_diagram():
    parts = []
    windows = [
        ("Training", 1, TRAIN_DAYS, TEAL),
        ("Validation", TRAIN_DAYS + 1, 150, "#365882"),
        ("Test", 151, 180, "#753E6E"),
    ]
    for name, start, end, color in windows:
        # Five pixels per day. The white stroke separates adjacent windows.
        x, width = 10 + 5 * (start - 1), 5 * (end - start + 1)
        center = x + width // 2
        parts.extend([
            f'<rect x="{x}" y="10" width="{width}" height="78" fill="{color}" '
            'stroke="white" stroke-width="3"/>',
            label(center, 42, name, 21, "middle", True, "white"),
            label(center, 68, f"Days {start}–{end}", 17, "middle", False, "white"),
        ])
    save_svg("split.svg", 98, "Chronological split of 180 synthetic days",
             "Fit on days 1–120, compare models on 121–150 and test on 151–180.", parts)


def marker(x, y, rainy):
    if rainy:
        return f'<path d="M{x:.2f},{y:.2f} m0,-8 l8,8 -8,8 -8,-8 Z" fill="{ORANGE}"/>'
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="6" fill="{TEAL}"/>'


def scatterplot(rows):
    wet = sum(r.rain for r in rows)
    baseline = mean(r.demand for r in rows)
    parts = [
        label(30, 39, "Daily bike rentals by temperature", 25, bold=True),
        label(890, 38, "Synthetic days 1–120", 17, "end"),
        marker(38, 73, False), label(55, 79, f"Dry ({len(rows) - wet} days)"),
        marker(212, 73, True), label(229, 79, f"Rainy ({wet} days)"),
        '<path d="M392,73 h50" stroke="#57677C" stroke-width="2" stroke-dasharray="7 5"/>',
        label(454, 79, f"Training mean ({baseline:.2f} rentals per day)"),
        label(30, 124, "Rentals per day", bold=True),
    ]
    # Map [3, 28] temperature units and [30, 110] rentals to an 800 x 320 plot.
    for demand in range(30, 111, 10):
        y = 466 - 4 * (demand - 30)
        parts.append(f'<path d="M80,{y} h800" stroke="#D4DEE6"/>')
        parts.append(label(65, y + 6, demand, anchor="end"))
    for temp in range(5, 26, 5):
        x = 80 + 32 * (temp - 3)
        parts.append(label(x, 493, temp, anchor="middle"))
    parts.append(label(480, 526, "Temperature (synthetic units)", 18, "middle", True))
    mean_y = 466 - 4 * (baseline - 30)
    parts.append(f'<path d="M80,{mean_y:.2f} h800" stroke="#57677C" '
                 'stroke-width="2" stroke-dasharray="7 5"/>')
    parts.append('<g fill-opacity="0.87" stroke="white" stroke-width="1.1">')
    for r in rows:
        x, y = 80 + 32 * (r.temp - 3), 466 - 4 * (r.demand - 30)
        parts.append(f'<g><title>Day {r.day}, temperature {r.temp:.2f}, '
                     f'{"rainy" if r.rain else "dry"}, {r.demand} rentals</title>'
                     f'{marker(x, y, r.rain)}</g>')
    parts.append("</g>")
    save_svg("training.svg", 552, "Bike rentals on the 120 training days",
             "Rentals increase with temperature. Rainy days generally have fewer "
             "rentals than dry days at similar temperatures.", parts)


if __name__ == "__main__":
    training = read_training()
    summarize(training)
    split_diagram()
    scatterplot(training)
