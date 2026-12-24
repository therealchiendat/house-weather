import sys; sys.argv=['x','w']
exec(open('sim.py').read().replace("main(sys.argv[1])",""))
def D_(se): 
    Ds=[truth(se,s) for s in range(S)];return {k:np.array([d[k] for d in Ds]) for k in Ds[0] if k!='cb'}
W=D_('w');Q=D_('s');print('coldest hour in training median',np.median(W['To'][:,:NT].min(1)),'held-out',np.median(W['To'][:,NT:].min(1)))
pw=fit(W,'w',0,[0,1,3,4,5,6,7,8],1.);ps=fit(Q,'s',0,[0,1,3,4,5,6,7],1.)
def score(p):
    E=[]
    for d in range(14,27):
        i=d*96+24;_,st=run(p,Q,'s',0,i-288,i,obs=1);o,_=run(p,Q,'s',0,i,i+96,fc=(Q['fT'],Q['fs'],Q['fw']),st=st);E.append(o.max(1)-Q['T'][:,i:i+96].max(1))
    E=np.array(E);return abs(E).mean(),E.mean()
x=pw.copy(); x[:,7]=np.log(1.8*np.exp(x[:,2])/1.6)  # winter model, given true cooling capacity per air mass
print('summer peak MAE/bias: summer-fit',score(ps),'winter-fit + true cooling capacity',score(x))
