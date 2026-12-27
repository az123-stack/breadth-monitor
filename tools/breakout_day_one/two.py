from one import *
CF=c.ffill(limit=60).values;K=5
def fwd(a): return np.vstack([a[1:],np.full((1,N),np.nan)])
mx=pd.DataFrame(CF)[::-1].rolling(K,min_periods=1).max()[::-1].shift(-1).values   # max close next 5
def sh(a,k): 
    z=np.full((T,N),np.nan);z[:T-k]=a[k:];return z
c5=sh(CF,5);o1=sh(O,1)
rcl=np.clip(c5/C-1,-1,3);rop=np.clip(c5/o1-1,-1,3)
PC=c.ffill(limit=3).shift(1).values
mx4=np.fmax(pd.DataFrame(CF)[::-1].rolling(4,min_periods=1).max()[::-1].shift(-1).values,C)
own20=mx4/PC-1>=.2;nx20=mx/C-1>=.2;nx8=mx/C-1>=.08
dn8=pd.DataFrame(CF)[::-1].rolling(K,min_periods=1).min()[::-1].shift(-1).values/C-1<=-.08
VAL=EL&np.isfinite(rcl)&np.isfinite(rop)&np.isfinite(PC);VAL[T-6:]=False
CTL=VAL&~b4
bench={}
D={'rcl':rcl,'rop':rop,'own20':own20.astype(float),'nx20':nx20.astype(float),'nx8':nx8.astype(float),'dn8':dn8.astype(float)}
idx=(np.arange(T)[:,None]*9+np.maximum(band,0))
for k,x in D.items():
    s=np.bincount(idx[CTL],x[CTL],T*9);n=np.bincount(idx[CTL],minlength=T*9);bench[k]=np.where(n>=5,s/np.maximum(n,1),np.nan)
# setup conditions
r5=pd.DataFrame(PC).values/c.ffill(limit=3).shift(6).values-1
up=R>0;two=np.vstack([np.zeros((2,N),bool),up[1:-1]&up[:-2]])
sig=b4&volup&(V>=1e5)&VAL
first=~(pd.DataFrame(b4).shift(1).rolling(20,min_periods=1).max().fillna(0).values>0)
e20=c.ewm(span=20,min_periods=20).mean();e50=c.ewm(span=50,min_periods=50).mean()
Lc=((c.shift(1)>e20.shift(1))&(e20.shift(1)>e20.shift(6))&(e20.shift(1)>e50.shift(1))).values
bb=pd.DataFrame(b4&volup);Y=(bb.shift(1).rolling(20,min_periods=1).sum()<=1).values
Nn=(rng.shift(1).values*100<a1)|(np.vstack([np.zeros((1,N),bool),R[:-1]<0]))
t5=((h.rolling(5).max()/l.rolling(5).min()-1)*100/adr).shift(1).values
vd=(v.rolling(5).mean()/v.rolling(50,min_periods=20).mean()).shift(1).values
Cc=(t5<=2.5)&(vd<=1);lyn=(~two).astype(int)+Lc+Y+Nn+Cc+top
notx=(~two)&(r5<.10)
big=R*100>=1.5*a1
S={'any 4%+ close (no volume rule)':b4&VAL,'4%+ on higher volume':sig,'+ wide bar':sig&wide,'+ close near high':sig&top,'+ not extended':sig&notx,'+ first in 20 days':sig&first,
'all four':sig&wide&top&notx&first,'2LYNCH 5+ of 6':sig&(lyn>=5),'gain 1.5x own range+':sig&big,'high range (ADR 5+)':sig&(a1>=5),'low range (ADR<5)':sig&(a1<5),'extended (inverse)':sig&~notx,'weak close (inverse)':sig&~top}
cost=.002
def nw(x,L=5):
    x=x-0;n=len(x);m=x.mean();e=x-m;g=(e@e)/n
    for j in range(1,L+1): g+=2*(1-j/(L+1))*(e[j:]@e[:-j])/n
    return m/np.sqrt(g/n)
def stat(mask,ret,bk):
    p,s=np.where(mask);b=bench[bk][idx[p,s]];x=ret[p,s];k=np.isfinite(b)&np.isfinite(x);p,x,b=p[k],x[k],b[k];ex=x-b
    d=pd.Series(ex).groupby(p).mean();return len(x),x.mean()*100,np.median(x)*100,(x>0).mean()*100,ex.mean()*100,d.mean()*100,nw(d.values)
def main():
    global rows
    rows=[]
    for nm,m0 in S.items():
        for a in'AB':
            m=m0&(per==a)[:,None];r=dict(signal=nm,period=a)
            for k in('own20','nx20','nx8','dn8'): p,s=np.where(m);b=bench[k][idx[p,s]];g=np.isfinite(b);r[k]=D[k][p,s][g].mean()*100;r[k+'_c']=b[g].mean()*100
            n,mean,med,win,ex,exd,t=stat(m,rcl-cost,'rcl');z=stat(m,rcl,'rcl');r.update(gross_mean=z[1],gross_ex_day=z[5],gross_t=z[6]);r.update(n=n,mean=mean,med=med,win=win,ex=ex,ex_day=exd,t=t)
            q=stat(m,rop-cost,'rop');r.update(open_mean=q[1],open_ex=q[4],open_t=q[6])
            rows.append(r)
    X=pd.DataFrame(rows);pd.set_option('display.width',300);pd.set_option('display.max_columns',50);print(X.round(2).to_string());X.round(3).to_csv('d/after.csv',index=False)
    # recall/precision of day one: share of moves whose day one was a full signal is in one.py
    # stop at breakout-day low
    def stopped(mask):
        p,s=np.where(mask);e=C[p,s];st=L[p,s];ret=np.full(len(p),np.nan);done=np.zeros(len(p),bool)
        for j in range(1,6):
            oo,ll=O[p+j,s],L[p+j,s];g=~done&(oo<=st);ret[g]=oo[g]/e[g]-1;done|=g;g=~done&(ll<=st);ret[g]=st[g]/e[g]-1;done|=g
        g=~done;ret[g]=CF[p+5,s][g]/e[g]-1;z=np.full((T,N),np.nan);z[p,s]=np.clip(ret,-1,3);return z,done.mean()
    print('STOP at day low')
    for nm in('4%+ on higher volume','all four','2LYNCH 5+ of 6'):
        z,dn=stopped(S[nm])
        for a in'AB': print(nm,a,'stopped %.0f%%'%(dn*100),np.round(stat(S[nm]&(per==a)[:,None],z-cost,'rcl'),2))
    print('EARLY entry at +4% cross (all that touch)')
    tr=VAL&(H>=1.04*PC);en=np.fmax(O,1.04*PC);x4=sh(CF,4);r_=np.clip(x4/en-1,-1,3)-cost;sd=np.clip(C/en-1,-1,3)
    for nm,m in(('all touches',tr),('opened under +4%',tr&(O<1.04*PC)),('not extended+first',tr&notx&first)):
        for a in'AB':
            k=m&(per==a)[:,None]&np.isfinite(r_);x=r_[k];p=np.where(k)[0];spy=0
            print(nm,a,len(x),'mean %.2f med %.2f win %.0f | same-day P/L %.2f | closed 4%%+ %.0f%% | t(raw) %.1f'%(x.mean()*100,np.median(x)*100,(x>0).mean()*100,sd[k].mean()*100,b4[k].mean()*100,nw(pd.Series(x).groupby(p).mean().values)))
    for a in'AB':
        k=CTL&(per==a)[:,None];w=np.isfinite(rcl)&k
        print('all non-4% eligible',a,rcl[w].mean()*100)
if __name__=='__main__': main()
