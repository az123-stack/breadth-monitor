---
id: R-2026-12-05-market-health-score
title: Market Health Score (0-10) — does it time the index?
date: 2026-12-05
status: mixed
kind: market
horizon: 5 and 20 sessions
sample: 471 scored days (Jan 2025 - Dec 2026), SPY / RSP / IWM forward returns, overlapping windows
result: Describes health, does not time the index. SPY 20-day return by score: 0-2 +2.4% (52% up), 2-4 +2.5% (56%), 4-6 +0.3% (52%), 6-8 +0.4% (64%), 8-10 +1.2% (69%). Correlation with the next 20 days ≈ 0 (−0.04 SPY, −0.09 RSP, −0.06 IWM); second half negative (low scores hit washout lows that bounced). The share of up months rises with the score; the size doesn't.
halves: first half corr +0.03 (SPY), second −0.13; not stable
layers: [mhealth]
integrated: yes
source: chat Dec 5 2026 (Adam: "an all in one score of the market ... 10 super strong and healthy ... 0 terrible"); breadth/mhealth.py
---
Built as a condition gauge (header + first Breadth chart), not a signal. Eight factors on fixed scales (see the module docstring),
weights 15/15/10/15/10/10/10/15. Next test worth running: whether breakouts / Lined-up buys entered at 6+ do better than at < 4
(the question a swing trader actually needs answered), using data/decision_log.csv and the setup backtest.
