# Market Monitor · code map (full detail)

Moved out of CLAUDE.md on Nov 7, 2026 so it isn't loaded into every session.
Read the entry for the module you're working on (grep for its file name). Add new module notes HERE, not in CLAUDE.md.

## Code map
- `breadth/config.py` settings and thresholds · `massive.py` API client
- `store.py` parquet bars in `data/bars/` (500 trading days ≈ the free plan's 2-year reach, raw; splits applied in memory),
  themes/subthemes/names loaders, TradingView exchange map
- `update.py` entry point: `python -m breadth.update [--rebuild-only] [--backfill-days N] [--extend-history]`
- `metrics.py` breadth metrics, regime classifier, chart events. New highs/lows (Oct 12): `nh`, `nl`, `nhnl`, `nh10`, `nl10`
  (liquid stocks with a year of history; high above every prior-year high), `near_hi` / `pct_near` / `pct_near10` (close within
  3% of the 52-week high), `spy_off_hi` (SPY bars passed as `bench`). Need 252 sessions of bars, so `merge` keeps stored values
  when a fresh one is blank. Events: "narrowing" (SPY within 1% of its high, pct_near10 ≤ 60% of its 60-day max, 3 days) and
  "highs_lead" (nh10 > nl10 for 3 days after nl10 led 15 of 20).
  Dollar flow (Oct 14): `dv_up` / `dv_dn` ($B of close × volume in rising / falling universe stocks $3+), `dv_net`, `dv_net5`, `dn_share`
  (% in falling), `dn_share10`, `dv_rel` (total $ vol ÷ prior 50-day avg); full ~2-year history from stored bars (median dn_share 47%);
  Breadth tab "Money in or out" tile row (≥ 60% leaving / ≤ 40% coming in), "Money in or out" chart (net $ bars + 10-day avg + dashed 20-day avg;
  legend buttons toggle each line, `MONEY_LINES`, remembered in localStorage "moneyLines"), table
  columns "$ in falling" and "Net $". Breadth tab: 4 tiles, two charts (highs/lows chart has an
  orange net line = nh10 − nl10 on the same mirrored scale), table columns.
  First look (Nov 2025–Sep 2026, ~210 days): high pct_near was followed by weaker SPY 20-day returns (corr −0.39, top quartile
  −0.4% vs bottom +3.3%); SPY-near-high divergence days −0.4% vs +1.2% (n 12). Context, not a timing signal.
  Volume tilt (Oct 17, `vtilt.py`, imbalance study): `vt_up` / `vt_dn` = median volume ÷ own 50-day avg of universe stocks ($3+, 100k avg
  vol, $5M+/day) that moved > 0.5σ (own 20-day vol) up / down; `vtilt10` = 100 × 10-day avg of log(vt_up ÷ vt_dn). `DATA.themes.vtilt`
  (date, v, pct, tier low ≤ 20th pct / high ≥ 80th, post = within `TILT_WINDOW` 25 sessions of a major thrust/follow-through, since,
  bt = SPY next open → 21 sessions by post/other × tier, recomputed each build, `post_dates`); Breadth tab tile row (`tiltTiles`,
  verdict Buyers pressing / Sellers gone (low, post-thrust) / Buyers tiring (low, no thrust) / Balanced) + chart (`chartTilt`).
  Study (Oct 2024–Oct 2026): up-volume % = dn_share (dropped); 90% days 4 in 2 yrs; "ease" (square-root impact) and dollar-weighted
  close-in-range: no edge. Tilt: low outside thrust windows SPY −4.2% next 21, up 14% (n 29); low post-thrust +2.4%, 73% (n 51);
  high +2.2–2.5% (68–88%); all days +1.3%, 68%. Extra info beyond ratio10/dn_share10/T2108 (residual IC ≈ 0.2–0.3). ~4 episodes per side.
  Thrust "unconfirmed" (Oct 17, EXPERIMENTAL, tile wording only; `vtilt.unconfirmed`, `TILT_UNCONFIRM_SHARE` 70): latest thrust's next 1–2
  sessions put ≥ 70% of $ volume in falling stocks → tilt verdict "Unclear: thrust not confirmed", context tile "Unconfirmed". Only 2 cases
  (Apr 9 2025 → 91% next day, still worked; Oct 15 2026 → 71%). Playbook / thrust_window unchanged.
  Who won the close (Oct 17): `clv_all` ($-weighted close location in the day's range, same stock filter as tilt), `absorb` (% of stocks
  down 1%+ closing in the top half), `fade` (% of stocks up 1%+ closing in the bottom half); Breadth tab `closeTiles` (verdict by clv_all
  percentile ≥ 80 buyers / ≤ 20 sellers / split). Test (Oct 2024–Oct 2026, SPY next open → 5/10/21): IC ≈ 0 for clv, absorb, fade, both
  halves; 5-day absorb +0.12 (2nd half −0.02); heavy days (dn_share ≥ 65) absorb ≥ 20% +2.1% SPY10 (n 12) vs < 8% +1.1% (n 38), all +0.5%.
  Descriptive only — labeled "no forward edge found". Oct 16, 2026: clv −0.41 (6th pct), absorb 1.8% (2nd pct); Oct 15 absorb 47% (98th).
  Hidden buying (FINRA, Oct 17, EXPERIMENTAL; `finra.py`, card R-2026-10-17-order-flow-proxies): free FINRA daily short sale volume
  (cdn.finra.org/equity/regsho/daily/CNMSshvolYYYYMMDD.txt, off-exchange trades, from Aug 2018, posted ~6 PM ET; Claude's sandbox can't
  reach it — `fetch` returns UNREACHABLE and the loop stops; GitHub Actions can) = raw input of SqueezeMetrics' DIX. Per ticker (liquid
  universe + SPY/QQQ/IWM) in `data/finra/YYYY-MM.parquet` (~19 MB / 2 yrs); `aggregate` → `data/finra_daily.csv` (sr_all, sr_spx, sr_ndx =
  $-weighted short share; srm_all median stock; offx_all off-exchange share of volume; sr_SPY/QQQ/IWM). Backfill: `.github/workflows/finra.yml`
  (input recent 0 = all missing days). update.py tops up the last 7 days (`LEVELS_ENABLED`) and `finra.build` → `DATA.themes.dix`
  (s5 = S&P 500 5-day share, norm = 120-day avg, dev = s5 − norm in pts, tier low/high = bottom/top 20% of dev, m5 median stock, bt = SPY
  next open → 21 by tier) → Breadth tab `dixTiles` (verdict, S&P share vs normal, typical stock + divergence note, what happened next).
  Test (486 days): detrended S&P 5-day IC +0.26 vs SPY 21d (halves +0.34/+0.19), residual vs ratio10/dn_share/T2108/vtilt +0.25; top
  fifth +3.1% (88% up) vs bottom +0.7%, all +1.4%; raw levels drift (2nd half +0.08); 60-day z weak; same-day link to SPY ≈ 0;
  offx and ETF shares noise. WATCH. Oct 16, 2026: S&P 44.2% vs normal 45.2% (35th pct), median stock 82nd pct.
- `themes.py` sheet port: theme Score /8, rotation, setup score, long/short pulse, ranks, payload
- `strength.py` v2: RS Rating, RS-line ★/⚑ flags, tightness, Theme Strength
- `setups.py` momentum bursts (2LYNCH), anticipation, episodic pivots, regime trade stats
- `leaders.py` Leaders ranking → `DATA.themes.leaders`; Setups tab "Leaders" panel (Top 10 / One per group), recomputed live in the browser by `leadersJS`
- `tradesetups.py` Trade Setups tab: ATH Magnet, Round Number Magnet, Leader Pullback, Rotation Rookie, Qullamaggie Flag, Minervini VCP (top 5 each by Leaders score;
  Q-Flag by flag tightness, VCP by contraction;
  "setups hit" angles, magnet levels) → `DATA.themes.trade_setups`; backtest of every setup + confluence → `DATA.themes.trade_bt`
- `review.py` "⚑ Review setups" flag (header button + card on Trade Setups) → `DATA.themes.setup_review`; checks regime change
  (3+ sessions vs baseline), setup dry 3 sessions, slump ≤ −0.15R over last 30 sessions (n ≥ 10), 3+ new top-5 themes, 30+ days.
  Baseline `data/setups_review.json`; daily counts `data/setup_counts.csv`.
  **When Adam says "review my trade setups"**: read the reasons in `setup_review`, the backtest by regime (`trade_bt`),
  propose adds/drops/retunes, build them, then run `python -m breadth.review --mark-reviewed --note "..."` and rebuild.
- `playbook.py` "Today's playbook" card at the top of Trade Setups → `DATA.themes.playbook`: state = post-thrust (25 sessions
  after a major Breadth thrust / Follow-through, `metrics.thrust_window`) else breadth regime; ranks all setup types
  (Trade Setups incl. Box Retest + bursts, anticipation, EPs) by backtested avg R in that state: Focus ≥ +0.15R, Selective ≥ 0, Avoid < 0,
  Unproven n < 15; shows the "if a thrust comes" ranking too. Setup cards follow the playbook order.
  The review flag also fires (⚡) the morning a major thrust prints, with the post-thrust playbook in the reason.
- Top 2 trades (`playbook.picks`, card at the top of Trade Setups): top 5 of each Focus setup (+ Selective if < 2
  actionable), keep ACTIONABLE ones (flag/VCP trigger within 1 ADR of close, `ACTIONABLE_ADR`; others buy next open),
  highest RS, ties on 60-day gain, one per sub-theme; the rest go to `pick_watch`. Replay (`trade_bt.pick_replay`) trades
  it the same way (next-session entry, trigger fills, 5-session hold, no stop) vs the average actionable candidate.
- Pick context re-rank (Oct 15; `playbook.context_fn` / `rerank`, called in update.py right after `rotation.build`, before the ledger
  records the picks): candidates are ranked by group context first, then RS / 60-day gain: +1 sub-theme ignited in the last 20 sessions
  with leaders (`ignition.recent` / rows); during an outflow episode (5-day avg `dn_share` ≥ 55%) +1 sold-hardest fifth and −1 held-up
  fifth over 5 sessions (`story.baskets`). Picks carry `ctx`, `ctx_notes` (appended to `why`); `playbook.context` = info + rule.
  Study (`tools/picks_context/`: capture.py wraps `TS.backtest(signals=True)` during a rebuild → signals.pkl; test.py, picks.py; 5,394
  signals Mar 2025–Oct 2026, actionable 5-session result): ignited 20d +1.90% vs +1.06% (t 2.4, halves +0.8/+0.9), + leaders +1.95% vs
  +1.10%; in outflow episodes sold-hardest group +6.5% vs +1.2% (n 47, t 2.6, both halves), held-up +0.6% vs +2.3% (t −2.6, both halves);
  money-flow tiers / flow > 0.25 / warming / group breadth: no consistent edge. Top-2 replay +1.96% a pick vs +1.66% RS-only (halves
  +2.07/+1.83 vs +2.06/+1.13; weak breadth +2.02% vs +0.52%). `trade_bt.pick_replay` still replays the old RS-only rule.
- Pick scoreboard (`ledger.py` → `data/pick_ledger.csv`, `DATA.themes.scoreboard`): logs picks each morning; next session
  entry (open, or trigger → may be "no fill"), stop 1 ADR / entry-day low (flag) / VCP stop, exit close 5 sessions later.
  Scores `ret` (with stop), `ret_nostop`, and `cand_ret` (avg candidate, next open, 5 sessions). Research export:
  `TS.backtest(..., signals=True)` returns per-signal features incl. `trig_adr`, `filled`, `fwd_next`.
- Conviction tags (`tradesetups.TAGS`, row/pick `tags`): ⚑ RS ahead, ★ RS high, RS 99, RS riser, burst, coil, top-10 market,
  top-2 theme, top-3 sub-theme, HTF; warnings EP/news, bottom-2 theme. `trade_bt.tag_stats` = each tag's 5-day result
  with vs without on past setup signals (actionable trading); t ≥ 2 → green outline "adds edge", t ≤ −2 → red. As of Oct 11 none ≥ 2.
- Whole-market leaders (`lists.strongest`, Setups tab Leaders → "Any theme"): all US stocks $10+, $20M+/day, RS ≥ 90,
  60% RS + 40% closeness to high, no theme weighting (catches lone runners like MRNA).
  "Mega caps" chip (Oct 15, `lists.mega`): every universe stock with Google market cap ≥ `config.MEGA_CAP` ($200B, from
  `data/close_snapshot.csv` via `strength.mega_caps`), same score, no RS floor, all shown (~60), Mkt cap column. ADRs (TSM) not in universe.
- `levels.py` all-time highs and old monthly peaks from Yahoo (free; Massive free plan only reaches ~2 years), cached in
  `data/levels.json`, fetched in the daily run for new/stale tickers (`config.LEVELS_ENABLED`; tests switch it off)
- `kq.py` KQ breakout screen → `DATA.kq` (Basing / Extended / Not this setup or failing a rule); "⬇ KQ list" button exports it to TradingView
- `washout.py` (Oct 16) Washout thrust card on the Breadth tab → `DATA.themes.washout`. Classifies each dashboard thrust
  (metrics.events kind "thrust") as deep (SPY ≥ 8% below its 60-day high within 15 sessions AND T2108 ≤ 25 within 10) or shallow;
  for ~21 sessions after a deep one it lists the 30 RS ≥ 80 stocks ($5+, $20M+/day) with the highest 60-day beta to SPY and tracks
  them from the next open. Settings `WASHOUT_*` in config.py. Evidence (connector study): deep Apr 9 2025 +26%, Mar 31 2026 +34%
  vs all stocks +9%/+8%; four shallow thrusts +3.5% avg vs +2.1%. No group/hub led rebounds (lead-lag ≈ 0); plain RS lagged in
  thrust windows. Only 2 deep events: experimental.
- `intraday.py` Intraday tab config → `DATA.intraday` (index members + sectors from `data/index_members.csv`, pulse symbols,
  sector ETFs, the tracker's volume curve, day-type thresholds). The tab itself is browser-only (`renderIntraday`):
  market pulse (indexes, RSP−SPY, IWM−SPY, VIX, bonds, dollar, gold, oil, BTC, sector ETFs) · who's moving the index
  (SPX/NDX contribution = prior-close Google market cap weight × change, by stock and sector, day type Broad/Narrow/Mixed)
  · live 4% breadth on theme stocks with volume pacing · theme/sub-theme heat · in play (paced relative volume, gaps,
  gap-and-go vs fading) · second-half movers (`lateMoversCard`: since 10:00 / 11:00 from the sheet's at10/at11 columns; chips for
  anchor, + Russell 2000, sort by move / move in ADRs / volume since vs normal (vol − anchor vol ÷ 50d avg × curve share); "catching
  a bid" = up 1%+ since and beating SPY, "losing it" = down 1%+ and lagging; pattern red→green / extending / new mover; sub-theme
  and theme averages since the anchor; $5+, $5M+ avg $ vol; warns when the freeze ran 15+ min late) · your trades live (picks, setup rows, triggers/ATH, open scoreboard trades vs stops).
  Russell 2000 option in "Who's moving the index" (Oct 13): iShares and Vanguard block scripted downloads from GitHub (tested),
  so Adam downloads the IWM "Detailed Holdings" CSV and Claude imports it: `python -m breadth.russell FILE` → `data/russell2000.csv`
  (ticker, mv = market value, sector, Google exchange prefix, asof). Each build `russell.weights(adjusted)` moves every weight by the
  price change since the file date (`intraday.set_bars`); payload `members.R2K`, `r2k_weights`, `r2k_asof`, `r2k_wdate`; card shows
  "IWM actual" vs reconstruction, no rel. volume. Re-upload caution on the card at 45 days (`russell.STALE_DAYS`, red at 75) — when
  Adam sends a new file, import it, rebuild, commit. Russell rebalances June + December. Sheet rows for R2K-only names carry index = 2
  and symbol `EXCH:TICKER` (price, closeyest, volume only), so the sheet is ~2,970 rows; formulas run to row 3600.
  Thrust watch (top of Intraday, `thrustWatchCard`) ← `intraday.thrust_watch` → `DATA.themes.thrust_watch`: live list = theme
  stocks + S&P 500 + Nasdaq-100 ∩ universe (~1,027); price-only up 4%+ ($3+) count vs its own 40-day avg: "thrust pace" ≥ 2.5×,
  "getting close" ≥ 2.0×; whole-market estimate = live × median ratio (~2.6); setup = washout in last 10 sessions (same rule as
  the thrust event); highs−lows backdrop. Calibration (Mar 2025–Oct 2026): corr 0.91 with the official count; 2.5× caught 10/13
  thrust-level days (2.0×: 11/13), 10 near-miss false alarms. Official signal still prints next morning.
- `premarket.py` + `.github/workflows/premarket.yml` → `docs/premarket.json` → **Pre-market tab** (`renderPremarket`, Oct 14): Yahoo
  `v7/finance/spark` (20 symbols/call, 150 calls ≈ 45 s) for every live-sheet symbol + futures/macro (ES, NQ, RTY, YM, CL, NG, GC, SI,
  HG, ZN, ^TNX, DXY, BTC, ETH); row = [pre price, prev close, volume (always 0: Yahoo reports no pre-market volume), last trade
  HH:MM, active 5-min pre-market bars]. Previous close: before the open Yahoo's `chartPreviousClose` is the close TWO sessions back (Oct 14 bug: every
  change included yesterday's move), so `parse` uses `regularMarketPrice` while `regularMarketTime` is before today's regular start;
  the page also cross-checks against Google (pre-open Google price = last close) and prefers it when they differ > 0.3%.
  User-Agent must be the plain "Mozilla/5.0 (breadth-monitor)" — a browser-looking UA gets 429
  on every call from GitHub runners. 4-min budget, `diag` in the JSON records HTTP statuses. Workflow loops every 10 min until 9:31
  ET, committing each snapshot (hourly crons 07:07–13:07 UTC Mon–Fri because GitHub fires them hours late — Oct 2026 they started after the open; waits until 4 AM ET, 5 h cap per run; the 5:48 AM Claude task dispatches it as backup). Page reads
  `premarket.json` from Pages every 2 min; `pmRows()` turns it into live-sheet-shaped rows (market cap = Google shares × pre price,
  ^SPX/^NDX = ES/NQ futures) and sets `ROWS_OVERRIDE` so the shared cards (`indexMoversCard`, `themeHeatCard`, `yourTradesCard`, also
  used by Intraday) read pre-market prices through `liveRow`. Cards: morning read (plain-English bullets), futures/macro/ETFs/sectors,
  what's moving the index, gap breadth on theme stocks, theme gaps, gappers (steady trading = 6+ active bars and a trade within 30
  min; $5+, $5M+ avg $ vol; gap in ADRs), possible EPs (8%+ gap, steady trading), your trades vs pre-market.
- `macro.py` Macro drivers strip → `DATA.macro`: Yahoo daily closes (CL, BZ, RB, HO, NG, GC, SI, HG futures, ^TNX, DX-Y.NYB, ^VIX,
  BTC-USD) fetched in the daily run (gated by `config.LEVELS_ENABLED`), cached in `data/macro.json`; derived 3-2-1 crack
  spread (2·RB·42 + HO·42 − 3·CL)/3 $/bbl; missing/stale (> 6 days behind our bars) series fall back to an ETF in our bars
  (USO, UNG, GLD, SLV, CPER, IBIT) or are dropped. Each tile lists the sub-themes it drives with their Strength.
  Compact strip on Breadth, full strip on the Rotation tab. Yahoo is blocked in Claude's sandbox: local rebuilds show ETF tiles.
- `rotation.py` Rotation trade ideas → `DATA.themes.rotation` (top card on the Rotation tab, `rotationIdeasCard`): equal-weight
  sub-theme index (4+ stocks) vs SPY. "Leading & accelerating" = line above a rising 20-day avg, within 3% of its 60-day high,
  top 20% of groups on 20-day relative move → ideas (max 6; a leading group with corr ≥ 0.8 to a chosen one joins it as "with");
  why-bullets (20-day vs SPY + rank, trend, Strength Δ20, % above 21 EMA, closest cousin, macro driver 1M); stocks $10+, ADR ≥ 3,
  above 21 EMA, RS ≥ 70, sorted by ADRs above the 21 EMA (near ≤ 1, fair ≤ 2.5, extended); buy above 5-day high, stop 1 ADR.
  Avoid = near 60-day relative low and falling; Turning = fresh cross (watch only). `bt` = next-10-session edge vs the average
  group by breadth regime, recomputed each build; banner = Act (current-regime t ≥ 2) or Watch.
  Findings (Feb 2025–Sep 2026): leading & accelerating +1.0% (t 3.1), strong breadth +2.2% (t 3.55, 62% win), mixed +0.3% (n.s.);
  fresh crosses no edge (−0.8% in strong, t −2.2); avoid list −0.4% (t −2.3), mixed −1.0% (t −3.4). Inside a leading group the
  member closest to its 60-day high lagged the group (t −2.0); nearest the 21 EMA slightly better (n.s.).
- `hve.py` Record volume card on Trade Setups (`hveCard`) → `DATA.themes.hve` (computed inside `strength.build_v2`): stocks
  (universe + theme tickers, $5+, $20M+ traded) whose volume beat every earlier day in our stored history (250+ sessions
  needed) in the last 5 sessions, one row per stock (latest record day, `also` = other record days), with day/date, × 50-day
  avg, × old record, move, close location, gap, record-day high/low, since, RS, $ traded; > 25 records on a day = index/expiry
  flag. "Ever" check: daily run fetches Yahoo full daily history for candidates (cached `data/hve_ever.json` as monthly max
  volume, refreshed after 30 days) → "Ever" / "2-yr" (bigger day before our window) / "2-yr*" (unchecked). Shown as a WARNING:
  up days on record volume lagged SPY (~−5% over 10 sessions, 37% beat SPY, t −2.5; −4% within 3; worse in strong/weak
  breadth; RS 85+ no better). One-off test: later re-break of the record-day high −1.2% vs SPY, pullbacks holding its low −0.7%.
  Table headers sort (`sortable`, state `UI.hve.sort`); card "⬇ TradingView" exports the rows shown in their current order;
  header "⬇ Trade Setups" adds "Record volume - up days (warning list)" and "- down days" sections; tickers are in `themes.tv`.
  Profile tags (`hve.profile`, `hve.short_status`, from the Oct 12 study): spike (gap ≥ 10%, day ≥ +20%, × avg > 20 or > 2.2× old
  record) → "Spike · short watch" with liquidity tag (thin < $5M / mid / liquid ≥ $25M avg $ vol) and status: wait (before day 3),
  watching (short below record-day low or a 3-day low), triggered (entry, stop = post-pop peak or 4-day high, % to stop, price
  since); pullback (liquid, ADR ≤ 10, 3–10% off 52-wk high) → "Pullback · watch"; other / down. Profile filter chips; Trade
  Setups download adds "short watch (turn triggered)" and "(spike, waiting)".
- Money flow card (top of Rotation, `moneyFlowCard`) → `rotation.flow`: Relative Rotation Graph per sub-theme (x = 100 × group/SPY ÷
  its 50-day avg, EMA5; y = 100 × x ÷ x 10 sessions ago; 15-session tails) + volume flow (10-session up-day minus down-day
  dollar volume ÷ total). Tiers: confirmed (leading & accelerating, or Leading quadrant 10/15 sessions + volume flow > 0.15),
  steady (Leading 10/15), new (entered Leading within 5 sessions), fading, bouncing (Improving), outflow (Lagging or x < 100 with
  flow < −0.15). Evidence per tier × regime recomputed each build. Findings: confirmed +0.8% vs avg group (t 2.9), strong +1.8%
  (t 3.4); steady mixed +1.0% (t 1.9); new ≈ 0; outflow −0.5% (t −2.5); bouncing −0.5% (t −2.4), strong −1.6%; weak breadth
  breaks the inflow tiers; volume flow alone ≈ 0. Lookup box maps a ticker (`stock_group`) or group name to its tier.
- "Where's the money going · today" (`moneyTodayCard`, Oct 14; top of the Rotation tab only — removed from Intraday Oct 15 at Adam's request): live from the
  Google Sheet, per sub-theme / theme (chips, 3+ stocks): avg change, vs SPY, up/n, paced relative $ volume, net $ flow = Σ dollar
  volume × sign(change) ($M/$B), flow × avg day (÷ group's 50-day avg $ volume), trend into today = `rotation.flow` tier at the last
  close, read (still being bought / fresh buying / leader being sold / still being sold). Bullets: leaving (top 4 net outflow), going
  into (top 4 net inflow), risk-on/off (avg XLU/XLP/XLV/XLRE vs XLK/SMH/XLY/XLC), IWM−SPY, RSP−SPY, groups up, leaders being sold.
  Whole-market block on top (`thrust_watch.dollar` from `intraday.dollar_flow`): share of the day's dollar volume in falling stocks on
  the ~1,027-stock live list, percentile vs ~2 years (sorted `hist`), last 10 sessions as mini bars, haven moves (TLT, UUP, GLD, VIX),
  and SPY next 5/10 sessions after similar days (bins: ≥ 80%, 70–80%, ≤ 20%, 20–30% falling). Calibration Oct 2024–Oct 2026: median
  47%; ≥ 70% days (n 35) SPY +1.3% next 5 sessions, up 83% (all days +0.3%, 58%); ≥ 80% (n 26) +0.7%, 65%. Not a buy signal.
  Oct 14, 2026: ≈ 73% in falling stocks (theme stocks alone 83.5%, ~95th percentile), TLT +0.7%, UUP +0.3%, GLD −1.5%, VIX +10.5%.
  Two-step layout (Oct 14): Step 1 verdict from the whole-market share in falling stocks (≥ 60% "money is leaving", ≤ 40% "coming in",
  else "mixed: rotating") with net $ today and 5 sessions (`dollar.last` third field = net $B); Step 2 always shows both tables, "Money coming in"
  then "Money going out" (Adam prefers both visible); on leaving days the inflow table is labeled as relative strength, not new money.
  Window chips (Oct 16): Today (live, above) / 3 / 5 / 15 / 30 / 90 days (`MT.win`, remembered in localStorage "moneyWin"; `moneyWindowBody`):
  official closes from `rotation.mhist` (`money_hist`: per sub-theme and theme with 3+ stocks, last 90 sessions of net $ flow $M, total $
  volume $M, equal-weight return bp; plus SPY bp; ETFs excluded) → change, vs SPY, stocks up over the window (stock d3/d5/d15/d30/d90), up
  days, $ volume vs 50-day avg × N, net $ flow, flow × avg day, tier, read; whole-market share/net from breadth rows dv_up/dv_dn.
  Oct 14 read: out of AI infra (Neoclouds −11.6% on 2.4× volume, custom silicon, AI servers, optical, hyperscalers, memory, quantum,
  BTC miners, SMR) into large-cap pharma, defense primes, biotech, managed care, oil majors, utilities; 16 of 102 groups up.
- Rotation tab (browser-only rendering): ideas card · pair chart (`pairCard`: two groups' equal-weight index, ratio and
  its 20-day avg; group rows carry `px`, 180 sessions, dates `themes.px_dates`; guided suggestions: `STARTER_PAIRS` (14 curated
  pairs, each with what a rising/falling ratio means; edit in template.html) and "Cousins pulling apart" (correlation of daily
  moves ≥ 0.7 over 120 sessions, 4+ stocks each, biggest 20-session ratio split, each group once); the chart header gives the
  verdict vs the 20-day average, the last crossing, and the pair's correlation in plain words) · theme timeline heatmap (`timelineCard`: rows carry `s_hist` = Strength for
  `themes.timeline_dates`, 90 sessions; ranks computed in the browser).
- Strength history uses `strength.group_inputs_many` (numpy, identical numbers to `group_inputs`, tested), which made
  the 90-day history cheaper than the old 30-day loop.
- Pick scorecard: `ledger.summary(..., history)` adds `card` (by setup, by playbook state on the pick date, by rank/month,
  results in R = ret ÷ risk to stop, risk floored at 0.3 ADR; `risk` column in the ledger) and `trade_bt.pick_replay.breakdown`
  (replayed #1 pick by setup / state / month + cumulative edge curve) fills the card until live picks close.
- Click-to-sort (Oct 14): every `.panel table` header sorts (generic delegated handler: `cellVal` parses numbers incl. %, ×, $, K/M/B,
  HH:MM, "Oct 13"-style dates, `data-v` overrides; first click = biggest / newest first, text A–Z). Choice kept in `AUTOSORT` keyed by
  section title + sub-heading + headers and re-applied by `reapplySorts` after every render/live refresh. Tables built with
  `sortable()` (data-driven sort) carry `data-own-sort` and are skipped. Tables with colspan rows aren't sorted.
- **Read-out tab** (Oct 14; default landing tab, `renderReadout`, `roPhase`): three `<details>` cards, the current one first and open
  (open/closed choice kept in `UIRO` until the phase changes). Phases (ET): pre 4:00–9:30 weekdays, live 9:30–16:00, post 16:00 →
  next weekday 4:00 (Adam: post-market read-out at the close from Google prices; official Massive data is used the next morning in
  pre-market). Pre = official close (`roMarket`: regime, breadth, money, thrust setup, playbook Focus/Avoid, recent signals, review
  flag) + Yahoo snapshot (`roOvernight`, via `pmRows`/`ROWS_OVERRIDE`) + plan (`roTrades("pre")`: picks vs trigger, setups through pivot,
  open scoreboard trades vs stop) + groups (`roGroups`: ignitions with grade, Day-1 follow-through, warming). Live/post (Google,
  `liveActive`) = `roLiveMarket` (indexes, day type, money share + top in/out sub-themes, thrust gauge, havens), trades, live groups
  (`liveIgnition`/`liveDay1`, near-misses), `roLate` (since 10/11), and post adds "For tomorrow". Without a newer Google session the
  post card shows the official recap of the last session. Every card ends with `roBoard`: top 8 sub-themes by Strength with rank move
  (live: vs last close via `LIVE_T`; official: vs 5 sessions ago from `s_hist`), hottest, top-10 ins/outs, climbers/slippers, best
  stocks (Leaders score, one per sub-theme), strongest anywhere (`lists.strongest`), new top-10 stocks (live) / RS jumpers (official).
  `dn_share` in breadth rows is in percent (`roDs` converts). Links (`data-go`) switch tabs.
  Oct 15: schedule strip on top (`roSchedule`, `RO_SCHED`: official data ~12:15–1 AM, pre-market quotes ~6–9:30, morning chapter
  ~8:00, live 9:30–4, post read-out 4:00, after-close chapter ~5:00; "Next:" line + last chapter). "What's driving the S&P 500" by
  sub-theme in every card (`roContrib`): columns last close (`intraday.prev_contrib` from data/close_snapshot.csv, used when its date =
  the official date) · pre-market (today's premarket.json via `pmRows`) · now / today's close (live), top 4 up / down in bp, plus a
  one-line "leadership changed / still" read. Pre-market + Intraday "who's moving the index" cards: Group by Sector / Sub-theme chips
  (`ID.grp`, `groupContrib`; stocks outside every sub-theme → "Other · <sector>"; `intraday.sub_of` from subthemes.csv covers the
  index names not in the theme stock list; 245 of 503 S&P names have a sub-theme).
- **The story** (Oct 15; `breadth/story.py`, `story_guide.md`, top of the Read-out tab `storyCard`): scenario tracker A "money keeps
  leaving" (latest share of $ volume in falling stocks ≥ 60%) / B "comes back" (≤ 40% after an outflow episode = 5-day avg ≥ 55% or 2+
  days ≥ 60% within 10 sessions) / W paused; Python `scenario()` and browser `storyState()` must stay identical (same for `baskets` /
  `storyBaskets`: bottom / top 20% of sub-themes by `vs_d5` = sold hardest / held up; 60-day-leader proxy = top 20% Strength 10 sessions
  ago). Signals chips, "where it's going today" (sold vs held basket live), playbooks per branch with the comeback-study evidence.
  Chapters in `docs/story.json` (page fetches from Pages every 10 min; `mdLite` renders **bold** / bullets), written by two Claude
  scheduled tasks: "Market Monitor story · morning" (7:52 AM ET Mon–Fri since Oct 16 so it lands by 8:00 ET / 5:00 PT, before 8:30 data releases; `--slot am`: official close + pre-market) and "· after the close"
  (4:50 PM ET Mon–Fri, `--slot pm`: `data/close_snapshot.csv` saved by `.github/workflows/close.yml` at 4:25 PM ET from the Google Sheet;
  the task dispatches that workflow if the snapshot is stale). Each run: clone, `python3 -m breadth.story facts --slot X` (stdlib only),
  write per `story_guide.md` (incl. "Why it's moving": WebSearch the catalyst for each group on the fact sheet's WHY research list, classify catalyst / rotation / sympathy / unexplained, inline source links rendered by `mdLite`; plus a "How markets work" teaching point tied to the day, a new pattern each chapter), `python3 -m breadth.story publish --slot X --title ... --branch ... --file ch.md --push` (commits only
  docs/story.json via `gh api` PUT). First chapter (Oct 14 pm, "The AI money is leaving") written by hand.
  Data days (Oct 16): the morning task checks the economic calendar; market-moving releases (CPI, PPI, PCE, payrolls, retail sales, GDP,
  ISM, JOLTS, FOMC, Fed Chair) open the chapter with a "**Data today:**" line and are saved on the chapter as `events` [{time, name, why}]
  (`publish --events-file`, workflow input `events_b64`). Read-out shows them in a banner on top (`dataBanner`). A third scheduled task
  "Market Monitor · data card" (8:44 AM ET Mon–Fri) writes slot `data` only when an 8:30 release came out: `facts --slot data` = today's
  events + futures/yields/dollar/ETF moves vs last close and vs the last pre-market snapshot before 8:30 (`_pm_before`, from the commit
  history of docs/premarket.json via gh REST). `dataCard` renders it above the story card; data cards are kept out of the chapter list.
  Chapter order within a day: am, data, pm (`SLOT_ORDER`).
  IN PLAY (Oct 22, Adam: "tell me where the extra edge is today"): `story.in_play(T, PM, catalysts)` (stdlib) → am fact sheet block "IN PLAY
  candidates": stocks gapping ≥ 4% and ≥ 1.5 ADR on steady pre-market trading (6+ active bars, $5+, $20M+/day when known) or Adam's names
  moving 2%+, scored by stacked reasons (gap, possible EP ≥ 8% liquid, RS 85+, its sub-theme gapping the same way ≥ 1%, on picks / pick
  watch / Trade Setups top 5 / SoW prime-breakout-pop-nuzzle, earnings date from catalysts.json for the card date, catalyst-agent strong/real
  read) minus warnings (red flags, record-volume up day, 30%+ below the 52-wk high); groups gapping ≥ 1% with ≥ 60% of members the same
  way (+ fresh ignition / Day 1, top-10 Strength); Adam's names in pre-market. `INPLAY` settings. story_guide.md "In play (morning
  chapter)": the writer searches premarket movers / earnings before the open / after-hours reports, picks 3–6 with catalyst + structure,
  each with source, edge and a one-clause plan, then a "Skip:" line; chapter lead-in **In play today:** right after Where we are.
  Comeback study (`tools/ignition_study/comeback.py`, Feb 2025–Oct 2026): heavy-selling day in an outflow streak (n 18) → SPY median +1.7%
  next 10 sessions, sold-hardest sub-themes +4.3% vs SPY (median +3.2%, 78%) vs held-up +0.5%; ex Mar–Apr 2025 +3.9%; any 70%+ day (n 24)
  sold +1.9% / held +1.0%. First calm comeback day (n 9) → SPY median −1.2% next 10, held-up +1.7%, middle +1.5%, sold −0.1%; 60-day
  leaders +3.1% over 20. Read: snapbacks start around the heavy-selling days; after a calm comeback day follow what held up.
- `boxes.py` + `boxstudy.py` **Box trades** (Oct 16–17, 2026; Adam's charts: Loew's 1936 rectangle, HPE failed breakout, CRWV
  breakdown retest) → `DATA.themes.boxes`, card `boxCard` on Trade Setups (4 trade tiles with today's verdict, tags per trade, research).
  LINES: tight box (`find_box`, 10–130 sessions ≤ 3/4/5/6 ADRs, min max(3%, 1 ADR), 2+ touches each side, flat; LONG side also needs a
  15%+ advance + volume dry-up, `strict`) and WIDE RANGE (`_range_breakouts`, `RG`: swing highs k=5 within 480 sessions clustered within
  max(1 ADR, 2%), line = cluster median, 3+ separate touches, span ≥ 40, level held — brief shakeouts ≤ 3 closes / 4% of span allowed,
  far side = 10th pct of lows, height ≤ 150%, fail line = 1.5 ADR back inside; tight boxes fail at the middle). Support lines run the same
  code on 1/price (`_space`). HPE: range line $63.44 (Adam drew $63.42), broke Oct 2, failed Oct 15–16. CRWV: support $68.51, broke Oct 14.
  TRADES (`boxstudy.TYPES`): retest_long / retest_short (break → back to the line → bounce / rejection, tags go/at/inside/coming via
  `boxes.retest_walk`), trap_short / trap_long (break → closes past the fail line before any bounce → trade toward the far side; tags
  failed (entry, stop 0.5 ADR back over the line, target far side) / far (close through the far side within 40 sessions, stop 5-day
  extreme) / falling (in between); dead if the line is reclaimed). Research: `collect` (every event, signal close → NEXT OPEN entry, skip
  gap-through-stop, 20-session exit or stop, R floored 0.3 ADR, x21/x63 vs SPY, `R5` = 5-session), `features` (market state thr05 /
  thr625 / none, regime, SPY 50/200, dn10, nh−nl; sub-theme + theme 20/60-day return rank, above 50-day, % above 21 EMA from
  `group_frames`; siblings = same group + trade within 10 sessions; RS, RS line near 1-yr high/low, 200-day, 50-day slope, signal volume,
  52-wk distance, beta quartile; box kind/length/break volume/extension/days to fail), `study` (per condition: stats + `edge_vs_rest`
  = R with minus without, Welch t, per half; `proven` = edge t ≥ 2, n ≥ 30, same sign both halves), pairs (exploratory, t ≥ 2.5, both
  halves), `episodes` (thr05 signals per independent thrust, follow-throughs merged within 14 days). Live rows (`live`) carry `conf`
  (proven helps/hurts present), `score`, grade A ≥ +2 / B +1 / C, `group_ok`. ~85 s per build.
  PLAYBOOK: `boxes.attach` (`BOX_SETUPS`) → setup "box" (Box Retest) = today's retest_long `go` names, and (Oct 17, Adam approved)
  setup "spring" (Box Spring) = trap_long `failed` names (closed back inside the box in the last 2 sessions), both only with group
  confluence (sub-theme above 50-day or top-20% sub-theme/theme, `GROUP_OK`), best `exp` first; rows carry `box_*` / `spring_*`
  (stop, lvl, target, grade, wks, ago, kind, exp). Ranked by `boxes.pb` / `boxes.pb_spring` (`boxstudy.playbook_states`, 5-session R by
  state; spring post-thrust +0.14R n 372, 20-session +0.53R). Spring plan: buy open, stop 0.5 ADR under the old bottom, target box top;
  ledger stop from `vcp_stop` column. Shorts / failed breakouts not in the playbook or picks.
  FINDINGS (Jan 2025–Oct 2026, next-open entry): retest_long all +0.04R; thr05 +0.45R (t 4.4, halves +0.41/+0.47, positive after 5 of 6
  thrusts; Feb 2026 −0.43); no thrust −0.05R; weak breadth −0.19R; group confluence proven: sub-theme top 20% 20d +0.24R (edge +0.22, t 2.4),
  60d +0.25R, above 50-day +0.16R (edge t 3.3), breadth 70%+ +0.16R, theme top 20% +0.25R; not in any sub-theme −0.04R (hurts); RS 80+
  alone no edge. Independent recompute (median-member groups, raw bars): thr05 +1.49% vs SPY 21d vs none −0.95%; top-20% group +1.87% vs
  −0.09%. retest_short all −0.12R (t −5.4); thr05 −0.43R (lost after 4 of 6 thrusts); weak-group shorts WORSE (sub-theme weak / low
  breadth / siblings breaking down: edge −0.1 to −0.36R) — sold-out groups snap back; helped: strong breadth (+0.12R), RS ≤ 30, stocks
  outside themes; lead pair 6–25 sessions after a thrust + RS ≤ 30 +0.28R. trap_short (HPE) −0.07R, no positive condition; far_short
  −0.04R. trap_long (spring) +0.07R; thr05 +0.46R (t 6.6, 5 of 6 thrusts), SPY under 50-day +0.24R, nh<nl +0.33R, money leaving +0.21R,
  theme top 20% +0.59R, ADR 4%+ +0.20R. far_long thr05 +0.33R, strong breadth +0.17R, group strength +0.3R, weak breadth −0.25R.
  Baseline any liquid stock 21d vs SPY −0.65% (shorts get that tailwind). Limits: survivorship (shorts look worse), bull-heavy 2 yrs.
  Oct 17 (2nd pass): range far side = most-touched swing-low zone inside the span (`_floor`; QQQ $702.7, Adam ~$703), tol floor 1%
  (was 2%: low-ADR ETFs like QQQ never "broke"). `INDEX` QQQ/SPY/IWM/SMH/DIA → `idx` rows + `idx_status` (strip on top of the card;
  QQQ Oct 16: failed breakout of range line $748.35, falling, far side $702.7). Target-exit variant `Rt` (retests: measured move; traps:
  far side; far breaks: measured move) and `touch20` (trap reached the far side within 20 sessions before reclaiming the line).
  SELECTION: `expected()` = avg R of past trades with the same type, market state and proven confluences (weakest dropped until n ≥ 30)
  → `exp`, `exp_win`, `exp_n`, `exp_used`, `exp_touch`; grade A ≥ +0.40R / B ≥ +0.15R / C; default view Grade A–B ("boxScope").
  IN VOGUE (6-month leaders, conditions group "In vogue"): shorting stocks in a 6-month top-20% theme / sub-theme (incl. "now fading" on
  20 days) much worse (retest_short edge −0.35 to −0.45R, trap_short −0.25 to −0.30R, both halves); helps longs (retest_long sub-theme
  +0.22R, spring theme +0.45R). Stock's own 6-month run: no reliable effect. Far-side reach after failure: tight 66%, range 39% (20d);
  target exit doesn't rescue trap_short (Rt −0.05R). Fib levels (0.382/0.5/0.618) inside the box held no better than neighbours (40% vs
  39%; middle 0.5 slightly better 44%). FOMC-day swing lows NOT more likely revisited/taken (68% vs 73% once within 1 ADR; per meeting
  44–100%); slightly more sweep-and-reverse (72% vs 67%). Any swing low is taken ~70% of the time once price is within 1 ADR.
- `sow.py` **Strength on Weakness** (Oct 21, 2026; Adam's weekly position setup, charts NRIX/APPN/AMPL/MTCH; card R-2026-10-21-strength-on-weakness,
  layer `sow`, status info) → `DATA.themes.sow`, card `sowCard` on Trade Setups (after Box trades; "Unproven" tag, never touches picks). Weekly bars from
  daily (`weekly`, week labelled by its last session; current week counts as it stands, volume paced to 5 sessions, `week_done` via `nyse.next_session`).
  Rules (`CFG`): $5+, $10M+/day, RS 70+; stack 9 > 21 > 50 WEMA, 21 rising 4 wks, 9 ≥ 99% of 4 wks ago; 50 WEMA ≥ 99% of 13 wks ago; base = 2+ closes
  crossing up the 50 WEMA and 10+ closes under it in 78 wks; black box = prior 10-wk range ≤ 3 weekly ATRs, a low within 3% of the 21 WEMA, no close
  5%+ under it; breakout = close > prior 10-wk high on 1.2× 20-wk avg volume; nuzzle = low ≤ 9 WEMA × 1.02 and close ≥ 21 WEMA × 0.98; pop = next week
  closes over the nuzzle week's high. States: breakout / pop (this or last week) > nuzzle (buy over this week's high, stop its low) > riding > extended
  (> 1.5 weekly ATRs over the 9); riding/nuzzle/extended need a 10-wk-high close in 26 wks. Rows carry weekly closes + EMAs (`wk`, `w9`, `w21`, `w50`)
  for the first 25 per state; card shows the top 25 (Show all), chips by state / scope, ⬇ TradingView; header ⬇ Trade Setups adds breakout/pop/nuzzle.
  Evidence (`backtest`, ~40 s per build): signals after 52 wks warm-up, complete weeks, next open → close 13/26 wks later vs avg liquid stock and vs
  avg RS 70+ stock (per signal week). Oct 21: pop 26w +14.8%, +6.6% vs avg stock (t 3.3) but +1.6% vs RS 70+ (t 1.0); breakout ≈ RS 70+;
  without the RS floor ≈ avg stock. Only ~1 year testable; needs longer history (Massive Starter) for a real test.
  ⭐ PRIME POSITIONED (Oct 21, Adam: "too late in the stage-2 break, show them in the box"; PEB/ABCL boxes): `prime` = liquid, RS line
  (price ÷ SPY, `spy` arg) above its 21-wk EMA and 13 wks ago (`rs_up`; no RS-rating floor), flat50, base, 3–30 consecutive closes over the 50 WEMA
  (`run`), 9 > 21 and 21 rising, close ≤ 50 WEMA × (1 + 2.5 weekly ATR); `vr` volume trend (10 vs prior 26 wks), `rsl_hi` RS line within 2% of its
  1-yr high. Rows carry `prime`, `prime_new` (entered in the last 4 wks), `run50`, `ext50`, `vr`, `rsl_hi`; prime rows with no later state get state
  "box" (In the box). Page: "⭐ Prime positioned" chip is the default (localStorage `sowState2`), sorted RS-line-high first then RS; ⭐ Prime / RS
  line high tags. Evidence `prime`, `prime_vol`, `prime_novol`, `prime_rshi` vs `vs_above` (any liquid stock over its 50 WEMA with rs_up):
  Oct 21 evening (Adam: BBY/CVLT/KDP/NWSA right; FROG late, PANW base too short, PENG crash not a nuzzle): prime also needs `slope26`
  (50 WEMA vs 26 wks ago) ≤ +20% (`prime_slope`) and 30+ closes under the 50 in 78 wks (`prime_below`); nuzzle needs `dd10` (10-wk high →
  week's low) ≤ min(2 weekly ATRs, 25%). Prime 172 → 110. Oct 22 (Adam): every SoW row also needs a 30-day avg volume ≥ 1M shares
  (`min_vol30`, `vol30` arg into `features`, applies to the backtest too); prime 103 → 73 (CVLT, APPN dropped). Evidence after: prime 26w +11.5%, −2.4% vs similar (t −1.5); pop vs RS 70+ +1.2/+1.9%.
- `leadership.py` **Market health** (Oct 22, 2026; Adam: "do leaders tell on the market?" + "count breakouts vs breakdowns"; card
  R-2026-10-22-leaders-and-breakouts, layer `market_health`, info) → `DATA.themes.leadership`, `healthCard` near the top of the Breadth tab
  (after the washout card). Leaders = top 10% RS of $5+/$10M+ stocks as of the previous session. `frames`: up10/dn10 (% of leader-days at a
  20-day high/low, 10 sessions), net, a21/a50, off (median off 63-day high), basket (leaders of 20 sessions ago now under the 50-day EMA),
  bo/bd (universe closes beyond the 20-day high/low out of a ≤ 6-ADR base on 1.3× 50-day volume), ratio10, work/wret/wn (breakouts 5–25
  sessions ago still above their level, return from next open). Verdicts: leaders breaking out (net ≥ 5) / cracking (≤ −5) / stalling;
  "not recovering" when basket ≥ 50%; breakouts working (≥ 55% holding and avg > 0) / failing (≤ 40%) / mixed. Lists (leaders as of 5
  sessions ago): crack / under50 / breakout / holding, top 20 shown. `evidence` (fifths vs next 20 sessions of the avg non-leader stock,
  IC + halves, `edges` for today's fifth) recomputed each build; ~40 s. Finding: no forward edge (|IC| ≤ 0.2, halves disagree) over 410 days.
  Pre-market tab (Oct 22): VIX tile first in "Futures, macro & ETFs" (from premarket.json rows `^VIX`: level, pts, %, calm < 15 / normal /
  elevated ≥ 20 / fear ≥ 30) and VIX in the morning-read futures line.
  3-2-1 CRACK (Oct 22, Adam): premarket.py FUTURES adds RB=F (gasoline) and HO=F (diesel); `crackCalc` in the page = (2·RB·42 + HO·42 −
  3·CL)/3 $/bbl (same as macro.py) → `crackTile` next to VIX on the Pre-market tab + `crackRead` line (morning read too). Intraday tab: new
  `.github/workflows/futures.yml` (hourly crons 13:11–19:11 UTC, loops every 10 min 9:25 AM–4:15 PM ET, concurrency `futures`) runs
  `python -m breadth.premarket --futures` (`run_futures`, `parse_live`: latest bar any session vs previous settle; FUT_LIVE CL, BZ, RB, HO, NG)
  → docs/futures.json → `oilCard` ("Oil & refining margins", after Market pulse; shown even without the Google sheet; fetched every 3 min).
  `crackRead` uses the Oct 22 study (same-day vs SPY, 2 yrs): oil ≥ +1.5% & crack ≥ +3% (31 days) refiners +3.1% (90% beat), shale +2.5%,
  airlines −1.0%; oil ≥ +1.5% & crack ≤ −2% (30 days) shale +1.5% (77%), refiners +0.4% (57%). Read thresholds: oil ≥ 1% with crack ≥ ±2%.
- `thetrade.py` **The trade** (Oct 22, 2026; Adam: "how do we handle the trade in play?"; card R-2026-10-22-the-trade, layer `the_trade`, info)
  → `DATA.themes.thetrade`, `tradeCard` on the Read-out tab (above the story card) + "THE TRADE" block on the story fact sheet (guide: one
  line in Where we are). Winners / losers = top / bottom fifth of sub-themes (4+ stocks, `rotation.group_frames`) on 20 sessions; name =
  sectors carrying most of each side's move; ratio (today's baskets) vs its 20-day avg → state on / cooling (2%+ off 5-day best) /
  fading (1–2 closes under) / over (3+); real or seesaw = 60-session correlation + winners minus SPY on the losers' best 15% of days
  (`ind` ≥ 0 holds up, < 0 gives back); plays = RS 80+ $10+ in winning groups (2 per group, setup lists first), "don't chase" > 2 ADRs
  over the 21 EMA; counter watch = RS 85+ in losing groups + comeback trigger (share in falling stocks ≤ 40%, live via `roMoney` when
  the sheet is newer). Live tile: winners vs losers basket today. Evidence (410 days): winners +0.9% vs avg group next 10 (t 1.5);
  holds up +1.1% (t 2.0, halves +1.3/+1.1); gives back → losers won 5 of 5 settled episodes (n small). Oct 21: Consumer + Biotech &
  Health over AI Infrastructure, on 13 sessions, corr 0.03, gives back since Oct 16. ~2 s per build.
  "Why this trade is happening" (Oct 22, Adam: "I want to understand the trade, it gives confidence"): every story chapter writes a
  **The trade, explained:** section (story_guide.md: What's happening / Why with sources / How it works / Real or seesaw / What
  confirms it or breaks it, with dated upcoming events); `tradeCard` shows the latest one at the top of the card (`mdLite`).
- `stories.py` **Trade Stories tab** (Oct 22, 2026; Adam: "a tab where you put together news and earnings narratives into a cohesive
  story and recommend how to trade the developing story"; card R-2026-10-22-trade-stories, layer `trade_stories`, info) → docs/stories.json
  (page fetches it from Pages every 15 min, `renderStories`, tab right after Read-out). Max 6 open storylines, updated (not rewritten) once a
  day by the "after the close" task (stories_guide.md): id, title, status building / peaking / fading / resolved, started, summary, changed,
  thesis {what, why, how, real, confirm}, timeline [{date, event, source, url, reaction}] (no url → dropped), groups {long, short} = exact
  sub-theme names, tickers {long, short, watch}, catalysts [{date, time, name, why}], trade (markdown), related, history (per day: status +
  groups, appended by `validate`). Code: `price_check` (favoured minus hurt groups, or vs SPY, from rotation.mhist; verdict agrees /
  wobbling / turning / disagrees) and `scorecard` (each history day, next 5 sessions) — mirrored in the page (`storyPrice`, `storyScore`).
  `python -m breadth.stories facts | guide | check --file F | publish --file F --push` (gzip+base64 → `.github/workflows/stories.yml`,
  `save --gz-b64`). Stdlib only. Seeded Oct 22 with 5 sourced stories (AI spending repriced, 10-year near 5%, Gulf oil, IT services
  re-rating, managed care).
- `stairs.py` **Stair steps** (Oct 24, 2026; Adam: cyber broke out of its stair step Oct 22–23 and he couldn't see it across sessions;
  card R-2026-10-24-stair-steps, layer `stairs`, info) → `DATA.themes.stairs`, `stairsCard` on the Rotation tab under Group ignition
  ("Unproven" tag, never touches picks). Stock states (`frames`): uptrend (21 EMA > 50, 50 rising 10 sessions); ◆ nuzzle (closed 2+ ADRs
  over the 21 within 20 sessions, then low into the 9/21 ribbon ≤ upper + 0.5 ADR, close ≥ 21 − 1.5 ADR and ≤ ribbon + 1 ADR; counts 5
  sessions); ↗ lift (nuzzled in the prior 5, close > 9 EMA and > prior high); ▲ step break (first close > prior 15-session high after a
  nuzzle in that window). Group (4+ liquid $5+/$10M+): setting up together = 50%+ nuzzled in 5 sessions; stepping up together = 40%+
  lifted/broke in 3 sessions after 40%+ nuzzled 3 sessions earlier. Rows: status + day count, ★ leader (top 30% on 60-day), 15-session
  strip (h_nuz / h_lift / h_st), members with d9/d21 (ADRs), e9/e21, step high, to_step; quiet non-leader groups keep only active
  members. Views Groups / Stocks (nuzzled first, top 30, ⬇ TradingView). `evidence` recomputed each build (~10 s). Finding: alone ≈ avg
  group; inside leading groups vs other leading groups 20d setting up +2.2% (t 1.9, halves +1.3/+3.5), stepping up +1.7% (t 2.0),
  pure step breaks −1.1%. Oct 23: Cybersecurity Platforms stepping up day 3; 8 stepping, 11 setting up.
  Themes tab tags (Oct 24, Adam): `stairTag` puts ★ (top 30% on 60-day) + "Setting up · day N" / "Stepping up · day N" next to every
  theme and sub-theme name; themes use `stairs.themes` (same rules on data/themes.csv members, ETFs out; TECH - Cybersecurity stepping Oct 23).
  "Stair steps" filter chips (`STAIR_FILTERS`, `stairPass`, `UI.themes.stair`): All / ★ + setting/stepping / setting or stepping / stepping /
  setting / ★ leading, with counts for the current view; kept when switching Themes ↔ Sub-themes.
  Box trades (Oct 24, Adam: "couple this with our box setups"): `stairs.stocks` = every liquid stock nuzzled / lifting / step break
  → [state, e9, e21]; `stairBits(r)` adds ★ group + "group setting/stepping up · dN" + the stock's own state under each box row's grade
  (trade sections and the tight-box pipeline); "Stair steps" chips (`BOX_STAIR`, `stairBoxPass`, localStorage "boxStair"): All / ★ group
  setting/stepping / ★ group + stock nuzzled/lifting / stock nuzzled/lifting / ★ leading group. Group = sub-theme, else theme. Not
  backtested as a box confluence yet (could add to `boxstudy.features`).
  ★ MY FAVORITES (Oct 24, Adam: "your favorite of these trades"; card R-2026-10-24-box-leaders, layer `box_favorites`, info; test scripts
  `tools/box_stairs/`): panel at the top of the Box trades card + "★ Favorites" chip. `isBoxFav`: retest_long go/at or trap_long failed,
  grade A–B, ★ leading group (`stairGroupOf`), `boxRR` (target − last) ÷ (last − stop) ≥ 1.5, "at" rows within 1.5 ADR of the line (ZS
  Oct 23 touched-and-ripped same day stays tagged "at" by `retest_walk`); `boxFavRank`: acting now, exp, own nuzzle/lift, RS; top 5.
  Evidence: retest bounce in ★ group +0.23R vs −0.02R (t 3.2, halves +0.27/+0.25; post-thrust +0.56R; +0.29R even without the sub-theme
  top-20% 60d badge, t 2.7); own nuzzle adds nothing inside ★ (+0.24 vs +0.22R); group setting/stepping nothing; springs ★ +0.22R (t 1.7);
  shorts in ★ groups worse (−0.28R t −3.5). ★ passes the proven rule but is NOT in box grades/playbook (needs Adam's approval).
  Strength on Weakness card (Oct 24, Adam): same `stairBits` tags in the State cell + "Stair steps" chips (BOX_STAIR without "fav",
  localStorage "sowStair"); `stairGroupOf` falls back to DATA.themes.stocks sub / first theme when a row has none. Stair states are DAILY
  (9/21-day EMAs), SoW states weekly; ★ / nuzzle not backtested on SoW signals. Rows carry `adr` (daily 20-day ADR %, Oct 24) → sortable "ADR %" column.
- `dips.py` **Dip buys · 9 / 21 EMA** (Oct 24, 2026; Adam: "get in when price is wicking under the 9 or the 21 and coming back up", wants it live;
  card R-2026-10-24-dip-buys, layer `dips`, info) → `DATA.themes.dips`, `dipCard` at the very top of Trade Setups (after the live bar) and on the
  Intraday tab (after "Your trades, live"). Names = Box longs (retest_long any tag, trap_long `failed`) + every SoW row. Daily 9/21 EMAs at the last
  close; flags under9/under21, wick9/wick21 (low under, close at/over), reclaim9/21 (closed under in the prior 3, over now), run9/run21, 10-day strip
  (0 above / 1 wick / 2 under 9 / 3 under 21). Live (`dipLive`, when `liveActive()`): today's EMA = e + α(price − e), α 2/10 and 2/22; low from sheet
  column **L "low"** (added Oct 24: `=IF(OR($C4="",$B4=2),"",IFERROR(GOOGLEFINANCE($C4,"low"),""))`, rows 4–3600), falls back to the open. Chips Show
  (wicked & back / under now / all; multi-select, both = either) · From (Box / SoW / ⭐ Prime) · Trend (9 over 21 default) · Stair steps (multi-select, `chipsMulti`: picked chips combine with OR, also on Box + SoW cards); localStorage dipF / dipSrc /
  dipTrend / dipStair. Sheet rows: `intraday.sheet_rows(extra=dips.tickers(...))` adds missing names (flag 0) and gives R2K-only dip names **flag 3**
  (open + low fetched; marketcap/volumeavg still only flag 1). Test (`tools/dip_study/test.py`, all liquid RS 70+ uptrend stocks): wick & back ≈
  any uptrend day (±0.1 pts vs SPY, t < 1, R +0.05 vs +0.03, halves flip) → entry-location tool, no edge alone.
  Weekly switch (Oct 24, Adam; chip "EMAs" Daily / Weekly, localStorage dipTf): rows carry `w` = same flags on `sow.weekly` bars with 9/21-WEEK EMAs
  (min_periods 1, as SoW), `low` = week's low so far, `p9/p21` = last week's EMAs, `atr` weekly range %, strip in weeks; payload `week`, `week_done`,
  `week_days`. Live weekly: week finished at the last close → base = that week's EMAs, low = today's; else base = p9/p21, low = min(week so far, today).
  Weekly version untested.
- `launch.py` **Launch list tab** (Oct 25, 2026; Adam's CDNA / DINO / NTRA charts: "what separates the ones that went"; card
  R-2026-10-25-what-made-them-go, layer `launch`, info, never touches picks; study scripts `tools/went_study/`) → `DATA.themes.launch`,
  tab "Launch list" after Trade Setups (`renderLaunch`). Names = fresh base breakouts (`frames`: liquid $5+/$10M+, 20+ of the prior 40
  weekly closes under the 50 WEMA, now 2–8 in a row over it, 9 > rising 21, close ≤ 50 × (1 + 3 weekly ATR)) + every SoW row. Points:
  group (sub-theme top third on 13-wk equal-weight return, 3+ stocks), RS 70+, RS line +15% in 13 wks, 6%+ gap-up day in 65 sessions.
  Grade A = group + 2–3 others, B = group + 0–1, C = no group point. `early` = run ≤ 8 (the tested window).
  STAGES (Oct 25 follow-up, Adam: "ACN / IT had already gone; the buy was the flag under the 50 WEMA"; `tools/went_study/early.py`):
  `curl` = base + 9 WEMA over a rising 21 + close within 1.5 weekly ATRs under to 0.5 over the 50 WEMA (the flag before the break)
  → evidence `evidence_curl` (failure = close 1.5 ATRs under the 50): group A 57% hit +50%, 13w vs SPY +11%; B 40% / +3%; C 18% / −5%
  (halves agree). IT curled Aug 21 at $196 (flag break), ACN Oct 2 at $199. RS / RS line / gap points mostly switch on after the move
  starts (ACN RS 8–14 in Aug): the group is the early clue. Row `stage` curl / early / later, `flag` (close above the prior 4-week high),
  `vs9` (ATRs over the 9 WEMA) + `loc` at9 ≤ 0.5 / near ≤ 1 / up ≤ 1.5 / far: Grade A breakouts within 1 ATR of the 9 hit +50% 53–54%
  vs 43% beyond 1.5. Page chips Stage (default curl, launchStage2) · Grade (default A+B, launchGrade2) · Where (launchLoc).
  **LAUNCH PICKS = the headline recommendations** (Oct 25, Adam approved; `config.APPROVED_LAYERS = ("launch",)`, registry status live):
  `launch.select(F, i, held)` each week: curl or fresh, group point on, $20M+/day, weekly ATR ≤ 15% (`PICK.max_atr`), rank grade A → curl →
  within 1 ATR of the 9 → group rank → RS, one per sub-theme, skip held names, top 3 (`PICK.n`). `launch.replay` runs the same rule on every
  past week with the tracker's exits → `pick_bt` (Oct 25: 148 picks, +9.7% vs SPY 13w, t 3.66, halves +11.4/+8.7%, median ≈ 0, worst −38%).
  Ledger `data/launch_ledger.csv` (`ledger_record` only when the week is complete and never rewrites a recorded week; `ledger_settle`:
  entry next session's open, exit close 65 sessions later or the first complete weekly close under 50 WEMA × `stop_mult` (curl: min(1.5
  weekly ATR, 15%) under; `floor` column), best high 130 sessions) → `tracker`. Built only with `ledger=True` (update.py). Page:
  `launchPicksCard` at the top of Trade Setups and the Launch list tab (picks with why/plan, replay banner, live tracker table); Read-out
  plan lists launch picks + open launch picks first. Old 5-day picks card relabeled "Swing picks (old rule, still logged)", unchanged.
  Test `test_launch_picks_ledger`. First week logged Oct 23, 2026: AI, DHR, IT. Evidence recomputed each build
  (fresh setups, first per stock per 26 wks, next open → best high 26 wks, 13-wk vs SPY, lost the 50 WEMA): A 57% hit +50% (n 76, halves
  55/58%), 13w vs SPY +5.6%; B 33%; C 18%, −5.1%. Volume (trend, up/down, biggest week) and volatility-adjusted RS line: no edge. Chips
  Grade (A / A+B / all, localStorage launchGrade) · Stage (early / later / all, launchStage); header ⬇ Trade Setups adds Grade A early/later.
- `polished.py` **Best Setups tab** (Oct 25, 2026; Adam: "a new tab for the polished setups"; card R-2026-10-25-polished-setups, layer
  `polished`, info) → `DATA.themes.polished` (groups, nuzzle, flags, evidence), tab "Best Setups" before Trade Setups (`renderBest`):
  Launch picks card + tracker on top, leading-groups table (sub-theme top third on 13 wks, counts per section), 1 Early (Launch list
  rows grade A/B, stage curl/early), 2 EMA pullbacks (leaders: weekly run > 8 over the 50 WEMA + weekly stack, daily 21 > 50 rising,
  RS 70+, $20M+; `touch` = low within 0.25 ADR of the daily 9/21 ribbon, close ≥ 21 − 0.5 ADR and ≤ 9 + 1 ADR; states nuzzle / touched
  (last 5 sessions) / close (within 1 ADR above, untested); chips Show, localStorage bestNz; top 30), 3 high tight flags (30%+ leg,
  high 3–15 sessions ago, flag low = lowest low SINCE the high via sliding windows, depth ≤ 25% and ≤ 3 ADR, 5-day range ≤ 2 ADR,
  close within 1 ADR of the high, above 21 EMA, RS 70+). Evidence (backtest uses the prior week's group rank): nuzzle lead +0.19R vs
  rest, t 2.57, halves +0.23/+0.15 (proven); flags lead +0.12R, edge t 2.96, halves +0.29/−0.04 (unproven). ~10 s per build.
- `lifecycle.py` **Theme lifecycle · Watch → Buy** (Oct 27, 2026; Adam: "trigger a watch for a buy on a theme, activate a buy, and
  recommend which tickers"; from the "Anatomy of a Blossomed Theme" doc; card R-2026-10-27-theme-lifecycle, layer `lifecycle`, info, never
  touches picks) → `DATA.themes.lifecycle`, `lifecycleCard` right under the Launch picks on the Best Setups tab + lines at the top of the
  Read-out group signals (`roGroups`). Reuses `rotation.group_frames` / `flow_frames` / `ignition_frames` on the sub-theme members (~3 s).
  Stages per day (`group_state`, priority blossom > fade > build > ignition > push > forgotten; `CFG`): forgotten rk60 ≤ 0.2 · push = RS-rank
  +30 pts in 10 from rk60 < 0.5 or 3/4 ignition checks · ignition in 10 sessions · build rk60 ≥ 0.6, within 15% of the 60-day high,
  inflow tier or trend 12/20 · blossom rk60 ≥ 0.8, within 3%, ignition in 40 or confirmed · fade = was rk60 ≥ 0.8 in 40, fading/outflow,
  breadth < 50% (rk60 = percentile of 60-day relative return). `ready` = build/blossom + leaders (`ignition_frames` lead) + confirmed/steady;
  `buy` = ready and ratio10 ≥ 1; size full when `act` (ratio10 ≥ 1.5 in 15 sessions) else half; weak → "hold off" (card banner).
  `watch` = push/ignition + leaders, not ready (`hot` = ignition). Picks (`picks`): members $10+, $20M+/day, RS 70+: pullback (low into the
  9/21 ribbon in the last 3 sessions, buy over the day's high, stop the low ≤ 1 ADR) > flag (polished flags pivot/stop) > curl (Launch
  A/B curl/early) > near (within 1 ADR above the ribbon); > 2 ADRs over the 21 EMA → `wait`; earnings date from docs/agent/catalysts.json.
  Rows only for staged/ready/watch groups; `alerts` = ready/watch that started within 3 sessions. Evidence each build: `evidence.d20/d40`
  per stage / buy / watch / buy_act / buy_noact / ready_weak / stage34_not_buy, `watch_to_buy`, `stock_evidence` (ribbon pullbacks by
  group state, 1-ADR stop, 20 sessions). Oct 27: BUY +2.7% vs avg group 20d (t 3.5, halves +2.8/+2.9), 40d +3.9%; weak breadth ≈ 0;
  WATCH ≈ 0, 53% turn BUY in 30 sessions; pullbacks in BUY groups +0.74R vs +0.27R (edge +0.31R, t 2.2); stage alone: blossom +3.0%
  (t 3.6), push −0.8%, forgotten −0.65%. Test `test_theme_lifecycle` (gating + no look-ahead).
  `lifecycle.all` (Oct 28, Adam: "a stage column like the stair-step table") = every modelled sub-theme →
  [stage name, n, days, last stage, sessions ago, signal buy/ready/watch/""]; no stage today → "Between stages" + the last stage held
  within 60 sessions. Page helper `lcStageOf(g)` → "Lifecycle stage" column (sortable, Blossom first) in both stair-step views.
  **Lined-up buys · live** (Oct 27, Adam: "stock buys when everything lines up and tickers are into their EMAs", top of Intraday):
  `lifecycle.live` = every liquid RS 70+ uptrend member (`P["base"]`) of a BUY / ready group (WATCH groups left out: their dips lost
  −0.15R) with c, hi, lo, e9, e21, adr, t3/t0 (ribbon touch in 3 sessions / last), earn. Browser `lineupState` (live EMAs as `dipLive`:
  α 0.2 / 2/22; low from sheet column L) → states over (in the zone and price > yesterday's high = the trigger) / zone (low into the
  9/21 ribbon today or t3, price ≥ 21 − 0.5 ADR, ≤ 9 + 1 ADR, trigger within 1.5 ADRs) / near (within 1 ADR above the ribbon); stop =
  dip low, max 1 ADR under the trigger. `lineupCard` = on the Best Setups tab right under the Theme lifecycle card (moved from the top of
  Intraday Oct 27 at Adam's request; still live from the Google sheet via `fetchLive` → `rerenderPanel`): banner hold-off (breadth weak)
  / N lined up and triggered (half size when mixed), checklist chips per row (Group BUY, Leaders, RS 70+ · uptrend, Into the 9/21, Over
  yesterday's high), top 25, ⬇ TradingView. Evidence `stock_evidence.trigger` (daily bars: touch, buy the break of the touch-day high within
  3 sessions, stop touch-day low ≤ 1 ADR, 20 sessions): BUY groups +0.84R (n 750, halves +0.98/+0.69R, 29% win) vs other +0.13R, WATCH
  −0.15R; edge +0.49R, t 2.03.
  TRACK RECORD + ALERTS (Oct 27, Adam: "phone notifications when a stock is ready" + "are these being tracked, I want live backtest data"):
  live ledger `data/lineup_ledger.csv` (`lifecycle.ledger_record / ledger_settle / tracker`, `build(..., ledger=True)` from update.py):
  each official close freezes the FIRST ribbon dips (`f0`, no touch in the prior 5) of BUY / ready-group leaders (kind buy / ready),
  a date is never rewritten (a "none" row marks dates with no signal); settle on daily bars = fill when a later session's high takes
  the dip-day high within 3 sessions (fill max(open, trigger)), stop max(dip low, fill − 1 ADR), exit 20th session close or stop; R, ret,
  xspy, status pending / open / done / stopped / nofill. `lifecycle.tracker` → card section "Track record" (`lineupRecord`: BUY vs ready
  vs backtest, last 40 rows, backtest trade list `stock_evidence.trigger.recent`). Seeded Oct 26 (VEEV, VRNS, ready).
  Alerts: `breadth/lineup.py` (`state` = Python twin of `lineupState`, parity tested in Node; `run` pure) via
  `.github/workflows/lineup.yml` (hourly crons :33 13–19 UTC, loops every 5 min 9:35 AM–4:05 PM ET) → docs/lineup_live.json {date, time,
  gate buy/half/hold, rows, events}; events = first time today a BUY-group name (gate not hold) reaches zone or over; optional instant
  ntfy.sh post when repo secret NTFY_TOPIC is set. Claude scheduled task "Market Monitor · lined-up alerts" (every 15 min in the session)
  reads `python -m breadth.lineup events --since 15` and pushes a phone notification for new events. Test `test_lineup_live_and_ledger`.
  **Biotech tab · drug value chain** (Oct 29, Adam: "biotech is the only thing moving; track it in detail so we can invest in the exact
  right places"; layer `valuechain`, info only, untested as a signal): `breadth/valuechain.py` `build(adjusted, theme_data)` →
  `DATA.themes.valuechain`, stages + tickers in data/valuechain.json (editable; a ticker may sit in 2 stages; `demand` = XBI/IBB
  gauges; `store.theme_tickers()` includes them so missing ones get bars). Per stage: equal-weight vs SPY r1/r5/r20/r60, above50, off
  (median off 1y high), rs (dashboard RS, else rated from `rs_bp`), rv5/rv20 ($ volume vs the 50 sessions before the last 20),
  net5/net20 (signed $ volume ÷ normal), up20, share / share_chg of the chain's $, `line` (61 sessions vs SPY), spots counts;
  composite rank = price rank + flow rank → read "Leading, money confirming" / "Leading on price, money lagging" / "Money moving in,
  price catching up" / "Being sold" / "Middle of the pack". Per stock: same + x10/x21 (ADRs over the EMA), v50, net20_usd, `spot`
  (pullback = uptrend and −0.5..+0.3 ADR from the 21 EMA; buy = ≤ 1.25 ADR; stretched 1.25–2; extended ≥ 2; basing; broken < 50
  EMA). Page `renderBiotech` (tab "Biotech", after Rotation): header + XBI/IBB tiles, sortable stage scorecard (click a row → its
  stocks), stock table with Stage / Spot chips and ⬇ TradingView; live "Today" columns when the sheet is a newer session than the
  build. Test `test_value_chain`.
  **Runners · groups running together** (Oct 29, Adam: "AI drug discovery all ran together — I'd have liked an alert to day trade it";
  card R-2026-10-29-group-runs, layer `runners`, info only): `breadth/runners.py` `scan(rows, subthemes, stocks, mins, profile)` per
  sub-theme from the live sheet (needs the sheet's volume column): liquid members ($3+, $10M+/day, 4+), RUNNING = 75%+ up AND avg move
  1.25+ ADRs (move ÷ own ADR) AND +3 pts vs SPY AND dollar volume 1.2x the paced normal (`vol_pace` = intraday volume_profile);
  strong = 1.5 ADRs on 1.5x; heating = 3 of 4 with breadth ok and ≥ 80% of the ADR bar (page only). Names to trade = members up 0.75+
  ADR and ≥ today's open, best RS. `alerts` = first RUNNING of the day per group (after 9:45), again each +1 ADR wider, max 3/day.
  Wired into `lineup.run(..., D=data.json)`: events with `type: "group"` in docs/lineup_live.json (+ `groups` = current running/heating),
  ntfy (Tags fire, click → #intraday), forward log data/runner_log.csv (committed by lineup.yml); the hourly task "lined-up alerts"
  formats group events. Page twin `runnersScan` / `runnersCard` (Intraday tab, right above "Who's moving the index"), parity tested in
  Node (`test_group_runners`). Daily evidence (tools/runner_study/hist.py): running → next day open→close +0.34% vs avg group (t 2.25),
  5d +0.90% (t 2.47); strong +0.62% / +1.47% (t 2.6), both halves. Re-test intraday continuation from the log after ~4 weeks.
  EMA LOCATION TAGS (Oct 27, Adam's OKTA chart: "In the EMAs" while 0.9 ADR above the 9): `loc` in `lineupState` / `lineup.state` (twins,
  parity tested) from live price vs live 9/21 EMAs in ADRs (`d9`, `d21`): reclaim21 / reclaim9 (low under the EMA today, price back over it
  and ≤ 0.5 ADR above) > on21 / on9 (within 0.3 ADR) > under21 / between (9–21) / above ("Over the 9 · x ADR"). `precise` = reclaim / on /
  between. Zone rows that aren't precise read "Bounced off the EMAs"; precise rows sort first; checklist chip "On / reclaiming the EMA
  now". Alerts: zone events fire only when precise (plus every "over"); ntfy title says where ("reclaimed the 9"). Untested as an edge.
- `rspull.py` **RS leaders pulling back** (Oct 29, 2026; Adam: a trader "finds tickers making new RS highs and waits for weakness"; card
  R-2026-10-29-rs-high-pullbacks, layer `rspull`, info) → `DATA.themes.rspull` (~50 s per build), `rsPullCard` on the Setups tab (part 2, after
  Dip buys) + drawer line + header ⬇ Trade Setups section. RS line = close ÷ SPY at a 252-session high; live rows = liquid uptrend ($5+, $20M+/day,
  21 EMA > rising 50 EMA) with an RS high within 30 sessions → state dip (9/21 ribbon touch in 3 sessions, lifecycle rule) / near / wait, same
  fields as lifecycle.live so the page reuses `lineupState`; `ahead` = RS high while price 3%+ under its 52-wk high. `study` re-run each
  build: first dips, buy the dip-day-high break within 3 sessions, stop dip-day low ≤ 1 ADR, 20 sessions (R capped 10) + Adam's exit (first
  close under the 10 EMA). Oct 29 (Nov 2025–Sep 2026): RS-high dips −0.03R (n 1,764) vs equally strong without an RS high −0.06R (edge
  +0.26R, t 2.03, halves +0.45/+0.14) but ≈ 0 with Adam's exit; RS-leads +0.13R (n 270). Verdict "proven" also needs own R > 0 and a positive
  Adam-exit edge → currently "helps" (Unproven badge). Test `test_rs_pullback`.
- `emaprob.py` **EMA touch odds** (Oct 29, 2026; Adam: "% of time above the 9/21, then the 1st / 2nd touch"; same evening: "WEEKLY 9/21, time
  above over 90 days"; card R-2026-10-29-ema-test-odds, layer `emaprob`, info) → `DATA.themes.emaprob` {cfg, bands, touches, thr, tf "weekly",
  long/short: {evidence: {ema: {"21","9": {all, cell[band][touch], band, coupled[touch]{all, held, lead, lead_thr}}}}, rows}} (~55 s), `emaOddsCard`
  on Setups after RS leaders. EMAs = WEEKLY 9/21 as they stand each day (`weekly_ema`: base = last finished week's EMA, today = base + α(c − base));
  daily bars for everything else. pct = share of the prior 90 daily closes above (bands <50 / 50–70 / 70–80 / 80–90 / 90%+); touch = daily low
  within 0.25 ADR after closing above (9-touch must not reach the 21; 5-session spacing); 1st / 2nd / 3rd+ = touches in the prior 90 sessions;
  bounce = close 0.5 ADR over the touch-day high within 10 sessions before a close 0.5 ADR through the EMA; R = break of the touch-day high within
  3 sessions, stop touch-day low ≤ 1 ADR, 20 sessions; Adam's exit = daily 10 EMA. Live rows carry `b9`/`b21` = base for the next session (this
  week's EMA if a new week starts, via nyse.next_session) → page `ex = b + α(p − b)`. Findings (weekly, Aug 2025–Sep 2026, 32,464 long touches):
  any stock ≈ −0.07R at every touch #, 90%+ above worst (21: −0.27R / −0.32R); 80%+ + leading group + post-thrust: weekly 21 2nd touch +0.57R
  (halves +0.61/+0.48, n 106), 3rd+ +0.36R; weekly 9 1st +0.36R (n 62), 2nd +0.69R (halves +0.62/+0.90, n 126); 1st touch of the weekly 21
  −0.41R (n 42). Shorts lose. (Daily 30-session version, replaced: same shape, 9 EMA 2nd touch lead+thrust +0.54R.) Test `test_ema_test_odds`.
- **RS period toggle** (Oct 29, Adam: "toggle the RS period rather than extra columns"): `strength.RS_SHORT` rs2w / rs4w / rs6w = 10 / 20 / 30-
  session return percentile vs liquid stocks (+ `…5` deltas), payload `rs_short_bp`, refs c10 / c20 / c30; page `RS_PER`, chips "RS period"
  (Stocks + Themes tabs, localStorage rsPeriod) switch the one RS column, Δ, sort and RS 80+/90+ filter; `liveRatingShort` recomputes live.
  Drawer shows all four. The RS Rating = 63/126/189/252-day returns weighted 40/20/20/20. Untested as a signal.
- Performance + futures fix (Oct 30, 2026; Adam: "crack spreads are no longer in the intraday tab" + "a delay when I click"):
  futures.yml crons didn't start until 14:33 ET, so the oil card said "no snapshot yet" all morning → futures.yml now also runs on
  `workflow_run` of "Pre-market quotes" (ends 9:31 ET). (Adding a futures dispatch to the "10/11 snapshot kick" task was
  blocked by the permission check; needs Adam's OK.)
  Setups tab = ~16k elements / 46k px: layout was ~250–300 ms of every click (more on a laptop) → `.panel > .card { content-visibility:
  auto; contain-intrinsic-size: auto 600px }`; the jump bar adds `.cvall` (lay everything out once, sizes remembered), jumps, re-aims.
  Measured headless: Setups tab click 490–620 → 220–380 ms wall, layout 230–300 → 30–60 ms.
- **Click speed, second pass** (Dec 17, 2026; Adam: "slow again, fix the delay when I click on a tab or something"). Cause: every 2–3 minute
  refresh threw away all kept tabs and re-drew ~11 in the background. Now `bumpView` only marks panes old; a person's click shows the kept pane at
  once and `freshen` redraws it after the paint ("Loading…" if never drawn; clicks by code still draw straight away). Side files redraw only when
  they changed (`newFile`). Warm-up: once per load, one tab at a time, never during input, not Theme Dash (TradingView iframe). `chips` /
  `chipsMulti` show the press first (`afterPaint`). Themes table: 40 rows, more on scroll (`THEME_ROWS`). Intl formatters are cached (`nfmt`,
  `nyParts`, `memo`): never build one per row. Old story chapters render when opened. Fixed on the way: a failed futures.json load redrew Intraday forever (oilCard asked again on every draw) → `fetchFut` redraws only on new data. Measured with 4× slower CPU + live feed, click to paint: worst
  tab 552 → 80 ms, Themes filters ~650 → ~90 ms. To measure again: serve docs/ locally, fake the Google price CSV AND the positions CSV separately
  (they share a host; answering both with prices draws 3,000 fake positions), real mouse clicks, Event Timing durations.
- `.github/workflows/rebuild.yml` (Oct 24): page-only rebuild (`--rebuild-only`, no Massive calls, queue `agent-rebuild`) so code changes
  reach the live page without waiting behind a data job in the `breadth-update` queue. Dispatch it after pushing page code:
  `gh api -X POST repos/az123-stack/breadth-monitor/actions/workflows/rebuild.yml/dispatches -f ref=main`.
- `tools/orb_study/` ORB × sub-theme study (Oct 24, 2026; Adam): `download.py` 15-minute regular-session bars for ~1,040 liquid
  sub-theme stocks + SPY/QQQ via `.github/workflows/orb_study.yml` → branch `orb-data` (parts of 50 tickers, resumable; GitHub
  artifacts are blocked from Claude's sandbox, git works). `study.py --bars <orb-data folder>`: rankings prior / or (+vol), SPY/QQQ
  15/30-min ORB trigger on 15-min closes, stock's own OR stop, exits close / 2R / 5d, baselines any / basket / anywhere, splits.
- `earnings.py` **Earnings clusters** (Oct 27, 2026; Adam: "earnings results that together point to a theme, captured in the write-ups";
  card R-2026-10-27-earnings-clusters, layer `earnings_clusters`, info) → `DATA.themes.earnings`, `earningsCard` on the Trade Stories tab
  (under the header) + EARNINGS CLUSTERS block in `story.earnings_lines` (am: official last 5 sessions; pm: plus today's reactions from
  data/close_snapshot.csv using stock rows' `adr` % and `v50`) → story_guide.md "What earnings said" (writer confirms each was earnings,
  finds the common message with sources) → stories_guide.md (confirmed clusters become Trade Stories timeline items). Reaction = gap ≥
  max(3%, 1 ADR) on 2.5× 50-day volume ($5+, $10M+), direction = close vs prior close (mixed < 0.5 ADR), `conf` when catalysts.json has
  that earnings date; cluster = 2+ in a sub-theme within 5 sessions, ≥ 2/3 the same way; `quiet` = members without a reaction; `next` =
  catalyst-agent earnings dates ahead. Evidence (~2 s): UP cluster → non-reporters +1.9% vs avg group 20d (t 1.93, halves +1.9/+1.9),
  DOWN → ~0. `python -m breadth.earnings` prints today + evidence. Test `test_earnings_clusters`.
- **Headline picks = Launch picks + Lined-up buys** (Oct 27, Adam). Retired from the page: Top 2 swing picks (`picksCard`), Decision
  Cards (`decisionCard`) and the pick scoreboard card; their Python (playbook.picks, ledger, decision.py log) still runs quietly. Every
  setup and trade list stays (Adam downloads them for weekend chart review); the header "⬇ Trade Setups" starts with Launch picks +
  lined-up buys (`launchPickSet`, `lineupNow`). Read-out plan, "Your trades" cards and story tags use them too. Catalyst agent worklist
  (`agentfiles.worklist`) = Launch picks → lined-up buys → theme-BUY tickers → old card names, max 45 (first 15 full research). Macro
  brief agent KEPT (Adam: important): `macroBriefCard` on the Read-out ("Macro & the week ahead": risk, rates / Fed / oil / geo, the
  coming events from today on, sources), fetched from docs/agent/macro_brief.json on Pages every 15 min. `config.APPROVED_LAYERS` = launch, box_favorites, lifecycle.
- ★ in box grades (Oct 27, Adam approved): condition "★ Leading group (sub-theme top 30% on 60-day return)" in `boxstudy.conditions`
  (feeds `expected()` grades when proven) and in `GROUP_OK` (Box Retest / Box Spring playbook confluence).
- Top late mover (Oct 27; `lateLeader` at the top of the Intraday Second-half movers card; card R-2026-10-27-late-mover; study
  `tools/late_mover/study.py` on the orb-data 15-min bars, results.json): at 12:00 ET, RS 80+, sub-theme top third on 13 wks
  (`polished.groups`), up 1%+ since 10:00 and beating SPY, $20M+/day → highest RS. 5d +0.21R (+0.15R vs avg stock, t 1.3);
  same/next day ≈ 0R; the biggest mover did worse. "Unproven" watch line.
- 10-year yield tile (Oct 27, Adam): `intraday.PULSE` "^TNX" = Google `INDEXCBOE:TNX` (CBOE quotes ×10; the tile divides when > 20) → Intraday
  Market pulse shows the yield in % and the day's change in bp (green when yields fall). Joins the live sheet on the next build.
- Scheduled-task models (Oct 27): "lined-up alerts (hourly)" and "10/11 snapshot kick" moved to Sonnet.
- Page tabs (Oct 27 cleanup): one `renderTab` table serves tab clicks and live refreshes (before, `rerenderPanel` lacked Best Setups and
  Launch list, so a live price refresh on those tabs drew the Breadth tab). Removed dead payload fields (stocks `rsraw`/`v1`, SoW
  `lo52`/`hi52`/`prime_wks`/`rs_up`, box live feature columns `g_r20`…`s_r126q`) and dead helpers (`fmtK`, `roPts`, `boxes._adr`,
  `lifecycle.build_safe`).
- `reclass.py` **Theme upkeep · reclassification agent** (Oct 28, 2026; Adam: "an agent checking whether tickers need reclassifying into our
  themes and sub-themes in case things change or tickers are missed"; proposals only, never moves anything by itself) → `DATA.themes.reclass`
  (built in update.py, ~2 s), card `reclassCard` at the bottom of the v1 Themes tab. Worklist (code measures): **unclassified** = liquid
  universe stocks ($5+, $10M+/day, 120 sessions) in no sub-theme with RS 80+ or $100M+/day, top 40 by RS, each with the 3 sub-themes it trades
  most like (correlation of daily returns minus SPY, 120 sessions, vs equal-weight group indexes); **poor_fit** = members whose correlation to
  their own group's OTHER members is < 0.25 while the best other group is ≥ 0.35 and 0.20 higher, or < 0.10 outright (ETF baskets like
  Commodity ETFs skipped), top 30 by gap; **stale** = theme-file tickers with no bars in 5 sessions; **thin** = sub-themes with < 3 liquid
  members. First run Oct 27: ESS (Essex, a REIT) filed in Batteries & Storage (ticker mix-up with ESS Tech), CME in Crypto Exchanges, ISRG in
  Industrial & Surgical Robots; stale WBD / PSKY / ATKR / BZH. Agent (kind `reclass` in agentfiles, WEEKLY): "Market Monitor · reclass agent"
  Sat 8:37 AM ET reads `python -m breadth.reclass worklist` (stdlib), researches each business, publishes docs/agent/reclass.json: moves
  {id, t, action add/move/remove/rename/keep, from, to (exact sub-theme name or "NEW: Group / Name"; new ticker for rename), theme_add,
  confidence, why, sources}; validation drops off-worklist tickers, unknown sub-theme names and source-less moves. **When Adam says "apply
  reclass N, M"**: `python -m breadth.reclass apply --ids N,M` (edits data/subthemes.csv / themes.csv, one sub-theme per stock, logs to
  data/reclass_log.csv), rebuild, commit, push; "reject reclass N" → `reclass reject --ids N`. Decided tickers stay off the worklist 90 days.
  `python -m breadth.reclass list` shows proposals + status. Test `test_theme_upkeep_reclass`.
- **v2 page** — ON HOLD since Oct 29, 2026 (Adam: "you don't need to update that anymore, we will come back to it"). It still builds
  automatically from the shared payload; don't add new cards to it. (Oct 28, 2026; Adam approved "Option B": a redesign beside v1, same data) → `v2site.py` + `v2_template.html` → docs/v2/index.html
  (served at /breadth-monitor/v2/), built at the end of every `site.build` from the same payload (`slim` keeps only what v2 shows, ~1.4 MB;
  each section built separately (`put`), a failing one shows "appears after the next data run"). 6 main tabs with sub-tabs, hash routes like
  #groups-themes, last sub-tab per tab remembered (localStorage v2sub). ALL pages built (Oct 28): Today (proven posture, your trades = Launch
  picks + lined-up buys, groups in BUY, key numbers) · Market: Breadth, Money flow, Macro, Pre-market & live · Groups: Themes (v1 Themes table
  rebuilt + lifecycle Stage + sector filter, click a row for its stocks), Lifecycle, Lighting up, Stair steps, Rotation, Timeline · Setups:
  All setups, Launch list, Box trades, Lined-up & dips, Strength on weakness, Record volume, Export lists (pick lists → one TradingView file)
  · Read: Latest (../story.json), Trade stories (../stories.json), Earnings, Archive · Lab: Experiments, Evidence (registry ladder), Research
  log (research/R-*.md). Evidence badge on every page. Shared `sortTable` with a sub-theme dropdown filter; "⬇ TradingView" = .txt download +
  copy. Light / dark / auto (localStorage v2theme); phones get a bottom tab bar.
  LIVE (Oct 28): payload `live` {url = config.LIVE_CSV_URL, pulse, etfs}; the page fetches the Google sheet (same parser as v1, no anchors)
  and ../premarket.json (every 2 min while relevant, `liveTick`). `liveMode()`: "live" / "closed" = sheet session newer than S.asof (open /
  after the close), "pre" = today's Yahoo snapshot before 9:30, else official close; header badge (`setMode`). `applyLive` pushes quotes into
  the data (originals kept): stock price/today, group Today column = avg of members with quotes (header reads Live / Pre-mkt), lined-up rows
  redone by `luState` (same math as lineup.state / v1 lineupState: live 9/21 EMAs, sheet column L low; adds "over the trigger"), picks.
  Live pages re-render in place (`LIVE_PAGES`, skipped while typing). Market → Pre-market & live (`pageLive`): futures/macro before the open or
  index pulse after, theme-stock breadth, strongest/weakest sub-themes, sector ETFs, movers ≥ 1 ADR (gap + steady flag pre-market).
  SEARCH (Oct 28): header box (#q, "/" focuses) → tickers / sub-themes / themes; any ticker link (a.tk) opens the drawer (`openTicker`: price
  live, RS, 5/30d, off high, vs 21 EMA, ADR, its groups with stage, setups & plan lines, lists it's on, TradingView chart link); a group jumps
  to the Themes table opened on it. Phone: drawer is a bottom sheet. Prototype history: branch `v2-prototype`. Test `test_v2_page_builds`.
  Local check: `python3 -c "import json; from breadth import v2site; v2site.build(json.load(open('docs/data.json')))"`, then
  `git checkout -- docs` before committing.
- **v3 page** (Oct 30, 2026; Adam: "start over on the new dashboard ... go tab by tab and rebuild it; Themes first, as a sub under a
  'Groups' parent; take out the AI scorecard") → `v3site.py` → docs/v3/index.html (served at /breadth-monitor/v3/), built at the end of
  every `site.build`. NOT a copy: generated from the v1 `template.html` with checked text swaps (`SWAPS`, each must match exactly once or
  the build fails), so v1 card fixes reach v3 automatically and v1 content is kept (v2's flaw was missing content). Navigation = parent
  tabs (`.ptabs`) → sub-tabs (`nav.tabs`, sticky; buttons for other parents hidden; last sub per parent in localStorage `v3sub-<parent>`).
  Only tabs in `NAV` exist on v3 — add one per rebuilt tab once Adam approves. Now: Groups → Themes (v1 Themes tab minus `aiScoreCard`).
  The AI scorecard itself stays on v1 and in the story fact sheet. Test `test_v3_page_builds`.
  Oct 30 additions (v3 only): page width min(1760px, 96vw) (v1's 1180px looked narrow on Adam's wide screen); compact long / short
  side cards (`pulseCard` swapped, v1's kept as `pulseCardV1`: one header row score + label + meter + sparkline, parts as chips, notes
  on hover; ~115 px tall vs ~410); header "☀ Light / ☾ Dark" switch (localStorage "theme"; first visit follows the device).
  **Theme Dash** (Groups → Theme Dash, Oct 30; Adam showed Deepvue's highs/lows-by-group panel: "click the ticker and the chart comes up"):
  `breadth/v3_themedash.js` (injected before `renderTab`, `renderThemeDash`). Top: new 52-week highs vs lows bar among theme stocks; chips Group
  by Sub-theme / Theme · Show New highs vs lows (two columns: groups making highs / lows, most first) / Within 5% of high / Every stock · Sort
  (Strength / Today / 5D) · search. Ticker chips tinted by today's move, ▲/▼ = new high / low; click → left sticky chart panel = TradingView
  `widgetembed` iframe (daily, EMA + volume; loads from TradingView only on click, nothing added to our payload) + Details (drawer) and
  TradingView ↗. Live: high = Google price ≥ `hi52`, low ≤ `lo52`; official close: `nh52` / `nl52`. New stock fields (strength.py
  `tightness` → `tick`): hi52 / lo52 (252-session max high / min low), nh52 / nl52 (today's high above / low below the prior 251 sessions).
  localStorage tdBy / tdShow / tdSort / tdSel. Phone: chart stacks on top (420 px), clicking a chip scrolls to it.
  **Oracle** (Groups → Oracle, Oct 30; Adam: "3 charts 180D / 60D / 15D side by side; Cohorts pills 180D / 60D / 15 day / 5 day = the
  strongest stocks in that period, shown across all 3 charts"): `breadth/oracle.py` `build(adjusted, theme_data)` (update.py after valuechain,
  ~15 s) → `DATA.themes.oracle` {date, dates (181), windows [180,60,15], cohorts {d180,d60,d15,d5: top 30 tickers}, rows {t: name, sub, rsr,
  r [180,60,15,5 returns], c (181 closes)}, spy, spy_r, overlap (top-20 overlap between cohorts), universe}. Universe = theme stocks $5+,
  $10M+/day (50-day avg $ volume), 150+ closes in the window. Page `breadth/v3_oracle.js` `renderOracle`: chips Cohorts · Show top 10/20/30 ·
  **Top RS cohort** (Dec 30, 2026; Adam: CROs are Strength #3 but only #27 on 30D return): OR_COH key `str` "Top RS" ranks sub-themes by Theme Strength (`DATA.themes.subthemes[].strength`) and stocks by RS Rating (`rsr`, ties by 60D return); built in the browser (`strRank`), works with Weakest, filters, buckets, search and paging; charts still 180/60/15 sessions.
  % / log scale (localStorage orCoh / orN / orLog); 3 SVG charts, each line rebased to 0% at the window start, bold = cohort median, dashed =
  SPY, top-5 legend per chart; hover / tap a ticker (line, legend or table row) highlights it in all three; table with 180/60/15/5D returns,
  ⬇ TradingView. Live: today's Google price appended as the last point (cohorts stay as of the close). Descriptive only. Test `test_oracle_cohorts`.
  Oct 30 evening (Adam): top 15 per cohort (`TOP` 15 + page `OR_TOP`; tried 7 first; no Show chips); View chip Stocks / Sub-themes (localStorage orView): `scohorts` + `subs`
  {name: n, group, strength, r, c = equal-weight index of members with data (mean daily return, clipped −50%/+100%), members (best 180D
  first, 12)}; live sub-theme point = last index × (1 + avg live move of its members). ADRs now included (is_stock is False for ADRs; only
  names with ETF / Fund / Trust or no name are dropped) — same filter on Theme Dash. Theme Dash: chart WEEKLY (opens on a rolling 34-month span, `TD_RANGE`, = back to Jan 2024 as of Oct 30) and on the RIGHT (phone: on
  top); highs/lows view shows "+N more" per group to reveal the rest of its members.
  Oracle sub-theme picker (Oct 30, Adam: "select a sub-theme and have its stocks show below"): in Sub-themes view, clicking a table row
  or the dropdown (all sub-themes in any cohort, localStorage orSub) shows "Stocks in X": the same 3 charts for its members + a table + ⬇
  TradingView. `subs[g].members` = ALL members (best 180D first); every member of a listed sub-theme gets a `rows` entry (~300 rows, ~500 KB).
  Chart code shared via `drawGrid(keys, seriesFn, label, short)`.
  Strongest / Weakest toggle (Oct 30, Adam): chip "Side" (localStorage orSide); payload `wcohorts` / `wscohorts` = bottom 15 by the same
  return, worst first; rows / subs include them (~520 rows, ~840 KB). Weakest lists surface unrecorded corporate actions (Oct 29: CTVA
  77.65 → 12.57 Oct 1 (spin-off?), PRIM 202.9 → 101.2 May 6, XP 30.4 → 15.7 Oct 26, RUN, AGX/STRL jumps) — check data/splits.csv.
  Sub-theme pager (Oct 31, Adam: "run through all the sub-themes 15 at a time"): payload keeps EVERY sub-theme (3+ members, ~138) +
  `sall` {cohort: all sub-themes best first}; page `ALL` / `U.pg` (not saved; resets on Side / View / Cohort): ◀ Prev 15 / rank chips
  1–15, 16–30 … / Next 15 ▶, rank column continues (16, 17 …), overlap line on page 1 only. Oracle payload ~1.8 MB (1,071 rows).
  Click speed (Oct 31, Adam: "a delay when I click"): v1 `trailHTML` bars use color-mix instead of opacity (2,500 semi-transparent
  bars cost ~0.6 s of compositor "Layerize" per Themes click; 4×-throttled click 1.1 s → 0.2 s). Theme Dash repaints in place
  (`paint`, `TD_PAINT`; v3 swap in `rerenderPanel`) so chip clicks and live refreshes don't reload the TradingView iframe.
  Avoid inline `opacity` on repeated small elements — use color-mix / rgba colors.
  30D cohort + ACCELERATING filter (Oct 31, Adam: "a 30-day cohort" + "filter for groups like Defense IT / IT Services starting to accelerate;
  catch runners like Cloud Communications"; card R-2026-10-31-accelerating-groups, layer `oracle_accel`, info): `COHORTS` adds d30, returns
  `RETS` = 180/60/30/15/5 (r arrays now 5 long). `acc_tag(rel)` (rel = price ÷ SPY; index ÷ SPY for sub-themes): accelerating = 15-session pace
  > 60 > 180 pace, 15-session rel > 0, 60-session rel ≥ +10% (`ACC`); strong = 60D ≥ +10%; stage early (180D rel < +25%) / running; start =
  first fire of the episode (30-day gap), on20, v [180, 60, 15]. Rows / subs carry `ac`; rows `lq` (liquid); every liquid stock gets a row;
  `rall` = every liquid stock ranked per cohort. Page: chips Filter All / ▲ Accelerating vs SPY / · early / Strong 60D (counts; localStorage
  orFlt), stocks page through `rall` when a filter is on (> 12 pages → "page x of y"), "Vs SPY" column (`orAccCell`) in every table, note with
  the evidence. Study tools/oracle_study/accel.py: accel + 60D ≥ +10% → +4.9% vs avg group 40d (t 4.3, halves +5.5/+4.3), but groups equally
  strong on 60D without the speed-up did as well (−0.8 pts, n.s.) → the edge is plain 60D strength; median episode ≈ flat (fat tail:
  Memory, Custom Silicon, Cloud Comms fired Mar 6 2026). Oct 30: 13 groups on (IT Services early since Oct 15, Defense IT early since Oct 22).
  Oracle payload ~2 MB (1,099 rows).
  Find box (Oct 31, Adam: "find a specific sub-theme in here"): `.orq` input (not saved, 250 ms debounce, refocused after the redraw) → `qHit`:
  sub-themes by name / group / a ticker they hold; stocks by ticker / company / sub-theme (3+ letters). A search looks through the full
  ranking (`sall` / `rall`) for the chosen side + cohort and ignores the Filter row; pager + picker follow it; tickers in < 3-stock
  sub-themes (e.g. NVDA, AI Accelerators & GPUs) get a "switch to Stocks" note.
  Tables scroll in their own box (Oct 31, Adam: "can't see the graphs past ~17 names"): `.ortable .scroll` max-height max(280px, 100vh − 560px),
  sticky header (border-collapse separate), so the charts above stay on screen while hovering rows.
  BUCKETS (Oct 31, Adam: "bucket a list of sub-themes, e.g. Emerging, show only those, then pick the ones I think are mature"): his own named
  lists of sub-themes in localStorage `orBuckets` {order, m: {name: [sub-themes]}} (default empty Emerging + Mature; selected `orBk`). Bucket chip
  row under the filters (All sub-themes / each bucket with count, + Add, Rename, Delete (click twice), Backup / restore = JSON copy-paste between
  devices). A bucket narrows both views (stocks view = stocks whose sub-theme is in it) and combines with Filter; a search ignores it. Sub-theme
  table "Buckets" column + the "Stocks in X" card carry toggle pills (`orBkPills`, a sub-theme can sit in several); stocks view tags the sub-theme.
  Per browser only (nothing stored in the repo).
  Time axis (Oct 31, Adam): `.orxaxis` under each chart + faint vertical lines: months on 180, dates every 10 / 5 sessions on 60 / 15.
  Today + ADR columns (Oct 31, Adam): every Oracle table has "Today" after 5D (live move when `liveActive()`, else the last session's move
  from the closes, header says which; SPY row too); stock tables add "ADR · 20 day" (rows `adr` = stocks `adr` %). Stock rank # continues across pages.
  **Stocks parent** (Oct 31, Adam: "another parent for stocks, start with the stocks table like the original dash"): NAV ("stocks", "Stocks",
  [("stocks", "Stocks")]) = v1 `renderStocks`. Shared template (v1 too): chips "Accelerating vs SPY" All / ▲ Sub-theme accelerating · early /
  Sub-theme accelerating / Stock accelerating · early / Stock accelerating (`ACF`, from `DATA.themes.oracle` subs/rows `ac`; localStorage stAcc)
  + `.accbox` listing the sub-themes (click one = sub-theme dropdown). Themes table search (v1 too) now finds a ticker (exact) or company name
  (3+ letters): groups holding it show "has NVDA" and open their stock list (`tickHits`).
  Oct 31 (Adam): Stocks → **Setups** sub-tab (`ssetups`, `renderStockSetups` in breadth/v3_tabs.js) with a THIRD row of tabs (`.tabs3`,
  `V3_SETUPS` [key, label, render]; localStorage v3setup) — only "Lined-up buys" (v1 `lineupCard` + liveBar) so far; add setups there one at a
  time. Groups → **Rotation** sub-tab (`grotation`, `renderGroupRotation`) = only v1 `moneyTodayCard` ("nothing else from that old tab for now").
  Lined-up buys accelerating filter (Oct 31, Adam; shared template, v1 too): chips All / ▲ Group accelerating · early / ▲ Group accelerating /
  ▲ Stock accelerating · early (`LUF`, from oracle subs/rows `ac` by row `g` / `t`; localStorage luAcc), counts per chip, "▲ group accelerating ·
  stage · since" line under each name; empty-filter message. Oct 30: 35 lined up, 11 in early-accelerating groups.
  Groups → Rotation also has **Stocks: where the dollars went** (Oct 31, Adam: "inflow and outflow of dollars for the top 20 stocks in each
  of the periods" → then "a single table like the sub-themes rotation table, select the time frame"): `rotation.money_stocks` →
  `rotation.mstocks` {date, windows [{k 3/5/15/30/90, since, spy %, in, out, in_size, out_size: rows [t, net $M, share %, price %, avg $M/day,
  up days, $ volume vs the 50 sessions before]}], names, deals (data/aimon.json exclude = being acquired), rules}; every universe + theme stock
  $5+, $20M+/day (size ranking $100M+/day), ETFs out. Page `moneyStocksCard` (v3_tabs.js): ONE table, chips Window (msWin, default 30) / Show
  coming in · going out (msDir1) / Rank by Dollars · For its size (msBy); columns change, vs SPY, up days, $ vol vs normal, net $, share, avg $,
  RS, "Also top 20 in" other windows; "deal" tag; ⬇ TradingView. ~25 s per build. Descriptive only.
  Oct 31 fix (Adam: "still don't see Apple when sorted by flow" — he was on For its size, where header sorting only re-sorts those 20): each
  side is now ONE list = top 20 by dollars ∪ top 20 by share (~35–40 rows); Rank by only sets the order (chip click clears AUTOSORT for the
  card); rows need 20+ sessions of history before the window (new listing AIOK showed 7,141× normal volume); table scrolls with a sticky header.
  Stocks → **Leadership** sub-tab (Oct 31, Adam; `sleaders`, `renderLeadership`) = v1 Market health card (`healthCard`, `DATA.themes.leadership`).
  Dec 19, 2026 (Adam: Post-Quantum Security in the table, charts still showing an older pick): the stocks panel follows the visible
  sub-theme list (a saved pick not in it falls back to row 1 unless chosen from the dropdown, `U.subPin` / ls orSubPin); clicking a ticker
  inside a sub-theme row picks that row and highlights the ticker.
- **Tab speed (Nov 7, 2026; Adam: "v3 is pretty slow, a couple seconds per tab click")** (template.html, v1 + v3): each tab renders into
  its own `.pane` inside `.panel`; leaving a tab only hides it (`.panel > .pane:not(.on) { content-visibility: hidden }`, which keeps the
  browser's layout), so returning is a style flip. `PANES[tab] = {el, ver}` is reused only while `ver === VIEW_VER`; `bumpView()` (every
  `rerenderPanel`, and when LIVE / PM / anchors / macro brief / story / stories / futures / positions data arrives) drops all hidden panes.
  `warmTabs()` (v3 only) pre-renders the current section's other sub-tabs + each section's remembered sub-tab in idle time, laid out off
  screen at full width (`.pane.warming`), skipping tabs that fetch side files when drawn (`WARM_SKIP`: premarket, intraday, readout).
  In-pane lookups use `PQ(sel)` / `panel.querySelector`, never the whole document (hidden panes hold duplicates). In Play draws the top
  120 rows (`IP_PAGE`) until "Show all". Measured headless (4× CPU throttle ≈ a laptop): In Play 2.1 s → 0.05 s, Themes 0.8 s → 0.02–0.2 s,
  most tabs 10–50 ms unthrottled. Scripts: rebuild the page from docs/data.json + Playwright timing (see the Nov 7 chat).
- **v3 Nov 4, 2026** (Adam): **Market parent** = Breadth / Pre-market / Intraday (v1 renderers). v3 lives in docs/v3/, so v3site rewrites the
  side-file fetches (`REL_FILES`: premarket / futures / story / stories / anchors / agent macro brief) to `../` (each must match once). v3
  opens on the last tab used (localStorage v3tab; first visit Themes). **Oracle gets pre-market + intraday** (`orSession`): live Google rows
  while `liveActive()`, else Yahoo pre-market rows (`ROWS_OVERRIDE = pmRows()`) when `PM.date` is today; last chart point, Today / "Pre-mkt"
  column and a new **Today cohort** (`d1`, ranked client-side by the session move, liquid rows; pre-market quotes with < 3 active 5-min bars
  left out). fetchPM refreshes on the Oracle before the open. **Deals / pinned stocks** (`strength.deal_reasons`: aimon.json exclude or
  10-session ADR < `config.DEAL_ADR10` 0.8%; stock field `deal`) are out of lists.strongest, Leaders and Oracle rankings (rows keep `deal: 1`).
  **Stocks → Strongest** (`renderStrongest`, `breadth/unseen.py` → `DATA.themes.unseen`): every liquid RS 90+ stock (`lists.strong_all`,
  uncapped) + Oracle top 20 on 60D / 180D, "On these lists" (trade setups, boxes, SoW, Launch, Best setups, dips, lifecycle, Leaders, bursts /
  anticipation / EPs / strongest top 40, Oracle top 15), "on no list" + "New leaders you haven't seen" (RS crossed 95 or entered the Oracle
  top 20 in 5 sessions; oracle `prev20`). Reclass worklist: top 40 unfiled by RS + every $100M+/day unfiled name (`n_big` 60).
  RS formula check: card R-2026-11-04-rs-sheet-vs-dashboard (keep our RS). Test `test_unseen_and_deals`.
- **Pop watch** (Nov 4, 2026; Adam: "sub-themes pop and then I forget them … that's exactly when I need to be grabbing them"; card
  R-2026-11-04-pop-watch, info) → `breadth/popwatch.py` `build(adjusted, theme_data)` (update.py, ~70 s incl. the study) → `DATA.themes.popwatch`,
  v3 Groups → **Pop watch** (`renderPopWatch` in v3_tabs.js). Pop = the Runners rule on the official close (`runners.CFG`); each sub-theme stays
  `POP_DAYS` 25 sessions; state running (within 0.5 group ADR of the post-pop high) / pulling back / gave_back (under the pop-day open); rel = vs
  SPY since the pop close; names = lifecycle `stock_frames` base members with Lined-up fields → page `lineupState` tags live; `live_today` = groups in
  data/runner_log.csv today. Study: post-pop dips +0.19R ≈ no-pop dips +0.18R (t 1.27) → a memory, not an edge. Test `test_pop_watch`.
- **Since the bottom** (Nov 7, 2026; Adam: "a tab dedicated to analyzing the themes that emerge starting from the beginning of the day 11/6 …
  money flow, EMAs etc. This date may change" + "since 11/5 because I want it to include 11/6"; card R-2026-11-07-since-the-bottom, untested)
  → `breadth/emerge.py` `build(adjusted, theme_data, start=None)` (update.py after popwatch, ~45 s) → `DATA.themes.emerge` {date, days (45),
  pre 20, start (first session counted; default `config.EMERGE_START` "2026-11-06" = base Nov 5 close), bench {SPY, QQQ, IWM: closes},
  subs / themes {name: members with data, 3+}, parent {sub: group}, rows {t: c (45 closes), dv / b50 ($M, last 25), e (EMA 9/21/50 seeds at
  the day before the last 25), hs (max close of the 63 sessions before the closes), rs, sub, nm}} (~0.75 MB, 1,065 stocks). Liquid theme /
  sub-theme stocks $5+, $5M+/day 50-day, ETFs and deals out. Page `emergeCalc` / `renderEmerge` (v3_tabs.js): picker "Since the close of"
  (last 25 closes, localStorage emStart; "Back to" default), View Sub-themes / Themes, Sort; group table (score, since, vs SPY, % up, % > 21 EMA
  + change, % > 50, up-$ share, $ vol × normal, new 3-month closing highs, into the bottom, won back, spark from 10 sessions before the base,
  leading stocks; click a name = its stocks); stock table (Which / Only / Sort chips, 80 rows until "Show all", ⬇ TradingView); Day by day
  (best 6 / worst 3 sub-themes each session vs SPY). Live: Google price appended as a session. Emergence score = rank percentiles 35% vs SPY,
  20% up-$ share, 15% % up, 15% % > 21 EMA, 15% new-high share, groups < 8 stocks shrunk toward 50 — untested. Test `test_since_the_bottom`.
- **Heavy lifters** (Nov 8, 2026; Adam: "of what's going up, what are the largest, having the most contribution to the upside" then "a tab
  that shows these stocks and the next tier, and which ones are pulling back into their EMAs for good setups") → `breadth/heavy.py`
  `build(adjusted, theme_data)` (update.py after In Play) → `DATA.themes.heavy` {date, win 30, spx_cap ($B, S&P members), bench (SPY
  closes), rows {t: c (31 closes), h / l (last bar), e (EMA 9/21/50 last close), e21p (21 EMA 5 sessions back), adr, cap ($B, Google via
  `strength.mega_caps()` = data/close_snapshot.csv), spx, rs, sub, sec (index_members.csv), nm}} (~236 KB, ~512 stocks). Page `heavyCalc` /
  `renderHeavy` (v3_tabs.js): Window 3 / 6 weeks, Show top 25 / 50 / all gainers, Only (★ setups / at an EMA), Sort; header = SPY, index
  points added by gainers vs losers, top drags, sector points (click a sector in the table to filter). $ added = cap × (1 − 1/(1+r));
  index pts = $ ÷ total S&P cap. EMA spot (ADRs; live steps the EMAs with the Google price): Below 50 (< −0.25) · At 50 (≤ 0.75, under the
  21) · Between 21 & 50 · Wicked 21 / 9, reclaimed (low under, close over within 1 ADR; end of day only) · At 21 / At 9 (±0.5) · Extended
  (> 3 over the 21) · Above 9. ★ Setup = a pullback tag + up over the window + 21 EMA rising + above the 50 (or At 50) + 1+ ADR under the
  10-session closing high. Untested. Test `test_heavy_lifters`.
- **Point moves on tiles** (Nov 9, 2026; Adam: "show the change, i.e. Nasdaq moved +231 pts"): template.html `ptMove(now, prev, unit)` +
  `PT_UNIT(k)` (indexes / index futures "pts", ETFs "$", commodities / yields / FX plain units); Pre-market futures tiles (Yahoo last vs
  prior settle), ETF tiles and the Morning read "Futures:" line (now with the Dow), Intraday Market pulse tiles (price − closeyest).
  `intraday.PULSE` gained ^IXIC (Nasdaq Composite, INDEXNASDAQ:.IXIC) and ^DJI (Dow, INDEXDJX:.DJI) — they reach the Google sheet via
  data/live_sheet.csv on the next build.
- **v3 Stocks → Setups** (Nov 10, 2026; Adam: "put the episodic pivots setup in our setups tab and add a feature where you can download those
  (along with the lined-up buys) and any other setups we end up putting in there"): `V3_SETUPS` entries are [key, label, render, ticks];
  `ticks()` returns TradingView sections and feeds the counts on the third-row buttons and the "⬇ All setups" button (`setupsDownloadAll`,
  one file, each setup its own section(s)). New setups only need a ticks function to join. Tabs: Lined-up buys (`lineupTicks`: triggered /
  in the EMAs / approaching) · Episodic pivots (`epV3Card` from `DATA.themes.lists.eps`; chips Universe / When / Holding (since ≥ 0);
  own ⬇; `epTicks`: last session / last 5 sessions; follows the chips). EPs stay a watch list (faded in every regime without a catalyst check).
- **Market → Checklist** (Nov 11, 2026; Adam: "an intraday checklist figuring out which direction the action is pointing towards"):
  `checklistCalc` / `renderChecklist` (v3_tabs.js), browser only. Universe = DATA.themes.stocks ($5+, $20M+/day) with a live Google row;
  outside the session it reads the last close (`today`, SPY from `themes.bench`). 13 checks, each +1 / 0 / −1: participation (60/40%),
  4% movers (2:1), median stock vs SPY, RS 90+ share up, top-10-Strength sub-themes green, beaten-down (30%+ off highs) vs near highs
  (within 5%), up-$ share, gap-ups above their open, share above the 10:00 snapshot (`at10`), SPY/QQQ/IWM vs open, IWM − SPY, VIX, ^TNX.
  Verdict: Broad rally (60%+ up, RS 90+ 55%+ up, score ≥ 4, not rotation) · Narrow pop (SPY up with < 50% of stocks up, or "beaten-down
  rotation" = beaten-down check and leading-groups check both −1) · Broad selling · Leaning up / down (±3) · Mixed. Untested thresholds.
- **v3 Brief parent** (Nov 14, 2026; Adam: "a new tab before Market for the read-out and trade stories … Brief is great"): `v3site.NAV[0]` =
  ("brief", "Brief", [readout, stories]) — the v1 renderers `renderReadout` / `renderStories` (story.json / stories.json via REL_FILES). First
  visit still lands on Themes (last-used tab after that).
- **v1 → v3 carry-over** (Nov 15, 2026; Adam: "anything in v1 that's not in v3 we should bring over before I trim v1?" → all four
  groups): Stocks → Setups gained Best setups (`renderBest`), Launch list (`renderLaunch`), Trade setups (`renderTrades`: dips, RS pullback,
  EMA odds, playbook, setup lists, box, SOW, tag stats, record volume, backtest), Leaders & bursts (`renderSetups`), Record volume
  (`hveCard`), each with a ticks() for "⬇ All setups" (`bestTicks`, `launchTicks`, `tradeTicks`, `momentumTicks`, `hveTicks`). Groups →
  Rotation now also shows ignition, rotation ideas, money flow (RRG), pair chart, timeline; new Groups → Stair steps (`stairsCard`) and
  Groups → Biotech (`renderBiotech`). v1 renderers reused unchanged, so v1 must keep building until they move into v3 files.
- **Brief as a news site** (Nov 15, 2026; Adam: "the brief and trade stories in a cleaner format, almost like a news website"): Brief =
  Front page (`renderFrontPage`: masthead, latest story.json chapter as the lead article (deck = first 2 sentences, "**Label:**" paragraphs
  → section heads via `newsBody`), rail = open trade stories (click → `NEWS_OPEN` → Trade stories article; `v3Go` redraws the cached pane),
  Coming up (stories' future catalysts), Earlier editions (last 12 chapters, click to read)) · Trade stories (`renderNewsStories`: magazine
  grid, lead story full width, resolved below; click → article = header + `storyCardFull` body restyled) · Read-out (unchanged, live tools).
  Styles in v3site CSS (`.news`, `.masthead`, `.nbody`, `.ncard`, `.art`); Newsreader serif added to the Google Fonts link (v3 only).
- **In Play** (Nov 5, 2026; Adam, after a Lance Breitstein transcript: "Let's have In Play under the stocks tab") → `breadth/inplay.py`
  `build(adjusted, theme_data)` (~70 s) → `DATA.themes.inplay` {date, days, rows, n, counts, pool {t: [adr, v50, sub]}}, v3 Stocks → **In Play**
  (`renderInPlay` in v3_tabs.js). Universe stocks $5+, $10M+/day (no deals), last 5 sessions: news = gap ≥ max(3%, 1 ADR) on 2.5x vol
  ("Earnings" when catalysts.json has that date); technical = fresh 52-wk-high close (none in 20) or a 60-session high out of a 40-session
  ≤ 6-ADR base, on 1.5x, breakdowns mirrored; volatility = range ≥ 2 ADRs on 2x vol, or < 120 sessions listed. Live: `pool` lets the page flag
  "Today" (move ≥ 2 ADRs, or gap ≥ max(3%, 1 ADR) with paced vol ≥ 2x); before the open Yahoo pre-market (≥ 6 active bars). Chips Why
  (multi) / Direction / When / RS / search (localStorage ipWhy/ipDir/ipWhen/ipRs), ⬇ TradingView, "On these lists". Descriptive only;
  test "same setup, in play vs not" queued in ROADMAP. Test `test_in_play`.
  Ranking (Nov 7, Adam: "score the in play so it's sorted with the best at the top"; card R-2026-11-07-inplay-score,
  tools/inplay_study/score.py): `inplay.RANK` / `rank_marks` → rows `rank` (−3…+2) + `rank_why`; +1 sub-theme top third on 63-day return
  (`top_groups` in the payload), +1 within 15% of the 52-wk high, −1 spike in the window (gap 10%+, day +20%+, 20x vol), −1 ADR > 10%,
  −1 30%+ off the high (only traits with the same sign in both halves). Rows sorted rank → newest → activity → RS; `pool[t]` gains hi52 so
  the page scores live-only "Today" names too. Page: Score column + Sort chip Best first / Newest first (localStorage ipSort). Test `test_in_play_rank`.
- Dec 17, 2026 (Adam, after Sean's CBRS wedge-pop chart): CBRS (Cerebras, IPO May 2026) → sub-theme AI Accelerators & GPUs; themes AI Broad, Semiconductors, AI Data Center - Systems. It had been on no theme, so no scan saw it.
- Dec 9, 2026 (Adam: "that subtheme we'll want to watch"): sub-theme Quantum → "Post-Quantum Security" (LSCC, LAES, ARQQ moved from Quantum Computing, BTQ) + QNT into Quantum Computing; theme "TECH - Post-Quantum Security" (CSCO LSCC MCHP STM LAES ARQQ BTQ QNT). Catalyst: Anthropic lattice paper Nov 30 + NSA/CISA/ONCD Dec 2 'accelerate PQC'. Dec 12 (Adam, @Venu_7_ PQC post): theme + PANW FTNT IBM FFIV AKAM (PQC in network/cloud security, firewalls, app delivery, edge; sub-themes unchanged, so the PQC sub-theme stays pure-play). Venu's distance-from-high table matched our Dec 11 closes.
- Dec 8, 2026: theme "AI & ROBOTICS - AI Revenue Wave" (34 names from Adam's @Venu_7_ "Who turns AI into revenue" map; 200-day figures matched our closes) added to `airev.THEMES`; DBX TTAN NAVN → Enterprise SaaS, LFTO → Social & Ad Platforms.
- **Focus list · "Don't miss"** (Dec 27, 2026; Adam: "I want to make sure I don't miss tomorrow ... add them to the dashboard brief and front page"): data/watchlist.json `focus` {set, for, groups:[{name, why, tickers}]} → `lifecycle.focus()` → DATA.themes.lifecycle.focus + `focus_rows` (focus-only names kept OUT of `live`, so no Lined-up rows or phone alerts; names already lined up or on the watchlist get `focus` on their live row). v3: `focusCard()` always open at the top of Brief → Trade now (live state via `lineupState`), `focusRail()` first in the Front page rail. Replace the groups to change it. `⬇ Don't-miss list` button (card header + rail, `focusDownload` → `tsDownload`): TradingView file, one ###section per group, duplicates listed once.
- **AI Revenue setups** (Nov 5, 2026; Adam: "a separate tab for AI Revenue Setups where we look for all these stocks coming back into EMAs")
  → `breadth/airev.py` `build(adjusted, theme_data)` (~60 s, after lifecycle / aimon / popwatch) → `DATA.themes.airev`, v3 Stocks → **AI Revenue**
  (`renderAIRev`). Names: aimon pool (verified AI revenue line, with the market's in / out verdict) + "Enterprise AI SaaS" / "AI Monetizers" theme
  members + rewarded software / IT reports (earnings.frames reaction up) in 20 sessions. Rows carry the Lined-up fields (c, hi, lo, e9, e21, adr,
  t3, t0) so the page runs `lineupState` live; plus up (21 > rising 50), RS, sub-theme lifecycle stage / signal, pop, last report, next earnings.
  Chips Show (in the EMAs / + near / all) · AI revenue (direct / indirect) · Source · Trend · RS · Group (BUY groups). Live "gap today" tag.
  Nov 5 (Adam: "widen the scope … ACN is benefitting"): INDIRECT = every member of `airev.SERVICES` (IT Services & Consulting, India IT
  Services, Defense IT & Services) as "AI services (indirect)", row `kind` direct / indirect; a second card "On the list · waiting for a
  pullback" lists every name not in the EMAs (closest to its 9 / 21 first) so nothing disappears (ACN was hidden 1 ADR over its 9). AI filter untested;
  the BUY-group filter is the tested part. Open question (Adam, Nov 5): merge Pop watch pullbacks + Lined-up buys + AI Revenue into one
  EMA-dip engine with "why this group" tags (pop adds nothing: +0.19R vs +0.18R; BUY groups +0.85R vs +0.11R).
- **Trade warehouse · step 1** (Nov 4, 2026; Adam's VEEV weekly chart: "daily or weekly EMA pullback, and when?"; card
  R-2026-11-04-daily-vs-weekly-dips, status doesnt): `tools/warehouse/PLAN.md` (v3.1, pre-registered; independent reviewer 55% → 78% → 85%
  before building; Adam: build once the plan scores high enough), `monthly.py` + `.github/workflows/monthly_levels.yml` → data/warehouse/
  monthly.json (raw Yahoo monthly bars; range=max comes back quarterly / weekly for some tickers → `build.norm_monthly` puts each bar in its
  END month), `build.py` → data/warehouse/episodes.parquet (one row per leader pullback episode: D / W / W2 trades under Adam's management +
  20-session exit, P_D / P_W / P_DW, hit_supply, room, ext, market group), `study.py` (power gate before outcomes, H1, robustness,
  exploratory) → results.txt. H1 (wait for weekly after a stretched run into supply) doesn't work (−0.03R); in that cell both entries lose.
  Leads: extension at the leg high (top third ≥ 2.5 weekly ranges over the weekly 21) loses on both entries; room < 5% to the next old peak
  daily −0.25R vs weekly +0.15R; strong breadth helps; fixed 20-session hold beat the 10-EMA trail on daily dips. Independent recompute 60/60.
- **Rotation stage rewritten** (Oct 30, 2026; Adam: "energy/oil was showing Early but it's been climbing all year"): the sheet's rule
  (today > 0 and 30D > 5% → Early) called any up day in a year-long leader "Early". `themes.rotation(today, d5, d15, d30, d90, d180)`
  (`ROT_RULES`) + page `rotationOf` (mirror): established = 90D ≥ 10% or 180D ≥ 20%; Cooling (key "Late / Cooling") = established and
  (5D and 15D < 0, or 30D < 0); Early = NOT established, 30D > 5%, 15D > 0; Late / extended (new key "Late / Extended") = established,
  90D ≥ 30% or 180D ≥ 40%, 30D > 0; Mid = established, 30D > 3%; else Neutral. Today's move ignored. Descriptive only (Market pulse
  counts); not backtested. Oct 29 data: ENERGY - Oil Neutral/Early → Late / extended; Software, AI Monetizers cooling → Late / extended.
- `site.py` + `template.html` single self-contained page. **Layout since Oct 29, 2026** (Adam tried v2 and preferred v1's content: "organization
  was the biggest flaw, not the content"; every card kept): 10 tabs `TABS` = Read-out (default), Breadth, Pre-market, Intraday, Themes, Rotation,
  Biotech, Setups, Stocks, Trade Stories. Setups = `renderSetupsAll`: part 1 Best setups (`renderBest`), 2 Trade setups (`renderTrades`), 3 Launch
  list (`renderLaunch`), 4 Leaders & momentum (`renderSetups`), with `partDiv` headers; `ONCE` / `once()` stops the live bar and Launch picks card
  from repeating. Themes = `renderThemesTab`: View chips table (`renderThemes`) / browse (`renderBrowse`), localStorage themesMode. Old hashes
  (#best #trades #launch #browse) map through `TAB_ALIAS` / `tabOf`. Every tab: `decoratePanel` (called by `renderTab`) adds a sticky "On this
  page" jump bar (cards' titles via `cardTitle`: .head h2 / .kicker / summary, badges stripped) and a ▾ fold button on each card (state per
  tab+title in localStorage "folds"); tabs bar is sticky. Header: ticker search (#tq, "/" focuses → `openTicker` drawer: live price, RS, groups
  with Strength + lifecycle stage, every setup / list it's on with plan, positions, TradingView link) and a Theme: Auto/Light/Dark button.
  **My positions** (`posCard` at the top of Read-out and Intraday; `posState` rules: stop / near stop, under 10 or 20 EMA (live EMAs during the
  session, "decides at the close"), day 3–5 partial, break-even after a partial) read Adam's trades from the "Positions" tab of the live sheet
  (gid 810220388; `config.POSITIONS_CSV_URL` / `POSITIONS_EDIT_URL` → payload `pos_url` / `pos_edit`; columns ticker | bought | entry | shares |
  stop | sold | setup | notes + GOOGLEFINANCE price / closeyest / low / high). Nothing about positions is stored in the (public) repo.
  EOD references `breadth/positions.py` `refs` → `DATA.themes.posrefs` {date, dates (40), rows t: [close, e10, e20, adr %, high, low]}
  for every $3+/$2M+ ticker (test `test_position_refs`). TradingView export modal unchanged.
- `data/themes.csv` (theme,ticker,role) 81 themes · `data/subthemes.csv` (group,subtheme,ticker) 156 peer groups (Oct 15: every S&P 500 / Nasdaq-100 member now has one — 258 added, 29 new groups e.g. Mass Merchants & Grocers (WMT, COST), Beverages, Tobacco, Household & Personal Care, Packaged Foods, Home Improvement, Consumer Hardware (AAPL), Asset Managers, Exchanges & Financial Data, Insurance Brokers, Conglomerates (BRK.B), Drug Distributors, Railroads, Chemicals; UNH/ELV/CI/CVS into Managed Care; only dup classes GOOG/FOX/NWS left out. `themes.build` now lists sub-theme-only stocks too (themes = []), so stocks went 861 → 1,117); Oct 31: TW (Tradeweb) added to Exchanges & Financial Data (was in the universe but no sub-theme, so no RS / Oracle row; the reclass worklist cut it at top 40 by RS); MKTX left out (ICE deal, flagged in aimon.json exclude); swept Oct 11: renames PSTG→P, BK→BNY, SATS→ECHO, ERJ→EMBJ; 21 dead tickers dropped; 154 strong names added
- AI themes (Oct 29, 2026; Adam: "Box is what Wall Street wants: companies successfully monetizing AI"): themes.csv "AI & ROBOTICS - Enterprise
  AI SaaS" (software selling AI to enterprises: BOX CRM NOW WDAY ADBE INTU HUBS TEAM SNOW DDOG MDB PATH AI PLTR MNDY ASAN BRZE IOT FIVN INTA)
  and "AI & ROBOTICS - AI Monetizers" (software/platforms that DISCLOSE AI revenue or ARR and are profitable: MSFT GOOGL META AMZN ORCL IBM CRM
  NOW WDAY ADBE PLTR APP ZS EPAM BOX FICO AXON IOT; sources: wiresift.com/ai-adoption/ai-revenue-disclosures Q1 2026, ortent.co outside-in Aug
  2026; chips / AI hardware deliberately left to the AI Infrastructure groups). Themes allow overlap; sub-themes stay one per stock. Refresh the
  Monetizers list each earnings season. Oct 29 (Adam: "they're trying but it's not coming in yet"): NOW (−27%, AI-disruption fears despite a beat), GOOGL (−12%, AI
  capex pushed free cash flow negative) and AMZN (−5% after hours, FCF −$42B) dropped; the market's test is AI revenue that outruns AI
  spending, not disclosed AI revenue alone (MSFT: Azure +48%, FCF still positive). BOX, MNDY, ASAN, BRZE, IOT added to Enterprise SaaS, EPAM to IT Services (were in no sub-theme).
- `aimon.py` **AI Monetizers kept honest by the market** (Oct 29–30, 2026; Adam: "they're trying but it's not coming in yet" + "flag a new AI
  monetizer in the read-out story") → rewrites the "AI & ROBOTICS - AI Monetizers" rows of data/themes.csv each daily run (before themes.build,
  `write=config.LEVELS_ENABLED`) → `DATA.themes.aimon`. data/aimon.json: `pool` {t: note, source} = companies with a documented AI revenue
  line; `status`; `manual` {t: in, date, why} = a hand call that holds until a NEWER big reaction; `exclude` = deal stocks (BRZE → Salesforce,
  PTC → Schneider). Rule (`verdicts`): last big reaction (earnings.frames: gap ≥ max(3%, 1 ADR) on 2.5× volume) in 70 sessions → IN if up on
  the day or above the pre-reaction close 3 sessions later; no reaction → keeps status. Changes → data/aimon_log.csv. `candidates` = rewarded
  reactions (day ≥ 1 ADR, held 3 sessions) outside the pool in EVERY sub-theme (Adam: "not only SaaS, like ACN"; `not_ai` = checked, not AI), "PINNED" flag for takeover-like flat tapes.
  Story fact sheet block AI MONETIZERS (`story.aimon_lines`: members, out + why, CHANGES of the last 3 logged dates, candidates) → chapter
  section **AI monetizers:** (story_guide.md). To add a candidate: research its AI revenue, add to `pool` with note + source. Oct 29: IN BOX
  MSFT META IBM CRM WDAY ADBE PLTR ZS EPAM IOT TEAM OKTA ACN TEM VEEV; OUT ORCL APP FICO AXON (rule), NOW GOOGL AMZN TWLO (manual, Oct 29 reports;
  TWLO −16% after hours on a slower Q4 organic-growth guide).
  AI SCORECARD (Oct 29, Adam: "rank the companies on their AI: size of exposure and growth"): pool[t]["ai"] = {usd ($B a year), share
  (of revenue; 1.0 = AI-native, growth = total revenue growth), growth (y/y), basis, asof, src} filled BY HAND from company reports
  (refresh each earnings season; the story fact sheet asks the writer to quote new AI numbers). `scorecard` = percentile of share 40% /
  growth 40% / log $ 20% among disclosers; needs growth + a size figure, else "not enough disclosed"; tiers leader ≥ 60 / contender ≥ 45 /
  early → payload `aimon.score`, card `aiScoreCard` at the top of the Themes tab (+ market verdict, RS, today / 5 days), story fact sheet
  line AI SCORECARD. Oct 29: PLTR 63, CRM 59, MSFT 59, APP 54, TEM 50, META 48, NOW 48, WDAY 41, ADBE 39; 15 not enough disclosed.
  `python -m breadth.aimon` prints it. Test `test_ai_monetizers_verdict`.
- `tools/` build_themes, build_subthemes, evaluate (v1 vs v2) · `tests/test_pipeline.py` (run directly)


- **Morning podcast** (Nov 15, 2026; Adam: "turn the brief and its sub tabs into a podcast so it's easy to intake on the go" +
  "make it interesting and not lame" + "try different formats each day until I tell you which I like best"). `breadth/podcast.py`
  + `.github/workflows/podcast.yml`. Source = the Brief: latest AM chapter (story.json), agent/macro_brief.json, open stories.json.
  FORMAT LOCKED Dec 2, 2026: `FIXED_FORMAT = "two_host"` (Maya + Jake; Adam: "today's format is the best with Maya, keep this"); `ear()` says every S&P 500 spelling (S&P 500, S&P500, SP500, SPX) as "S and P five hundred", Nasdaq-100/NDX and Russell 2000/RUT in words. Claude scheduled task "Market Monitor · podcast" (Sonnet, ~8:07 AM ET Mon–Fri, after the morning story): `facts` (format guide +
  COMMON_RULES + source bundle) → writes a speaker-tagged script ("MAYA: …") → `check` → `publish --push` (gzip+b64 → podcast.yml).
  Workflow: edge-tts (free Microsoft neural voices, `VOICES` per speaker tag, chunks concatenated) → asset on release `podcast`
  (`--prerelease`, keeps git small; unique file name per build) → `feed --add` rewrites docs/podcast/episodes.json + feed.xml (KEEP 30,
  same-day rebuild replaces, dropped assets deleted). Feed: https://az123-stack.github.io/breadth-monitor/podcast/feed.xml
  (`itunes:block`, public URL like the rest of Pages). Cron 13:40 UTC = backup "basic" read-aloud of today's chapter if no episode.
  FORMATS rotate by trading day from Nov 16 (two_host → huddle → narrative → radio); set `FIXED_FORMAT` when Adam picks. Episode
  titles carry the format name. Info only. Test `test_podcast`.
  **Listen box** (Nov 16; Adam: "a button in the brief for the podcast … I don't otherwise know where to access that" + "the date/time it
  updated"): Front page `podBox(c.date)` under the byline (v3_tabs.js, `.npod` CSS in v3site): `<audio>` of the episode for that edition's
  date (else the latest), format + length, "Updated" = episode `published` in the viewer's time zone, MP3 / Apple Podcasts / Overcast /
  Pocket Casts / copy-feed links (Overcast link dropped: it errors in Safari when the app isn't installed).
  **Audio on Pages** (Nov 16): release assets download as application/octet-stream + nosniff, so Apple Podcasts refused them ("can't be
  played on this device"). MP3s now live in docs/podcast/audio/ (Pages serves audio/mpeg), `ASSET_URL` = Pages URL, KEEP 14 (older
  files `git rm`'d by podcast.yml). Repo grows ~2–3 MB per episode in history; the old `podcast` release is no longer written. Reads ../podcast/episodes.json (refetched every 10 min on the tab).

## pairs.py · Ratio watch (Nov 18, 2026)
Adam: "two things to watch, Mags / SOXX and RSP / SPY" → Breadth tab, after the FINRA tiles (`pairTiles`) and after the Volume tilt chart
(`chartPair`, one per ratio, synced with the other charts; values keyed by date onto `DATA.rows`). `config.RATIO_ETFS` (RSP, MAGS, SOXX)
join `store.theme_tickers()`, so the extras backfill fetches their history once and the daily grouped pull keeps them; they never enter
breadth. Until an ETF covers 98% of the window, `_leg` falls back to a member basket (equal-weight S&P 500 members from
data/index_members.csv for RSP; equal-weight Mag 7 for MAGS); one-day moves > 35% in a basket member are masked (bad print / missed split).
Payload per pair: ratio rebased to 100, 50-day avg, d5 / d20 (+ percentile of d20 across history), 1-yr range position, state up / down /
mixed, `bt` = SPY next open → 5 / 21 sessions by d20 tier (bottom / top 20%) with rank corr + halves, and by above / below the 50-day.
Card R-2026-11-18-ratio-watch (mixed: RSP/SPY surge → weaker SPY 21d, MAGS/SOXX surge → stronger, both halves, t < 2). Test `test_ratio_watch`.

## Stale page guard (Nov 19, 2026; template.html `checkFresh`, site.py `docs/version.json`)
Adam saw OKTA "+17.7% today" on a +6% day: his tab was opened Wed before the midnight update and never reloaded, so live Google
prices were compared with Tue's close (`refs.c1`) and every Today was a 2-day move. Every build now writes docs/version.json
{generated, date}. The page (v1 + v3, shared template) polls it every 10 min while visible, on returning to the tab and on
back/forward restore. Newer data date → red sticky bar on every tab + one automatic reload per version (sessionStorage key
`stale-reload:<date>:<generated>`, so CDN lag can't loop), onto the same tab (hash kept) with `?v=` to bust GitHub Pages' 10-min cache;
waits 60 s if you're typing. Newer build, same date → grey "Reload" link only. Check can't run → red bar once the page's data is older
than the previous weekday after 6 AM ET. Test: asserted in the e2e build test.

- **Post-thrust board** (Nov 23, 2026; Adam, the day of the Nov 23 rally: "what can we build to track the cross between best sub-theme,
  where money is going and stocks that are lined up best over the next few sessions" → "not in Brief, in Setups") → `breadth/thrustboard.py`
  `build(adjusted, theme_data, history)` (~1 s, after emerge in update.py) → `DATA.themes.thrustboard` {date, thrust, thrust_date, anchor (close
  before the thrust day), day, label, detail, window 25, spy_since, rsp_since, ft {spy_ok, rsp_ok, net4, verdict holding/wobbling/fading},
  groups[8] {rank, g, sector, n, lead, tday, up, tier, strength, stage, buy, score, stocks[≤5], more}, n_groups}. Thrust = latest major
  thrust / follow-through from `metrics.events` within 25 sessions, else anchor 10 sessions back + "no thrust" banner. Group score = 40% pct
  rank of median member return vs SPY since the anchor + 20% thrust-day median + 20% flow tier (`FLOW_PTS` from rotation.flow) + 20% Strength.
  Stocks: RS Rating 80+, $10+, $20M+/day 50-day, above the 21 EMA; `stock_state` zone / tight / extended / watch with trigger + stop (cap 1
  ADR). Page v3_tabs.js `renderThrustBoard` (first `V3_SETUPS` tab), `tbLive` flips to Triggered / Stopped on Google prices, `thrustTicks`
  for TradingView. Card R-2026-11-23-thrust-board; test `test_thrust_board_states`. Untested ranking.

- **Fresh RS → 21 EMA** (Nov 24, 2026) `breadth/rsfire.py` `build(adjusted, theme_data, state)` (~0.2 s, after thrustboard in update.py) →
  `DATA.themes.rsfire` {date, state, fit, stats (STATS: 5-session R by state for touch / undercut from the study), n_lead, rows[≤40] {t, g, st
  zone/undercut/reclaimed/touched, fires, fire_date, rs, price, ema21, adr, trigger, stop, dist (ADRs over the 21 EMA), plan}}. Leading group =
  sub-theme top 30% by 60-day median return (liquid $5M+ members). Page `renderRsFire` / `rfLive` (live: zone → "at the 21 EMA now",
  undercut → "reclaim triggered" over the trigger, stopped) / `rsfireTicks`, second `V3_SETUPS` tab. Study tools/rs_fire_pullback/study.py.
- **What to trade** (Nov 24, 2026) `breadth/selector.py` `build(theme_data, history)` → `DATA.themes.selector` {state, label, headline, note,
  since, rows (playbook.rank rows + rsfire + thrustboard, each with `v3` location), focus, green, lights, size, size_why, if_thrust}. Effective
  state = playbook.state_of, except post-thrust with thrustboard ft "fading" → ratio regime. Size: lights 0-2 small, 3-4 normal, 5-6 full,
  weak caps small. v3 Brief → "What to trade" (`bwhat`, `renderWhatToTrade`). Test `test_rsfire_selector`.

- **Red light** (Nov 25, 2026; card R-2026-11-25-red-light, layer `red_light`, info): `selector.redlight(history, cache)` → `DATA.themes.selector.redlight` {checks, on, level red/amber/clear, vix}; weak breadth (ratio10 < 1) + HYG/IEI below its 20-day avg; VIX > 22 shown as a bottom-watch note. Rendered by `redLightLine` in v3_tabs.js on Brief → What to trade. Test `test_red_light`. Study: tools/redlight_study/run.py; shorts companion tools/short_study (no edge, R-2026-11-25-failed-pop-shorts).

- **Base watch** (Nov 27, 2026; Adam: "a tab to watch these, move it to the top, Tier A and Tier B") `breadth/basewatch.py` → `DATA.themes.basewatch`; list in `data/base_watch.csv` (ticker, tier, added, ref_px, box_top, note; edit to add/drop). Nov 28 (Adam's LFST/DIS charts: tops were too late): box top = the LID: highest level where 3+ weekly swing highs of candle bodies sit within 5% (last 8 weeks excluded; fallback 90th pct of body tops) (`weekly_box`); breakout = start of the current run of weekly closes above it, a weekly close back inside invalidates it (Adam's Unity rule; `attempts`, `recent_fail`) ( csv box_top blank = auto, number = override); phases (`phase_of`, mirrored by `bwPhase` in JS): ① setting_up (no breakout, within 5%) · ② breakout (≤ 4 wks, ≤ 15% over) · ③ retest (≤ 26 wks; back within 3% after a 6%+ run, or 3–8% under) · ④ trend (late; buy pullbacks to the 10-week/50-day) · failed (8% under) · inside. `box_grade` (Nov 29, Adam: "ICLR is the only one that really fits" vs QMCO/SWKS): clean box = 52+ weeks from first lid touch to break, 1.35×+ deep, no close in the box > 1.2× the lid (QMCO spike), daily ADR ≤ 10%; hand-list rows show misses as "⚠ Not a clean box". `scan_early` adds an auto "Early phase" list (① / ②, clean box, daily ADR ≥ 3%, RS 80+, top-half group, rising 150-day, max 15). v3 Brief → first tab (`renderBaseWatch`, `bwLive` re-checks state on live prices); first visit lands here. Candidates from `tools/base_breakout/scan.py`. Info only. Test `test_base_watch`.

- **8 / 21 EMA cross** (Nov 29, 2026; Adam: "make sure our brief shouts out the 8ema and 21ema cross on the daily when it happens";
  layer `ema_cross`, info) `breadth/emacross.py` `build(adjusted, theme_data)` → `DATA.themes.emacross` {date, indexes (SPY, QQQ, IWM,
  RSP, MDY: above, gap %, near ≤ 0.3%, last {dir, date, ago}, fresh = crossed on the last official bar, recent < 5, crosses_60, e8/e21),
  fresh, leaders_up / leaders_down (RS 90+, $10+, $20M+/day, fresh cross)}. `fact_lines(X, snap)` adds the "8 / 21 EMA CROSS" block to
  `story.py facts` (after the scenario engine); the PM slot passes the close snapshot so `would_cross` flags "CROSSING TODAY". story_guide.md
  Where we are rule: never skip a fresh index cross. EMAs = ewm(span, adjust=False) on split-adjusted closes. Test `test_ema_cross`.

- **Uncovered groups → new Trade Stories** (Dec 3, 2026; Adam: "Why aren't these being added automatically?" after cyber sat #1/#2
  on Strength with no story) `stories.uncovered(T, S, top=10)`: top-10 sub-themes by Strength rank (s_rank) plus groups moving 3%+
  today that no open story covers → "UNCOVERED" block in `stories facts`; stories_guide.md: check each, start a story the same day
  when a dated event drove a 3%+ move. Test `test_stories_uncovered`.

- **Adam's buy-alert watchlist** (Dec 4, 2026: "set an alert to let me know when to buy tenb, qlys ospn and rpd") `data/watchlist.json`
  {tickers}. `lifecycle.watchlist()` + `lifecycle.flag(h, l, c, adr)` (longest 3–10 session run with range ≤ 1.5 ADR and close within
  1 ADR of its high → fhi/flo/fk): watchlist names are always in `lifecycle.live` (kind buy, `mine: true`, + fhi/flo/fk). `lineup.state`
  adds state "flag" for mine names (live price over fhi, at most 1 ADR above; stop = max(flo, fhi − 1.5 ADR); Python only, not in the
  page's lineupState). `lineup.run`: mine names alert on zone / over / flag every day (no BUY-group or hold-off gate; event carries
  mine, fk, gate). ntfy + the hourly "lined-up alerts" task prefix ⭐. Test `test_watchlist_alerts`.

- **EP board** (Dec 5, 2026; Adam: "We missed some really episodic pivots this week ... NTSK ... ORCL ... I need to see this surfaced";
  layer `ep_board`, info, card R-2026-12-05-ep-board) `breadth/epboard.py` → `docs/epboard.json`, written by the Pre-market workflow after
  each premarket.py pass. Longs (gap 8%+, or 4%+ with 1.5 ADRs or an earnings report) and shorts (gap down 3%+/1 ADR, 0.75 ADR when tied to
  a firing driver) scored by Kristjan's EP checklist (see the module docstring). Earnings since the last close: Nasdaq's public calendar
  (`reporters`, cached per day) + catalyst agent dates. Driver baskets `data/exposure.json` (OpenAI, Anthropic, Bitcoin) fire at a 2%+
  joint gap. Readers: Pre-market tab `epBoardCard` (v3 via REL_FILES), story facts "EP BOARD" block + story_guide In play rule, catalyst
  worklist role "ep" (allowed set includes the board's `seen`), 9:12 AM ET phone alert task. Test `test_ep_board`.

- **Brief → Trade now** (Dec 5, 2026; Adam: "combine the base watch tab with these results to show what I should be trading ... collapsible
  so I only look at one section at a time") `renderTradeNow` in v3_tabs.js replaces the Base watch sub-tab (key `bbase`): exclusive
  `<details name="tradenow">` sections (open one remembered in localStorage `v3-tradenow-open`): EP longs, EP shorts + drivers
  (`epParts` in template.html, docs/epboard.json via fetchPM), Your watchlist (lifecycle live `mine` rows through `lineupState` + flag high),
  How to read Base watch, Tier A, Tier B, Early-phase bases (`renderBaseWatch(app, sink)` collects its pieces).
  Dec 5 follow-up (Adam: "on the bitcoin gap down ... MSTR ... should be called out"): `betas(exposure)` = 60-session beta of each basket
  name to the basket's `proxy` (IBIT for Bitcoin) or its equal-weight average; drivers list names most-sensitive first; +1 "high beta"
  (≥ 1.5x) for tied names; a firing driver's ≥ 1.3x-beta name that has priced < half its expected move (beta × driver gap, ≥ 2%) is
  listed as a catch-down short / catch-up long ("lagging the ... move"). Replays: MSTR #1 short Dec 3; #4 Dec 4 as a laggard (-0.5% vs
  ~-2.3% expected; closed -9%).
  Dec 5 restructure (Adam: "# of catalysts ... then details like MSTR: bitcoin, 1.7x tied, and how that ranks against other tickers tied
  to it ... collapsible ... top ties surfaced at the top"): each board row has `cats` (earnings · driver {tie critical/major/partial from
  data/exposure.json, beta, rank of N most dependent, peers} · group = sector move measured WITHOUT names that share the driver, so one
  story isn't counted twice · news) and `ncat`; tie strength scores critical +3 / major +2 / partial +1; rows sort by score then ncat;
  `top` = best 5 across longs and shorts. Page: `epParts` renders each name as a collapsible row (catalyst count in the summary; details
  list each catalyst with its peer table); Trade now opens on "Top EP trades".

- **Market Health Score** (Dec 5, 2026; Adam: "an all in one score of the market ... 10 super strong and healthy ... 0 terrible ... top chart
  in the breadth tab ... a gauge at the very top of the dashboard"; layer `mhealth`, info, card R-2026-12-05-market-health-score)
  `breadth/mhealth.py` `compute(rows, px=None, macro=None)`, called in `site.payload`: adds `hs` (0–10) and `hsc` (8 factor scores) to
  every row and returns `DATA.mhealth` {score, label, tone, d1/d5/d20, pct, factors [{k, label, weight, score, text}]}. Factors and fixed
  scales in the docstring (SPY/RSP trend from data/bars; VIX and HYG/IEI from data/macro.json). Page: `mhGauge` in the header (.hleft,
  every tab, click → Market → Breadth), `chartHealth` first in the Breadth charts with the factor bars. Test `test_market_health`.
  Dec 5 coverage audit (Adam: "do we think this captures everything?"): of the last 60 sessions' real EPs (gap 8%+, 3x volume,
  $20M+/day) only ~47% were in the themed universe. Fix: `epboard.extra(adjusted, theme_data)` (nightly, update.py) scores every liquid
  common stock / ADR outside it ($5+, $20M+/day: ~900 names; RS on the dashboard's own `rs_bp`) → `themes.ep_extra`; premarket.py adds
  them to its quote list; build() merges them (`extra: true`, "outside our themes"). Catalyst worklist now researches every EP-size gap
  (8%+), up to 6 longs + 4 shorts, so news catalysts (FDA, deals, contracts) get found. Driver baskets added: Oil (USO), Gold (GLD),
  Uranium (URA), Rates/homebuilders (TLT), each with its own `proxy_gap`.
  Dec 7 (Adam: "you missed tesla spacex talks are rumored to be off ... we gotta catch these things"; TSLA -9% was on the board, score 4,
  no catalyst): headline-mover rule (a $1B+/day name ≥ 1.5 ADRs out of range: +2 and a "Headline (find the news)" catalyst); +1 more
  for gaps ≥ 5 ADRs; board `need_why` = names with no earnings/news catalyst that gap 8%+, are headline movers or score 5+ → fact-sheet
  "FIND THE NEWS" line, catalyst worklist (role ep), 9:12 alert. story_guide: mandatory headline sweep searches every morning. Driver
  baskets may have 2 names.
  Dec 7: podcast.py facts bundle now includes the EP board (drivers, top + need_why with catalysts) and COMMON_RULES require a
  stock-news segment (top EP long/short + every big-name news mover in the chapter's In play).

- **Specific names, not sectors** (Dec 8, 2026; Adam: "be more specific than software from now on, maybe security software"):
  `thetrade._side_name` names each side by the sub-themes carrying its 20-day move (`SHORT` map for spoken names, e.g.
  "Cybersecurity + identity security over Solar"); sector totals still in `win_sectors`. story_guide / stories_guide / podcast rules:
  never a broad sector word alone.

- `catmap.py` + `v3_catmap.js` **Catalyst map** (Dec 16, 2026; Adam: "this website music-map links similar artists ... top 30 catalysts in the
  market and which stocks are most connected to each", then: "I don't want a catalyst triggering unless it's heavily in play ... less weight as
  time goes on ... be very ruthless with the picks"). v3 Groups → Catalyst map, `DATA.themes.catmap`. Info only, layer `catalyst_map`.
  `data/catalyst_map.json` = the WATCH POOL (36 forces; tie critical / major / partial + reason for whole sub-themes or single names, hurt_
  lists, driver, story / brief ids for headlines, kw filter). An entry shows ONLY after a shock its stocks shared (rules and constants in the
  module docstring): group, driver (IBIT, USO, UNG, GLD, CPER, NVDA, 10-yr), or a heavyweight whose look-alikes followed (`big_stocks`, ids
  x-TICKER). Weight halves every 3 sessions while moving, 1.5 once quiet; under KEEP 1.25 it is off. Payload: rows (in play), watch (hidden
  pool, for live firing), gone (dropped in the last 5 sessions), big (heavyweights' look-alikes for live), other (names outside our themes).
  Dec 15 evening (Adam: "which catalyst led to today's overall fall?", then "whole market sounds good ... also time frames"): **Whole market** row
  (id market; SPY 1.75+ normal days, 1%+, 75%+ of the S&P 500 the same way; named by `why_market` from the evening chapter in docs/story.json;
  lines = biggest index movers) and **time frames** Now / Today / 3 / 5 / 10 / 20 sessions (`window`, `NEED`, `STUCK`; `PULL` lets Nvidia in on index
  impact alone). Payload: `cats` = full pool entries once, rows / frames[k] = only what changes (page joins them in `cmFull`), `rets` = returns per
  window, watch = ids. Frames of 3+ sessions stay at the close; Today is live during the session.
  Browser `cmLive` repeats the 1-session rules on Google prices (adds weight only, no fading intraday): change a rule in both places.
  **Pre-market** (Dec 17, 2026; Adam: MRNA's trial news missing before the open, "it needs to update so I have it for the morning session"):
  before 9:30 ET with today's docs/premarket.json, `cmPre()` runs `cmLive(X, true)` on Yahoo quotes via ROWS_OVERRIDE (`cmPMRows`, quotes with < 3
  active minutes dropped); look-alikes needed scale with the share quoted (min 3); rows marked "Pre-market" (tentative, never saved); map
  re-fetches quotes every 2 min; live Google prices take over at the open.
  `cmLayout` is deterministic; labels never overlap. Headlines are "around then", never claimed as the cause. Upkeep = edit the JSON.

- `eqhigh.py` **Equal highs** (Dec 29, 2026; Adam): `build(adjusted, theme_data)` → DATA.themes.eqhigh {rows, cfg}. Theme stocks $10+, $20M+/day, within MAX_OFF 8% of the true ATH (data/levels.json Yahoo monthly peaks + our bars' monthly highs), ≥ MIN_TESTS 2 months within BAND 5% of it, GAP_M 3 months apart. `growth` = sub-theme not in NON_GROWTH (utilities, insurers, banks, REITs, staples, rails, waste, midstream, chemicals, steel, airlines, US autos ...). Page: `renderEqHigh` / `eqTicks` in v3_tabs.js (V3_SETUPS key `eqhigh`), live price via liveRow, state Broke out / At the ceiling (within 2%) / Basing below. Info only, layer `eq_highs`.
- Market Health chart (Dec 29, 2026; Adam: "a longer term trendline, 15 or 20, you choose"): dashed 20-day average of the score in `chartHealth` (full DATA.rows history, in the hover and the summary line).
- Pre-market gappers (Dec 30, 2026; Adam: "why isn't CYPH on the premarket gappers?"): `renderPremarket`'s pool now adds `themes.ep_extra` (the ~900 liquid stocks outside the themes that premarket.py already quotes), labelled "not in a theme" (ours = false, so the theme-stock breadth tiles don't count them).

- `absleaders.py` **Leaders · spike pullbacks and undercuts** (Jan 1, 2027; Adam's SentinelOne chart: "we should have alerted this undercut",
  then "a list of absolute leaders first" + three alerts). `build(adjusted, theme_data, universe, names)` (after eqhigh in update.py; RS
  recomputed for the last 62 sessions with `strength.rs_ratings`) → `DATA.themes.absleaders` and docs/absleaders.json {date, stats, cfg, rows
  [t, name, sub, tier abs/lead, rs, p85 (share of last 60 sessions RS 85+), off (from the highest CLOSE, 252 sessions), c, lo, hi, e8/e10/e21, adr,
  dv ($M), watch, new_watch, was_watch, today (rallied/undercut, only if on watch yesterday), spike_date/ret/ago, post_hi, pull, level = last low]}.
  Leader: RS 90+, p85 ≥ 0.7, off ≤ 25% (was 15%, Jan 1 after MRNA), > 50 EMA, $10+, $20M/day; ★ absolute: RS 95, p85 0.9, off 10%, rising 50 EMA. Watch: spike (max(8%, 1.5
  ADR; was 2.5) on 1.5× vol) in 15 sessions, close 1+ ADR under the post-spike high close and within 1.5 ADR of the 8 EMA. Page `renderLeaders` / `lbLive`
  (live: watch name with today's low < level = undercut, price > level × 1.001 = rally) / `leaderTicks`, V3_SETUPS after rsfire. Leaders go onto
  the live sheet via `write_sheet_csv` extra (R2K-only names get flag 3 so column L low is fetched). Study tools/leader_undercut/study.py
  (+1.02R, t 5.8 after the Jan 1 loosening; breakout over prior high −0.08R). Test `test_leader_undercut`. Alerts: scheduled task reads docs/absleaders.json + the sheet,
  dedupes in the Alert Log sheet (types leader_watch / leader_undercut / leader_rally).
  Close rule (Jan 1, 2027; card R-2027-01-01-leader-undercut "By condition"): a rally day that closes in the bottom half of its range → sell at
  the close (+0.79R, 69% win with it). Sheet column M `high` (=GOOGLEFINANCE high, rows 4-3600) feeds `lbLive` `dhi` / `pos` (0 = day low,
  1 = day high) on rally rows; scheduled task "Market Monitor · leader rally close check" (3:50 PM ET) pushes sell/hold for today's rallies.
