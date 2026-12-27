"""Screens -> trades. Rules chosen on DISC only; VAL run once with the chosen rule."""
import pandas as pd,numpy as np,pickle,sys
from numba import njit
from lock import get
COST=.0015  # each side
M=pickle.load(open('data/mat.pkl','rb'));cal=M['cal'];O,H,L=(M[k].values.astype('f8') for k in'ohl');cdf=M['c'];C=cdf.values.astype('f8')
e10=cdf.ewm(span=10,min_periods=10).mean().values.astype('f8');e21=cdf.ewm(span=21,min_periods=21).mean().values.astype('f8');s50=cdf.rolling(50).mean().values.astype('f8')
hh5=M['h'].rolling(5).max().values.astype('f8');last=np.array([np.where(np.isfinite(C[:,j]))[0][-1] for j in range(C.shape[1])])
@njit
def trade(p,s,adr,entry,stopk,ex,O,H,L,C,e21,s50,hh5,last,cost,cap):
    # entry 0 next open; 1 buy-stop over the 5-day high, good for 5 sessions. returns entry idx, exit idx, net return, R, hit50
    n=O.shape[0];lt=last[s];e=-1;px=0.
    if entry==0:
        if p+1<=lt and np.isfinite(O[p+1,s]): e=p+1;px=O[e,s]
    else:
        lvl=hh5[p,s]
        for k in range(p+1,min(p+6,lt+1)):
            if not np.isfinite(O[k,s]): continue
            if H[k,s]>lvl: 
                e=k;px=max(O[k,s],lvl);break
    if e<0: return -1,-1,0.,0.
    if px>C[p,s]*(1+1.5*adr): return -1,-1,0.,0.   # gapped away: skip
    risk=stopk*adr;st=px*(1-risk);half=0.;frac=1.;x=-1;xp=0.
    for k in range(e,n):
        if k>lt: x=lt;xp=C[lt,s];break
        if not np.isfinite(C[k,s]): continue
        if k>e and O[k,s]<=st: x=k;xp=O[k,s];break
        # on the entry day only a close under the stop counts for a breakout fill, the order of prices inside the day is unknown
        if (k>e or entry==0) and L[k,s]<=st: x=k;xp=st;break
        if k==e and entry==1 and C[k,s]<=st: x=k;xp=C[k,s];break
        if ex==3 and frac==1. and H[k,s]>=px*1.2 and k>e: half=.5*(max(O[k,s],px*1.2)/px-1);frac=.5
        ln=e21[k,s] if ex in(1,3) else s50[k,s]
        if ex in(1,2,3) and k>e and C[k,s]<ln:
            if k+1<=lt and np.isfinite(O[k+1,s]): x=k+1;xp=O[k+1,s]
            else: x=k;xp=C[k,s]
            break
        if k-e>=cap: x=k;xp=C[k,s];break
    if x<0: return -2,-1,0.,0.  # still open at the end of the data
    r=half+frac*(xp/px-1)-2*cost
    return e,x,r,r/risk
def run(sig,entry,stopk,ex,cap=None):
    cap=cap or(42 if ex==0 else 126);out=[];busy={}
    for p,s,a,k in sig:
        if busy.get(s,-1)>=p: continue
        e,x,r,R=trade(p,s,a/100,entry,stopk,ex,O,H,L,C,e21,s50,hh5,last,COST,cap)
        if e<0: continue
        busy[s]=x;out.append((p,s,e,x,r,R,k))
    return pd.DataFrame(out,columns='p s e x r R rank'.split())
def screens(Q):
    W=(Q.t2108<=20)|(Q.spy_dd<=-.15);a=Q.adr.between(5,10)
    ns=(Q.ma50<=.5)&(Q.r21<=.5)&(Q.rv1<2)&(Q.ep10!=1)&(Q.age>=252)
    lead=a&ns&(Q.rs>=80)&(Q.offhi>=-.2)&(Q.ma200>=.3)
    return {'leader+subtheme':lead&(Q.subrk>=.67),'leader+peers':lead&(Q.prk>=.67),'leader':lead,'washout':a&W&(Q.r21<=-.2)&(Q.age>=252),'range only':a}
def sig(Q,m,gap=10,samp=None):
    q=Q[m].sort_values(['s','p']);d=q.groupby('s').p.diff();q=q[(d.isna())|(d>1)]  # day it (re)joins the list
    if samp: q=q.sample(min(samp,len(q)),random_state=1)
    q=q.sort_values(['p','rs'],ascending=[True,False]);return list(zip(q.p.values,q.s.values,q.adr.values.astype('f8'),q.rs.values))
SPY=pd.read_parquet('data/etf/0000000.parquet').query("t=='SPY'").set_index('date').reindex(cal);so,sc=SPY.o.values,SPY.c.values
def summ(T):
    if not len(T): return {}
    b=np.array([sc[x]/so[e]-1 for e,x in zip(T.e,T.x)]);mon=cal[T.p.values].to_period('M');w=T.r.clip(upper=1.5)
    mm=(w-b).groupby(np.asarray(mon.astype(str))).mean();tt=mm.mean()/mm.std()*len(mm)**.5
    return dict(n=len(T),avg=T.r.mean()*100,med=T.r.median()*100,win=(T.r>0).mean()*100,vsSPY=(T.r-b).mean()*100,t=tt,R=T.R.mean(),big=(T.r>=.5).mean()*100,worst=T.r.min()*100,days=(T.x-T.e).mean(),pf=T.r[T.r>0].sum()/-T.r[T.r<0].sum())
def load(a,b):
    Q=get(a,b);N=pd.read_parquet('data/peer.parquet').sort_values('p')
    Q=pd.merge_asof(Q.sort_values('p'),N[['p','s','prk']].astype({'p':'int32','s':'int32'}),on='p',by='s',tolerance=12);return Q
if __name__=='__main__':
    pd.set_option('display.width',220);Q=load('2016-04-01','2022-10-31');S=screens(Q);print({k:(int(m.sum()),len(sig(Q,m))) for k,m in S.items()})
    G=[(e,k,x) for e in(0,1) for k in(1.,1.5,2.,3.) for x in(0,1,2,3)]
    for nm in S:
        g=sig(Q,S[nm],samp=40000 if nm=='range only' else None)
        D=pd.DataFrame([dict(entry=['open','5dhi'][e],stop=k,exit=['42d','21ema','50sma','half20+21'][x],**summ(run(g,e,k,x))) for e,k,x in G]);print(nm);print(D.round(2).to_string());D.to_parquet(f'data/grid_{nm.replace(" ","_")}.parquet')
