---
id: R-2026-11-28-lid-catalyst
title: Lid breakouts with an earnings catalyst (beat reaction in the prior 4-8 weeks)
date: 2026-11-28
status: doesnt        # works | doesnt | mixed | untested | process
kind: setup
horizon: up to 26 weeks
sample: the 705 (3+ touch) and 1,206 (2+ touch) lid trades from R-2026-11-28-lid-breakouts; 2,302 earnings-style reactions (gap >= max(3%, 1 ADR) on 2.5x volume)
result: a beat reaction in the 4 or 8 weeks before the breakout did NOT help: 3+ touch lid with a beat 21% win, avg -0.5% (n 150) vs no beat 30%, +0.1%; former leader + beat +2.7% (n 43), no better than former leaders without one; the one bright spot = beat + entry above the LAST FAILED TRY: 44% win, avg +19%, 39% reached +20%, 22% +50% (n 18, t 1.6), but 5 of its 6 big winners came in the Apr-May 2026 post-thrust window
halves: beat <= 8 wks (3+ touch): +3.4% / -3.7% avg
layers: []
integrated: no
source: chat (Adam: "run the earnings catalyst"); tools/lid_study/catalyst.py (joins onto tools/lid_study/run.py trades)
---
**Idea.** Adam picks lid breakouts that come with an earnings turn (Unity, Magnite: beat-and-raise in early November). Test whether a
recent beat makes the breakout work.

**How it was tested.** No earnings calendar history in the repo, so "beat" = the earnings-reaction proxy from breadth/earnings.py: an
up-gap of max(3%, 1 ADR) on 2.5x 50-day volume that closes up 0.5+ ADR. Joined to every lid trade: beat within 4 or 8 weeks before the
breakout week's close. Same entries and exits as R-2026-11-28-lid-breakouts.

**Result.** The catalyst alone adds nothing; if anything, breakouts right after a big gap failed slightly more (the gap already used up the
move). Only the narrow combination of a beat, then a weekly close above the last failed try's high, looked strong, and that is 18 trades
bunched in one good market (post-thrust spring 2026). Treat it as an idea to watch, not an edge.

**Caveats.** The gap-on-volume proxy is not a confirmed earnings beat (some are other news). Two years of bars, in-sample, small n for the
combination. The market regime explains most of the winners.

**How it could be used.** For U / MGNI-style trades, the stronger entry is a weekly close above the last failed try (U $52.81, MGNI
$27.39), ideally in a post-thrust market. Re-test the beat + last-try rule as new signals appear.
