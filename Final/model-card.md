# Same-day bike demand model

**Intended use** is to study how weather and a known weekly pattern relate to total daily rentals in a synthetic bike service. The estimate can guide a discussion of expected daily activity. It cannot determine the number of bikes needed at a station or an hour.

## Inputs and output

| Input | Accepted values | Assumption |
|---|---|---|
| Temperature | Finite number from 3 to 27 in synthetic units | The day's value is available at prediction time. |
| Rain | Integer 0 for dry or 1 for wet | The day's rain status is available too. |
| Weekday | Integer code 0 through 6 | The generator assigns day modulo 7. Codes have no named calendar dates. |

The output is a fractional estimate of rentals for the day. Missing or invalid inputs produce an error. The model performs no imputation, scaling or rounding before scoring. The input guard follows the generator's bounds. The training temperatures covered only 4.87–26.67, so predictions at the edges involve some extrapolation.

## Fitting and selection

Scikit-learn's ordinary least squares regression estimated the intercept and coefficients on days 1–120. The comparison started with the training mean (78.408333 rentals) and a regression using temperature and rain. Adding one indicator for codes 0–4 reduced validation mean absolute error from 5.476 to 3.673 rentals per day. The training mean had a validation error of 23.808. The same 30 validation days were used throughout.

The [frozen parameters](model.json) give the following approximate equation.

```text
rentals = 41.5962 + 1.9487 × temperature − 18.0408 × rain
          + 9.3463 × indicator(weekday < 5)
```

The calendar rule comes from the documented generator. It is available without observing demand. The fitted coefficients represent associations within this synthetic exercise. At a temperature of 20 on code 2, changing dry to rainy changes the estimate from 89.92 to 71.88.

## Final evaluation and limits

The test covered days 151–180 after selection, with the training coefficients unchanged. Mean absolute error was **3.492 rentals per day**, compared with **16.960** for the training mean. The mean was closer on six days. The largest model error was 8.82 rentals. [See the measured results](../Test/results.json) and [failure cases](../Test/errors.md).

The generator encodes the very relationships the model learns. One short synthetic period cannot establish how a real service responds to seasonal changes, events, unavailable bikes or errors in weather forecasts. The study has no evidence about stations or individual riders. A next step would be to test on time-stamped real rental records across seasons, paired with the weather information actually available when planning decisions are made. Reserve a new future period for that study.

## Provenance

Version 1 uses the supplied CareerSwami starter data and seed 42. OpenAI Codex assisted with implementation, testing and reporting. [Run instructions and credits](../README.md) accompany the editable sources.
