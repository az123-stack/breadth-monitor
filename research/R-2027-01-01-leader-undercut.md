---
id: R-2027-01-01-leader-undercut
title: Leader undercut & rally: buy the reclaim of yesterday's low after a spike pullback
date: 2027-01-01
status: works        # works | doesnt | mixed | untested | process
kind: setup             # market | group | setup | stock | exit | sizing | macro | news | data | process
horizon: up to 20 sessions (10 EMA trail)
sample: Apr-Dec 2026 (RS needs a year of bars first), 305 signals over 121 dates (rules loosened Jan 1; first version 138)
result: undercut & rally +1.02R a trade, 53% win, t 5.8; with the close rule +1.05R, 72% win; breakout over the prior high -0.08R
halves: +0.88R / +1.16R
layers: [leader_undercut]
integrated: yes
source: chat Jan 1, 2027 (Adam's SentinelOne chart); tools/leader_undercut/study.py
---
**Idea.** Adam's SentinelOne chart: a long-running leader spikes, builds a tight flag off the 8 EMA, undercuts the prior day's low and
reclaims it. The reclaim is the entry and the undercut low is the stop. Lined-up buys caught S, but only as a breakout over the flag high
(Dec 16 at 32.31, stop 30.46); the Dec 15 undercut reclaim (about 30.26, stop 29.69) was a third of the risk.

**How it was tested.** Leader = RS 90+, RS 85+ on 70%+ of the last 60 sessions, within 15% of the highest close of the last 252 sessions,
above the 50 EMA, $10+, $20M+/day. Spike = a day up max(8%, 2.5 ADR) on 1.5x the 50-day volume within 15 sessions. Watch at day t-1 close =
leader + spike + pulled back 1 ADR from the highest close since + within 1.5 ADR of the 8 EMA. Signal on day t: low under day t-1's low and
close back above it; entry at day t-1's low, stop day t's low (risk floored at 0.3 ADR); exit on the stop, a close under the 10 EMA, or 20
sessions. Everything known at the close of t-1 except the day-t trigger; the fill at the level assumes a reclaim through it (slippage not
modelled). Stricter tier (RS 95, 90% of sessions, within 10%): +0.94R, n 32, t 1.7 (too few to pass alone).

**Result.** Undercut & rally +0.71R, median +0.03R, 51% win, avg return +1.5%, both halves positive. Same watch names: buying the breakout over
the prior day's high -0.26R (t -3.5); buying any watch day's close with a 1 ADR stop -0.12R; undercuts that did not reclaim, bought at the close,
about 0R. The edge is in the reclaim, not in the names alone. Replay: S flagged watch Dec 11, undercut Dec 14, rally Dec 15 at 30.26 / stop 29.69.

**Caveats.** One year of signals, mostly a strong tape for leaders; the second half carries more of the result. Fills at the exact level are
optimistic on fast reclaims. Overlaps with Fresh RS -> 21 EMA (that one waits for the 21 EMA; this one acts at the 8 EMA) and Dip buys (different
pool). Distance from the high uses the highest close (Adam, Jan 1: wick-based distance overstated it).

**How it could be used.** v3 Stocks -> Setups -> "Leaders · undercuts" (breadth/absleaders.py, docs/absleaders.json) + scheduled task
"Market Monitor · leader undercut alerts": watch (new), undercut, rally push alerts, hourly 10:05-4:05 ET. Info only; a forward log of the
alerts (Alert Log sheet) is the next check.

**By condition (Jan 1, 2027; tools/leader_undercut/conditions.py, 134 trades Apr 22 - Dec 29, 2026).** Market state the day before: thrust
+0.31R (n 52, first half -0.02), strong +0.51R (n 7), mixed +0.62R (n 49, t 3.1), weak +1.27R (n 26, first half -1.00); SPY under its 21 EMA
+1.11R vs over +0.32R. So it did NOT need a good tape: leaders that undercut and reclaim in a soft market did best (small samples, treat as
"works in any state", not "prefer weak"). Helped: leading sub-theme (top 30% on 60D return) +0.76R vs +0.39R; spike 7-14 sessions ago +0.71R vs
2-6 sessions +0.40R (34% win); absolute tier +0.94R (n 32). No difference: undercut depth. Biggest split: the rally day's close - top half of
the day's range +0.90R (58% win, t 3.5), bottom half -0.15R. As an exit rule (sell at the close if the rally day closes in the bottom half):
all trades +0.79R, 69% win, t 4.1, halves +0.54 / +1.04; the weak-close trades go from -0.15R held to +0.48R sold.

**Rules loosened (Jan 1, 2027, after Adam's MRNA chart).** MRNA spiked +177% on Aug 19 (27x volume), pulled back to the 21 EMA and on Sep 10
undercut the Sep 9 low (135.5) and closed back over it: +10.1R. The old pool missed it twice: the pullback sat 22% off the closing high (limit was
15%) and, for volatile names, a 2.5-ADR spike bar was too high. Variants (undercut & rally, same exits): off 15% / 2.5 ADR +0.71R n 138 t 3.1;
off 15% / 1.5 ADR +0.97R n 236 t 4.7; off 20% / 1.5 ADR +1.02R n 278 t 5.5; **off 25% / 1.5 ADR +1.02R, 53% win, n 305 over 121 dates, t 5.8,
halves +0.88 / +1.16 (shipped)**; breakout over the prior high on the same names -0.08R. Re-run by condition (conditions.py, n 295): leading
sub-theme +1.31R vs +0.58R; top-half close +1.29R vs bottom-half +0.25R; close rule (sell weak closes at the close) +1.05R, 72% win, t 6.8 (weak
closes +0.25R held vs +0.46R sold); still best in mixed/weak tapes (+0.82R / +1.89R) and fine post-thrust (+0.73R). S Dec 15 +16.0R.

**Stop placement (Jan 1, 2027).** The backtest stop is the rally day's low, but never closer than 0.3 ADR under the entry: the median undercut
is only 1.3% under the reclaim level, so in ~2 of 3 trades the 0.3-ADR floor set the stop. Same signals (engine.py, 290 trades): floor 0.3 ADR
+1.06R, 36% stopped out, +2.52% a trade; stop exactly at the day's low 48% stopped out, +2.63% a trade (R looks huge only because the risk is
tiny); floor 0.5 ADR +0.69R, 23% stopped, +2.47% a trade. Return per trade barely moves; the stop mainly sets size and how often you're shaken
out. The page and alerts show the floored stop since Jan 1.

**Long history, 2001-2026 (Jan 2, 2027; tools/leader_undercut/longhist.py via .github/workflows/longhist.yml, Yahoo daily bars for the 5,274
stocks listed today; results in research/leader_undercut_longhist/).** 2,725 rallies on 820 names, avg +1.40R (median +0.16R; +1.03R with each
trade capped at 10R), t 15.7, halves +1.32 / +1.47, every year positive (weakest 2001 +0.24R n 4, 2015 +0.38R, 2010 +0.54R). Passed the first-
day test: 1,992, 58% won, +1.61R. Failed: 733; 274 still gained if held, 95 ran 2R+; **held +0.82R vs sold at the close +0.43R**, so over the
long run the close rule LOWERS average R (+1.29R vs +1.40R) while lifting the win rate (69% vs 53%). 2026 alone pointed the other way (+0.11R
held vs +0.48R sold). SPY above its 21 EMA +1.32R, below +1.50R. Stops: median risk 1.1% of price, 38% stopped out, +2.8% a trade. Big caveat:
survivorship (only today's listed stocks; delisted collapses are missing and RS is ranked among survivors), so absolute R is optimistic; the
year-by-year shape and the passed-vs-failed comparison are the useful parts. Single-name outliers (STLA +73.8R in 2017) come from tiny risk.
