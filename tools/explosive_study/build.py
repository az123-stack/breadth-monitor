"""bars -> matrices (date x segment) -> long panel of eligible stock-days with features + outcomes."""
import glob,json,pickle,sys
import numpy as np,pandas as pd,warnings
warnings.filterwarnings('ignore')
def load(d): return pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f'data/{d}/*.parquet'))])
E=load('etf').pivot(index='date',columns='t',values='c'); cal=E.index[E.SPY.notna()]; E=E.loc[cal]
B=load('raw'); R=pd.read_parquet('data/rawsamp.parquet');R['date']=pd.to_datetime(R.date)
B=B[B.date.isin(cal)].merge(R,on=['t','date'],how='left').sort_values(['t','date'])
pos=pd.Series(range(len(cal)),index=cal); B['p']=B.date.map(pos)
gap=(B.p-B.groupby('t').p.shift()).fillna(1)
B['f']=(B.rc/B.c);B['f']=B.groupby('t').f.ffill();B['f']=B.groupby('t').f.bfill().fillna(1);B['rc']=B.c*B.f
B['seg']=B.t+'#'+(gap>10).groupby(B.t).cumsum().astype(int).astype(str)
n=B.groupby('seg').p.transform('size'); B=B[n>=30]
M={k:B.pivot(index='p',columns='seg',values=k).reindex(range(len(cal))).astype('float32') for k in('o','h','l','c','v','vw','rc')}
o,h,l,c,v=(M[k] for k in'ohlcv')
cols=c.columns; tick=np.array([s.split('#')[0] for s in cols])
keep=dict((k[0],k[1]) for k in pickle.load(open('data/keep.pkl','rb')))
# ETF look-alikes among dead tickers
r=c.pct_change(fill_method=None); er=E.pct_change(fill_method=None).reset_index(drop=True)
drop=set()
dead=[i for i,t in enumerate(tick) if keep.get(t)=='dead']
D=r.iloc[:,dead]; best=pd.Series(0.0,index=D.columns)
Dv=D.values; N=np.isfinite(Dv)
for e in er.columns:  # bank, oil and gold stocks track their sector fund closely, so those funds need a tighter match
    x=er[e].values[:,None]; m=N&np.isfinite(x); k=m.sum(0)
    X=np.where(m,x,0);Y=np.where(m,np.clip(Dv,-.5,.5),0)
    sx=X.sum(0)/k;sy=Y.sum(0)/k
    cr=((X*Y).sum(0)/k-sx*sy)/np.sqrt(((X**2).sum(0)/k-sx**2)*((Y**2).sum(0)/k-sy**2))
    cr=np.where(k>=40,np.abs(cr)-(.06 if e in('KRE','XLF','XLE','XOP','OIH','GDX','GDXJ') else 0),0); best=np.fmax(best,pd.Series(cr,index=D.columns).fillna(0))
adr=(h/l-1).rolling(20,min_periods=15).mean()*100
medadr=adr.median()
etfl=set(best.index[best>=.88])
quiet=set(D.columns[(medadr[D.columns]<.6)]) # SPAC shells/bond funds: harmless, never eligible by moves but they dilute base
print('dead etf-like',len(etfl),sorted(etfl)[:60]); drop=etfl|quiet
C=[x for x in cols if x not in drop]
o,h,l,c,v,rc,vw=(M[k][C] for k in('o','h','l','c','v','rc','vw')); adr=adr[C]; del M,B,R
tick=np.array([s.split('#')[0] for s in C])
T=len(cal)
class Put(dict):
    def __setitem__(self,k,x):
        P[k]=x.reindex(columns=C).values[idx].astype('float32')
fv=c.apply(lambda s:s.first_valid_index()); age=pd.DataFrame(np.arange(T)[:,None]-fv.values[None,:],columns=C,index=c.index)
dv20=(vw*v).rolling(20,min_periods=15).mean()/1e6
el=(rc>=3)&(dv20>=5)&(age>=21)&(adr>=1.0)&c.notna()&(c.rolling(20).count()>=18)
idx=np.where(el.values)
P=pd.DataFrame({'p':idx[0].astype('int32'),'s':idx[1].astype('int32')}); print(len(P),flush=True)
F=Put()
F['dv']=dv20 #dv.rolling(20,min_periods=15).mean()/1e6
F['price']=rc; F['adr']=adr
r1=c/c.shift(1)-1
for k in(1,5,10,21,63,126,252): F[f'r{k}']=(c/c.shift(k)-1)
F['r252x21']=c.shift(21)/c.shift(252)-1
hi252=h.rolling(252,min_periods=60).max(); lo252=l.rolling(252,min_periods=60).min()
F['offhi']=c/hi252-1; F['offlo']=c/lo252-1
for k in(10,21,50,200): F[f'ma{k}']=c/c.rolling(k,min_periods=k).mean()-1
F['ma50slope']=c.rolling(50).mean().pct_change(10,fill_method=None)
F['rng10']=(h.rolling(10).max()/l.rolling(10).min()-1)*100/adr
F['rng5']=(h.rolling(5).max()/l.rolling(5).min()-1)*100/adr
F['adr5_60']=(h/l-1).rolling(5).mean()/(h/l-1).rolling(60,min_periods=40).mean()
v50=v.rolling(50,min_periods=20).mean().shift(1)
F['rv1']=v/v50; F['rv5']=v.rolling(5).mean()/v50.shift(4); F['rv20_120']=v.rolling(20).mean()/v.rolling(120,min_periods=60).mean()
F['maxrv10']=(v/v50).rolling(10).max(); 
g=o/c.shift(1)-1
F['gap1']=g; F['maxgap10']=g.rolling(10).max(); F['maxgap63']=g.rolling(63,min_periods=20).max()
epd=((g>=.08)&(v/v50>=3)); F['ep10']=epd.rolling(10).max(); F['ep63']=epd.rolling(63,min_periods=20).max()
F['clv']=(c-l)/(h-l).replace(0,np.nan)
F['r1adr']=r1*100/adr.shift(1)
up=(c/c.shift(5)-1)>=.2
F['n20_252']=(up&~up.shift(1,fill_value=False)).rolling(252,min_periods=20).sum()
F['age']=age.mask(pd.DataFrame(np.broadcast_to(fv.values<=5,age.shape),index=age.index,columns=age.columns),9999)
F['udvol']=(v.where(r1>0,0).rolling(20).sum()/v.where(r1<0,0).rolling(20).sum())
# outcomes: enter next open; peak close and trough close inside window; plain hold return. Stocks that stop trading: last price carried
cf=c.ffill(limit=60); en=o.shift(-1)
def fwd(H):
    mx=cf[::-1].rolling(H,min_periods=1).max()[::-1].shift(-1); mn=cf[::-1].rolling(H,min_periods=1).min()[::-1].shift(-1)
    return mx,mn,cf.shift(-H)
mx5,mn5,e5=fwd(5); mx42,mn42,e42=fwd(42)
for k,x in {'up5':mx5/c-1,'dn5':mn5/c-1,'h5':e5/en-1,'upo5':mx5/en-1,'g1':en/c-1}.items(): F[k]=x
for k,x in {'up42':mx42/c-1,'dn42':mn42/c-1,'h42':e42/en-1,'upo42':mx42/en-1}.items(): F[k]=x
P.loc[P.p>=T-5,['up5','dn5','h5','upo5']]=np.nan; P.loc[P.p>=T-42,['up42','dn42','h42','upo42']]=np.nan
P['rsraw']=(.4*P.r63+.2*P.r126.fillna(P.r63)+.4*P.r252.fillna(P.r63))
liq=P.dv>=20
for a,b in(('rs','rsraw'),('rs21','r21')): P[a]=(P.groupby('p')[b].rank(pct=True)*99).astype('float32')
# market state, all from universe closes
cc=c.where(el)
mk=pd.DataFrame({'date':cal})
spy=E.SPY.reset_index(drop=True); iwm=E.IWM.reset_index(drop=True)
mk['spy50']=spy/spy.rolling(50).mean()-1; mk['spy200']=spy/spy.rolling(200).mean()-1; mk['spy_dd']=spy/spy.rolling(252,min_periods=60).max()-1
mk['spy21']=spy.pct_change(21); mk['iwm21']=iwm.pct_change(21); mk['spyvol']=spy.pct_change().rolling(20).std()*np.sqrt(252)*100
a40=(c>c.rolling(40).mean()).where(el); mk['t2108']=a40.mean(axis=1)*100
u4=((r1>=.04)&(v>v.shift(1))&el).sum(axis=1); d4=((r1<=-.04)&(v>v.shift(1))&el).sum(axis=1)
mk['ratio10']=u4.rolling(10).sum()/d4.rolling(10).sum(); mk['n20']=(up&el).sum(axis=1)/el.sum(axis=1)*100; mk['nel']=el.sum(axis=1)
info={}
for e in('nasdaq','nyse','amex'):
    for x in json.load(open(f'data/{e}.json')): info[x['symbol'].strip()]=(x['name'],x['sector'],x['industry'],x['country'])
st=pd.DataFrame({'seg':C,'t':tick,'kind':[keep.get(t) for t in tick]})
for i,k in enumerate(('name','sector','industry','country')): st[k]=[info.get(t,('',)*4)[i] if keep.get(t)!='dead' else '' for t in tick]
P.to_parquet('data/panel.parquet'); mk.to_parquet('data/mk.parquet'); st.to_parquet('data/st.parquet')
pickle.dump(dict(o=o.astype('float32'),h=h.astype('float32'),l=l.astype('float32'),c=c.astype('float32'),v=v.astype('float32'),rc=rc.astype('float32'),cal=cal),open('data/mat.pkl','wb'))
print(P.shape,(P.dv>=20).sum(),P.memory_usage().sum()/1e9); print(st.kind.value_counts())
