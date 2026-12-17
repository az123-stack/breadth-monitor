"""Cuts + fair shape comparison + independent recompute for study.py (reads /tmp/ride5.pkl)."""
import sys; sys.path.insert(0, "tools/ride5_study"); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd, study as S
df = pd.read_pickle("/tmp/ride5.pkl"); P, spy = S.data(); O, H, L, C, V = (P[k] for k in "ohlcv")
e = {n: C.ewm(span=n, adjust=False, min_periods=n).mean() for n in (5, 10, 21, 50)}; adr = (H / L - 1).rolling(20).mean()
dv = (C * V).rolling(50, min_periods=30).mean(); ok = (C >= 5) & (dv >= 2e7) & (adr >= .02)
def show(name, r): print(f"{name:46s} A {r['A']:6.2f} ({r['nA']})  B {r['B']:6.2f} ({r['nB']})  diff {r['diff']:6.2f} t {r['t']:5.2f} tMonth {r['t_month']:5.2f} dates {r['dates']} halves {r['h1']:.2f}/{r['h2']:.2f}")
# 1. FAIR shape: same starting rule for both (close at a 20-day closing high, 21>50), follow the LAST high until it has lost 2 ADRs
ab = (C > e[5]); run = ab.astype(int); rr = ab.to_numpy().astype(int)
for i in range(1, len(rr)): rr[i] = np.where(rr[i] > 0, rr[i - 1] + 1, 0)
g10 = (C / C.shift(10) - 1) / adr; hi = (C >= C.rolling(20).max()) & (e[21] > e[50]) & ok
fast = hi & (rr >= 8) & (g10 >= 4); slow = hi & (ab.rolling(10).sum() <= 7) & (g10 < 4) & (C > e[21]).rolling(20).min().eq(1)
c, l, a, E21 = (x.to_numpy() for x in (C, L, adr, e[21])); n = len(c); out = []
for nm, m in (("fast", fast.to_numpy()), ("slow", slow.to_numpy())):
    for j in range(c.shape[1]):
        last = -99
        for i in np.where(m[:, j])[0]:
            if i - last < 10 or i + 45 >= n: continue
            last = i; p = i; q = i + 1; d = None
            while q < min(n, i + 45):
                if c[q, j] > c[p, j]: p = q
                elif (c[p, j] / c[q, j] - 1) / a[i, j] >= 2: d = q; break
                q += 1
            w = l[i + 1:i + 11, j]; t = np.where(w <= E21[i + 1:i + 11, j])[0]
            out.append((nm, d - i if d else np.nan, d - p if d else np.nan, (c[p, j] / c[i, j] - 1) / a[i, j], (np.nanmin(w) / c[i, j] - 1) / a[i, j], np.nanmin(w) / c[i, j] - 1, t[0] + 1 if len(t) else np.nan, g10.iat[i, j], a[i, j], (c[i,j]/E21[i,j]-1)/a[i,j]))
x = pd.DataFrame(out, columns="kind start_to_drop peak_to_drop more_up low10_adr low10_pct to21 gain10 adr over21".split()); g = x.groupby("kind")
print("FAIR SHAPE"); print(pd.concat([g.size().rename("n"), g.median(), g.peak_to_drop.apply(lambda v: (v.dropna() <= 2).mean()).rename("fast drop share"), g.peak_to_drop.apply(lambda v: v.notna().mean()).rename("dropped 2ADR in 45d"), g.to21.apply(lambda v: v.notna().mean()).rename("tag21 in 10d")], axis=1).round(3).T)
# 2. outcome cuts on fast rides
f = df[df.kind == "fast"].copy(); Fa = lambda z: z.speed <= 2; Sl = lambda z: z.speed >= 6
sma = spy["c"].rolling(50).mean(); sp50 = (spy["c"] > sma)
br = pd.read_csv("data/breadth.csv"); br["date"] = pd.to_datetime(br.iloc[:, 0]); br = br.set_index("date"); r10 = br["ratio10"]
f["spyup"] = pd.to_datetime(f.drop_date).map(lambda d: sp50.get(d, np.nan) if pd.notna(d) else np.nan); f["r10"] = pd.to_datetime(f.drop_date).map(r10)
sub = pd.read_csv("data/subthemes.csv"); r60 = C / C.shift(60) - 1
gr = pd.DataFrame({k: r60[[t for t in v.ticker if t in r60]].mean(axis=1) for k, v in sub.groupby(["group", "subtheme"]) if sum(t in r60 for t in v.ticker) >= 3}).rank(axis=1, pct=True)
m = {}; [m.setdefault(t, []).append((a_, b_)) for a_, b_, t in sub[["group", "subtheme", "ticker"]].itertuples(index=False)]
def lead(r):
    if pd.isna(r.drop_date): return np.nan
    z = [gr.at[r.drop_date, k] for k in m.get(r.t, []) if k in gr.columns]; return max(z) >= .7 if z else False
f["lead"] = f.apply(lead, axis=1)
for d in (5, 10, 21):
    col = f"drop_{d}"; print("---", d, "sessions, fast rides")
    show("SPEED fast(1-2d) vs slow(6d+)", S.cmp(f, col, Fa, Sl))
    show("held over 21 EMA vs under, at the drop", S.cmp(f, col, lambda z: z.at21 == True, lambda z: z.at21 == False))
    show("  fast drop: over 21 vs under", S.cmp(f[f.speed <= 2], col, lambda z: z.at21 == True, lambda z: z.at21 == False))
    show("  slow drop: over 21 vs under", S.cmp(f[f.speed >= 6], col, lambda z: z.at21 == True, lambda z: z.at21 == False))
    show("one-day break 1.5+ADR vs none", S.cmp(f, col, lambda z: z.worst <= -1.5, lambda z: z.worst > -1))
    show("volume 1.5x+ vs <1x on way down", S.cmp(f, col, lambda z: z.vol >= 1.5, lambda z: z.vol < 1))
    for nm, mk in (("leading group", f.lead == True), ("not leading", f.lead == False), ("SPY>50d", f.spyup == True), ("SPY<50d", f.spyup == False), ("ratio10>=1.2", f.r10 >= 1.2), ("ratio10<0.9", f.r10 < .9)): show("  speed | " + nm, S.cmp(f[mk], col, Fa, Sl))
    show("fast ride vs slow trend (all drops)", S.cmp(df, col, lambda z: z.kind == "fast", lambda z: z.kind == "slow"))
d4 = f.dropna(subset=["d4_21"]); print("--- 4 sessions after first close under the 5 EMA")
for d in (5, 10, 21): show(f"shallow (<1 ADR off) vs deep (3+) {d}d", S.cmp(d4, f"d4_{d}", lambda z: z.off4 < 1, lambda z: z.off4 >= 3))
for d in (5, 10, 21): print(d, "d4 shallow/mid/deep mean excess %", [round(d4[(d4.off4 >= lo) & (d4.off4 < hi)][f"d4_{d}"].mean() * 100, 2) for lo, hi in ((-9, 1), (1, 2), (2, 3), (3, 99))])
# 3. spread of outcomes + names
for nm, z in (("fast", f[f.speed <= 2]), ("slow", f[f.speed >= 6])):
    v = z.dropna(subset=["drop_21"]); print(nm, "21d p10/p90", v.drop_21.quantile([.1, .9]).round(3).tolist(), "best", v.nlargest(4, "drop_21")[["t", "drop_21"]].values.tolist(), "worst", v.nsmallest(3, "drop_21")[["t", "drop_21"]].values.tolist(), "names", v.t.nunique(), "share dates top5", round(v.drop_date.value_counts().head(5).sum() / len(v), 2))
# 4. independent recompute straight from raw bars, plain loops over a fresh load
from breadth import store
b = store.apply_splits(store.load_bars(), store.load_splits()).sort_values(["ticker", "date"]); u = set(pd.read_csv("data/universe.csv").ticker); res = {"f": [], "s": []}
for t, z in b[b.ticker.isin(u)].groupby("ticker"):
    z = z.reset_index(drop=True)
    if len(z) < 90: continue
    e5, e21, e50 = (z.c.ewm(span=k, adjust=False).mean() for k in (5, 21, 50)); ad = (z.h / z.l - 1).rolling(20).mean(); d_ = (z.c * z.v).rolling(50, min_periods=30).mean(); i = 60; k = 0
    for i in range(60, len(z) - 2):
        if z.c[i] > e5[i]: k += 1; continue
        r, k = k, 0
        if r < 8 or not (z.c[i-1] >= 5 and d_[i-1] >= 2e7 and ad[i-1] >= .02 and z.c[i-1] > e21[i-1] > e50[i-1]): continue
        seg = z.c[i-r:i]; p = int(seg.idxmax())
        if (z.c[p] / z.c[i-r-1] - 1) / ad[i-1] < 4: continue
        A = ad[p]
        for q in range(p + 1, min(p + 60, len(z))):
            if q - p > 25: break
            if z.c[q] > z.c[p]: p = q
            elif (z.c[p] / z.c[q] - 1) / A >= 2:
                if q + 21 < len(z) and (q - p <= 2 or q - p >= 6): res["f" if q - p <= 2 else "s"].append(z.c[q + 21] / z.o[q + 1] - 1)
                break
print("independent raw 21d (not market-adjusted)", {k: (len(v), round(np.mean(v) * 100, 2), round(np.median(v) * 100, 2)) for k, v in res.items()})
FR = (C.shift(-21) / O.shift(-1) - 1); 
for nm, z in (("f", f[f.speed <= 2]), ("s", f[f.speed >= 6])):
    v = [FR.at[a_, b_] for a_, b_ in z.dropna(subset=["drop_21"])[["drop_date", "t"]].itertuples(index=False)]; print("main raw 21d", nm, len(v), round(np.nanmean(v) * 100, 2), round(np.nanmedian(v) * 100, 2))
