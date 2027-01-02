"""After cull.py: sink the ragged adductor ends into the inner thigh, and put the whole inner body back behind the gaps between muscles."""
import numpy as np,trimesh,json
from scipy.spatial import cKDTree
from pose import *
M=Model('model.npz');l=np.load('lean.npz') if not __import__('os').path.exists('lean0.npz') else np.load('lean0.npz');ld=dict(l)
if not __import__('os').path.exists('lean0.npz'):np.savez('lean0.npz',**ld)
NM={int(k):v for k,v in json.load(open('names.json')).items()};st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
key=lambda v,i:np.c_[np.round(v,7),i];from collections import defaultdict
S={tuple(r) for r in key(l['v'],l['ids'])};on=np.fromiter((tuple(r) in S for r in key(M.v,M.ids)),bool,len(M.v));seen=on[M.t].all(1)|(M.ids[M.t[:,0]]==-1)
full=np.array([bool(__import__('re').match('biceps_femoris|semim|semit|gluteus_max|sartorius',NM.get(i,''))) for i in range(600)])[np.maximum(M.ids,0)]&(M.ids>=0);seen|=full[M.t[:,0]]
ad=np.array([bool(__import__('re').match('adductor|gracilis|pectineus',NM.get(i,''))) for i in range(600)])[np.maximum(M.ids,0)]&(M.ids>=0)
inn=M.t[M.ids[M.t[:,0]]==-1];# swell the inner thigh until it covers the adductors, so the thigh stays full and smooth
import scipy.sparse as sp
iv=np.unique(inn);N=trimesh.Trimesh(M.v,inn,process=False).vertex_normals;z=iv[(M.v[iv,1]>.5)&(M.v[iv,1]<.96)&(abs(M.v[iv,0])<.16)]
at=M.t[ad[M.t[:,0]]];am=trimesh.Trimesh(M.v,at,process=False);h=np.zeros(len(M.v));tri,ray,loc=am.ray.intersects_id(M.v[z]+N[z]*1e-5,N[z],multiple_hits=True,return_locations=True)
dd=np.linalg.norm(loc-M.v[z][ray],axis=1);ok=dd<.03;np.maximum.at(h,z[ray[ok]],dd[ok])
e=np.r_[inn[:,[0,1]],inn[:,[1,2]],inn[:,[2,0]]];A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(M.v),)*2).tocsr();A.data[:]=1;dg=np.maximum(np.asarray(A.sum(1)).ravel(),1);raw=h.copy()
for _ in range(60):h=.5*h+.5*(A@h)/dg
h*=st(.50,.58,M.v[:,1])*(1-st(.90,.965,M.v[:,1]));M.v[iv]+=N[iv]*h[iv,None]
for _ in range(25):
    k_=(h>.0008)[:,None];M.v[:]=np.where(k_,.5*M.v+.5*(A@M.v)/dg[:,None],M.v)
print('swell mm',raw.max()*1e3,h.max()*1e3)
q=np.flatnonzero(ad&(M.v[:,1]>.47));tm=trimesh.Trimesh(M.v,inn,process=False);iv=np.unique(inn);N=tm.vertex_normals;j=iv[cKDTree(M.v[iv]).query(M.v[q])[1]];p=M.v[j];n=N[j];s=((M.v[q]-p)*n).sum(1);print(len(q),'above',(s>0).sum(),'max mm',s.max()*1e3)
k=st(.475,.53,M.v[q,1]);tgt=np.where(s>-.003,-.003-s,0);M.v[q]+=n*(tgt*k)[:,None]
# glutes and the top of the hamstrings follow the body right under them, so they don't hang off a bent hip
gm=np.array([bool(__import__('re').match('biceps_femoris|semim|semit|gluteus_max',NM.get(i,''))) for i in range(600)])[np.maximum(M.ids,0)]&(M.ids>=0);z=np.flatnonzero(gm&(M.v[:,1]>.6))
side=iv[np.abs(M.v[iv,0])>.012];dq,jj=cKDTree(M.v[side]).query(M.v[z],k=24);f=st(.6,.74,M.v[z,1]);ww=np.exp(-((dq-dq[:,:1])/.012)**2);ww/=ww.sum(1,keepdims=True);P6=sp.csr_matrix((ww.ravel(),side[jj].ravel(),np.arange(0,jj.size+1,24)),(len(z),len(M.v)))
tz=M.t[gm[M.t[:,0]]];ez=np.r_[tz[:,[0,1]],tz[:,[1,2]],tz[:,[2,0]]];Az=sp.coo_matrix((np.ones(len(ez)*2),(np.r_[ez[:,0],ez[:,1]],np.r_[ez[:,1],ez[:,0]])),(len(M.v),)*2).tocsr()[z][:,z];Az.data[:]=1;Az=Az+sp.identity(len(z),format='csr');dz=np.maximum(np.asarray(Az.sum(1)).ravel(),1)[:,None]
X=np.c_[(P6@M.w).toarray(),P6@M.mix,*[P6@a_ for a_ in M.mo.values()]]
for _ in range(150):X=.4*X+.6*(Az@X)/dz
f=f[:,None];nw=len(BN);W=M.w.tolil();W[z]=sp.csr_matrix((1-f)*M.w[z].toarray()+f*X[:,:nw]);M.w=W.tocsr();M.mix[z]=(1-f[:,0])*M.mix[z]+f[:,0]*X[:,nw]
for i_,a_ in enumerate(M.mo.values()):a_[z]=(1-f)*a_[z]+f*X[:,nw+1+3*i_:nw+4+3*i_]
gone=np.zeros(len(M.v),bool);gone[q]=True;gone|=np.array([NM.get(i,'').startswith('semimem') for i in range(600)])[np.maximum(M.ids,0)]&(M.ids>=0);seen&=~gone[M.t].any(1)
t=M.t[seen]
# close pinholes: short open edges get a small cap
E_=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]];code=E_[:,0]*10**7+E_[:,1];back=E_[:,1]*10**7+E_[:,0];op=E_[~np.isin(code,back)];nx={}
for a_,b_ in op:nx.setdefault(b_,[]).append(a_)
caps=[];used=set()
for s0 in list(nx):
    if s0 in used:continue
    loop=[s0];used.add(s0);c_=nx[s0][0]
    while c_!=s0 and c_ in nx and c_ not in used and len(loop)<60:loop.append(c_);used.add(c_);c_=nx[c_][0]
    if c_!=s0 or len(loop)<3:continue
    V_=M.v[loop];per=np.linalg.norm(V_-np.roll(V_,1,0),axis=1).sum()
    if per>.075:continue
    while len(loop)>2: # clip the sharpest ear each time
        V_=M.v[loop];dg_=np.linalg.norm(np.roll(V_,1,0)-np.roll(V_,-1,0),axis=1);j_=int(dg_.argmin());caps.append([loop[j_-1],loop[j_],loop[(j_+1)%len(loop)]]);loop.pop(j_)
print('pinhole caps',len(caps));t=np.r_[t,np.array(caps,int).reshape(-1,3)];u=np.unique(t);r=np.full(len(M.v),-1);r[u]=np.arange(len(u));w=M.w[u]
np.savez('lean.npz',v=M.v[u],t=r[t],ids=M.ids[u],mix=M.mix[u],wp=w.indptr,wi=w.indices,wd=w.data,**{'mo_'+k:a[u] for k,a in M.mo.items()})
L=np.load('labels.npz');S_=L['s'][u].copy();i=list(L['keys']).index('latissimus_dorsi');S_[(np.abs(M.v[u,0])<.035)&(M.v[u,1]>1.2)&(M.ids[u]==-1),i]=0;np.savez('lean-labels.npz',keys=L['keys'],s=S_);print(len(M.t),len(l['t']),len(t))
