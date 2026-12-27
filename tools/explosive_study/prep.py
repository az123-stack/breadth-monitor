import pandas as pd,numpy as np,pickle
P=pd.read_parquet('data/panel.parquet');st=pd.read_parquet('data/st.parquet');M=pickle.load(open('data/mat.pkl','rb'));mk=pd.read_parquet('data/mk.parquet')
V=M['v'].values;C=M['c'].values
key={}
for s in range(V.shape[1]):   # renamed tickers carry the same history twice: same volume on the same dates
    ok=np.where(V[:,s]>5000)[0]
    for p in ok[::25]: key.setdefault((p,float(V[p,s])),[]).append(s)
    
# compare on common dates (sampling differs between start dates, so test on fixed dates)
key={}
for p in range(5,V.shape[0],15):
    d={}
    for s in np.where(V[p]>5000)[0]: d.setdefault(float(V[p,s]),[]).append(s)
    for k in d.values():
        if len(k)>1 and len(k)<4:
            for i in range(len(k)):
                for j in range(i): key[(k[j],k[i])]=key.get((k[j],k[i]),0)+1
rank={'live':0,'mon':1,'dead':2};n=(np.isfinite(V)).sum(0);drop=set()
for (a,b),q in key.items():
    if q>=5 or q*15>=.5*min(n[a],n[b]):
        x,y=sorted((a,b),key=lambda s:(rank[st.kind[s]],-n[s]));drop.add(y)
print('dupes',len(drop),[st.t[s] for s in sorted(drop)][:80])
pickle.dump(drop,open('data/drop.pkl','wb'))
P=P[~P.s.isin(drop)]
P['date']=M['cal'].values[P.p];P=P.join(mk.drop(columns='date'),on='p')
P['hit5']=(P.up5>=.2).where(P.up5.notna()).astype('float32');P['hit42']=(P.up42>=.5).where(P.up42.notna()).astype('float32')
P['bad5']=(P.dn5<=-1/6).where(P.up5.notna()).astype('float32');P['bad42']=(P.dn42<=-1/3).where(P.up42.notna()).astype('float32')
# industry heat (today's industry tags, live names only): share of OTHER same-industry stocks up 20%+ over the past 5 / 21 days, and median 21d return
P['ind']=st.industry.values[P.s];P['sector']=st.sector.values[P.s];P['kind']=st.kind.values[P.s]
g=P[P.ind.str.len()>0].copy();g['u']=(g.r5>=.2);g['w']=(g.r21>=.3)
a=g.groupby(['p','ind']).agg(n=('u','size'),u=('u','sum'),w=('w','sum'),m=('r21','median')).reset_index()
P=P.merge(a,on=['p','ind'],how='left')
ok=P.n>=6
P['peer5']=((P.u-(P.r5>=.2))/(P.n-1)).where(ok).astype('float32');P['peer21']=((P.w-(P.r21>=.3))/(P.n-1)).where(ok).astype('float32')
P['peerm']=P.m.where(ok).astype('float32');P=P.drop(columns=['n','u','w','m'])
P=P[P.price>=5]
P.to_parquet('data/P5.parquet');Q=P[P.dv>=20];Q.to_parquet('data/Q.parquet')
for nm,x in(('5M',P),('20M',Q)): print(nm,len(x),x.s.nunique(),x[['hit5','bad5','hit42','bad42','h5','h42']].mean().round(4).to_dict())
print(Q.groupby(Q.date.dt.year)[['hit5','bad5','hit42','bad42','h42']].mean().round(4))
