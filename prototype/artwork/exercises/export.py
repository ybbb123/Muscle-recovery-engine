"""Packs the clay figure for the browser: clay.bin. usage: export.py <faces> <out>"""
import os,sys,json,numpy as np,fast_simplification as fs,scipy.sparse as sp
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
from pose import *
want=int(sys.argv[1]);out=sys.argv[2];M=Model();v,t=M.v,M.t;L=np.load('lean-labels.npz')
def nrm(V,T):
    f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);o=np.zeros_like(V)
    for k in range(3):np.add.at(o,T[:,k],f)
    return o/np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-12)
N=nrm(v,t);n=len(v);_,lab=connected_components(sp.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(n,n)),directed=False)
tl=lab[t[:,0]];o=np.argsort(tl,kind='stable');A=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)/2
# hands, feet and head keep more triangles than the broad muscles
fine=(abs(v[t[:,0],0])>.53)|(v[t[:,0],1]<.1);W=A*np.where(fine,3,1);tot=W.sum()
P=[];T=[];src=[];k=0
for g in np.split(o,np.flatnonzero(np.diff(tl[o]))+1):
    f=t[g];u,i=np.unique(f,return_inverse=True);f=i.reshape(-1,3);p=v[u]
    w=int(want*W[g].sum()/tot)
    if len(f)<24:continue
    if max(w,40)<len(f)*.98:p2,f2=fs.simplify(p.astype(np.float32),f.astype(np.int32),target_count=max(w,40),agg=4)
    else:p2,f2=p,f
    src.append(u[cKDTree(p).query(p2)[1]]);P.append(p2);T.append(f2+k);k+=len(p2)
P=np.vstack(P);T=np.vstack(T);src=np.concatenate(src)
# reorder for the vertex cache: sort faces by position, then vertices by first use
c=P[T].mean(1);q=((c-c.min(0))/.02).astype(int);T=T[np.lexsort((q[:,2],q[:,0],q[:,1]))]
_,first=np.unique(T.ravel(),return_index=True);order=T.ravel()[np.sort(first)];re=np.full(len(P),-1);re[order]=np.arange(len(order));T=re[T];P=P[order];src=src[order];m=len(P)
Nn=N[src];lo,hi=P.min(0),P.max(0);S=(hi-lo).max()
w=M.w[src].toarray();B=np.argsort(-w,1)[:,:8];ww=np.take_along_axis(w,B,1);print('lost weight',(1-ww.sum(1)).max());ww/=ww.sum(1,keepdims=True);w8=np.round(ww*255).astype(int);w8[:,0]+=255-w8.sum(1);B[w8==0]=0
def oct(n):
    n=np.where(np.abs(n).sum(1,keepdims=True)<1e-6,[0,1,0],n);n=n/np.abs(n).sum(1,keepdims=True);x,y=n[:,0],n[:,1];neg=n[:,2]<0;sg=lambda a:np.where(a>=0,1,-1);return np.round(np.c_[np.where(neg,(1-abs(y))*sg(x),x),np.where(neg,(1-abs(x))*sg(y),y)]*127).astype(np.int8)
lb=L['s'][src].astype(float);R=np.argsort(-lb,1)[:,:4];rs=np.round(np.clip(np.take_along_axis(lb,R,1),0,1)*255).astype(np.uint8)
kinds=[k for k in meta['morphs'] if k.endswith('_L')];mo=[]
blocks=[];
def add(name,a):blocks.append((name,a))
add('pos',np.round((P-lo)/S*65535).astype(np.uint16));add('normal',oct(Nn));add('bone',B.astype(np.uint8));add('weight',w8.astype(np.uint8));add('mix',np.round(np.clip(M.mix[src],0,1)*255).astype(np.uint8));add('region',R.astype(np.uint8));add('score',rs);add('index',T.astype(np.uint32))
P.astype(np.float32).tofile('P.f32');T.astype(np.uint32).tofile('T.u32');import subprocess;print(subprocess.run(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'shade.mjs')],capture_output=True,text=True));add('shade',np.fromfile('S.u32',np.uint32))
scale={}
for kd in kinds:
    b=kd[:-2];d=np.where(P[:,:1]>=0,M.mo[b+'_L'][src],M.mo[b+'_R'][src]);z=np.flatnonzero(np.abs(d).max(1)>.0004);s=np.abs(d).max();scale[b]=float(s/127);add('mi_'+b,z.astype(np.uint32));add('md_'+b,np.round(d[z]/s*127).astype(np.int8))
js=dict(count=m,faces=len(T),origin=lo.tolist(),size=float(S),bones=[dict(name=b,parent=BI.get(meta['head'][b].get('parent'),-1),head=meta['head'][b]['p']) for b in BN],regions=[str(x) for x in L['keys']],morphs=[k[:-2] for k in kinds],morphScale=scale,blocks=[])
pay=b''
for name,a in blocks:
    pay+=b'\0'*(-len(pay)%4);js['blocks'].append([name,str(a.dtype),len(pay),a.size]);pay+=a.tobytes()
import gzip;h=json.dumps(js,separators=(',',':')).encode();h+=b' '*(-len(h)%4);z=gzip.compress(np.uint32([len(h)]).tobytes()+h+pay,9,mtime=0);open(out,'wb').write(z);print('gz',len(z)/1e6)
print(m,len(T),(len(h)+len(pay))/1e6,{n:a.nbytes//1000 for n,a in blocks});np.savez('web.npz',src=src,P=P,T=T,N=Nn)
