"""Pick each exercise's camera: the angle near the authored one that best shows the worked muscles and the movement. Writes cams.json."""
from paths import *
import sys,glob,math,trimesh
from pose import *
ROLES=json.load(open('roles.json'));CAT={m['id']:{**m,**ROLES.get(str(m['id']),{})} for m in json.load(open(REPO+'prototype/static/catalogue.json'))}
M=Model();L=np.load('lean-labels.npz');ks=list(L['keys']);S=L['s'].astype(np.float32);rng=np.random.default_rng(1)
ids=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else sorted(int(f.split('/')[1][:-5]) for f in glob.glob('dump/[0-9]*.json'))
part,parts=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>2 else (0,1);out={}
def view(az,el):
    a=math.radians(az);d=np.array([math.sin(a),el,math.cos(a)]);return d/np.linalg.norm(d)
for i in ids[part::parts]:
    ex=json.load(open(f'dump/{i}.json'));m=CAT[i];h=ex['cams']['hero'];n=ex['n'];tem=ex['tempo'];bot=(tem[3]/2+tem[0]+tem[1]/2)/sum(tem)
    sets=[]
    for role in('primary','secondary'):
        g=[ks.index(x) for x in m.get(role) or []];q=np.flatnonzero(S[:,g].sum(1)>.5) if g else np.array([],int);sets.append(q if len(q)<700 else rng.choice(q,700,False))
    C=[(h['az']+da,el) for da in range(-75,76,15) for el in sorted({round(h['elev'],2),.12,.28,.45,.65,.85})]
    vis=np.zeros((len(C),2));side=ex.get('side')
    for u in(0,bot):
        k=int(u*n)%n;P=M.at(ex['frames'][k]);tm=trimesh.Trimesh(P,M.t,process=False);N=np.array(tm.vertex_normals)
        pv=[];pt=[];c=0
        for _,a,f,_ in props(ex,k):pv.append(a);pt.append(f+c);c+=len(a)
        A=trimesh.Trimesh(np.vstack([P]+pv),np.vstack([M.t]+[x+len(P) for x in pt]),process=False)
        for r,q in enumerate(sets):
            if not len(q):continue
            if m['laterality']=='unilateral' and side:q=q[(M.v[q,0]>0)==(side=='l')]
            for j,(az,el) in enumerate(C):
                d=view(az,el);cs=N[q]@d;f=np.flatnonzero(cs>.05);hit=A.ray.intersects_any(P[q[f]]+N[q[f]]*.002+d*.001,np.tile(d,(len(f),1)));vis[j,r]+=(cs[f]*~hit).sum()/len(q)
    # how much of the travel is seen side on
    K=np.array([f['k'] for f in ex['frames'][::6]]).reshape(-1,len(BN),3,4);mv=0;tot=1e-6;tr=[]
    for b in('wrist_L','wrist_R','foot_L','foot_R','spine01','head'):
        p=np.array(meta['head'][b]['p']);x=K[:,BI[b],:,:3]@p+K[:,BI[b],:,3];tr.append(x-x.mean(0))
    Q=M.at(ex['frames'][0])[::301];Q=Q-Q.mean(0);QE=(Q**2).sum()
    T=np.vstack(tr);E3=(T**2).sum()
    sc=[]
    for j,(az,el) in enumerate(C):
        d=view(az,el);mo=1-((T@d)**2).sum()/max(E3,1e-9) if E3>.02 else 1
        v=vis[j]/np.maximum(vis.max(0),1e-6);da=abs(az-h['az']);long=math.sqrt(max(0,1-((Q@d)**2).sum()/QE));sc.append(.9*long+v[0]*1.0+.3*v[1]*(len(sets[1])>0)+.45*mo-.0035*da-.25*abs(el-h['elev'])-.25*max(0,el-.6))
    j=int(np.argmax(sc));j0=C.index((h['az'],round(h['elev'],2)));
    if sc[j]-sc[j0]<.06:j=j0
    out[i]=[C[j][0],C[j][1]];print(i,m['name'],'|',h['az'],round(h['elev'],2),'->',C[j],np.round([sc[j0],sc[j]],2),np.round(vis[[j0,j],0],2),flush=True)
json.dump(out,open(f'cams{part}.json','w'))
