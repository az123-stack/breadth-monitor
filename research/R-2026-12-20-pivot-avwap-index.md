---
id: R-2026-12-20-pivot-avwap-index
title: Pivot-anchored VWAP as an index sizing rule (ES/NQ)
date: 2026-12-20
status: doesnt
kind: sizing
horizon: weeks to months (regime)
sample: Jan 2001–Dec 2026 daily; ES, NQ (back-adjusted), SPY, QQQ; ~21-25 signals each way per market, ~7 independent bear/correction episodes
result: 20% pivots, weekly close: ES 5.3%/yr, max DD -35% vs buy-hold 6.6%/-57% and 200d MA 5.2%/-22%; NQ 9.8%/-35% vs 8.7%/-72% and 7.4%/-25%. After REDUCE signals ES +6.7% next 6m vs +4.2% normal (reduce signal points the wrong way)
halves: NQ 2001-13 9.7% vs B&H 2.5%; 2014-26 10.0% vs B&H 15.4% (edge is the dot-com bust only)
layers: []
integrated: no
source: thread "Backtest pivot-anchored VWAP strategy" (Dec 20, 2026); scripts tools/avwap_study/; write-up https://claude.ai/artifact/W5JhEZRcsceQCMXuz3jyGY
---
**Idea.** Adam: anchor VWAP to major highs and lows on index futures. Add when price reclaims the AVWAP from the major high
before a sell-off; reduce when price loses the AVWAP from the last major low (e.g. COVID-low AVWAP lost in 2022).

**How it was tested.** Pivots without hindsight: a high is major once price falls X% below it, a low once price rises X% above it
(X = 10/15/20%). Add line = AVWAP from last major high (running high in an uptrend); reduce line = AVWAP from last major low (running
low in a downtrend). Buffers: daily close, weekly close, or 0.5 ATR. Flat or half size when reduced. Next-open fills, 0.05% per switch.
ES/NQ from Yahoo continuous, back-adjusted by swapping in SPY/QQQ returns on roll days, volume smoothed around rolls.
Benchmarks: buy-and-hold, 200-day MA filter. Event study: forward 3/6/12-month returns after each ADD/REDUCE vs all periods.

**Result.** Cuts drawdown vs buy-and-hold (-57% → ~-35% on ES) but never as much as the 200d MA (-22%), and earns less than
buy-and-hold on ES/SPY. Beats both on NQ/QQQ return only because of 2000-02. Daily-close version whipsaws badly. REDUCE signals
were followed by above-normal returns in all four markets (losing an old low's AVWAP tends to happen near the bottom of a flush:
COVID Mar 20, 2020; Mar 27, 2026). ADD signals only slightly above normal. SPY vs back-adjusted ES disagreed on Nov 20, 2026
(line level depends on adjustment), so the signal is fragile to data choice.

**Caveats.** ~7 independent episodes; daily Yahoo bars; discretionary anchor picking not testable without hindsight; no taxes.

**How it could be used.** Not as a sizing rule. Possible follow-up (untested): first loss of a major-low AVWAP inside an uptrend as a
buy-the-flush zone rather than a sell signal.
