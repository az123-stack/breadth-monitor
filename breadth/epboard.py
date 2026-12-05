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
           short_dv=50e6, ep_gap=0.08, big_adr=3.0, grp_gap=0.01, basket_gap=0.02, basket_same=0.7, n=8)


def _load(path, default=None):
    try:
        return json.loads(path.read_text())
    except Exception:
        return default


def baskets(R, exposure):
    """Driver baskets from data/exposure.json, with today's average gap. Returns [{name, gap, same, n, fires, dir, names}]."""
    out = []
    for b in (exposure or {}).get("baskets", []):
        names = b.get("names") or {}
        g = {t: R[t][0] / R[t][1] - 1 for t in names if t in R and R[t][0] and R[t][1]}
        if len(g) < 3:
            continue
        avg = sum(g.values()) / len(g)
        same = sum((v > 0) == (avg > 0) for v in g.values()) / len(g)
        fires = abs(avg) >= CFG["basket_gap"] and same >= CFG["basket_same"]
        out.append({"name": b["name"], "why": b.get("why", ""), "gap": round(avg, 4), "same": round(same, 2), "n": len(g),
                    "fires": fires, "dir": "up" if avg > 0 else "down",
                    "names": sorted(({"t": t, "gap": round(v, 4), "how": names[t]} for t, v in g.items()), key=lambda r: r["gap"])})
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


def build(PM, D, cat=None, exposure=None, prev=None, reported=None):
    """PM = docs/premarket.json, D = docs/data.json, cat = docs/agent/catalysts.json, exposure = data/exposure.json,
    prev = the board already written today (keeps the `seen` list), reported = tickers with an earnings report since the last
    close (reporters()). Returns the board dict."""
    T = (D or {}).get("themes") or {}
    R = (PM or {}).get("rows") or {}
    date = (PM or {}).get("date")
    stocks = {s["t"]: s for s in T.get("stocks", []) if s.get("is_stock")}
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
    B = baskets(R, exposure)
    in_basket = {}
    for b in B:
        if b["fires"]:
            for r in b["names"]:
                in_basket.setdefault(r["t"], []).append((b, r["how"]))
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
        if g > 0 and (g >= CFG["ep_gap"] or (g >= CFG["long_gap"] and (earn or ga is None or ga >= CFG["long_adr"]))) and dv >= CFG["long_dv"]:
            if g >= CFG["ep_gap"]:
                sc += 2; why.append(f"EP-size gap {g:+.0%}")
            else:
                why.append(f"gap {g:+.1%}")
            if ga and ga >= CFG["big_adr"]:
                sc += 1; why.append(f"{ga:.1f} ADRs")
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
            if (sub in grp and grp[sub] >= CFG["grp_gap"]) or same:
                sc += 1; why.append("second catalyst: " + (f"{', '.join(same)} basket gapping up" if same else f"{sub} gapping {grp[sub]:+.1%}"))
            if adr > 0.10:
                sc -= 2; warn.append(f"ADR {adr:.0%}: spiky")
            if off is not None and off <= -0.30:
                sc -= 1; warn.append(f"{off:.0%} off its high")
            if flags:
                sc -= 2; warn.append("; ".join(flags)[:120])
            longs.append(_row(t, s, g, ga, dv, sc, why, warn, c, ed if earn else None))
            continue
        tied = in_basket.get(t, [])
        tied_dn = [(b, how) for b, how in tied if b["dir"] == "down"]
        need = CFG["basket_adr"] if tied_dn else CFG["short_adr"]
        if g < 0 and -g >= CFG["short_gap"] and (ga is None or -ga >= need) and dv >= CFG["short_dv"]:
            if g <= -CFG["ep_gap"] or (ga is not None and ga <= -2):
                sc += 2; why.append(f"big gap {g:+.1%}" + (f" ({ga:+.1f} ADR)" if ga else ""))
            elif g <= -0.04:
                sc += 1; why.append(f"gap {g:+.1%}")
            else:
                why.append(f"gap {g:+.1%}")
            if tied_dn:
                sc += 2; why.append("tied to " + "; ".join(f"{b['name']} ({how})" for b, how in tied_dn)[:160])
            if earn or (c.get("direction") == "negative" and c.get("quality") == "strong"):
                sc += 2; why.append(f"earnings {ed}" if earn else "catalyst agent: strong bad news")
            if rs is not None and rs <= 20:
                sc += 2; why.append(f"RS {rs:.0f}")
            elif rs is not None and rs <= 40:
                sc += 1; why.append(f"RS {rs:.0f}")
            if (s.get("e50") or 0) < 0 or (off is not None and off <= -0.25):
                sc += 1; why.append("downtrend" + (f", {off:.0%} off high" if off is not None and off <= -0.25 else ", under the 50 EMA"))
            if (sub in grp and grp[sub] <= -CFG["grp_gap"]) or (rk and rk > nsub - 20):
                sc += 1; why.append(f"{sub} " + (f"gapping {grp[sub]:+.1%}" if sub in grp and grp[sub] <= -CFG["grp_gap"] else f"weak (#{rk})"))
            if dv >= 500e6:
                sc += 1; why.append(f"${dv / 1e9:.1f}B/day")
            shorts.append(_row(t, s, g, ga, dv, sc, why, warn, c, ed if earn else None))
    longs.sort(key=lambda r: (-r["score"], -r["gap"]))
    shorts.sort(key=lambda r: (-r["score"], r["gap"]))
    longs, shorts = longs[:CFG["n"]], shorts[:CFG["n"]]
    seen = sorted(set((prev or {}).get("seen", []) if (prev or {}).get("date") == date else []) | {r["t"] for r in longs + shorts})
    return {"date": date, "asof": (PM or {}).get("asof"), "data_date": last, "longs": longs, "shorts": shorts,
            "drivers": [b for b in B if b["fires"]][:6], "seen": seen, "reported": sorted(reported) if reported is not None else None,
            "note": "Kristjan's EP checklist as points, not a tested edge. Long: buy the opening-range high after 5-30 min, stop the "
                    "day's low, skip if half the gap fills. Short: short a failed bounce under the opening-range low or VWAP, stop the "
                    "day's high. Always check the news first."}


def _row(t, s, g, ga, dv, sc, why, warn, c, earn):
    return {"t": t, "name": s.get("name"), "sub": s.get("sub"), "gap": round(g, 4), "gap_adr": round(ga, 2) if ga is not None else None,
            "rs": s.get("rsr"), "off_hi": s.get("off_hi"), "adr": s.get("adr"), "dv": round(dv / 1e6), "score": sc, "why": why,
            "warn": warn, "earn": earn, "news": (c.get("why") or "")[:200] or None}


def write():
    PM = _load(config.DOCS_DIR / "premarket.json")
    D = _load(config.DOCS_DIR / "data.json")
    if not PM or not D:
        return None
    prev = _load(OUT)
    rep = reporters((D.get("themes") or {}).get("date"), PM.get("date"), prev)
    board = build(PM, D, _load(config.DOCS_DIR / "agent" / "catalysts.json"), _load(config.ROOT / "data" / "exposure.json"),
                  prev, rep)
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
    for b in board.get("drivers") or []:
        L.append(f"- DRIVER {b['name']} gapping {b['gap']:+.1%} ({b['same']:.0%} of {b['n']} same way): "
                 + ", ".join(f"{r['t']} {r['gap']:+.1%}" for r in (b["names"] if b["dir"] == "down" else b["names"][::-1])[:6]))
    for side, rows in (("LONG", board.get("longs") or []), ("SHORT", board.get("shorts") or [])):
        for r in rows[:6]:
            L.append(f"- {side} {r['t']} {r['gap']:+.1%} · score {r['score']} · " + "; ".join(r["why"])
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
