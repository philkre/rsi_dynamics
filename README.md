# Waiting times and the dynamics of recursive self-improvement

Code and figures for the essay [*Waiting Times and the Dynamics of Recursive Self-Improvement*](https://philippkreiter.com) (December 2026).

The essay asks whether a waiting period between AI model generations, like the 14-day wait Anthropic is piloting, can stop recursive self-improvement (RSI) from running away. It extends the difference-equation model of [Ord (2026)](https://arxiv.org/pdf/2608.14426) with a loop time that shrinks as models get more capable, fits it to the history of Anthropic's frontier models from [Jones et al. (2026)](https://www.anthropic.com/research/working-papers/2026-04/recursive-self-improvement-and-the-pace-of-ai-progress.pdf), and projects when capability milestones arrive under different waiting periods.

## Model

Each model release is one loop. Capability $A$ grows per loop, and the loop takes a time that shrinks with capability, plus a waiting period:

$$
A_n = A_{n-1} + \kappa A_{n-1}^{p}, \qquad
\tau_n = \tau_1 A_{n-1}^{-\nu} + w
$$

- $p$, the **gain exponent**: how the gain per loop scales with capability.
- $\nu$, the **loop-speed exponent**: how strongly capability shortens the loop. Loop time falls by about $\nu$% for every 1% rise in capability.
- $w$, the **waiting period** added to every loop.

Following Jones et al., capability is linked to Anthropic's version of the Epoch Capabilities Index by $\mathrm{AECI} = S_0 + c \ln A$, with scale factor $c = 6$.

## Results

### Fit to Anthropic's frontier models

Fitted by maximum likelihood to 18 frontier models (Claude 3 Opus, February 2024, to Model 7, November 2026), with scores scattering normally around the model's path and the gaps between releases scattering exponentially around $\tau_n$.

| Parameter | Estimate | 95% range (profile likelihood) |
|---|---|---|
| Gain exponent $p$ | 0.87 | 0.84 to 0.90 |
| Loop-speed exponent $\nu$ | 0.22 | 0.08 to 0.38 |
| $p + \nu$ | 1.09 | 0.94 to 1.25 |
| First-loop gain $\kappa$ | 1.9 | |
| First loop $\tau_1$ | 179 days | |

With $c = 4$ or $8$, $p + \nu$ is 1.05 or 1.14.

Loops clearly shortened as capability rose, and the gain per loop shrinks slowly. But the range for $p + \nu$ includes 1, so the data cannot tell whether the system heads for a singularity without a waiting period: 78% of the jointly plausible region lies on the singular side.

<picture>
  <source srcset="figures/rsi_explainer_dark.png" media="(prefers-color-scheme: dark)">
  <img src="figures/rsi_explainer.png" alt="Three panels: capability per loop, loop time per loop with the observed gaps between releases, and capability over time. Without a wait, the fitted model reaches infinite capability by early 2028; with a 14- or 30-day wait it stays finite.">
</picture>

### Growth regimes

Without a waiting period, growth is singular (infinite capability in finite time) above the line $p + \nu = 1$, exponential on it, and polynomial below it. The fitted region straddles the line.

<picture>
  <source srcset="figures/rsi_regimes_dark.png" media="(prefers-color-scheme: dark)">
  <img src="figures/rsi_regimes.png" alt="Regime map of p against nu with no waiting period. The fitted 95% region straddles the exponential line p + nu = 1.">
</picture>

With any waiting period, however short, no loop can be shorter than the wait, so the singularity disappears. In the long run only $p$ matters: growth is super-exponential only for $p > 1$. The whole fitted region lies in the polynomial regime.

<picture>
  <source srcset="figures/rsi_regimes_wait_dark.png" media="(prefers-color-scheme: dark)">
  <img src="figures/rsi_regimes_wait.png" alt="Long-run regime map with any waiting period. Super-exponential only for p above 1; the whole fitted region is polynomial.">
</picture>

### Waiting periods in practice

Year each AECI milestone is reached, projected from the newest model (AECI 186). Best fit, with the middle half of plausible fits in brackets. For scale: AECI 225 means tasks of several years of human work, and AECI 300 is, by Jones et al.'s extrapolation, tasks of more than 100,000 years.

| Fixed wait | AECI 225 | AECI 250 | AECI 275 | AECI 300 |
|---|---|---|---|---|
| none | 2027.4 | 2027.6 | 2027.8 | 2027.9 (2027.3–2029.5) |
| 14 days | 2028.4 | 2029.8 | 2032.0 | 2035.5 (2033.8–2039.7) |
| 30 days | 2029.6 | 2032.3 | 2036.7 | 2044.3 (2040.7–2051.7) |
| 60 days | 2031.7 | 2037.0 | 2045.7 | 2060.7 (2053.4–2073.4) |

A wait barely delays near milestones but strongly delays distant ones.

<picture>
  <source srcset="figures/rsi_wait_practice_dark.png" media="(prefers-color-scheme: dark)">
  <img src="figures/rsi_wait_practice.png" alt="Year reached for AECI 225, 250, 275 and 300 against a fixed waiting period of 0 to 60 days, with shaded uncertainty.">
</picture>

### A waiting period that grows with capability

The wait starts at 14 days and doubles every $D$ AECI points, i.e. $w_n = w_0 (A_{n-1}/A_\text{now})^{\mu}$ with $\mu = c \ln 2 / D$. Once the wait dominates, loops lengthen with capability, so growth ends up polynomial for any $p$.

| Wait doubles every | AECI 225 | AECI 250 | AECI 275 | AECI 300 |
|---|---|---|---|---|
| never (fixed 14 days) | 2028.4 | 2029.8 | 2032.0 | 2035.5 |
| 100 points | 2028.6 | 2030.5 | 2034.1 | 2041.3 |
| 60 points | 2028.7 | 2031.1 | 2036.1 | 2047.7 |
| 40 points | 2028.9 | 2032.1 | 2039.9 | 2060.7 |
| 30 points | 2029.1 | 2033.4 | 2045.6 | 2083.4 |

Doubling the wait every 40 points delays AECI 300 exactly as much as a fixed 60-day wait (2060.7), while AECI 225 still arrives in late 2028 rather than 2031.

<picture>
  <source srcset="figures/rsi_wait_growing_dark.png" media="(prefers-color-scheme: dark)">
  <img src="figures/rsi_wait_growing.png" alt="Year reached for AECI 225 to 300 against how often the wait doubles, from never to every 21 AECI points.">
</picture>

## Caveats

- **An upper bound.** The model assumes no research happens during a wait. In practice, research continues with older models, so real waits delay less. Jones et al., who model that, find waits of one to three months delay AECI 300 by only three to nine months.
- **Capability gets all the credit.** Compute and staff grew alongside capability, and the fit attributes all loop shortening to capability, so $\nu$ is more likely too high than too low.
- **Releases are not clean loops.** Labs run overlapping projects, and some gaps between releases are only days long.
- **Thin data.** 18 points from one lab over three years, read from a figure, on an index that is itself modelled. The ranges are the spread of plausible fits, not probabilities.

## Reproduce

```bash
pip install -r requirements.txt
python scripts/fit.py        # fit and profile likelihood -> results/fit.json, results/profile_c6.npz (~1 min)
python scripts/project.py    # milestone years -> results/projections.npz, prints the tables above
python scripts/figures.py    # all figures, light and dark -> figures/
```

## Repository

```
data/frontier_models.csv   release dates and AECI scores, read from Jones et al. (2026), Figure 1
rsi/model.py               model, likelihood, fitting and projection
scripts/                   fit, projections and figures
results/                   fitted parameters and projections
figures/                   all figures, light and dark versions
```

## Data source

Dates (internal release) and AECI scores of the 18 frontier models were read from the vector graphics of Figure 1 in Jones, Hermle, Jones, Korinek, Tonetti and McCrory, *Recursive Self-Improvement and the Pace of AI Progress*, The Anthropic Institute Working Paper 2026-04 (scores as of 4 December 2026). Hollow points, which the authors mark as below the frontier, are left out. Reading error is about a day and 0.1 points.
