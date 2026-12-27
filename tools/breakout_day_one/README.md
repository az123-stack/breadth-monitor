4% breakout as day one. Needs ../explosive-moves/data (mat.pkl, drop.pkl, events.parquet, mk.parquet) in ./d.
one.py = how moves start; two.py = what follows 4% days (writes after_4pct_breakouts.csv); three.py = before-cost, backdrop and smaller-stock checks. Percent columns: _c = similar stocks same day.
four.py = tight range, volume and earnings tests (writes tight_range_tests.csv; also needs ../explosive-moves/data/earnings in ./d/earn); newsget.py = Alpaca headlines from May 2026; five.py = catalyst tags and the breakout list.
inside.py = buying inside the tight range (writes inside_range_tests.csv); inside_recheck.py = independent recount; inside_sens.py = generous reading of same-day stops.
strongm.py 20M|dash = Anticipation and bursts by market state (writes d/strong_*.csv, joined in strong_market_tests.csv); needs the breadth-monitor repo next to it for the thrust rule and simulator check.
