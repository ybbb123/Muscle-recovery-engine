import json,numpy as np,scipy.sparse as sp
from skin import *
class Model:
    def __init__(s,f='lean.npz'):
        d=np.load(f);s.v=d['v'];s.t=d['t'];s.ids=d['ids'];s.mix=d['mix'];s.mo={k[3:]:d[k] for k in d.files if k.startswith('mo_')};s.w=sp.csr_matrix((d['wd'],d['wi'],d['wp']),(len(s.v),len(BN)))
    def at(s,fr):
        return deform(s.v,s.w,s.mix,s.mo,np.array(fr['k']).reshape(-1,3,4),fr['c'])
GE=None
def props(ex,i):
    """[(material, vertices, faces)] for frame i"""
    global GE
    if GE is None:
        import os
        GE=json.load(open('dump/geos.json' if os.path.exists('dump/geos.json') else 'dump/geos-part.json'))
    fr=ex['frames'][i];o=[]
    M=lambda a:np.vstack([np.array(a).reshape(3,4),[0,0,0,1]])
    def add(pc,P=np.eye(4)):
        g=GE[pc['g']];X=P@M(pc['x']);p=np.array(g['p']).reshape(-1,3);f=np.array(g['i']).reshape(-1,3);q=p@X[:3,:3].T+X[:3,3]
        o.append((pc['m'],q,f[:,::-1] if np.linalg.det(X[:3,:3])<0 else f,pc['g']))
    for r in ex['rigid']:
        for pc in r['pieces']:add(pc)
    for h in ex['held']:
        for pc in h['pieces']:add(pc,M(fr['at'][h['attach']]))
    for d in fr['dyn']:
        for pc in d:add(pc)
    return o
