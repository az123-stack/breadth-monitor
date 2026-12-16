---
id: R-2026-12-16-catalyst-map
title: Catalyst map, what is heavily in play and the stocks tied to it (shock + fade)
date: 2026-12-16
status: untested
kind: group
horizon: days; a catalyst's weight halves every 3 sessions (1.5 once quiet)
sample: rules replayed on ~280 sessions to Dec 15 2026 for how often they fire; no return test
result: Not tested for returns. Group and driver catalysts in play per day over 280 sessions: median 9, middle half 5-12, range 0-28 of 36 in the pool (heavyweight stocks extra). Dec 15 2026: 8 in play (oil, Oracle earnings, US-China trade, travel, copper, bitcoin, Nvidia, robots).
halves: n/a
layers: [catalyst_map]
integrated: partly
source: chat Dec 16 2026 (Adam: music-map.com for catalysts; "unless it's heavily in play", "less weight as time goes on", "be very ruthless"); breadth/catmap.py, data/catalyst_map.json
---
**What it does.** See breadth/catmap.py. Not a buy signal and nothing re-ranks on it.

**Choices that were calibrated by eye, not fitted.** The first version ranked themes by activity and always filled 30: Bitcoin came 30th in a
week it broke $45,000, and Nvidia wasn't on it. Two fixes: (1) a 5-session trigger next to the 1-session one, because Nvidia's slide was several -5%
days; (2) "normal day" = median move over 120 sessions instead of a 60-day standard deviation, which a few wild weeks inflate until a crash
looks ordinary. A slide still at its 20-session low fades slower.

**Whole market + time frames (same night).** Everything was measured vs SPY, so a day when the whole market fell (Dec 15) had no entry. Added a
whole-market trigger: SPY 1.75+ normal days, 1%+, 75%+ of the S&P 500 the same way = 18 of the last 250 sessions. Its cause label is read by
keyword from the evening write-up: likely, not proven. Time frames show what hit inside the window and stuck.

**Limits.** Ties are our judgement. Headlines are matched by date and keyword, so they are context, not proven causes. Heavyweight detection
needs market caps (S&P 500 + Nasdaq-100) or $2B+ a day traded. Thresholds tuned on the same year they were replayed on.

**To test.** After a catalyst fires: do its strongest-linked stocks that did NOT move yet catch up over 1-5 sessions (vs the same stocks on other
days)? Both halves, t >= 2. Kill: laggards do no better than the group.
