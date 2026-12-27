# Explosive moves study (Dec 27, 2026)
What stocks look like before +20% in 5 sessions / +50% in 42 sessions. Card: `research/R-2026-12-27-explosive-moves.md`.
One-off study code; nothing here is used by the dashboard.

Run from an empty working folder with a `data/` subfolder and Alpaca access:
1. Save the exchange lists as `data/{nasdaq,nyse,amex}.json` (rreichel3/US-Stock-Symbols, `*_full_tickers.json`).
2. `brute.py` (every symbol with bars), `universe.py`, `daily.py`, `daily_etf.py`, `samp.py` (raw closes every 10 sessions, to know the real price before splits).
3. `build.py` (features + outcomes), `cat.py` (list of moves), `prep.py` (duplicates removed, $5+ / $20M+ panel).
4. `fac.py`, `deep.py` (2016 to Oct 2022 only), `lock.py` (fixed factors, both periods), `more.py ev|wash|peer|gbm`, `more2.py`, `news.py`, `ind.py` (independent recompute).
5. `bt.py`, `port.py disc`, `gate.py` (rule choice, 2016 to 2022), `val.py` (locked rule, 2023 to 2026), `chk.py` (independent replay of the trades).
6. `dolt.py` (earnings from DoltHub, saved as `earn/hist.parquet` and `earn/cal.parquet`), `earntest.py`, `earntest2.py`, `earntest3.py`.
