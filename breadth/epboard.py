"""EP board: the morning's best episodic-pivot longs AND shorts, ranked (Dec 5, 2026; Adam: "We missed some really episodic pivots
this week ... Netskope had an incredible earnings the day of the cyber security warning ... OpenAI missing targets and knowing ORCL
was heavily tied to it, it should have been identified as a top short. I need to see this surfaced in the future").

Runs inside the Pre-market workflow (every ~10 min, 4:00–9:31 AM ET) right after premarket.py writes docs/premarket.json, and
writes docs/epboard.json. Readers: the Pre-market tab ("EP board" card), the morning story chapter (story.py facts → In play),
the catalyst agent's worklist (EP names researched first) and the 9:12 AM phone alert.

Code measures, agents explain. Every candidate carries the reasons that scored it; the catalyst agent / story writer add the WHY.
Scores are Kristjan's EP checklist turned into points, NOT a tested edge (see the research card R-2026-12-05-ep-board):
  LONG  (gap up ≥ 8%, or ≥ 4% and ≥ 1.5 ADRs or an earnings report; $5+, $20M+/day, steady pre-market trading)
    +2 gap ≥ 8% (an EP-size gap) · +1 gap ≥ 3 ADRs · +2 earnings reaction (report yesterday after the close or today) ·
    +1 catalyst agent "strong" positive · +2 RS ≥ 90 (+1 RS 80–89) · +1 sub-theme top-10 on Strength · +1 within 15% of the 52-wk high ·
    +1 second catalyst: its group or a driver basket is gapping the same way · −2 ADR > 10% · −1 30%+ below the high ·
    −2 red flag from the catalyst agent (offering, pending takeover ...)
  SHORT (gap down ≥ max(3%, 1 ADR), or ≥ 0.75 ADR for a member of a firing driver basket; $5+, $50M+/day)
    +2 gap ≤ −8% or ≤ −2 ADRs (+1 ≤ −4%) · +2 tied to a driver basket that is gapping down (data/exposure.json) ·
    +2 earnings reaction / agent "strong" negative · +2 RS ≤ 20 (+1 RS 21–40) · +1 downtrend (below the 50 EMA or 25%+ off the high) ·
    +1 its group gapping down or bottom-20 on Strength · +1 very liquid ($500M+/day: easy to borrow and to cover)
Driver baskets (data/exposure.json): known dependencies on a private company or a theme (OpenAI → ORCL, CRWV, AMD ...). A basket
"fires" when its members average a 2%+ gap with 70%+ of them moving the same way.
"""
import json
from datetime import datetime

from . import config

OUT = config.DOCS_DIR / "epboard.json"
CFG = dict(min_px=5.0, bars=6, long_gap=0.04, long_adr=1.5, long_dv=20e6, short_gap=0.03, short_adr=1.0, basket_adr=0.75,
           short_dv=50e6, ep_gap=0.08, big_adr=3.0, grp_gap=0.01, basket_gap=0.02, basket_same=0.7, n=8,
           proxy_gap=0.02, head_dv=1e9, head_adr=1.5, huge_adr=5.0, tie_pts={"critical": 3, "major": 2, "partial": 1}, hi_beta=1.5, lag_beta=1.3, lag_exp=0.02, lag_frac=0.5)


def _load(path, default=None):
    try:
        return json.loads(path.read_text())
    except Exception:
        return default


def extra(adjusted, theme_data, min_px=5.0, min_dv=20e6):
    """Liquid common stocks and ADRs OUTSIDE the themed universe, scored nightly so the EP board can rank them pre-market
    (Dec 5 2026 audit: about half of the last 60 sessions' real EPs — gap 8%+, 3x volume, $20M+/day — were outside the themed
    universe, e.g. LSCC +14% Dec 3). Same RS breakpoints as the dashboard (theme_data["rs_bp"])."""
    import csv
    import numpy as np
    from . import strength
    have = {s["t"] for s in theme_data.get("stocks", [])}
    ok = set()
    try:
        ok |= {r["ticker"] for r in csv.DictReader(open(config.ROOT / "data" / "universe.csv"))}
        names = {r["ticker"]: r.get("name", "") for r in csv.DictReader(open(config.ROOT / "data" / "universe.csv"))}
        for r in csv.DictReader(open(config.ROOT / "data" / "ref_names.csv")):
            if r.get("type") == "ADRC":
                ok.add(r["ticker"]); names[r["ticker"]] = r.get("name", "")
    except Exception:
        return []
    sub = adjusted[adjusted["ticker"].isin(ok - have)]
    if sub.empty:
        return []
    w = strength.wide_all(sub)
    c, h, l, v = w["c"], w["h"], w["l"], w["v"]
    v50 = v.rolling(50, min_periods=30).mean().iloc[-1]
    px = c.iloc[-1]
    keep = [t for t in c.columns if px.get(t, 0) >= min_px and (v50.get(t, 0) or 0) * px.get(t, 0) >= min_dv]
    if not keep:
        return []
    c, h, l = c[keep], h[keep], l[keep]
    bp = np.array(theme_data.get("rs_bp") or [])
    raw = strength.rs_raw(c).iloc[-1]
    rs = strength.rate(raw.to_numpy(), bp) if len(bp) else np.full(len(keep), np.nan)
    adr = ((h / l - 1) * 100).rolling(20, min_periods=15).mean().iloc[-1]
    hi = c.rolling(252, min_periods=120).max().iloc[-1]
    e50 = c.ewm(span=50, adjust=False).mean().iloc[-1]
    out = []
    for k, t in enumerate(keep):
        f = lambda x, nd=4: None if x is None or x != x else round(float(x), nd)
        out.append({"t": t, "name": names.get(t, ""), "is_stock": True, "extra": True, "sub": None, "price": f(px[t], 2),
                    "rsr": f(rs[k], 0), "adr": f(adr[t], 2), "v50": f(v50[t], 0), "off_hi": f(px[t] / hi[t] - 1),
                    "e50": f(px[t] / e50[t] - 1)})
    return out


def betas(exposure, n=60):
    """Beta of each basket name's daily return to the basket's proxy (e.g. IBIT for bitcoin) or, without one, to the basket's
    equal-weight average, over the last `n` sessions of stored bars. {basket name: {ticker: beta}}."""
    import glob
    import pandas as pd
    want = set()
    for b in (exposure or {}).get("baskets", []):
        want |= set(b.get("names") or {}) | ({b["proxy"]} if b.get("proxy") else set())
    files = sorted(glob.glob(str(config.ROOT / "data" / "bars" / "*.parquet")))[-(n + 1):]
    if not want or len(files) < 20:
        return {}
    try:
        bars = pd.concat(pd.read_parquet(f, columns=["date", "ticker", "c"]) for f in files)
    except Exception:
        return {}
    r = bars[bars["ticker"].isin(want)].pivot_table(index="date", columns="ticker", values="c").sort_index().pct_change().iloc[1:]
    out = {}
    for b in (exposure or {}).get("baskets", []):
        cols = [t for t in (b.get("names") or {}) if t in r]
        if len(cols) < 3:
            continue
        x = r[b["proxy"]] if b.get("proxy") in r else r[cols].mean(axis=1)
        v = x.var()
        if not v or v != v:
            continue
        out[b["name"]] = {t: round(float(r[t].cov(x) / v), 2) for t in cols if r[t].notna().sum() >= 20}
    return out


def baskets(R, exposure, beta=None):
    """Driver baskets from data/exposure.json, with today's average gap. Returns [{name, gap, same, n, fires, dir, names}]."""
    out = []
    for b in (exposure or {}).get("baskets", []):
        names = {t: (v if isinstance(v, dict) else {"how": v, "tie": "major"}) for t, v in (b.get("names") or {}).items()}
        g = {t: R[t][0] / R[t][1] - 1 for t in names if t in R and R[t][0] and R[t][1]}
        if len(g) < 2:
            continue
        avg = sum(g.values()) / len(g)
        same = sum((v > 0) == (avg > 0) for v in g.values()) / len(g)
        px = b.get("proxy")
        pg = (R[px][0] / R[px][1] - 1) if px in R and R[px][0] and R[px][1] else None
        pmin = b.get("proxy_gap") or CFG["proxy_gap"]
        fires = (abs(avg) >= CFG["basket_gap"] and same >= CFG["basket_same"]) or (pg is not None and abs(pg) >= pmin)
        drive = avg if pg is None else (pg if abs(pg) >= abs(avg) / 2 else avg)   # the move each name "should" make, per 1.0 beta
        bt = (beta or {}).get(b["name"], {})
        out.append({"name": b["name"], "why": b.get("why", ""), "gap": round(avg, 4), "same": round(same, 2), "n": len(g),
                    "fires": fires, "dir": "up" if (pg if pg is not None and abs(pg) >= pmin else avg) > 0 else "down",
                    "proxy": px, "proxy_gap": round(pg, 4) if pg is not None else None, "drive": round(drive, 4),
                    "names": sorted(({"t": t, "gap": round(v, 4), "how": names[t]["how"], "tie": names[t].get("tie", "major"), "beta": bt.get(t)}
                                     for t, v in g.items()), key=lambda r: (-CFG["tie_pts"].get(r["tie"], 2), -(r["beta"] or 0)))})
    out.sort(key=lambda r: (not r["fires"], -abs(r["gap"])))
    return out


NASDAQ = "https://api.nasdaq.com/api/calendar/earnings?date={d}"


def reporters(last, today, prev=None):
    """Tickers that reported after the close on `last` or before the open `today` (Nasdaq's public earnings calendar; fetched once
    per day and cached in the board). Returns a set; empty if the calendar can't be reached."""
    if (prev or {}).get("date") == today and (prev or {}).get("reported") is not None:
        return set(prev["reported"])
    import requests
    out = set()
    for d, keep in ((last, ("time-after-hours", "time-not-supplied")), (today, ("time-pre-market", "time-not-supplied"))):
        if not d:
            continue
        try:
            r = requests.get(NASDAQ.format(d=d), headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"}, timeout=20)
            for x in ((r.json().get("data") or {}).get("rows") or []):
                if x.get("time") in keep and x.get("symbol"):
                    out.add(x["symbol"].upper())
        except Exception:
            return None
    return out


def build(PM, D, cat=None, exposure=None, prev=None, reported=None, beta=None):
    """PM = docs/premarket.json, D = docs/data.json, cat = docs/agent/catalysts.json, exposure = data/exposure.json,
    prev = the board already written today (keeps the `seen` list), reported = tickers with an earnings report since the last
    close (reporters()). Returns the board dict."""
    T = (D or {}).get("themes") or {}
    R = (PM or {}).get("rows") or {}
    date = (PM or {}).get("date")
    stocks = {s["t"]: s for s in T.get("stocks", []) if s.get("is_stock")}
    for s in T.get("ep_extra") or []:        # liquid stocks outside the themed universe (extra(), nightly)
        stocks.setdefault(s["t"], s)
    subs = {g["theme"]: g for g in T.get("subthemes", [])}
    nsub = len(subs) or 1
    last = T.get("date")                                     # last official session (the report "yesterday after the close")
    C = (cat or {}).get("stocks", {}) if (cat or {}).get("for_date") == last else {}
    gap = lambda t: (R[t][0] / R[t][1] - 1) if t in R and R[t][0] and R[t][1] else None
    grp = {}
    for g, row in subs.items():
        cs = [gap(t) for t in row.get("members", []) if t in stocks and gap(t) is not None]
        if len(cs) >= 3:
            grp[g] = sum(cs) / len(cs)
    B = baskets(R, exposure, beta)
    in_basket, beta_of = {}, {}
    for b in B:
        if b["fires"]:
            for r in b["names"]:
                in_basket.setdefault(r["t"], []).append((b, f"{r['tie']} tie: {r['how']}"))
                if r.get("beta") is not None:
                    beta_of[(b["name"], r["t"])] = r["beta"]
    def lag(t, g, direction):
        """A high-beta driver name that hasn't priced the driver's move yet: (basket, beta, expected gap) or None."""
        for b, _ in in_basket.get(t, []):
            bt = beta_of.get((b["name"], t))
            if b["dir"] != direction or not bt or bt < CFG["lag_beta"]:
                continue
            exp = bt * b["drive"]
            if abs(exp) >= CFG["lag_exp"] and (g * exp <= 0 or abs(g) < CFG["lag_frac"] * abs(exp)):
                return b, bt, exp
        return None

    def grp_ex(sub, t):
        """The sub-theme's average gap without the names that share a firing driver with `t` (so a bitcoin day isn't counted twice
        for a bitcoin stock: once as the driver and again as 'its group is moving'). None with fewer than 3 names left."""
        row = subs.get(sub) or {}
        drop = {r["t"] for b, _ in in_basket.get(t, []) for r in b["names"]}
        cs = [gap(x) for x in row.get("members", []) if x in stocks and gap(x) is not None and x not in drop]
        return sum(cs) / len(cs) if len(cs) >= 3 else None

    def catalysts(t, g, sub, earn, ed, c):
        """The independent reasons this stock is moving, each with its details (Adam, Dec 5: "# of catalysts ... then the details,
        like MSTR: bitcoin, 1.7x tied, and how that ranks against the other tickers tied to it")."""
        out = []
        if earn:
            out.append({"kind": "earnings", "label": "Earnings", "detail": f"reported {ed}" if ed and ed != "since the last close" else "reported since the last close"})
        for b, how in in_basket.get(t, []):
            if (b["dir"] == "up") != (g > 0) and not lag(t, g, b["dir"]):
                continue
            ranked = b["names"]                       # most dependent first: tie strength, then beta
            me = next((r for r in ranked if r["t"] == t), None)
            rk = ranked.index(me) + 1 if me else None
            out.append({"kind": "driver", "label": b["name"], "detail": me["how"] if me else how, "tie": me["tie"] if me else None,
                        "beta": me.get("beta") if me else None, "rank": rk, "of": len(ranked), "driver_gap": b["gap"],
                        "proxy": b.get("proxy"), "proxy_gap": b.get("proxy_gap"),
                        "peers": [{"t": r["t"], "tie": r["tie"], "beta": r["beta"], "gap": r["gap"]} for r in ranked[:8]]})
        gs = grp_ex(sub, t)
        if gs is not None and abs(gs) >= CFG["grp_gap"] and gs * g > 0:
            row = subs.get(sub) or {}
            mem = [(x, gap(x)) for x in row.get("members", []) if x in stocks and gap(x) is not None]
            mem.sort(key=lambda z: -z[1] if g > 0 else z[1])
            out.append({"kind": "group", "label": f"{sub} moving together", "detail": f"group gapping {gs:+.1%}" + (f", #{row.get('s_rank')} on Strength" if row.get("s_rank") else ""),
                        "peers": [{"t": x, "gap": round(v, 4)} for x, v in mem[:8]]})
        if not earn and c.get("quality") in ("strong", "real") and c.get("direction") == ("positive" if g > 0 else "negative"):
            out.append({"kind": "news", "label": "News", "detail": (c.get("why") or "")[:200]})
        s_ = stocks.get(t) or {}
        dv_ = (s_.get("v50") or 0) * (s_.get("price") or 0)
        a_ = (s_.get("adr") or 0) / 100
        if not any(x["kind"] in ("earnings", "news") for x in out) and dv_ >= CFG["head_dv"] and a_ and abs(g) / a_ >= CFG["head_adr"]:
            out.append({"kind": "headline", "label": "Headline (find the news)",
                        "detail": f"a ${dv_ / 1e9:.0f}B/day stock {abs(g) / a_:.1f} ADRs out of its normal range before the open: there is news"})
        return out
    longs, shorts = [], []
    for t, s in stocks.items():
        g = gap(t)
        if g is None or (R[t][4] or 0) < CFG["bars"] or R[t][0] < CFG["min_px"]:
            continue
        adr = (s.get("adr") or 0) / 100
        ga = g / adr if adr else None
        dv = (s.get("v50") or 0) * (s.get("price") or 0)
        rs, off, sub = s.get("rsr"), s.get("off_hi"), s.get("sub")
        c = C.get(t) or {}
        ed = c.get("earnings_date")
        earn = bool(ed and last and date and last <= ed <= date) or t in (reported or ())
        ed = ed if (ed and last and date and last <= ed <= date) else ("since the last close" if earn else None)
        why, warn, sc = [], [], 0
        row = subs.get(sub) or {}
        rk = row.get("s_rank")
        flags = [f for f in (c.get("red_flags") or []) if any(k in f.lower() for k in ("offering", "dilution", "takeover", "acquired", "merger", "deal"))]
        lag_up, lag_dn = lag(t, g, "up"), lag(t, g, "down")
        if (lag_up or (g > 0 and (g >= CFG["ep_gap"] or (g >= CFG["long_gap"] and (earn or ga is None or ga >= CFG["long_adr"]))))) and dv >= CFG["long_dv"] and not lag_dn:
            if lag_up:
                b_, bt_, ex_ = lag_up
                sc += 1; why.append(f"lagging the {b_['name']} move: {bt_:.1f}x beta → ~{ex_:+.1%} expected, only {g:+.1%} so far")
            elif g >= CFG["ep_gap"]:
                sc += 2; why.append(f"EP-size gap {g:+.0%}")
            else:
                why.append(f"gap {g:+.1%}")
            if ga and ga >= CFG["big_adr"]:
                sc += 1 + (ga >= CFG["huge_adr"]); why.append(f"{ga:.1f} ADRs" + (" (an extreme move: news or a deal)" if ga >= CFG["huge_adr"] else ""))
            if dv >= CFG["head_dv"] and ga and ga >= CFG["head_adr"]:
                sc += 2; why.append(f"headline mover: a ${dv / 1e9:.0f}B/day name {ga:.1f} ADRs out of range always has news")
            if earn:
                sc += 2; why.append(f"earnings {ed}")
            if c.get("direction") == "positive" and c.get("quality") == "strong":
                sc += 1; why.append("catalyst agent: strong news")
            if rs is not None and rs >= 90:
                sc += 2; why.append(f"RS {rs:.0f}")
            elif rs is not None and rs >= 80:
                sc += 1; why.append(f"RS {rs:.0f}")
            if rk and rk <= 10:
                sc += 1; why.append(f"#{rk} group ({sub})")
            if off is not None and off >= -0.15:
                sc += 1; why.append("near its high")
            same = [b["name"] for b, _ in in_basket.get(t, []) if b["dir"] == "up"]
            hb = [b["name"] for b, _ in in_basket.get(t, []) if b["dir"] == "up" and (beta_of.get((b["name"], t)) or 0) >= CFG["hi_beta"]]
            if hb:
                sc += 1; why.append(f"high-beta {', '.join(hb)} name ({max(beta_of[(n_, t)] for n_ in hb):.1f}x)")
            ge = grp_ex(sub, t)
            if (ge is not None and ge >= CFG["grp_gap"]) or same:
                sc += 1; why.append("second catalyst: " + (f"{', '.join(same)} basket gapping up" if same else f"{sub} gapping {ge:+.1%}"))
            if adr > 0.10:
                sc -= 2; warn.append(f"ADR {adr:.0%}: spiky")
            if off is not None and off <= -0.30:
                sc -= 1; warn.append(f"{off:.0%} off its high")
            if flags:
                sc -= 2; warn.append("; ".join(flags)[:120])
            longs.append(_row(t, s, g, ga, dv, sc, why, warn, c, ed if earn else None, catalysts(t, g, sub, earn, ed, c)))
            continue
        tied = in_basket.get(t, [])
        tied_dn = [(b, how) for b, how in tied if b["dir"] == "down"]
        need = CFG["basket_adr"] if tied_dn else CFG["short_adr"]
        if (lag_dn or (g < 0 and -g >= CFG["short_gap"] and (ga is None or -ga >= need))) and dv >= CFG["short_dv"]:
            if lag_dn and not (g < 0 and -g >= CFG["short_gap"] and (ga is None or -ga >= need)):
                b_, bt_, ex_ = lag_dn
                why.append(f"lagging the {b_['name']} drop: {bt_:.1f}x beta → ~{ex_:+.1%} expected, only {g:+.1%} so far (catch-down risk)")
            elif g <= -CFG["ep_gap"] or (ga is not None and ga <= -2):
                sc += 2; why.append(f"big gap {g:+.1%}" + (f" ({ga:+.1f} ADR)" if ga else ""))
            elif g <= -0.04:
                sc += 1; why.append(f"gap {g:+.1%}")
            else:
                why.append(f"gap {g:+.1%}")
            if dv >= CFG["head_dv"] and ga is not None and -ga >= CFG["head_adr"]:
                sc += 2; why.append(f"headline mover: a ${dv / 1e9:.0f}B/day name {-ga:.1f} ADRs out of range always has news")
            if tied_dn:
                tp = max(CFG["tie_pts"].get(next((r["tie"] for r in b["names"] if r["t"] == t), "major"), 2) for b, _ in tied_dn)
                sc += tp; why.append("tied to " + "; ".join(f"{b['name']} ({how})" for b, how in tied_dn)[:160])
                bmax = max((beta_of.get((b["name"], t)) or 0) for b, _ in tied_dn)
                if bmax >= CFG["hi_beta"]:
                    sc += 1; why.append(f"high beta: moves {bmax:.1f}x the driver")
            if earn or (c.get("direction") == "negative" and c.get("quality") == "strong"):
                sc += 2; why.append(f"earnings {ed}" if earn else "catalyst agent: strong bad news")
            if rs is not None and rs <= 20:
                sc += 2; why.append(f"RS {rs:.0f}")
            elif rs is not None and rs <= 40:
                sc += 1; why.append(f"RS {rs:.0f}")
            if (s.get("e50") or 0) < 0 or (off is not None and off <= -0.25):
                sc += 1; why.append("downtrend" + (f", {off:.0%} off high" if off is not None and off <= -0.25 else ", under the 50 EMA"))
            ge = grp_ex(sub, t)
            if (ge is not None and ge <= -CFG["grp_gap"]) or (rk and rk > nsub - 20):
                sc += 1; why.append(f"{sub} " + (f"gapping {ge:+.1%}" if ge is not None and ge <= -CFG["grp_gap"] else f"weak (#{rk})"))
            if dv >= 500e6:
                sc += 1; why.append(f"${dv / 1e9:.1f}B/day")
            shorts.append(_row(t, s, g, ga, dv, sc, why, warn, c, ed if earn else None, catalysts(t, g, sub, earn, ed, c)))
    longs.sort(key=lambda r: (-r["score"], -r["ncat"], -r["gap"]))      # score (catalysts weigh in it), then # of catalysts
    shorts.sort(key=lambda r: (-r["score"], -r["ncat"], r["gap"]))
    longs, shorts = longs[:CFG["n"]], shorts[:CFG["n"]]
    seen = sorted(set((prev or {}).get("seen", []) if (prev or {}).get("date") == date else []) | {r["t"] for r in longs + shorts})
    top = sorted([r for r in longs + shorts if r["ncat"] >= 1 and r["score"] >= 5], key=lambda r: (-r["score"], -r["ncat"], -abs(r["gap"])))[:5]
    # names whose WHY must be found this morning (Dec 7 2026: TSLA -9% on the SpaceX talks ending was on the board with no news)
    need = [r["t"] for r in longs + shorts if not any(c["kind"] in ("earnings", "news") for c in r["cats"])
            and (abs(r["gap"]) >= CFG["ep_gap"] or any(c["kind"] == "headline" for c in r["cats"]) or r["score"] >= 5)]
    return {"date": date, "asof": (PM or {}).get("asof"), "data_date": last, "longs": longs, "shorts": shorts, "top": [r["t"] for r in top], "need_why": need[:10],
            "drivers": [b for b in B if b["fires"]][:6], "seen": seen, "reported": sorted(reported) if reported is not None else None,
            "note": "Kristjan's EP checklist as points, not a tested edge. Long: buy the opening-range high after 5-30 min, stop the "
                    "day's low, skip if half the gap fills. Short: short a failed bounce under the opening-range low or VWAP, stop the "
                    "day's high. Always check the news first."}


def _row(t, s, g, ga, dv, sc, why, warn, c, earn, cats=None):
    return {"t": t, "side": "long" if g > 0 else "short", "cats": cats or [], "ncat": len(cats or []), "extra": bool(s.get("extra")), "name": s.get("name"), "sub": s.get("sub"), "gap": round(g, 4), "gap_adr": round(ga, 2) if ga is not None else None,
            "rs": s.get("rsr"), "off_hi": s.get("off_hi"), "adr": s.get("adr"), "dv": round(dv / 1e6), "score": sc, "why": why,
            "warn": warn, "earn": earn, "news": (c.get("why") or "")[:200] or None}


def write():
    PM = _load(config.DOCS_DIR / "premarket.json")
    D = _load(config.DOCS_DIR / "data.json")
    if not PM or not D:
        return None
    prev = _load(OUT)
    rep = reporters((D.get("themes") or {}).get("date"), PM.get("date"), prev)
    X = _load(config.ROOT / "data" / "exposure.json")
    board = build(PM, D, _load(config.DOCS_DIR / "agent" / "catalysts.json"), X, prev, rep, betas(X))
    OUT.write_text(json.dumps(board, indent=1))
    return board


def lines(board, today):
    """Fact-sheet block for the morning story writer."""
    if not board or board.get("date") != today:
        return []
    L = [f"\n## EP BOARD ({board.get('asof', '')[11:16]} ET): best episodic-pivot longs AND shorts, ranked by code",
         "RULE: In play today must lead with the top-scoring long EP and the top-scoring short (if any score 5+). Find each one's "
         "catalyst. For every firing DRIVER (a private company or theme moving a basket of stocks), name the driver and the most "
         "exposed names on the board. A short only counts with a real negative catalyst or a firing driver."]
    if board.get("need_why"):
        L.append("- FIND THE NEWS for each (no earnings or news catalyst on file yet; a big gap always has a reason): " + ", ".join(board["need_why"]))
    for b in board.get("drivers") or []:
        L.append(f"- DRIVER {b['name']} gapping {b['gap']:+.1%} ({b['same']:.0%} of {b['n']} same way"
                 + (f"; {b['proxy']} {b['proxy_gap']:+.1%}" if b.get("proxy_gap") is not None else "") + "), most sensitive first: "
                 + ", ".join(f"{r['t']} {r['gap']:+.1%}" + (f" ({r['beta']:.1f}x)" if r.get("beta") else "") for r in b["names"][:6]))
    for side, rows in (("LONG", board.get("longs") or []), ("SHORT", board.get("shorts") or [])):
        for r in rows[:6]:
            cat_txt = "; ".join(c["label"] + (f" ({c['tie']} tie, #{c['rank']} of {c['of']} most dependent" + (f", {c['beta']:.1f}x beta" if c.get("beta") else "") + ")" if c.get("rank") else "") for c in r.get("cats") or [])
            L.append(f"- {side} {r['t']} {r['gap']:+.1%} · {r.get('ncat', 0)} catalyst(s){': ' + cat_txt if cat_txt else ''} · score {r['score']} · " + "; ".join(r["why"])
                     + (f" · WARN {'; '.join(r['warn'])}" if r["warn"] else "") + (f" · agent: {r['news']}" if r.get("news") else ""))
        if not rows:
            L.append(f"- {side}: none qualify")
    return L


if __name__ == "__main__":
    b = write()
    if b:
        print(f"EP board {b['asof']}: {len(b['longs'])} longs, {len(b['shorts'])} shorts, drivers {[d['name'] for d in b['drivers']]}")
        for r in b["longs"][:3] + b["shorts"][:3]:
            print(r["t"], r["gap"], r["score"], r["why"])
