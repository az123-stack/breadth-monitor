# independent check: plain per-stock pandas from raw bars, no shared code; every 5th date, 2023+
import pandas as pd,numpy as np,glob,pickle
B=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('data/raw/*.parquet'))]);R=pd.read_parquet('data/rawsamp.parquet');R['date']=pd.to_datetime(R.date)
drop={t.split('#')[0] for t in pd.read_parquet('data/st.parquet').seg.iloc[sorted(pickle.load(open('data/drop.pkl','rb')))]}
good=set(pd.read_parquet('data/st.parquet').t)-drop
B=B[B.t.isin(good)&(B.date>='2021-10-01')].merge(R[['t','date','rc']],on=['t','date'],how='left').sort_values(['t','date'])
out=[]
for t,g in B.groupby('t'):
    if len(g)<80: continue
    c=g.c.values;f=(g.rc/g.c).ffill().bfill().values;adr=((g.h/g.l-1)*100).rolling(20).mean().values;dv=(g.vw*g.v).rolling(20).mean().values/1e6
    sw=np.lib.stride_tricks.sliding_window_view
    m5=np.r_[sw(c[1:],5).max(1),np.full(5,np.nan)];m42=np.r_[sw(c[1:],42).max(1),np.full(42,np.nan)];l42=np.r_[sw(c[1:],42).min(1),np.full(42,np.nan)]
    m50=pd.Series(c).rolling(50).mean().values
    d=pd.DataFrame({'date':g.date.values,'adr':adr,'ok':(c*f>=5)&(dv>=20),'u5':m5/c-1,'u42':m42/c-1,'d42':l42/c-1,'x':c/m50-1,'has':~np.isnan(m42)});out.append(d[d.ok&(d.date>='2023-01-03')])
D=pd.concat(out);D=D[D.has];a=D.adr>=5
print('n',len(D),'share',a.mean(),'fast hit ADR5+',(D.u5[a]>=.2).mean(),'below',(D.u5[~a]>=.2).mean(),'big',(D.u42[a]>=.5).mean(),(D.u42[~a]>=.5).mean(),'share of hits',(D.u5[a]>=.2).sum()/(D.u5>=.2).sum(),(D.u42[a]>=.5).sum()/(D.u42>=.5).sum())
e=a&(D.x>.5);print('extended: up',(D.u42[e]>=.5).mean(),'down third',(D.d42[e]<=-1/3).mean())
