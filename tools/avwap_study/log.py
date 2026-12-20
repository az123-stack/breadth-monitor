from bt import *
import sys
spy=load('SPY'); qqq=load('QQQ'); irx=load('IRX').close
df={'SPY':spy,'QQQ':qqq}[sys.argv[1]]; thr=float(sys.argv[2]); mode=sys.argv[3]
pos,sig,piv,lines=run(df,thr,mode)
print('PIVOTS (type, pivot date, confirmed date, price)')
for k,i,t in piv:
    if df.index[t]>=pd.Timestamp('1999-01-01'): print(k,df.index[i].date(),df.index[t].date(), round(df.high.iloc[i] if k=="H" else df.low.iloc[i],2))
print('SIGNALS')
prev=None
for d,a,c,l in sig:
    if d>=pd.Timestamp('2000-01-01'):
        print(d.date(),a,round(c,2),'line',round(l,2))
_,eq=perf(df,pos,irx); dd=eq/eq.cummax()-1
print('worst DD trough',dd.idxmin().date(), 'peak',eq[:dd.idxmin()].idxmax().date())
