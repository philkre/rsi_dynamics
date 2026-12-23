"""Fit the loop model to Anthropic's frontier models and map the uncertainty in p and nu.

Writes results/fit.json and results/profile_c6.npz.
"""
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from rsi.model import load_data, fit, fit_fixed, params_from_x

OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)

names, years, days, scores = load_data(ROOT / "data" / "frontier_models.csv")
gaps = np.diff(days)

summary = {}
best6 = None
for c in (4, 6, 8):
    r = fit(scores, gaps, c)
    kappa, p, nu, tau1, s0 = params_from_x(r.x)
    summary[f"c={c}"] = dict(kappa=kappa, p=p, nu=nu, p_plus_nu=p + nu, tau1_days=tau1,
                             S0=s0, sigma=float(np.exp(r.x[5])), neg_log_lik=r.fun)
    print(f"c={c}: p={p:.3f} nu={nu:.3f} p+nu={p + nu:.3f} kappa={kappa:.3f} "
          f"tau1={tau1:.0f} d S0={s0:.1f}")
    if c == 6:
        best6 = r

# profile likelihood over (p, nu) for c = 6
c = 6
P = np.round(np.arange(.80, .951, .005), 4)
V = np.round(np.arange(-.05, .501, .025), 4)
D2 = np.zeros((len(V), len(P)))
X = np.zeros((len(V), len(P), 5))
for i, nu in enumerate(V):
    for j, p in enumerate(P):
        nll, xq = fit_fixed(p, nu, scores, gaps, c, best6.x)
        D2[i, j] = 2 * (nll - best6.fun)
        X[i, j] = [np.exp(xq[0]), p, nu, np.exp(xq[1]), xq[2]]

S = P[None, :] + V[:, None]
one_df = {
    "p": [float(P[D2.min(0) < 3.84].min()), float(P[D2.min(0) < 3.84].max())],
    "nu": [float(V[D2.min(1) < 3.84].min()), float(V[D2.min(1) < 3.84].max())],
}
sv = np.unique(np.round(S, 4))
sp = np.array([D2[np.isclose(S, s)].min() for s in sv])
one_df["p_plus_nu"] = [float(sv[sp < 3.84].min()), float(sv[sp < 3.84].max())]
joint = D2 < 5.99
summary["c=6"]["ranges_95"] = one_df
summary["c=6"]["joint_region_singular_share"] = float(((V[:, None] > 0) & (S > 1))[joint].mean())
summary["c=6"]["joint_region_points"] = int(joint.sum())
print("95% ranges (c = 6):", one_df)
print("share of joint region on the singular side:", round(summary["c=6"]["joint_region_singular_share"], 2))

np.savez(OUT / "profile_c6.npz", P=P, V=V, D2=D2, region_params=X[joint],
         best_params=np.array(params_from_x(best6.x)))
(OUT / "fit.json").write_text(json.dumps(summary, indent=2))
