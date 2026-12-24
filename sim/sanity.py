import sys; sys.argv=['x','w']
src=open('sim.py').read().replace("main(sys.argv[1])","");exec(src)
import numpy as np
for se,free in(('s',[0,1,2,3,4,5,6]),('w',[0,1,2,3,4,5,6])):
    Ds=[truth(se,s) for s in range(8)];D={k:np.array([d[k] for d in Ds]) for k in Ds[0] if k!='cb'}
    pt=np.tile(np.log([.18,.9,1.6,8,4,6,.5,4,.1]),(8,1)); o,_=run(pt,D,se,1); D['Y'][:,:NT]=o+np.random.default_rng(1).normal(0,.1,o.shape)
    p=fit(D,se,1,free,1.);print(se,'model-is-truth recovery ratio median',np.round(np.exp(np.median(p-pt,0))[:7],2), 'spread',np.round(np.exp(np.std(p-pt,0))[:7],2))
