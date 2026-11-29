"""Lid breakouts + earnings catalyst (Nov 28, 2026; Adam: "run the earnings catalyst"). No historical earnings calendar in the repo, so the
catalyst is the earnings-reaction proxy from breadth/earnings.py: a gap of max(3%, 1 ADR) on 2.5x the 50-day volume, $5+, closing up
0.5+ ADR vs the prior close (a 'beat' reaction). Joined onto tools/lid_study/trades.csv (run.py first): catalyst within the 4 / 8 weeks
before the breakout week's close, or none. Down reactions (gap down, close down) in the same window are reported too."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, ".")
from breadth import store
T = pd.read_csv("tools/lid_study/trades.csv", parse_dates=["date"])
lv = json.load(open("data/levels.json"))
b = store.apply_splits(store.load_bars(), store.load_splits()); b["date"] = pd.to_datetime(b["date"])
b = b[b.ticker.isin(T.t.unique())].drop_duplicates(["date", "ticker"]).sort_values(["ticker", "date"])
ev = []
for tk, g in b.groupby("ticker"):
    g = g.set_index("date")
    pc = g.c.shift(1); adr = (g.h / g.l - 1).rolling(20).mean().shift(1); v50 = g.v.rolling(50).mean().shift(1)
    gap = g.o / pc - 1; chg = g.c / pc - 1
    big = (gap.abs() >= np.maximum(0.03, adr)) & (g.v >= 2.5 * v50) & (g.c >= 5)
    up = big & (gap > 0) & (chg >= 0.5 * adr); dn = big & (gap < 0) & (chg <= -0.5 * adr)
    for d in g.index[up]: ev.append((tk, d, "up", float(chg[d])))
    for d in g.index[dn]: ev.append((tk, d, "down", float(chg[d])))
E = pd.DataFrame(ev, columns=["t", "d", "dir", "chg"])
def cat(row, days, dirn):
    e = E[(E.t == row.t) & (E.dir == dirn) & (E.d <= row.date) & (E.d > row.date - pd.Timedelta(days=days))]
    return len(e) > 0
for days in (28, 56):
    T[f"up{days//7}"] = T.apply(lambda r: cat(r, days, "up"), axis=1)
T["down8"] = T.apply(lambda r: cat(r, 56, "down"), axis=1)
T["dead"] = T.t.map(lambda t: (lv.get(t) or {}).get("ath")) >= 1.5 * T.entry
def S(x):
    if not len(x): return "n 0"
    g = x.groupby("date").ret.mean()
    tt = round(g.mean() / (g.std() / np.sqrt(len(g))), 1) if len(g) > 2 else None
    return f"n {len(x):4d} | win {round((x.ret > 0).mean() * 100):3d}% | avg {x.ret.mean() * 100:+5.1f}% | med {x.ret.median() * 100:+5.1f}% | +20% {round((x.mfe >= .2).mean() * 100):3d}% | +50% {round((x.mfe >= .5).mean() * 100):3d}% | t(wk) {tt}"
print("events:", E.dir.value_counts().to_dict())
for need in (3, 2):
    D = T[T.need == need]; mid = D.date.sort_values().iloc[len(D) // 2]
    print(f"\n=== lid {need}+ touches ===")
    print("all                       ", S(D))
    for k in ("up4", "up8"):
        print(f"beat reaction <= {k[2:]} wks      ", S(D[D[k]]), "\n   no beat                  ", S(D[~D[k]]))
    print("down reaction <= 8 wks    ", S(D[D.down8]))
    C = D[D.up8]
    print("beat <= 8 wks, halves     ", S(C[C.date < mid]), "\n                           ", S(C[C.date >= mid]))
    print("beat <= 8 wks + former ldr", S(C[C.dead == True]))
    print("beat <= 8 wks, not former ", S(C[C.dead == False]))
    for st, x in C.groupby("state"): print(f"   beat, state {st:8s}     ", S(x))
    print("   beat, entry lid+last try ", S(C[C.kind == "lid+last try"]))
T.to_csv("tools/lid_study/trades_cat.csv", index=False)
