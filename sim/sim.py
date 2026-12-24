# INVENTED house, SYNTHETIC weather loosely like 46N. Not a real house. Dt 15 min, kW, kWh/K, C.
import numpy as np, sys
DT=.25; N=28*96; NT=14*96; S=20; LAT=np.radians(45.9)
def weather(season,seed):
    r=np.random.default_rng(seed); t=np.arange(N)*DT; day=(t//24).astype(int); h=t%24
    doy=(190 if season=='s' else 12)+day
    dec=np.radians(23.45)*np.sin(2*np.pi*(284+doy)/365); H=np.radians(15*(h-12))
    se=np.sin(LAT)*np.sin(dec)+np.cos(LAT)*np.cos(dec)*np.cos(H); se=np.clip(se,0,1)
    ce=np.sqrt(1-se**2); az=np.arctan2(np.sin(H)*np.cos(dec), np.cos(H)*np.cos(dec)*np.sin(LAT)-np.sin(dec)*np.cos(LAT)) # 0=S,+W
    cl=np.clip(r.beta(1.6,1.1,28),.05,1)            # daily clearness
    fast=np.zeros(N); 
    for i in range(1,N): fast[i]=.9*fast[i-1]+.08*r.normal()
    k=np.clip(cl[day]+fast,0.03,1)
    dni=.9*np.exp(-.13/np.maximum(se,.05))*(se>.02)*k**1.5; dif=(.11+.12*(1-k))*se**.6*(se>0)*np.clip(k+.35,0,1)
    south=dni*np.clip(ce*np.cos(az),0,1)+.5*dif; west=dni*np.clip(ce*np.sin(az),0,1)+.5*dif
    syn=np.zeros(28); 
    for d in range(1,28): syn[d]=.65*syn[d-1]+(2.2 if season=='s' else 4)*r.normal()
    syn=np.clip(syn,*((-5,7) if season=='s' else (-6,9)))
    if season=='w': syn[21:24]=[-6,-11,-10]          # cold snap only in the held-out weeks
    base=np.interp(t/24,np.arange(28)+.5,syn); amp=(4+4*cl[day]) if season=='s' else 4
    To=(19.5 if season=='s' else -9)+base+amp*np.sin(2*np.pi*(h-9)/24)
    wind=np.clip(3.5+1.5*np.sin(2*np.pi*(h-9)/24)+np.repeat(r.normal(0,1.5,28),96),.3,12)
    return To,south,west,wind,day,h
H_={'ua':.13,'inf':.03,'infw':.004,'Ca':1.6,'Cm':8.,'Ham':.9,'As':9*.5,'Aw':18*.5} # SHGC .5 included
def cap(season,To): return np.interp(To,[-27,-20,-8,8],[3.9,5.,7.,9.]) if season=='w' else 1.8-.04*np.maximum(To-27,0)
SET={'s':23.,'w':21.}
SETT=np.full(N,0.)
if len(sys.argv)>2 and sys.argv[2]=='step':   # planned test: heating set back 3 deg 22:00-04:00 on 3 training nights (winter) / cooling off for 2 days (summer)
    tt=np.arange(N)*DT
    if sys.argv[1]=='w':
        for d in(3,6,9): SETT[(tt>=d*24+22)&(tt<d*24+28)]=-3
    else: 
        for d in(4,9): SETT[(tt>=d*24)&(tt<d*24+24)]=9
def truth(season,seed):
    To,so,we,wi,day,h=weather(season,seed); r=np.random.default_rng(1000+seed); c=cap(season,To)
    T=np.zeros(N);Q=np.zeros(N);a=m=SET[season]
    gain=.3+.5*((h>17)&(h<22))+.2*((h>6)&(h<9)); cook=np.repeat(r.random(28)<.3,96)&(h>17)&(h<19)
    gain=gain+1.2*cook; op=np.repeat(r.random(28)<.2,96)&(h>19)&(h<22)&(season=='s')
    for i in range(N):
        T[i]=a; e=SET[season]+SETT[i]-a
        q=np.clip(3*e+ (4 if season=='w' else 0),0,c[i]) if season=='w' else -np.clip(-3*e+.8,0,c[i])*(a>22.7+SETT[i])
        Q[i]=q; ua=H_['ua']+H_['inf']+H_['infw']*wi[i]+.25*op[i]
        f=q+gain[i]+H_['Aw']*.6*we[i]+H_['As']*.6*so[i]
        fm=.4*(H_['Aw']*we[i]+H_['As']*so[i])
        for _ in range(3):
            da=(ua*(To[i]-a)+H_['Ham']*(m-a)+f)/H_['Ca'];dm=(H_['Ham']*(a-m)+fm)/H_['Cm'];a+=da*DT/3;m+=dm*DT/3
    meas=np.round(T+r.normal(0,.1,N)+.15*np.sin(2*np.pi*np.arange(N)*DT/37),1)
    copbias=np.exp(r.normal(0,.15)); Qm=Q*copbias*(1+.05*r.normal(size=N))
    so2=so*np.repeat(np.exp(r.normal(0,.15,28)),96);we2=we*np.repeat(np.exp(r.normal(0,.15,28)),96)  # model sun, not a pyranometer
    fso=so*np.repeat(np.exp(r.normal(0,.3,28)),96);fwe=we*np.repeat(np.exp(r.normal(0,.3,28)),96)
    fT=To+np.repeat(r.normal(0,1.3,28),96)
    return dict(To=To+r.normal(0,.3,N),so=so2,we=we2,T=T,Y=meas,Q=Q,Qm=Qm,cb=copbias,fT=fT,fs=fso,fw=fwe)
# fitted 2-node model, log-params p: UA,Ham,Ca,Cm,As,Aw,G,(cap,capslope). Metered: heat is input. Temp only: Ca fixed =1 => everything per-C
P0=np.log([.2,1.,2.,8.,2.,2.,.4,4.,.1])
def run(p,D,season,metered,i0=0,i1=NT,fc=None,obs=None,st=None):
    # p [B,9]; D arrays [B,N]
    e=np.exp(p); UA,HM,CA,CM,AS,AW,G,CP,CS=e.T
    if not metered: k=CA; UA,HM,CM,AS,AW,G,CP,CS=[x/k for x in(UA,HM,CM,AS,AW,G,CP,CS)];CA=np.ones_like(k); HP=1.5
    else: HP=3.
    a,m=st if st else (D['Y'][:,i0].copy(),D['Y'][:,i0].copy()); out=np.zeros((len(p),i1-i0)); s=SET[season]
    X=[D['To'],D['so'],D['we']] if fc is None else fc
    for j,i in enumerate(range(i0,i1)):
        if obs is not None: a=a+.4*(D['Y'][:,i]-a); m=m+.03*(D['Y'][:,i]-m)
        out[:,j]=a
        s=SET[season]+SETT[i]
        if metered==1: q=D['Qm'][:,i]
        else:
            c=np.maximum(CP+(CS*(X[0][:,i]+10) if season=='w' else 0),0)
            q=np.clip(HP*(s-a)+(UA*(s-X[0][:,i])),0,c) if season=='w' else -np.clip(HP*(a-s)+.4/ (1 if metered else 1.6),0,c)*(a>s-.3)
        w=AW*X[2][:,i];o=AS*X[1][:,i]
        for _ in range(2):
            da=(UA*(X[0][:,i]-a)+HM*(m-a)+q+G+.6*(w+o))/CA;dm=(HM*(a-m)+.4*(w+o))/CM;a=a+da*DT/2;m=m+dm*DT/2
    return out,(a,m)
def fit(D,season,metered,free,prior):
    n=len(D['Y']);p=np.tile(P0,(n,1));lam=np.full(n,1.);nf=len(free)
    rep=lambda k:{a:np.repeat(b,k,0) for a,b in D.items()}
    D1=rep(1);DJ=rep(nf+1);Y=D['Y'][:,:NT]
    def cost(o,p): return ((o-Y)**2).sum(1)/.2**2/16+(((p-P0)/prior)**2).sum(1)
    best=cost(run(p,D1,season,metered)[0],p)
    for it in range(18):
        pj=np.repeat(p,nf+1,0)
        for q,f in enumerate(free): pj[q+1::nf+1,f]+=.02
        o=run(pj,DJ,season,metered)[0].reshape(n,nf+1,NT); w=1/.2/4
        pn=p.copy()
        for s in range(n):
            J=(o[s,1:]-o[s,0]).T/.02*w; R=(Y[s]-o[s,0])*w; A=J.T@J+np.eye(nf)/prior**2; g=J.T@R-(p[s,free]-P0[free])/prior**2
            pn[s,free]+=np.clip(np.linalg.solve(A+lam[s]*np.diag(np.diag(A)),g),-.7,.7)
        c=cost(run(pn,D1,season,metered)[0],pn); ok=c<best
        p[ok]=pn[ok];best=np.where(ok,c,best);lam=np.where(ok,lam/4,lam*4)
    return p
def main(season):
    Ds=[truth(season,s) for s in range(S)]; D={k:np.array([d[k] for d in Ds]) for k in Ds[0] if k!='cb'}
    print('=====',season,'INVENTED HOUSE')
    d=D['T'];
    k=np.argmax(d.max(1)-0*d.max(1)) if season=='s' else 0
    ext=(d[0].argmax() if season=='s' else d[0].argmin());dd=ext//96*96
    print('example day seed0 (hour: in/out/hp kW):',[(int(q),round(d[0][dd+4*q],1),round(D['To'][0][dd+4*q],1),round(D['Q'][0][dd+4*q],1)) for q in range(0,24,3)])
    print('train sat hours median',np.median((abs(D['Q'][:,:NT])>.97*np.array([cap(season,x) for x in D['To'][:,:NT]])).sum(1)/4))
    wv=.19-.0; tr=dict(UA=.13+.03+.004*3.7,Ctot=9.6,As=4.5,Aw=9.)
    res={}
    for name,met,free in(('heat metered',1,[0,1,2,3,4,5,6]),('temp only',0,[0,1,3,4,5,6,7]+([8] if season=='w' else []))):
        p=fit(D,season,met,free,1.); e=np.exp(p)
        ua,ct,as_,aw=e[:,0],e[:,2]+e[:,3],e[:,4],e[:,5]
        q=lambda x,t:'%+.0f%% [%+.0f..%+.0f]'%tuple(100*(np.percentile(x/t,[50,10,90])-1))
        if met: print(name,'abs: UA',q(ua,tr['UA']),'C',q(ct,9.6),'south',q(as_,4.5),'west',q(aw,9))
        kC=1/ct;print(name,'per-C: loss/C',q(ua/ct,tr['UA']/9.6),'south/C',q(as_/ct,4.5/9.6),'west/C',q(aw/ct,9/9.6),'(S+W)/C',q((as_+aw)/ct,13.5/9.6),'S+W per loss',q((as_+aw)/ua,13.5/tr['UA']))
        if not met: 
            tc=cap(season,-25. if season=='w' else 25.); c=e[:,7]+(e[:,8]*-15 if season=='w' else 0)
            print(name,'cap per loss',q(c/ua,tc/tr['UA']),' (at -25/25C)')
        res[name]=p
    # day-ahead issued 06:00 for days 15-28; the window is next 24h
    if 1:
        p=res['temp only']; pr=[];ac=[];pe=[];rg=[]
        st=None; fn=(lambda x:x.max(1)) if season=='s' else (lambda x:x.min(1))
        A=[];Yt=[]
        T=D['T'];
        for d in range(1,27):
            i=d*96+24; w=slice(i,i+96); y=fn(T[:,w]); prev=fn(D['Y'][:,i-96:i])
            src=(D['To'],D['so'],D['we']) if d<13 else (D['fT'],D['fs'],D['fw'])
            x=np.stack([np.ones(S),src[0][:,w].mean(1),(src[1]+src[2])[:,w].mean(1),prev],1)
            if d<13: A.append(x);Yt.append(y);continue
            if d<14: continue
            _,st=run(p,D,season,0,i-72*4,i,obs=1); o,_=run(p,D,season,0,i,i+96,fc=(D['fT'],D['fs'],D['fw']),st=st)
            pr.append(fn(o));ac.append(y);pe.append(prev);rg.append(x)
        A=np.array(A);Yt=np.array(Yt);pr,ac,pe=map(np.array,(pr,ac,pe));R=np.zeros_like(pr)
        for s in range(S):
            b=np.linalg.solve(A[:,s].T@A[:,s]+.3*np.diag([0,1,1,1]),A[:,s].T@Yt[:,s]);R[:,s]=np.array(rg)[:,s]@b
        th=26. if season=='s' else 19.; bad=(ac>th) if season=='s' else (ac<th)
        base=np.full_like(ac,1)*np.median(Yt,0)
        print('held-out days',ac.size,'bad days',bad.sum())
        for n,z in(('always typical',base),('same as yesterday',pe),('regression 4 coef',R),('RC temp only',pr)):
            f=(z>th) if season=='s' else (z<th); er=abs(z-ac).mean(0)
            print('%-18s MAE %.2f (seed range %.2f-%.2f) | on bad days %.2f | hits %d/%d false %d'%(n,er.mean(),*np.percentile(er,[10,90]),abs(z-ac)[bad].mean(),(f&bad).sum(),bad.sum(),(f&~bad).sum()))
main(sys.argv[1])
