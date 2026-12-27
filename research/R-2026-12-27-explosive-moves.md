---
id: R-2026-12-27-explosive-moves
title: What drives explosive moves (+20% in 5 days, +50% in 2 months)?
date: 2026-12-27
status: mixed
kind: stock
horizon: 5 and 42 sessions
sample: Alpaca daily bars 2016 - Dec 24 2026, 7,467 US stocks incl. 2,558 that stopped trading, $5+ and $20M+/day; 19,676 fast and 6,975 big moves; factors picked 2016 - Oct 2022, checked 2023 - 2026
result: SCREEN FAILED AS A SYSTEM 2023-2026 - +0.7%/yr, -47% drawdown vs SPY +18.3% / -19%; avg trade +2.5%, median -5.4%, month-paired edge over same-ADR stocks +0.7 pts (t 0.5). Daily range (ADR) predicts size, not direction - ADR 5%+ is 16% of stock-days but 67-80% of the moves, and falls of a third are as common as gains of half. Direction edge over same-range stocks, 42d - RS 80+ near high, 30%+ over the 200-day, not stretched, top-third sub-theme +6.1 / +6.5 pts (t 3.3 / 3.3). Stretched 50%+ over the 50-day -3.1 / -8.4 pts, 4x volume day -4.3 / -8.9. A model on all price/volume factors found no more +50% movers than ADR alone (24% vs 24% of its top 20 a day) but fewer crashes (36% vs 45%)
halves: signs agree in both periods for sub-theme, 30-80% over the 200-day and every warning sign; RS 80+ alone faded (+1.3 to +0.6)
layers: [theme_strength, rs_rating, washout_thrust, ep_board]
integrated: no
source: New strategy project, Dec 27 2026 (Adam - "study stocks that make 50% plus move in less than 2 months and 20% plus in 5 days"); tools/explosive_study/
---
**Idea.** Find what stocks that explode have in common beforehand, then build a screen from it.

**How it was tested.** Every eligible stock-day scored on data up to that close, outcome = best close in the next 5 / 42 sessions. Each factor compared with
stocks in the same ADR decile on the same day. Edge = next open, hold 42 sessions, capped at +150%, minus those same-range stocks; t from monthly averages.
Factors and combinations fixed on 2016-04 to 2022-10, then run on 2023-01 to 2026-12.

**Result.**
- 81% of big moves contain a fast burst; 49% of fast bursts sit inside a big move.
- ADR over 10%: 22.5% rise 50%+, but 43.8% fall a third (2023+). ADR 5-10% is the better zone.
- Held up: sub-theme top third (+4.3 / +6.3), 30-80% over the 200-day (+2.7 / +2.2). Weaker: leader without the group (+3.1 / +1.9, t 1.65).
- Avoid: up 50% in a month (-2.8 / -5.8), 8% gap on 3x volume within 10 days (-4.0 / -7.2), just popped 20% (-2.4 / -2.4).
- Washouts (T2108 <= 20 or SPY 15%+ off its high): ADR 5%+ stocks gained in 7 of 8 episodes; the 2022 grind gave only +4%.
- News (Jul - Dec 2026 only): 44-54% of best days had a headline vs 22-27% of ordinary days.

**Caveats.** Sub-theme lists are from late 2026 and hold survivors, so that edge is overstated: point-in-time peers (10 most correlated stocks) gave about
+1 to +2 pts, t < 2. The "just popped" and peer tests were added after the check period was opened. 42-day windows overlap, so t values run high.
No costs. No float, short interest or past market cap.

**Screen backtest (same day).** ADR 5-10%, RS 80+, within 20% of the high, 30%+ over the 200-day, not stretched, sub-theme top third. Rule picked on
2016-2022 from 32 entry / stop / exit combinations plus market filters: next open, stop 2 ADR, exit on a close under the 50-day, only with SPY over its
200-day; 1% risk, max 15% a name, 0.15% cost a side. 2023-2026: 1,074 trades, +2.5% avg, 31% winners, best 1% of trades = 78% of the gain, portfolio
+0.7%/yr. With point-in-time peers instead of today's sub-themes +0.7% avg, +1.0%/yr. Buying the washout turn (T2108 back over 30) beat SPY in 4 of 11.
The factor edge above counts every stock-day, so long runs of a few names dominate it; it did not survive as trades.

**Earnings surprises (same day).** DoltHub post-no-preference/earnings (free): estimate + reported EPS 2016+, report dates 2020+; 84,746 reports matched.
Best day was an earnings day in 20% of big / 14% of fast moves (beats 7 to 1 over misses). No tradeable edge in ADR 5%+ stocks, 42d, 2020-22 / 2023-26:
big beat +0.9 / -0.2 pts, big beat + jump -2.8 / +0.8, any day within 42 sessions of a big beat +2.1 (t 2.8) / +1.3 (t 1.4; recompute +0.4).
Leader-screen trades with a recent big beat did no better in 2023-26 (+2.0% vs +3.8%). Revenue surprise and guidance not tested.

**How it could be used.** A watchlist filter and an avoid list at most. Don't use it as a signal. 
