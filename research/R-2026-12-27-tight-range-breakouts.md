---
id: R-2026-12-27-tight-range-breakouts
title: Range expansion out of a tight range, with volume expansion and catalysts
date: 2026-12-27
status: doesnt          # works | doesnt | mixed | untested | process
kind: setup             # market | group | setup | stock | exit | sizing | macro | news | data | process
horizon: 5 sessions
sample: Jan 2016 - Dec 24 2026, US stocks incl. delisted, $5+ and $20M+/day; 3,801 tight-range breakouts on 1.5x volume tested; earnings dates from Feb 2020, news May - Dec 2026 only
result: 4%+ close with range expansion from a tight 5-day range on 1.5x+ volume - 15.5% / 17.8% become a 20% move counting day one, 3.8% / 4.5% gain another 20% after (similar stocks 2.7% / 2.9%), but 8%+ drops rise as much and the 5-session return is -0.08% / +0.15% vs similar stocks before costs (t -0.3 / 0.5). No version of tight or volume passes both periods. Catalyst not needed - 70% of day ones of 20% moves had no earnings or company news found vs 76% of ordinary days; catalyst or none makes no reliable difference to returns.
halves: 2016-Oct 2022 -0.08% / 2023-26 +0.15% vs similar stocks before costs
layers: [playbook_state]
integrated: no          # yes | partly | no | rejected
source: project thread Dec 27 2026 (Adam - "expansion out of a tight range ... volume expansion ... note catalysts"); tools/breakout_day_one/
---
**Idea.** The best 4% breakouts should come out of a quiet, tight range on expanding volume, with or without a catalyst.

**How it was tested.** Rules first (test-plan-tight-range.md). Tight = the 5 prior sessions span 1.5 daily ranges or less (alternates: 10-day,
NR7 / inside day, contraction vs 60 days). Volume 1.5x / 2x / 3x the 50-day average. Same yardstick as R-2026-12-27-breakout-day-one.

**Result.** Tight 5-day range came before 8.3% of day ones vs 12.9% of ordinary days, but launch is a hindsight low, so prior dips bias
that down. Volume 1.5x+: 31% of day ones vs 15% of ordinary days. More volume means more 20% moves counting day one (2x: 20-24%, 3x: 29-37%), mostly because
day one itself is bigger; what is left after the close is no better than similar stocks. Earnings: 4.8% of day ones vs 1.4% of ordinary
days; an earnings day somewhere in 18% of moves. News sample, tight breakouts on 1.5x volume: catalyst n 122, none n 181; next 5 sessions
vs similar by day -0.45% (t -0.4) and +1.45% (t 1.0): too few to call.

**Caveats.** News is one source over 8 months; headlines sorted by keywords; "none found" is not proof of no news. No sector or theme news,
float or social media. 22 signal versions checked; 2023-26 is not a clean period. Daily bars only.

**How it could be used.** Watch-list tag only. Don't require a catalyst, and don't score one as a plus.
