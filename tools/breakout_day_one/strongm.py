import sys;from inside import *
U=sys.argv[1]
br=pd.DataFrame(index=cal);px=rc.values>=3;vk=(V>=1e5)&volup
u4=pd.Series(((R>=.04)&vk&px&good).sum(1));d4=pd.Series(((R<=-.04)&vk&px&good).sum(1))
def ratio(n): return (u4.rolling(n).sum()/d4.rolling(n).sum().clip(lower=1)).values
r5_,r10_=ratio(5),ratio(10)
sys.path.insert(0,'/home/user/breadth-monitor')
from breadth import metrics as MT
lq=px&(v.rolling(20,min_periods=15).mean().values>=100_000)&good;sma=c.rolling(40,min_periods=40).mean().values;ha=lq&np.isfinite(sma)
hist=pd.DataFrame({'up4':u4.values,'dn4':d4.values,'ratio5':r5_,'ratio10':r10_,'up4_avg40':u4.rolling(40).mean().values,'t2108':100*((C>sma)&ha).sum(1)/np.maximum(ha.sum(1),1),'complete':True,'nh10':np.nan,'nl10':0.,'pct_near10':0.,'spy_off_hi':-1.},index=cal);hist['nh10']=0.
tw=MT.thrust_window(hist.iloc[60:],cal)
reg=np.where((r5_>=1.5)&(r10_>=1.5),'strong',np.where(r10_<1,'weak','mixed'));reg[:60]='-'
if U=='20M':
    dbx=pd.read_csv('/home/user/breadth-monitor/data/breadth.csv',parse_dates=['date']).set_index('date').dropna(subset=['ratio5','ratio10']);j=hist.join(dbx[['ratio5','ratio10']],rsuffix='_d',how='inner')
    rd=np.where((j.ratio5_d>=1.5)&(j.ratio10_d>=1.5),'strong',np.where(j.ratio10_d<1,'weak','mixed'));rm=pd.Series(reg,index=cal).reindex(j.index).values
    print('state agrees with dashboard on %.0f%% of %d days; ratio10 corr %.2f'%((rd==rm).mean()*100,len(j),j.ratio10.corr(j.ratio10_d)))
EU=EL0 if U=='20M' else np.isfinite(R)&lq&np.isfinite(a0)&nob
RSs=(rsraw.where(EU).rank(axis=1,pct=True)*99).values
ant=EU&(RSs>=85)&nh&tr&(a0>=4)&(s5<=1.5)&(nr|(vd0<=.7))
bst=EU&b4&volup&(V>=1e5)&(lyn>=5)
def trig(p,s,hold=3,w=5):
    tp=hi5[p,s]*1.001;st=lo5[p,s];ent=np.zeros(len(p),int);e=np.full(len(p),np.nan)
    for k in range(1,w+1):
        z=(ent==0)&(H[p+k,s]>=tp);e[z]=np.fmax(tp,O[p+k,s])[z];ent[z]=k
    d=p+ent;x=np.full(len(p),np.nan);dn=ent==0;g=~dn&(L[d,s]<=st);x[g]=st[g];dn|=g
    return ride(d,s,e,st,x,dn,hold)
def ride(d,s,e,st,x,dn,hold):
    for q_ in range(1,hold+1): g=~dn&(L[d+q_,s]<=st);x[g]=np.fmin(st,O[d+q_,s])[g];dn|=g
    g=~dn;x[g]=CF[d+hold,s][g];return x,e
def res(m,kind):
    m=m.copy();m[:60]=False;m[T-9:]=False;p,s=np.where(m)
    if kind=='ant': x,e=trig(p,s);st=lo5[p,s]
    else: e=C[p,s];st=L[p,s];x,e=ride(p,s,e,st,np.full(len(p),np.nan),np.zeros(len(p),bool),3)
    k=np.isfinite(x)&(e>st);p,s,x,e,st=(z[k] for z in(p,s,x,e,st))
    RR=np.clip((x-e)/np.maximum(e-st,1e-9),-10,20);return p,s,RR,np.clip(x/e-1,-1,3)
def ctl(kind,excl):
    m=EU&(a0>=2)&~excl
    if kind=='bst': m&=(R>0)&~b4      # other up days, bought at the close
    p,s,RR,pc=res(m,kind);i=idx0[p,s];n=np.bincount(i,minlength=T*9);f=lambda x:np.where(n>=5,np.bincount(i,x,T*9)/np.maximum(n,1),np.nan);return f(RR),f(pc)
Pd={'earlier window Feb-Oct 9 2026':(cal>='2026-02-01')&(cal<='2026-10-09'),'2016-Oct 2022':per=='A','2023-2026':per=='B','2023-2025':(per=='B')&(cal<'2026-01-01')}
rows=[]
for kind,m,lab in(('ant',ant,'Anticipation'),('bst',bst,'Bursts')):
    p,s,RR,pc=res(m,kind);cr,cp=ctl(kind,m);br_,bp_=cr[idx0[p,s]],cp[idx0[p,s]]
    for w,wm in Pd.items():
        for rg in('all','strong','mixed','weak','thrust'):
            k=wm[p]&(True if rg=='all' else tw[p] if rg=='thrust' else reg[p]==rg)
            if k.sum()<20: continue
            g=k&np.isfinite(br_);dR=pd.Series((RR-br_)[g]).groupby(p[g]).mean();dp=pd.Series((pc-bp_)[g]).groupby(p[g]).mean();day=pd.Series(RR[k]).groupby(p[k]).mean()
            rows.append(dict(universe=U,setup=lab,period=w,market=rg,n=k.sum(),days=len(day),R=RR[k].mean(),R_by_day=day.mean(),R_t=nw(day.values,8),win=(RR[k]>0).mean()*100,yard_R=br_[g].mean(),vs_R=dR.mean(),vs_t=nw(dR.values,8),pct_after_cost=pc[k].mean()*100-.2,vs_pct=dp.mean()*100,vs_pct_t=nw(dp.values,8)))
    y=cal.year.values[p];k=reg[p]=='strong';print(U,lab,'strong by year R (n, vs yard R):',{int(a):(round(RR[k&(y==a)].mean(),2),int((k&(y==a)).sum()),round(np.nanmean((RR-br_)[k&(y==a)]),2)) for a in np.unique(y[k])})
Y=pd.DataFrame(rows);Y.to_csv(f'd/strong_{U}.csv',index=False);pd.set_option('display.width',250);pd.set_option('display.max_columns',30);print(Y.round(2).to_string())
f=reg=='strong';sp=(np.diff(f.astype(int))==1);print('share of days strong by period',{a:round(f[per==a].mean()*100) for a in'AB'},'spells',{a:int(sp[per[1:]==a].sum()) for a in'AB'})
if U=='dash':   # cross-check with the dashboard's own trade simulator
    from breadth import setups as SU
    m=ant.copy();m[:60]=False;m[T-9:]=False;w=[(i,x) for i,x in SU._sim_trigger(m,O,CF,H,L,hi5,lo5,3,60)];q=np.array([np.clip(x,-10,20) for i,x in w]);p,s,RR,pc=res(ant,'ant');print('dashboard simulator: n',len(q),'R %.4f'%q.mean(),'mine n',len(RR),'R %.4f'%RR.mean())
