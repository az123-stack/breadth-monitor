"""Leader undercut & rally over 20+ years (Jan 1, 2027; Adam: "I want way further back by year and month").
Runs in GitHub Actions (.github/workflows/longhist.yml; Claude's sandbox can't reach Yahoo):
  python tools/leader_undercut/longhist.py fetch     -> /tmp/lh/bars.parquet (Yahoo daily OHLCV since 2000, split-adjusted, today's US stocks)
  python tools/leader_undercut/longhist.py run       -> research/leader_undercut_longhist/{trades.csv, monthly.csv, yearly.csv, summary.md}
Caveat: survivorship. Only stocks listed today are fetched, so companies that were delisted (often after collapsing) are missing, and the RS
ranking is computed among survivors only. Treat the absolute R as optimistic; the month-to-month and year-to-year shape is the useful part.
"""
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
TMP = Path("/tmp/lh")
OUT = ROOT / "research" / "leader_undercut_longhist"
URL = "https://query1.finance.yahoo.com/v8/finance/chart/{t}"
START = int(datetime(2000, 1, 1, tzinfo=timezone.utc).timestamp())


def fetch():
    import requests
    from breadth import store
    TMP.mkdir(parents=True, exist_ok=True)
    tick = sorted(t for t in set(store.load_universe()) if isinstance(t, str) and t) + ["SPY"]   # skip NaN (a ticker like "NA" reads as NaN)
    s = requests.Session()
    rows, bad = [], []
    for n, t in enumerate(tick):
        for attempt in range(3):
            try:
                r = s.get(URL.format(t=t.replace(".", "-")), params={"period1": START, "period2": int(time.time()), "interval": "1d"},
                          headers={"User-Agent": "Mozilla/5.0 (breadth-monitor)"}, timeout=30)
                if r.status_code == 429:
                    time.sleep(20 * (attempt + 1))
                    continue
                if r.status_code != 200:
                    bad.append(t)
                    break
                res = ((r.json().get("chart") or {}).get("result") or [None])[0]
                if res and res.get("timestamp"):
                    q = ((res.get("indicators") or {}).get("quote") or [{}])[0]
                    d = pd.DataFrame({"date": pd.to_datetime(res["timestamp"], unit="s").normalize(), "o": q.get("open"), "h": q.get("high"),
                                      "l": q.get("low"), "c": q.get("close"), "v": q.get("volume")}).dropna(subset=["c"])
                    d["ticker"] = t
                    rows.append(d)
                break
            except Exception:
                time.sleep(3)
        time.sleep(0.3)
        if n % 250 == 0:
            print(f"{n}/{len(tick)} fetched, {len(bad)} refused", flush=True)
    b = pd.concat(rows, ignore_index=True)
    for k in "ohlcv":
        b[k] = b[k].astype("float32")
    b = b.drop_duplicates(["ticker", "date"], keep="last")
    b.to_parquet(TMP / "bars.parquet", index=False)
    print(f"done: {b.ticker.nunique()} tickers, {len(b):,} rows, {len(bad)} refused", flush=True)


def _summ(x):
    p, f = x[x.close_pos >= 0.5], x[x.close_pos < 0.5]
    rule = np.where(x.close_pos < 0.5, x.R_close, x.R)
    return pd.Series({
        "rallies": len(x), "passed": len(p), "passed_won": int((p.R > 0).sum()), "passed_lost": int((p.R <= 0).sum()),
        "passed_win_pct": round((p.R > 0).mean() * 100) if len(p) else None, "passed_avg_R": round(p.R.mean(), 2) if len(p) else None,
        "passed_total_R": round(p.R.sum(), 1), "failed": len(f), "failed_gained_if_held": int((f.R > 0).sum()),
        "failed_ran_2R": int((f.R >= 2).sum()), "failed_avg_R_held": round(f.R.mean(), 2) if len(f) else None,
        "failed_avg_R_sold": round(f.R_close.mean(), 2) if len(f) else None,
        "all_won": int((x.R > 0).sum()), "all_avg_R": round(x.R.mean(), 2), "all_total_R": round(x.R.sum(), 1),
        "rule_avg_R": round(rule.mean(), 2), "rule_total_R": round(rule.sum(), 1), "rule_win_pct": round((rule > 0).mean() * 100),
        "best": f"{x.loc[x.R.idxmax(), 't']} {x.R.max():+.1f}R",
    })


def run():
    import engine
    b = pd.read_parquet(TMP / "bars.parquet")
    b = b[(b.c > 0) & (b.h >= b.l)]
    w = {k: b.pivot(index="date", columns="ticker", values=k).sort_index().astype("float32") for k in "ohlcv"}
    c = w["c"]
    sm = pd.Series(True, index=c.columns)
    sm["SPY"] = False
    spy = c["SPY"] if "SPY" in c.columns else None
    d, nwatch = engine.trades(w["o"], w["h"], w["l"], c, w["v"], sm, spy=spy)
    OUT.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT / "trades.csv", index=False, float_format="%.4f")
    d["year"] = d.date.dt.year
    d["month"] = d.date.dt.to_period("M").astype(str)
    yearly = d.groupby("year").apply(_summ)
    monthly = d.groupby("month").apply(_summ)
    yearly.to_csv(OUT / "yearly.csv")
    monthly.to_csv(OUT / "monthly.csv")
    tot = _summ(d)
    half = d.date.median()
    meta = {"built": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "tickers": int(c.shape[1]), "first_signal": str(d.date.min().date()),
            "last_signal": str(d.date.max().date()), "watch_days": nwatch, "total": {k: (v.item() if hasattr(v, "item") else v) for k, v in tot.items()},
            "halves_avg_R": [round(d[d.date <= half].R.mean(), 2), round(d[d.date > half].R.mean(), 2)],
            "t": round(d.R.mean() / d.R.std() * np.sqrt(len(d)), 1), "spy21_above_avg_R": round(d[d.spy21 == True].R.mean(), 2),
            "spy21_below_avg_R": round(d[d.spy21 == False].R.mean(), 2)}
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1))
    lines = ["# Leader undercut & rally, long history", "", f"Built {meta['built']} from Yahoo daily bars since 2000 for {meta['tickers']} stocks "
             f"listed today (survivorship: delisted companies are missing, so absolute R is optimistic). Signals {meta['first_signal']} to "
             f"{meta['last_signal']}. Rules = breadth/absleaders.py as shipped Jan 1, 2027.", "",
             f"All: {tot['rallies']} rallies, avg {tot['all_avg_R']:+.2f}R, total {tot['all_total_R']:+.1f}R, t {meta['t']}, halves "
             f"{meta['halves_avg_R'][0]:+.2f} / {meta['halves_avg_R'][1]:+.2f}. Passed the first-day test (closed in the top half): {tot['passed']} "
             f"({tot['passed_won']} won), avg {tot['passed_avg_R']:+.2f}R. Failed: {tot['failed']}, {tot['failed_gained_if_held']} still gained if held, "
             f"{tot['failed_ran_2R']} ran 2R+, avg {tot['failed_avg_R_held']:+.2f}R held vs {tot['failed_avg_R_sold']:+.2f}R sold at the close. "
             f"With the close rule: avg {tot['rule_avg_R']:+.2f}R, {tot['rule_win_pct']}% win.", "", "## By year", "", "```", yearly.to_string(), "```", ""]
    (OUT / "summary.md").write_text("\n".join(lines))
    print("\n".join(lines[:8]))


if __name__ == "__main__":
    {"fetch": fetch, "run": run}[sys.argv[1]]()
