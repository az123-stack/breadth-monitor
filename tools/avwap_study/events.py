from bt import *
spy=load('SPY'); qqq=load('QQQ')
es,_=backadjust(load('ES%3DF'),spy); nq,_=backadjust(load('NQ%3DF'),qqq)
for nm,df in [('ES',es),('NQ',nq),('SPY',qqq.iloc[:0].pipe(lambda x: spy)),('QQQ',qqq)]:
  c=df.adj
  for thr in [0.15,0.20]:
    pos,sig,piv,_=run(df,thr,'weekly')
    res={'ADD':[], 'REDUCE':[]}
    for d,a,px,l in sig:
        if d<pd.Timestamp('2001-01-01'): continue
        i=c.index.get_loc(d)
        f=[c.iloc[i+h]/c.iloc[i+1]-1 if i+h<len(c) else np.nan for h in (63,126,252)]
        # max adverse move within 126d
        w=c.iloc[i+1:i+127]; mae=w.min()/c.iloc[i+1]-1
        res[a].append(f+[mae])
    base=[(c.shift(-h)/c-1)['2001':].mean() for h in (63,126,252)]
    print(f'{nm} thr {int(thr*100)}%  baseline fwd 3m/6m/12m: '+' '.join(f'{b*100:5.1f}' for b in base))
    for a in res:
        r=np.array(res[a],dtype=float)
        hit=(r[:,1]>0).mean() if len(r) else np.nan
        print(f'   {a:6s} n={len(r):2d}  mean fwd 3m/6m/12m: '+' '.join(f'{x*100:5.1f}' for x in np.nanmean(r[:,:3],0))+ f'  median 6m {np.nanmedian(r[:,1])*100:5.1f}  6m up-rate {hit*100:4.0f}%  avg worst dip next 6m {np.nanmean(r[:,3])*100:5.1f}')
