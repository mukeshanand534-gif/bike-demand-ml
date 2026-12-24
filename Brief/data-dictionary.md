# Synthetic data dictionary

The working unit is one day. The supplied generator makes 180 consecutive days with one Python `random.Random(42)` instance. It uses the following sequence for each day.

| Field | Definition and unit | Timing and use |
|---|---|---|
| day | Integer from 1 through 180 | Sets the order for splitting the sample. Excluded from the regressions. |
| weekday | Remainder of day divided by 7 | Known before prediction. Day 1 has code 1. Day 7 has code 0. No real weekday names are assumed. |
| temp | 15 + 10 × sin(day / 28) + uniform(−2, 2), with the angle in radians | First draw. Same-day temperature in synthetic units, assumed known. The formula bounds it between 3 and 27. |
| rain | 1 when the next random number is below 0.25, otherwise 0 | Second draw. Same-day rain is assumed known. |
| demand | Daily rentals, a nonnegative integer | Third draw supplies uniform noise from −8 to 8. This target is observed after the day ends. |
| weekday_lt_5 | 1 for codes 0–4 and 0 for codes 5–6 | Derived from weekday, without another random draw. Only the second regression uses this extra feature. |

The generator computes `max(0, round(40 + 2*temp - 18*rain + 10*(weekday < 5) + noise))` using Python rounding. The regressions learn their coefficients from the first 120 observations.

## First worked example

Day 1 has temperature 15.914774, rain 1 and 60 rentals. Day 2 has 82 rentals. A constant prediction of 71 gives absolute errors of 11 and 11. Mean absolute error is therefore 11 rentals per day. The test named `test_manual_mae_example` checks this calculation. The actual benchmark uses the full training mean.

## Which copy to use

`raw/` contains the unchanged brief, generator and reference data. Use `python run.py reproduce` from the project root. The command runs the generator in a temporary directory, checks all 180 rows and saves the working data in `runs/bike_demand.csv`. Running the supplied script directly would overwrite the CSV beside it.

The prediction tables add one estimate per model and an `_ae` column with its absolute error. In the slice table, `_bias` is the mean of prediction minus actual. Positive bias means overprediction. The CSV reader checks schema, day order, weekday consistency, weather values and nonnegative integer demand. Missing or malformed rows stop the run.
