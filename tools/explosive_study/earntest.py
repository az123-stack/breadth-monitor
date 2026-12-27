"""Earnings surprises (DoltHub post-no-preference/earnings: consensus + reported EPS, report dates from 2020) against the price panel."""
import pandas as pd,numpy as np,pickle
pd.set_option('display.width',230)
h=pd.read_parquet('earn/hist.parquet');c=pd.read_parquet('earn/cal.parquet');h.columns=[{'act_symbol':'t'}.get(x,x) for x in h];c.columns=[{'act_symbol':'t'}.get(x,x) for x in c]
h['pe']=pd.to_datetime(h.period_end_date);h['rep']=pd.to_numeric(h.reported);h['est']=pd.to_numeric(h.estimate);h=h.dropna(subset=['rep','est']);c['rd']=pd.to_datetime(c.date)
c=c.sort_values('rd').drop_duplicates(['t','rd'],keep='last')
c['lk']=c.rd-pd.Timedelta(days=5)
m=pd.merge_asof(c.sort_values('lk'),h[['t','pe','rep','est']].sort_values('pe'),left_on='lk',right_on='pe',by='t',tolerance=pd.Timedelta(days=100)).dropna(subset=['rep'])
m=m.sort_values('rd').drop_duplicates(['t','pe'],keep='last')   # a moved date: keep the final one
M=pickle.load(open('data/mat.pkl','rb'));cal=M['cal'];st=pd.read_parquet('data/st.parquet');drop=pickle.load(open('data/drop.pkl','rb'));C=M['c'];V=M['v'];O=M['o'].values
rv=(V/V.rolling(50,min_periods=20).mean().shift(1)).values;r1=C.pct_change(fill_method=None).values;lastp=np.array([np.where(np.isfinite(C.values[:,j]))[0][-1] for j in range(C.shape[1])])
seg={}
for s,t in enumerate(st.t):
    if s not in drop: seg.setdefault(t,[]).append(s)
i=np.searchsorted(cal,m.rd.values);bmo=m['when'].fillna('').str.contains('Before|open|BMO',case=False);amc=m['when'].fillna('').str.contains('After|close|AMC',case=False)
m['p']=np.where(amc&(np.isin(m.rd.values,cal.values)),i+1,i);m['amc']=amc;m['bmo']=bmo
m['s']=[next((s for s in seg.get(t,[]) if p<=lastp[s] and p<len(cal) and np.isfinite(C.values[min(p,len(cal)-1),s])),-1) for t,p in zip(m.t,m.p)]
m=m[(m.s>=0)&(m.p<len(cal)-1)].copy();p,s=m.p.values,m.s.values
print('matched reports',len(m),'tickers',m.t.nunique(),'timing known',(m.amc|m.bmo).mean().round(2))
m['rvR']=rv[p,s];m['rvPrev']=rv[p-1,s];m['rvNext']=rv[p+1,s];print('median volume vs normal: day before, reaction day, day after',m[['rvPrev','rvR','rvNext']].median().round(2).tolist())
m.to_parquet('data/earn_match.parquet')
