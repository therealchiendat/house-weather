import sys
S0='s'; sys.argv=['x','s']
exec(open('sim.py').read().replace("main(sys.argv[1])",""))
def stats(tag,season):
    D=[truth(season,s) for s in range(S)];T=np.array([d['T'] for d in D]).reshape(-1,96);O=np.array([d['To'] for d in D]).reshape(-1,96);Q=np.array([d['Q'] for d in D]).reshape(-1,96)
    if season=='s':
        print(tag,'days peak>26: %d, >27: %d of %d; mean peak %.1f; days in>26 and hotter than outside at 15-18h: %d'%((T.max(1)>26).sum(),(T.max(1)>27).sum(),len(T),T.max(1).mean(),((T[:,60:72]>26)&(T[:,60:72]>O[:,60:72])).any(1).sum()))
    else: print(tag,'days min<19: %d of %d; coldest %.1f; mean min on snap days %.1f'%((T.min(1)<19).sum(),len(T),T.min(),T.reshape(S,28,96).min(2)[:,21:24].mean()))
    return T,O,Q
T,O,Q=stats('base','s')
x=(T-O)[:,60:70].min(1); x[(T.max(1)<26)]=-99;j=x.argmax()
print('example',j//28,j%28,[(h,round(float(T[j][4*h]),1),round(float(O[j][4*h]),1),round(float(-Q[j][4*h]),1)) for h in range(6,24,2)])
A=dict(H_)
H_['As']*=.82;H_['Aw']*=.82;stats('indoor shades -18%','s');H_.update(A)
H_['Aw']*=.45;stats('exterior shades west -55%','s');H_.update(A)
c0=cap
def cap(s,To): return c0(s,To)*(1.5)
stats('heat pump +50%','s');stats('heat pump +50%','w')
cap=c0;stats('base','w'); H_['inf']*=.5;H_['infw']*=.5;stats('air leakage halved','w');H_.update(A)
# simple rule in summer: warn if forecast peak outdoor> a and sun> b (a,b tuned on train days), threshold 25C
def rule(th=25.):
  fit_=[0,0,0];tot=[0,0,0]
  Ds=[truth('s',s) for s in range(S)];D={k:np.array([d[k] for d in Ds]) for k in Ds[0] if k!='cb'}
  p=fit(D,'s',0,[0,1,3,4,5,6,7],1.); r=lambda a:a.reshape(S,28,96)
  act=r(D['T']).max(2)>th; ho=np.zeros((S,28));sun=r(D['so']+D['we']).mean(2);tm=r(D['To']).max(2);fs=r(D['fs']+D['fw']).mean(2);ft=r(D['fT']).max(2)
  prd=np.zeros((S,28))
  for d in range(14,28):
    i=d*96+24;_,st=run(p,D,'s',0,i-288,i,obs=1);o,_=run(p,D,'s',0,i,i+72,fc=(D['fT'],D['fs'],D['fw']),st=st);prd[:,d]=o.max(1)
  R=np.zeros((S,28),bool)
  for s in range(S):
    b=(-1,0,0)
    for a in np.arange(16,34,1.):
      for q in np.arange(0,.7,.05):
        f=(tm[s,:14]>a)&(sun[s,:14]>q);sc=(f==act[s,:14]).sum()
        if sc>b[0]: b=(sc,a,q)
    R[s]=(ft[s]>b[1])&(fs[s]>b[2])
  G=(ft>22)&(fs>.25)
  y=np.zeros((S,28),bool);y[:,1:]=act[:,:-1]
  a=act[:,14:]
  for n,f in(('yesterday',y),('rule fixed at a guess',G),('rule tuned on 2 weeks',R),('RC',prd>th)): f=f[:,14:];print('summer >%.0f: %-22s hits %d/%d missed %d false %d'%(th,n,(f&a).sum(),a.sum(),(~f&a).sum(),(f&~a).sum()))
rule(26.)
