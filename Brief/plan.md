# How many rentals should a bike service expect today?

A dispatcher could use an estimate of total rentals to judge whether a day may be busy. This study estimates a daily count for a fictional service. A bicycle can be rented more than once, so the estimate alone cannot set fleet size.

## What is known at the time of prediction?

Assume today's temperature and rain indicator are known before the rental total is available. The calendar index is known in advance. This timing makes the estimate a same-day exercise. A forecast issued the previous evening would need weather forecasts available at that point.

## Three questions to answer

1. Can a weather model beat the average of the first 120 daily rental counts on the next 30 days?
2. Do predictions miss in opposite directions for weekday codes 0–4 and 5–6?
3. Does adding a single calendar indicator reduce validation error enough to keep it?

## Plan before opening the test window

- Fit a mean baseline and an ordinary least squares regression on temperature and rain. Both use days 1–120.
- The generator gives codes 0–4 an extra 10 rentals before noise. A weather-only model may overestimate demand on codes 5–6. Try adding just the indicator for codes 0–4 and estimate its coefficient from training data.
- Use days 121–150 to choose the lowest mean absolute error (MAE). A tie favors the simpler model. Keep fractional predictions when scoring. Freeze coefficients without refitting.
- Use days 151–180 once to compare the frozen choice with the same baseline. Subsequent runs check reproducibility only.

## Learning plan

The goal is to separate model selection from final evaluation and explain the cost of individual errors. A proposed study schedule is two 90-minute practice sessions and one three-hour review each week. The six checkpoints follow framing, exploration, fitting, error analysis, model choice and handover. These are planning targets, not a record of hours worked.
