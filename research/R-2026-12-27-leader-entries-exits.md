---
id: R-2026-12-27-leader-entries-exits
title: Do better entries (tight base, opening range) or exits (trailing vs fixed) rescue the leader screen?
date: 2026-12-27
status: doesnt
kind: setup
horizon: up to 126 sessions
sample: Alpaca daily bars 2016 - Dec 24 2026 incl. delisted, 5,472 leader signals 2016 - Oct 2022 and 5,670 in 2023 - 2026 (SPY over its 200-day); 5-minute bars for 50,034 stock-days
result: ENTRIES DON'T HELP - on 2016-2022 a tight-base breakout made less than buying the next open (+0.14R vs +0.21R, t -1.8, fewer trades, same 32% winners); a 30-min opening range breakout was level (+0.23R vs +0.21R, t 0.6). EXITS - letting winners run beat quick selling per trade; a stop 3 ADR under the highest close scored +0.40R vs +0.21R for the 50-day exit (t 2.05, 1 of 10 exits), but only +0.15R vs +0.09R in 2023-2026 (t 1.0) and the portfolio still made -2.4%/yr vs SPY +18.3%. Selling at +20% or after 10 days cut the average trade to +0.9% / +0.5%
halves: 3-ADR trail positive in both halves of 2016-2022, but the first half is only +0.03R
layers: []
integrated: no
source: New strategy project, Dec 27 2026; tools/entry_exit_study/
---
**Idea.** The leader screen (R-2026-12-27-explosive-moves, PR 1) failed as trades: 31% winners and the best 1% of trades made 78% of the gain.
Can a better entry cut the losers, or a better exit keep the runners?

**How it was tested.** Pool = ADR 5-10%, RS 80+, within 20% of the high, 30%+ over the 200-day, not stretched, no group filter (the sub-theme lists
date from late 2026). Baseline = next open, 2 ADR stop, exit on a close under the 50-day, 126 sessions max, 0.15% a side. Entries and exits were
changed one at a time. Pass = month-paired t of 2+ on average R and better in both halves of 2016-2022, then a second look at 2023-2026.

**Result.**
- Tight base (5-day range <= 1.5 ADR, buy over its high within 5 sessions): +2.0% a trade vs +2.7%. A stop under the base cut winners to 27%.
- Opening range (first 5-minute close over the 30-minute high, 5 sessions): 35% winners vs 32%, no reliable gain. It triggers on nearly every
  signal within 5 sessions, so it filters little. Stop at the day's low: 20% winners.
- Average trade by exit, 2016-2022: 10 days +0.5%, +20% target +0.9%, 21 days +1.7%, 3R +1.7%, +50% target +2.0%, 50-day +2.7%, 63 days +4.6%,
  3 ADR trail +5.6%, 5 ADR trail +5.9%, 126 days +6.0%, 25% trail +6.8%. The longer ones hold about 1.5 to 2 times as long, so per day of capital the gap is small.
- Trails of 2.5 and 3.5 ADR gave t 2.1 and 2.0, so 3 is not a lone spike. With the best 1% of trades capped the t falls to 1.5.

**Caveats.** Ten exits and five entries were tried, so one t of 2 is expected fairly often by luck. 2023-2026 had been studied many times before.
Portfolio results swing by up to 28 points a year with the order in which same-day signals are taken. Daily bars can't order prices inside the day: stops
count before targets. Overnight gaps went through the stop (worst trade -72%).

**How it could be used.** If a leader is bought anyway, don't sell it early into strength; trail it. No entry rule here is worth adding.
