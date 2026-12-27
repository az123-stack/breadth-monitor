"""Portfolio test: 1% of equity at risk per trade, max 15% per position, no leverage; strongest RS first on busy days."""
import sys,numpy as np,pandas as pd
from bt import *
CF=cdf.ffill().values.astype('f8')
def port(T,stopk,adrs,a,b,seed=None):
    T=T.copy();T['w']=np.minimum(.15,.01/(stopk*T.adr/100))
    if seed is not None: T['rank']=np.random.default_rng(seed).random(len(T))
    T=T.sort_values(['e','rank'],ascending=[True,False]);by={e:g for e,g in T.groupby('e')};eq=1.;cash=1.;pos=[];cur=[];n=0
    for k in range(a,b+1):
        if k in by:
            for t in by[k].itertuples():
                size=eq*t.w
                if cash>=size: 
                    pos.append((t.s,t.x,size,t.px,t.r));cash-=size;n+=1
        keep=[];val=0
        for s,x,z,px,r in pos:
            if x<=k: cash+=z*(1+r)
            else: keep.append((s,x,z,px,r));val+=z*CF[k,s]/px
        pos=keep;eq=cash+val;cur.append(eq)
    c=np.array(cur);dd=(c/np.maximum.accumulate(c)-1).min();y=(b-a)/252;return dict(cagr=(c[-1]**(1/y)-1)*100,dd=dd*100,mar=(c[-1]**(1/y)-1)/-dd,taken=n),c
def trades(Q,m,rule,samp=None):
    g=sig(Q,m,samp=samp);T=run(g,*rule);ad=dict(((p,s),a) for p,s,a,_ in g);T['adr']=[ad[(p,s)] for p,s in zip(T.p,T.s)]
    T['px']=[O[e,s] if rule[0]==0 else np.nan for e,s in zip(T.e,T.s)];return T
def spy(a,b): c=sc[a:b+1]/sc[a];dd=(c/np.maximum.accumulate(c)-1).min();return dict(cagr=(c[-1]**(252/(b-a))-1)*100,dd=dd*100)
def turn(Q):  # washout ended: T2108 back above 30 within 15 sessions of a washout day; buy high-range stocks that fell 20%+ from ... below their 50-day
    d=Q.groupby('p').agg(t=('t2108','first'),dd=('spy_dd','first'));w=((d.t<=20)).rolling(15).max()==1;on=w&(d.t>30)&(d.t.shift(1)<=30)
    out=[];lastd=-99
    for p in d.index[on]:
        if p-lastd>42: out.append(p);lastd=p
    return out
if __name__=='__main__':
    ph=sys.argv[1];a,b=('2016-04-01','2022-10-31') if ph=='disc' else ('2023-01-03','2026-12-24');Q=load(a,b);S=screens(Q);A,Bb=int(Q.p.min()),int(Q.p.max())
    if ph=='disc':   # trades entered in discovery may close up to 126 sessions later; nothing after 2022-12 is used
        Bb=int(np.searchsorted(cal,pd.Timestamp('2022-12-30')))
        for nm in('leader+subtheme','leader+peers','leader'):
            for k in(1.,1.5,2.,3.):
                for x in(0,2): 
                    T=trades(Q,S[nm],(0,k,x));r,c=port(T[T.x<=Bb],k,None,A,Bb);print(nm,k,['42d','','50sma'][x],{i:round(j,2) for i,j in r.items()})
        print('SPY',spy(A,Bb))
    else:
        rule=(0,float(sys.argv[2]),int(sys.argv[3]));print('RULE',rule)
        for nm in S:
            T=trades(Q,S[nm],rule,samp=40000 if nm=='range only' else None);print(nm,{i:round(j,2) for i,j in summ(T).items()});r,c=port(T,rule[1],None,A,Bb);print('   portfolio',{i:round(j,2) for i,j in r.items()})
            if nm=='range only': 
                R=[port(T,rule[1],None,A,Bb,seed=i)[0] for i in range(30)];print('   30 random orders: cagr quartiles',np.percentile([z['cagr'] for z in R],[5,25,50,75,95]).round(1),'dd med',np.median([z['dd'] for z in R]).round(1))
            print('   by year R/n/vsavg',{y:(round(g.R.mean(),2),len(g),round(g.r.mean()*100,1)) for y,g in T.groupby(cal[T.p.values].year)})
        print('SPY',spy(A,Bb))
    print('washout turns');H=Q[Q.adr.between(5,10)&(Q.age>=252)]
    for p in turn(Q):
        h=H[H.p==p];lo=h[h.offhi<=-.3];s=sc[min(p+42,len(sc)-1)]/so[p+1]-1
        print(cal[p].date(),'n',len(h),'all avg/med %.1f %.1f'%(h.h42.mean()*100,h.h42.median()*100),'beaten 30%%+ off high n%d %.1f %.1f'%(len(lo),lo.h42.mean()*100,lo.h42.median()*100),'RS80+ %.1f'%(h[h.rs>=80].h42.mean()*100),'SPY %.1f'%(s*100),'up50 %.0f%%'%(h.hit42.mean()*100))
