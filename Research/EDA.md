# What the first 120 days tell us

Daily demand ranged from **39 to 105 rentals**, with a median of 80. Rainy days
averaged **14.92 fewer rentals** than dry days, even though rainy days were
slightly warmer on average. Temperature and demand rose together in this
synthetic sample (Pearson correlation **0.726**).

![Daily rentals plotted against temperature. Rainy days generally fall below dry days at similar temperatures. The dashed line marks 78.41 rentals per day.](training.svg)

| Training group | Days | Mean temperature (synthetic units) | Mean rentals per day |
|---|---:|---:|---:|
| All days | 120 | 18.39 | 78.41 |
| Dry | 82 | 17.98 | 83.13 |
| Rainy | 38 | 19.26 | 68.21 |
| Weekday codes 0–4 | 86 | 18.24 | 80.41 |
| Weekday codes 5–6 | 34 | 18.75 | 73.35 |

The weather split and the weekday split each cover the same 120 days.
Temperature spans 4.87 to 26.67 on the generator’s scale. Day 1 has code 1,
and the code repeats every seven days according to `day % 7`. The two code
groups follow the generator's rule. The brief gives no calendar dates.

The weather pattern supports trying temperature and rain first. The difference
between weekday groups suggests testing whether a single `weekday < 5` indicator
helps after accounting for weather. These averages mix different conditions,
so the validation comparison matters. This exercise assumes both weather
inputs are known before the same day's rental total is observed.

## Why keep the days in order?

![Training uses days 1–120, validation uses 121–150 and the final test uses 151–180.](split.svg)

Average demand fell from 89.17 rentals on days 31–60 to 62.47 on days 91–120
as mean temperature fell from 24.70 to 9.63. A random split could put
neighboring days on both sides and let later conditions influence training.
Using consecutive windows tests how a model fitted on earlier days handles
a later stretch of weather.

The baseline predicts **9,409 / 120 = 78.408333… rentals** every day. Compare
all candidates on days 121–150 using mean absolute error, the average absolute
gap between predicted and actual rentals per day. Keep the baseline unrounded
for scoring. Freeze the chosen model before evaluating days 151–180.

## Reproduce the profile

From the project root, run `python Research/explore.py`. The script prints the
statistics and rebuilds both figures using the Python standard library.
It parses only the first 120 records of the supplied CSV. All 120 were complete,
with consecutive day IDs, matching weekday codes, finite temperatures, binary
rain flags and nonnegative integer rental counts.
