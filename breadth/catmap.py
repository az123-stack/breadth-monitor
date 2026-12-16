"""Catalyst map (Adam, Dec 16, 2026: "I saw music-map.com ... I want the top 30 catalysts in the market and which stocks are most
connected to each; sometimes more than one; with lines to each catalyst"). v3 Groups -> Catalyst map. Information only.

ONLY WHAT IS IN PLAY (Adam, same night: "I don't want a catalyst triggering unless it's heavily in play ... less weight as time goes on ...
be very ruthless"). Being a theme is not enough. A catalyst gets on only with a SHOCK its stocks reacted to:
  group    its tied stocks beat or lagged SPY by 2+ of their own normal days (1 session, or 5 sessions together), 70%+ the same way
  driver   the driver itself (bitcoin, oil, gas, gold, copper, 10-yr yield, Nvidia) moved 2+ normal days AND its stocks went with it
  stock    one heavyweight ($100B+ or $2B+ traded a day) jumped or sank 2+ normal days on its own news and its closest look-alikes
           followed. Not listed if the move belongs to a catalyst that fired that day (Exxon on an oil day is oil, not Exxon).
Weight = shock size x share of its stocks that reacted (x how tightly a group really trades together), then it FADES: halves every HALF sessions while the group is still moving, every
QUIET sessions once it goes quiet; a new shock resets it. Below KEEP it is off the map. 30 is a ceiling, never a quota.
"Still moving" = a 1+ normal-day move, or the driver (no driver: the group vs SPY) within EDGE of its 20-session low after a drop, or
high after a jump: a slide that keeps going keeps its weight.
"Normal day" = median absolute move over the prior 120 sessions x 1.48, so a few wild weeks don't make a crash look ordinary.

Each line carries two separate facts, never mixed up on the page:
  tie    why the business depends on the catalyst (critical / major / partial), by hand in data/catalyst_map.json with the reason
  moves  how the stock actually trades with it: correlation over WINDOW sessions, after taking out SPY, with the driver or, with no
         driver, with the average of the OTHER tied stocks (never itself). Signs are flipped for names the catalyst hurts.
Link 0-100 = half tie (critical 100, major 70, partial 40) + half moves (correlation 0 -> 0, FULL or more -> 100).
"Trades like it" = a theme stock with NO listed tie whose moves are >= EXTRA in this window AND >= EXTRA_PRIOR in the window before
(two separate periods, because ~1,200 stocks x ~35 catalysts would throw up flukes in one). At most EXTRA_MAX a catalyst.
All thresholds are design choices, not fitted or tested for returns. Not a buy signal. Layer `catalyst_map` in data/layers.json.
"""
import json

import numpy as np
import pandas as pd

from . import config as C

FILE = "catalyst_map.json"
SHOW = 30
WINDOW = 60
MIN_OBS = 40
FULL = 0.60
EXTRA, EXTRA_PRIOR, EXTRA_MAX = 0.50, 0.35, 3
Z_MIN, Z5_MIN, Z_CAP = 2.0, 2.5, 6.0   # shock size in normal days: needed in 1 session / by a group over 5 sessions / counted at most
G1, G5 = 0.015, 0.04                   # smallest group move vs SPY that can count (1 session / 5 sessions)
TOGETHER, TOGETHER_DRV = 0.70, 0.60    # share of tied stocks going the same way
HALF, QUIET, KEEP = 3.0, 1.5, 1.25     # half-life in sessions while moving / once quiet; weight needed to stay on
EDGE = 0.03                            # how near the 20-session extreme counts as still going
TRAIL = 25                             # sessions replayed to work out today's weight
CAP, DV_BIG = 1e11, 2e9                # heavyweights: market cap, or average $ traded a day
S1, S5 = 0.035, 0.08                   # smallest single-stock move (1 / 5 sessions)
COHESION = 0.40                        # typical correlation inside a group for full weight (looser groups count for less)
PEERS, PEER_MIN, FOLLOW, FOLLOW_N = 20, 0.45, 0.20, 4   # closest look-alikes; correlation to count; share and number that must follow
TIE = {"critical": 100, "major": 70, "partial": 40}
MAX_DAY = 0.40            # bigger one-day moves (deal prices, trial results) are left out of correlations
MIN_DV = 5e6              # $ a day for "trades like it" names
BENCH = "SPY"


def load(path=None):
    d = json.loads((path or C.DATA_DIR / FILE).read_text())
    ids = [c["id"] for c in d["catalysts"]]
    if len(ids) != len(set(ids)):
        raise ValueError("catalyst map: duplicate id")
    for c in d["catalysts"]:
        for k in ("subs", "names", "hurt_subs", "hurt_names"):
            for n, v in (c.get(k) or {}).items():
                if len(v) != 2 or v[0] not in TIE or not v[1]:
                    raise ValueError(f"catalyst map: {c['id']} / {n}: needs [critical|major|partial, reason]")
    return d


def ties(cat, members):
    """{ticker: (tie, reason, sign)}; a single-name entry beats its sub-theme's, and 'hurt' beats 'helped' at the same level."""
    out = {}
    for key, sign in (("subs", 1), ("hurt_subs", -1)):
        for s, (tie, how) in (cat.get(key) or {}).items():
            for t in members.get(s, []):
                if t not in out or sign < 0 or TIE[tie] > TIE[out[t][0]]:
                    out[t] = (tie, how, sign)
    for key, sign in (("names", 1), ("hurt_names", -1)):
        for t, (tie, how) in (cat.get(key) or {}).items():
            out[t] = (tie, how, sign)
    return out


def residuals(r, m):
    """Returns with the market part taken out (beta to SPY over the same window). r: frame, m: series."""
    x = (m - m.mean()).to_numpy()
    a = r.to_numpy(dtype=float)
    ok = np.isfinite(a) & np.isfinite(x)[:, None]
    n = ok.sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        am = np.where(ok, a, 0).sum(0) / n
        X = np.where(ok, x[:, None], 0)
        xm = X.sum(0) / n
        dx = np.where(ok, X - xm, 0)
        beta = (dx * np.where(ok, a - am, 0)).sum(0) / (dx ** 2).sum(0)
        e = np.where(ok, a - am - beta * (X - xm), np.nan)
    e[:, n < MIN_OBS] = np.nan
    return pd.DataFrame(e, index=r.index, columns=r.columns)


def _corr(a, b):
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < MIN_OBS or a[ok].std() < 1e-9 or b[ok].std() < 1e-9:
        return None
    return float(np.corrcoef(a[ok], b[ok])[0, 1])


def moves_with(res, tied, driver=None):
    """{ticker: correlation} for tied stocks (leave-one-out basket, or the driver), plus the function that scores any other ticker."""
    cols = [t for t in tied if t in res.columns and res[t].notna().sum() >= MIN_OBS]
    if driver is not None:
        d = driver.to_numpy(dtype=float)
        score = lambda t: _corr(res[t].to_numpy(), d)
        return {t: None if (v := score(t)) is None else v * tied[t][2] for t in cols}, score
    core = [t for t in cols if tied[t][0] != "partial"] or cols
    # each stock counts by its own normal size, so one wild small cap doesn't become the basket
    z = pd.DataFrame({t: res[t] * tied[t][2] / res[t].std() for t in core}).clip(-4, 4)
    tot, cnt = z.sum(axis=1).to_numpy(), z.notna().sum(axis=1).to_numpy().astype(float)

    def basket(skip=None):
        a, n = tot, cnt
        if skip in z.columns:
            s = z[skip]
            a, n = tot - s.fillna(0).to_numpy(), cnt - s.notna().to_numpy()
        return np.where(n >= 2, a / np.where(n > 0, n, 1), np.nan)
    full = basket()
    out = {}
    for t in cols:
        v = _corr(res[t].to_numpy(), basket(t))
        out[t] = None if v is None else v * tied[t][2]
    return out, (lambda t: _corr(res[t].to_numpy(), full))


def link(tie, corr):
    """0-100; a stock too new to measure is scored on its tie alone (the page says so)."""
    if corr is None:
        return TIE[tie]
    return int(round(0.5 * TIE[tie] + 50 * min(max(corr / FULL, 0), 1)))


def _driver(key, dates, raw=None):
    """Daily moves of the driver on our dates: a ticker's % move, or a macro series (yield: change in points)."""
    if key and raw is not None and key in raw.columns:
        return raw[key]
    p = C.DATA_DIR / "macro.json"
    if not key or not p.exists():
        return None
    rows = (json.loads(p.read_text()).get(key) or {}).get("rows") or []
    if len(rows) < WINDOW:
        return None
    s = pd.Series({pd.Timestamp(d): float(v) for d, v in rows}).sort_index()
    if (dates[-1] - s.index[s.index <= dates[-1]][-1]).days > 6:      # stale feed: fall back to the basket
        return None
    lv = s.reindex(s.index.union(dates)).ffill().reindex(dates)
    return lv.diff() if key == "tnx" else lv.pct_change(fill_method=None)


def _news(cat, stories, brief, asof):
    """Latest line for a catalyst: its dashboard story (if open) or the morning macro brief, else the hand-written one."""
    st = next((s for s in stories if s.get("id") == cat.get("story")), None)
    nxt = [dict(date=x["date"], name=x["name"]) for x in (cat.get("next") or [])]
    out = None
    if st:
        nxt += [dict(date=x["date"], name=x["name"]) for x in (st.get("catalysts") or []) if x.get("date") and x.get("name")]
        out = {"txt": st.get("changed") or st.get("summary"), "date": st.get("updated"), "src": "Trade stories", "story": st["id"],
               "status": st.get("status"), "title": st.get("title")}
        if st.get("status") == "resolved":
            out["date"] = st.get("resolved") or out["date"]
    if cat.get("brief") and (brief or {}).get(cat["brief"]):
        out = {"txt": brief[cat["brief"]], "date": (brief.get("written") or brief.get("for_date") or "")[:10], "src": "Morning macro brief"}
    if cat.get("now") and (not out or (cat.get("date") or "") > (out["date"] or "") or out.get("status") == "resolved"):
        out = {"txt": cat["now"], "date": cat.get("date"), "src": cat.get("src"), "url": cat.get("url")}
    seen, keep = set(), []
    for x in sorted(nxt, key=lambda x: x["date"]):
        if x["date"] >= asof and (x["date"], x["name"]) not in seen:
            seen.add((x["date"], x["name"])); keep.append(x)
    return out, keep[:3]


def _json(p):
    try:
        return json.loads(p.read_text())
    except Exception:
        return {}


def normal(x, n=120):
    """Size of a normal day before each date (robust: median absolute move, so recent wild days don't set the bar)."""
    return (x.abs().rolling(n, min_periods=40).median() * 1.4826).shift(1)


def nxt_normal(x, n=120):
    """Normal day to judge the NEXT session by (normal() without the shift): the page uses it on live prices."""
    return float(x.abs().iloc[-n:].median() * 1.4826)


def shocks(b, together, d=None, d_floor=0.03, points=False):
    """Per session: s = shock size (0 = none), k = sessions it took (1 or 5), tg = share of stocks on the group's side, still = fades
    slowly. b: group move vs SPY; together(k): that share over k sessions; d: the driver's own move (points: a yield, not a price)."""
    sd = normal(b)
    x = b if d is None else d                                  # whose direction and extremes we follow
    o = pd.DataFrame({"s": 0.0, "k": 1, "tg": 0.0, "dir": np.nan}, index=b.index)
    for k, floor, need in ((1, G1, Z_MIN), (5, G5, Z5_MIN)):
        mv = b.rolling(k).sum()
        z = mv / (sd.shift(k - 1) * k ** 0.5)
        tg = together(k)
        s = (z.abs().clip(upper=Z_CAP) * tg).where((z.abs() >= need) & (mv.abs() >= floor) & (tg >= TOGETHER), 0)
        if d is not None:
            dm = d.rolling(k).sum()
            dz = dm / (normal(d).shift(k - 1) * k ** 0.5)
            hit = ((dz.abs() >= Z_MIN) & (dm.abs() >= d_floor * (1 if k == 1 else 2)) & (z.abs() >= 0.75) & (np.sign(z) == np.sign(dz))
                   & (tg >= TOGETHER_DRV))
            s = np.maximum(s, (dz.abs().clip(upper=Z_CAP) * tg).where(hit, 0))
        s = s.fillna(0)
        up = s > o["s"]
        o.loc[up, "s"], o.loc[up, "k"], o.loc[up, "tg"], o.loc[up, "dir"] = s[up], k, tg[up], np.sign(x.rolling(k).sum())[up]
    o["dir"] = o["dir"].ffill()
    lv = x.fillna(0).cumsum() if points else (1 + x.fillna(0)).cumprod()
    lo, hi = lv.rolling(20, min_periods=5).min(), lv.rolling(20, min_periods=5).max()
    at_lo = (lv - lo) <= (EDGE if points else EDGE * lo)
    at_hi = (hi - lv) <= (EDGE if points else EDGE * hi)
    o["still"] = ((b / sd).abs() >= 1) | (at_lo & (o["dir"] < 0)) | (at_hi & (o["dir"] > 0))
    return o


def fade(s, still):
    """Weight per session: yesterday's weight faded (faster once the group goes quiet), or today's shock if that is bigger."""
    w, out = 0.0, []
    for x, q in zip(s.to_numpy(), still.to_numpy()):
        w = max(w * 0.5 ** (1 / (HALF if q else QUIET)), x)
        out.append(w)
    return pd.Series(out, index=s.index)


def _peers(R, t):
    """Correlation of every stock's market-free moves with t's (R: residuals, already centred)."""
    A = R.to_numpy()
    x = R[t].to_numpy()
    ok = np.isfinite(A) & np.isfinite(x)[:, None]
    a, y = np.where(ok, A, 0), np.where(ok, x[:, None], 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        v = (a * y).sum(0) / np.sqrt((a ** 2).sum(0) * (y ** 2).sum(0))
    v[ok.sum(0) < MIN_OBS] = np.nan
    return pd.Series(v, index=R.columns).drop([t, BENCH], errors="ignore").dropna()


def heavyweights(columns, caps, dv, names):
    return [t for t in columns if t != BENCH and names.get(t) and not any(w in names[t] for w in ("ETF", "Fund", "Trust"))
            and (caps.get(t, 0) >= CAP or dv[t].iloc[-20:].mean() >= DV_BIG)]


def big_stocks(raw, close, dv, caps, names, owned):
    """Single-stock shocks in the last TRAIL sessions: [{t, day, mv, k, s, peers}]. owned(t, day, sign) -> True when the move belongs to
    a catalyst that fired that day."""
    ex = raw.sub(raw[BENCH], axis=0)
    big = heavyweights(raw.columns, caps, dv, names)
    sd = normal(ex)
    out = []
    for i in range(max(len(raw) - TRAIL, WINDOW + 5), len(raw)):
        day = raw.index[i]
        fired = []
        for t in big:
            z1, m1 = ex[t].iloc[i] / sd[t].iloc[i], ex[t].iloc[i]
            if abs(z1) >= Z_MIN and abs(m1) >= S1:
                fired.append((t, m1, z1))
        if not fired:
            continue
        w = raw.iloc[i - WINDOW:i]                        # look-alikes are picked on the sessions BEFORE the shock
        R = residuals(w.mask(w.abs() > MAX_DAY), w[BENCH])
        hits = []
        for t, m, z in fired:
            s = np.sign(m)
            cr = _peers(R, t)
            near = cr[cr >= PEER_MIN].nlargest(PEERS)
            got = [p for p in near.index if s * ex[p].iloc[i] >= max(0.01, sd[p].iloc[i])]
            if len(got) < FOLLOW_N or len(got) / len(near) < FOLLOW or owned(t, day, s):
                continue
            hits.append({"t": t, "i": i, "day": day, "mv": float(raw[t].iloc[i]), "ex": float(m), "z": float(z), "s": float(min(abs(z), Z_CAP) * (0.5 + 0.5 * len(got) / len(near))),
                         "n": len(near), "peers": [(p, round(float(near[p]), 2), round(float(raw[p].iloc[i]), 4)) for p in got]})
        # one cause per cluster: a name that follows a harder-hit heavyweight the same day is a follower
        hits.sort(key=lambda h: -abs(h["ex"]) * max(caps.get(h["t"], 0), dv[h["t"]].iloc[-20:].mean() * 50))
        seen = set()
        for h in hits:
            if h["t"] not in seen:
                out.append(h)
            seen |= {p[0] for p in h["peers"]}
    return out, sd


def _about(txt, kw):
    return not kw or any(k in (txt or "").lower() for k in kw)


def _near(when, day, k):
    """Logged on the shock day, the evening before, or (a 5-session slide) during it."""
    n = (day - pd.Timestamp(when)).days
    return 0 <= n <= (7 if k == 5 else 3 if day.weekday() == 0 else 1)


def _when(st, day, k, kw):
    """The dashboard story's own event for the shock, if it logged one about this catalyst."""
    ev = [e for e in (st or {}).get("timeline") or [] if e.get("event") and _near(e["date"], day, k) and _about(e["event"], kw)]
    e = max(ev, key=lambda e: e["date"]) if ev else None
    return {"txt": e["event"], "date": e["date"], "src": e.get("source") or "Trade stories", "url": e.get("url")} if e else None


def _short(name, t):
    s = (name or t).split(",")[0].split(" Class ")[0]
    for w in (" Inc.", " Inc", " Corporation", " Corp.", " Corp", " Company", " Companies", " Holdings", " Holding", " Group", " plc", " PLC", " NV", " N.V.", " Ltd.", " Ltd", " Limited", " Co."):
        s = s[:-len(w)] if s.endswith(w) else s
    return s.rstrip(" &") or t


EARN = ("earnings", "revenue", "results", "guidance", "quarter", "outlook", "reports", "beat")


def compute(adjusted, theme_data, subthemes, path=None, days=220):
    """Everything up to the weights, for every catalyst in the pool (build() keeps the ones in play; tests and calibration use this)."""
    cfg = load(path)
    members = subthemes.groupby("subtheme")["ticker"].apply(list).to_dict()
    stocks = {s["t"]: s for s in theme_data["stocks"]}
    T = {c["id"]: ties(c, members) for c in cfg["catalysts"]}
    drv = {c["driver"] for c in cfg["catalysts"] if c.get("driver")}
    want = set().union(*T.values()) | set(stocks) | drv | {BENCH}
    a = adjusted
    if days:
        a = a[a["date"] >= np.sort(a["date"].unique())[-days:][0]]
    a = a[a["ticker"].isin(want)]
    close = a.pivot_table(index="date", columns="ticker", values="c").sort_index().astype(float)
    dv = (close * a.pivot_table(index="date", columns="ticker", values="v").reindex_like(close)).astype(float)
    raw = close.pct_change(fill_method=None)
    ex = raw.clip(-0.5, 0.5).sub(raw[BENCH], axis=0)
    w60 = raw.iloc[-WINDOW:]
    R1 = residuals(w60.mask(w60.abs() > MAX_DAY), w60[BENCH])
    G = {}
    for c in cfg["catalysts"]:
        tied = {t: v for t, v in T[c["id"]].items() if t in close.columns and pd.notna(close[t].iloc[-1]) and t != c.get("driver")}
        core = [t for t in tied if tied[t][0] != "partial"]
        if len(core) < 3:
            core = list(tied)
        if len(core) < 3:
            continue
        e = ex[core] * pd.Series({t: tied[t][2] for t in core})
        b = e.mean(axis=1)

        def together(k, e=e, b=b):
            r, g = e.rolling(k).sum(), b.rolling(k).sum()
            return (r.gt(0).sum(axis=1).where(g > 0, r.lt(0).sum(axis=1)) / r.notna().sum(axis=1)).fillna(0)
        d = _driver(c.get("driver"), close.index, raw)
        tnx = c.get("driver") == "tnx"
        o = shocks(b, together, d, 0.08 if tnx else 0.03, tnx)
        mv, score = moves_with(R1, tied, None if d is None else d.iloc[-WINDOW:])
        coh = 1.0
        if d is None:                                          # a loose collection of stocks is a label, not a catalyst
            m = [mv[t] for t in core if mv.get(t) is not None]
            coh = min(1, max(0, float(np.median(m)) / COHESION)) if m else 0
            o["s"] *= coh
        G[c["id"]] = {"c": c, "tied": tied, "core": core, "b": b, "s": o["s"], "k": o["k"], "tg": o["tg"], "still": o["still"],
                      "w": fade(o["s"], o["still"]), "d": d, "mv": mv, "score": score, "coh": coh}
    return cfg, stocks, close, dv, raw, ex, G


def build(adjusted, theme_data, subthemes, path=None):
    """adjusted: split-adjusted bars; subthemes: store.load_subthemes() frame. Returns the DATA.themes.catmap payload."""
    cfg, stocks, close, dv, raw, ex, G = compute(adjusted, theme_data, subthemes, path)
    from . import store, strength
    names, caps = store.load_names(), strength.mega_caps()
    r = raw.mask(raw.abs() > MAX_DAY)
    prior = r.iloc[-2 * WINDOW:-WINDOW]
    R0 = residuals(prior, prior[BENCH]) if len(prior) >= MIN_OBS else None
    ds = lambda d: pd.Timestamp(d).strftime("%Y-%m-%d")
    asof = ds(close.index[-1])
    stories = _json(C.DOCS_DIR / "stories.json").get("stories") or []
    brief = _json(C.DOCS_DIR / "agent" / "macro_brief.json")
    reports = {(x["t"], x["date"]) for g in (theme_data.get("earnings") or {}).get("rows") or [] for x in g.get("reports") or []}
    dv20 = dv.iloc[-20:].mean()
    # ETFs out of the "trades like it" search: no name, or a fund-like name (same rule as Theme Dash)
    pool = [t for t, s in stocks.items() if t in raw.columns and s.get("name") and not any(w in s["name"] for w in ("ETF", "Fund", "Trust"))
            and dv20.get(t, 0) >= MIN_DV]
    f4 = lambda v: None if v is None or not np.isfinite(v) else round(float(v), 4)
    rows, watch, gone = [], [], []
    for cid, g in G.items():
        c, b, w, s = g["c"], g["b"], g["w"], g["s"]
        tied, d = g["tied"], g["d"]
        mv, score = g["mv"], g["score"]
        links = [[t, link(tie, mv.get(t)), tie[0], None if mv.get(t) is None else round(mv[t], 2), sign, how] for t, (tie, how, sign) in tied.items()]
        links.sort(key=lambda x: (-x[1], -(x[3] or 0), x[0]))
        hit = [i for i in range(max(0, len(s) - TRAIL), len(s)) if s.iloc[i] > 0]
        base = {"id": cid, "name": c["name"], "kind": "group", "sd": f4(nxt_normal(b)), "dsd": None if d is None or c.get("driver") == "tnx" else f4(nxt_normal(d)), "drv": c.get("driver"), "coh": round(g["coh"], 2),
                "core": g["core"], "links": links, "what": c["what"], "w": round(float(w.iloc[-1]), 2)}
        if w.iloc[-1] < KEEP:
            if (w.iloc[-6:-1] >= KEEP).any():
                last = [i for i in range(len(w) - 6, len(w) - 1) if w.iloc[i] >= KEEP][-1]
                gone.append({"name": c["name"], "date": ds(w.index[last + 1]), "shock": ds(s.index[hit[-1]]) if hit else None})
            watch.append({**base, "links": links[:15]})
            continue
        i = hit[-1]
        first = i                                              # start of this episode: back while the weight never dropped under KEEP
        while first > 0 and w.iloc[first - 1] >= KEEP:
            first -= 1
        k = int(g["k"].iloc[i])
        st = next((x for x in stories if x.get("id") == c.get("story")), None)
        news, nxt = _news(c, stories, brief, asof)
        day = s.index[i]
        cause = _when(st, day, k, c.get("kw"))
        if not cause and news and _about(news.get("txt"), c.get("kw")) and (news.get("date") or "") >= ds(day - pd.Timedelta(days=4)) and news.get("status") != "resolved":
            cause = news
        latest = news if news and _about(news.get("txt"), c.get("kw")) and news.get("status") != "resolved" and (news.get("date") or "") > ((cause or {}).get("date") or ds(day)) else None
        x = {**base, "next": nxt, "cause": cause, "latest": latest, "driver": c.get("driver") if d is not None else None,
             "shock": {"date": ds(day), "ago": len(s) - 1 - i, "k": k, "mv": f4(b.iloc[i - k + 1:i + 1].sum()), "tg": round(float(g["tg"].iloc[i]), 2),
                       "drv": None if d is None else f4(d.iloc[i - k + 1:i + 1].sum())},
             "since": ds(s.index[first]), "d1": f4(b.iloc[-1]), "d5": f4(b.iloc[-5:].sum()), "drv1": None if d is None else f4(d.iloc[-1]),
             "drv5": None if d is None else f4(d.iloc[-5:].sum()), "hist": [round(float(v), 2) for v in w.iloc[-15:]], "extra": []}
        if R0 is not None:
            _, s0 = moves_with(R0, tied, None if d is None else d.iloc[-2 * WINDOW:-WINDOW])
            for t in pool:
                v = score(t) if t not in tied and t != c.get("driver") else None
                if v is None or abs(v) < EXTRA or t not in R0.columns:
                    continue
                p = s0(t)
                if p is not None and p * np.sign(v) >= EXTRA_PRIOR:
                    x["extra"].append([t, round(v, 2)])
        rows.append(x)
    # a look-alike belongs to the one catalyst it follows most closely
    best = {}
    for x in rows:
        for t, v in x["extra"]:
            if t not in best or abs(v) > abs(best[t][1]):
                best[t] = (x["id"], v)
    for x in rows:
        x["extra"] = sorted((e for e in x["extra"] if best[e[0]][0] == x["id"]), key=lambda e: -abs(e[1]))[:EXTRA_MAX]

    def owned(t, day, sign):
        for g in G.values():
            if t == g["c"].get("driver"):
                return True
            v = g["tied"].get(t)
            if v and v[0] != "partial" and g["s"].get(day, 0) > 0 and np.sign(g["b"][day]) == sign * v[2]:
                return True
        return False
    hits, sd = big_stocks(raw, close, dv, caps, names, owned)
    last = {}
    for h in hits:                                             # the strongest surviving shock per stock
        t = h["t"]
        q = (ex[t] / sd[t]).abs().iloc[h["i"] + 1:]
        hist = [h["s"]]
        for v in q:
            hist.append(hist[-1] * 0.5 ** (1 / (HALF if v >= 1 else QUIET)))
        h["w"], h["hist"] = hist[-1], hist
        if t not in last or h["w"] > last[t]["w"]:
            last[t] = h
    for t, h in last.items():
        short = _short(names.get(t), t)
        words = {t.lower(), short.split()[0].lower()}
        ev = [e for st in stories for e in (st.get("timeline") or []) if e.get("event") and _near(e["date"], h["day"], 1)
              and words & set(e["event"].lower().replace("'s", "").replace(",", "").replace("(", " ").split())]
        e = max(ev, key=lambda e: e["date"]) if ev else None
        earn = (t, ds(h["day"])) in reports or (t, ds(raw.index[h["i"] - 1])) in reports or bool(e and any(k in e["event"].lower() for k in EARN))
        label = f"{short} {'earnings' if earn else ('jump' if h['mv'] > 0 else 'drop')}"
        if h["w"] < KEEP:
            hw = [i for i, v in enumerate(h["hist"]) if v >= KEEP]
            if hw and h["i"] + hw[-1] >= len(raw) - 6:
                gone.append({"name": label, "date": ds(raw.index[h["i"] + hw[-1] + 1]), "shock": ds(h["day"])})
            continue
        sgn = 1 if h["mv"] > 0 else -1
        rows.append({"id": "x-" + t, "name": label, "kind": "stock", "t": t, "w": round(h["w"], 2), "sd": f4(sd[t].iloc[-1]),
                     "what": f"One heavyweight's own move. Shown because {len(h['peers'])} of its {h['n']} closest look-alikes moved with it that day.",
                     "cause": {"txt": e["event"], "date": e["date"], "src": e.get("source") or "Trade stories", "url": e.get("url")} if e else None, "next": [],
                     "shock": {"date": ds(h["day"]), "ago": len(raw) - 1 - h["i"], "k": 1, "mv": f4(h["mv"]), "tg": round(len(h["peers"]) / h["n"], 2), "drv": None},
                     "since": ds(h["day"]), "d1": f4(raw[t].iloc[-1]), "d5": f4(close[t].iloc[-1] / close[t].iloc[-6] - 1), "driver": t,
                     "hist": ([0.0] * 15 + [round(v, 2) for v in h["hist"]])[-15:], "extra": [], "core": [p[0] for p in h["peers"]],
                     "links": [[p, int(round(min(cr / FULL, 1) * 100)), "f", cr, sgn, f"{'rose' if m > 0 else 'fell'} {abs(m) * 100:.1f}% the same day"]
                               for p, cr, m in sorted(h["peers"], key=lambda p: -p[1])]})
    last60 = r.iloc[-WINDOW:]
    R = residuals(last60, last60[BENCH])
    big = {}
    for t in heavyweights(raw.columns, caps, dv, names):
        if t in R.columns:
            pr = _peers(R, t)
            pr = pr[pr >= PEER_MIN].nlargest(PEERS)
            if len(pr) >= FOLLOW_N:
                big[t] = [_short(names.get(t), t), f4(nxt_normal(ex[t])), [[p, round(float(v), 2), f4(nxt_normal(ex[p]))] for p, v in pr.items()]]
    rows.sort(key=lambda x: (-x["w"], x["name"]))
    shown = rows[:SHOW]
    other = {}                                       # tied names outside our theme lists: the page has no row for them
    for t in ({l[0] for x in shown for l in x["links"]} | {x["t"] for x in shown if x["kind"] == "stock"}) - set(stocks):
        other[t] = {"name": names.get(t, ""), "today": f4(raw[t].iloc[-1]), "d5": f4(close[t].iloc[-1] / close[t].iloc[-6] - 1)}
    gone.sort(key=lambda x: x["date"], reverse=True)
    return {"date": asof, "reviewed": cfg.get("reviewed"), "window": WINDOW, "pool": len(G), "rows": shown, "watch": watch, "gone": gone[:10], "other": other, "big": big,
            "cfg": {"drv": TOGETHER_DRV, "s1": S1, "follow": FOLLOW, "follow_n": FOLLOW_N, "full": FULL, "z": Z_MIN, "cap": Z_CAP, "g1": G1, "together": TOGETHER, "half": HALF, "quiet": QUIET, "keep": KEEP, "max": SHOW}}
