import sys; sys.argv=['x','w']
exec(open('sim.py').read().replace("main(sys.argv[1])",""))
tt=np.arange(N)*DT
def go(tag,a,b,x):
    SETT[:]=0; SETT[(tt>=a)&(tt<b)]=x
    T=np.array([truth('w',s)['T'] for s in range(S)]).reshape(S,28,96)
    print(tag,'mean nightly low, snap days 1-3:',np.round(T[:,21:24].min(2).mean(0),1),'nights<19:',(T[:,21:24].min(2)<19).sum(),'of 60; day before mean',round(T[:,20].mean(),1))
go('steady 21',0,0,0)
go('+2 from the afternoon before, through the snap',20*24+12,24*24,2)
go('+2 from a full day earlier',19*24+12,24*24,2)
go('setback 3 deg at 22h on snap nights',0,0,0) if 0 else None
