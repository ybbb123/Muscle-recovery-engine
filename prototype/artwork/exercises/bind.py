import json,numpy as np,scipy.sparse as sp
from scipy.spatial import cKDTree
from skin import *
CJ=json.load(open('clayjoints.json'));NM={int(k):v for k,v in json.load(open('names.json')).items()}
B=body();H={k:np.array(v['p']) for k,v in meta['head'].items()}
n=len(B['v']);W=sp.csr_matrix((B['sw'].ravel(),(np.repeat(np.arange(n),4),B['si'].ravel())),(n,len(BN)))
# G: Tenset rest to clay space, one affine per bone
cj=lambda s:np.array(CJ[s])
G={}
def seg(a0,a1,b0,b1,radial):
    """maps point a0->b0, a1->b1, minimal turn, axial stretch, radial scale"""
    a=a1-a0;b=b1-b0;la,lb=np.linalg.norm(a),np.linalg.norm(b);a/=la;b/=lb
    c=np.cross(a,b);K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]);R=np.eye(3)+K+K@K/(1+a@b)
    S=np.eye(3)*radial+np.outer(a,a)*(lb/la-radial);M=R@S
    return np.c_[M,b0-M@a0]
fl=lambda p,s:p*[s,1,1]
SC=.90
HW={'neck01':0,'neck02':.3,'neck03':.65,'head':1}
d=np.load('clay.npz');v=d['v'].astype(float);t=d['t'];ids=d['ids']
hv=v[ids==480];hv=hv[hv[:,1]>1.44];bv=B['v'][(B['v'][:,1]>1.60)&(B['v'][:,1]<1.9)&(abs(B['v'][:,0])<.09)]
HS=(hv[:,1].max()-1.46)/(bv[:,1].max()-1.645)
mid=lambda q:np.array([0,q[:,1].max(),(q[:,2].max()+q[:,2].min())/2])
SH=.90
HG=np.c_[np.eye(3)*SH,mid(hv)-SH*mid(bv)];print('head',HS,hv.min(0),hv.max(0),bv.min(0),bv.max(0))
hipT=(H['upperleg01_L']+H['upperleg01_R'])/2;hipC=cj('thigh_l')*[0,1,1]
shT=H['upperarm01_L']*[0,1,1];shC=cj('upper_arm_l')*[0,1,1]
def torso(xs):
    sy=(shC[1]-hipC[1])/(shT[1]-hipT[1]);M=np.diag([xs,sy,SC]);
    # shear z along y so hips and shoulders both line up
    M[2,1]=((shC[2]-hipC[2])-SC*(shT[2]-hipT[2]))/(shT[1]-hipT[1])
    return np.c_[M,hipC-M@hipT]
xs=cj('upper_arm_l')[0]/H['upperarm01_L'][0]
tor=torso(.86)
for b in BN:
    s=1 if b.endswith('_L') else -1;sd='_L' if s==1 else '_R';k=b[:-2] if b[-2:] in('_L','_R') else b
    c=lambda q:fl(cj(q+'_l'),s);h=lambda q:H[q+sd]
    if k.startswith('upperleg'):g=seg(h('upperleg01'),h('lowerleg01'),c('thigh'),c('shin'),SC)
    elif k.startswith('lowerleg'):g=seg(h('lowerleg01'),h('foot'),c('shin'),c('foot'),SC)
    elif k.startswith(('foot','toe')):
        g=np.c_[np.eye(3)*SC,c('foot')-SC*h('foot')]
    elif k.startswith('upperarm'):g=seg(h('upperarm01'),h('lowerarm01'),c('upper_arm'),c('forearm'),SC)
    elif k.startswith('lowerarm'):g=seg(h('lowerarm01'),h('wrist'),c('forearm'),c('hand'),SC)
    elif k.startswith(('wrist','finger','metacarpal')):g=seg(h('wrist'),h('finger3-1'),c('hand'),c('middle_01'),SC)
    elif k.startswith(('neck','head')):
        g=np.c_[np.eye(3)*SC,cj('neck_01')+(0,.0,0)-SC*H['neck01']]
        g=seg(H['neck01'],H['head'],cj('neck_01'),cj('head'),SC)
        g=HG if k=='head' else np.c_[np.eye(3)*SC,HG[:,3]*HW[k]+(cj('neck_01')-SC*H['neck01'])*(1-HW[k])]
    elif k.startswith(('clavicle','shoulder')):
        g=tor.copy();g[:,3]+=(c('upper_arm')-(tor[:,:3]@h('upperarm01')+tor[:,3]))*(1 if k.startswith('shoulder') else .5)
    else:g=tor
    G[b]=g
G=np.array([G[b] for b in BN])
def lbs(v,w,K):
    M=(w@K.reshape(len(K),12)).reshape(-1,3,4);return np.einsum('nij,nj->ni',M[:,:,:3],v)+M[:,:,3],M
tc,_=lbs(B['v'],W,G)          # Tenset body in clay pose and proportions
N=np.array([NM.get(i,'?') for i in range(600)])[ids]
base=np.array([x[:-2] if x[-2:] in('_l','_r') else x for x in N])
col=lambda *p:np.asarray(W[:,[i for i,b in enumerate(BN) if b.startswith(p)]].sum(1)).ravel()
arm=col('upperarm','lowerarm','wrist','finger','metacarpal');leg=col('upperleg','lowerleg','foot','toe');hd=col('head','neck')
def has(*k):return np.any([np.char.startswith(base,i) for i in k],0)
ARM=has('biceps_brachii','triceps','brachialis','brachioradialis','flexor_carpi','flexor_digitorum_sup','flexor_digitorum_prof','palmaris','pronator','extensor_carpi','extensor_digitorum','thumb','anconeus','supinator','coracobr','flexor_poll') & (abs(v[:,0])>.12)
yy=v[:,1];xx=abs(v[:,0]);GEO=(yy<1.2)&(xx>np.interp(yy,[.85,1.0,1.1,1.2],[.2,.19,.2,.2]))&(yy>.7)
ARM|=GEO
ARM&=yy>.7
DROP=has('semispinalis','splenius','rectus_capitis','obliquus_cap','longissimus','levator_scap')&(yy>1.40)
LEG=~ARM&(has('vastus','rectus_fem','adductor','gracilis','sartorius','biceps_fem','semi','gastro','soleus','tibialis','tibia','patella','calcaneal','fibularis','popliteus','extensor_digitorum_l','extensor_hall','flexor_hall','iliotibial')|(v[:,1]<.7)&(abs(v[:,0])<.2))
HEAD=base=='head'
side=np.sign(v[:,0]);ts=np.sign(tc[:,0])
grp=np.full(len(v),0);grp[ARM]=1;grp[LEG]=2;grp[HEAD]=3
ok={0:(arm<.85)&(leg<.97),1:arm>.15,2:leg>.1,3:hd>.5}
idx=np.zeros((len(v),12),int);dist=np.zeros((len(v),12))
# mesh normals
def nrm(V,T):
    f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);o=np.zeros_like(V)
    for k in range(3):np.add.at(o,T[:,k],f)
    return o/np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-12)
for g in range(4):
    for s in(-1,1):
        q=np.flatnonzero((grp==g)&((v[:,0]>=0)==(s>0)))
        if not len(q):continue
        c=np.flatnonzero(ok[g]&((tc[:,0]*s>-.003)));D_,I_=cKDTree(tc[c]).query(v[q],12);idx[q]=c[I_];dist[q]=D_
h=dist[:,:1]+.012;w=np.exp(-((dist-dist[:,:1])/(.35*h))**2);w/=w.sum(1,keepdims=True)
S=sp.csr_matrix((w.ravel(),(np.repeat(np.arange(len(v)),12),idx.ravel())),(len(v),n))
# smooth in space so layered muscles move as one sheet
CW=(S@W).tocsr()
from scipy.sparse.csgraph import connected_components
_,lab_=connected_components(sp.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(len(v),len(v))),directed=False)
CORE=lab_==np.bincount(lab_).argmax()

tree=cKDTree(v)
rng=np.random.default_rng(0);pick=rng.choice(len(v),min(len(v),40000),False)
gs=np.where(grp==2,0,grp)
def spatial(X,r):
    """gaussian filter of a per-vertex field through a 40k point subset, kept within a group and a side"""
    out=np.zeros_like(X)
    for g in range(4):
        for s in(-1,1):
            q=np.flatnonzero((gs==g)&((v[:,0]>=0)==(s>0)));p=pick[(gs[pick]==g)&((v[pick,0]>=0)==(s>0))]
            if not len(q) or not len(p):continue
            a,b=cKDTree(v[p]).query(v[q],24);k=np.exp(-((a-a[:,:1])/r)**2);k/=np.maximum(k.sum(1,keepdims=True),1e-9)
            out[q]=sp.csr_matrix((k.ravel(),(np.repeat(np.arange(len(q)),24),b.ravel())),(len(q),len(p)))@X[p]
    return out
X=spatial(CW.toarray(),.014);X[X<.004]=0;X/=X.sum(1,keepdims=True);CW=sp.csr_matrix(X)
# clay into the Tenset rest pose
M=(CW@G.reshape(len(G),12)).reshape(-1,3,4);r=np.linalg.solve(M[:,:,:3],(v-M[:,:,3])[...,None])[...,0]
# low-frequency fit to the Tenset surface, so the body meets benches, bars and floor where the movement expects it
import trimesh
TM=trimesh.Trimesh(B['v'],B['t'],process=False);FN=np.array(TM.face_normals)
bc=np.array(TM.triangles_center);bt=cKDTree(bc)
fit=np.zeros_like(r)
for it in range(3):
    R=r+fit;NR=nrm(R,t);CM=trimesh.Trimesh(R,t,process=False)
    out=np.zeros(len(R),bool);p=rng.choice(len(R),120000,False)
    hit=CM.ray.intersects_any(R[p]+NR[p]*.0015,NR[p]);p=p[~hit]
    dd,jj=bt.query(R[p],8);al=(NR[p][:,None]*FN[jj]).sum(-1)
    cost=dd+np.where(al>.35,0,1.0);k=cost.argmin(1);ok_=cost[np.arange(len(p)),k]<.06
    p=p[ok_];f=jj[ok_,k[ok_]];nn=FN[f];off=((bc[f]-R[p])*nn).sum(1)[:,None]*nn
    step=np.zeros_like(r)
    for g in range(4):
        for s in(-1,1):
            q=np.flatnonzero((gs==g)&((v[:,0]>=0)==(s>0)));m=np.flatnonzero((gs[p]==g)&((v[p,0]*s>=-.06)))
            if g==3 or len(m)<100:continue
            m=m[rng.permutation(len(m))[:3000]]
            for c0 in range(0,len(q),20000):
                qq=q[c0:c0+20000];d2=((R[qq][:,None,:]-R[p[m]][None])**2).sum(-1) if 0 else (R[qq]**2).sum(1)[:,None]+(R[p[m]]**2).sum(1)[None]-2*R[qq]@R[p[m]].T
                kk=np.exp(-d2/(2*.05**2))+1e-9;step[qq]=(kk@off[m])/kk.sum(1,keepdims=True)
    print('fit',it,np.abs(off).mean(),np.linalg.norm(step,axis=1).mean());fit+=step
r=r+.85*fit
MO={m:(S@B['mo'][m]) for m in B['mo']};mx=S@B['mix']
Y=np.c_[np.hstack([MO[m] for m in MO]),mx];Y=spatial(Y,.014)
# drop only the deep neck muscles that stand proud of the surface
dn,jn_=bt.query(r);proud=((r-bc[jn_])*FN[jn_]).sum(1)>.0
t=t[~(DROP&proud&(N!='head'))[t].any(1)|np.isin(t[:,0],np.flatnonzero(CORE))]
# shoulders and hips: one shared, wider blend in the spread rest pose, where touching parts really are neighbours
def wide(X,ctr,r0,r1,rad,sub):
    d_=np.min([np.linalg.norm(r-c,axis=1) for c in ctr],0);a=1-np.clip((d_-r0)/(r1-r0),0,1);a=a*a*(3-2*a);q=np.flatnonzero(a>0)
    near=np.flatnonzero(d_<r1+.05);p=near[rng.permutation(len(near))[:sub]];out=X.copy()
    for s_ in(-1,1):
        qq=q[(r[q,0]>=0)==(s_>0)];pp=p[r[p,0]*s_>=-.004];
        for c0 in range(0,len(qq),8000):
            z=qq[c0:c0+8000];d2=(r[z]**2).sum(1)[:,None]+(r[pp]**2).sum(1)[None]-2*r[z]@r[pp].T;k=np.exp(-d2/(2*rad**2))+1e-12;out[z]=X[z]*(1-a[z,None])+a[z,None]*(k@X[pp]/k.sum(1,keepdims=True))
    return out
Z=np.c_[CW.toarray(),Y]
Z=wide(Z,[H['upperarm01_L']+(0,-.02,0),H['upperarm01_R']+(0,-.02,0)],.11,.2,.022,6000)
Z=wide(Z,[H['upperleg01_L'],H['upperleg01_R']],.10,.19,.022,6000)
X=Z[:,:len(BN)];X[X<.003]=0;X/=X.sum(1,keepdims=True);CW=sp.csr_matrix(X);Y=Z[:,len(BN):]
np.savez('bind0.npz',r=r,t=t,ids=ids,grp=grp,wp=CW.indptr,wi=CW.indices,wd=CW.data,mix=Y[:,-1],**{'mo_'+m:Y[:,3*i:3*i+3] for i,m in enumerate(MO)})
