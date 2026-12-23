"""Project AECI milestone years for fixed and growing waiting periods.

Reads results/profile_c6.npz, writes results/projections.npz and prints key numbers.
"""
import datetime as dt
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from rsi.model import load_data, milestone_years, decimal_year

C = 6
TODAY = decimal_year(dt.date(2026, 12, 23))
TARGETS = (225, 250, 275, 300)

_, years, _, scores = load_data(ROOT / "data" / "frontier_models.csv")
prof = np.load(ROOT / "results" / "profile_c6.npz")
sets = np.vstack([prof["best_params"], prof["region_params"]])   # row 0: best fit


def run(wait0, mu):
    return np.array([milestone_years(s, C, scores[-1], years[-1], TARGETS, wait0, mu) for s in sets])


waits = np.arange(0, 61, 2)
fixed = np.array([run(w, 0.0) for w in waits]).transpose(1, 0, 2)          # sets x waits x targets
mus = np.round(np.arange(0, .2001, .01), 3)
growing = np.array([run(14, m) for m in mus]).transpose(1, 0, 2)          # sets x mus x targets
np.savez(ROOT / "results" / "projections.npz", waits=waits, mus=mus, fixed=fixed,
         growing=growing, targets=TARGETS, today=TODAY)


def cell(arr, j, k):
    q = np.percentile(arr[1:, j, k], [25, 75])
    return f"{arr[0, j, k]:.1f} ({q[0]:.1f}-{q[1]:.1f})"


print("Fixed wait: year reached, best fit (middle half)")
for w in (0, 14, 30, 60):
    j = list(waits).index(w)
    print(f"  {w:2d} days:", " | ".join(f"AECI {g} {cell(fixed, j, k)}" for k, g in enumerate(TARGETS)))
print("Growing wait from 14 days: year reached, best fit (middle half)")
for D in (None, 100, 60, 40, 30):
    mu = 0.0 if D is None else C * np.log(2) / D
    single = np.array([[milestone_years(s, C, scores[-1], years[-1], TARGETS, 14, mu)] for s in sets])
    label = "never" if D is None else f"every {D} points"
    print(f"  {label:16s}", " | ".join(f"AECI {g} {cell(single, 0, k)}" for k, g in enumerate(TARGETS)))
