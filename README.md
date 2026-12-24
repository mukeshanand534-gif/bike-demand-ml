# Predicting daily bike rentals

The model estimates **same-day rentals** for a fictional bike service, given temperature, rain and a weekday code. On 30 held-out synthetic days, it missed by **3.49 rentals per day** on average. Always predicting the training mean missed by **16.96**.

**Try the [interactive demo](Final/demo.html)** by opening the local file in a browser. On GitHub, download the HTML file first. It runs offline. At temperature 20 and weekday code 2, switching from dry to rainy changes the estimate from **89.92** to **71.88**.

[Five slides](Final/bike-demand.pptx) &nbsp; / &nbsp; [Editable workbook](Final/CS_data-science-machine-learning_MukeshAnand_v1.docx) &nbsp; / &nbsp; [Model card](Final/model-card.md) &nbsp; / &nbsp; [File index](file-index.csv)

## What changed the result?

![The first 120 days are used for fitting, the next 30 for validation and the last 30 for testing.](Research/split.svg)

The weather-only model overestimated rentals on all eight validation days with weekday codes 5 or 6. Adding a single indicator for codes 0–4 reduced validation error by **32.9%**. The rule is part of the synthetic generator. Both regressions learned their coefficients from the same 120 days.

| Model | Validation MAE, days 121–150 | Test MAE, days 151–180 |
|---|---:|---:|
| Training mean of 78.4083 | 23.81 | 16.96 |
| Temperature and rain | 5.48 | Excluded after validation |
| Temperature, rain and weekday group | **3.67** | **3.49** |

Mean absolute error (MAE) is the average absolute difference between predictions and observed rental counts, in rentals per day. Lower values are better. The final model reduced test MAE by **79.4%** relative to the training mean. The mean still came closer on six test days. [Inspect individual errors](Test/errors.md).

The [evaluation plan](Brief/plan.md) set the comparison in advance. Commit `9b00652` records the fitted model before the final evaluation. Replaying the same test checks reproducibility. It gives no new evidence about future performance. The assumed same-day weather and the generator's known pattern limit what these results say about a real fleet.

## Run in VS Code

Open the **bike-demand-ml** folder in VS Code. In the prepared Windows copy, press **Ctrl+Shift+B** to reproduce the results. **Terminal → Run Task** also offers **Run tests**, **Predict a dry day** and **Check validation only**. The project uses the Python environment inside `.venv`. Choose that interpreter if prompted.

### Fresh checkout on Windows

Use 64-bit Python 3.12. Run these commands in PowerShell from the extracted project folder. If Python is available as `python`, the first command can be `python -m venv .venv`.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py reproduce
.\.venv\Scripts\python.exe -m unittest discover -s Test -v
.\.venv\Scripts\python.exe run.py predict --temp 20 --rain 0 --weekday 2
```

### macOS or Linux

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run.py reproduce
.venv/bin/python -m unittest discover -s Test -v
.venv/bin/python run.py predict --temp 20 --rain 0 --weekday 2
```

The expected prediction is `89.92`. Supply a finite temperature between 3 and 27 in synthetic units, rain of 0 or 1, and an integer weekday code from 0 to 6. Day 1 is code 1. The command rejects missing or invalid input. Prediction alone uses the Python standard library and [saved coefficients](Final/model.json).

## Reproduce the study

The commands below use `python` to mean the environment's interpreter shown above. Tests ran on Windows with Python 3.12.14, scikit-learn 1.7.2 and VS Code 1.151.1. [Exact dependencies](requirements.txt) and [recorded checks](Test/verification.txt) are included.

1. **Explore.** `python Research/explore.py` reads only the first 120 days, prints the training profile and redraws the two figures. Read [the analysis](Research/EDA.md).
2. **Validate.** `python run.py validate` stops after day 150. It fits the mean and two regressions, then saves validation predictions, group errors and the selected parameters in `runs/`.
3. **Reproduce.** `python run.py reproduce` checks those parameters against the frozen copy before reading test outcomes. It runs a temporary copy of the original generator, compares all 180 days, scores the fixed model and baseline, then checks the saved metrics. See the [data dictionary](Brief/data-dictionary.md) for the seed and draw order.
4. **Verify.** `python -m unittest discover -s Test -v` checks input handling, split boundaries, saved predictions and reproducibility. Expect 13 passing tests. The allowed absolute differences are 1e−12 for temperature, 1e−10 for coefficients and 1e−6 for MAE. Integer fields must match exactly.
5. **Reset.** Rename or remove only the generated `runs/` folder and run `reproduce` again. The original files in `Brief/raw/` and the published results in `Test/` and `Final/` stay separate. For a fresh environment, create a new extracted copy and repeat setup.

If a check fails, confirm the Python version and package pins, then check the raw data and frozen parameters against the repository. Do not adjust coefficients using test errors.

## Submission files and credits

The [six worksheets](worksheets/) follow the starter templates. The [evidence log](evidence-log.csv) includes observed failures as well as passed checks. The [workbook](Final/CS_data-science-machine-learning_MukeshAnand_v1.docx) labels the schedule and optional extension as proposals. No mentor feedback or external review is claimed.

The CareerSwami Data Science & Machine Learning Starter Kit supplied the brief, Python generator, synthetic data, workbook and CSV templates. The original materials retain their respective rights. The slide cover uses [Kiosk of rental bikes by tookapic](https://commons.wikimedia.org/wiki/File:Kiosk_of_rental_bikes.jpg) under CC0. OpenAI Codex assisted with code, analysis, testing, visuals and writing. Checks included regenerating the data, independently calculating errors from daily predictions and running the project from a clean copy.
