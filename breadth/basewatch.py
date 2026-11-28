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


def weekly_box(g):
    """Box top the way Adam draws it (Nov 28, 2026, LFST + DIS weekly charts): where the weekly candle BODIES cluster, not the single
    highest close or wick. Walk forward week by week: top = 90th percentile of weekly body tops (max of open/close) of all earlier weeks
    (40+ needed); the breakout = first weekly close above that top that never closes 15%+ back under it afterwards.
    g: daily bars (date, o, c) for one ticker. Returns (top, breakout Timestamp or None); top = the latest base's level if no breakout."""
    g = g.sort_values("date").set_index("date")
    w = g.resample("W-FRI").agg({"o": "first", "c": "last"}).dropna()
    if len(w) <= BASE_WEEKS:
        return None, None
    body = w[["o", "c"]].max(axis=1).to_numpy(float); c = w["c"].to_numpy(float)
    for i in range(BASE_WEEKS, len(w)):
        lvl = float(np.percentile(body[:i], PCT))
        if c[i] > lvl and c[i:].min() > lvl * 0.85:
            return round(lvl, 2), w.index[i]
    return round(float(np.percentile(body, PCT)), 2), None


def load(path=CSV):
    try:
        with open(path, newline="") as f:
            return [r for r in csv.DictReader(f) if r.get("ticker")]
    except FileNotFoundError:
        return []


def phase_of(pos, weeks, peak):
    """Phase of the box setup (Adam, Nov 28 2026: "tag one phase of the setup and another as an earlier phase").
    pos = price / box top - 1; weeks = weeks since the weekly breakout (None = no breakout); peak = highest close / top - 1 since it.
      setting_up  1 · no breakout yet, within 5% under the top (earliest: alert at the top)
      breakout    2 · broke out <= 4 weeks ago, <= 15% over the top (starter)
      retest      3 · within 26 weeks of the breakout: back within 3% of the top after a 6%+ run, or dipped 3-8% under it (add zone)
      trend       4 · older or > 15% over: stage 2 under way, late for the box; buy pullbacks to the 10-week line
      failed        · broke out, now 8%+ back under the top · inside: no breakout, more than 5% under"""
    if weeks is None:
        return "setting_up" if pos >= -0.05 else "inside"
    if pos <= -FAIL:
        return "failed"
    if weeks > 26:
        return "trend"
    if (peak is not None and peak >= 0.06 and pos <= 0.03) or pos < -NEAR:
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
        auto_top, brk_day = weekly_box(g) if not g.empty and "o" in g.columns else (None, None)
        top = float(r["box_top"]) if (r.get("box_top") or "").strip() else auto_top
        if not top:
            out.append({"t": t, "tier": r["tier"], "top": None, "note": r.get("note", ""), "state": "nodata"}); continue
        s = stocks.get(t, {})
        if g.empty:
            out.append({"t": t, "tier": r["tier"], "top": top, "note": r.get("note", ""), "state": "nodata"}); continue
        c = g["c"].to_numpy(float)
        last = max(last, g["date"].iloc[-1]) if last is not None else g["date"].iloc[-1]
        wk = None; peak = None
        if brk_day is not None and not (r.get("box_top") or "").strip():
            last_day = g["date"].iloc[-1]
            wk = int((pd.Timestamp(last_day) - pd.Timestamp(brk_day)).days // 7)
            after = g[g["date"] >= pd.Timestamp(brk_day) - pd.Timedelta(days=6)]["c"]
            peak = round(float(after.max() / top - 1), 4)
        elif (r.get("box_top") or "").strip():   # manual top: breakout = first close above it after the last close 3% under
            cc = g["c"].to_numpy(float); under = np.where(cc < top * (1 - NEAR))[0]; st0 = under[-1] + 1 if len(under) else 0
            ab = np.where(cc[st0:] > top)[0]
            if len(ab):
                d0 = g["date"].iloc[st0 + ab[0]]; brk_day = d0
                wk = int((pd.Timestamp(g["date"].iloc[-1]) - pd.Timestamp(d0)).days // 7); peak = round(float(cc[st0 + ab[0]:].max() / top - 1), 4)
        st = phase_of(float(c[-1] / top - 1), wk, peak)
        e21 = pd.Series(c).ewm(span=21, adjust=False).mean().iloc[-1]
        s50 = pd.Series(c).rolling(50).mean().iloc[-1]
        ref = float(r.get("ref_px") or 0) or None
        sb = subs.get(s.get("sub"), {})
        out.append({"t": t, "tier": r["tier"], "name": s.get("name"), "price": round(float(c[-1]), 2), "top": top,
                    "vs_top": round(float(c[-1] / top - 1), 4), "weeks": wk, "peak": peak, "state": st, "ema21": round(float(e21), 2),
                    "above21": bool(c[-1] > e21), "sma50": round(float(s50), 2) if s50 == s50 else None,
                    "breakout": str(brk_day.date()) if brk_day is not None else None, "top_src": "manual" if (r.get("box_top") or "").strip() else "weekly bodies", "stop": round(top * (1 - FAIL), 2), "rs": s.get("rsr"), "rs4w": s.get("rs4w"),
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
    box 1.3x+ deep, sub-theme in the top half. Same box + phase rules as the hand-picked list. Capped at 15, earliest phase first."""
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
        top, brk = weekly_box(g)
        if not top:
            continue
        base = g[g["date"] < brk] if brk is not None else g
        if top / base["c"].min() < 1.3:
            continue
        pos = float(c[-1] / top - 1)
        wk = int((g["date"].iloc[-1] - brk).days // 7) if brk is not None else None
        peak = float(g[g["date"] >= brk - pd.Timedelta(days=6)]["c"].max() / top - 1) if brk is not None else None
        ph = phase_of(pos, wk, peak)
        if ph not in ("setting_up", "breakout"):
            continue
        m = meta[t]; sb = subs.get(m.get("sub"), {})
        out.append({"t": t, "name": m.get("name"), "state": ph, "price": round(float(c[-1]), 2), "top": top, "vs_top": round(pos, 4),
                    "breakout": str(brk.date()) if brk is not None else None, "weeks": wk, "peak": round(peak, 4) if peak is not None else None,
                    "rs": m.get("rsr"), "rs4w": m.get("rs4w"), "sub": m.get("sub"), "sub_rank": sb.get("rank"), "sub_n": n,
                    "stop": round(top * (1 - FAIL), 2), "depth": round(float(top / base["c"].min()), 2)})
    out.sort(key=lambda x: (0 if x["state"] == "setting_up" else 1, -(x["rs4w"] or 0)))
    return out[:15]
