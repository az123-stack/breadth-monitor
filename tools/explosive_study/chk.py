# separate plain-python replay of the validation trades straight from the downloaded bars
import pandas as pd,numpy as np,glob
T=pd.read_pickle('data/val_trades.pkl');st=pd.read_parquet('data/st.parquet');cal=pd.read_parquet('data/etf/0000000.parquet').query("t=='SPY'").date.sort_values().reset_index(drop=True)
T['t']=T.s.map(st.t);B=pd.concat([pd.read_parquet(f) for f in glob.glob('data/raw/*.parquet')]);B=B[B.t.isin(T.t)].sort_values(['t','date']);G={t:g.set_index('date') for t,g in B.groupby('t')}
R=[]
for r in T.itertuples():
    g=G[r.t];ma=g.c.rolling(50).mean();d0=cal[r.p];adr=((g.h/g.l-1).loc[:d0].tail(20)).mean();f=g.loc[g.index>d0];px=f.o.iloc[0];stop=px*(1-2*adr);out=None
    for i,(d,b) in enumerate(f.iterrows()):
        if i and b.o<=stop: out=b.o;break
        if b.l<=stop: out=stop;break
        if i and b.c<ma[d]: out=f.o.iloc[i+1] if i+1<len(f) else b.c;break
        if i>=126: out=b.c;break
    R.append(np.nan if out is None else out/px-1-.003)
T['r2']=R;print(len(T),'mean',T.r.mean(),T.r2.mean(),'match',(abs(T.r-T.r2)<.002).mean())
