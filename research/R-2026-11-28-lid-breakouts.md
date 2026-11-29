---
id: R-2026-11-28-lid-breakouts
title: Lid breakouts after failed tries (Unity / Magnite style)
date: 2026-11-28
status: mixed        # works | doesnt | mixed | untested | process
kind: setup
horizon: up to 26 weeks (median hold 3-5 weeks)
sample: Sep 2025 – Nov 2026 weekly entries, all liquid US stocks ($10+, $20M+/day), boxes 20+ weeks, 1.3x+ deep; 705 trades on a 3+ touch lid, 1,206 on a 2+ touch lid (open trades marked to market)
result: 3+ touch lid (2+ failed tries): 28% win, avg +0.0% (median −2.8%), 15% reached +20%, 4% +50% — no edge; more tries did not help (3 / 4 / 5+ tries: 28 / 27 / 29% win); "break above the last try" entry no better; RS 85+ and rising 150-day made it worse; the one filter that helped = former leader (all-time high 1.5x+ above): 2+ touch lid +5.2% avg, 37% win, 37% reached +20%, 16% +50% (n 327); 3+ touch +3.3% avg, 12% reached +50% (n 172); thrust windows best (former leaders, 2+ touch: 43% win)
halves: former leaders 2+ touch: +2.41R / +0.63R per trade (per-week t 2.8 / 1.1); 3+ touch: +2.09R / −0.87R
layers: []
integrated: no
source: chat (Adam: "test setups like Magnite and Unity ... two or more tries to break before but failed ... how often does it work"); tools/lid_study/run.py
---
**Idea.** Adam's box breakout: a stock tests the lid of a long box several times, fails, then closes a week above the lid (or above the
last failed try). Stop = a weekly close back inside the box.

**How it was tested.** Walk forward week by week with no look-ahead. Lid = highest level where N+ confirmed weekly swing highs of the candle
bodies sit within 5% (basewatch rule; N = 3 and, for comparison, 2). Entry at the weekly close that first closes above the lid ("lid"), or
above the highest close of the last failed attempt ("lid+last try"). Exit: weekly close back under the lid; hard stop 8% under the lid;
otherwise a weekly close under the 10-week SMA once 2+ weeks in; 26-week cap. R = entry − lid (floor 0.5 daily ADR). Split by tries,
entry type, playbook state, halves, RS 85+ with a rising 150-day, and former leader (Yahoo all-time high ≥ 1.5× the entry).

**Result.** As a plain rule it does not work: about 3 in 4 fail, usually within 3–4 weeks, and the average trade is flat. More failed
tries before the break did not improve it. It is a fat-tail setup: the edge comes from a few big winners, and it only showed up in former
leaders (deep bases far below old highs, like Unity and Magnite) and in post-thrust markets. R numbers are inflated by small risk to the lid,
so read the % returns.

**Caveats.** Two years of bars, so boxes are at most ~2 years (Unity's real 2022 box is not visible). In-sample, one test. The all-time
high comes from today's Yahoo cache. No catalyst filter (earnings turn, guidance raise), which is what Adam is picking these on.

**How it could be used.** Base watch: treat a lid breakout as a small, fat-tail bet. Favor former leaders, size small, accept that
most fail fast, and hold the winners. A catalyst-tagged version (breakout within 4 weeks of a beat-and-raise) is the next test.
