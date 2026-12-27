import two as t
from two import *
t10=((h.rolling(10).max()/l.rolling(10).min()-1)*100/adr).shift(1).values
rgp=rng.shift(1);nr7=(rgp<=rgp.rolling(7).min()).values;ins=((h.shift(1)<=h.shift(2))&(l.shift(1)>=l.shift(2))).values
con=(rgp.rolling(10).mean()/rgp.rolling(60,min_periods=40).mean()).values
v50=v.shift(1).rolling(50,min_periods=20).mean().values;rv=V/v50
tt=t5<=1.5;v15=rv>=1.5
# earnings reaction sessions
st=pd.read_parquet('d/st.parquet');e=pd.read_parquet('d/earn/cal.parquet');e['rd']=pd.to_datetime(e.date);e=e.drop_duplicates(['act_symbol','rd'],keep='last')
seg={}
for s,k in enumerate(st.t):
    if good[s]: seg.setdefault(k,[]).append(s)
EV=np.zeros((T,N),bool);REP=np.zeros((T,N),bool);cv=cal.values
ii=np.searchsorted(cv,e.rd.values);on=np.isin(e.rd.values,cv);aft=e.when.fillna('').str.contains('After').values;bef=e.when.fillna('').str.contains('Before').values
for k,i,g,a,b in zip(e.act_symbol,ii,on,aft,bef):
    for s in seg.get(k,()):
        for q in ([i+1] if a and g else [i] if (b or not g) else [i,i+1]):
            if q<T and np.isfinite(C[q,s]): EV[q,s]=True
        if i<T: REP[i,s]=True
r_=pd.DataFrame(REP);kn=(r_.rolling(70,min_periods=1).max().values>0)|(r_[::-1].rolling(70,min_periods=1).max()[::-1].values>0);kn[cal<'2020-03-01']=False
near=pd.DataFrame(EV);NE=kn&~EV
if __name__=='__main__':
    X=pd.read_parquet('d/moves1.parquet');p=X.L.values+1;s=X.s.values;bd=np.maximum(band[p,s],0)
    F={'RE':wide,'tight':tt,'RE from tight':wide&tt,'RE no 4%':wide&tt&~b4,'vol1.5':v15,'vol2':rv>=2,'4%+vol+RE':b4&volup&wide,'4%+RE+tight':b4&volup&wide&tt,'main: 4+RE+tight+1.5x':b4&volup&wide&tt&v15}
    print('LOOK BACK day one % | ordinary same-band %');
    for k,x in F.items():
        ob=np.array([(x&EL&(band==q)).sum()/(EL&(band==q)).sum() for q in range(9)]);out=[]
        for m in(np.ones(len(X),bool),(X.per=='A').values,(X.per=='B').values,((X.adr>=3)&(X.adr<5)).values,(X.adr>=8).values): out.append('%.1f/%.1f'%(x[p,s][m].mean()*100,ob[bd][m].mean()*100))
        print(f'{k:24}',*out,'  (all A B adr3-5 adr8+)')
    k=kn[p,s];xx=EV
    ob=np.array([(EV&EL&kn&(band==q)).sum()/(EL&kn&(band==q)).sum() for q in range(9)]);any_=np.array([EV[a+1:b+1,i].any() for i,a,b in zip(s,X.L,X.hit)]);big_=np.array([EV[a+1+int(np.nanargmax(R[a+1:b+1,i])),i] for i,a,b in zip(s,X.L,X.hit)])
    print('EARN known n',k.sum(),'day one %.1f vs ordinary %.1f; anywhere in move %.1f; biggest day %.1f'%(EV[p,s][k].mean()*100,ob[bd][k].mean()*100,any_[k].mean()*100,big_[k].mean()*100))
    m=(b4&volup&wide&tt&v15)[p,s]&k;print(' among main-type day ones',m.sum(),'earnings %.0f'%(EV[p,s][m].mean()*100))
    B0=S['4%+ on higher volume'];W=B0&wide
    G={'4% breakout':B0,'+RE':W,'+RE, not tight':W&~tt,'+RE+tight (5d)':W&tt,'+RE+tight 10d':W&(t10<=2.5),'+RE+NR7/inside':W&(nr7|ins),'+RE+contraction':W&(con<.7),
     '+RE+vol1.5':W&v15,'+RE+vol2':W&(rv>=2),'+RE+vol3':W&(rv>=3),'+RE+vol<1.5':W&~v15,'MAIN +RE+tight+1.5x':W&tt&v15,'+RE+tight+2x':W&tt&(rv>=2),'+RE+tight+3x':W&tt&(rv>=3),'+RE+tight+<1.5x':W&tt&~v15}
    G['MAIN +not ext+close hi']=G['MAIN +RE+tight+1.5x']&notx&top
    for a_,b_ in(('4% breakout',B0),('+RE+tight',W&tt),('MAIN',G['MAIN +RE+tight+1.5x'])): G['earn: '+a_]=b_&EV&kn;G['no earn: '+a_]=b_&NE
    rows=[]
    def cyc(m,f):
        p,s=np.where(m);b=bench[f][idx[p,s]];g=np.isfinite(b);return D[f][p,s][g].mean()*100,b[g].mean()*100
    print('LOOK FORWARD (before costs)')
    for nm,m0 in G.items():
        for a in'AB':
            m=m0&(per==a)[:,None];q=stat(m,rcl,'rcl');r=dict(signal=nm,period=a,n=q[0],mean=q[1],median=q[2],win=q[3],vs_similar=q[4],vs_similar_by_day=q[5],t=q[6]);z=stat(m,rop,'rop');r.update(open_by_day=z[5],open_t=z[6])
            for f in('own20','nx20','nx8','dn8'): r[f],r[f+'_similar']=cyc(m,f)
            rows.append(r)
    Y=pd.DataFrame(rows);pd.set_option('display.width',260);pd.set_option('display.max_columns',40);print(Y.round(2).to_string());Y.round(3).to_csv('d/tight.csv',index=False)
