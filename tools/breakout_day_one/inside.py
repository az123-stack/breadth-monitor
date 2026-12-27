import two as t
from two import *
RK=None
span=lambda n:((h.rolling(n).max()/l.rolling(n).min()-1)*100/adr).values
s5=span(5);s10=span(10);a0=adr
EL0=np.isfinite(R)&(rc.values>=5)&(dv>=20)&np.isfinite(a0)&nob&good
b0=np.where(np.isfinite(a0),np.digitize(a0,BI),-1);idx0=np.arange(T)[:,None]*9+np.maximum(b0,0)
pin=(rng.rolling(5).mean()/rng.shift(5).rolling(60,min_periods=40).mean()).values<.25
c10=sh(CF,10);mx10=0
F={'c5':rcl,'c10':np.clip(c10/C-1,-1,3),'o5':rop}
VA=EL0&np.isfinite(rcl)&np.isfinite(rop)&np.isfinite(F['c10']);VA[T-11:]=False
TT=VA&(s5<=1.5);CT=VA&(s5>1.5)
# first 4% break direction
fu=np.full((T,N),9);fd=np.full((T,N),9)
for j in range(5,0,-1):
    r=sh(R,j);fu=np.where(r>=.04,j,fu);fd=np.where(r<=-.04,j,fd)
F|={'up':((fu<fd)).astype(float),'down':((fd<fu)).astype(float),'nx20':nx20.astype(float),'nx8':nx8.astype(float),'dn8':dn8.astype(float)}
BN={}
for k,x in F.items():
    s=np.bincount(idx0[CT],x[CT],T*9);n=np.bincount(idx0[CT],minlength=T*9);BN[k]=np.where(n>=5,s/np.maximum(n,1),np.nan)
cf=c
rsraw=.4*(cf/cf.shift(63)-1)+.2*(cf/cf.shift(126)-1)+.2*(cf/cf.shift(189)-1)+.2*(cf/cf.shift(252)-1)
rs=(rsraw.where(EL0).rank(axis=1,pct=True)*99).values
off=(c/h.rolling(252,min_periods=60).max()-1).values
vd0=(v.rolling(5).mean()/v.rolling(50,min_periods=20).mean()).values
tr=((c>e50)&(e50>e50.shift(10))).values
hi5=h.rolling(5).max().values;lo5=l.rolling(5).min().values;low3=(C-lo5)/(hi5-lo5)<=1/3
nr=(rng<=rng.rolling(7).min()).values|((h<=h.shift(1))&(l>=l.shift(1))).values
q=vd0<=.7;nh=off>=-.1;ld=rs>=85
B=TT&~pin
G={'tight, buyouts left in':TT,'tight':B,'very tight (1.0)':B&(s5<=1),'tight 10 days':VA&~pin&(s10<=2.5),'+ quiet volume':B&q,'+ near 52w high':B&nh,'+ RS 85+':B&ld,'+ rising 50 EMA':B&tr,'+ lower third of range':B&low3,
'quiet+high+RS+EMA':B&q&nh&ld&tr,'Anticipation (dashboard)':B&ld&nh&tr&(a0>=4)&(q|nr),'ADR 5+':B&(a0>=5),'RS85+high+ADR5+':B&(a0>=5)&nh&ld}
def st0(m,k,L=5):
    p,s=np.where(m);b=BN[k][idx0[p,s]];x=F[k][p,s];g=np.isfinite(b)&np.isfinite(x);p,x,b=p[g],x[g],b[g];d=pd.Series(x-b).groupby(p).mean()
    return len(x),x.mean()*100,b.mean()*100,np.median(x)*100,(x>0).mean()*100,d.mean()*100,nw(d.values,L)
if __name__=='__main__':
    rows=[]
    for nm,m0 in G.items():
        for a in'AB':
            m=m0&(per==a)[:,None];z=st0(m,'c5');r=dict(signal=nm,period=a,n=z[0],mean5=z[1],med5=z[3],win5=z[4],vs5=z[5],t5=z[6]);z=st0(m,'o5');r.update(open_vs5=z[5],open_t5=z[6]);z=st0(m,'c10',10);r.update(mean10=z[1],vs10=z[5],t10=z[6])
            for k in('up','down','nx20','nx8','dn8'): z=st0(m,k);r[k],r[k+'_similar']=z[1],z[2]
            rows.append(r)
    Y=pd.DataFrame(rows);pd.set_option('display.width',290);pd.set_option('display.max_columns',40);print(Y.round(2).to_string());Y.round(3).to_csv('d/inside.csv',index=False)
    # trades, one per stock per 5 sessions
    def dedupe(m):
        p,s=np.where(m);o_=np.lexsort((p,s));p,s=p[o_],s[o_];keep=[];ls=-1;lp=-9
        for i in range(len(p)):
            if s[i]!=ls or p[i]-lp>=5: keep.append(i);ls,lp=s[i],p[i]
        return p[keep],s[keep]
    def walk(p,s,e,stp,start,hold,entryday):
        ret=np.full(len(p),np.nan);dn=np.zeros(len(p),bool)
        if entryday is not None: k=L[p+start,s]<=stp;ret[k]=stp[k]/e[k]-1;dn|=k
        for j in range(1,hold+1):
            q_=np.minimum(p+start+j,T-1);oo,ll=O[q_,s],L[q_,s];g=~dn&(oo<=stp);ret[g]=oo[g]/e[g]-1;dn|=g;g=~dn&(ll<=stp);ret[g]=stp[g]/e[g]-1;dn|=g
        g=~dn;ret[g]=CF[np.minimum(p+start+hold,T-1),s][g]/e[g]-1;return np.clip(ret,-1,3),dn
    print('TRADES (after 0.2% costs)')
    for nm in('tight','+ RS 85+','quiet+high+RS+EMA','Anticipation (dashboard)','RS85+high+ADR5+'):
        p,s=dedupe(G[nm]);k=p<T-17;p,s=p[k],s[k]
        for hold in(5,10):
            r,dn=walk(p,s,C[p,s],lo5[p,s],0,hold,None);R_=(r-.002)/np.maximum((C[p,s]-lo5[p,s])/C[p,s],.3*a0[p,s]/100)
            for a in'AB': g=per[p]==a;x=r[g]-.002;print(f'{nm:26}buy close, stop range low, {hold}d {a} n {g.sum()} mean {x.mean()*100:.2f} med {np.median(x)*100:.2f} win {(x>0).mean()*100:.0f} R {R_[g].mean():.2f} stopped {dn[g].mean()*100:.0f}%')
        ent=np.zeros(len(p),int);px=np.full(len(p),np.nan)
        for j in range(1,6):
            z=(ent==0)&(H[p+j,s]>=hi5[p,s]);px[z]=np.fmax(O[p+j,s],hi5[p,s])[z];ent[z]=j
        f=ent>0;P,Q,E_=p[f],s[f],px[f];r,dn=walk(P+ent[f],Q,E_,lo5[P,Q],0,5,1);R_=(r-.002)/np.maximum((E_-lo5[P,Q])/E_,.3*a0[P,Q]/100)
        # yardstick: similar stocks' close-to-close from entry day
        for a in'AB': g=per[P]==a;x=r[g]-.002;print(f'{nm:26}buy break of range high, 5d       {a} n {g.sum()} filled {f.mean()*100:.0f}% mean {x.mean()*100:.2f} med {np.median(x)*100:.2f} win {(x>0).mean()*100:.0f} R {R_[g].mean():.2f} stopped {dn[g].mean()*100:.0f}%')
    for a in'AB':
        for lab,x in(('c5',rcl),('c10',F['c10'])): m=CT&(per==a)[:,None];print('all not-tight',a,lab,'mean %.2f win %.0f'%(x[m].mean()*100,(x[m]>0).mean()*100))
