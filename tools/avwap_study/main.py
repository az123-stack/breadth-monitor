from bt import *
irx=load('IRX').close
zero=pd.Series(0.0,index=irx.index)
spy=load('SPY'); qqq=load('QQQ')
es,nes=backadjust(load('ES%3DF'),spy); nq,nnq=backadjust(load('NQ%3DF'),qqq)
print('roll days substituted',nes,nnq)
sets={'SPY':(spy,irx),'QQQ':(qqq,irx),'ES':(es,zero),'NQ':(nq,zero)}
rows=[]
for nm,(df,cash) in sets.items():
    rows.append((nm,'Buy&hold',)+tuple(perf(df,np.ones(len(df)),cash)[0].values()))
    rows.append((nm,'200d MA',)+tuple(perf(df,ma_filter(df),cash)[0].values()))
    for thr in [0.10,0.15,0.20]:
        for mode in ['daily','weekly','atr']:
            pos,sig,piv,_=run(df,thr,mode)
            rows.append((nm,f'AVWAP {int(thr*100)}% {mode}',)+tuple(perf(df,pos,cash)[0].values()))
t=pd.DataFrame(rows,columns=['mkt','strategy','CAGR','MaxDD','Vol','Sharpe','MAR','InMkt','Switches','End'])
pd.set_option('display.width',200); pd.set_option('display.max_rows',200)
f=t.copy()
for c in ['CAGR','MaxDD','Vol','InMkt']: f[c]=(f[c]*100).round(1)
for c in ['Sharpe','MAR','End']: f[c]=f[c].round(2)
print(f.to_string())
t.to_csv('main.csv')
