---
id: R-2026-12-27-pop-effort-result
title: Effort vs result after a first pop (volume and order flow)
date: 2026-12-27
status: doesnt
kind: setup
horizon: 5 and 21 sessions after day 0, 1, 3 or 5
sample: 2016 – Dec 24, 2026, ~10,600 first pops with 5-minute bars for days 0–5; quote-signed trades for 989 beaten-down pops (last 30 minutes of the pop day)
result: 0 of 186 top-third vs bottom-third comparisons had the same sign and t ≥ 2 in both periods; heavy volume with no gain by day 5 +0.1 / −0.9 pts over the next 21 sessions vs heavy volume with a gain −0.3 / −0.9; real net buying top minus bottom third +0.5 / +0.9 pts at 5 sessions (t 0.3 / 0.9)
halves: absorption +0.1 / −0.9 pts; no measure passes both
layers: []
integrated: no
source: New strategy project thread (Adam: "look at the factors after the initial jump. Like volume seeing results ... volume happens and there is a result for the effort. Orderflow may show this too")
---
**Idea.** After the initial jump, heavy volume that moves price should mean continuation; heavy volume that goes nowhere should mean absorption.

**How it was tested.** First pops as in R-2026-12-27-first-pops. Effort = volume vs the prior 50-day average; result = move since the pop in ADRs.
Measures: effort, dry-up, result, close location weighted by volume, up-day volume share, price per unit volume up vs down, travel vs churn,
pop-day volume and result. Order flow estimate: 5-minute bars signed by their move, plus the net move of the biggest-volume bars.
Thirds cut on 2016 – Oct 2022, applied to 2023 – 2026. Next-open entry, excess vs same daily-range stocks, t clustered by month.

**Result.** Nothing passes. Most signs flip between periods. None of it improves the beaten-down pop short. A boosted-tree model on all
measures, fitted on one period and scored on the other, does not sort outcomes (|t| < 2, the largest with the wrong sign).

**Caveats.** The 5-minute estimate matches quote-signed trades only ~0.4 by rank. Real trades cover one half hour on beaten-down pops only.
Effects under ~1.5–2 points a month would not show. No depth-of-book or hidden-order data.

**How it could be used.** Don't use post-pop volume or order flow to grade pops. Prior trend (beaten-down or not) stays the useful split.
