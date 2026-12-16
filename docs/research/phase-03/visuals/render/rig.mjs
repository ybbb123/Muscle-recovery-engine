// Research fixture for Tenset exercise 102. See ../CREDITS.txt for data and media attribution.
// Positive X is the lifter's left, Y up, Z forward. Units are metres and degrees.
const D=Math.PI/180, X=[1,0,0], Y=[0,1,0], Z=[0,0,1];
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const lerp=(a,b,t)=>a+(b-a)*t;
const add=([x,y,z],[i,j,k])=>[x+i,y+j,z+k];
const sub=([x,y,z],[i,j,k])=>[x-i,y-j,z-k];
const mul=([x,y,z],a)=>[a*x,a*y,a*z];
const dot=([x,y,z],[i,j,k])=>x*i+y*j+z*k;
const cross=([x,y,z],[i,j,k])=>[y*k-z*j,z*i-x*k,x*j-y*i];
const length=v=>Math.sqrt(dot(v,v));
const unit=v=>mul(v,1/Math.max(length(v),1e-12));
const angle=(a,b)=>Math.acos(clamp(dot(unit(a),unit(b)),-1,1))/D;
const tr=m=>[m[0],m[3],m[6],m[1],m[4],m[7],m[2],m[5],m[8]];
const apply=(m,[x,y,z])=>[m[0]*x+m[1]*y+m[2]*z,m[3]*x+m[4]*y+m[5]*z,m[6]*x+m[7]*y+m[8]*z];
function product(a,b) {
 const c=[];
 for(let i=0;i<9;i+=3)for(let j=0;j<3;j++)c.push(a[i]*b[j]+a[i+1]*b[j+3]+a[i+2]*b[j+6]);
 return c;
}
const compose=(...m)=>m.reduce(product);
const I=[1,0,0,0,1,0,0,0,1];
function rotation([x,y,z,w]) {
 const k=2/(x*x+y*y+z*z+w*w);
 return [1-k*(y*y+z*z),k*(x*y-w*z),k*(x*z+w*y),
         k*(x*y+w*z),1-k*(x*x+z*z),k*(y*z-w*x),
         k*(x*z-w*y),k*(y*z+w*x),1-k*(x*x+y*y)];
}
function quat(m) {
 const w=Math.sqrt(Math.max(0,1+m[0]+m[4]+m[8]))*.5;
 if(w>1e-4)return [(m[7]-m[5])/(4*w),(m[2]-m[6])/(4*w),(m[3]-m[1])/(4*w),w];
 const i=m[0]>m[4]?(m[0]>m[8]?0:2):(m[4]>m[8]?1:2),j=(i+1)%3,k=(i+2)%3,q=[];
 q[i]=Math.sqrt(1+m[4*i]-m[4*j]-m[4*k])*.5;
 q[j]=(m[3*j+i]+m[3*i+j])/(4*q[i]);
 q[k]=(m[3*k+i]+m[3*i+k])/(4*q[i]);
 q[3]=(m[3*k+j]-m[3*j+k])/(4*q[i]);
 return q;
}
function turn(v,a) {
 const f=a*D*.5;
 return rotation([...mul(unit(v),Math.sin(f)),Math.cos(f)]);
}
function align(a,b) {
 const v=unit(a),u=unit(b),w=1+dot(v,u);
 return w<1e-6?turn(cross(a,Math.abs(v[0])<.9?X:Y),180):rotation([...cross(v,u),w]);
}
function axes(a,b) {
 const u=unit(a),w=unit(cross(u,b));
 return tr([...u,...cross(w,u),...w]);
}
const orient=(a,b,c,d)=>product(axes(c,d),tr(axes(a,b)));
const get3=(v,i)=>[v[3*i],v[3*i+1],v[3*i+2]];

// Read the specific packed GLB at the pinned Tenset revision.
function readModel(bytes,decoder) {
 const view=new DataView(bytes.buffer,bytes.byteOffset);
 if(view.getUint32(0,true)!==0x46546c67)throw Error("Expected GLB");
 const n=view.getUint32(12,true);
 const def=JSON.parse(Array.from(bytes.subarray(20,20+n),v=>String.fromCharCode(v)).join(""));
 const buffers=def.bufferViews.map(spec=>{
   const c=spec.extensions?.EXT_meshopt_compression;
   if(!c) return bytes.slice(n+28+spec.byteOffset,n+28+spec.byteOffset+spec.byteLength);
   const buffer=new Uint8Array(spec.byteLength);
   const begin=n+28+(c.byteOffset||0);
   decoder.decodeGltfBuffer(buffer,c.count,c.byteStride,bytes.subarray(begin,begin+c.byteLength),c.mode,c.filter);
   return buffer;
 });
 function read(i) {
   const a=def.accessors[i],bv=def.bufferViews[a.bufferView];
   const channels={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16}[a.type];
   const kind={5120:Int8Array,5121:Uint8Array,5122:Int16Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType];
   const src=new kind(buffers[a.bufferView].buffer,a.byteOffset||0);
   const stride=bv.byteStride?bv.byteStride/kind.BYTES_PER_ELEMENT:channels;
   const scale=a.normalized?1/({5120:127,5121:255,5122:32767,5123:65535})[a.componentType]:1;
   const data=new Float32Array(a.count*channels);
   for(let j=0;j<a.count;j++)for(let c=0;c<channels;c++)data[j*channels+c]=src[j*stride+c]*scale;
   return data;
 }
 const skin=def.skins[0],root=def.nodes[skin.joints[0]],m=read(skin.inverseBindMatrices);
 const keys=skin.joints.map(n=>def.nodes[n].name);
 const org=add(root.translation,apply(rotation(root.rotation),m.subarray(12,15)));
 const scale=Math.hypot(m[0],m[1],m[2]);
 const parts={};
 for(const node of def.nodes.filter(x=>x.mesh!=null)){
   const p=def.meshes[node.mesh].primitives[0],A=p.attributes;
   const coords=read(A.POSITION);
   for(let j=0;j<coords.length;j++)coords[j]=coords[j]*scale+org[j%3];
   const faces=new Uint32Array(read(p.indices));
   const uv=A.TEXCOORD_0!=null?read(A.TEXCOORD_0):null;
   const colors=read(A.COLOR_0),joints=new Uint8Array(read(A.JOINTS_0)),weights=read(A.WEIGHTS_0);
   const shapes=(p.targets||[]).map(t=>read(t.POSITION).map(x=>x*scale));
   const count=coords.length/3;
   const welded=new Uint32Array(count),known=new Map();
   for(let j=0;j<count;j++){
     const key=get3(coords,j).join(" ");
     if(!known.has(key))known.set(key,j);
     welded[j]=known.get(key);
   }
   parts[node.name]={name:node.name,coords,uv,faces,colors,joints,weights,shapes,count,welded};
 }
 return {keys,parts};
}

// Decode the 54-channel motion v1 convention at the pinned revision.
function channels(motion,bin) {
 if(motion.dofs!==54 || motion.skeleton!=="3223fac938b9" || motion.v!==1)throw Error("Unexpected skeleton");
 const rows=Array.from({length:motion.frames},()=>new Float64Array(54+7*motion.implements.length));
 for(const [idx,v] of motion.fixed)for(const row of rows)row[idx]=v;
 let at=0;
 for(const i of motion.vary){
   let val=0,step=0;
   const scale=i>=54||i<3?.00005:(i===35||i===53?.001:.01);
   for(const row of rows){
     let word=0,b=128,shift=0;
     while(b&128){
       if(at>=bin.length||shift>28)throw Error("Malformed channel");
       b=bin[at++];word|=(b&127)<<shift;shift+=7;
     }
     const delta=(word>>>1)^-(word&1);
     if(row===rows[0])val=delta;
     else{step+=delta;val+=step}
     row[i]=val*scale;
   }
 }
 if(at!==bin.length)throw Error("Extraneous motion bytes");
 return rows;
}

function sourcePose(sk,q) {
 const rx=a=>turn(X,a),ry=a=>turn(Y,a),rz=a=>turn(Z,a);
 const C=compose;
 const orientation={pelvis:C(ry(q[3]),rx(q[4]),rz(q[5]))};
 const bend=(i,w)=>C(rx(q[i]*w),rz(-q[i+1]*w),ry(q[i+2]*w));
 let m=orientation.pelvis;
 for(const [seg,i,w] of [["lumbar1",6,.3],["lumbar2",6,.35],["lumbar3",6,.35],
    ["thorax1",9,.5],["thorax2",9,.5],["neck1",12,.4],["neck2",12,.3],
    ["neck3",12,.3],["head",15,1]])orientation[seg]=m=product(m,bend(i,w));
 for(const s of [1,-1]){
   const l=s===1?"_l":"_r",p=s===1?18:36;
   const v=i=>q[p+i];
   const half=quat(C(ry(-s*v(0)),rz(s*v(1))));
   half[3]+=1;
   const clav=orientation["clavicle"+l]=C(orientation.thorax2,rotation(half));
   orientation["scapula"+l]=C(clav,rotation(half),turn([.5,0,s*Math.sqrt(.75)],v(2)));
   const a=v(3)*D;
   const upper=orientation["humerus"+l]=C(orientation.thorax2,turn([-Math.sin(a),0,s*Math.cos(a)],v(4)),ry(-s*v(5)));
   const lower=orientation["forearm"+l]=C(upper,rz(s*6),rx(-v(6)),rz(s*6),ry(-s*v(7)));
   orientation["hand"+l]=C(lower,rz(-s*v(8)),rx(-v(9)));
   const femur=orientation["femur"+l]=C(orientation.pelvis,rx(-v(10)),rz(s*v(11)),ry(-s*v(12)));
   const calf=orientation["tibia"+l]=C(femur,rx(v(13)));
   const foot=orientation["foot"+l]=C(calf,rx(-v(14)),rz(-s*v(15)));
   orientation["toes"+l]=C(foot,rx(v(16)));
 }
 const bones={};
 for(const [name,bone] of Object.entries(sk.bones)){
   const parent=bones[bone.parent];
   const pos=parent?add(parent.pos,apply(parent.rot,bone.t)):Array.from(q.slice(0,3));
   const rest=rotation(bone.bindLocal);
   let rot=bone.segment?C(orientation[bone.segment],rotation(bone.zeroWorld)):C(parent.rot,rest);
   if(/^(upperarm01|upperleg01|lowerarm01)_/.test(name)){
     const local=quat(C(tr(rest),tr(parent.rot),rot));
     const fraction=name.startsWith("lowerarm")?.4:.5;
     const amount=2*Math.atan2(local[1],local[3])/D;
     rot=C(rot,ry((fraction-1)*amount));
   }
   bones[name]={pos,rot};
 }
 return bones;
}

// A new path anchored to frame 36. Dumbbells and fingers share a rigid grip frame.
function animate(sk,reference,refRow,t) {
 const d=(1+Math.cos(2*Math.PI*t))*.5;
 const b={...reference},grips=[];
 function rotateBones(names,r,origin,target) {
   for(const k of names){
     const v=reference[k];
     b[k]={rot:product(r,v.rot),pos:add(target,apply(r,sub(v.pos,origin)))};
   }
 }
 for(const [side,s] of [["L",1],["R",-1]]){
   const id=name=>name+"_"+side;
   const p=name=>reference[id(name)].pos;
   const hip=p("upperleg01"),knee=p("lowerleg01"),ankle=p("foot");
   const foot=[s*.217,ankle[1],.452],kx=s*.218;
   const thigh=length(sub(knee,hip)),calf=length(sub(ankle,knee));
   const v=[0,foot[1]-hip[1],foot[2]-hip[2]],span=length(v);
   const x0=thigh**2-(hip[0]-kx)**2,x1=calf**2-(foot[0]-kx)**2;
   const dist=(x0-x1+span**2)/(2*span);
   const bend=Math.sqrt(x0-dist**2);
   const patella=[kx,hip[1]+(v[1]*dist+v[2]*bend)/span,hip[2]+(v[2]*dist-v[1]*bend)/span];
   rotateBones(["upperleg01","upperleg02"].map(id),align(sub(knee,hip),sub(patella,hip)),hip,hip);
   rotateBones(["lowerleg01","lowerleg02"].map(id),align(sub(ankle,knee),sub(foot,patella)),knee,patella);
   rotateBones(["foot","toe1-1"].map(id),turn(Y,-s*2),ankle,foot);

   const shoulder=p("upperarm01"),elbow=p("lowerarm01"),wrist=p("wrist");
   const at=side==="L"?54:61;
   const handle=Array.from(refRow.slice(at,at+3));
   const arm=sub(elbow,shoulder),fore=sub(wrist,elbow);
   const tuck=(26-10*d)*D,theta=(5+102*d)*D;
   const anchor=add(shoulder,[s*(.005-.003*d),.023,.003+.008*d]);
   const axis=[s*Math.sin(theta)*Math.cos(tuck),Math.cos(theta),Math.sin(theta)*Math.sin(tuck)];
   const e=add(anchor,mul(axis,length(arm)));
   const yaw=turn(Y,-s*(2+2*d)),hand=product(yaw,turn(X,16));
   const offset=apply(hand,add(sub(handle,wrist),[-.004*s,.005,.0045]));
   const gx=s*(.228+.267*d+.086*Math.sin(Math.PI*d)),gz=-.416+.103*d+.020*Math.sin(Math.PI*d);
   const dx=gx-offset[0]-e[0],dz=gz-offset[2]-e[2];
   const lower=[dx,Math.sqrt(dot(fore,fore)-dx*dx-dz*dz),dz];
   const w=add(e,lower),g=add(w,offset);
   const rp=product(turn(axis,-s*23*d),orient(arm,cross(arm,fore),axis,cross(axis,lower)));
   const rf=orient(fore,X,lower,apply(hand,X));
   rotateBones([id("shoulder01")],I,p("shoulder01"),add(p("shoulder01"),[s*.002,.011,.005]));
   rotateBones(["upperarm01","upperarm02"].map(id),rp,shoulder,anchor);
   rotateBones(["lowerarm01","lowerarm02"].map(id),rf,elbow,e);
   rotateBones(Object.keys(reference).filter(k=>k.endsWith("_"+side)&&/^(finger|wrist|metacarpal)/.test(k)),hand,wrist,w);
   // Three phalanges per digit. The thumb opposes the other four fingers.
   const curl=[
     [[-16,28,14],[0,38,16],[18,26,4]],
     [[2,28,-6],[0,19,21],[1,-2,27]],
     [[-2,38,-5],[-2,11,30],[-2,-13,24]],
     [[-2,34,-3],[-1,13,26],[-2,-12,23]],
     [[-5,26,-3],[-1,16,11],[-1,2,22]]
   ];
   for(let i=0;i<5;i++){
     let base=b[id("finger"+(i+1)+"-1")].pos;
     for(let j=0;j<3;j++){
       const name=id("finger"+(i+1)+"-"+(j+1));
       const next=id("finger"+(i+1)+"-"+(j+2));
       const ph=b[name],dir=curl[i][j].slice();
       dir[0]*=s;
       const dest=unit(apply(yaw,dir));
       b[name]={pos:base,rot:product(align(apply(ph.rot,Y),dest),ph.rot)};
       if(j<2)base=add(base,mul(dest,length(sk.bones[next].t)));
     }
   }
   grips.push({side,g,yaw,w,e,anchor,flex:angle(axis,lower),lean:angle(lower,Y)});
 }
 const side=.65*Math.sin(Math.PI*d*.79)**2,front=.84*(1-d)**2;
 const corr=[side,side,0,0,front,front,.15*(1-d),.15*(1-d),0,0,0,0,.01,.01];
 return {bones:b,grips,corr};
}

function transformSet(model,sk,pose) {
 return model.keys.map(key=>{
   const bone=sk.bones[key],posed=pose.bones[key];
   const m=product(posed.rot,tr(rotation(bone.bindWorld)));
   const v=sub(posed.pos,apply(m,bone.head)),q=quat(m);
   const dual=[...mul(add(mul(v,q[3]),cross(v,q)),.5),-dot(v,q)*.5];
   return {m,v,q,dual};
 });
}

// Mix dual quaternion and linear skinning using the source per-vertex blend.
function deform(part,matrices,pose) {
 const {count,coords,joints,weights,shapes,colors}=part,out=new Float32Array(coords.length);
 const corr=part.name==="body"?pose.corr:[0,0,.01,.01];
 for(let i=0;i<count;i++){
   const p=i*3,a=i*4;
   let x=coords[p],y=coords[p+1],z=coords[p+2];
   for(let k=0;k<shapes.length;k++)if(corr[k]){
     const f=shapes[k],c=corr[k];x+=c*f[p];y+=c*f[p+1];z+=c*f[p+2];
   }
   let rx=0,ry=0,rz=0,rw=0,tx=0,ty=0,tz=0,tw=0,lx=0,ly=0,lz=0,sw=0;
   const anchor=matrices[joints[a]].q;
   for(let k=a;k<a+4;k++)if(weights[k]){
     const {m,v,q,dual}=matrices[joints[k]],w=weights[k];
     lx+=w*(x*m[0]+y*m[1]+z*m[2]+v[0]);ly+=w*(x*m[3]+y*m[4]+z*m[5]+v[1]);lz+=w*(x*m[6]+y*m[7]+z*m[8]+v[2]);sw+=w;
     const f=(anchor[0]*q[0]+anchor[1]*q[1]+anchor[2]*q[2]+anchor[3]*q[3]<0)?-w:w;
     rx+=f*q[0];ry+=f*q[1];rz+=f*q[2];rw+=f*q[3];
     tx+=f*dual[0];ty+=f*dual[1];tz+=f*dual[2];tw+=f*dual[3];
   }
   const a0=ry*z-rz*y+rw*x+tx,b0=rz*x-rx*z+rw*y+ty,c0=rx*y-ry*x+rw*z+tz;
   const factor=2/(rx*rx+ry*ry+rz*rz+rw*rw);
   const mix=colors[a+2];
   out[p]=lerp(lx/sw,x+factor*(ry*c0-rz*b0+rw*tx-tw*rx),mix);
   out[p+1]=lerp(ly/sw,y+factor*(rz*a0-rx*c0+rw*ty-tw*ry),mix);
   out[p+2]=lerp(lz/sw,z+factor*(rx*b0-ry*a0+rw*tz-tw*rz),mix);
   const head=clamp((coords[p+1]-1.525)/.095);
   if(head){
     out[p]*=1+.07*head;
     out[p+1]+=(out[p+1]-.89)*head*.042;
     out[p+2]+=(out[p+2]+.595)*head*.02;
   }
 }
 return out;
}

export {D,X,Y,Z,clamp,lerp,add,sub,mul,dot,cross,length,unit,angle,tr,apply,product,compose,I,rotation,quat,turn,align,get3,readModel,channels,sourcePose,animate,transformSet,deform};
