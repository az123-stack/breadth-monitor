"""Independent recompute of 'leading group' + control: any leading-group stock on the same date, no pullback needed."""
import numpy as np, pandas as pd
from breadth import store
b = store.apply_splits(store.load_bars(), store.load_splits()); u = set(pd.read_csv("data/universe.csv").ticker); b = b[b.ticker.isin(u)].sort_values(["ticker", "date"]).reset_index(drop=True)
g = b.groupby("ticker"); b["r60"] = b.c / g.c.shift(60) - 1; b["fwd"] = g.c.shift(-21) / g.o.shift(-1) - 1
b["adr"] = (b.h / b.l - 1).groupby(b.ticker).transform(lambda s: s.rolling(20).mean()); b["dv"] = (b.c * b.v).groupby(b.ticker).transform(lambda s: s.rolling(50, min_periods=30).mean())
s = pd.read_csv("data/subthemes.csv"); s["k"] = s.group + "|" + s.subtheme; x = b[["date", "ticker", "r60"]].merge(s[["k", "ticker"]]); m = x.groupby(["date", "k"]).r60.agg(["mean", "size"]).reset_index(); m = m[m["size"] >= 3]; m["p"] = m.groupby("date")["mean"].rank(pct=True)
b = b.merge(x.merge(m[["date", "k", "p"]]).groupby(["date", "ticker"]).p.max().reset_index(), how="left")
ok = b[(b.c >= 5) & (b.dv >= 2e7) & (b.adr >= .02) & (b.fwd.abs() <= 3)].copy(); ok["ex"] = ok.fwd - ok.groupby("date").fwd.transform("mean")
f = pd.read_pickle("/tmp/ride5.pkl"); f = f[(f.kind == "fast")].dropna(subset=["drop_date"])[["drop_date", "t"]].drop_duplicates(); f.columns = ["date", "ticker"]
e = ok.merge(f); L = e.p >= .7; print("events lead", L.sum(), round(e[L].ex.mean()*100, 2), "not lead", (~L).sum(), round(e[~L].ex.mean()*100, 2))
ctl = ok[ok.p >= .7].groupby("date").ex.mean(); d = e[L].groupby("date").ex.mean() - ctl; d = d.dropna(); dm = d.groupby(d.index.to_period("M")).mean(); mid = len(d)//2
print("any leading-group stock same dates", round(ctl.reindex(d.index).mean()*100, 2), "pullback minus that", round(d.mean()*100, 2), "t", round(d.mean()/d.std()*len(d)**.5, 2), "tMonth", round(dm.mean()/dm.std()*len(dm)**.5, 2), "halves", (d[:mid].mean()*100).round(2), (d[mid:].mean()*100).round(2))
