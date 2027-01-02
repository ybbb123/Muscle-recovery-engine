"""Lighter copy of fig.npz: drop grafted hands and feet, split into connected pieces per structure, decimate."""
from paths import *
import json,numpy as np,fast_simplification as fs,sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
d=np.load(FIGURE+'fig.npz');v=d['v'].astype(np.float64);t=d['q'][:,:3];ids=d['ids']
n=len(v)
_,lab=connected_components(coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(n,n)),directed=False)
meta=json.load(open(FIGURE+'human-muscle-rig.json'));nm={s['cell']:s['id'] for s in meta['structures']};nm.update({485:'hand',487:'foot',480:'head',511:'hair'})
tl=lab[t[:,0]];o=np.argsort(tl,kind='stable');cuts=np.flatnonzero(np.diff(tl[o]))+1
V=[];T=[];I=[];k=0
core_n=None
target=float(sys.argv[1]) if len(sys.argv)>1 else 0.0016**2*.43*2
info=[]
for g in np.split(o,cuts):
    f=t[g];u,i=np.unique(f,return_inverse=True);p=v[u];f=i.reshape(-1,3)
    if len(f)<60: continue
    names=ids[u];vals,c=np.unique(names,return_counts=True);main=nm.get(vals[c.argmax()],'?')
    if len(vals)==1 and main in('hand','foot'): continue
    area=np.linalg.norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]),axis=1).sum()/2
    want=max(400,int(area/target))
    p2,f2=(p,f) if want>=len(f) else fs.simplify(p.astype(np.float32),f.astype(np.int32),target_count=want,agg=5)
    from scipy.spatial import cKDTree
    id2=names[cKDTree(p).query(p2)[1]]
    info.append((len(f),len(f2),main,len(vals),round(area,3)))
    V.append(p2);T.append(f2+k);I.append(id2);k+=len(p2)
V=np.vstack(V);T=np.vstack(T);I=np.concatenate(I)
pid=np.concatenate([np.full(len(x),i) for i,x in enumerate([a for a in np.split(V,np.cumsum([0])[1:])])]) if 0 else None
V=np.c_[V[:,0],V[:,2],-V[:,1]]
np.savez('clay.npz',v=V.astype(np.float32),t=T.astype(np.int32),ids=I)
json.dump({str(k):v for k,v in nm.items()},open('names.json','w'))
print(len(V),len(T));[print(x) for x in sorted(info,reverse=True)[:25]];print(len(info))
