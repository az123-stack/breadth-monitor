"""8 / 21 EMA cross on the daily (Adam, Nov 29 2026: "make sure our brief shouts out the 8ema and 21ema cross on the daily
when it happens"). Information only: it is fed to the story writer (story.py facts) so the morning / evening chapter and the
podcast name a fresh cross. Nothing here moves the picks (DECISIONS.md); layer `ema_cross` in data/layers.json.

Indexes  SPY, QQQ, IWM, RSP, MDY: state (8 over / under 21), the latest cross and how many sessions ago, the gap between the
         two EMAs, and the last EMA values so the evening writer can check today's live close (would_cross) before the
         official bar lands.
Leaders  RS 90+ stocks ($10+, $20M+/day) whose 8 EMA crossed the 21 on the last official session (up = bull cross,
         down = bear cross), strongest RS first.

EMAs are pandas ewm(span, adjust=False) on split-adjusted closes over the whole stored window (~2 years), so the seed has washed out.
"""
import numpy as np
import pandas as pd

FAST, SLOW = 8, 21
INDEXES = [("SPY", "S&P 500"), ("QQQ", "Nasdaq-100"), ("IWM", "Russell 2000"), ("RSP", "Equal-weight S&P"), ("MDY", "Mid caps")]
FRESH = 1          # a cross on the last official session is "fresh" (the shout-out)
RECENT = 5         # still mentioned as "recent" up to this many sessions
NEAR = 0.003       # EMAs within 0.3% of each other = "a cross is close"
LEADER_RS, MIN_PX, MIN_DV, MAX_LEADERS = 90, 10.0, 20e6, 12


def _f(v, nd=2):
    if v is None or pd.isna(v) or not np.isfinite(v):
        return None
    return round(float(v), nd)


def _cross_info(c):
    """c = daily closes (oldest first). Returns state, last cross (direction, date, sessions ago), gap, EMA values."""
    c = c.dropna()
    if len(c) < SLOW * 3:
        return None
    e8 = c.ewm(span=FAST, adjust=False).mean()
    e21 = c.ewm(span=SLOW, adjust=False).mean()
    above = e8 > e21
    flips = above.ne(above.shift()) & above.shift().notna()
    idx = list(np.flatnonzero(flips.to_numpy()))
    last = None
    if idx:
        i = idx[-1]
        last = {"dir": "up" if above.iloc[i] else "down", "date": c.index[i].strftime("%Y-%m-%d"),
                "ago": int(len(c) - 1 - i)}
    gap = e8.iloc[-1] / e21.iloc[-1] - 1
    return {"date": c.index[-1].strftime("%Y-%m-%d"), "close": _f(c.iloc[-1]), "e8": _f(e8.iloc[-1], 4), "e21": _f(e21.iloc[-1], 4),
            "above": bool(above.iloc[-1]), "gap": _f(100 * gap, 2), "near": bool(abs(gap) <= NEAR), "last": last,
            "fresh": bool(last and last["ago"] < FRESH), "recent": bool(last and last["ago"] < RECENT),
            "crosses_60": int(sum(1 for i in idx if i >= len(c) - 60))}


def would_cross(row, price):
    """Evening check: with today's live price, would the 8 EMA be on the other side of the 21 at the close?
    Returns 'up' / 'down' / None. row = one INDEXES payload row (needs e8, e21, above)."""
    if not row or price is None or row.get("e8") is None or row.get("e21") is None:
        return None
    a8, a21 = 2 / (FAST + 1), 2 / (SLOW + 1)
    n8 = row["e8"] + a8 * (price - row["e8"])
    n21 = row["e21"] + a21 * (price - row["e21"])
    now_above = n8 > n21
    if now_above and not row["above"]:
        return "up"
    if not now_above and row["above"]:
        return "down"
    return None


def build(adjusted, theme_data=None):
    """adjusted = split-adjusted daily bars (date, ticker, c, v ...); theme_data supplies stocks (rsr, price, v50) for leaders."""
    stocks = {s["t"]: s for s in (theme_data or {}).get("stocks", []) if s.get("is_stock")}
    lead = [t for t, s in stocks.items() if (s.get("rsr") or 0) >= LEADER_RS and (s.get("price") or 0) >= MIN_PX
            and (s.get("price") or 0) * (s.get("v50") or 0) >= MIN_DV]
    want = {t for t, _ in INDEXES} | set(lead)
    bars = adjusted[adjusted["ticker"].isin(want)]
    if bars.empty:
        return None
    close = bars.pivot_table(index="date", columns="ticker", values="c").sort_index().astype(float)
    idx_rows = []
    for t, name in INDEXES:
        if t not in close:
            continue
        info = _cross_info(close[t])
        if info:
            idx_rows.append({"t": t, "name": name, **info})
    leaders = []
    for t in lead:
        if t not in close:
            continue
        info = _cross_info(close[t])
        if info and info["fresh"]:
            s = stocks[t]
            leaders.append({"t": t, "dir": info["last"]["dir"], "rs": s.get("rsr"), "sub": s.get("sub"),
                            "gap": info["gap"], "e21": _f(100 * (s.get("e21") or 0), 1)})
    leaders.sort(key=lambda r: (r["dir"] != "up", -(r["rs"] or 0)))
    date = close.index[-1].strftime("%Y-%m-%d")
    return {"date": date, "fast": FAST, "slow": SLOW, "indexes": idx_rows,
            "fresh": [r["t"] for r in idx_rows if r["fresh"]],
            "leaders_up": [r for r in leaders if r["dir"] == "up"][:MAX_LEADERS],
            "leaders_down": [r for r in leaders if r["dir"] == "down"][:MAX_LEADERS],
            "n_leaders": len(lead)}


def fact_lines(X, snap=None):
    """Fact-sheet block for the story writer. snap = {ticker: live price} (evening chapter) or None."""
    if not X or not X.get("indexes"):
        return []
    L = [f"\n## 8 / 21 EMA CROSS · daily (official through {X['date']})",
         "RULE: if any line below says FRESH CROSS or CROSSING TODAY, shout it out in the chapter (in **Where we are:**, one "
         "plain sentence: which index, bull or bear cross, what it means for the trend). Otherwise one short clause on the state is enough."]
    for r in X["indexes"]:
        lc = r.get("last") or {}
        side = "8 over 21 (short-term trend up)" if r["above"] else "8 under 21 (short-term trend down)"
        tag = ""
        if r["fresh"]:
            tag = f" · FRESH CROSS: {'BULL (8 crossed ABOVE 21)' if lc.get('dir') == 'up' else 'BEAR (8 crossed BELOW 21)'} on {lc.get('date')}"
        elif r["recent"]:
            tag = f" · recent {'bull' if lc.get('dir') == 'up' else 'bear'} cross {lc.get('ago')} sessions ago ({lc.get('date')})"
        elif lc:
            tag = f" · last cross {lc.get('dir')} {lc.get('ago')} sessions ago"
        near = " · EMAs within 0.3%: a cross is close" if r["near"] and not r["fresh"] else ""
        live = ""
        if snap:
            w = would_cross(r, snap.get(r["t"]))
            if w:
                live = f" · CROSSING TODAY on the live price {snap.get(r['t'])}: {'BULL' if w == 'up' else 'BEAR'} cross if it closes here"
        whips = f" · {r['crosses_60']} crosses in 60 sessions (choppy)" if r["crosses_60"] >= 4 else ""
        L.append(f"- {r['name']} ({r['t']}): {side}, gap {r['gap']:+.2f}%{tag}{near}{live}{whips}")
    up, dn = X.get("leaders_up") or [], X.get("leaders_down") or []
    if up or dn:
        L.append(f"- RS 90+ leaders with a fresh cross ({X.get('n_leaders')} checked): "
                 + (("bull: " + ", ".join(f"{r['t']} (RS {r['rs']:.0f})" for r in up)) if up else "no bull crosses")
                 + ("; bear: " + ", ".join(f"{r['t']} (RS {r['rs']:.0f})" for r in dn) if dn else ""))
    L.append("Context, not a signal: the money 10/20 cross tested as no hands-off signal (R-2026-10-25); a bull cross on the indexes "
             "confirms a turn, it doesn't call one.")
    return L
