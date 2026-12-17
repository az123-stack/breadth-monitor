---
id: R-2026-12-17-ride5-pullback-speed
title: Riding the 5 EMA - is the pullback fast or slow, and does its speed mean anything?
date: 2026-12-17
status: mixed
kind: setup
horizon: 5 / 10 / 21 sessions
sample: peaks Mar 2025 - Dec 2026; 6,377 fast rides (8+ closes in a row over the 5 EMA, 4+ ADR gain, 21 over 50 EMA), about 240 drop dates; 2,465 slow trends as control
result: Speed doesn't matter - after a 2-ADR drop from the peak close, fast (1-2 sessions) +0.7% vs slow (6+) +0.5% over 21d vs the average stock, date-paired t 0.04. Group does - sub-theme top 30% on 60d +2.9% vs -0.3% (t 5.3, t by month 3.7). But the pullback itself added nothing over any leading-group stock on the same dates (-0.2%, t -0.2).
halves: speed -1.3 / +1.4 pts (flips); leading group +4.9 / +4.5 pts; pullback vs leading-group control -0.7 / +0.4
layers: [theme_strength, rs_fire, emaprob]
integrated: no
source: chat Dec 17 2026 (Adam - "when it's fast and riding the 5 EMA, is the pullback fast or slow and what does each mean"); tools/ride5_study/ (study.py, cuts.py, stress.py, verify.py)
---
**Idea.** Stocks normally climb slowly. When one climbs fast and rides the daily 5 EMA, is its pullback also fast, and does a fast or slow pullback
say anything about what comes next?

**How it was tested.** Common stocks $5+, $20M+/day, ADR 2%+. Drop = first close 2+ ADRs under the last peak close; speed = sessions from peak to drop
(same depth, different speed). Buy next open, hold 5 / 10 / 21 sessions, minus the average tradeable stock that day. Differences paired by date,
t also by month. Settings varied (6/3, 8/4, 10/5 closes/ADRs; drop 1.5 / 2 / 3 ADRs).

**Result.**
- Shape, same starting rule (20-day closing high, followed forward): time from peak to a 2-ADR drop is a median 5 sessions after both fast and slow climbs;
  quick drops (1-2 sessions) 21% vs 22%. Fast climbers sit higher over the 21 EMA (3.0 vs 1.9 ADRs), so fewer tag it within 10 sessions (43% vs 63%).
- Fast vs slow drop, fast rides: 5d +0.4 / +0.1, 10d +0.9 / +0.2, 21d +0.7 / +0.5 (t 1.2 / 0.7 / 0.0). Closed back over the old high within 20 sessions 39% vs 38%.
  Same answer with every setting, SPY above / below its 50-day, strong / weak breadth.
- Leading group (sub-theme top 30% on 60-day return) vs the rest, any speed: 21d +2.9% vs -0.3%, t 5.3, both halves, every setting (t 2.8 to 5.6).
  Independent recompute +3.1% vs -0.2%. Control: ANY leading-group stock on the same dates +3.0%, so the pullback is an entry, not an edge.
- Lead to watch: inside leading groups fast drops beat slow ones over 21d (paired +4.1 pts, t 1.9; +5.4, t 3.2 with a 1.5-ADR drop), but only
  +0.6 (t 0.3) with the looser 6/3 ride and +1.3 (t 0.5) with the top-20% group cut, and 5 names (BE, ALAB, AUGO, CIFR, SNDK) carry part of it (+3.4, t 1.5 without them).
- One-day slam (1.5+ ADR) vs none: -1.8 pts 21d (t -2.0) in the base setting, about 0 in all others. Drop. Volume on the way down: nothing.
  Holding vs losing the 21 EMA at the drop: nothing. Tight (under 1 ADR off) 4 sessions after losing the 5 EMA: +1.3% vs -0.8% for 3+ ADRs off, t 1.8, medians equal. Not proven.

**Caveats.** Under 2 years, mostly a bull market, today's sub-theme lists (hindsight), survivorship, no costs, about 40 cuts looked at so 1-2 "t 2" results are expected by luck.
Overlapping 21-day windows: trust the by-month t. Wide spread: middle 80% of 21-day results about -17% to +17%.

**How it could be used.** Don't grade pullbacks by speed. Keep the leading-group filter first. Re-test "fast drop inside a leading group" with 6 more months of data.
