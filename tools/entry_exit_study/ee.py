"""Entries and exits on the leader pool. Rules fixed in test-plan.md. Daily bars, plus 5-minute bars on entry days for the opening range."""
import numpy as np,pandas as pd,os,sys
from numba import njit
from bt import O,H,L,C,cdf,cal,last,s50,e21,COST,screens,load,so,sc
hh5=np.asarray(pd.DataFrame(H).rolling(5).max());ll5=np.asarray(pd.DataFrame(L).rolling(5).min())
adrM=np.asarray((pd.DataFrame(H)/pd.DataFrame(L)-1).rolling(20,min_periods=15).mean())
tight=(hh5/ll5-1)<=1.5*adrM
SPLIT=pd.Timestamp('2022-10-31')
@njit
def exit_(e,s,px,adr,st,ex,par,cap,dl,dc,O,H,L,C,s50,last):
    """dl: low of the entry day after the fill (nan = use the whole day). ex 0 50-day close, 1 trail par ADR from highest close,
    2 trail par % from highest close, 3 target px*(1+par) else 50-day, 4 time only"""
    n=O.shape[0];lt=last[s];hc=px
    for k in range(e,n):
        if k>lt: return lt,C[lt,s]
        if not np.isfinite(C[k,s]): continue
        lo=dl if (k==e and np.isfinite(dl)) else L[k,s]
        if k>e and O[k,s]<=st: return k,O[k,s]
        if lo<=st: return k,st                       # stop first when stop and target share a day
        if ex==3 and k>e and H[k,s]>=px*(1+par): return k,max(O[k,s],px*(1+par))
        c=C[k,s];hc=max(hc,c);out=False
        if ex in(0,3): out=k>e and c<s50[k,s]
        elif ex==1: out=c<hc*(1-par*adr)
        elif ex==2: out=c<hc*(1-par)
        if out:
            if k+1<=lt and np.isfinite(O[k+1,s]): return k+1,O[k+1,s]
            return k,c
        if k-e>=cap: return k,c
    return -1,0.
def signals(Q,m):
    q=Q[m].sort_values(['s','p']);d=q.groupby('s').p.diff();q=q[d.isna()|(d>1)]
    return q[['p','s','adr','rs']].assign(adr=lambda x:x.adr/100).sort_values(['p','rs'],ascending=[True,False]).reset_index(drop=True)
def e_open(g): 
    e=g.p.values+1;ok=(e<=last[g.s])&(e<len(cal));g=g[ok].copy();g['e']=g.p+1;g['px']=O[g.e,g.s];g['dl']=np.nan;g['stop2']=np.nan;return g[np.isfinite(g.px)]
def e_base(g):
    R=[]
    for i,(p,s) in enumerate(zip(g.p,g.s)):
        lt=min(last[s],len(cal)-1);t=next((k for k in range(p,min(p+21,lt+1)) if tight[k,s]),None)
        if t is None: continue
        lv=hh5[t,s]
        for k in range(t+1,min(t+6,lt+1)):
            if H[k,s]>lv: R.append((i,k,max(O[k,s],lv),ll5[t,s]));break
    r=pd.DataFrame(R,columns='i e px stop2'.split()).set_index('i');x=g.join(r,how='inner');x['dl']=np.nan
    # daily bars can't order prices inside the entry day: a fill above the open uses the close as the day's later low
    fo=O[x.e,x.s]>=x.px;x['dl']=np.where(fo,np.nan,C[x.e,x.s]);return x
def e_orb(g,B):
    """B: per (e,s) fills from 5-minute bars: px, dl (low after fill), lod (low before fill). Keeps the first of the 5 sessions that fired."""
    R=[]
    for i,(p,s) in enumerate(zip(g.p,g.s)):
        for k in range(p+1,p+6):
            b=B.get((k,s))
            if b is not None: R.append((i,k,*b));break
    r=pd.DataFrame(R,columns='i e px dl stop2'.split()).set_index('i');return g.join(r,how='inner')
def run(x,ex=0,par=0.,cap=126,own=False,busy=True):
    out=[];bz={}
    for t in x.sort_values(['e','rs'],ascending=[True,False]).itertuples():
        if busy and bz.get(t.s,-1)>=t.e: continue
        if t.px>C[t.p,t.s]*(1+1.5*t.adr) and not own is None and t.e==t.p+1: continue
        risk=2*t.adr
        if own: risk=min(max(1-t.stop2/t.px,.5*t.adr),2*t.adr)
        xk,xp=exit_(t.e,t.s,t.px,t.adr,t.px*(1-risk),ex,par,cap,t.dl,0.,O,H,L,C,s50,last)
        if xk<0: continue
        bz[t.s]=xk;r=xp/t.px-1-2*COST;out.append((t.Index,t.p,t.s,t.e,xk,t.px,r,r/risk,risk,t.adr,t.rs))
    return pd.DataFrame(out,columns='sig p s e x px r R risk adr rs'.split())
def stats(T):
    b=np.array([sc[x]/so[e]-1 for e,x in zip(T.e,T.x)]);q=T.r.sort_values(ascending=False);k=max(1,round(len(T)*.01))
    return dict(n=len(T),avg=T.r.mean()*100,med=T.r.median()*100,win=(T.r>0).mean()*100,R=T.R.mean(),vsSPY=(T.r-b).mean()*100,days=(T.x-T.e).mean(),worst=T.r.min()*100,no_top1=q.iloc[k:].mean()*100,top1_share=q.iloc[:k].sum()/T.r.sum()*100)
def paired(T,B,col='R'):
    """month-paired difference against another rule, months of the signal"""
    f=lambda z:z.groupby(cal[z.p.values].to_period('M'))[col].mean();d=(f(T)-f(B)).dropna();h=len(d)//2
    return dict(d=T[col].mean()-B[col].mean(),t=d.mean()/d.std()*len(d)**.5,h1=d.iloc[:h].mean(),h2=d.iloc[h:].mean())
CF=cdf.ffill().values.astype('f8')
def port(T,a,b,seed):
    T=T.assign(w=np.minimum(.15,.01/T.risk),z=np.random.default_rng(seed).random(len(T))).sort_values(['e','z']);by=dict(list(T.groupby('e')));cash=eq=1.;pos=[];cur=[];n=0
    for k in range(a,b+1):
        if k in by:
            for t in by[k].itertuples():
                z=eq*t.w
                if cash>=z: pos.append((t.s,t.x,z,t.px,t.r));cash-=z;n+=1
        keep=[];v=0.
        for q in pos:
            if q[1]<=k: cash+=q[2]*(1+q[4])
            else: keep.append(q);v+=q[2]*CF[k,q[0]]/q[3]
        pos=keep;eq=cash+v;cur.append(eq)
    c=np.array(cur);return (c[-1]**(252/(b-a))-1)*100,(c/np.maximum.accumulate(c)-1).min()*100,n
def ports(T,a,b,k=20):
    z=np.array([port(T,a,b,i) for i in range(k)]);return dict(cagr=np.median(z[:,0]),lo=z[:,0].min(),hi=z[:,0].max(),dd=np.median(z[:,1]),taken=np.median(z[:,2]))
