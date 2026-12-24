import csv, math, random
from pathlib import Path
rng = random.Random(42)
rows = []
for day in range(1, 181):
    weekday = day % 7
    temp = 15 + 10 * math.sin(day / 28) + rng.uniform(-2, 2)
    rain = int(rng.random() < 0.25)
    demand = max(0, round(40 + 2 * temp - 18 * rain + 10 * (weekday < 5) + rng.uniform(-8, 8)))
    rows.append([day, weekday, temp, rain, demand])
with (Path(__file__).parent / 'bike_demand.csv').open('w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['day','weekday','temp','rain','demand']); w.writerows(rows)
print('Generated 180 synthetic days using Python random.Random(42)')
