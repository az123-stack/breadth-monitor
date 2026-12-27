import two as t
from two import *
X=pd.read_parquet('d/moves1.parquet')
# day-by-day: day one vs later days of the same moves (2+ day moves)
Z=X[X.n>=2];A=[];Bn=[]
for s,a,b in zip(Z.s,Z.L,Z.hit):
    for d in range(a+1,b+1): (A if d==a+1 else Bn).append((d,s))
for nm,q in(('day one',A),('later days',Bn)):
    p,s=np.array(q).T;print(nm,len(p),{k:round(x[p,s].mean()*100,1) for k,x in dict(up4=b4,volup=volup,wide=wide,top=top).items()},'median gain %.1f'%(np.median(R[p,s])*100))
ld=[int(np.nanargmax(R[a+1:b+1,s]))+1 for s,a,b in zip(Z.s,Z.L,Z.hit)];k=Z.n.values
print('biggest day is day one %.1f%%, even split %.1f%%, last day %.1f%%'%((np.array(ld)==1).mean()*100,(1/k).mean()*100,(np.array(ld)==k).mean()*100))
print('max daily gain in move: min %.4f'%min(R[a+1:b+1,s].max() for s,a,b in zip(X.s,X.L,X.hit)),'exact any4',X.any4.mean(),'d4 or day2 within first two',(X.pos<=2).mean())
for y,g in X.groupby(cal[X.L.values].year): print(y,len(g),'%.0f / shuffled %.0f'%(g.d4.mean()*100,g.rnd.mean()*100),end=' | ')
print()
rng_=np.random.default_rng(1)
for i in rng_.choice(len(X),6,replace=False): r=X.iloc[i];print(r.t,cal[int(r.L)].date(),np.round(R[int(r.L)+1:int(r.hit)+1,int(r.s)]*100,1),'close',np.round(C[int(r.L):int(r.hit)+1,int(r.s)],2),'d4',r.d4,'rnd',round(r.rnd,2))
# market backdrop, post hoc
mk=pd.read_parquet('d/mk.parquet');m50=(mk.spy50.values>0);m200=(mk.spy200.values>0)
u4=(b4&EL).sum(1);d4=((R<=-.04)&EL).sum(1);rat=pd.Series(u4).rolling(10).sum()/pd.Series(d4).rolling(10).sum();strong=(rat>=1.5).values;weak=(rat<=.75).values
def g2(nm,m):
    for a in'AB':
        q=stat(m&(per==a)[:,None],rcl,'rcl');print(f'{nm:30}{a} n {q[0]:6} mean {q[1]:.2f} med {q[2]:.2f} win {q[3]:.0f} vs similar {q[4]:.2f} by-day {q[5]:.2f} t {q[6]:.1f}')
print('BEFORE COSTS')
sg=S['4%+ on higher volume'];ly=S['2LYNCH 5+ of 6']
for nm in S: g2(nm,S[nm])
print('POST HOC backdrop')
for nm,w in(('SPY>50d',m50),('SPY<50d',~m50),('SPY>200d',m200),('10d 4% ratio>=1.5',strong),('ratio<=.75',weak)): g2('vol4 '+nm,sg&w[:,None]);g2('2L '+nm,ly&w[:,None])
hi=(c/c.shift(63)-1);rk=hi.where(EL).rank(axis=1,pct=True).shift(1).values;off=(c/h.rolling(252,min_periods=60).max()-1).shift(1).values
g2("leaders top10% 3mo within 10% hi",sg&(rk>=.9)&(off>=-.1))
# wider universe
EL2=np.isfinite(R)&(p1>=3)&(d1>=2)&(d1<20)&np.isfinite(a1)&nob&good&np.isfinite(rcl);EL2[T-6:]=False
C2=EL2&~b4;s_=np.bincount(idx[C2],rcl[C2],T*9);n_=np.bincount(idx[C2],minlength=T*9);bench['sm']=np.where(n_>=5,s_/np.maximum(n_,1),np.nan)
for nm,m in(('small vol4',b4&volup&(V>=1e5)&EL2),('small 2LYNCH5',b4&volup&(V>=1e5)&EL2&(lyn>=5))):
    for a in'AB': print(nm,a,np.round(stat(m&(per==a)[:,None],rcl,'sm'),2),'own20 %.1f next20 %.1f'%(own20[m&(per==a)[:,None]].mean()*100,nx20[m&(per==a)[:,None]].mean()*100))
E2=pd.read_parquet('d/events.parquet');E2=E2[(E2.grp=='fast')&(E2.price>=3)&(E2.dv>=2)&(E2.dv<20)&~E2.s.isin(drop)];r=R[E2.L+1,E2.s];print('small moves',len(E2),'day one 4%%+ %.1f'%(np.nanmean(r>=.04)*100))
