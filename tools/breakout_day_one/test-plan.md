# 4% breakout as day one: rules, written before looking at any result (Dec 27, 2026)
Data: daily bars Jan 2016 to Dec 24 2026, US stocks, delisted included, $5+ and $20M+/day (20-day average). Periods: A = 2016 to Oct 2022, B = 2023 to 2026.
B has been looked at many times in this project, so it is a second look, not a clean test.

## 1. Do 20% moves start with a 4% day?
Moves = the project's existing list of 20%+ moves in 5 sessions or less. Launch = lowest close before the move; day one = next session.
Report: day one closed up 4%+; any 4%+ day in the move; first 4%+ day's position; day one also with volume above the prior day, range wider than each of the prior 3 days, close in top 30% of range.
Second definition: 5-session window ending the first day the 20% scan fires (close / close 5 ago >= 1.2, none in prior 20 sessions); day one = first day of that window.
Yardsticks: (a) arithmetic: shuffle each move's own daily returns, keeping only orders where launch is still the low and 20% is first reached on the last day; (b) 4%+ day rate on ordinary days of stocks with the same daily range.

## 2. Do 4% days lead to 20% moves?
Signal: close up 4%+, volume above prior day and 100k+. Outcomes: 20%+ close from the PRIOR close within 5 sessions counting day one (his count); 20%+ (and 8%+) from the signal close over the NEXT 5 sessions (what a buyer gets).
Yardstick: other eligible stocks the same day in the same daily-range band (measured the day before), without a 4%+ day.
Return: buy signal close (also next open), sell 5th close after, 0.1% cost each way. Mean, median, win rate, minus yardstick, t-stat on daily averages (Newey-West, 5 lags).
Conditions added singly, then together: range wider than each of prior 3 days; close in top 30%; not extended (not up both of the 2 prior days, and up under 10% in the prior 5 sessions); first 4% day in 20 sessions; dashboard's full 2LYNCH list (5+ of 6). Also day-one gain sized by the stock's own daily range (1.5x ADR+).
Trade version: same, with stop at the breakout day's low (fill at open if it gaps through).
Early entry version: buy as price crosses +4% (or the open if it gaps over), no knowledge of the close or volume.
A condition "works" only if its return beats the yardstick after costs with t >= 2 in BOTH periods.
