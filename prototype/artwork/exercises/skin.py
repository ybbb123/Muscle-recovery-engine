from paths import *
import json,numpy as np
D='dump/'
meta=json.load(open(D+'body.json'));BN=meta['bones'];BI={b:i for i,b in enumerate(BN)};REST=np.array(meta['rest']).reshape(-1,3,4)
f=lambda n,t,k:np.fromfile(D+n,t).reshape(-1,k)
def body():
    sw=f('body.sw',np.float32,4);return dict(v=f('body.pos',np.float32,3).astype(float),t=f('body.idx',np.uint32,3).astype(int),si=f('body.si',np.float32,4).astype(int),sw=sw/sw.sum(1,keepdims=True),mix=f('body.col',np.float32,meta['colItem'])[:,2],mo={m:f('morph.'+m,np.float32,3) for m in meta['morphs']})
def quats(M):
    R=M[:,:3,:3];from scipy.spatial.transform import Rotation as Ro
    return Ro.from_matrix(R).as_quat()
def deform(v,w,mix,mo,K,c):
    """v: rest points; w: scipy csr weights (n x bones); mix: dual quaternion share; mo: morph deltas; K: bone matrices; c: morph weights"""
    x=v.copy()
    for k,a in c.items():
        if k in mo:x=x+a*mo[k]
    M=(w@K.reshape(len(K),12)).reshape(-1,3,4)
    lin=np.einsum('nij,nj->ni',M[:,:,:3],x)+M[:,:,3]
    q=quats(K)
    # hemisphere: align every bone to its parent along the skeleton so neighbouring quaternions agree
    for i,b in enumerate(BN):
        p=meta['head'][b].get('parent')
        if p in BI and q[i]@q[BI[p]]<0:q[i]*=-1
    t=K[:,:,3];qv,qw=q[:,:3],q[:,3:]
    dual=np.c_[.5*(qw*t+np.cross(t,qv)),-.5*(t*qv).sum(1)]
    Q=w@q;E=w@dual;L=np.linalg.norm(Q,axis=1,keepdims=True);Q/=L;E/=L
    a,s=Q[:,:3],Q[:,3:]
    r=x+2*np.cross(a,np.cross(a,x)+s*x)
    T=2*(s*E[:,:3]-E[:,3:]*a+np.cross(a,E[:,:3]))
    return lin+(r+T-lin)*mix[:,None]
