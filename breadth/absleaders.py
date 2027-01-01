"""Leaders · spike pullbacks and undercuts (Jan 1, 2027; Adam's SentinelOne chart: "Sentinel One was a clear leader for the
longest time. We should have alerted this undercut to me", then "a list of absolute leaders first ... three alerts: a watch alert
for leaders pulling back from big spikes, an alert for tickers undercutting, and a third for when an undercut rallies").

Pool (tested, tools/leader_undercut/study.py, card R-2027-01-01-leader-undercut):
  leader    = RS Rating 90+, RS 85+ on 70%+ of the last 60 sessions, within 25% of the highest close of 252 sessions, above the 50 EMA, $10+, $20M+/day
  absolute  = the stricter tier shown first: RS 95+, RS 85+ on 90%+ of 60 sessions, within 10% of the high, 50 EMA rising
  spike     = a day up max(8%, 1.5 ADR) on 1.5x+ the 50-day volume, within the last 15 sessions
  watch     = leader + spike + pulled back 1+ ADR from the highest close since + within 1.5 ADR of the 8 EMA (alert 1, when new)
Live (page + scheduled task "Market Monitor · leader undercut alerts"): on a watch name, today's low under the last session's low =
  UNDERCUT (alert 2); price back above that low = RALLY (alert 3): entry at the reclaim, stop at today's low.
Study (Apr-Dec 2026; RS needs a year of bars first): undercut & rally +1.02R a trade, 53% win, n 305 over 121 dates, t 5.8, both halves
  positive; buying the breakout over the prior high on the same names -0.08R. Close rule (weak close = sell at the close) +1.05R, 72% win. Distance from the high = from the highest CLOSE. Info only (layer `leader_undercut`). Writes docs/absleaders.json for the alert task.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from . import config as C
from . import strength

RS_MIN, P85_MIN, OFF_MAX = 90, 0.70, 0.25   # 25% (Jan 1: MRNA's Sep pullback after a +177% spike sat 22% off the high)
ABS_RS, ABS_P85, ABS_OFF = 95, 0.90, 0.10
SPIKE_MIN, SPIKE_ADR, SPIKE_VOL, SPIKE_WIN = 0.08, 1.5, 1.5, 15   # 1.5 ADR (was 2.5: too strict for volatile names)
PULL_ADR, NEAR8_ADR = 1.0, 1.5
MIN_PX, MIN_DV = 10.0, 20e6
STATS = {"rally": {"avg_r": 1.02, "win": 0.53, "n": 305, "dates": 121, "t": 5.8},
         "breakout": {"avg_r": -0.08, "win": 0.33, "n": 509, "dates": 142, "t": -1.5},
         "close_rule": {"avg_r": 1.05, "win": 0.72, "weak_held": 0.25, "weak_sold": 0.46, "strong_held": 1.29}}
OUT = C.DOCS_DIR / "absleaders.json"


def _f(x, nd=2):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return None if not np.isfinite(x) else round(x, nd)


def build(adjusted, theme_data, universe, names=None, write=True):
    tail = adjusted[adjusted["date"] >= sorted(adjusted["date"].unique())[-330]] if len(adjusted) else adjusted
    w = {k: tail.pivot(index="date", columns="ticker", values=k) for k in "hlcv"}
    h, l, c, v = w["h"], w["l"], w["c"], w["v"]
    N = len(c)
    if N < 140:
        return None
    U = pd.Series(c.columns.isin(list(universe)) | c.columns.isin(list(_theme_tickers(theme_data))), index=c.columns)
    liquid = (c >= C.MIN_PRICE) & (v.rolling(20, min_periods=15).mean() >= C.MIN_AVG_VOLUME) & U
    R, _, _ = strength.rs_ratings(c, liquid, list(range(N - 62, N)))
    R = R.reindex(columns=c.columns)
    r60 = R.iloc[-60:]
    p85 = (r60 >= 85).mean()
    rs = R.iloc[-1]
    hi = c.rolling(252, min_periods=120).max()   # closing high (Adam, Jan 1: wick-based distance overstated it)
    e8 = c.ewm(span=8, adjust=False).mean()
    e10 = c.ewm(span=10, adjust=False).mean()
    e21 = c.ewm(span=21, adjust=False).mean()
    e50 = c.ewm(span=50, adjust=False).mean()
    dv = (c * v).rolling(50, min_periods=30).mean()
    adr = (h / l - 1).rolling(20, min_periods=15).mean()
    ret = c / c.shift(1) - 1
    spike = (ret >= np.maximum(SPIKE_MIN, SPIKE_ADR * adr.shift(1))) & (v >= SPIKE_VOL * v.rolling(50, min_periods=30).mean().shift(1))
    S = {s["t"]: s for s in (theme_data or {}).get("stocks", [])}
    names = names or {}

    def watch_at(i, t):
        """Leader pool + spike in the last 15 sessions + pulled back 1 ADR from the post-spike high close + near the 8 EMA, at row i."""
        sp = spike[t].iloc[max(0, i - SPIKE_WIN + 1): i + 1]
        if not sp.any():
            return None
        k = int(np.where(sp.to_numpy())[0][-1]) + max(0, i - SPIKE_WIN + 1)
        a = adr[t].iloc[i]
        hc = c[t].iloc[k: i + 1].max()
        ci = c[t].iloc[i]
        ok = bool(ci <= hc * (1 - PULL_ADR * a) and abs(ci / e8[t].iloc[i] - 1) <= NEAR8_ADR * a)
        return {"k": k, "hc": hc, "ok": ok}

    last = N - 1
    rows = []
    stock_ok = set(universe) | {k for k, x in S.items() if x.get('is_stock')}   # common stocks only (no ETFs like HACK)
    for t in c.columns:
        if t not in stock_ok:
            continue
        r_, ci = rs.get(t), c[t].iloc[last]
        if not (np.isfinite(ci) and r_ is not None and np.isfinite(r_)) or r_ < RS_MIN or ci < MIN_PX:
            continue
        if not (dv[t].iloc[last] >= MIN_DV and p85[t] >= P85_MIN and ci >= hi[t].iloc[last] * (1 - OFF_MAX) and ci > e50[t].iloc[last]):
            continue
        tier = "abs" if (r_ >= ABS_RS and p85[t] >= ABS_P85 and ci >= hi[t].iloc[last] * (1 - ABS_OFF)
                         and e50[t].iloc[last] > e50[t].iloc[last - 10]) else "lead"
        wn, wp = watch_at(last, t), watch_at(last - 1, t)
        a = adr[t].iloc[last]
        lo, lo1, hi1 = l[t].iloc[last], l[t].iloc[last - 1], h[t].iloc[last]
        st = ""
        if lo < lo1:
            st = "rallied" if ci > lo1 else "undercut"    # today's own undercut (only meaningful when yesterday was on watch)
        s = S.get(t) or {}
        row = {"t": t, "name": names.get(t) or s.get("name") or "", "sub": s.get("sub") or "", "tier": tier,
               "rs": int(r_), "p85": _f(p85[t]), "off": _f(1 - ci / hi[t].iloc[last], 4), "c": _f(ci), "lo": _f(lo), "hi": _f(hi1),
               "e8": _f(e8[t].iloc[last]), "e10": _f(e10[t].iloc[last]), "e21": _f(e21[t].iloc[last]), "adr": _f(a, 4),
               "dv": _f(dv[t].iloc[last] / 1e6, 0), "watch": bool(wn and wn["ok"]), "new_watch": bool(wn and wn["ok"] and not (wp and wp["ok"])),
               "was_watch": bool(wp and wp["ok"]), "today": st if (wp and wp["ok"]) else ""}
        if wn:
            row.update({"spike_date": c.index[wn["k"]].strftime("%Y-%m-%d"), "spike_ret": _f(ret[t].iloc[wn["k"]], 4),
                        "spike_ago": last - wn["k"], "post_hi": _f(wn["hc"]), "pull": _f(1 - ci / wn["hc"], 4)})
        row["level"] = row["lo"]          # tomorrow's undercut line = the last session's low
        rows.append(row)
    rows.sort(key=lambda r: (not r["watch"], r["tier"] != "abs", -r["rs"], r["off"] or 0))
    out = {"date": c.index[last].strftime("%Y-%m-%d"), "stats": STATS,
           "cfg": {"rs": RS_MIN, "p85": P85_MIN, "off": OFF_MAX, "abs_rs": ABS_RS, "abs_p85": ABS_P85, "abs_off": ABS_OFF,
                   "spike": SPIKE_MIN, "spike_adr": SPIKE_ADR, "spike_vol": SPIKE_VOL, "spike_win": SPIKE_WIN, "pull_adr": PULL_ADR, "near8_adr": NEAR8_ADR},
           "rows": rows}
    if write:
        OUT.write_text(json.dumps(out, separators=(",", ":")))
    return out


def tickers(X):
    return [r["t"] for r in (X or {}).get("rows", [])]


def _theme_tickers(theme_data):
    return {s["t"] for s in (theme_data or {}).get("stocks", [])}
