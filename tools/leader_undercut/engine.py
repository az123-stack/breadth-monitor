"""Leader undercut & rally signal engine, shared by the long-history run (longhist.py). Same rules as breadth/absleaders.py (shipped
Jan 1, 2027): leader = RS 90+, RS 85+ on 70% of 60 sessions, within 25% of the 252-session closing high, above the 50 EMA, $10+, $20M/day;
spike = max(8%, 1.5 ADR) on 1.5x the 50-day volume within 15 sessions; watch = leader + spike + close 1+ ADR under the post-spike high close +
within 1.5 ADR of the 8 EMA; rally next day = low under the watch day's low and close back over it. Entry = that low, stop = rally-day low (risk
floored at 0.3 ADR), exit = stop, first close under the 10 EMA, or 20 sessions. Inputs are wide frames (dates x tickers)."""
import numpy as np
import pandas as pd


def rs_ratings(c, liquid, rows):
    """RS Rating 1-99 (63/126/189/252-day returns, 40/20/20/20) vs liquid stocks, for the given row numbers."""
    num = pd.DataFrame(0.0, index=c.index, columns=c.columns, dtype="float32")
    den = pd.DataFrame(0.0, index=c.index, columns=c.columns, dtype="float32")
    for n, wt in ((63, 0.4), (126, 0.2), (189, 0.2), (252, 0.2)):
        r = (c / c.shift(n) - 1).astype("float32")
        num += (wt * r).fillna(0)
        den += wt * r.notna()
        del r
    raw = (num / den.replace(0, np.nan)).where((c / c.shift(63)).notna())
    del num, den
    out = np.full(c.shape, np.nan, dtype="float32")
    RV, LV = raw.to_numpy(), liquid.to_numpy()
    for i in rows:
        x = RV[i]
        v = x[LV[i] & ~np.isnan(x)]
        if len(v) < 50:
            continue
        bp = np.percentile(v, np.arange(1, 100))
        r = np.clip(np.searchsorted(bp, x, side="right").astype("float32"), 1, 99)
        r[np.isnan(x)] = np.nan
        out[i] = r
    return pd.DataFrame(out, index=c.index, columns=c.columns)


def trades(o, h, l, c, v, stock_mask, spy=None):
    N = len(c)
    liquid = (c >= 3) & (v.rolling(20, min_periods=15).mean() >= 100_000)
    R = rs_ratings(c, liquid, range(252, N))
    p85 = (R >= 85).astype("float32").where(R.notna()).rolling(60, min_periods=55).mean()
    hi = c.rolling(252, min_periods=120).max()
    e8, e10, e21, e50 = (c.ewm(span=n, adjust=False).mean() for n in (8, 10, 21, 50))
    dv = (c * v).rolling(50, min_periods=30).mean()
    adr = (h / l - 1).rolling(20, min_periods=15).mean()
    ret = c / c.shift(1) - 1
    spike = (ret >= np.maximum(0.08, 1.5 * adr.shift(1))) & (v >= 1.5 * v.rolling(50, min_periods=30).mean().shift(1))
    sm = pd.DataFrame(np.broadcast_to(stock_mask.reindex(c.columns).fillna(False).to_numpy(), c.shape), index=c.index, columns=c.columns)
    leader = (R >= 90) & (p85 >= 0.7) & (c >= hi * 0.75) & (c > e50) & (c >= 10) & (dv >= 20e6) & sm
    absl = (R >= 95) & (p85 >= 0.9) & (c >= hi * 0.90) & (e50 > e50.shift(10))
    spike15 = spike.astype("float32").rolling(15, min_periods=1).max() > 0
    hc15 = c.rolling(15, min_periods=1).max()
    watch = leader & spike15 & (c <= hc15 * (1 - adr)) & ((c / e8 - 1).abs() <= 1.5 * adr)
    spy21 = (spy > spy.ewm(span=21, adjust=False).mean()) if spy is not None else None
    W = watch.to_numpy()
    H, L, Cc, E10, A, E21, RR, AB, SP = (x.to_numpy() for x in (h, l, c, e10, adr, e21, R, absl, spike))
    idx, cols = c.index, c.columns
    out = []
    for i in range(253, N - 1):
        js = np.where(W[i - 1])[0]
        for j in js:
            if not (L[i, j] < L[i - 1, j] and Cc[i, j] > L[i - 1, j]):
                continue
            ent, stop = L[i - 1, j], L[i, j]
            risk = max(ent - stop, 0.3 * A[i - 1, j] * ent)
            ex, held = None, 0
            for k in range(i + 1, min(i + 20, N)):
                held = k - i
                if L[k, j] <= ent - risk:
                    ex = ent - risk
                    break
                if Cc[k, j] < E10[k, j]:
                    ex = Cc[k, j]
                    break
            if ex is None:
                k = min(i + 19, N - 1)
                ex, held = Cc[k, j], k - i
            ks = np.where(SP[max(0, i - 15): i, j])[0]
            rng = max(H[i, j] - L[i, j], 1e-9)
            out.append(dict(date=idx[i], t=cols[j], R=(ex - ent) / risk, R_close=(Cc[i, j] - ent) / risk, ret=ex / ent - 1, held=held,
                            close_pos=(Cc[i, j] - L[i, j]) / rng, rs=float(RR[i - 1, j]), abs=bool(AB[i - 1, j]),
                            above21=bool(Cc[i - 1, j] > E21[i - 1, j]), risk_pct=(ent - stop) / ent,
                            spike_ago=int((i - 1) - (max(0, i - 15) + ks[-1])) if len(ks) else None,
                            spy21=bool(spy21.iloc[i - 1]) if spy21 is not None else None))
    return pd.DataFrame(out), int(W.sum())
