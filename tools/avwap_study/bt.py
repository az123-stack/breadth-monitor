import pandas as pd, numpy as np, warnings
warnings.filterwarnings('ignore')
from load import load

def backadjust(fut, etf):
    r=fut.close.pct_change(); re=etf.adj.pct_change().reindex(r.index)
    d=(r-re); idx=r.index
    roll=(idx.month.isin([3,6,9,12]))&(idx.day>=8)&(idx.day<=26)&(d.abs()>0.004)&re.notna()
    r2=r.where(~roll, re).fillna(0)
    lvl=(1+r2).cumprod(); lvl=lvl/lvl.iloc[-1]*fut.close.iloc[-1]
    k=lvl/fut.close
    out=fut[['open','high','low','close']].mul(k,axis=0)
    v=fut.volume.fillna(0); med=v.replace(0,np.nan).rolling(20,min_periods=1).median().bfill()
    out['volume']=np.where(v<=0,med,np.minimum(v,3*med))
    out['adj']=out.close   # futures: excess return series
    return out, int(roll.sum())

def avwap_from(df, a):
    tp=((df.high+df.low+df.close)/3).values; v=df.volume.values
    pv=np.cumsum(tp[a:]*v[a:]); vv=np.cumsum(v[a:])
    return pv/vv

def run(df, thr, mode='weekly', atrk=0.5, reduced=0.0, start='2001-01-01'):
    """Pivot-anchored VWAP regime. thr = zigzag threshold confirming major pivots (no hindsight).
    mode: 'daily' (raw daily close), 'weekly' (last close of week), 'atr' (daily close beyond line by atrk*ATR20)."""
    n=len(df); H=df.high.values; L=df.low.values; C=df.close.values
    tr=np.maximum(H-L,np.maximum(abs(H-np.r_[C[0],C[:-1]]),abs(L-np.r_[C[0],C[:-1]])))
    atr=pd.Series(tr).rolling(20,min_periods=1).mean().values
    wk=df.index.to_period('W'); lastofweek=np.r_[wk[1:]!=wk[:-1],True]
    lastofweek[-1]=False  # current week unfinished -> conservative
    tp=((df.high+df.low+df.close)/3).values; V=df.volume.values
    cpv=np.r_[0,np.cumsum(tp*V)]; cv=np.r_[0,np.cumsum(V)]
    av=lambda a,t:(cpv[t+1]-cpv[a])/(cv[t+1]-cv[a])
    # zigzag state
    trend='up'; hi_i=0; lo_i=0      # extremes since last confirmed pivot
    lastHigh=None; lastLow=None     # confirmed pivots (index)
    pos=np.zeros(n); state=1 if True else 0
    sig=[]; pivots=[]; lines=np.full((n,2),np.nan)
    for t in range(n):
        # update zigzag
        if trend=='up':
            if H[t]>=H[hi_i]: hi_i=t
            if L[t]<=H[hi_i]*(1-thr):
                lastHigh=hi_i; pivots.append(('H',hi_i,t)); trend='down'; lo_i=t
                for j in range(hi_i,t+1):
                    if L[j]<=L[lo_i]: lo_i=j
        else:
            if L[t]<=L[lo_i]: lo_i=t
            if H[t]>=L[lo_i]*(1+thr):
                lastLow=lo_i; pivots.append(('L',lo_i,t)); trend='up'; hi_i=t
                for j in range(lo_i,t+1):
                    if H[j]>=H[hi_i]: hi_i=j
        # anchors known at t
        # reduce line: AVWAP from the low of the current swing (lowest low since last confirmed high, or last confirmed low if in uptrend)
        la = lo_i if trend=='down' else (lastLow if lastLow is not None else 0)
        # add line: AVWAP from the high of the current swing (last confirmed high in downtrend, or running high since last low in uptrend)
        ha = (lastHigh if lastHigh is not None else 0) if trend=='down' else hi_i
        lv=av(la,t); hv=av(ha,t); lines[t]=[hv,lv]
        check = lastofweek[t] if mode=='weekly' else True
        buf = atrk*atr[t] if mode=='atr' else 0
        if check:
            if state==0 and C[t]>hv+buf: state=1; sig.append((df.index[t],'ADD',C[t],hv))
            elif state==1 and C[t]<lv-buf: state=0; sig.append((df.index[t],'REDUCE',C[t],lv))
        pos[t]=1.0 if state==1 else reduced
    return pos, sig, pivots, lines

def ma_filter(df, n=200):
    sma=df.close.rolling(n).mean(); return (df.close>sma).astype(float).values

def perf(df, pos, cash, start='2001-01-01', end=None):
    # signal at close t -> position from next open. Return split: open->close on day t+1 uses new pos; close t -> open t+1 uses old pos.
    adjf=df.adj/df.close; o=df.open*adjf; c=df.adj
    p=pd.Series(pos,index=df.index).shift(1).fillna(0)   # position held during day t (entered at open t)
    pprev=p.shift(1).fillna(0)
    on=(o/c.shift(1)-1).fillna(0); intr=(c/o-1).fillna(0)
    cr=cash.reindex(df.index).ffill().fillna(0)/100/252
    # overnight gap with yesterday's position, intraday with today's; cash on uninvested share
    r=(1+pprev*on)*(1+p*intr)-1 + (1-p)*cr
    r=r[start:end]; eq=(1+r).cumprod()
    yrs=len(r)/252; cagr=eq.iloc[-1]**(1/yrs)-1
    dd=(eq/eq.cummax()-1).min(); vol=r.std()*np.sqrt(252)
    sh=(r-cr[start:end]).mean()/r.std()*np.sqrt(252)
    trades=int((p[start:end].diff().abs()>0).sum())
    return dict(CAGR=cagr, MaxDD=dd, Vol=vol, Sharpe=sh, MAR=cagr/abs(dd), InMkt=p[start:end].mean(), Switches=trades, End=eq.iloc[-1]), eq
