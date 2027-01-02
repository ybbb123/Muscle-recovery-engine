// Still pictures for the library: node posters.mjs <static dir> <out dir> <part> <parts> [ids]
import {chromium} from 'playwright';import fs from 'fs';import http from 'http';import path from 'path';
const [dir,out,part,parts,ids]=process.argv.slice(2),R=JSON.parse(fs.readFileSync('roles.json'));fs.mkdirSync(out,{recursive:true});
const list=(ids?ids.split(','):fs.readdirSync(dir).filter(f=>/^move-\d+\.bin$/.test(f)).map(f=>f.match(/\d+/)[0]).sort((a,b)=>a-b)).filter((_,i)=>i%parts==part);
const srv=http.createServer((q,r)=>{if(q.url=='/'){r.writeHead(200,{'content-type':'text/html'});return r.end('<!doctype html>')}const f=path.join(dir,path.basename(q.url));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':'application/octet-stream'});// full shadow detail, even without a graphics card
r.end(f.endsWith('clay.js')?fs.readFileSync(f,'utf8').replace('this.soft ? 384 : 1024','1024'):fs.readFileSync(f))}).listen(0);
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage();await p.goto('http://localhost:'+srv.address().port+'/');
for(const id of list){const t=Date.now();const d=await p.evaluate(async([id,a,b])=>{const C=await import('/clay.js'),s=await C.studio(),m=await C.movement(id);const c=s.draw(m,{u:m.mid,az:m.cam[0],elev:m.cam[1],size:440,colours:C.PALETTE,passes:4,role:k=>a.includes(k)?1:b.includes(k)?2:0});return c.toDataURL('image/png')},[+id,R[id].primary,R[id].secondary]);
fs.writeFileSync(`${out}/move-${id}.png`,Buffer.from(d.split(',')[1],'base64'));console.log(id,Date.now()-t)}
await b.close();srv.close();
