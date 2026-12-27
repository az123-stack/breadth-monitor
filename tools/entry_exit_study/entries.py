import pickle,sys,glob,os
from ee import *
from exits import o
def fills():
    f='data/fills.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    B={};bad=0;tot=0
    for p in glob.glob('data/m5/*.parquet'):
        k=int(os.path.basename(p)[:-8]);d=cal[k];x=pd.read_parquet(p)
        if not len(x): continue
        op=(d.tz_localize('America/New_York')+pd.Timedelta(hours=9,minutes=30)).tz_convert('UTC');m0=op.hour*60+op.minute
        x['m']=x.t.str[:2].astype(int)*60+x.t.str[3:].astype(int)-m0
        half=(d.month==11 and d.weekday()==4 and 23<=d.day<=29)or(d.month==12 and d.day==24)or(d.month==7 and d.day==3)
        x=x[x.m<(210 if half else 390)].sort_values(['s','m'])
        for s,q in x.groupby('s'):
            tot+=1;m=q.m.values;h=q.h.values;l=q.l.values;c=q.c.values;op_=q.o.values;w=m<30
            if w.sum()<4: continue
            hi=h[w].max()
            j=np.where((m>=30)&(c>hi))[0]
            if not len(j) or j[0]+1>=len(m): continue
            i=j[0]+1;px=op_[i]
            if not(L[k,s]*.995<=px<=H[k,s]*1.005): bad+=1;continue
            B[(k,s)]=(px,l[i:].min(),l[:i].min())
    print('stock-days',tot,'breakouts',len(B),'price mismatch',bad);pickle.dump(B,open(f,'wb'));return B
def e_tightopen(g):
    R=[]
    for i,(p,s) in enumerate(zip(g.p,g.s)):
        lt=min(last[s],len(cal)-1);t=next((k for k in range(p,min(p+21,lt+1)) if tight[k,s]),None)
        if t is not None and t+1<=lt and np.isfinite(O[t+1,s]): R.append((i,t+1,O[t+1,s]))
    x=g.join(pd.DataFrame(R,columns='i e px'.split()).set_index('i'),how='inner');x['dl']=np.nan;x['stop2']=np.nan;return x
if __name__=='__main__':
    pd.set_option('display.width',250);B5=fills()
    for ph in sys.argv[1].split(','):
        for pool in('leader','sub'):
            d=o[ph];g=d[pool];A,B=d['A'],d['B']
            if ph=='disc': B=int(np.searchsorted(cal,pd.Timestamp('2022-12-30')))
            e0=e_open(g);e1=e_base(g);e2=e_orb(g,B5)
            Y={'E0 next open':(e0,False),'E1 tight base breakout':(e1,False),'E1b, stop under base':(e1,True),'  open after tight day':(e_tightopen(g),False),'E2 opening range':(e2,False),'E2b, stop at day low':(e2,True)}
            b=run(e0,busy=False);rows={}
            for k,(x,own) in Y.items():
                T=run(x,own=own);U=run(x,own=own,busy=False);rows[k]={**stats(T),**{'p_'+a:z for a,z in paired(U,b).items()},'t_r':paired(U,b,'r')['t'],**ports(T[T.x<=B],A,B)}
            D=pd.DataFrame(rows).T.round(3);print(ph,pool);print(D.to_string());D.to_csv(f'data/res_entries_{ph}_{pool}.csv')
