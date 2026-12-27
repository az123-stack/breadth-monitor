---
id: R-2026-12-27-breakout-day-one
title: 4% breakout as day one of 20% moves (Stockbee's claim, both directions)
date: 2026-12-27
status: doesnt          # works | doesnt | mixed | untested | process
kind: setup             # market | group | setup | stock | exit | sizing | macro | news | data | process
horizon: 5 sessions
sample: Jan 2016 - Dec 24 2026, US stocks incl. delisted, $5+ and $20M+/day; 19,676 moves of 20%+ in 5 sessions; 143,246 closes up 4%+ on higher volume
result: True but mostly arithmetic - 100% of 20% moves contain a 4%+ day, 64% open with one (ordinary days 17%), but shuffling each move's own days gives 65%. Forward, 12% of 4% days on higher volume become a 20% move counting day one, 3.9% gain another 20% from the close (similar stocks 2.9-3.4%); next 5 sessions vs similar stocks -0.07% / -0.15% before costs (t -0.8 / -1.7). Volume, wide bar, strong close, first in 20 days and 2LYNCH add nothing; 4% days in already extended stocks lag (-0.43% in both periods, t -2.6 / -2.6).
halves: 2016-Oct 2022 -0.07% / 2023-26 -0.15% before costs; extended -0.43 / -0.43
layers: [playbook_state]
integrated: no          # yes | partly | no | rejected
source: project thread Dec 27 2026 (Adam, Stockbee write-up); tools/breakout_day_one/
---
**Idea.** Stockbee: almost every 20% move in 5 days starts with a 4%+ range-expansion day, so scan for 4%+ closes on rising volume.

**How it was tested.** Rules written first (test-plan.md). Launch = lowest close before the move, day one = next session. Yardstick 1:
shuffle each move's own daily returns, keeping only orders with the same launch and finish. Yardstick 2: stocks the same day in the same
daily-range band without a 4% day. Buy the signal close (or next open), sell the 5th close; t on daily averages, Newey-West 5 lags.

**Result.** Day one vs later days of the same moves: 4%+ 60% vs 56%, higher volume 55% vs 58%, wide bar 33% vs 32%, close near the high
63% vs 56% (moves of 2+ days). The biggest day is day one in 24% of them and the last day in 50%. After a 4% day on higher volume an 8% close-to-close drop
within 5 sessions is as common (20-21%) as an 8% gain (20-21%), and both are 2-3 points above similar stocks: size, not direction.
Stop at the breakout day's low, next-open entry and buying the +4% cross intraday did not help. Stocks trading $2-20M/day: same answer.

**Caveats.** Launch is chosen with hindsight. 2023-26 has been looked at many times. Backdrop and small-stock checks were added after the
main result. Strong breadth (10-day 4% ratio 1.5+): 2LYNCH bursts averaged +0.6% in 5 sessions, but similar stocks did about as well, so
R-2026-10-11-setups-by-breadth's burst gain there may be the market backdrop rather than the breakout. No float or news filter.

**How it could be used.** 4% days as a watch list and an attention alert, not a buy signal. Skip the ones already up two days running
or 10%+ in the prior week.
