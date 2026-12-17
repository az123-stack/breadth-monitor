"""Riding the 5 EMA: what does the pullback look like, and does its speed matter? (Adam, Dec 17, 2026)
Ride = 8+ closes in a row over the daily 5 EMA, in an uptrend (close > 21 > 50 EMA at the last riding close). FAST ride = the run gained 4+ ADRs
(first riding close's prior close -> highest close). SLOW trend = control: 20+ closes in a row over the 21 EMA, 21 > 50, but 3+ of the last 10 closes
under the 5 EMA, at a fresh 20-day closing high. Nothing uses data after the decision close; trades start at the NEXT open.
Decision points: drop = first close 2+ ADRs under the peak close (speed = sessions since the peak: same depth, different speed);
day4 = 4 sessions after the first close under the 5 EMA; t21 = first low at/under the 21 EMA."""
import sys
import numpy as np, pandas as pd
from breadth import store
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
RUN, GAIN, DEPTH = int((sys.argv + [8])[1]) if len(sys.argv) > 1 else 8, float(sys.argv[2]) if len(sys.argv) > 2 else 4.0, float(sys.argv[3]) if len(sys.argv) > 3 else 2.0

def data():
    b = store.apply_splits(store.load_bars(), store.load_splits())
    u = pd.read_csv("data/universe.csv", dtype=str); typ = u.columns[u.columns.str.contains("type", case=False)]
    cs = set(u[u[typ[0]].eq("CS")].iloc[:, 0]) if len(typ) else set(u.iloc[:, 0])
    P = {k: b.pivot_table(index="date", columns="ticker", values=k).sort_index().astype(float) for k in "ohlcv"}
    keep = [t for t in P["c"] if t in cs]; spy = {k: P[k]["SPY"] for k in "oc"}
    return {k: v[keep] for k, v in P.items()}, spy

def build():
    P, spy = data(); O, H, L, C, V = (P[k] for k in "ohlcv")
    e = {n: C.ewm(span=n, adjust=False, min_periods=n).mean() for n in (5, 10, 21, 50)}
    adr = (H / L - 1).rolling(20).mean(); dv = (C * V).rolling(50, min_periods=30).mean(); vavg = V.rolling(50, min_periods=30).mean()
    ok = (C >= 5) & (dv >= 2e7) & (adr >= 0.02)
    o, h, l, c, v, a = (x.to_numpy() for x in (O, H, L, C, V, adr)); E = {k: x.to_numpy() for k, x in e.items()}; OK = ok.to_numpy(); VA = vavg.to_numpy()
    n, m = c.shape
    F = {}
    for k in (5, 10, 21):                                                      # next open -> close k sessions later, vs the average tradeable stock that day
        f = np.full_like(c, np.nan); f[:n - k - 0 - 1] = c[k + 1 - 1 + 0:][1:n - k][: n - k - 1] / o[1:n - k] - 1 if False else np.nan
        f = np.full_like(c, np.nan); f[: n - k] = c[k:] / np.vstack([o[1:], np.full((1, m), np.nan)])[: n - k] - 1
        f[np.abs(f) > 3] = np.nan
        F[k] = f; F[f"b{k}"] = np.nanmean(np.where(OK, f, np.nan), axis=1)
    above = c > E[5]; up = (c > E[21]) & (E[21] > E[50])
    ev = []
    for j in range(m):
        run = 0; i0 = None; over21 = 0; last_slow = -99
        for i in range(60, n):
            over21 = over21 + 1 if c[i, j] > E[21][i, j] else 0
            if above[i, j]: run += 1; continue_ride = True
            else:
                if run >= RUN and OK[i - 1, j] and up[i - 1, j] and i < n - 2:
                    s = i - run; pk = s + int(np.nanargmax(c[s:i, j])); g = (c[pk, j] / c[s - 1, j] - 1) / a[i - 1, j]
                    ev.append(("fast" if g >= GAIN else "mild", j, i, pk, s, g, run))
                run = 0
            if over21 >= 20 and OK[i, j] and E[21][i, j] > E[50][i, j] and (~above[i - 9:i + 1, j]).sum() >= 3 and c[i, j] >= np.nanmax(c[i - 19:i + 1, j]) and i - last_slow >= 10 and i < n - 2:
                last_slow = i; ev.append(("slow", j, None, i, i - 20, (c[i, j] / c[i - 20, j] - 1) / a[i, j], 0))
    rows = []
    for kind, j, i, pk, s, g, run in ev:
        A = a[pk, j]; top = c[pk, j]; r = dict(kind=kind, t=C.columns[j], peak=C.index[pk], j=j, gain=g, pct=c[pk, j] / c[max(s - 1, 0), j] - 1, run=run, adr=A)
        # slow peaks roll on while it makes higher closes, so measure from the last high before the drop in both groups
        p = pk; q = pk + 1; d = None
        while q < n and q - p <= 25:
            if c[q, j] > c[p, j]: p = q
            elif (c[p, j] / c[q, j] - 1) / A >= DEPTH: d = q; break
            q += 1
        # fixed window after the ride's own peak: shape
        w = slice(pk + 1, min(pk + 11, n)); full = pk + 10 < n
        if full:
            lo = np.nanmin(l[w, j]); r.update(depth=(top - lo) / top / A, dpct=lo / top - 1, retr=(top - lo) / max(top - c[max(s - 1, 0), j], 1e-9), tolow=1 + int(np.nanargmin(l[w, j])))
            tt = np.where(l[w, j] <= E[21][w, j])[0]; r["t21"] = 1 + int(tt[0]) if len(tt) else np.nan
            r["nh20"] = np.nanmax(c[pk + 1:pk + 21, j]) > top if pk + 20 < n else np.nan
        def out(tag, x):
            if x is None or x >= n - 1 or not OK[x, j]: return
            for k in (5, 10, 21): r[f"{tag}_{k}"] = F[k][x, j] - F[f"b{k}"][x] if np.isfinite(F[k][x, j]) else np.nan
            r[f"{tag}_date"] = C.index[x]; r[f"{tag}_i"] = x
        if d:
            r["speed"] = d - p; r["dpk"] = p; r["gap"] = min(o[x, j] / c[x - 1, j] - 1 for x in range(p + 1, d + 1)) / A
            r["worst"] = min(c[x, j] / c[x - 1, j] - 1 for x in range(p + 1, d + 1)) / A
            r["vol"] = np.nanmean(v[p + 1:d + 1, j]) / VA[p, j]; r["at21"] = c[d, j] > E[21][d, j]; out("drop", d)
            if d + 20 < n: r["back"] = np.nanmax(c[d + 1:d + 21, j]) > c[p, j]; r["mae"] = (np.nanmin(l[d + 1:d + 11, j]) / c[d, j] - 1) / A
        if i is not None and i + 4 < n:
            x = i + 4; r["off4"] = (np.nanmax(c[pk:x + 1, j]) - c[x, j]) / np.nanmax(c[pk:x + 1, j]) / A; r["o21"] = c[x, j] > E[21][x, j]; out("d4", x)
        rows.append(r)
    df = pd.DataFrame(rows); df.attrs["n"] = n
    return df

def cmp(df, col, good, bad):
    x = df.dropna(subset=[col]); tag = col.split("_")[0] + "_date"
    ga, gb = x[good(x)].groupby(tag)[col].mean(), x[bad(x)].groupby(tag)[col].mean(); D = (ga - gb).dropna()
    wk = D.groupby(D.index.to_period("M")).mean(); mid = D.index[len(D) // 2]
    return dict(A=round(x[good(x)][col].mean() * 100, 2), nA=int(good(x).sum()), B=round(x[bad(x)][col].mean() * 100, 2), nB=int(bad(x).sum()), diff=round(D.mean() * 100, 2), t=round(D.mean() / D.std() * len(D) ** .5, 2),
                t_month=round(wk.mean() / wk.std() * len(wk) ** .5, 2), dates=len(D), h1=round(D[D.index < mid].mean() * 100, 2), h2=round(D[D.index >= mid].mean() * 100, 2))

if __name__ == "__main__":
    df = build(); df.to_pickle("/tmp/ride5.pkl")
    print(df.kind.value_counts().to_dict(), df.peak.min(), df.peak.max())
    g = df.dropna(subset=["depth"]).groupby("kind")
    print(pd.DataFrame({"n": g.size(), "run gain %": g.pct.median() * 100, "gain ADR": g.gain.median(), "ADR": g.adr.median() * 100, "depth ADR": g.depth.median(), "depth %": g.dpct.median() * 100, "run given back": g.retr.median(), "days to low": g.tolow.median(),
        "hit 21 in 3d": g.t21.apply(lambda x: (x <= 3).mean()), "in 5d": g.t21.apply(lambda x: (x <= 5).mean()), "in 10d": g.t21.apply(lambda x: x.notna().mean()), "new high 20d": g.nh20.apply(lambda x: x.dropna().astype(float).mean())}).round(2).T)
    df["sp"] = pd.cut(df.speed, [0, 2, 5, 25], labels=["fast 1-2d", "mid 3-5d", "slow 6d+"])
    print("\nspeed to lose 2 ADR from the peak close"); print(df.groupby("kind").speed.describe().round(2)); print(pd.crosstab(df.kind, df.sp, normalize="index").round(2))
    for k in ("fast", "mild", "slow"):
        x = df[df.kind == k]; q = x.groupby("sp", observed=True)
        print("\n==", k, "ride: after the 2-ADR drop, next open -> close, vs average stock"); print(pd.DataFrame({"n": q.drop_5.count(), **{f"{d}d %": q[f"drop_{d}"].mean() * 100 for d in (5, 10, 21)}, **{f"med{d}": q[f"drop_{d}"].median() * 100 for d in (10, 21)}, "win21": q.drop_21.apply(lambda v: (v.dropna() > 0).mean()), "back to high 20d": q.back.apply(lambda v: v.dropna().astype(float).mean()), "further drop 10d ADR": q.mae.median(), "still>21": q.at21.apply(lambda v: v.dropna().astype(float).mean()), "vol": q.vol.median()}).round(2))
        for d in (5, 10, 21): print("  fast-slow", d, cmp(x, f"drop_{d}", lambda z: z.speed <= 2, lambda z: z.speed >= 6))
