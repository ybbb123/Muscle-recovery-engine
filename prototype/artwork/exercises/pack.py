"""Packs the movements and equipment for the browser: move-<id>.bin and kit.bin (gzip). usage: pack.py <outdir> [ids]"""
from paths import *
import sys,json,gzip,glob,os,numpy as np
from multiprocessing import Pool
from scipy.spatial.transform import Rotation as Ro
from pose import *
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True)
PAR=[BI.get(meta['head'][b].get('parent'),-1) for b in BN];HEAD=np.array([meta['head'][b]['p'] for b in BN]);KEYS=(1,4,6,8,12,16,22,30,42,60)
def blob(js,blocks):
    pay=b'';js['blocks']=[]
    for n,a in blocks:
        pay+=b'\0'*(-len(pay)%4);js['blocks'].append([n,str(a.dtype),len(pay),int(a.size)]);pay+=a.tobytes()
    h=json.dumps(js,separators=(',',':')).encode();h+=b' '*(-len(h)%4);return gzip.compress(np.uint32([len(h)]).tobytes()+h+pay,9,mtime=0)
BAS={}
def basis(k,n,turn=1):
    """periodic cubic B-spline through n frames"""
    if (k,n,turn) not in BAS:
        A=np.zeros((n,k))
        for i in range(n):
            x=i/n*k;j=int(x);t=x-j
            for o,w in zip((-1,0,1,2),((1-t)**3/6,(3*t**3-6*t*t+4)/6,(-3*t**3+3*t*t+3*t+1)/6,t**3/6)):A[i,(j+o)%k]+=w*(turn if not 0<=j+o<k else 1)
        BAS[k,n,turn]=(A,np.linalg.pinv(A))
    return BAS[k,n,turn]
def track(y,tol,turn=1):
    n=len(y)
    for k in KEYS:
        if k==1 and turn<0:continue
        if k==1:c=(y.max(0)+y.min(0))[None]/2;e=y-c
        else:A,P=basis(k,n,turn);c=P@y;e=A@c-y
        if abs(e).max()<=tol:break
    return c,abs(e).max()
def order(b):
    d=0
    while PAR[b]>=0:b=PAR[b];d+=1
    return d
DEPTH=[order(b) for b in range(len(BN))]
def crease(p,f,cos=np.cos(np.radians(34))):
    """weld, then split normals at sharp edges"""
    q,i=np.unique(np.round(p,5),axis=0,return_inverse=True);f=i.ravel()[f];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    n=np.cross(q[f[:,1]]-q[f[:,0]],q[f[:,2]]-q[f[:,0]]);a=np.linalg.norm(n,axis=1);f=f[a>1e-12];n=n[a>1e-12];u=n/np.linalg.norm(n,axis=1,keepdims=True)
    at=[[] for _ in q]
    for k,t in enumerate(f):
        for v in t:at[v].append(k)
    V={};P=[];N=[];F=np.zeros_like(f)
    for k,t in enumerate(f):
        for c,v in enumerate(t):
            g=np.array(at[v]);m=n[g][u[g]@u[k]>cos].sum(0);m/=np.linalg.norm(m);key=(v,*np.round(m*60).astype(int))
            if key not in V:V[key]=len(P);P.append(q[v]);N.append(m)
            F[k,c]=V[key]
    return np.array(P),np.array(N),F
def kit():
    G=json.load(open('dump/geos.json'));gs=[];p=[];nn=[];ii=[];a=b=0
    for k,g in G.items():
        P,N,F=crease(np.array(g['p']).reshape(-1,3),np.array(g['i']).reshape(-1,3));lo=P.min(0);s=max((P.max(0)-lo).max(),1e-6);gs.append([a,len(P),b,F.size,*np.round(lo,5).tolist(),round(float(s),5)])
        p.append(np.round((P-lo)/s*65535).astype(np.uint16));nn.append(np.round(N*127).astype(np.int8));ii.append(F.astype(np.uint16).ravel());a+=len(P);b+=F.size
    d=blob(dict(geos=gs),[('pos',np.vstack(p)),('normal',np.vstack(nn)),('index',np.concatenate(ii))]);open(OUT+'/kit.bin','wb').write(d);print('kit',a,b//3,len(d)/1e6)
M=None
def one(f):
    global M
    if M is None:M=Model()
    ex=json.load(open(f));n=ex['n'];K=np.array([fr['k'] for fr in ex['frames']]).reshape(n,-1,3,4);GI={k:i for i,k in enumerate(GEO)}
    R=K[...,:3];T=K[...,3];nb=len(BN);co=[];cnt=[];worst=0
    root=[b for b in range(nb) if PAR[b]<0];qs=np.zeros((n,nb,4));tr=np.zeros((n,nb,3))
    for b in range(nb):
        p=PAR[b];r=R[:,b] if p<0 else np.einsum('nji,njk->nik',R[:,p],R[:,b]);t=T[:,b] if p<0 else np.einsum('nji,nj->ni',R[:,p],T[:,b]-T[:,p])
        q=Ro.from_matrix(r).as_quat()
        for i in range(1,n):
            if q[i]@q[i-1]<0:q[i]*=-1
        qs[:,b]=q;tr[:,b]=t-(HEAD[b]-np.einsum('nij,j->ni',r,HEAD[b]))
    slide=[b for b in range(nb) if abs(tr[:,b]).max()>1.2e-3]
    for b in range(nb):
        q=qs[:,b];turn=1 if q[0]@q[-1]>0 else -1  # a full turn ends on the negated quaternion
        c,e=track(q,.0006 if DEPTH[b]<9 else .002,turn)
        if e>.006:print('jump',ex['id'],BN[b],e);c,e,turn=q,0,1
        co.append(np.round(c/1.1*32767).astype(np.int16));cnt.append(len(c)+(128 if turn<0 else 0));worst=max(worst,e)
    sl=[];scnt=[]
    for b in slide:c,e=track(tr[:,b],.0004);sl.append(c.astype(np.float32));scnt.append(len(c))
    # corrective shapes
    names=sorted({k for fr in ex['frames'] for k in fr['c']});mc=[];mcnt=[]
    for k in names:c,_=track(np.array([[fr['c'].get(k,0)] for fr in ex['frames']]),.02);mc.append(c.astype(np.float32));mcnt.append(len(c))
    # equipment: pieces that move together share a body
    E=lambda a:np.concatenate([np.array(a,float).reshape(-1,3,4),np.tile([[[0,0,0,1.]]],(len(a),1,1))],1)
    pcs=[]
    for r in ex['rigid']:
        for q in r['pieces']:pcs.append((q['g'],q['m'],np.repeat(E([q['x']]),n,0)))
    for h in ex['held']:
        A=E([fr['at'][h['attach']] for fr in ex['frames']])
        for q in h['pieces']:pcs.append((q['g'],q['m'],A@E([q['x']])))
    swaps=0
    for d in range(len(ex['frames'][0]['dyn'])):
        L=[fr['dyn'][d] for fr in ex['frames']];m=max(map(len,L))
        for j in range(m):
            # a piece whose shape changes from frame to frame becomes one piece per shape, hidden while unused
            use={}
            for i,l in enumerate(L):
                if j<len(l):use.setdefault((l[j]['g'],l[j]['m']),{})[i]=l[j]['x']
            if len(use)>1 or len(next(iter(use.values())))<n:swaps+=1
            for (g,mt),x in use.items():
                Z0=[0]*12
                pcs.append((g,mt,E([x.get(i,Z0) for i in range(n)])))
    B=[];PX=[];we=0
    for g,mt,X in pcs:
        X0=X[0];D=X@np.linalg.pinv(X0)
        if abs(D[:,:3,:3]@D[:,:3,:3].transpose(0,2,1)-np.eye(3)).max()>.004:X0=np.eye(4);D=X  # stretches, such as a cable
        k=next((k for k,Y in enumerate(B) if abs(Y-D).max()<3e-4),None)
        if k is None:k=len(B);B.append(D)
        PX.append((GI[g],MATS.index(mt),k,X0[:3].ravel()))
    bc=[];bcnt=[]
    for D in B:
        y=D[:,:3].reshape(n,12);c,e=track(y,.0005)
        if e>.004:c,e=y,0  # jumps: keep every frame
        bc.append(c.astype(np.float32));bcnt.append(len(c));we=max(we,e)
    ks=np.linspace(0,n-1,9).astype(int);V=np.vstack([M.at(ex['frames'][k])[::53] for k in ks]);g=np.random.default_rng(1).normal(size=(160,3));g/=np.linalg.norm(g,axis=1,keepdims=True);V=V[np.unique((V@g.T).argmax(0))];FR=np.array(ex['frame']).reshape(-1,3);FR=FR[np.unique((FR@g.T).argmax(0))]
    Z=lambda l,t:np.concatenate([x.ravel() for x in l]).astype(t) if l else np.zeros(0,t)
    js=dict(id=ex['id'],duration=ex['duration'],mid=round(ex['mid'],4),cam=CAMS[str(ex['id'])],slideKeys=scnt,morphs=names,morphKeys=mcnt,bodies=bcnt,slideAt=slide,pieces=[[a,b,c] for a,b,c,_ in PX])
    d=blob(js,[('keys',np.uint8(cnt)),('quat',Z(co,np.int16)),('slide',Z(sl,np.float32)),('morph',Z(mc,np.float32)),('body',Z(bc,np.float32)),('piece',Z([x for *_,x in PX],np.float32)),('hull',V.astype(np.float32).ravel()),('frame',np.float32(FR).ravel())])
    open(f"{OUT}/move-{ex['id']}.bin",'wb').write(d);return ex['id'],len(d),len(slide),len(B),len(PX),swaps,float(worst),float(we),sum(cnt)
CAMS=json.load(open(HERE/'cams.json'));MATS='frame frameDark pad rubber handle plate plateFace grip steel steelDark cable rope hole stack pulley mat band'.split()
if __name__=='__main__' or True:
    GEO=list(json.load(open('dump/geos.json')))
if __name__=='__main__':
    ids=sys.argv[2].split(',') if len(sys.argv)>2 else [os.path.basename(f)[:-5] for f in glob.glob('dump/[0-9]*.json')]
    if len(sys.argv)<3:kit()
    with Pool(4) as p:
        r=list(p.imap_unordered(one,[f'dump/{i}.json' for i in ids]))
    for x in sorted(r,key=lambda x:-x[1])[:12]:print(x)
    print(len(r),'total MB',sum(x[1] for x in r)/1e6,'swaps',[x[0] for x in r if x[5]],'worst quat',max(x[6] for x in r),'body',max(x[7] for x in r))
    if len(sys.argv)<3:
        # the app's own roles, or Tenset's where the app has none
        R=json.load(open('roles.json'));open(OUT+'/moves.json','w').write(json.dumps({x[0]:None if R[str(x[0])]['source']=='app' else {k:R[str(x[0])][k] for k in('primary','secondary')} for x in sorted(r)},separators=(',',':'))+'\n')
