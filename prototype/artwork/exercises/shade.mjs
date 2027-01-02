// a lighter set of triangles over the same points, only for casting shadows
import fs from 'fs';import {MeshoptSimplifier as S} from 'meshoptimizer';await S.ready;
const a=f=>{const b=fs.readFileSync(f);return b.buffer.slice(b.byteOffset,b.byteOffset+b.length)};
const P=new Float32Array(a('P.f32')),T=new Uint32Array(a('T.u32'));
const [o,e]=S.simplify(T,P,3,45000*3,.01,['Prune']);console.log('shadow faces',o.length/3,'error',e);fs.writeFileSync('S.u32',Buffer.from(o.buffer,o.byteOffset,o.byteLength));
