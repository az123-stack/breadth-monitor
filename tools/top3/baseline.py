"""Top-3 sub-theme baseline (Nov 30, 2026; Adam: "lean heavy into finding the top 3 subthemes and be HIGHLY ACCURATE, agents will want that").
Each Friday, rank the 156 sub-themes by simple signals known that day; pick the top 3; score the NEXT 20 sessions' equal-weight
(median-stock) return vs the median sub-theme. Accuracy = % of picks that beat the median group, % that land in the actual top 10%,
average edge. Baselines: 5/20/60-day momentum, 60-day minus 20-day (steady), and 20-day momentum among 60-day top third."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, ".")
from breadth import store
b = store.apply_splits(store.load_bars(), store.load_splits()); b["date"] = pd.to_datetime(b["date"]); b = b.drop_duplicates(["date", "ticker"])
C = b.pivot(index="date", columns="ticker", values="c").sort_index()
sub = pd.read_csv("data/subthemes.csv")
groups = {g: [t for t in m if t in C.columns] for g, m in sub.groupby("subtheme").ticker}
groups = {g: m for g, m in groups.items() if len(m) >= 4}
def grp_ret(n):   # median-stock n-day return per group, per date
    r = C / C.shift(n) - 1
    return pd.DataFrame({g: r[m].median(axis=1) for g, m in groups.items()})
R5, R20, R60 = grp_ret(5), grp_ret(20), grp_ret(60)
F20 = grp_ret(20).shift(-20)          # next 20 sessions
fr = [d for d in C.index[80:-20] if d.weekday() == 4]
sigs = {"20d momentum": R20, "60d momentum": R60, "5d momentum": R5, "60d top third, best 20d": None, "blend 20d+60d ranks": None}
out = {}
for name, S in sigs.items():
    rows = []
    for d in fr:
        f = F20.loc[d].dropna()
        if name == "60d top third, best 20d":
            r60 = R60.loc[d].dropna(); keep = r60[r60 >= r60.quantile(2 / 3)].index
            s = R20.loc[d, keep].dropna()
        elif name == "blend 20d+60d ranks":
            s = R20.loc[d].rank(pct=True) + R60.loc[d].rank(pct=True)
        else:
            s = S.loc[d]
        s = s.dropna(); s = s[s.index.isin(f.index)]
        if len(s) < 30: continue
        top = s.nlargest(3).index
        med = f.median(); top10 = f.quantile(0.9)
        for g in top:
            rows.append({"date": d, "g": g, "edge": f[g] - med, "beat": f[g] > med, "top10": f[g] >= top10})
    X = pd.DataFrame(rows)
    mid = X.date.sort_values().iloc[len(X) // 2]
    h = lambda x: f"beat median {x.beat.mean() * 100:.0f}% | in actual top 10% {x.top10.mean() * 100:.0f}% | avg edge {x.edge.mean() * 100:+.2f}%"
    print(f"{name:26s} n {len(X)} | {h(X)}\n{'':26s} halves: {h(X[X.date < mid])}  ||  {h(X[X.date >= mid])}")
print("chance: beat median 50%, top 10% = 10%")
