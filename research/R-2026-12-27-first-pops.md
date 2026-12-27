---
id: R-2026-12-27-first-pops
title: First pops: when they fail, when they hold
date: 2026-12-27
status: mixed
kind: setup
horizon: 5 sessions (short), 21 sessions (levels)
sample: 2016 – Dec 24, 2026, ~10,800 first pops (20%+ in 5 sessions, none in the prior 60; $5+, $20M+ that day), delisted included; 5-minute bars for the day after
result: beaten-down pops (down 30%+ in the 3 months before) fade: short next open, 5 sessions, vs SPY +1.7% / +2.0% net (t 4.3 / 4.6); outright with SPY above its 200-day +2.7% / +2.5%, below it −0.6% / −0.4%. No level (half the pop, day-0 low, day-0 close, 20-day breakout, average price paid, launch) separates holds from fails in both periods; waiting for a level break to short loses
halves: short vs SPY +1.7% / +2.0%; average price paid held minus lost +0.2 / +1.6 pts
layers: []
integrated: no
source: New strategy project thread (Adam: "find when these first pops fail when to short and when they hold a certain level that they're likely to keep pushing")
---
**Idea.** After a stock's first 20%+ burst, find when to short the failure and which level, once held, says it keeps pushing.

**How it was tested.** Periods: Apr 2016 – Oct 2022, then 2023 – Dec 2026. Entry at the next open, 0.15% per side. Excess = return minus
the same-day average of liquid stocks in the same daily-range band. t-stats cluster by month. Six levels checked at days 3, 5 and 10;
~20 pop types; five intraday triggers on the day after.

**Result.**
- Beaten-down pops lag same-range stocks by 3.2 / 3.6 points over 21 sessions (t −4.8 / −4.5); all other pops by 0.5 / 0.5 (not significant).
- Paired with SPY the 5-session short was positive in 10 of 11 years and 74% of months. Outright it needs SPY above its 200-day.
- A 15% stop keeps most of it (+2.2 / +1.7%); a stop above the pop high wins only ~30–34% of the time across all beaten-down pops.
- Shorting the first close below a level: negative outright at 5 and 10 sessions for the day-0 low and half the pop. Agrees with
  R-2026-11-25-failed-pop-shorts, which waited for the failure and found no edge.
- Day-after intraday shorts and longs (30-minute range, day-0 close, VWAP) all lost after costs in both periods.
- Breakouts to a new high after a hold trailed same-range stocks by 1–2 points over 21 sessions.

**Caveats.** Picked from ~20 pop types; the SPY 200-day filter was added after seeing both periods; 2023–2026 was already used by the
earlier study. No borrow cost or availability data. Worst short lost 300%+ (SPY below its 200-day). 2020 supplies 998 of the
beaten-down pops. Repo bars (May 2025 – Nov 2026) recomputed separately show the same fade.

**How it could be used.** Paper trade the short: beaten-down first pop, SPY above its 200-day, next open, 5 sessions. As information, tag
beaten-down pops so they are not bought as breakouts.
