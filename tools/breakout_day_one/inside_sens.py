from inside import *
# buy-stop entry without counting an entry-day touch of the stop (the generous reading)
for nm in('tight','RS85+high+ADR5+'):
    m=G[nm].copy();m[T-17:]=False;p,s=np.where(m);e=np.full(len(p),np.nan);d=np.zeros(len(p),int)
    for j in range(1,6): z=(d==0)&(H[p+j,s]>=hi5[p,s]);e[z]=np.fmax(O[p+j,s],hi5[p,s])[z];d[z]=j
    k=d>0;p,s,e,d=p[k],s[k],e[k],d[k];st=lo5[p,s];ret=np.full(len(p),np.nan);dn=np.zeros(len(p),bool);sm=C[p+d,s]/e-1
    for j in range(1,6):
        g=~dn&(L[p+d+j,s]<=st);ret[g]=np.fmin(O[p+d+j,s],st)[g]/e[g]-1;dn|=g
    ret[~dn]=(CF[p+d+5,s]/e-1)[~dn]
    for a in'AB': g=per[p]==a;print(nm,a,'generous: mean after costs %.2f, median %.2f; entry-day close vs entry %.2f'%(np.nanmean(np.clip(ret[g],-1,3))*100-.2,np.nanmedian(ret[g])*100-.2,np.nanmean(sm[g])*100))
