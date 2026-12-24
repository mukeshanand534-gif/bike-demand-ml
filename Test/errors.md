# Where the model missed

## Validation first

The weather model overestimated demand on **all eight validation days with weekday codes 5–6**. The average overestimate was 9.49 rentals. It underestimated demand on average by 1.68 rentals on codes 0–4. That difference supported testing the calendar term proposed in the [plan](../Brief/plan.md).

The table reports mean absolute error (MAE) in rentals per day for days 121–150. Each comparison uses the same days. Each row groups them in one way, so counts across different groupings overlap.

| Group | Days | Training mean | Weather | Weather and weekday |
|---|---:|---:|---:|---:|
| Dry | 24 | 19.53 | 5.33 | 3.78 |
| Rainy | 6 | 40.91 | 6.07 | 3.25 |
| Weekday codes 0–4 | 22 | 19.73 | 4.02 | 3.57 |
| Weekday codes 5–6 | 8 | 35.03 | 9.49 | 3.95 |
| Fewer than 50 rentals | 7 | 39.41 | 7.01 | 3.61 |
| 50–59 rentals | 12 | 24.58 | 4.99 | 4.74 |
| 60 or more rentals | 11 | 13.04 | 5.03 | 2.55 |

The calendar term reduced the average **signed** error for codes 5–6 from +9.49 to +2.35. The absolute error for the same group was 3.95. Opposite signs can cancel in the first measure. The six rainy observations and the four or five examples of each individual weekday code give limited evidence for fine comparisons. [All slices and signed errors](slices.csv) include the seven individual codes.

Actual demand groups are useful only after the fact. On days with 50–59 rentals the selected model overestimated by 4.31 on average. On days with at least 60 rentals it underestimated by 2.55. Grouping by the observed outcome can itself produce this pattern, so it does not justify an input rule.

### A case where the mean won

On [day 148](validation.csv), actual demand was 74. The training mean predicted 78.41, a miss of 4.41. The weather model predicted 65.05 and the calendar model predicted 67.60. Adding the day group helped but still left a 6.40 rental error. This was the only validation day on which the mean beat the selected model.

## Check on days 151–180

The model was already frozen at this point. The training mean was closer on six days (162, 171, 172, 176, 178 and 179). On day 171, demand was 78. The mean missed by 0.41, while the calendar model missed by 3.49. The calendar model's largest miss was on rainy day 173, when it predicted 48.82 and the actual count was 40. These cases show why an average cannot guarantee a particular day's result. [Review the 30 daily comparisons](holdout.csv).

## Invalid inputs

The command line returned exit status 2 and no estimate for rain 2, a non-finite temperature and a missing weekday. The automated checks also cover weekday 7, fractional codes, invalid ranges, inconsistent dates and incomplete rows. A changed model prevents the test run from opening the final window. See [test cases](test_project.py) and [run record](verification.txt).
