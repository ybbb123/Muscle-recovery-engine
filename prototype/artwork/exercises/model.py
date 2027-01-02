"""Join the fitted muscles with one continuous inner body whose hands and feet come to the surface. Writes model.npz."""
import numpy as np,scipy.sparse as sp,json
from skin import *
d=np.load('bind0.npz');B=body();H={k:np.array(v['p']) for k,v in meta['head'].items()}
nB=len(BN)
# weld
V=B['v'];_,u,inv=np.unique(np.round(V*1e5),axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
n=len(u);T=inv[B['t']];T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
W=sp.csr_matrix((B['sw'][u].ravel(),(np.repeat(np.arange(n),4),B['si'][u].ravel())),(n,nB)).toarray()
MN=list(B['mo']);F=np.c_[V[u],W,B['mix'][u],np.hstack([B['mo'][m][u] for m in MN])]
def adj(T,n):
    e=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();A.data[:]=1
    return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def sub(F,T):
    e=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);q,i=np.unique(e,axis=0,return_inverse=True);i=i.ravel()+len(F);m=len(T);a,b,c=i[:m],i[m:2*m],i[2*m:]
    return np.vstack([F,(F[q[:,0]]+F[q[:,1]])/2]),np.vstack([np.c_[T[:,0],a,c],np.c_[a,T[:,1],b],np.c_[c,b,T[:,2]],np.c_[a,b,c]])
hd=W[:,[i for i,b in enumerate(BN) if b=='head']].sum(1)
T=T[~((hd[T].max(1)>.6)&(F[T][:,:,1].mean(1)>1.655))]
def smoothx(F,T,k):
    D=adj(T,len(F));x=F[:,:3]
    for _ in range(k):x=x+.5*(D@x-x);x=x-.52*(D@x-x)
    F=F.copy();F[:,:3]=x;return F
F,T=sub(F,T);F=smoothx(F,T,3)
ext=(W@np.array([b.startswith(('wrist','finger','metacarpal','foot','toe')) for b in BN]))
# second level only on hands and feet would crack, so refine everything once more there is no need: 200k faces
x=F[:,:3]
def nrm(V,T):
    f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);o=np.zeros_like(V)
    for k in range(3):np.add.at(o,T[:,k],f)
    return o/np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-12)
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def limb(x,a,b):
    """distance along the limb past the joint, signed (m), and axis point"""
    o=np.full(len(x),-9.);c=np.zeros_like(x)
    for s in 'LR':
        A,Bn=H[a+'_'+s],H[b+'_'+s];ax=(Bn-A)/np.linalg.norm(Bn-A);q=(x[:,0]*(1 if s=='L' else -1)>0);al=(x-Bn)@ax;o[q]=al[q];c[q]=(Bn+np.outer(al,ax))[q]
    return o,c
wa,wc=limb(x,'lowerarm01','wrist');arm=abs(x[:,0])>.40
aa,ac=limb(x,'lowerleg01','foot');leg=x[:,1]<.5
off=np.full(len(x),.0085);off[x[:,1]>1.5]=.008
# the inner body comes to the surface over the groin, where the muscle ends are lumpy
g_=st(.80,.87,x[:,1])*(1-st(.935,.985,x[:,1]))*(1-st(.055,.10,abs(x[:,0])));off=off-g_*.0125
off=np.where(arm,.011*(1-st(-.075,-.012,wa)),off);off=np.where(leg,.011*(1-st(-.085,-.02,aa)),off)
N=nrm(x,T);sx=np.sign(x[:,0])
i_=st(.15,.6,-N[:,0]*sx)*st(.62,.72,x[:,1])*(1-st(.88,.93,x[:,1]))*(abs(x[:,0])<.2)*st(-.06,-.02,x[:,2]);off=off*(1-i_)-.0025*i_
b_=st(.45,.8,N[:,0]*sx)*st(1.17,1.23,x[:,1])*(1-st(1.33,1.38,x[:,1]))*(abs(x[:,0])<.2)*st(-.05,-.01,x[:,2]);off=off*(1-b_)-.0015*b_
x=x-N*off[:,None];F[:,:3]=x
D=adj(T,len(F));m=(off>.008)[:,None]
for _ in range(6):F[:,:3]+=.4*m*(D@F[:,:3]-F[:,:3])
# muscles: tuck the cut ends under the wrist and ankle
r=d['r'].copy()
NM={int(k_):v_ for k_,v_ in json.load(open('names.json')).items()};sr=np.array([NM.get(i,'').startswith('serratus') for i in range(600)])[d['ids']]
nr=nrm(r,d['t']);r[sr]-=nr[sr]*.005
wa,wc=limb(r,'lowerarm01','wrist');am=(d['grp']==1)
k=st(-.085,-.02,wa)*am*.42;r=wc*k[:,None]+r*(1-k[:,None])
aa,ac=limb(r,'lowerleg01','foot');am=(r[:,1]<.5)
k=st(-.10,-.03,aa)*am*.42;r=ac*k[:,None]+r*(1-k[:,None])
t=d['t'];c=r[t].mean(1);wa,_=limb(c,'lowerarm01','wrist');aa,_=limb(c,'lowerleg01','foot')
t=t[~((d['grp'][t[:,0]]==1)&(wa>-.008))&~((c[:,1]<.5)&(aa>-.008))]
Wc=sp.csr_matrix((d['wd'],d['wi'],d['wp']),(len(r),nB))
ids=np.r_[d['ids'],np.full(len(F),-1)]
v=np.vstack([r,F[:,:3]]);t=np.vstack([t,T+len(r)]);w=sp.vstack([Wc,sp.csr_matrix(F[:,3:3+nB])]).tocsr()
used=np.unique(t);re=np.full(len(v),-1);re[used]=np.arange(len(used))
mo={m:np.vstack([d['mo_'+m],F[:,4+nB+3*i:7+nB+3*i]])[used] for i,m in enumerate(MN)}
w=w[used];mix=np.r_[d['mix'],F[:,3+nB]][used]
np.savez('model.npz',v=v[used],t=re[t],ids=ids[used],mix=mix,wp=w.indptr,wi=w.indices,wd=w.data,**{'mo_'+m:a for m,a in mo.items()})
print(len(used),len(t),MN)
