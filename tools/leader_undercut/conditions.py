"""Leader undercut & rally by condition (Jan 1, 2027; Adam: "back test the rallied tickers across conditions we know are good").
Same signals as study.py (loose pool = what ships). Run: PYTHONPATH=. python3 tools/leader_undercut/conditions.py"""
import numpy as np, pandas as pd
from breadth import store, strength, metrics, config as C

b = store.apply_splits(store.load_bars(), store.load_splits())
uni = set(store.load_universe())
w = {k: b.pivot(index="date", columns="ticker", values=k) for k in "ohlcv"}
o, h, l, c, v = (w[k] for k in "ohlcv")
N = len(c); idx = c.index
U = pd.Series(c.columns.isin(list(uni | store.theme_tickers())), index=c.columns)
liquid = (c >= C.MIN_PRICE) & (v.rolling(20, min_periods=15).mean() >= C.MIN_AVG_VOLUME) & U
R, _, _ = strength.rs_ratings(c, liquid, list(range(260, N))); R = R.reindex(index=idx, columns=c.columns)
p85 = (R >= 85).astype(float).where(R.notna()).rolling(60, min_periods=55).mean()
hi = c.rolling(252, min_periods=120).max()
e8, e10, e21, e50 = (c.ewm(span=n, adjust=False).mean() for n in (8, 10, 21, 50))
dv = (c * v).rolling(50, min_periods=30).mean(); adr = (h / l - 1).rolling(20, min_periods=15).mean()
ret = c / c.shift(1) - 1
spike = (ret >= np.maximum(0.08, 1.5 * adr.shift(1))) & (v >= 1.5 * v.rolling(50, min_periods=30).mean().shift(1))
sp = spike.to_numpy()
stock = pd.Series(c.columns.isin(list(uni)), index=c.columns)
leader = (R >= 90) & (p85 >= 0.7) & (c >= hi * 0.75) & (c > e50) & (c >= 10) & (dv >= 20e6) & stock
absl = (R >= 95) & (p85 >= 0.9) & (c >= hi * 0.90) & (e50 > e50.shift(10))
spike15 = spike.astype(float).rolling(15, min_periods=1).max() > 0
hc15 = c.rolling(15, min_periods=1).max()
watch = leader & spike15 & (c <= hc15 * (1 - adr)) & ((c / e8 - 1).abs() <= 1.5 * adr)

# market state per date (same rule as playbook.state_of)
hist = store.load_breadth()
hist = hist[hist["complete"]] if "complete" in hist.columns else hist
hist.index = pd.to_datetime(hist["date"]) if "date" in hist.columns else pd.to_datetime(hist.index)
tw = pd.Series(metrics.thrust_window(hist, hist.index), index=hist.index)
st = pd.Series(np.where(tw, "thrust", np.where((hist.ratio5 >= 1.5) & (hist.ratio10 >= 1.5), "strong", np.where(hist.ratio10 < 1, "weak", "mixed"))), index=hist.index)
spy = c[C.BENCHMARK]; spy21 = spy > spy.ewm(span=21, adjust=False).mean()
# leading group: sub-theme in the top 30% on 60-day median return
sub = pd.read_csv("data/subthemes.csv").drop_duplicates("ticker").set_index("ticker").subtheme
r60 = c / c.shift(60) - 1
gm = r60.T.groupby(sub.reindex(c.columns).values).median().T
grank = gm.rank(axis=1, pct=True)

W = watch.to_numpy(); H, L, Cc, E10, A, E21 = h.to_numpy(), l.to_numpy(), c.to_numpy(), e10.to_numpy(), adr.to_numpy(), e21.to_numpy()
rows = []
for i in range(261, N - 1):
    for j in np.where(W[i - 1])[0]:
        if not (L[i, j] < L[i - 1, j] and Cc[i, j] > L[i - 1, j]):
            continue
        ent, stop = L[i - 1, j], L[i, j]
        risk = max(ent - stop, 0.3 * A[i - 1, j] * ent)
        ex = None
        for k in range(i, min(i + 20, N)):
            if k > i and L[k, j] <= ent - risk: ex = ent - risk; break
            if k > i and Cc[k, j] < E10[k, j]: ex = Cc[k, j]; break
        if ex is None: ex = Cc[min(i + 19, N - 1), j]
        t = c.columns[j]; d = idx[i]; dprev = idx[i - 1]
        ks = np.where(sp[max(0, i - 15): i, j])[0]
        sago = (i - 1) - (max(0, i - 15) + ks[-1]) if len(ks) else None
        g = sub.get(t)
        rows.append(dict(date=d, t=t, R=(ex - ent) / risk, R_close=(Cc[i, j] - ent) / risk, state=st.get(dprev, "?"), spy21=bool(spy21.get(dprev, False)),
                         abs=bool(absl.iat[i - 1, j]), rs=R.iat[i - 1, j], above21=bool(Cc[i - 1, j] > E21[i - 1, j]),
                         lead_grp=(g is not None and g in grank.columns and grank.at[dprev, g] >= 0.7), sago=sago,
                         spike_ret=float(ret.iat[i - 1 - sago, j]) if sago is not None else None,
                         risk_adr=(ent - stop) / ent / A[i - 1, j], close_strong=(Cc[i, j] - L[i, j]) / max(H[i, j] - L[i, j], 1e-9)))
d = pd.DataFrame(rows)
def show(name, m):
    x = d[m]
    if not len(x): print(f"  {name:38s} n=0"); return
    half = d.date.median(); a, bb = x[x.date <= half], x[x.date > half]
    tt = x.R.mean() / x.R.std() * np.sqrt(len(x)) if len(x) > 2 and x.R.std() > 0 else float("nan")
    print(f"  {name:38s} n={len(x):3d} dates={x.date.nunique():3d} avgR={x.R.mean():+.2f} win={(x.R>0).mean():.0%} t={tt:+.1f} halves {a.R.mean() if len(a) else float('nan'):+.2f}/{bb.R.mean() if len(bb) else float('nan'):+.2f}")
print(f"ALL n={len(d)} avgR={d.R.mean():+.2f}")
print("Market state (day before):")
for s in ["thrust", "strong", "mixed", "weak"]: show(s, d.state == s)
show("thrust or strong", d.state.isin(["thrust", "strong"])); show("mixed or weak", d.state.isin(["mixed", "weak"]))
print("SPY vs its 21 EMA:"); show("SPY above 21 EMA", d.spy21); show("SPY below 21 EMA", ~d.spy21)
print("Leader tier:"); show("absolute (★)", d["abs"]); show("leader only", ~d["abs"])
print("Group:"); show("leading sub-theme (top 30% 60D)", d.lead_grp); show("not leading group", ~d.lead_grp)
print("Stock vs its 21 EMA (day before):"); show("above 21 EMA", d.above21); show("below 21 EMA", ~d.above21)
print("Spike age:"); show("spike 2-6 sessions ago", d.sago.between(2, 6)); show("spike 7-14 sessions ago", d.sago.between(7, 14))
print("Spike size:"); show("spike < 15%", d.spike_ret < 0.15); show("spike 15%+", d.spike_ret >= 0.15)
print("Undercut depth (entry - stop, in ADRs):"); show("shallow < 0.5 ADR", d.risk_adr < 0.5); show("deeper >= 0.5 ADR", d.risk_adr >= 0.5)
print("Close on the rally day:"); show("close in top half of range", d.close_strong >= 0.5); show("close in bottom half", d.close_strong < 0.5)
print("Combos:")
good = d.state.isin(["thrust", "strong"]) & d.spy21
show("thrust/strong + SPY > 21", good); show("...+ leading group", good & d.lead_grp); show("...+ above 21 EMA", good & d.above21)
print("Exit rule: sell at the close if the rally day closes in the bottom half of its range")
d["R_rule"] = np.where(d.close_strong < 0.5, d.R_close, d.R)
x = d; half = d.date.median()
print(f"  with the rule  n={len(x)} avgR={x.R_rule.mean():+.2f} win={(x.R_rule>0).mean():.0%} t={x.R_rule.mean()/x.R_rule.std()*np.sqrt(len(x)):+.1f} halves {x[x.date<=half].R_rule.mean():+.2f}/{x[x.date>half].R_rule.mean():+.2f}  (bottom-half trades: held {d[d.close_strong<0.5].R.mean():+.2f}R vs sold at close {d[d.close_strong<0.5].R_close.mean():+.2f}R)")
for s_ in ["thrust", "strong", "mixed", "weak"]:
    y = d[d.state == s_]; print(f"  {s_:7s} with rule avgR={y.R_rule.mean():+.2f} n={len(y)}")
print("Sample span:", d.date.min().date(), "to", d.date.max().date())
d.to_csv("/tmp/lu_trades.csv", index=False)
