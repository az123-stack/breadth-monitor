"""Leader undercut & rally study (Jan 1, 2027; Adam's SentinelOne chart: tight flag off the 8 EMA after a spike,
undercut of the prior day's low, reclaim = entry, undercut low = stop).
Run: PYTHONPATH=. python3 tools/leader_undercut/study.py"""
import numpy as np, pandas as pd
from breadth import store, strength, config as C

b = store.apply_splits(store.load_bars(), store.load_splits())
uni = set(store.load_universe()) | store.theme_tickers()
w = {k: b.pivot(index="date", columns="ticker", values=k) for k in "ohlcv"}
o, h, l, c, v = (w[k] for k in "ohlcv")
N = len(c)
U = pd.Series(c.columns.isin(list(uni)), index=c.columns)
liquid = (c >= C.MIN_PRICE) & (v.rolling(20, min_periods=15).mean() >= C.MIN_AVG_VOLUME) & U
R, _, _ = strength.rs_ratings(c, liquid, list(range(260, N)))
R = R.reindex(index=c.index, columns=c.columns)
p85 = (R >= 85).astype(float).where(R.notna()).rolling(60, min_periods=55).mean()
hi = c.rolling(252, min_periods=120).max()   # closing high (Adam, Jan 1: wick-based distance overstated it)
e8 = c.ewm(span=8, adjust=False).mean(); e10 = c.ewm(span=10, adjust=False).mean(); e50 = c.ewm(span=50, adjust=False).mean()
dv = (c * v).rolling(50, min_periods=30).mean()
adr = ((h / l - 1)).rolling(20, min_periods=15).mean()
leader = (R >= 95) & (p85 >= 0.9) & (c >= hi * 0.90) & (c > e50) & (e50 > e50.shift(10)) & (c >= 10) & (dv >= 20e6)
ret = c / c.shift(1) - 1
spike = (ret >= np.maximum(0.08, 1.5 * adr.shift(1)))   # shipped Jan 1 (was 2.5 ADR) & (v >= 1.5 * v.rolling(50, min_periods=30).mean().shift(1))
spike15 = spike.astype(float).rolling(15, min_periods=1).max() > 0
hc15 = c.rolling(15, min_periods=1).max()
# watch at the close of day t: leader, spiked in the last 15 sessions, pulled back >= 1 ADR from the post-spike high close, within 1.5 ADR of the 8 EMA
watch = leader & spike15 & (c <= hc15 * (1 - adr)) & ((c / e8 - 1).abs() <= 1.5 * adr)

def run(entry_fn, name):
    out = []
    W = watch.to_numpy(); H, L, Cc, E10, A = h.to_numpy(), l.to_numpy(), c.to_numpy(), e10.to_numpy(), adr.to_numpy()
    for i in range(261, N - 1):
        for j in np.where(W[i - 1])[0]:
            r = entry_fn(i, j, H, L, Cc)
            if r is None: continue
            ent, stop = r
            risk = max(ent - stop, 0.3 * A[i - 1, j] * ent)
            ex = None
            for k in range(i, min(i + 20, N)):
                if L[k, j] <= ent - risk and k > i: ex = ent - risk; break
                if k > i and Cc[k, j] < E10[k, j]: ex = Cc[k, j]; break
            if ex is None: ex = Cc[min(i + 19, N - 1), j]
            out.append((c.index[i], c.columns[j], (ex - ent) / risk, ex / ent - 1))
    d = pd.DataFrame(out, columns=["date", "t", "R", "ret"])
    if d.empty: print(name, "none"); return d
    half = d.date.median()
    a, bb = d[d.date <= half], d[d.date > half]
    print(f"{name}: n={len(d)} dates={d.date.nunique()} avgR={d.R.mean():+.2f} medR={d.R.median():+.2f} win={(d.R>0).mean():.0%} "
          f"avg ret={d.ret.mean():+.1%} | halves {a.R.mean():+.2f} / {bb.R.mean():+.2f} | t={d.R.mean()/d.R.std()*np.sqrt(len(d)):.1f}")
    return d

# 1. undercut & rally: low under prior low, close back over it -> entry at prior low, stop at the day's low
u = run(lambda i, j, H, L, Cc: (L[i-1, j], L[i, j]) if L[i, j] < L[i-1, j] and Cc[i, j] > L[i-1, j] else None, "undercut & rally")
# 2. breakout over the prior high (what Lined-up does): entry prior high, stop prior low
bo = run(lambda i, j, H, L, Cc: (H[i-1, j], L[i-1, j]) if H[i, j] > H[i-1, j] else None, "breakout over prior high")
# 3. undercut that failed to reclaim (close under prior low) - entered at the low's reclaim never happened: measured buying the close
f = run(lambda i, j, H, L, Cc: (Cc[i, j], L[i, j]) if L[i, j] < L[i-1, j] and Cc[i, j] <= L[i-1, j] else None, "undercut, no reclaim (buy close)")
print("watch days:", int(watch.sum().sum()), "names:", int(watch.any().sum()))
if len(u): print(u.sort_values("date").tail(12).to_string())
print("--- S check Dec 1-16:"); 
for d in c.index[-25:-10]:
    print(d.date(), 'R', R.at[d,'S'], 'p85', round(p85.at[d,'S'],2) if pd.notna(p85.at[d,'S']) else None, 'lead', bool(leader.at[d,'S']), 'spk', bool(spike.at[d,'S']), 'spk15', bool(spike15.at[d,'S']), 'watch', bool(watch.at[d,'S']), 'ret', round(ret.at[d,'S'],3))
print("--- looser: RS>=90, p85>=0.7, within 15% of high")
leader = (R >= 90) & (p85 >= 0.7) & (c >= hi * 0.75) & (c > e50) & (c >= 10) & (dv >= 20e6)   # shipped: within 25%
watch = leader & spike15 & (c <= hc15 * (1 - adr)) & ((c / e8 - 1).abs() <= 1.5 * adr)
u2 = run(lambda i, j, H, L, Cc: (L[i-1, j], L[i, j]) if L[i, j] < L[i-1, j] and Cc[i, j] > L[i-1, j] else None, "undercut & rally (loose)")
b2 = run(lambda i, j, H, L, Cc: (H[i-1, j], L[i-1, j]) if H[i, j] > H[i-1, j] else None, "breakout over prior high (loose)")
a2 = run(lambda i, j, H, L, Cc: (Cc[i-1, j], Cc[i-1, j]*(1-adr.to_numpy()[i-1,j])), "any watch day, buy close, stop 1 ADR (loose)")
