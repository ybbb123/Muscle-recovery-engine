import {D,X,Y,Z,clamp,lerp,add,sub,mul,dot,cross,length,unit,angle,tr,apply,product,compose,I,rotation,quat,turn,align,get3,readModel,channels,sourcePose,animate,transformSet,deform} from "./rig.mjs";

function blur(src,w,r){
 const tmp=new Float32Array(src.length),out=new Float32Array(src.length),h=src.length/w;
 for(let y=0;y<h;y++){
   const start=y*w;let s=src[start]*(r+1);
   for(let k=1;k<=r;k++)s+=src[start+k];
   for(let x=0;x<w;x++){
     tmp[start+x]=s/(2*r+1);
     s+=src[start+Math.min(x+r+1,w-1)]-src[start+Math.max(x-r,0)];
   }
 }
 for(let x=0;x<w;x++){
   let s=tmp[x]*(r+1);
   for(let k=1;k<=r;k++)s+=tmp[k*w+x];
   for(let y=0;y<h;y++){
     out[y*w+x]=s/(2*r+1);
     s+=tmp[Math.min(y+r+1,h-1)*w+x]-tmp[Math.max(y-r,0)*w+x];
   }
 }
 return out;
}

// Artist-directed relief and teaching masks. All distances below are in metres.
function textures(maps) {
 const w=2048,n=w*w;
 const {regions,relief,fibre}=maps;
 if(regions.length!==n||relief.length!==n||fibre.length!==n)throw Error("Atlas dimensions");
 const h=new Float32Array(n),a=new Float32Array(n),b=new Float32Array(n);
 for(let j=0;j<n;j++){
   const r=regions[j];
   h[j]=relief[j]/255;
   a[j]=+(r===1||r===2);
   b[j]=(r===5||r===6)?1:((r>=21&&r<=24)?.90:0);
   if(r===39||r===40){
     const y=j>>11,xx=(j&2047)-779+2.5*Math.sin(y*.021),x=Math.abs(xx);
     let rounded=0;
     for(const [y0,ry,rx,x0,peak] of [[641,49,52,47,.64],[719,50,54,50,.78],[800,54,57,50,.75],[921,111,47,42,.57]]){
       const u=(x-x0)/rx,v=(y-y0-4*Math.sign(xx)+10*u*(y0<750?1:-.6))/ry;
       rounded=Math.max(rounded,peak*Math.pow(Math.max(0,1-u*u-v*v),1.22));
     }
     h[j]=.43*h[j]+.57*rounded;
   }
 }
 const wide=blur(blur(h,w,19),w,21),smooth=blur(h,w,6),detail=blur(h,w,2);
 const fine=blur(a,w,4),secondary=blur(b,w,4),spread=blur(blur(a,w,32),w,25);
 const bump=new Float32Array(n),height=new Float32Array(n),color=new Float32Array(n),primary=new Float32Array(n);
 for(let j=0;j<n;j++){
   const r=regions[j],f=(fibre[j]-128)/127;
   const arms=r>0&&r<=24,pec=r>0&&r<=4,abs=r===39||r===40;
   bump[j]=detail[j]*.0102+f*.00015;
   height[j]=(smooth[j]+wide[j]*.4)*(arms?.008:.005)+(r>=5&&r<=10?.008:0);
   color[j]=clamp(1+(detail[j]-wide[j])*(abs?.65:1.08)+f*(arms?.084:.058),.50,1.14);
   primary[j]=Math.max(fine[j],pec?Math.min(1,spread[j]*2.28):0);
 }
 return {regions,primary,secondary,bump,color,height:blur(height,w,9)};
}

function normals(part,v) {
 const {faces:f,welded}=part,n=new Float32Array(v.length);
 for(let i=0;i<f.length;i+=3){
   const a=3*f[i],b=3*f[i+1],c=3*f[i+2];
   const x=v[b]-v[a],y=v[b+1]-v[a+1],z=v[b+2]-v[a+2];
   const u=v[c]-v[a],w=v[c+1]-v[a+1],k=v[c+2]-v[a+2];
   const nx=y*k-z*w,ny=z*u-x*k,nz=x*w-y*u;
   for(let j=i;j<i+3;j++){
     const t=3*(welded?welded[f[j]]:f[j]);
     n[t]+=nx;n[t+1]+=ny;n[t+2]+=nz;
   }
 }
 for(let j=0;j<v.length/3;j++){
   const k=3*(welded?welded[j]:j);
   const l=Math.sqrt(n[k]**2+n[k+1]**2+n[k+2]**2)||1;
   n[j*3]=n[k]/l;n[j*3+1]=n[k+1]/l;n[j*3+2]=n[k+2]/l;
 }
 return n;
}
function smoothArms(part,v) {
 const count=v.length/3,avg=new Float32Array(v.length),sum=new Float32Array(count),f=part.faces,w=part.welded;
 for(let pass=0;pass<2;pass++){
   avg.fill(0);sum.fill(0);
   for(let j=0;j<f.length;j+=3){
     for(let u=0;u<3;u++){
       const i=w[f[j+u]],k=3*f[j+(u+1)%3];
       avg[i*3]+=v[k];avg[i*3+1]+=v[k+1];avg[i*3+2]+=v[k+2];sum[i]++;
     }
   }
   for(let i=0;i<count;i++){
     const k=w[i],j=part.joints[k*4];
     if(!sum[k]||!(j>=20&&j<=25||j>=46&&j<=51))continue;
     for(let h=0;h<3;h++)v[3*i+h]=lerp(v[3*i+h],avg[3*k+h]/sum[k],.43);
   }
 }
}
function skinSurface(part,matrices,pose,atlas) {
 const v=deform(part,matrices,pose);
 if(part.name==="body"){
   smoothArms(part,v);
   const n=normals(part,v);
   for(let i=0;i<part.count;i++){
     const j=part.welded[i];
     const x=Math.floor(part.uv[j*2]*2048),y=Math.floor(part.uv[j*2+1]*2048);
     const d=atlas.height[y*2048+x];
     v[3*i]+=d*n[3*i];v[3*i+1]+=d*n[3*i+1];v[3*i+2]+=d*n[3*i+2];
   }
   for(const grip of pose.grips){
     const {g,yaw,side}=grip;
     for(let i=0;i<part.count;i++){
       const joint=part.joints[i*4]-(side==="L"?26:52);
       if(joint<0||joint>=20)continue;
       const [x,y,z]=apply(tr(yaw),sub(get3(v,i),g));
       const dist=Math.sqrt(y*y+z*z);
       if(Math.abs(x)>.07||dist>=.072)continue;
       const curl=joint>=5?clamp((y+.027)/.042)*clamp((z+.033)/.033):0;
       const a=Math.atan2(z,y)+(joint>=17?1.15:.85)*curl;
       const d=dist-.0027*clamp((.051-dist)/.025)-.0155;
       const r=.0155+.5*(d+Math.hypot(d,joint>=17?.011:.004));
       const q=add(g,apply(yaw,[x,r*Math.cos(a),r*Math.sin(a)]));
       v.set(q,3*i);
     }
   }
 }
 return {...part,v,n:normals(part,v),material:part.name};
}

// Independent equipment meshes with fixed grip, pad and support locations.
function gear(pose){
 const list=[];
 function push(name,material,v,n,faces,parent){
   list.push({name,material,v:new Float32Array(v),n:new Float32Array(n),faces:new Uint32Array(faces),parent});
 }
 function box(name,center,size,material,r=.006,R=I) {
   const v=[],n=[],f=[],h=size.map(x=>x*.5);
   r=Math.min(r,.99*Math.min(...h));
   for(let a=0;a<3;a++)for(let s of [-1,1]){
     const b=(a+1)%3,c=(a+2)%3,m=v.length/3;
     const grid=h=>[-h,-h+r*.40,-h+r,h-r,h-r*.40,h];
     for(const y of grid(h[c]))for(const x of grid(h[b])){
       const pos=[];
       pos[a]=s*h[a];pos[b]=x;pos[c]=y;
       const q=pos.map((p,i)=>clamp(p,r-h[i],h[i]-r)),normal=unit(sub(pos,q));
       v.push(...add(center,apply(R,add(q,mul(normal,r)))));
       n.push(...apply(R,normal));
     }
     for(let i=0;i<5;i++)for(let j=0;j<5;j++){
       const k=m+i*6+j;
       if(s>0)f.push(k,k+1,k+6,k+1,k+7,k+6);else f.push(k,k+6,k+1,k+1,k+6,k+7);
     }
   }
   push(name,material,v,n,f);
 }
 function cylinder(name,material,center,radius,width,bevel=.002,R=I,parent=null) {
   const samples=56,v=[],n=[],f=[],l=width/2,b=Math.min(.98*l,bevel,.75*radius);
   const profile=[[-l,0,-1,0],[-l,radius-b,-1,0]];
   for(const a of [Math.PI/3,Math.PI/6,0])profile.push([-l+b-b*Math.sin(a),radius-b+b*Math.cos(a),-Math.sin(a),Math.cos(a)]);
   const full=profile.concat(profile.slice().reverse().map(([x,y,u,w])=>[-x,y,-u,w]));
   for(const [x,r,nx,nr] of full){
     for(let i=0;i<samples;i++){
       const a=i*2*Math.PI/samples,y=Math.cos(a),z=Math.sin(a);
       v.push(...add(center,apply(R,[x,r*y,r*z])));
       n.push(...apply(R,[nx,nr*y,nr*z]));
     }
   }
   for(let j=0;j<full.length-1;j++)for(let i=0;i<samples;i++){
     const k=j*samples+i,q=j*samples+(i+1)%samples;
     f.push(k,q,k+samples,q,q+samples,k+samples);
   }
   push(name,material,v,n,f,parent);
 }
 function rail(a,b,w,h,material="alloy"){
   box("Support",mul(add(a,b),.5),[w,h,length(sub(b,a))+.008],material,.006,align(Z,sub(b,a)));
 }
 for(const [pos,width,len,theta] of [[[0,.4095,.14258],.30,.32,0],[[0,.60815,-.35624],.27,.80,30]]){
   const R=turn(X,theta);
   box("Cushion",pos,[width,theta?.065:.070,len],"leather",.025,R);
   box("Backing",add(pos,apply(R,[0,-.034,0])),[width-.017,.016,len-.018],"rubber",.007,R);
 }
 for(const [z,span] of [[.285,.46],[-.67,.59]]){
   box("Foot rail",[0,.042,z],[span,.063,.082],"alloy",.012);
   for(const s of [-1,1])box("Cap",[s*(span/2-.016),.04,z],[.058,.08,.093],"cap",.011);
 }
 rail([0,.102,.285],[0,.102,-.67],.077,.067);
 rail([0,.077,.28],[0,.349,.19],.069,.067);
 rail([0,.08,-.01],[0,.348,.04],.067,.067);
 rail([0,.342,.28],[0,.342,-.025],.068,.054);
 rail([0,.345,-.04],[0,.711,-.675],.06,.057);
 rail([0,.108,-.62],[0,.606,-.482],.057,.05,"silver");
 rail([0,.108,-.62],[0,.342,-.556],.069,.063);
 for(let k=0;k<5;k++)cylinder("Adjustment","rubber",[0,.372+k*.042,-.547+k*.0117],.007,.061,.001);
 for(const [h,z] of [[.342,.012],[.117,-.622],[.592,-.478]]){
   cylinder("Pivot","alloy",[0,h,z],.04,.104);
   cylinder("Washer","silver",[0,h,z],.025,.112);
   cylinder("Bolt","steel",[0,h,z],.015,.125);
 }
 cylinder("Locking pin","rubber",[0,.29,-.565],.018,.132);
 for(const g of pose.grips){
   const part=(name,x,r,w,mat,b=.003)=>cylinder(name,mat,add(g.g,apply(g.yaw,[x,0,0])),r,w,b,g.yaw,g.side);
   part("Grip",0,.0147,.171,"steel");
   for(const s of [-1,1]){
     part("Collar",s*.064,.025,.012,"steel");
     part("Inner",s*.106,.093,.079,"black",.006);
     for(let i=0;i<3;i++)part("Plate",s*(.081+.027*i),i<2?.102:.097,.026,"rubber",.005);
     part("Rim",s*.148,.078,.006,"rim",.0028);
     part("Inset",s*.151,.060,.004,"rubber",.0017);
     part("Fastener",s*.154,.020,.008,"steel");
     part("Button",s*.158,.012,.003,"silver",.001);
   }
 }
 return list;
}
function createScene(model,skeleton,pose,atlas){
 const transforms=transformSet(model,skeleton,pose);
 const parts=Object.values(model.parts).map(p=>skinSurface(p,transforms,pose,atlas));
 return parts.concat(gear(pose));
}

export {textures,skinSurface,gear,createScene};
