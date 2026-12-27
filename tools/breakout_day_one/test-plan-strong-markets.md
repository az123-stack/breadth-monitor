# Does Anticipation pay in strong markets? Rules written before any result (Dec 27, 2026)
Copies the earlier dashboard study (R-2026-10-11-setups-by-breadth, breadth/setups.py regime_stats), then runs it on 2016 to 2026.
- Market state on the signal day: strong = 5- and 10-day ratios of stocks up 4%+ to down 4%+ both 1.5 or more; weak = 10-day ratio under 1; mixed = the rest.
  Also: within 25 sessions of a breadth thrust (dashboard definition). Counts rebuilt from this study's bars and checked against data/breadth.csv.
- Anticipation: RS 85+, within 10% of the 52-week high, above a rising 50 EMA, daily range 4%+, 5-day range 1.5 daily ranges or less, and narrowest of 7 / inside day / quiet volume.
- Trade as in the earlier study: buy stop just above the 5-day high within 5 sessions, stop at the 5-day low, sell the 3rd close after entry. Result in R (multiples of the risk), no costs; and in % after 0.2%.
- Momentum bursts (same card): 4%+ day on higher volume with 5+ of 6 2LYNCH checks, buy the close, stop at the day's low, sell the 3rd close.
- Universe: the study's ($5+, $20M+/day) and the dashboard's ($3+, average volume rule).
- Yardstick: the same trade in every other eligible stock the same day in the same daily-range band.
- First check: the earlier study's own window (Feb to Oct 9, 2026) should give about +0.18R / +0.16R in strong markets.
- Counts as confirmed only if strong-market trades beat the yardstick with t >= 2 (daily averages, 8 lags) in both 2016 to Oct 2022 and 2023 to 2026. Also shown by year and with 2026 left out.
