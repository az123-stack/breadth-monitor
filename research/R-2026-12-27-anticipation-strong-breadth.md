---
id: R-2026-12-27-anticipation-strong-breadth
title: Anticipation and bursts in strong breadth, rechecked on 2016 to 2026
date: 2026-12-27
status: doesnt          # works | doesnt | mixed | untested | process
kind: market            # market | group | setup | stock | exit | sizing | macro | news | data | process
horizon: 3 sessions after entry (the dashboard's own trade rule)
sample: Jan 2016 - Dec 24 2026 incl. delisted; dashboard universe ($3+) 3,082 anticipation and 25,500 burst trades on strong-breadth days, 157 strong spells
result: The Feb-Oct 2026 finding does not hold on longer data. Strong-breadth anticipation +0.03R in 2016-Oct 2022 and -0.10R in 2023-26 before costs (vs the same trade in similar stocks 0.00R, t 0.1 / -0.07R, t -2.1); $5+ / $20M+ stocks -0.01R / -0.09R. Bursts in strong breadth +0.03R / +0.06R (vs similar 0.00R / +0.04R, t 0.1 / 1.5), about zero after costs. The earlier window itself reproduces (+0.10R and +0.17R) but holds only 26-28 strong days.
halves: anticipation +0.03R / -0.10R; bursts +0.03R / +0.06R (2016-Oct 2022 / 2023-26, strong breadth)
layers: [breadth_regime, playbook_state]
integrated: no          # yes | partly | no | rejected
source: project thread Dec 27 2026 (recheck of R-2026-10-11-setups-by-breadth); tools/breakout_day_one/strongm.py
---
**Idea.** R-2026-10-11-setups-by-breadth: these setups pay only in strong breadth. Does that hold over 11 years?

**How it was tested.** Same setups, trade rules and breadth states as setups.py regime_stats (rules in test-plan-strong-markets.md).
Breadth rebuilt from the study's bars agrees with breadth.csv on 96% of 545 days; the trade code gives the same average as the
dashboard's simulator (-0.0334R on 8,732 trades). Yardstick = the same trade in other stocks that day with the same daily range.

**Result.** Anticipation in strong breadth made money in 5 of 10 years (2017, 2018, 2020, 2021, 2026; none above +0.09R). Within 25 sessions
of a breadth thrust: +0.01R / 0.00R. Bursts do a little worse in weak breadth (-0.01R / +0.02R) than in strong, but the gap is small.

**Caveats.** RS and tightness formulas are rebuilt, not copied, so the 2026 anticipation figure is +0.10R rather than +0.18R. Results are for
the 3-session exit. One of many tests on these dates.

**How it could be used.** The playbook's "Focus" verdicts lean on a short window. Proposal for Adam: show the long-history figure next to
the recent one, and treat strong breadth as a backdrop for sizing rather than proof that these two setups pay.
