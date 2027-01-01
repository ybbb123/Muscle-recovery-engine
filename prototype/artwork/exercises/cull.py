"""Drop triangles that no outside ray reaches in any of a spread of poses. Writes lean.npz and lean-labels.npz."""
import numpy as np,trimesh,json
from pose import *
M=Model("model.npz");n=len(M.t);seen=np.zeros(n,bool);rng=np.random.default_rng(0)
g=rng.normal(size=(26,3));g/=np.linalg.norm(g,axis=1,keepdims=True)
for i,u in ((101,.55),(401,.55),(301,.05),(301,.55),(203,.55),(508,.55),(802,.55),(104,.55),(711,0),(829,.3),(516,.55),(220,.5)):
    e=json.load(open(f'dump/{i}.json'));P=M.at(e['frames'][int(u*e['n'])]);tm=trimesh.Trimesh(P,M.t,process=False);c=(P.min(0)+P.max(0))/2
    for d in g:
        # parallel rays on a 1.6 mm grid
        a=np.cross(d,[.3,.9,.1]);a/=np.linalg.norm(a);b=np.cross(d,a);q=P-c;x,y=q@a,q@b;h=.0021
        X,Y=np.meshgrid(np.arange(x.min(),x.max(),h)+rng.random()*h,np.arange(y.min(),y.max(),h)+rng.random()*h);o=c+np.outer(X.ravel(),a)+np.outer(Y.ravel(),b)-3*d
        k=tm.ray.intersects_first(o,np.tile(d,(len(o),1)));seen[k[k>=0]]=True
    print(i,seen.mean(),flush=True)
# grow by three rings so nothing opens up
for _ in range(3):
    v=np.zeros(len(M.v),bool);v[M.t[seen]]=True;seen=v[M.t].any(1)
t=M.t[seen];u=np.unique(t);r=np.full(len(M.v),-1);r[u]=np.arange(len(u));w=M.w[u]
np.savez('lean.npz',v=M.v[u],t=r[t],ids=M.ids[u],mix=M.mix[u],wp=w.indptr,wi=w.indices,wd=w.data,**{'mo_'+k:a[u] for k,a in M.mo.items()})
L=np.load('labels.npz');np.savez('lean-labels.npz',keys=L['keys'],s=L['s'][u]);print(n,len(t))
