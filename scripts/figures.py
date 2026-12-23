"""Draw all figures in light and dark versions into figures/.

Run after fit.py and project.py.
"""
import datetime as dt
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon
from matplotlib.ticker import FixedLocator

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from rsi.model import load_data, history_path, decimal_year

FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
C = 6

names, years, days, scores = load_data(ROOT / "data" / "frontier_models.csv")
gaps = np.diff(days)
prof = np.load(ROOT / "results" / "profile_c6.npz")
proj = np.load(ROOT / "results" / "projections.npz")
P, V, D2 = prof["P"], prof["V"], prof["D2"]
best = prof["best_params"]
kappa, p_b, nu_b, tau1, S0 = best
TODAY = float(proj["today"])
DAY_NOW = (dt.date(2026, 12, 23) - dt.date(2024, 2, 29)).days
year_of = lambda d: years[0] + d / 365.25

THEMES = {
    "light": dict(bg="white", fg="black", mut="#6B6B6B", grey="#e6e6e6", sing="#f4a582", sing_a=.55,
                  line="black", ray="#08519c", fit="#ffffff", fitline="#08519c",
                  waits={0: "#08519c", 14: "#d95f02", 30: "#7570b3"}, cmap=(.1, .72)),
    "dark": dict(bg="#0f0f0f", fg="#cccccc", mut="#a0a0a0", grey="#1f1f1f", sing="#5a3424", sing_a=.9,
                 line="#f0f0f0", ray="#6baed6", fit="#0f0f0f", fitline="#9ecae1",
                 waits={0: "#6baed6", 14: "#fd8d3c", 30: "#b3a8f0"}, cmap=(.5, .92)),
}
DASH = {0: "-", 14: "--", 30: ":"}
WAIT_LABEL = {0: "no wait", 14: "14-day wait", 30: "30-day wait"}


def style(t):
    plt.rcParams.update({
        "font.size": 12, "axes.titlesize": 12, "axes.labelsize": 12, "xtick.labelsize": 10,
        "ytick.labelsize": 10, "legend.fontsize": 10, "legend.frameon": False,
        "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
        "xtick.direction": "out", "ytick.direction": "out", "savefig.dpi": 400, "savefig.bbox": "tight",
        "figure.facecolor": t["bg"], "axes.facecolor": t["bg"], "savefig.facecolor": t["bg"],
        "text.color": t["fg"], "axes.labelcolor": t["fg"], "xtick.color": t["fg"], "ytick.color": t["fg"],
        "axes.edgecolor": t["fg"], "axes.titlecolor": t["fg"]})


def ramp(t, n):
    lo, hi = t["cmap"]
    xs = np.linspace(lo, hi, n) if t is THEMES["dark"] else np.linspace(lo, hi, n)
    return [matplotlib.colormaps["plasma"](x) for x in xs]


def fitted_region(ax, t):
    ax.contourf(P, V, D2, levels=[-1, 5.99], colors=[t["fit"]], alpha=.55, zorder=3)
    ax.contour(P, V, D2, levels=[5.99], colors=[t["fitline"]], linewidths=1.3, zorder=4)
    ax.plot(p_b, nu_b, marker="o", ms=5, color=t["fitline"], mec=t["bg"], zorder=6)
    ax.annotate("Fit to Anthropic's\nfrontier models\n(95% region)", (.84, .33), (.05, .42), ha="center",
                va="center", fontsize=10, arrowprops=dict(arrowstyle="-", lw=.8, color=t["fg"]))


def regime_axes(ax, title):
    ax.axhline(0, color="#888888", lw=.6, zorder=0)
    ax.set(xlim=(-.5, 1.5), ylim=(-.5, 1.5), xlabel="Gain exponent, p", ylabel="Loop-speed exponent, ν")
    ax.set_title(title)


def regimes(t):
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    ax.add_patch(Polygon([[-.6, -.6], [1.6, -.6], [1.6, 0], [1, 0], [-.6, 1.6]], fc=t["grey"], ec="none"))
    ax.add_patch(Polygon([[1, 0], [1.6, 0], [1.6, 1.6], [-.6, 1.6]], fc=t["sing"], ec="none"))
    ax.plot([-.5, 1], [1.5, 0], color=t["line"], lw=2)
    ax.plot([1, 1.5], [0, 0], color=t["ray"], lw=3, ls="--")
    ax.plot([1], [0], "o", color=t["line"], ms=6, zorder=5)
    fitted_region(ax, t)
    ax.text(.85, 1.0, "Singular", ha="center")
    ax.text(0, -.25, "Polynomial or slower", ha="center")
    ax.text(-.02, .86, "Exponential", rotation=-45, transform_rotates_text=True, rotation_mode="anchor",
            ha="center", va="center", fontsize=11)
    ax.annotate("Super-exponential,\nnot singular", (1.3, 0), (1.22, -.33), ha="center", va="center",
                fontsize=11, arrowprops=dict(arrowstyle="-", lw=.8, color=t["fg"]))
    regime_axes(ax, "Growth regimes with no waiting period")
    return fig


def regimes_wait(t):
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    ax.add_patch(Polygon([[-.6, -.6], [1.6, -.6], [1.6, 1.6], [-.6, 1.6]], fc=t["grey"], ec="none"))
    ax.add_patch(Polygon([[1, 0], [1.6, 0], [1.6, 1.6], [1, 1.6]], fc=t["sing"], alpha=t["sing_a"], ec="none"))
    ax.plot([1, 1], [0, 1.5], color=t["line"], lw=2)
    ax.plot([1], [0], "o", color=t["line"], ms=6, zorder=5)
    ax.plot([-.5, 1], [1.5, 0], color=t["mut"], lw=1, ls="--")
    fitted_region(ax, t)
    ax.text(1.27, .95, "Super-\nexponential", ha="center", va="center")
    ax.text(0, -.25, "Polynomial or slower", ha="center")
    ax.text(.965, 1.25, "Exponential", rotation=90, ha="right", va="center", fontsize=11)
    ax.text(-.05, 1.12, "no-wait boundary", rotation=-45, transform_rotates_text=True, rotation_mode="anchor",
            ha="center", va="bottom", fontsize=10, color=t["mut"])
    regime_axes(ax, "Long-run regimes with any waiting period")
    return fig


def explainer(t):
    runs = {w: history_path(best, C, w, DAY_NOW) for w in (0, 14, 30)}
    t_star = year_of(runs[0][2][-1])
    obs_a = np.exp((scores - S0) / C)
    fig, ax = plt.subplots(1, 3, figsize=(9.8, 4.2))
    fig.subplots_adjust(left=.065, right=.93, bottom=.27, top=.88, wspace=.42)
    pt = dict(marker="o", ls="none", ms=4.5, mfc=t["bg"], mec=t["fg"], mew=1.1, zorder=5)
    n_now = int(np.sum(runs[0][2] <= DAY_NOW))
    ax[0].plot(np.arange(41), runs[0][0][:41], color=t["line"], lw=2)
    ax[0].plot(np.arange(len(scores)), obs_a, **pt)
    ax[0].axvline(n_now, color=t["mut"], lw=.8, ls=":")
    ax[0].text(n_now + .8, 2, "today", fontsize=10, color=t["mut"])
    ax[0].text(21, 30, "Same for every\nwaiting period", fontsize=10, color=t["mut"])
    ax[0].set(yscale="log", xlim=(0, 40), ylim=(.7, 1e13), xlabel="Loop, n", ylabel="Capability, A / A₀")
    ax[0].set_title("1. Gains per loop")
    for w in (0, 14, 30):
        ax[1].plot(np.arange(1, 41), runs[w][1][:40], color=t["waits"][w], ls=DASH[w], lw=2, label=WAIT_LABEL[w])
    ax[1].plot(np.arange(1, len(scores)), gaps, label="Frontier models", **pt)
    ax[1].axvline(n_now, color=t["mut"], lw=.8, ls=":")
    ax[1].legend(loc="upper right", bbox_to_anchor=(1.03, 1.0), framealpha=1, facecolor=t["bg"], frameon=True,
                 edgecolor="none")
    ax[1].set(xlim=(0, 40), ylim=(0, 200), xlabel="Loop, n", ylabel="Loop time, τₙ (days)")
    ax[1].set_title("2. Loops get shorter")
    for w in (0, 14, 30):
        a, _, tt = runs[w]
        yy = year_of(tt)
        m = yy <= 2031.05
        ax[2].plot(yy[m], a[m], color=t["waits"][w], ls=DASH[w], lw=2)
    ax[2].plot(years, obs_a, **pt)
    ax[2].axvline(TODAY, color=t["mut"], lw=.8, ls=":")
    ax[2].axvline(t_star, color=t["waits"][0], lw=.8, alpha=.6)
    ax[2].text(t_star + .12, 2e11, f"No wait:\ninfinite by\n{t_star:.1f}", ha="left", va="center", fontsize=10,
               color=t["waits"][0])
    ax[2].set(yscale="log", xlim=(2024, 2031), ylim=(.7, 1e13), xlabel="Year", ylabel="Capability, A / A₀")
    ax[2].set_xticks([2024, 2026, 2028, 2030])
    ax[2].set_title("3. Same loops, different clocks")
    right = ax[2].twinx()
    right.set_yscale("log")
    right.set_ylim(ax[2].get_ylim())
    levels = [150, 200, 250, 300]
    right.yaxis.set_major_locator(FixedLocator(np.exp((np.array(levels) - S0) / C)))
    right.yaxis.set_minor_locator(FixedLocator([]))
    right.set_yticklabels([str(v) for v in levels])
    right.set_ylabel("AECI (points)")
    right.spines["right"].set_visible(True)
    fig.text(.012, .012, f"Fitted to Anthropic's 18 frontier models, Feb 2024 to Nov 2026 (Jones et al. 2026, Fig. 1;"
             f" scale c = 6): p = {p_b:.2f}, ν = {nu_b:.2f},\nfirst-loop gain κ = {kappa:.1f}, first loop "
             f"{tau1:.0f} days. Waits apply to loops starting after 23 Dec 2026. Circles: observed models.",
             ha="left", va="bottom", fontsize=10, color=t["mut"], linespacing=1.4)
    return fig


def milestone_plot(t, x, arr, xlabel, title, note, xticks=None, xticklabels=None):
    fig, ax = plt.subplots(figsize=(6.6, 5.0))
    fig.subplots_adjust(left=.12, right=.8, bottom=.27, top=.92)
    cols = ramp(t, 4)
    top = TODAY + 40
    for k, g in enumerate(proj["targets"]):
        q25, q75 = np.percentile(arr[1:, :, k], [25, 75], axis=0)
        ax.fill_between(x, np.minimum(q25, top), np.minimum(q75, top), color=cols[k],
                        alpha=.28 if t is THEMES["light"] else .38, lw=0)
        y = arr[0, :, k]
        m = y <= top
        ax.plot(x[m], y[m], color=cols[k], lw=2.4)
        if y[-1] <= top:
            ax.text(x[-1] + .025 * (x[-1] - x[0]), y[-1], f"AECI {g}", color=cols[k], fontsize=11, va="center")
        else:
            i = np.argmax(y > top) - 1
            ax.text(x[i] + .02 * (x[-1] - x[0]), y[i] - .5, f"AECI {g}", color=cols[k], fontsize=11, va="center")
    ax.set(xlim=(x[0], x[-1]), ylim=(TODAY, top), xlabel=xlabel, ylabel="Year reached")
    ax.set_yticks([2030, 2035, 2040, 2045, 2050, 2055, 2060, 2065])
    if xticks is not None:
        ax.set_xticks(xticks)
        if xticklabels is not None:
            ax.set_xticklabels(xticklabels)
    ax.set_title(title)
    fig.text(.012, .012, note, ha="left", va="bottom", fontsize=10, color=t["mut"], linespacing=1.4)
    return fig


def wait_practice(t):
    fig = milestone_plot(
        t, proj["waits"].astype(float), proj["fixed"], "Waiting period per loop (days)",
        "When milestones arrive, by waiting period",
        "Solid: best fit to Anthropic's frontier models. Shaded: middle half of the fitted 95% region\n"
        "(not a probability). Starts from the newest model (AECI 186). Waits add to every loop, with\n"
        "no research during the wait, so the delays are an upper bound.",
        xticks=[0, 7, 14, 21, 30, 45, 60])
    return fig


def wait_growing(t):
    doublings = [100, 60, 40, 30, 25, 21]
    ticks = [0] + [C * np.log(2) / d for d in doublings]
    return milestone_plot(
        t, proj["mus"], proj["growing"], "Wait doubles every … AECI points",
        "A waiting period that grows with capability",
        "Wait starts at 14 days today. Solid: best fit to Anthropic's frontier models. Shaded: middle half of\n"
        "the fitted 95% region (not a probability). No research during the wait, so the delays are an\n"
        "upper bound.", xticks=ticks, xticklabels=["never"] + [str(d) for d in doublings])


for name, t in THEMES.items():
    style(t)
    suffix = "" if name == "light" else "_dark"
    for stem, make in (("rsi_explainer", explainer), ("rsi_regimes", regimes), ("rsi_regimes_wait", regimes_wait),
                       ("rsi_wait_practice", wait_practice), ("rsi_wait_growing", wait_growing)):
        fig = make(t)
        fig.savefig(FIG / f"{stem}{suffix}.png")
        plt.close(fig)
print("figures written to", FIG)
