"""Base watch (Nov 27, 2026; Adam: "give me a tab to watch these and move it to the top. Tier A and Tier B ... I want to track these").
Hand-picked multi-year box (Stage 1 -> 2) breakouts from tools/base_breakout/scan.py, ranked on our evidence (4-6 week RS inside a leading
sub-theme, quiet base, not defensive). List lives in data/base_watch.csv (ticker, tier, added, ref_px, box_top, note) — edit it to add/drop. box_top blank = drawn
automatically from weekly candle bodies (weekly_box, Nov 28 fix: tops from the highest close were too late); a number overrides it.
Phase per stock (phase_of): 1 setting up · 2 breakout · 3 retest · 4 trend (late) · failed · inside.
Info only: never touches picks."""
from __future__ import annotations
import csv
from pathlib import Path
import numpy as np
import pandas as pd

CSV = Path(__file__).resolve().parent.parent / "data" / "base_watch.csv"
NEAR, EXT, FAIL = 0.03, 0.10, 0.08


BASE_WEEKS, PCT = 40, 90
TOUCHES, BAND, SWING, RECENT = 3, 0.05, 3, 8


def _weekly(g):
    g = g.sort_values("date").set_index("date")
    w = g.resample("W-FRI").agg({"o": "first", "c": "last"}).dropna()
    if len(w) and g.index[-1].weekday() != 4 and g.index[-1] == w.index[-1] - pd.Timedelta(days=w.index[-1].weekday() - g.index[-1].weekday()):
        w = w.iloc[:-1]          # drop the unfinished week: breakouts and failures are judged on WEEKLY closes
    return w


def weekly_box(g):
    """Box the way Adam draws it (Nov 28, 2026; LFST + DIS + Unity weekly charts).
    Top = the highest level where 3+ weekly swing highs of the candle BODIES (max of open/close; a swing high = the highest body top within
    3 weeks either side) sit within 5% of each other (swing highs from the last 8 weeks are left out: that is the live move) — the lid the stock keeps failing at, not one spike or wick. No such cluster (a stock
    that trended through the window) -> 90th percentile of body tops of the first part of the history (fallback).
    Breakout = the first week of the CURRENT run of weekly closes above the top. A weekly close back inside the box invalidates a breakout
    (Unity: out in Aug and Oct, back in; out Nov 6, back in Nov 20; out again Nov 27 = the live attempt).
    Returns dict(top, src, breakout, attempts, last_fail) or None."""
    w = _weekly(g)
    if len(w) <= BASE_WEEKS:
        return None
    bt = w[["o", "c"]].max(axis=1).to_numpy(float); c = w["c"].to_numpy(float); n = len(w)
    pk = [i for i in range(n - RECENT) if bt[i] >= bt[max(0, i - SWING):i + SWING + 1].max()]   # the last 8 weeks are the live move, not the lid
    top, src = None, "weekly bodies"
    for L in sorted({bt[i] for i in pk}, reverse=True):
        if sum(1 for i in pk if L * (1 - BAND) <= bt[i] <= L) >= TOUCHES:
            top, src = float(L), "lid: 3+ weekly highs"; break
    if top is None:
        top = float(np.percentile(bt[:max(BASE_WEEKS, int(n * 0.6))], PCT)); src = "weekly bodies (90th pct)"
    above = c > top; runs = []; i = 0
    while i < n:
        if above[i]:
            j = i
            while j + 1 < n and above[j + 1]:
                j += 1
            runs.append((w.index[i], w.index[j])); i = j + 1
        else:
            i += 1
    cur = runs[-1][0] if runs and above[-1] else None
    fails = [r for r in runs if not (above[-1] and r is runs[-1])]
    # box shape (Adam, Nov 29: "ICLR is the only one that really fits" vs QMCO / SWKS): from the first lid touch to the breakout (or now)
    touch = [i for i in pk if top * (1 - BAND) <= bt[i] <= top]
    first = touch[0] if touch else 0
    end = w.index.get_loc(cur) if cur is not None else n
    seg = c[first:end] if end > first else c[first:]
    return {"top": round(top, 2), "src": src, "breakout": cur, "attempts": len(runs), "last_fail": fails[-1][1] if fails else None,
            "span_weeks": int(end - first), "depth": round(float(top / seg.min()), 2) if len(seg) else None,
            "spike": round(float(seg.max() / top), 2) if len(seg) else None}


GRADE = {"span_weeks": 52, "depth": 1.35, "spike": 1.2, "adr": 0.10}


def box_grade(bx, adr):
    """Adam-grade box (Nov 29, 2026; his ICLR yes / QMCO + SWKS no): a year or more between the first lid touch and the break, 1.35x+ deep (DIS, a slow mega cap, is 1.41)
    (lid / lowest close in the box), no close inside the box more than 20% over the lid (QMCO's spike = not a box), daily ADR <= 10%.
    Returns a list of the rules it misses ([] = clean box)."""
    miss = []
    if (bx.get("span_weeks") or 0) < GRADE["span_weeks"]: miss.append("box < 1 year")
    if (bx.get("depth") or 0) < GRADE["depth"]: miss.append("shallow box")
    if (bx.get("spike") or 9) > GRADE["spike"]: miss.append("spike inside the box")
    if adr is not None and adr > GRADE["adr"]: miss.append("too volatile")
    return miss


def load(path=CSV):
    try:
        with open(path, newline="") as f:
            return [r for r in csv.DictReader(f) if r.get("ticker")]
    except FileNotFoundError:
        return []


def phase_of(pos, weeks, peak, recent_fail=False):
    """Phase of the box setup (Adam, Nov 28 2026: "tag one phase of the setup and another as an earlier phase").
    pos = price / box top - 1; weeks = weeks since the current run of weekly closes above the top began (None = not out);
    peak = highest close / top - 1 during the run; recent_fail = a breakout failed (weekly close back inside) in the last 8 weeks.
      setting_up  1 · not out, within 5% under the top (incl. right after a failed try: the next weekly close above is the real one)
      breakout    2 · current run <= 4 weeks old, <= 15% over the top (starter)
      retest      3 · in a run but back within 3% of the top after a 6%+ push, or dipping under it this week (must close the week above)
      trend       4 · run older than 4 weeks or > 15% over: late for the box; buy pullbacks to the 10-week line
      failed        · a breakout closed back inside in the last 8 weeks and price is 5%+ under the top · inside: base, 5%+ under"""
    if weeks is None:
        if pos >= -0.05:
            return "setting_up"
        return "failed" if recent_fail else "inside"
    if weeks > 26:
        return "trend"
    if pos < 0 or (peak is not None and peak >= 0.06 and pos <= NEAR):
        return "retest"
    if weeks <= 4 and pos <= 0.15:
        return "breakout"
    return "trend"


def build(adjusted, theme_data, path=CSV):
    rows = load(path)
    if not rows:
        return None
    stocks = {s["t"]: s for s in theme_data.get("stocks", [])}
    subs = {s.get("theme"): s for s in theme_data.get("subthemes", [])}
    nsub = len(subs)
    df = adjusted[adjusted["ticker"].isin([r["ticker"] for r in rows])].sort_values("date")
    out, last = [], None
    for r in rows:
        t = r["ticker"]
        g = df[df["ticker"] == t]
        bx = weekly_box(g) if not g.empty and "o" in g.columns else None
        manual = bool((r.get("box_top") or "").strip())
        top = float(r["box_top"]) if manual else (bx["top"] if bx else None)
        brk_day = None
        if not top:
            out.append({"t": t, "tier": r["tier"], "top": None, "note": r.get("note", ""), "state": "nodata"}); continue
        s = stocks.get(t, {})
        if g.empty:
            out.append({"t": t, "tier": r["tier"], "top": top, "note": r.get("note", ""), "state": "nodata"}); continue
        c = g["c"].to_numpy(float)
        last = max(last, g["date"].iloc[-1]) if last is not None else g["date"].iloc[-1]
        wk = peak = None; recent_fail = False; attempts = 0
        if manual and bx is not None:   # re-run the weekly logic against the hand-set top
            g2 = g.copy(); bx = dict(bx); w = _weekly(g2); cc = w["c"].to_numpy(float); ab = cc > top; runs = []; i = 0
            while i < len(cc):
                if ab[i]:
                    j = i
                    while j + 1 < len(cc) and ab[j + 1]: j += 1
                    runs.append((w.index[i], w.index[j])); i = j + 1
                else: i += 1
            bx.update(breakout=runs[-1][0] if runs and ab[-1] else None, attempts=len(runs),
                      last_fail=([x for x in runs if not (ab[-1] and x is runs[-1])] or [(None, None)])[-1][1])
        if bx is not None:
            brk_day, attempts = bx["breakout"], bx["attempts"]
            last_day = pd.Timestamp(g["date"].iloc[-1])
            if bx["last_fail"] is not None:
                recent_fail = (last_day - pd.Timestamp(bx["last_fail"])).days <= 56
            if brk_day is not None:
                wk = int((last_day - pd.Timestamp(brk_day)).days // 7)
                after = g[g["date"] >= pd.Timestamp(brk_day) - pd.Timedelta(days=6)]["c"]
                peak = round(float(after.max() / top - 1), 4)
        st = phase_of(float(c[-1] / top - 1), wk, peak, recent_fail)
        e21 = pd.Series(c).ewm(span=21, adjust=False).mean().iloc[-1]
        s50 = pd.Series(c).rolling(50).mean().iloc[-1]
        ref = float(r.get("ref_px") or 0) or None
        sb = subs.get(s.get("sub"), {})
        out.append({"t": t, "tier": r["tier"], "name": s.get("name"), "price": round(float(c[-1]), 2), "top": top,
                    "vs_top": round(float(c[-1] / top - 1), 4), "weeks": wk, "peak": peak, "state": st, "ema21": round(float(e21), 2),
                    "above21": bool(c[-1] > e21), "sma50": round(float(s50), 2) if s50 == s50 else None,
                    "breakout": str(pd.Timestamp(brk_day).date()) if brk_day is not None else None, "attempts": attempts, "recent_fail": recent_fail,
                    "box_miss": box_grade(bx, float((g["h"] / g["l"] - 1).tail(20).mean()) if {"h", "l"} <= set(g.columns) else None) if bx else [],
                    "span_weeks": bx.get("span_weeks") if bx else None, "depth": bx.get("depth") if bx else None,
                    "top_src": "manual" if manual else (bx["src"] if bx else None), "stop": round(top * (1 - FAIL), 2), "rs": s.get("rsr"), "rs4w": s.get("rs4w"),
                    "rs6w": s.get("rs6w"), "sub": s.get("sub"), "sub_rank": sb.get("rank"), "sub_n": nsub, "vdry": s.get("vdry"),
                    "adr": s.get("adr"), "added": r.get("added"), "ref_px": ref, "since": round(float(c[-1] / ref - 1), 4) if ref else None,
                    "note": r.get("note", "")})
    early = scan_early(adjusted, theme_data, {r["ticker"] for r in rows})
    order = {"A": 0, "B": 1}
    out.sort(key=lambda x: (order.get(x["tier"], 9), -(x.get("rs") or 0)))
    return {"date": str(pd.Timestamp(last).date()) if last is not None else None, "rows": out, "early": early,
            "rules": {"near": NEAR, "ext": EXT, "fail": FAIL}}


def scan_early(adjusted, theme_data, skip=()):
    """Auto list of EARLY-phase names (① setting up / ② breakout) so the box entry isn't missed: RS 80+, $10+, $20M+/day, rising 150-day,
    a clean box (box_grade: 1 year+, 1.35x+ deep, no spike inside, ADR <= 10%) and daily ADR >= 3%, sub-theme in the top half. Same box + phase rules as the hand-picked list. Capped at 15, earliest phase first."""
    subs = {s.get("theme"): s for s in theme_data.get("subthemes", [])}; n = len(subs) or 1
    cand = [s for s in theme_data.get("stocks", []) if s.get("is_stock", True) and (s.get("rsr") or 0) >= 80 and (s.get("price") or 0) >= 10
            and s["t"] not in skip and (subs.get(s.get("sub"), {}).get("rank") or n) <= n / 2]
    if not cand:
        return []
    df = adjusted[adjusted["ticker"].isin([s["t"] for s in cand])]
    meta = {s["t"]: s for s in cand}; out = []
    for t, g in df.groupby("ticker"):
        g = g.sort_values("date")
        if len(g) < 300 or "o" not in g.columns:
            continue
        c = g["c"].to_numpy(float); v = g["v"].to_numpy(float) if "v" in g.columns else None
        if v is not None and np.mean(c[-20:] * v[-20:]) < 20e6:
            continue
        s150 = pd.Series(c).rolling(150).mean().to_numpy()
        if not (s150[-1] > s150[-21]):
            continue
        bx = weekly_box(g)
        if not bx:
            continue
        top, brk = bx["top"], bx["breakout"]
        adr = float((g["h"] / g["l"] - 1).tail(20).mean()) if {"h", "l"} <= set(g.columns) else None
        if box_grade(bx, adr) or (adr is not None and adr < 0.03):   # < 3% daily ADR = slow / defensive (CTAS, ADP...), not this trade
            continue
        pos = float(c[-1] / top - 1)
        last_day = g["date"].iloc[-1]
        wk = int((last_day - brk).days // 7) if brk is not None else None
        peak = float(g[g["date"] >= brk - pd.Timedelta(days=6)]["c"].max() / top - 1) if brk is not None else None
        rf = bx["last_fail"] is not None and (last_day - bx["last_fail"]).days <= 56
        ph = phase_of(pos, wk, peak, rf)
        if ph not in ("setting_up", "breakout"):
            continue
        m = meta[t]; sb = subs.get(m.get("sub"), {})
        out.append({"t": t, "name": m.get("name"), "state": ph, "price": round(float(c[-1]), 2), "top": top, "vs_top": round(pos, 4),
                    "breakout": str(brk.date()) if brk is not None else None, "weeks": wk, "peak": round(peak, 4) if peak is not None else None,
                    "attempts": bx["attempts"], "recent_fail": rf, "top_src": bx["src"],
                    "rs": m.get("rsr"), "rs4w": m.get("rs4w"), "sub": m.get("sub"), "sub_rank": sb.get("rank"), "sub_n": n,
                    "stop": round(top * (1 - FAIL), 2), "depth": bx["depth"], "span_weeks": bx["span_weeks"]})
    out.sort(key=lambda x: (0 if x["state"] == "setting_up" else 1, -(x["rs4w"] or 0)))
    return out[:15]
