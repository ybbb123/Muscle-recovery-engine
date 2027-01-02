"""Soft score per app region on the whole model, so colour edges are smooth curves instead of mesh edges. Writes labels.npz."""
from paths import *
import json,re,numpy as np,scipy.sparse as sp,trimesh
from scipy.spatial import cKDTree
NM={int(k):v for k,v in json.load(open('names.json')).items()}
src=open(REPO+'prototype/artwork/regions.py').read();ns={};exec(src[src.index('F = ['):src.index('cells =')],ns)
REG={k:sorted({x for l in v.values() for x in l}) for k,v in ns['G'].items()}
d=np.load('model.npz');v=d['v'];t=d['t'];ids=d['ids']
b=np.array([(lambda x:x[:-2] if x[-2:] in('_l','_r') else x)(NM.get(i,'?')) for i in range(600)]+['?'])[ids]
f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);N=np.zeros_like(v)
for k in range(3):np.add.at(N,t[:,k],f)
A=np.linalg.norm(N,axis=1);N/=np.maximum(A[:,None],1e-12)
tm=trimesh.Trimesh(v,t,process=False)
vis=~tm.ray.intersects_any(v+N*.0008,N)
# a second look from a little outside, so vertices inside creases do not vote
for a in(.5,):
    r=np.random.default_rng(2).normal(size=v.shape);q=N+a*r/np.linalg.norm(r,axis=1,keepdims=True);vis&=~tm.ray.intersects_any(v+N*.0008,q/np.linalg.norm(q,axis=1,keepdims=True))
vis&=ids>=0;o=np.flatnonzero(vis);print('outer',len(o))
# side and limb keep apart parts that only touch in this pose
tr=cKDTree(v[o]);dist,j=tr.query(v,64,workers=4);r=.0095
n2=np.maximum(0,(N[o][j]*N[:,None]).sum(-1));w=np.exp(-((dist-dist[:,:1]*.8)/r)**2)*(.15+n2)*A[o][j];w/=w.sum(1,keepdims=True)
S=sp.csr_matrix((w.ravel(),(np.repeat(np.arange(len(v)),64),j.ravel())),(len(v),len(o)))
keys=list(REG);F=np.stack([np.isin(b[o],REG[k]) for k in keys],1).astype(np.float32);X=S@F;X=S@X[o]
np.savez('labels.npz',keys=np.array(keys),s=X.astype(np.float16))
