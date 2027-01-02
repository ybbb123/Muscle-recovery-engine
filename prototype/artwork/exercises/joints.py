from paths import *
import json,re,sys,numpy as np,bpy
from mathutils import Matrix,Vector
import math
F=FIGURE
meta=json.load(open(F+'human-muscle-rig.json'));J={j['name']:j for j in meta['joints']}
P={'upper_arm':{'abduction':8},'forearm':{'flexion':12},'thigh':{'abduction':3}}
def rot(n):
    m=Matrix.Identity(3)
    for d,ax in J[n]['dof'].items():
        m=m@Matrix.Rotation(math.radians(P.get(n[:-2],{}).get(d,0)),3,Vector(ax))
    return m
def world(n):
    j=J[n];R=Matrix.Translation(Vector(j['position']))@rot(n).to_4x4()@Matrix.Translation(-Vector(j['position']))
    return world(j['parent'])@R if j['parent'] else R
src=open(REPO+'prototype/artwork/figure.py').read()
i=src.index('def warp(v):');k=src.index('    return v\n',i)+13
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
exec(src[i:k])
out={}
for n,j in J.items():
    p=world(n)@Vector(j['position']);b=np.array([[p[0],-p[2],p[1]]]);w=warp(b)[0];out[n]=[w[0],w[2],-w[1]]
json.dump(out,open('clayjoints.json','w'))
T=json.load(open('dump/body.json'))['head']
if __name__=='__main__':
  for a,b in [('pelvis','root'),('spine_01','spine05'),('spine_02','spine04'),('spine_03','spine03'),('spine_04','spine02'),('spine_05','spine01'),('neck_01','neck01'),('neck_02','neck02'),('head','head'),('clavicle_l','clavicle_L'),('upper_arm_l','upperarm01_L'),('forearm_l','lowerarm01_L'),('hand_l','wrist_L'),('middle_01_l','finger3-1_L'),('thigh_l','upperleg01_L'),('shin_l','lowerleg01_L'),('foot_l','foot_L'),('toes_l','toe1-1_L')]:
    print(a,np.round(out[a],3),b,np.round(T[b]['p'],3))
