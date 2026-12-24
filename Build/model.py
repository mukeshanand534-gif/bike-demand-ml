"""A small linear model with readable, portable parameters."""
from dataclasses import dataclass
from math import isfinite
from statistics import fmean


@dataclass(frozen=True)
class Day:
    day: int
    weekday: int
    temp: float
    rain: int
    demand: int


def features(temp: float, rain: int, weekday: int) -> tuple[float, int, int]:
    """Accept only valid values in the domain of the synthetic generator."""
    if type(temp) not in (int, float) or not 3 <= temp <= 27 or not isfinite(temp):
        raise ValueError("Temperature must be a finite number from 3 to 27.")
    if type(rain) is not int or rain not in (0, 1):
        raise ValueError("Rain must be 0 (dry) or 1 (rainy).")
    if type(weekday) is not int or not 0 <= weekday <= 6:
        raise ValueError("Weekday must be an integer from 0 to 6.")
    return temp, rain, int(weekday < 5)


@dataclass(frozen=True)
class Model:
    name: str
    intercept: float
    temp: float = 0.0
    rain: float = 0.0
    weekday_lt_5: float = 0.0

    def predict(self, temp: float, rain: int, weekday: int) -> float:
        t, r, flag = features(temp, rain, weekday)
        return self.intercept + self.temp * t + self.rain * r + self.weekday_lt_5 * flag


def fit(training: list[Day]) -> list[Model]:
    """Fit the baseline and two regressions using only the designated rows."""
    from sklearn.linear_model import LinearRegression

    if [row.day for row in training] != list(range(1, 121)):
        raise ValueError("Fitting requires exactly days 1 through 120.")
    x = [features(r.temp, r.rain, r.weekday) for r in training]
    y = [r.demand for r in training]
    models = [Model("baseline", fmean(y))]
    for name, width in [("weather", 2), ("calendar", 3)]:
        fitted = LinearRegression().fit([row[:width] for row in x], y)
        models.append(Model(name, float(fitted.intercept_), *map(float, fitted.coef_)))
    return models
