---
id: R-2026-11-29-breakout-climate
title: Breakout climate: does a crowd of lid breakouts mean they work?
date: 2026-11-29
status: mixed        # works | doesnt | mixed | untested | process
kind: market
horizon: breakouts held up to 26 weeks; SPY next 4 weeks
sample: 62 weeks (Sep 2025 – Nov 2026), 1,206 lid breakouts (2+ touch lid) from R-2026-11-28-lid-breakouts
result: the opposite of the hypothesis: weeks with the MOST breakouts (4-week count top third) had the worst breakouts: 21% win, avg -1.3%, 14% reached +20% vs 37% / +2.2% / 31% in the fewest-breakout third; same in both halves (41% vs 29% win, 32% vs 20%); a surge (4-week count 1.2x+ its 13-week average) = 19% win, avg -1.5%, SPY next 4 wks -0.6%, vs quiet weeks 35% / +1.0% / +1.4%; the share of recent breakouts still holding did not predict anything
halves: fewer vs more breakouts: H1 41% vs 29% win, H2 32% vs 20%
layers: []
integrated: no
source: chat (Adam: "track the number of these setups over time to measure market conditions"); tools/lid_study/climate.py
---
**Idea.** Count lid breakouts each week; if many stocks break out at once, maybe the environment favors them.

**How it was tested.** From the lid-study trades (no look-ahead): each Friday, new breakouts that week, the 4-week sum, its ratio to the
13-week average (surge), and the share of the previous 8 weeks' breakouts still working. Bucketed into thirds; the breakouts entered in
those weeks and SPY's next 4 weeks compared.

**Result.** A crowd of breakouts is a warning, not a green light: when many stocks pop over their lids at once, they tend to fail together
(late, bounce-chasing bursts). The best breakouts came when few were happening, which fits "leaders break out first, alone". The holding
share was noise.

**Caveats.** 62 weeks, one market cycle, overlapping trades. The universe grows a little over time (40-week warm-up), which is why the
surge ratio (vs its own 13-week average) is the cleaner version.

**How it could be used.** A "Breakout climate" line on Base watch: surge = be pickier and smaller; quiet = the lonely breakouts are the
ones to take. Re-test as weeks accumulate.

**Addendum (Nov 29, clean boxes only).** Re-run on Adam-grade boxes (base_watch `box_grade`: 52+ weeks from first lid touch, 1.35x+
deep, no close > 1.2x the lid inside, daily ADR 3–10%; 3+ touch lid): 169 trades, 27% win, avg −0.4%, 18% reached +20% (halves 38% / 17%
win). Clean boxes did NOT beat the loose set, and the count test is too thin to read: a year-long box needs a year of bars, so with two
years of data it only covers ~Dec 2025 onward (few-weeks bucket = 3 trades). Clean-box breakouts average 2.6 a week (median 1); the week of
Nov 27 had 13 (4-week 28, 1.69x its 13-week average), one of the most crowded weeks in the sample. Use the broad count as the tested gauge;
track the clean count until there is enough history.
