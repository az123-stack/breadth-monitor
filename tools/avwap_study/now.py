from bt import *
spy=load('SPY'); qqq=load('QQQ')
es,_=backadjust(load('ES%3DF'),spy); nq,_=backadjust(load('NQ%3DF'),qqq)
for nm,df in [('SPY',spy),('ES',es),('QQQ',qqq),('NQ',nq)]:
  for thr in [0.10,0.15,0.20]:
    pos,sig,piv,lines=run(df,thr,'weekly')
    lastp=[ (k,df.index[i].date()) for k,i,t in piv[-2:]]
    print(nm,int(thr*100),'%','pos',pos[-1],'close',round(df.close.iloc[-1],2),'addline',round(lines[-1,0],2),'reduceline',round(lines[-1,1],2),'last pivots',lastp,'last sig',sig[-1][:2])
# independent recheck: simple close-to-close, 1 day lag, no cash
def simple(c,pos):
    r=c.pct_change()*pd.Series(pos,index=c.index).shift(1)
    r=r['2001':]; eq=(1+r.fillna(0)).cumprod()
    return eq.iloc[-1]**(252/len(r))-1, (eq/eq.cummax()-1).min()
for nm,df in [('SPY',spy),('ES',es),('NQ',nq)]:
    print(nm,'B&H',simple(df.adj,np.ones(len(df))),'MA',simple(df.adj,ma_filter(df)),'AV20wk',simple(df.adj,run(df,0.2,'weekly')[0]))
