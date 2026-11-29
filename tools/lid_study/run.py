"""Lid breakout study (Nov 28, 2026; Adam: "test setups like Magnite and Unity ... stops at the lid ... two or more tries to break before
but failed ... entry after a couple tries, a break above the lid or above the last try").
Walk forward week by week, no look-ahead. At week i the lid = highest level where N+ weekly swing highs of the candle BODIES (swing =
highest body top within 3 weeks either side, so only peaks confirmed by week i-1) sit within 5% (basewatch rule). Tries = those touches.
Entry A 'lid': first weekly close above the lid (prior week closed at/under it). Entry B 'last try': weekly close above the highest close
of the most recent failed attempt (a weekly close above the lid that later closed back inside), when that is above the lid.
Exit: weekly close back under the lid (Adam's rule) at that close; hard stop 8% under the lid on the weekly low (filled at stop or the open
if it gaps under); else trail: weekly close under the 10-week SMA once 2+ weeks in; time cap 26 weeks. R = entry - lid (floor 0.5 daily ADR).
Universe: $10+, $20M+/day (20-day), base depth (lid / base low) >= 1.3, first touch 20+ weeks before entry. Also reports a 2-touch lid
(1 prior try) as the comparison, by market state at entry and by half."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, ".")
from breadth import store, metrics

b = store.apply_splits(store.load_bars(), store.load_splits()); b["date"] = pd.to_datetime(b["date"]); b = b.drop_duplicates(["date", "ticker"])
h = store.load_breadth(); h = h.set_index(pd.to_datetime(h["date"])) if "date" in h.columns else h; h.index = pd.to_datetime(h.index)
tw = pd.Series(metrics.thrust_window(h, h.index), index=h.index)
state = pd.Series(np.where(tw, "thrust", np.where((h.ratio5 >= 1.5) & (h.ratio10 >= 1.5), "strong", np.where(h.ratio10 < 1, "weak", "mixed"))), index=h.index)
SW, BAND = 3, 0.05
# RS proxy per day (dashboard formula: 63/126/189/252-day returns 40/20/20/20, percentile vs liquid $10+/$20M stocks)
C = b.pivot(index="date", columns="ticker", values="c").sort_index(); Vv = b.pivot(index="date", columns="ticker", values="v").reindex(C.index)
liqM = (C >= 10) & ((C * Vv).rolling(20).mean() >= 20e6)
comp = 0.4 * (C / C.shift(63) - 1) + 0.2 * (C / C.shift(126) - 1) + 0.2 * (C / C.shift(189) - 1) + 0.2 * (C / C.shift(252) - 1)
comp = comp.where(comp.notna(), 0.4 * (C / C.shift(63) - 1) + 0.6 * (C / C.shift(126) - 1))   # early dates: shorter blend
RS = (comp.where(liqM).rank(axis=1, pct=True) * 99).round()
S150 = C.rolling(150).mean(); RISING = S150 > S150.shift(20)

def lid_at(bt, upto, need):
    pk = [k for k in range(SW, upto - SW) if bt[k] >= bt[k - SW:k + SW + 1].max()]   # confirmed swing highs (3 weeks after them seen)
    for L in sorted({bt[k] for k in pk}, reverse=True):
        t = [k for k in pk if L * (1 - BAND) <= bt[k] <= L]
        if len(t) >= need:
            return float(L), t
    return None, []

trades = []
for tk, g in b.groupby("ticker"):
    if len(g) < 300: continue
    g = g.sort_values("date").set_index("date")
    if g.c.iloc[-1] < 3: continue
    dv = (g.c * g.v).rolling(20).mean(); adr = (g.h / g.l - 1).rolling(20).mean()
    w = g.resample("W-FRI").agg({"o": "first", "h": "max", "l": "min", "c": "last"}).dropna()
    if len(w) < 45: continue
    w["dv"] = dv.resample("W-FRI").last().reindex(w.index); w["adr"] = adr.resample("W-FRI").last().reindex(w.index)
    w["sma10"] = w.c.rolling(10).mean()
    bt = w[["o", "c"]].max(axis=1).to_numpy(float); c = w.c.to_numpy(float); lo = w.l.to_numpy(float); op = w.o.to_numpy(float)
    busy = -1
    for need in (2, 3):
        busy = -1
        for i in range(40, len(w)):
            if i <= busy or c[i] < 10 or not (w.dv.iloc[i] >= 20e6): continue
            L, touch = lid_at(bt, i, need)
            if L is None or i - touch[0] < 20: continue
            base_low = c[touch[0]:i].min()
            if L / base_low < 1.3: continue
            # failed attempts since the first touch: runs of weekly closes above L that ended back inside
            runs, k = [], touch[0]
            while k < i:
                if c[k] > L:
                    j = k
                    while j + 1 < i and c[j + 1] > L: j += 1
                    if j + 1 < i or c[i - 1] <= L: runs.append((k, j))
                    k = j + 1
                else: k += 1
            fails = [r for r in runs if r[1] < i - 1 or c[i - 1] <= L]
            tries = len(touch) + len([r for r in fails if not any(r[0] - SW <= t <= r[1] + SW for t in touch)])
            kind = None
            if c[i] > L and c[i - 1] <= L:
                kind = "lid"
                if fails:
                    last_hi = c[fails[-1][0]:fails[-1][1] + 1].max()
                    if c[i] > last_hi: kind = "lid+last try"
            if not kind: continue
            if c[i] > L * 1.25 or c[i] / c[i - 1] > 1.6: continue      # a 25%+ jump over the lid is a gap / EP trade (or a bad split), not this setup
            entry = c[i]; a = w.adr.iloc[i] * entry if w.adr.iloc[i] == w.adr.iloc[i] else 0.05 * entry
            risk = max(entry - L, 0.5 * a); hard = L * 0.92
            x = None; why = None; peak = entry
            for q in range(i + 1, min(i + 27, len(w))):
                if op[q] <= hard: x, why = op[q], "hard stop gap"; break
                if lo[q] <= hard: x, why = hard, "hard stop"; break
                peak = max(peak, w.h.iloc[q])
                if c[q] <= L: x, why = c[q], "back in box"; break
                if q - i >= 2 and c[q] < w.sma10.iloc[q]: x, why = c[q], "10-wk trail"; break
            if x is None:
                q = min(i + 26, len(w) - 1); x = c[q]; why = "open" if q == len(w) - 1 else "26 wk"
            d = w.index[i]
            st = state.asof(d) if d >= state.index[0] else None
            rs_i = RS[tk].asof(d) if tk in RS.columns else np.nan
            rising = bool(RISING[tk].asof(d)) if tk in RISING.columns else False
            # alt exit: ignore weekly-close-back-in-box; only hard stop + 10-week trail
            x2 = None
            for q2 in range(i + 1, min(i + 27, len(w))):
                if op[q2] <= hard: x2 = op[q2]; break
                if lo[q2] <= hard: x2 = hard; break
                if q2 - i >= 2 and c[q2] < w.sma10.iloc[q2]: x2 = c[q2]; break
            if x2 is None: x2 = c[min(i + 26, len(w) - 1)]
            seg = c[touch[0]:i]
            span, depth, spike = i - touch[0], L / seg.min(), seg.max() / L
            adr_d = w.adr.iloc[i] if w.adr.iloc[i] == w.adr.iloc[i] else np.nan
            clean = span >= 52 and depth >= 1.35 and spike <= 1.2 and 0.03 <= adr_d <= 0.10
            trades.append({"need": need, "span": span, "depth": round(depth, 2), "spike": round(spike, 2), "adr_d": adr_d, "clean": clean, "rs": rs_i, "rising150": rising, "R_alt": (x2 - entry) / (entry - hard), "ret_alt": x2 / entry - 1, "t": tk, "date": d.date(), "kind": kind, "tries": tries, "lid": round(L, 2), "entry": round(entry, 2),
                           "over_lid_adr": round((entry - L) / a, 2) if a else None, "R": (x - entry) / risk, "ret": x / entry - 1,
                           "mfe": peak / entry - 1, "weeks": q - i, "exit": why, "state": st})
            busy = q
T = pd.DataFrame(trades)
T.to_csv("tools/lid_study/trades.csv", index=False)
def S(x):
    if not len(x): return {}
    return {"n": len(x), "avg_R": round(x.R.mean(), 2), "med_R": round(x.R.median(), 2), "win%": round((x.R > 0).mean() * 100),
            "avg_ret%": round(x.ret.mean() * 100, 1), "med_ret%": round(x.ret.median() * 100, 1), "hit+20%": round((x.mfe >= .2).mean() * 100), "hit+50%": round((x.mfe >= .5).mean() * 100),
            "wks": round(x.weeks.mean(), 1), "t": round(x.R.mean() / (x.R.std() / np.sqrt(len(x))), 1) if len(x) > 2 else None}
done = T.copy()   # open trades marked to the last close: dropping them would keep fast losers and drop running winners
print("data", b.date.min().date(), "->", b.date.max().date(), "| trades", len(done), "of which still open (marked to market)", (T.exit == "open").sum())
for need in (2, 3):
    D = done[done.need == need]
    print(f"\n=== lid = {need}+ touches ===  all:", S(D))
    if need == 3:
        for k, x in D.groupby(D.tries.clip(upper=5)): print("  tries", k if k < 5 else "5+", S(x))
    for k, x in D.groupby("kind"): print("  entry", k, S(x))
    for k, x in D.groupby("state"): print("  state", k, S(x))
    mid = D.date.sort_values().iloc[len(D) // 2] if len(D) else None
    if mid is not None: print("  halves", S(D[D.date < mid]), "|", S(D[D.date >= mid]))
    print("  exits", D.exit.value_counts().to_dict())
    print("  close to lid (<=1 ADR over)", S(D[D.over_lid_adr <= 1]), "| >1 ADR", S(D[D.over_lid_adr > 1]))
    Q = D[(D.rs >= 85) & D.rising150]
    print("  QUALITY (RS 85+ & rising 150-day):", S(Q))
    if len(Q) > 10:
        for k, x in Q.groupby("state"): print("     state", k, S(x))
        for k, x in Q.groupby("kind"): print("     entry", k, S(x))
        midq = Q.date.sort_values().iloc[len(Q) // 2]; print("     halves", S(Q[Q.date < midq]), "|", S(Q[Q.date >= midq]))
        print("     alt exit (hard stop -8% + 10-wk trail only): avg_ret%", round(Q.ret_alt.mean() * 100, 1), "win%", round((Q.ret_alt > 0).mean() * 100), "avg R vs hard stop", round(Q.R_alt.mean(), 2))
    print("  alt exit all: avg_ret%", round(D.ret_alt.mean() * 100, 1), "win%", round((D.ret_alt > 0).mean() * 100))
