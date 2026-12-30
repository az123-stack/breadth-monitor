"""Equal-high ceilings (Dec 29, 2026; Adam: "tickers within a close range of a formation of equal all time highs. SHOP, Amazon and PLTR
... pull a list of them all", then "show this list in the setups tab ... with a filter for growth vs non growth").

A stock qualifies when:
  * it is within MAX_OFF (8%) below its true all-time high (Yahoo monthly peaks from data/levels.json + our own daily bars), and
  * at least MIN_TESTS (2) separate months hit within BAND (5%) of that high, at least GAP_M (3) months apart: the "equal highs" ceiling,
  * $10+ and $20M+/day.
The setup is a close above the ceiling on volume. Rows are tagged growth / non-growth by sub-theme (NON_GROWTH below: utilities, insurers,
banks, REITs, staples, rails, waste, midstream ...). Info only (layer `eq_highs`); the ATH-breakout evidence lives in trade_bt (ath by state).
v3 Stocks -> Setups -> "Equal highs" (`renderEqHigh`).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MAX_OFF, BAND, MIN_TESTS, GAP_M = 0.08, 0.05, 2, 3
MIN_PX, MIN_DV = 10.0, 20e6
NON_GROWTH = {
    "Regulated Utilities", "Water Utilities", "REITs", "Tower REITs", "Data Center REITs", "Insurance Brokers", "Life Insurers",
    "P&C Insurers", "Money-center Banks", "Regional & Community Banks", "Super-regional Banks", "Global & EM Banks",
    "Exchanges & Financial Data", "Asset Managers & Alternatives", "Conglomerates", "Household & Personal Care", "Packaged Foods",
    "Beverages", "Tobacco", "Mass Merchants & Grocers", "Restaurants", "Drug Distributors", "Managed Care", "Large-cap Pharma",
    "Railroads", "Waste & Facility Services", "Business Services & Data", "Diversified Industrials", "Trucking & Logistics",
    "LNG & Midstream", "Integrated & Large-cap Oil", "Chemicals", "Industrial Gases & Hydrogen", "Packaging & Paper",
    "Wireless Carriers", "Cable & Broadband", "Aggregates & Materials", "Steel", "Airlines", "US Automakers",
}


def _mkey(m: str) -> int:
    y, mo = map(int, m.split("-")[:2])
    return y * 12 + mo


def scan(peaks: dict, last: float):
    """peaks = {"YYYY-MM": monthly high}. Returns (ath, ath_month, off, tests) or None."""
    if not peaks or not np.isfinite(last):
        return None
    ath_m = max(peaks, key=peaks.get)
    ath = peaks[ath_m]
    off = last / ath - 1
    if off < -MAX_OFF or off > 0.005:
        return None
    tests = []
    for m in sorted(x for x, v in peaks.items() if v >= ath * (1 - BAND)):
        if not tests or _mkey(m) - _mkey(tests[-1]) >= GAP_M:
            tests.append(m)
    if len(tests) < MIN_TESTS:
        return None
    return ath, ath_m, off, tests


def build(adjusted, theme_data, levels=None):
    if levels is None:
        from . import levels as _lv
        levels = _lv.load() or {}
    S = {s["t"]: s for s in (theme_data or {}).get("stocks", []) if s.get("is_stock")}
    want = [t for t in S if t in levels]
    bars = adjusted[adjusted["ticker"].isin(want)].sort_values("date")
    rows = []
    for t, x in bars.groupby("ticker"):
        if len(x) < 60:
            continue
        c, h, v = x["c"].to_numpy(float), x["h"].to_numpy(float), x["v"].to_numpy(float)
        last = c[-1]
        dv = float(np.nanmean(c[-20:] * v[-20:]))
        if last < MIN_PX or dv < MIN_DV:
            continue
        lv = levels[t] or {}
        pk = {}
        mon = pd.Series(h, index=pd.to_datetime(x["date"])).resample("ME").max()
        for m, hv in [(p[0], p[1]) for p in lv.get("peaks") or []] + [(i.strftime("%Y-%m"), float(hv)) for i, hv in mon.items()]:
            if hv and np.isfinite(hv):
                pk[m] = max(pk.get(m, 0.0), float(hv))
        if lv.get("ath") and lv.get("ath_d"):
            pk[lv["ath_d"]] = max(pk.get(lv["ath_d"], 0.0), float(lv["ath"]))
        r = scan(pk, last)
        if not r:
            continue
        ath, ath_m, off, tests = r
        s = S[t]
        sub = s.get("sub") or ""
        rows.append({"t": t, "sub": sub, "growth": sub not in NON_GROWTH, "rs": s.get("rsr"), "c": round(float(last), 2),
                     "ath": round(ath, 2), "ath_m": ath_m, "off": round(off, 4), "tests": tests, "n": len(tests),
                     "e21": s.get("e21"), "adr": s.get("adr"), "dv": round(dv / 1e6)})
    rows.sort(key=lambda r: (-(r["rs"] or 0), r["off"]))
    return {"rows": rows, "cfg": {"max_off": MAX_OFF, "band": BAND, "min_tests": MIN_TESTS, "gap_m": GAP_M}}
