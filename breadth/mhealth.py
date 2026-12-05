"""Market Health Score: one 0-10 number for how strong and healthy the market is (Dec 5, 2026; Adam: "an all in one score of the
market that lets me know at a 10 that it's super strong and healthy and at a 0 it's terrible ... take into account a number of key
factors"). Shown as the gauge at the top of every page and the first chart on the Breadth tab.

Eight factors, each scored 0-10 on fixed, readable scales (not percentiles, so a 7 means the same thing next year), then weighted:
  Breadth momentum   15%  10-day ratio of 4% up days to 4% down days: 0.5 → 0, 1.0 → 5, 2.0 → 10 (log scale)
  Quarter breadth    15%  stocks up 25%+ in a quarter as a share of up + down 25%: 20% → 0, 50% → 5, 80% → 10
  Participation      10%  T2108 (% of stocks above their 40-day average): 20 → 0, 70+ → 10
  Highs vs lows      15%  new 52-week highs share of highs + lows, 10-day averages: 20% → 0, 80% → 10
  S&P 500 trend      10%  SPY over its 21 EMA, 50-day, 200-day, and 50-day over 200-day: 2.5 points each
  Average-stock trend 10% the same four checks on RSP (equal-weight S&P)
  Money flow         10%  share of dollar volume in falling stocks, 10-day average: 60% → 0, 40% → 10
  Risk appetite      15%  VIX (30 → 0, 13 → 10) and credit appetite (HYG/IEI vs its 50-day: −2% → 0, +1% → 10), averaged
Missing factors drop out and the weights re-balance. Labels: 0-2 Terrible · 2-4 Weak · 4-6 Mixed · 6-8 Healthy · 8-10 Very strong.
Information only: it moves no picks (DECISIONS.md); layer `mhealth`, evidence R-2026-12-05-market-health-score.
"""
import json
import math

import numpy as np
import pandas as pd

from . import config

FACTORS = [  # key, label, weight
    ("mom", "Breadth momentum", 15), ("qtr", "Quarter breadth", 15), ("t2108", "Participation", 10), ("hl", "Highs vs lows", 15),
    ("spy", "S&P 500 trend", 10), ("rsp", "Average-stock trend", 10), ("flow", "Money flow", 10), ("risk", "Risk appetite", 15)]
LABELS = [(8, "Very strong", "up"), (6, "Healthy", "up"), (4, "Mixed", "neutral"), (2, "Weak", "down"), (0, "Terrible", "down")]


def lin(v, lo, hi):
    """lo → 0, hi → 10, clipped; lo may be above hi (lower is better)."""
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        return None
    return float(min(10, max(0, (v - lo) / (hi - lo) * 10)))


def label(s):
    for cut, name, tone in LABELS:
        if s is not None and s >= cut:
            return name, tone
    return "–", "neutral"


def _trend(c):
    """0-10 from four checks on a close series: over the 21 EMA, the 50-day, the 200-day, and 50-day over 200-day."""
    e21 = c.ewm(span=21, adjust=False).mean()
    s50, s200 = c.rolling(50).mean(), c.rolling(200).mean()
    pts = (c > e21).astype(float) + (c > s50).astype(float) + (c > s200).astype(float) + (s50 > s200).astype(float)
    pts[s200.isna()] = np.nan
    return pts * 2.5


def _closes(tickers):
    import glob
    fs = sorted(glob.glob(str(config.ROOT / "data" / "bars" / "*.parquet")))
    if not fs:
        return pd.DataFrame()
    parts = []
    for f in fs:
        try:
            b = pd.read_parquet(f, columns=["date", "ticker", "c"])
            parts.append(b[b["ticker"].isin(tickers)])
        except Exception:
            continue
    if not parts:
        return pd.DataFrame()
    df = pd.concat(parts).pivot_table(index="date", columns="ticker", values="c").sort_index()
    df.index = pd.to_datetime(df.index).strftime("%Y-%m-%d")
    return df


def _macro():
    try:
        M = json.loads((config.ROOT / "data" / "macro.json").read_text())
        ser = lambda k: pd.Series({d: v for d, v in M[k]["rows"]}, dtype=float)
        vix, hyg, iei = ser("vix"), ser("hyg"), ser("iei")
        cr = (hyg / iei).dropna()
        return vix, cr / cr.rolling(50).mean() - 1
    except Exception:
        return None, None


def compute(rows, px=None, macro=None):
    """rows = the page's breadth rows (oldest first, dicts). Adds row["hs"] (0-10, 1 decimal) and row["hsc"] (factor scores, ints,
    in FACTORS order, None when missing); returns the latest reading with its factor breakdown."""
    if not rows:
        return None
    dates = [r["date"] for r in rows]
    px = _closes(["SPY", "RSP"]) if px is None else px
    tr = {t: _trend(px[t]).reindex(dates) if t in px else pd.Series(index=dates, dtype=float) for t in ("SPY", "RSP")}
    vix, cr = _macro() if macro is None else macro
    vix = vix.reindex(dates).ffill(limit=3) if vix is not None else None
    cr = cr.reindex(dates).ffill(limit=3) if cr is not None else None
    W = {k: w for k, _, w in FACTORS}
    out = None
    for i, r in enumerate(rows):
        d = r["date"]
        up, dn = r.get("up25q"), r.get("dn25q")
        nh, nl = r.get("nh10"), r.get("nl10")
        rv, cv = (vix.get(d) if vix is not None else None), (cr.get(d) if cr is not None else None)
        risk = [x for x in (lin(rv, 30, 13), lin(cv, -0.02, 0.01)) if x is not None]
        sc = {
            "mom": lin(math.log2(r["ratio10"]), -1, 1) if r.get("ratio10") else None,
            "qtr": lin(up / (up + dn), 0.2, 0.8) if up is not None and dn is not None and up + dn > 0 else None,
            "t2108": lin(r.get("t2108"), 20, 70),
            "hl": lin(nh / (nh + nl), 0.2, 0.8) if nh is not None and nl is not None and nh + nl > 0 else None,
            "spy": None if pd.isna(tr["SPY"].get(d)) else float(tr["SPY"].get(d)),
            "rsp": None if pd.isna(tr["RSP"].get(d)) else float(tr["RSP"].get(d)),
            "flow": lin(r.get("dn_share10"), 60, 40),
            "risk": sum(risk) / len(risk) if risk else None,
        }
        have = {k: v for k, v in sc.items() if v is not None}
        if sum(W[k] for k in have) < 60:          # too little to call it
            r["hs"], r["hsc"] = None, None
            continue
        hs = sum(v * W[k] for k, v in have.items()) / sum(W[k] for k in have)
        r["hs"] = round(hs, 1)
        r["hsc"] = [None if sc[k] is None else round(sc[k]) for k, _, _ in FACTORS]
        if True:   # keep the latest scored row
            raw = {"ratio10": r.get("ratio10"), "up25q": up, "dn25q": dn, "t2108": r.get("t2108"), "nh10": nh, "nl10": nl,
                   "dn_share10": r.get("dn_share10"), "vix": rv, "credit": cv}
            out = (r, sc, raw)
    if out is None:
        return None
    r, sc, raw = out
    name, tone = label(r["hs"])
    hist = [x["hs"] for x in rows if x.get("hs") is not None]
    prev = lambda n: rows[-1 - n].get("hs") if len(rows) > n else None
    txt = {
        "mom": f"10-day 4% ratio {raw['ratio10']:.2f}" if raw["ratio10"] else "–",
        "qtr": f"{raw['up25q']:.0f} up 25% vs {raw['dn25q']:.0f} down in a quarter" if raw["up25q"] is not None else "–",
        "t2108": f"T2108 {raw['t2108']:.0f}%" if raw["t2108"] is not None else "–",
        "hl": f"new highs {raw['nh10']:.0f} vs lows {raw['nl10']:.0f} a day (10-day avg)" if raw["nh10"] is not None else "–",
        "spy": "SPY: " + _checks(px["SPY"] if "SPY" in px else None), "rsp": "RSP: " + _checks(px["RSP"] if "RSP" in px else None),
        "flow": f"{raw['dn_share10']:.0f}% of dollar volume in falling stocks (10-day)" if raw["dn_share10"] is not None else "–",
        "risk": " · ".join(x for x in (f"VIX {raw['vix']:.1f}" if raw["vix"] is not None else "",
                                        f"credit {raw['credit'] * 100:+.1f}% vs its 50-day" if raw["credit"] is not None else "") if x) or "–",
    }
    return {"date": r["date"], "score": r["hs"], "label": name, "tone": tone, "d1": _chg(r["hs"], prev(1)), "d5": _chg(r["hs"], prev(5)),
            "d20": _chg(r["hs"], prev(20)), "pct": round(sum(h <= r["hs"] for h in hist) / len(hist) * 100) if hist else None,
            "factors": [{"k": k, "label": lb, "weight": w, "score": None if sc[k] is None else round(sc[k], 1), "text": txt[k]}
                        for k, lb, w in FACTORS],
            "keys": [k for k, _, _ in FACTORS], "names": [lb for _, lb, _ in FACTORS]}


def _chg(a, b):
    return None if a is None or b is None else round(a - b, 1)


def _checks(c):
    if c is None or len(c.dropna()) < 200:
        return "–"
    c = c.dropna()
    e21, s50, s200 = c.ewm(span=21, adjust=False).mean().iloc[-1], c.rolling(50).mean().iloc[-1], c.rolling(200).mean().iloc[-1]
    v = c.iloc[-1]
    ok = lambda b: "✓" if b else "✗"
    return f"{ok(v > e21)} 21 EMA · {ok(v > s50)} 50-day · {ok(v > s200)} 200-day · {ok(s50 > s200)} 50 over 200"
