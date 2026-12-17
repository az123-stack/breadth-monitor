"""Stress the 3 side results: other settings, names removed, medians, 63 sessions."""
import sys; sys.path.insert(0, "tools/ride5_study"); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd, study as S
P, spy = S.data(); O, C, H, L, V = (P[k] for k in "ochlv"); r60 = C / C.shift(60) - 1
sub = pd.read_csv("data/subthemes.csv"); gr = pd.DataFrame({k: r60[[t for t in v.ticker if t in r60]].mean(axis=1) for k, v in sub.groupby(["group", "subtheme"]) if sum(t in r60 for t in v.ticker) >= 3}).rank(axis=1, pct=True)
G = gr.stack([0, 1]).rename("p").reset_index(); G.columns = ["date", "group", "subtheme", "p"]; best = G.merge(sub[["group", "subtheme", "ticker"]]).groupby(["date", "ticker"]).p.max()
adr = (H / L - 1).rolling(20).mean(); ok = (C >= 5) & ((C * V).rolling(50, min_periods=30).mean() >= 2e7) & (adr >= .02)
f63 = C.shift(-63) / O.shift(-1) - 1; f63 = f63.sub(f63.where(ok).mean(axis=1), axis=0).stack()
def line(nm, x, a, b, cols=("drop_5", "drop_10", "drop_21", "drop_63")):
    for c in cols:
        try: r = S.cmp(x, c, a, b)
        except Exception as e: print(nm, c, e); continue
        za, zb = x[a(x)][c].dropna(), x[b(x)][c].dropna()
        print(f"{nm:34s}{c:8s} A {r['A']:6.2f} med {za.median()*100:6.2f} win {(za>0).mean():.2f} n{r['nA']:5d} | B {r['B']:6.2f} med {zb.median()*100:6.2f} win {(zb>0).mean():.2f} n{r['nB']:5d} | diff {r['diff']:6.2f} t {r['t']:5.2f} tM {r['t_month']:5.2f} {r['h1']:.1f}/{r['h2']:.1f} d{r['dates']}")
for R, Gn, D in ((8, 4, 2), (6, 3, 2), (10, 5, 2), (8, 4, 1.5), (8, 4, 3)):
    S.RUN, S.GAIN, S.DEPTH = R, Gn, D; d = S.build(); f = d[d.kind == "fast"].copy()
    ix = pd.MultiIndex.from_arrays([pd.to_datetime(f.drop_date), f.t]); f["p"] = best.reindex(ix).to_numpy(); f["drop_63"] = f63.reindex(ix).to_numpy(); f["lead"] = f.p >= .7
    print(f"\n#### run {R} gain {Gn} depth {D}")
    cols = ("drop_5", "drop_10", "drop_21", "drop_63") if (R, Gn, D) == (8, 4, 2) else ("drop_10", "drop_21")
    line("lead: speed 1-2d vs 6d+", f[f.lead], lambda z: z.speed <= 2, lambda z: z.speed >= 6, cols)
    line("slam day 1.5+ vs none(<1)", f, lambda z: z.worst <= -1.5, lambda z: z.worst > -1, cols)
    line("LEAD vs not lead, any speed", f, lambda z: z.lead, lambda z: ~z.lead, cols)
    if (R, Gn, D) == (8, 4, 2):
        line("lead: slam vs none", f[f.lead], lambda z: z.worst <= -1.5, lambda z: z.worst > -1, cols); line("not lead: slam vs none", f[~f.lead], lambda z: z.worst <= -1.5, lambda z: z.worst > -1, cols)
        line("all: speed", f, lambda z: z.speed <= 2, lambda z: z.speed >= 6, ("drop_63",))
        fl = f[f.lead]; top = fl[fl.speed <= 2].groupby("t").drop_21.sum().nlargest(5).index; print("drop top5 names", list(top)); line("lead speed ex top5", fl[~fl.t.isin(top)], lambda z: z.speed <= 2, lambda z: z.speed >= 6, ("drop_21",))
        for lv in (.6, .8): line(f"lead cut {lv}", f[f.p >= lv], lambda z: z.speed <= 2, lambda z: z.speed >= 6, ("drop_21",))
    d4 = f.dropna(subset=["d4_21"]); line("4d on: shallow<1 vs deep 3+", d4, lambda z: z.off4 < 1, lambda z: z.off4 >= 3, ("d4_10", "d4_21")) if D == 2 else None
