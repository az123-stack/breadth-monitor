import four;from four import *
Nw=pd.read_parquet('d/newsraw.parquet');J=pd.read_parquet('d/newsjobs.parquet').drop_duplicates(['p','s','k'])
CL=[('routine',r'to (?:host|present|participate|attend|report|announce|webcast|hold)|participates?|conference call|webcast|fireside|13G|13D|sells? \$|sold|buys? \$|insider|recognized|award|schedule|annual meeting|dividend|joins|appoint|hires|names |financial advis|investor (?:day|briefing)|employees|stake|holdings,? l'),
('price move',r'(?:shares?|stock) (?:rise|jump|surge|soar|climb|gain|rall|fall|drop|slid|tumbl|hit|trad|up|down)|52-week|record high'),
('earnings',r'\bq[1-4]\b|quarter|earnings|financial results|results|guidance|outlook|revenue|preliminary'),
('analyst',r'price target|upgrad|downgrad|initiat|overweight|outperform|rating|reiterat|\bbuy\b|coverage|conviction'),
('deal',r'acqui|merger|takeover|buyout|to be acquired|stake|divest|strategic alternatives|tender'),
('drug/regulatory',r'fda|phase|trial|clinical|approv|clearance|patients|study|data from|eu commission'),
('share or debt sale',r'offering|convertible|notes|at-the-market|private placement|prices \$'),
('contract/product',r'contract|award|partner|agreement|collaborat|order|launch|unveil|introduc|selected|expand|deploy|deliver')]
def cls(x):
    x=x.lower()
    # hard news outranks routine wording
    for k,r in CL[2:3]+CL[4:7]:
        if pd.Series([x]).str.contains(r).iloc[0] and not re.search(r'to (?:host|present|participate|attend|report|announce)|conference call|webcast|13g',x): return k
    for k,r in [CL[0],CL[1],CL[3],CL[7]]:
        if re.search(r,x): return k
    return 'other company news'
import re
Nw['c']=[cls(x) for x in Nw['head']];print(Nw.c.value_counts().to_dict())
for k,g in Nw.groupby('c'): print(k,'|',' || '.join(g['head'].sample(min(6,len(g)),random_state=3)))
st=pd.read_parquet('d/st.parquet')
rank=['earnings','deal','drug/regulatory','share or debt sale','contract/product','analyst','other company news','routine','price move']
best=Nw.assign(r=Nw.c.map({k:i for i,k in enumerate(rank)})).sort_values('r').drop_duplicates(['p','t']).set_index(['p','t']).c
J['news']=[best.get((a,b),'none') for a,b in zip(J.p,J.t)];J['ev']=EV[J.p,J.s];J['kn']=kn[J.p,J.s]
J['cat']=np.where(J.ev,'earnings',J.news);J['cat']=J.cat.replace({'routine':'none','price move':'none'})
J['main']=(b4&volup&wide&tt&v15)[J.p,J.s];J['big15']=(b4&volup&wide&v15)[J.p,J.s];J['tgt']=(b4&volup&wide&tt)[J.p,J.s]
J['ex']=(rcl-np.take(bench['rcl'],idx))[J.p,J.s];J['nx']=nx20[J.p,J.s];J['own']=own20[J.p,J.s];J['ok']=VAL[J.p,J.s]
B=J[J.k=='brk'];e=B[B.ev];print('recall check: earnings breakouts with any headline %.0f%%, earnings headline %.0f%%, n %d'%((e.news!='none').mean()*100,(e.news=='earnings').mean()*100,len(e)))
sets={'ordinary days':J[J.k=='ctl'],'day one of 20% moves':J[J.k=='day1'],'RE+1.5x vol':B[B.big15],'tight+RE':B[B.tgt],'MAIN':B[B.main],'MAIN -> 20% counting day one':B[B.main&B.own],'RE+1.5x -> +20% more':B[B.big15&B.nx],'RE+1.5x not':B[B.big15&~B.nx]}
print(pd.DataFrame({k+f' n{len(g)}':(g.cat.value_counts(normalize=True)*100).round(1) for k,g in sets.items()}).fillna(0).to_string())
for nm in('RE+1.5x vol','tight+RE','MAIN'):
    g=sets[nm];g=g[g.ok]
    for lab,m in(('catalyst',g.cat!='none'),('earnings',g.cat=='earnings'),('other news',~g.cat.isin(['none','earnings'])),('none found',g.cat=='none')):
        x=g[m];d=x.groupby('p').ex.mean().dropna();print(f'{nm:12}{lab:11} n {len(x):5} own20 {x.own.mean()*100:.1f} next20 {x.nx.mean()*100:.1f} vs similar {x.ex.mean()*100:.2f} by day {d.mean()*100:.2f} t {nw(d.values):.1f}')
# earnings 2020+: winners vs others
k=kn;W=b4&volup&wide&VAL
for nm,m in(('RE',W),('RE+tight+1.5x',W&tt&v15)):
    for a in'AB':
        z=m&k&(per==a)[:,None];print(nm,a,'earnings share: became 20%% counting day one %.1f (n %d), +20%% more after %.1f (n %d), neither %.1f'%(EV[z&own20].mean()*100,(z&own20).sum(),EV[z&nx20].mean()*100,(z&nx20).sum(),EV[z&~own20&~nx20].mean()*100))
# independent recount of main counts
x=pd.DataFrame(C);i,j=np.where(S['4%+ on higher volume']&wide&tt&v15);q=np.random.default_rng(2).choice(len(i),4,replace=False)
for a,b in zip(i[q],j[q]):
    w=slice(a-5,a);print(st.t[b],cal[a].date(),'gain %.1f'%(R[a,b]*100),'5d span/ADR %.2f'%((H[w,b].max()/L[w,b].min()-1)*100/((H[a-20:a,b]/L[a-20:a,b]-1).mean()*100)),'vol x %.2f'%(V[a,b]/np.nanmean(V[a-50:a,b])),'next5 %.1f'%((C[a+5,b]/C[a,b]-1)*100))
p,s=np.where(W&tt&v15);b=np.isfinite(bench['rcl'][idx[p,s]]);print('MAIN own20 all',own20[p,s].mean(),'n',len(p))
if 1:
    top1=Nw.assign(r=Nw.c.map({k:i for i,k in enumerate(rank)})).sort_values('r').drop_duplicates(['p','t']).set_index(['p','t'])['head']
    p,s=np.where(S['4%+ on higher volume']&wide&tt&v15);tk=st.t.values[s];nw_=p>=np.searchsorted(cal,pd.Timestamp('2026-05-01'))
    Z=pd.DataFrame({'Ticker':tk,'Breakout date':[x.date() for x in cal[p]],'Close':rc.values[p,s],'Gain that day %':(R[p,s]*100).round(1),'Volume vs 50-day avg':rv[p,s].round(1),'5-day span (own daily ranges)':t5[p,s].round(2),
     'Earnings that day':np.where(EV[p,s],'Yes',np.where(kn[p,s],'No','Unknown')),'News type':[best.get((a,b),'none found') if n else 'no data before May 2026' for a,b,n in zip(p,tk,nw_)],'Headline':[top1.get((a,b),'') if n else '' for a,b,n in zip(p,tk,nw_)],
     'Up 20% counting day one':np.where(own20[p,s],'Yes','No'),'Up 20% more after':np.where(nx20[p,s],'Yes','No'),'Next 5 sessions %':((CF[p+5,s]/C[p,s]-1)*100).round(1)}).sort_values('Breakout date',ascending=False)
    Z['Headline']=[("'"+x if x and x[0] in '=+-@' else x) for x in Z.Headline]
    f='/mnt/project-files/breakout-day-one/tight_range_breakouts.xlsx'
    with pd.ExcelWriter(f,engine='openpyxl') as w:
        Z.to_excel(w,index=False,sheet_name='Breakouts');a=w.sheets['Breakouts'];a.freeze_panes='C2';a.auto_filter.ref=a.dimensions
        for c_,wd in zip('ABCDEFGHIJKL',(9,13,9,14,18,24,16,24,60,20,18,16)): a.column_dimensions[c_].width=wd
        for r in a.iter_rows(min_row=2,min_col=3,max_col=3): r[0].number_format='0.00'
    print(len(Z),Z.head(3).to_string())
