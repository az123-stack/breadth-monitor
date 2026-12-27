---
id: R-2026-12-27-inside-tight-range
title: Buying inside the tight range before it breaks (anticipation)
date: 2026-12-27
status: doesnt          # works | doesnt | mixed | untested | process
kind: setup             # market | group | setup | stock | exit | sizing | macro | news | data | process
horizon: 5 and 10 sessions
sample: Jan 2016 - Dec 24 2026, US stocks incl. delisted, $5+ and $20M+/day; 430,217 tight stock-days, 6,015 of them the dashboard-style Anticipation setup
result: No edge. A tight range breaks up 4% first 13% / 16% of the time and down 4% first 14% / 15% within 5 sessions; next 5 sessions vs similar stocks +0.05% / -0.18% before costs (t 0.7 / -1.2). Dashboard-style Anticipation -0.21% / -0.13% (t -0.9 / -0.5). Tight stocks have FEWER 20% gains in 5 sessions than similar stocks (0.9-1.1% vs 1.3-1.5%). Stop at the range low hit 53-62% of the time in 5 sessions; no trade version made money after costs in both periods.
halves: tight +0.05% / -0.18%; Anticipation -0.21% / -0.13% (2016-Oct 2022 / 2023-26, vs similar stocks)
layers: [playbook_state]
integrated: no          # yes | partly | no | rejected
source: project thread Dec 27 2026 (follow-up to R-2026-12-27-tight-range-breakouts); tools/breakout_day_one/inside.py
---
**Idea.** Most of a breakout's gain comes on the breakout day, so buy the quiet range before it.

**How it was tested.** Rules first (test-plan-inside-range.md). Tight = 5 sessions within 1.5 daily ranges. Buy the close or next open, sell
the 5th or 10th close; also with a stop at the range low, and a buy stop at the range high. Yardstick = stocks the same day in the same
daily-range band that are not tight. Filters: quiet volume, near the 52-week high, RS 85+, rising 50 EMA, lower third of the range, all.

**Result.** 13 versions, none with t >= 2 above zero in either period. RS 85+ looked best in 2016-22 (+0.25%, t 1.6) and reversed after (-0.23%).
Tight ranges tend to stay quiet: fewer big moves both ways. An independent recount from the bars gave the same numbers.

**Caveats.** Yardstick is matched on daily range only. No float, news or sector-heat filter, no chart judgment. Entry-day stops counted
as hit when both levels traded that day; the generous reading still loses in 2023-26. Market backdrop was not tested here.

**How it could be used.** Don't use tightness as a reason to buy. The dashboard's Anticipation list is a watch list, not a signal.
R-2026-10-11-setups-by-breadth found +0.18R for anticipation in strong breadth over a much shorter history; worth rechecking on this data.
