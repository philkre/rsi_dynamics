"""Loop model of recursive self-improvement with capability-dependent loop time.

    A_n   = A_{n-1} + kappa * A_{n-1}**p
    tau_n = tau1 * A_{n-1}**(-nu) + wait_n
    AECI_n = S0 + c * ln(A_n)

Each model release is one loop. Capability A is in units where A_0 = 1 at the
first release (Claude 3 Opus).
"""
import csv
import datetime as dt

import numpy as np
from scipy.optimize import minimize


def decimal_year(date):
    start = dt.date(date.year, 1, 1)
    return date.year + (date - start).days / 365.25


def load_data(path):
    """Return names, release dates (decimal years), days since first release, AECI scores."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    dates = [dt.date.fromisoformat(r["internal_release"]) for r in rows]
    days = np.array([(d - dates[0]).days for d in dates], float)
    years = np.array([decimal_year(d) for d in dates])
    scores = np.array([float(r["aeci"]) for r in rows])
    return [r["model"] for r in rows], years, days, scores


def loop_path(kappa, p, nu, tau1, n):
    """Capability after each of n-1 loops (a[0] = 1) and the loop times."""
    a = np.ones(n)
    tau = np.zeros(n - 1)
    for i in range(1, n):
        tau[i - 1] = tau1 * a[i - 1] ** -nu
        a[i] = a[i - 1] + kappa * a[i - 1] ** p
    return a, tau


def neg_log_lik(q, scores, gaps, c):
    """Gaussian scatter of scores around the path, exponential gaps around tau."""
    log_kappa, p, nu, log_tau1, s0, log_sigma = q
    if not (-2 < p < 3 and -2 < nu < 3):
        return 1e9
    a, tau = loop_path(np.exp(log_kappa), p, nu, np.exp(log_tau1), len(scores))
    if not np.all(np.isfinite(a)) or a[-1] > 1e30:
        return 1e9
    resid = scores - (s0 + c * np.log(a))
    sigma = np.exp(log_sigma)
    return (np.sum(resid ** 2) / (2 * sigma ** 2) + len(scores) * log_sigma
            + np.sum(np.log(tau) + gaps / tau))


def _minimise(f, x0):
    return minimize(f, x0, method="Nelder-Mead",
                    options=dict(maxiter=40000, maxfev=40000, xatol=1e-7, fatol=1e-9))


def fit(scores, gaps, c, starts=40, seed=0):
    """Maximum-likelihood fit from random starts. Returns the best scipy result."""
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(starts):
        x0 = np.array([np.log(rng.uniform(.1, 1)), rng.uniform(.3, 1.3), rng.uniform(-.2, .6),
                       np.log(rng.uniform(40, 150)), scores[0], 0.])
        r = _minimise(lambda q: neg_log_lik(q, scores, gaps, c), x0)
        if best is None or r.fun < best.fun:
            best = r
    return best


def fit_fixed(p, nu, scores, gaps, c, best_x):
    """Refit kappa, tau1, S0 and sigma with p and nu held fixed."""
    f = lambda q: neg_log_lik(np.r_[q[0], p, nu, q[1:]], scores, gaps, c)
    starts = (np.r_[best_x[0], best_x[3:]],
              np.r_[np.log(.5), np.log(90), scores[0], 0.],
              np.r_[np.log(3), np.log(200), scores[0] - 1, 0.])
    best = min((_minimise(f, x0) for x0 in starts), key=lambda r: r.fun)
    return best.fun, best.x


def params_from_x(x):
    """kappa, p, nu, tau1, S0 from a full parameter vector."""
    return np.exp(x[0]), x[1], x[2], np.exp(x[3]), x[4]


def milestone_years(params, c, score_now, year_now, targets, wait0=0.0, mu=0.0, cap=2101.0):
    """Years at which the AECI targets are first reached, projecting from the newest model.

    Each loop after the newest model lasts tau1 * A**-nu plus a wait of
    wait0 * (A / A_now)**mu days (mu = 0: fixed wait).
    """
    kappa, p, nu, tau1, s0 = params
    a = a_now = np.exp((score_now - s0) / c)
    goals = np.exp((np.asarray(targets, float) - s0) / c)
    out = np.full(len(goals), cap)
    year = year_now
    for _ in range(200000):
        year += (tau1 * a ** -nu + wait0 * (a / a_now) ** mu) / 365.25
        a += kappa * a ** p
        if year > cap:
            break
        hit = (out == cap) & (a >= goals)
        out[hit] = year
        if a >= goals[-1]:
            break
    return out


def history_path(params, c, wait, day_now, n_max=4000):
    """Path from the first release; a wait is added to loops starting after day_now.

    Returns capability per loop, loop times (days) and loop end times (days since first release).
    """
    kappa, p, nu, tau1, _ = params
    a, tau, t = [1.0], [], [0.0]
    for _ in range(n_max):
        step = tau1 * a[-1] ** -nu + (wait if t[-1] >= day_now else 0.0)
        tau.append(step)
        t.append(t[-1] + step)
        a.append(a[-1] + kappa * a[-1] ** p)
        if a[-1] > 1e40:
            break
    return np.array(a), np.array(tau), np.array(t)
