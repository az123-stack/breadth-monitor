"""LOCKED on 2016-2022: next open, stop 2 ADR, exit next open after a close under the 50-day (126-session cap), only while SPY is above its 200-day."""
from gate import *
Q=load('2023-01-03','2026-12-24');S=screens(Q);A,B=int(Q.p.min()),int(Q.p.max());m=gates(Q)['SPY>200d'];rule=(0,2.,2);keep={}
for nm in S:
    if nm=='washout': continue
    T=trades(Q,S[nm]&m,rule);keep[nm]=T;z=summ(T);r,c=port(T,2.,None,A,B);print(nm,{i:round(float(j),2) for i,j in z.items()});print('   port',{i:round(float(j),1) for i,j in r.items()});print('   year',{int(y):(len(g),round(g.R.mean(),2),round(g.r.mean()*100,1)) for y,g in T.groupby(cal[T.p.values].year)})
    if nm!='range only':
        top=T.r.nlargest(max(1,len(T)//100)).sum()/T.r.sum();print('   share of total gain from best 1%% of trades %.2f'%top)
    if nm=='leader+subtheme': T.to_pickle('data/val_trades.pkl')
R=[port(keep['range only'],2.,None,A,B,seed=i)[0] for i in range(40)];print('random same-range: cagr 5/25/50/75/95',np.percentile([float(z['cagr']) for z in R],[5,25,50,75,95]).round(1),'dd',np.median([float(z['dd']) for z in R]).round(1));print('SPY',{k:round(float(v),1) for k,v in spy(A,B).items()})
# paired by month: screen minus range-only trades
for nm in('leader+subtheme','leader+peers','leader'):
    f=lambda T:T.r.clip(upper=1.5).groupby(np.asarray(cal[T.p.values].to_period('M').astype(str))).mean()
    d=(f(keep[nm])-f(keep['range only'])).dropna();print(nm,'minus same-range by month %.2f pts t %.2f n%d'%(d.mean()*100,d.mean()/d.std()*len(d)**.5,len(d)))
print('AFTER THE FACT: whole grid, leader+subtheme and leader+peers, gated')
for nm in('leader+subtheme','leader+peers'):
    for k in(1.,2.,3.):
        for x in(0,1,2,3):
            T=trades(Q,S[nm]&m,(0,k,x));z=summ(T);r,_=port(T,k,None,A,B);print(f"{nm} {k} {['42d','21ema','50sma','half20'][x]} n{z['n']} avg{z['avg']:.2f} R{z['R']:.2f} vsSPY{z['vsSPY']:.2f} t{z['t']:.2f} cagr{r['cagr']:.1f} dd{r['dd']:.1f}")
print('washout turns');H=Q[Q.adr.between(5,10)&(Q.age>=252)]
for p in turn(Q):
    h=H[H.p==p];lo=h[h.offhi<=-.3];s=sc[min(p+42,len(sc)-1)]/so[p+1]-1;print(cal[p].date(),len(h),'avg/med %.1f %.1f | beaten %.1f | RS80 %.1f | SPY %.1f | up50 %.0f%%'%(h.h42.mean()*100,h.h42.median()*100,lo.h42.mean()*100,h[h.rs>=80].h42.mean()*100,s*100,h.hit42.mean()*100))
st=pd.read_parquet('data/st.parquet');n=Q[(Q.p==B)&S['leader+subtheme']].sort_values('subrk',ascending=False);print('today spy200',Q.spy200.iloc[-1]);print(n.assign(t=n.s.map(st.t))[['t','sub','adr','price','rs','offhi','ma50','ma200','r21','dv']].round(2).to_string())
