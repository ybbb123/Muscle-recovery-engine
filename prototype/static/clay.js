// Draws the clay figure doing an exercise, live. One WebGL context serves the whole app;
// every picture is copied from it to an ordinary canvas.
const BONES = 128, LAYERS = 24, FOV = 24;
const rad = (d) => (d * Math.PI) / 180;
const hex = (h) => [1, 3, 5].map((i) => { const c = parseInt(h.slice(i, i + 2), 16) / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });
const KIT = { frame: "#d9d6d1", frameDark: "#aaa7a3", pad: "#4a4b50", rubber: "#3e3f43", handle: "#6d6e73", plate: "#5b5d63", plateFace: "#70727a", grip: "#6d6e73", steel: "#c4c2bf", steelDark: "#6a6b70", cable: "#6a6b70", rope: "#57585c", hole: "#8b8985", stack: "#77797f", pulley: "#57585c", mat: "#b9b5b0", band: "#e0794a" };
const CLAY = [0.74, 0.665, 0.6];

// ---------- files ----------
const TYPES = { uint8: Uint8Array, int8: Int8Array, uint16: Uint16Array, int16: Int16Array, uint32: Uint32Array, float32: Float32Array };
async function pack(url) {
  const r = await fetch(url);
  if (!r.ok) throw Error(`${url}: ${r.status}`);
  const b = await new Response(r.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
  const n = new Uint32Array(b, 0, 1)[0], head = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n)));
  const o = { ...head };
  for (const [k, t, at, size] of head.blocks) o[k] = new TYPES[t](b, 4 + n + at, size);
  return o;
}
let modelFile;
const model = () => (modelFile ??= Promise.all([pack("clay.bin"), pack("kit.bin")]).catch((e) => { modelFile = null; throw e; }));
const moves = new Map();
export function movement(id) {
  if (!moves.has(id)) {
    moves.set(id, pack(`move-${id}.bin`).catch((e) => { moves.delete(id); throw e; }));
    if (moves.size > 40) moves.delete(moves.keys().next().value);
  }
  return moves.get(id);
}
export const preload = () => model().then(() => studio()).catch(() => null);

// ---------- movement ----------
// Every track is a closed cubic B-spline. `turn` is -1 when a joint makes a full turn.
function track(out, at, dim, src, off, keys, u, scale = 1, turn = 1) {
  if (keys === 1) { for (let c = 0; c < dim; c++) out[at + c] = src[off + c] * scale; return; }
  const x = (u - Math.floor(u)) * keys, j = Math.floor(x), t = x - j;
  for (let c = 0; c < dim; c++) out[at + c] = 0;
  if (keys === 111) { // kept frame by frame, because something jumps
    const a = j % keys, b = (j + 1) % keys; let far = 0;
    for (let c = 0; c < dim; c++) far = Math.max(far, Math.abs(src[off + a * dim + c] - src[off + b * dim + c]));
    const f = far > 0.3 ? 0 : t;
    for (let c = 0; c < dim; c++) out[at + c] = src[off + a * dim + c] * (1 - f) + src[off + b * dim + c] * f;
    return;
  }
  const w = [(1 - t) ** 3 / 6, (3 * t ** 3 - 6 * t * t + 4) / 6, (-3 * t ** 3 + 3 * t * t + 3 * t + 1) / 6, t ** 3 / 6];
  for (let o = 0; o < 4; o++) {
    const k = j - 1 + o, i = ((k % keys) + keys) % keys, f = w[o] * scale * (k < 0 || k >= keys ? turn : 1);
    for (let c = 0; c < dim; c++) out[at + c] += src[off + i * dim + c] * f;
  }
}
const rot = (q, v) => {
  const [x, y, z, w] = q, [a, b, c] = v, tx = 2 * (y * c - z * b), ty = 2 * (z * a - x * c), tz = 2 * (x * b - y * a);
  return [a + w * tx + y * tz - z * ty, b + w * ty + z * tx - x * tz, c + w * tz + x * ty - y * tx];
};
const mul = (a, b) => [
  a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
  a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
function pose(m, mv, u, data) {
  // bone row k: 3 matrix rows, rotation, dual part
  const Q = [], T = [], tmp = [0, 0, 0, 0];
  let at = 0, sl = 0;
  m.bones.forEach((b, i) => {
    const raw = mv.keys[i], turn = raw > 127 ? -1 : 1, n = raw & 127;
    track(tmp, 0, 4, mv.quat, at, n, u, 1, turn); at += n * 4;
    const l = Math.hypot(...tmp), q = tmp.map((v) => v / l), h = b.head, r = rot(q, h);
    const t = [h[0] - r[0], h[1] - r[1], h[2] - r[2]], s = mv.slide_[i];
    if (s) { const d = [0, 0, 0]; track(d, 0, 3, mv.slide, s[0], s[1], u); for (let c = 0; c < 3; c++) t[c] += d[c]; }
    if (b.parent < 0) { Q[i] = q; T[i] = t; } else {
      const p = Q[b.parent], v = rot(p, t); Q[i] = mul(p, q); T[i] = v.map((x, c) => x + T[b.parent][c]);
      if (Q[i][0] * p[0] + Q[i][1] * p[1] + Q[i][2] * p[2] + Q[i][3] * p[3] < 0) Q[i] = Q[i].map((x) => -x);
    }
    const [x, y, z, w] = Q[i], [a, b1, c] = T[i], o = i * 20;
    data.set([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), a,
      2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), b1,
      2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y), c, x, y, z, w,
      0.5 * (w * a + b1 * z - c * y), 0.5 * (w * b1 + c * x - a * z), 0.5 * (w * c + a * y - b1 * x), -0.5 * (a * x + b1 * y + c * z)], o);
  });
}

// ---------- camera ----------
function fit(P, az, elev, margin) {
  const a = rad(az), l = Math.hypot(1, elev), d = [Math.sin(a) / l, elev / l, Math.cos(a) / l], r = [Math.cos(a), 0, -Math.sin(a)];
  const u = [d[1] * r[2] - d[2] * r[1], d[2] * r[0] - d[0] * r[2], d[0] * r[1] - d[1] * r[0]], tv = Math.tan(rad(FOV / 2)) * (1 - 2 * margin), dot = (x, y) => x[0] * y[0] + x[1] * y[1] + x[2] * y[2];
  const c = [0, 1, 2].map((k) => { let lo = 1e9, hi = -1e9; for (const p of P) { lo = Math.min(lo, p[k]); hi = Math.max(hi, p[k]); } return (lo + hi) / 2; });
  let D = 1;
  for (let it = 0; it < 8; it++) {
    D = 0; const q = P.map((p) => { const e = [p[0] - c[0], p[1] - c[1], p[2] - c[2]], v = [dot(e, r), dot(e, u), dot(e, d)]; D = Math.max(D, v[2] + Math.abs(v[0]) / tv, v[2] + Math.abs(v[1]) / tv); return v; });
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const v of q) { const z = D - v[2]; x0 = Math.min(x0, v[0] / z); x1 = Math.max(x1, v[0] / z); y0 = Math.min(y0, v[1] / z); y1 = Math.max(y1, v[1] / z); }
    for (let k = 0; k < 3; k++) c[k] += ((r[k] * (x0 + x1)) / 2) * D + ((u[k] * (y0 + y1)) / 2) * D;
  }
  return { c, D, d, r, u };
}
const points = (a) => Array.from({ length: a.length / 3 }, (_, i) => [a[3 * i], a[3 * i + 1], a[3 * i + 2]]);
function camera(mv, az, elev, zoom) {
  const A = fit(mv.body_, az, elev, 0.085), B = fit(mv.all_, az, elev, 0.05), D = B.D <= A.D ? A.D : Math.max(A.D, B.D * 0.74), k = (D - A.D) / Math.max(B.D - A.D, 1e-6);
  return { ...A, D: D / zoom, c: A.c.map((v, i) => v + (B.c[i] - v) * Math.min(Math.max(k, 0), 1)) };
}
const view = (c, d, r, u, D) => { const e = c.map((v, i) => v + d[i] * D); return [r[0], u[0], d[0], 0, r[1], u[1], d[1], 0, r[2], u[2], d[2], 0, -(r[0] * e[0] + r[1] * e[1] + r[2] * e[2]), -(u[0] * e[0] + u[1] * e[1] + u[2] * e[2]), -(d[0] * e[0] + d[1] * e[1] + d[2] * e[2]), 1]; };
const mat = (a, b) => { const o = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; };

// ---------- lights ----------
// Soft boxes and sky as many small lamps, each with its own shadow. Further passes move the lamps, so a still picture keeps getting smoother.
const BOXES = [
  { at: [-1.9, 2.6, 1.7], size: 1.3, e: 0.718, c: [1, 0.975, 0.94], n: 8 },
  { at: [2.6, 0.9, 1.9], size: 2.4, e: 0.081, c: [0.92, 0.95, 1], n: 1 },
  { at: [1.6, 1.9, -2.2], size: 1.2, e: 0.479, c: [1, 0.97, 0.93], n: 2 },
  { at: [-2.2, 1.2, -1.9], size: 1.1, e: 0.246, c: [0.94, 0.96, 1], n: 1 },
];
const SKY = { e: 0.3, c: [0.97, 0.98, 1], n: 12 };
const frac = (x) => x - Math.floor(x), norm = (v) => { const l = Math.hypot(...v); return v.map((x) => x / l); }, cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
function lamps(az, pass) {
  const a = rad(az), turn = (v) => [v[0] * Math.cos(a) + v[2] * Math.sin(a), v[1], -v[0] * Math.sin(a) + v[2] * Math.cos(a)], o = [];
  for (const b of BOXES) {
    const d = norm(b.at), x = norm(cross([0, 1, 0], d)), y = cross(d, x);
    for (let i = 0; i < b.n; i++) { // evenly spread over the box
      const k = pass * b.n + i, s = (frac(0.5 + k * 0.7548776662) - 0.5) * b.size, t = (frac(0.5 + k * 0.5698402909) - 0.5) * b.size;
      const p = norm(b.at.map((v, c) => v + x[c] * s + y[c] * t));
      o.push({ d: turn(p), e: b.c.map((v) => (v * b.e) / b.n), key: b === BOXES[0] ? 1 : 0 });
    }
  }
  for (let i = 0; i < SKY.n; i++) {
    const k = pass * SKY.n + i, z = frac((i + 0.5) / SKY.n + pass * 0.381966) * 0.97 + 0.03, f = 2 * Math.PI * frac(k * 0.61803398875), s = Math.sqrt(1 - z * z);
    o.push({ d: [Math.cos(f) * s, z, Math.sin(f) * s], e: SKY.c.map((v) => (v * SKY.e * 2) / SKY.n), key: 0 });
  }
  return o;
}
function lampView(l, P) {
  const d = l.d, r = norm(cross(Math.abs(d[1]) > 0.95 ? [0, 0, 1] : [0, 1, 0], d)), u = cross(d, r);
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (const p of P) [r, u, d].forEach((x, k) => { const v = p[0] * x[0] + p[1] * x[1] + p[2] * x[2]; lo[k] = Math.min(lo[k], v); hi[k] = Math.max(hi[k], v); });
  const m = 0.06, s = [0, 1, 2].map((k) => 2 / (hi[k] - lo[k] + 2 * m)), c = [0, 1, 2].map((k) => (hi[k] + lo[k]) / 2);
  return { m: new Float32Array([r[0] * s[0], u[0] * s[1], -d[0] * s[2], 0, r[1] * s[0], u[1] * s[1], -d[1] * s[2], 0, r[2] * s[0], u[2] * s[1], -d[2] * s[2], 0, -c[0] * s[0], -c[1] * s[1], c[2] * s[2], 1]), px: [s[0] / 2, s[1] / 2] };
}

// ---------- shaders ----------
const POSE = `#version 300 es
precision highp float;precision highp int;precision highp sampler2DArray;
layout(location=0) in vec3 pos;layout(location=1) in vec2 nor;layout(location=2) in uvec4 b0;layout(location=3) in uvec4 b1;layout(location=4) in vec4 w0;layout(location=5) in vec4 w1;layout(location=6) in float mixv;layout(location=7) in uvec4 reg;layout(location=8) in vec4 sco;
uniform sampler2D bones;uniform sampler2DArray morphs;uniform vec3 lo;uniform float size;uniform vec2 role[32];uniform vec2 morph[8];uniform float mscale[8];
out vec3 oPos;out vec3 oNor;out vec2 oTint;
vec3 oct(vec2 e){vec3 n=vec3(e,1.-abs(e.x)-abs(e.y));if(n.z<0.)n.xy=(1.-abs(n.yx))*vec2(n.x>=0.?1.:-1.,n.y>=0.?1.:-1.);return normalize(n);}
vec4 B(uint b,int k){return texelFetch(bones,ivec2(k,int(b)),0);}
void main(){vec3 x=lo+pos*size,n=oct(nor);ivec2 at=ivec2(gl_VertexID%512,gl_VertexID/512);
for(int i=0;i<8;i++){float a=x.x>=0.?morph[i].x:morph[i].y;if(a>0.)x+=a*mscale[i]*texelFetch(morphs,ivec3(at,i),0).xyz;}
vec4 r0=vec4(0),r1=vec4(0),r2=vec4(0),q=vec4(0),e=vec4(0);
for(int i=0;i<8;i++){float w=i<4?w0[i]:w1[i-4];if(w==0.)continue;uint b=i<4?b0[i]:b1[i-4];r0+=w*B(b,0);r1+=w*B(b,1);r2+=w*B(b,2);q+=w*B(b,3);e+=w*B(b,4);}
vec4 h=vec4(x,1);vec3 l=vec3(dot(r0,h),dot(r1,h),dot(r2,h)),ln=vec3(dot(r0.xyz,n),dot(r1.xyz,n),dot(r2.xyz,n));
float g=length(q);q/=g;e/=g;vec3 d=x+2.*cross(q.xyz,cross(q.xyz,x)+q.w*x)+2.*(q.w*e.xyz-e.w*q.xyz+cross(q.xyz,e.xyz)),dn=n+2.*cross(q.xyz,cross(q.xyz,n)+q.w*n);
oPos=mix(l,d,mixv);oNor=normalize(mix(ln,dn,mixv));oTint=vec2(0);for(int i=0;i<4;i++)oTint+=role[reg[i]]*sco[i];oTint=min(oTint,1.);}`;
const PROP = `#version 300 es
precision highp float;
layout(location=0) in vec3 pos;layout(location=1) in vec3 nor;layout(location=2) in vec2 tag;
uniform sampler2D bones;out vec3 oPos;out vec3 oNor;out vec2 oTint;
void main(){int b=int(tag.x);vec4 r0=texelFetch(bones,ivec2(0,b),0),r1=texelFetch(bones,ivec2(1,b),0),r2=texelFetch(bones,ivec2(2,b),0),h=vec4(pos,1);oPos=vec3(dot(r0,h),dot(r1,h),dot(r2,h));
mat3 m=transpose(mat3(r0.xyz,r1.xyz,r2.xyz));mat3 c=mat3(cross(m[1],m[2]),cross(m[2],m[0]),cross(m[0],m[1]));vec3 n=c*nor*(dot(m[0],c[0])<0.?-1.:1.);oNor=length(n)>1e-12?normalize(n):vec3(0,1,0);oTint=vec2(-1.-tag.y,0);}`;
const EMPTY = `#version 300 es
precision mediump float;out vec4 o;void main(){o=vec4(0);}`;
const DEPTH = `#version 300 es
layout(location=0) in vec3 pos;uniform mat4 m;void main(){gl_Position=m*vec4(pos,1);}`;
const NOTHING = `#version 300 es
precision mediump float;void main(){}`;
const SCENE = `#version 300 es
layout(location=0) in vec3 pos;layout(location=1) in vec3 nor;layout(location=2) in vec2 tint;uniform mat4 m;out vec3 P;out vec3 N;out vec2 T;
void main(){P=pos;N=nor;T=tint;gl_Position=m*vec4(pos,1);}`;
const SHADE = `#version 300 es
precision highp float;precision highp int;precision highp sampler2DArrayShadow;
in vec3 P;in vec3 N;in vec2 T;out vec4 o;
uniform sampler2DArrayShadow shadow;uniform mat4 lm[${LAYERS}];uniform vec4 ld[${LAYERS}];uniform vec3 le[${LAYERS}];uniform vec2 lp[${LAYERS}];uniform int count;
uniform vec3 eye;uniform vec3 kit[17];uniform vec3 clay,primary,second;uniform float floorPass,blur,fade;uniform vec2 size;
const vec2 K[4]=vec2[4](vec2(-.35,-.9),vec2(.9,-.35),vec2(.35,.9),vec2(-.9,.35));
float lit(int i,vec3 p,vec3 n,float c,float wide){vec3 q=p+n*(.0035+.006*(1.-c));vec4 h=lm[i]*vec4(q,1);vec3 s=h.xyz*.5+.5;float z=s.z-.0012,a=0.;
for(int k=0;k<4;k++)a+=texture(shadow,vec4(s.xy+K[k]*lp[i]*blur*(ld[i].w>.5?1.:1.6)*wide,float(i),z));return a*.25;}
void main(){
if(floorPass>.5){float a=0.,b=0.;for(int i=0;i<count;i++){float c=ld[i].y;if(c<=0.||le[i].x<=0.)continue;float e=c*dot(le[i],vec3(.33));b+=e;a+=e*.5*(lit(i,P,vec3(0,1,0),c,1.2)+lit(i,P,vec3(0,1,0),c,2.6));}
vec2 g=gl_FragCoord.xy/size;float e=smoothstep(0.,.2,min(min(g.x,1.-g.x),min(g.y,1.-g.y)));o=vec4(0,0,0,(1.-a/b)*.66*e*fade);return;}
vec3 n=normalize(N),v=normalize(eye-P),base;float gloss=.05;
if(T.x<-.5){base=kit[int(-T.x-.5)];gloss=.1;}else{base=mix(clay,second,smoothstep(.44,.56,T.y));base=mix(base,primary,smoothstep(.44,.56,T.x));}
if(dot(n,v)<-.3)n=-n; // a fold seen from behind
if(dot(n,v)<0.)n=normalize(n-1.02*dot(n,v)*v);
vec3 sum=vec3(0),spec=vec3(0);
for(int i=0;i<count;i++){if(le[i].x<=0.)continue;vec3 d=ld[i].xyz;float c=dot(n,d);vec3 f=ld[i].w>.5?clamp((c+vec3(.16,.07,.045))/vec3(1.16,1.07,1.045),0.,1.):vec3(max(c,0.));if(f.x<=0.)continue;
float s=lit(i,P,n,max(c,0.),1.);sum+=le[i]*f*s;if(c>0.){vec3 h=normalize(d+v);spec+=le[i]*c*s*pow(max(dot(n,h),0.),14.)*(.3+.7*pow(1.-max(dot(d,h),0.),5.));}}
float open=dot(sum,vec3(.33));
float up=.5-.5*n.y;sum+=vec3(1.,.97,.94)*.42*up*mix(.5,1.,smoothstep(0.,.5,open))*smoothstep(-.05,.35,P.y+.12);
sum+=vec3(1.,.9,.82)*.07*(1.-smoothstep(0.,.45,open));vec3 c=base*sum*1.07;c*=1.+.5*base*(1.-smoothstep(.15,1.,open)); // light passed between neighbouring surfaces
o=vec4(c+spec*gloss*9.,1);}`;
const QUAD = `#version 300 es
out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0,1);}`;
const COPY = `#version 300 es
precision highp float;in vec2 uv;uniform sampler2D t;out vec4 o;void main(){o=texture(t,uv);}`;
const GRADE = `#version 300 es
precision highp float;in vec2 uv;uniform sampler2D t;uniform float lod,k;out vec4 o;
float L(vec3 c){return dot(pow(max(c,0.),vec3(.4545)),vec3(.333));}
float soft(float l){vec2 p=exp2(l)/vec2(textureSize(t,0));float s=0.,w=0.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){vec4 c=textureLod(t,uv+vec2(x,y)*p*.75,l);float g=c.a*c.a*c.a;s+=L(c.rgb/max(c.a,.01))*g;w+=g;}return s/max(w,1e-4);}
void main(){vec4 c=texture(t,uv)*k;if(c.a<.002){o=vec4(0);return;}vec3 x=c.rgb/c.a;float shade=max(x.r,max(x.g,x.b));
vec3 y=mix(x*12.92,1.055*pow(max(x,0.),vec3(1./2.4))-.055,step(.0031308,x));
if(shade>.004){float l=L(x),hi=l-soft(lod),fi=l-soft(lod-2.2);float g=1.+(.55*(hi<0.?hi:hi*.3)+.3*fi)/max(l,.12);y=clamp(y*mix(1.,g,smoothstep(.9,1.,c.a))*vec3(1.035,1.,.965),0.,1.);}
vec2 b=min(uv,1.-uv);o=vec4(y,1)*c.a*smoothstep(0.,.05,min(b.x,b.y));}`;

// ---------- studio ----------
class Studio {
  constructor(clay, kit) {
    this.canvas = document.createElement("canvas");
    const gl = (this.gl = this.canvas.getContext("webgl2", { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: "high-performance" }));
    if (!gl || !gl.getExtension("EXT_color_buffer_float")) throw Error("no WebGL 2");
    const card = gl.getExtension("WEBGL_debug_renderer_info");
    // Without a graphics card, every picture is drawn small and only on request.
    this.soft = /swiftshader|llvmpipe|software|basic render/i.test(gl.getParameter(card ? card.UNMASKED_RENDERER_WEBGL : gl.RENDERER));
    this.canvas.addEventListener("webglcontextlost", () => { this.lost = true; shared = null; });
    this.m = clay; this.kit = kit; this.props = new Map(); this.targets = {};
    this.pPose = this.program(POSE, EMPTY, true); this.pProp = this.program(PROP, EMPTY, true);
    this.pDepth = this.program(DEPTH, NOTHING); this.pScene = this.program(SCENE, SHADE); this.pGrade = this.program(QUAD, GRADE); this.pCopy = this.program(QUAD, COPY);
    this.bare = gl.createVertexArray(); this.tf = gl.createTransformFeedback();
    const n = clay.count, rest = gl.createVertexArray(); gl.bindVertexArray(rest);
    const at = (i, data, size, type, norm, int, stride = 0, off = 0) => { if (data) { gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); } gl.enableVertexAttribArray(i); int ? gl.vertexAttribIPointer(i, size, type, stride, off) : gl.vertexAttribPointer(i, size, type, norm, stride, off); };
    this.at = at;
    at(0, clay.pos, 3, gl.UNSIGNED_SHORT, true); at(1, clay.normal, 2, gl.BYTE, true);
    at(2, clay.bone, 4, gl.UNSIGNED_BYTE, false, true, 8, 0); at(3, null, 4, gl.UNSIGNED_BYTE, false, true, 8, 4);
    at(4, clay.weight, 4, gl.UNSIGNED_BYTE, true, false, 8, 0); at(5, null, 4, gl.UNSIGNED_BYTE, true, false, 8, 4);
    at(6, clay.mix, 1, gl.UNSIGNED_BYTE, true); at(7, clay.region, 4, gl.UNSIGNED_BYTE, false, true); at(8, clay.score, 4, gl.UNSIGNED_BYTE, true);
    this.rest = rest; this.body = this.posed(n, clay.index, clay.shade);
    const rows = Math.ceil(n / 512), M = clay.morphs.length, d = new Int8Array(512 * rows * 4 * M);
    clay.morphs.forEach((k, j) => { const ix = clay["mi_" + k], dl = clay["md_" + k]; for (let i = 0; i < ix.length; i++) for (let c = 0; c < 3; c++) d[(j * 512 * rows + ix[i]) * 4 + c] = dl[i * 3 + c]; });
    this.morphs = this.texture(gl.TEXTURE_2D_ARRAY, gl.NEAREST); gl.texImage3D(gl.TEXTURE_2D_ARRAY, 0, gl.RGBA8_SNORM, 512, rows, M, 0, gl.RGBA, gl.BYTE, d);
    this.bones = this.texture(gl.TEXTURE_2D, gl.NEAREST); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, 5, BONES, 0, gl.RGBA, gl.FLOAT, null); this.data = new Float32Array(BONES * 20);
    this.shadow = this.texture(gl.TEXTURE_2D_ARRAY, gl.LINEAR); this.res = this.soft ? 384 : 1024;
    gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 1, gl.DEPTH_COMPONENT16, this.res, this.res, LAYERS);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL);
    this.shadowFbo = Array.from({ length: LAYERS }, (_, i) => { const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, this.shadow, 0, i); gl.drawBuffers([gl.NONE]); return f; });
    this.floor = gl.createVertexArray(); gl.bindVertexArray(this.floor);
    const F = 9; at(0, new Float32Array([-F, 0, -F, F, 0, -F, F, 0, F, -F, 0, -F, F, 0, F, -F, 0, F]), 3, gl.FLOAT); gl.bindVertexArray(null);
  }
  texture(kind, filter) { const gl = this.gl, t = gl.createTexture(); gl.bindTexture(kind, t); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, filter], [gl.TEXTURE_MAG_FILTER, filter], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(kind, k, v); return t; }
  program(vs, fs, feedback) {
    const gl = this.gl, p = gl.createProgram();
    for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS) && !gl.isContextLost()) throw Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
    if (feedback) gl.transformFeedbackVaryings(p, ["oPos", "oNor", "oTint"], gl.INTERLEAVED_ATTRIBS);
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw Error(gl.getProgramInfoLog(p));
    const u = {}; for (let i = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) - 1; i >= 0; i--) { const n = gl.getActiveUniform(p, i).name; u[n.replace("[0]", "")] = gl.getUniformLocation(p, n); }
    return { p, u };
  }
  posed(count, index, shade) { // where posed vertices land, and how to draw them
    const gl = this.gl, buf = gl.createBuffer(), ib = gl.createBuffer(), vao = gl.createVertexArray();
    gl.bindVertexArray(null); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, count * 32, gl.DYNAMIC_COPY);
    gl.bindVertexArray(vao); [[0, 3, 0], [1, 3, 12], [2, 2, 24]].forEach(([i, s, o]) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, s, gl.FLOAT, false, 32, o); });
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, index, gl.STATIC_DRAW);
    let dark = vao;
    if (shade) { // fewer triangles for casting shadows
      dark = gl.createVertexArray(); gl.bindVertexArray(dark); [[0, 3, 0], [1, 3, 12], [2, 2, 24]].forEach(([i, s, o]) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, s, gl.FLOAT, false, 32, o); });
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, shade, gl.STATIC_DRAW);
    }
    gl.bindVertexArray(null); gl.bindBuffer(gl.ARRAY_BUFFER, null);
    return { buf, ib, vao, dark, darkN: (shade || index).length, n: index.length, count };
  }
  prepare(mv) {
    if (!mv.slide_) {
      mv.slide_ = {}; let o = 0; mv.slideAt.forEach((b, i) => { mv.slide_[b] = [o, mv.slideKeys[i]]; o += mv.slideKeys[i] * 3; });
      mv.body_ = points(mv.hull); mv.body_.push(...mv.body_.filter((p) => p[1] < 0.05).map((p) => [p[0], 0, p[2]])); mv.all_ = [...mv.body_, ...points(mv.frame)];
    }
    let g = this.props.get(mv); if (g) return g;
    const gl = this.gl, K = this.kit; let nv = 0, ni = 0;
    for (const [k] of mv.pieces) { nv += K.geos[k][1]; ni += K.geos[k][3]; }
    const pos = new Float32Array(nv * 3), nor = new Int8Array(nv * 4), tag = new Float32Array(nv * 2), idx = new Uint32Array(ni), box = mv.box_ = []; let a = 0, b = 0;
    mv.pieces.forEach(([k, mt, body], j) => {
      const [v0, vn, i0, inn, lx, ly, lz, s] = K.geos[k], X = mv.piece.subarray(j * 12, j * 12 + 12), c = (r, q) => X[r * 4 + q];
      const C = [[c(1, 1) * c(2, 2) - c(1, 2) * c(2, 1), c(1, 2) * c(2, 0) - c(1, 0) * c(2, 2), c(1, 0) * c(2, 1) - c(1, 1) * c(2, 0)], [c(0, 2) * c(2, 1) - c(0, 1) * c(2, 2), c(0, 0) * c(2, 2) - c(0, 2) * c(2, 0), c(0, 1) * c(2, 0) - c(0, 0) * c(2, 1)], [c(0, 1) * c(1, 2) - c(0, 2) * c(1, 1), c(0, 2) * c(1, 0) - c(0, 0) * c(1, 2), c(0, 0) * c(1, 1) - c(0, 1) * c(1, 0)]];
      const det = c(0, 0) * C[0][0] + c(0, 1) * C[0][1] + c(0, 2) * C[0][2], sg = det < 0 ? -1 : 1;
      for (let i = 0; i < vn; i++) {
        const o = (v0 + i) * 3, x = lx + (K.pos[o] / 65535) * s, y = ly + (K.pos[o + 1] / 65535) * s, z = lz + (K.pos[o + 2] / 65535) * s, n = [0, 1, 2].map((r) => sg * (C[r][0] * K.normal[o] + C[r][1] * K.normal[o + 1] + C[r][2] * K.normal[o + 2])), l = Math.hypot(...n) || 1;
        for (let r = 0; r < 3; r++) { pos[(a + i) * 3 + r] = c(r, 0) * x + c(r, 1) * y + c(r, 2) * z + c(r, 3); nor[(a + i) * 4 + r] = (n[r] / l) * 127; }
        tag[(a + i) * 2] = body; tag[(a + i) * 2 + 1] = mt;
      }
      for (let i = 0; i < inn; i++) idx[b + i] = a + K.index[i0 + i];
      // corners, so that the lamps' shadow maps cover the equipment too
      for (let q = 0; q < 8; q++) { const e = [0, 1, 2].map((r) => { let lo = 1e9, hi = -1e9; for (let i = a; i < a + vn; i += 3) { const v = pos[i * 3 + r]; lo = Math.min(lo, v); hi = Math.max(hi, v); } return (q >> r) & 1 ? hi : lo; }); box.push([body, e]); }
      a += vn; b += inn;
    });
    g = null;
    if (nv) {
      const vao = gl.createVertexArray(); gl.bindVertexArray(vao); this.at(0, pos, 3, gl.FLOAT); const b0 = gl.getParameter(gl.ARRAY_BUFFER_BINDING); this.at(1, nor, 3, gl.BYTE, true, false, 4, 0); const b1 = gl.getParameter(gl.ARRAY_BUFFER_BINDING); this.at(2, tag, 2, gl.FLOAT); const b2 = gl.getParameter(gl.ARRAY_BUFFER_BINDING);
      g = { rest: vao, bufs: [b0, b1, b2], ...this.posed(nv, idx), data: new Float32Array(BONES * 20) };
    }
    if (this.props.size > 6) { const [k, v] = this.props.entries().next().value; this.props.delete(k); if (v) { for (const x of [...v.bufs, v.buf, v.ib]) gl.deleteBuffer(x); gl.deleteVertexArray(v.vao); gl.deleteVertexArray(v.rest); } }
    this.props.set(mv, g); return g;
  }
  feed(prog, rest, out, data) {
    const gl = this.gl; gl.useProgram(prog.p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.bones); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 5, BONES, gl.RGBA, gl.FLOAT, data); gl.uniform1i(prog.u.bones, 0);
    gl.bindVertexArray(rest); gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK, this.tf); gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER, 0, out.buf); gl.enable(gl.RASTERIZER_DISCARD); gl.beginTransformFeedback(gl.POINTS); gl.drawArrays(gl.POINTS, 0, out.count); gl.endTransformFeedback(); gl.disable(gl.RASTERIZER_DISCARD); gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER, 0, null); gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK, null);
  }
  target(w, h) {
    const key = w + "x" + h, gl = this.gl; if (this.targets[key]) return this.targets[key];
    const all = Object.keys(this.targets); if (all.length > 2) { const o = this.targets[all[0]]; [o.ms, o.one, o.sum].forEach((f) => gl.deleteFramebuffer(f)); gl.deleteRenderbuffer(o.c); gl.deleteRenderbuffer(o.z); gl.deleteTexture(o.a); gl.deleteTexture(o.s); delete this.targets[all[0]]; }
    const s = Math.min(4, gl.getParameter(gl.MAX_SAMPLES)), rb = (f) => { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, s, f, w, h); return r; };
    const o = { c: rb(gl.RGBA16F), z: rb(gl.DEPTH_COMPONENT24), levels: Math.floor(Math.log2(Math.max(w, h))) + 1 };
    o.ms = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, o.ms); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, o.c); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, o.z);
    const tex = (levels) => { const t = this.texture(gl.TEXTURE_2D, gl.LINEAR); gl.texStorage2D(gl.TEXTURE_2D, levels, gl.RGBA16F, w, h); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return [t, f]; };
    [o.a, o.one] = tex(1); [o.s, o.sum] = tex(o.levels); gl.bindTexture(gl.TEXTURE_2D, o.s); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    return (this.targets[key] = o);
  }
  // Draws `passes` more passes of the picture and shows it. Keep `from` at 0 for a new picture.
  draw(mv, { u, az, elev, zoom = 1, shift = [0, 0], size, role, colours, from = 0, passes = 1, lights = LAYERS, rough = false }) {
    const gl = this.gl, m = this.m, P = this.prepare(mv); let p;
    if (!from || this.now !== mv) {
      this.now = mv; pose(m, mv, u, this.data);
      gl.useProgram((p = this.pPose).p); gl.uniform3fv(p.u.lo, m.origin); gl.uniform1f(p.u.size, m.size);
      const r = new Float32Array(64); m.regions.forEach((k, i) => { r[2 * i] = role(k) === 1 ? 1 : 0; r[2 * i + 1] = role(k) === 2 ? 1 : 0; }); gl.uniform2fv(p.u.role, r);
      const w = new Float32Array(16), v = [0]; let o = 0; mv.morphs.forEach((k, i) => { const j = m.morphs.indexOf(k.slice(0, -2)); track(v, 0, 1, mv.morph, o, mv.morphKeys[i], u); o += mv.morphKeys[i]; if (j >= 0) w[2 * j + (k.endsWith("_R") ? 1 : 0)] = Math.max(v[0], 0); });
      gl.uniform2fv(p.u.morph, w); gl.uniform1fv(p.u.mscale, [...m.morphs.map((k) => m.morphScale[k] * 127), 0].slice(0, 8));
      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D_ARRAY, this.morphs); gl.uniform1i(p.u.morphs, 1);
      this.feed(p, this.rest, this.body, this.data);
      mv.reach_ = mv.body_;
      if (P) { let q = 0; const B = (mv.bodies_ = []); mv.bodies.forEach((n, i) => { const x = new Float32Array(12); track(x, 0, 12, mv.body, q, n, u); q += n * 12; P.data.set(x, i * 20); B.push(x); }); this.feed(this.pProp, P.rest, P, P.data);
        mv.reach_ = [...mv.body_, ...mv.box_.map(([b, e]) => [0, 1, 2].map((r) => B[b][r * 4] * e[0] + B[b][r * 4 + 1] * e[1] + B[b][r * 4 + 2] * e[2] + B[b][r * 4 + 3]))]; }
    }
    const meshes = P ? [this.body, P] : [this.body], t = this.target(size, size), cam = camera(mv, az, elev, zoom), V = view(cam.c, cam.d, cam.r, cam.u, cam.D), f = 1 / Math.tan(rad(FOV / 2)), near = Math.max(cam.D - 6, 0.1), far = cam.D + 12; cam.c = cam.c.map((v, i) => v + (cam.r[i] * shift[0] + cam.u[i] * shift[1])); const eye = cam.c.map((v, i) => v + cam.d[i] * cam.D);
    gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE);
    for (let k = from; k < from + passes; k++) {
      const L = lamps(az, k), lv = L.map((l) => lampView(l, mv.reach_)); let jump = Math.max(1, Math.round(LAYERS / lights));
      gl.useProgram((p = this.pDepth).p); gl.viewport(0, 0, this.res, this.res); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.6, 2);
      L.forEach((l, i) => { if (i % jump) return; gl.bindFramebuffer(gl.FRAMEBUFFER, this.shadowFbo[i]); gl.clear(gl.DEPTH_BUFFER_BIT); gl.uniformMatrix4fv(p.u.m, false, lv[i].m); for (const g of meshes) { gl.bindVertexArray(g.dark); gl.drawElements(gl.TRIANGLES, g.darkN, gl.UNSIGNED_INT, 0); } });
      gl.disable(gl.POLYGON_OFFSET_FILL);
      gl.bindFramebuffer(gl.FRAMEBUFFER, t.ms); gl.viewport(0, 0, size, size); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.useProgram((p = this.pScene).p); const jx = k ? (frac(k * 0.7548776662) - 0.5) / size : 0, jy = k ? (frac(k * 0.5698402909) - 0.5) / size : 0;
      gl.uniformMatrix4fv(p.u.m, false, mat([f, 0, 0, 0, 0, f, 0, 0, 2 * jx, 2 * jy, (far + near) / (near - far), -1, 0, 0, (2 * far * near) / (near - far), 0], V));
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, this.shadow); gl.uniform1i(p.u.shadow, 0);
      const sel = L.map((l, i) => i).filter((i) => i % jump === 0); // thinned on slow machines
      gl.uniform1i(p.u.count, LAYERS); gl.uniformMatrix4fv(p.u.lm, false, lv.reduce((a, v, i) => (a.set(v.m, i * 16), a), new Float32Array(LAYERS * 16)));
      gl.uniform4fv(p.u.ld, L.flatMap((l) => [...l.d, l.key])); gl.uniform3fv(p.u.le, L.flatMap((l, i) => (sel.includes(i) ? l.e.map((v) => v * jump) : [0, 0, 0]))); gl.uniform2fv(p.u.lp, lv.flatMap((v) => v.px));
      gl.uniform1f(p.u.blur, k || passes > 3 ? 0.006 : 0.016); gl.uniform3fv(p.u.eye, eye); gl.uniform2f(p.u.size, size, size); gl.uniform1f(p.u.fade, 1);
      gl.uniform3fv(p.u.kit, Object.values(KIT).flatMap(hex)); gl.uniform3fv(p.u.clay, CLAY); gl.uniform3fv(p.u.primary, hex(colours[0])); gl.uniform3fv(p.u.second, hex(colours[1])); gl.uniform1f(p.u.floorPass, 0);
      for (const g of meshes) { gl.bindVertexArray(rough ? g.dark : g.vao); gl.drawElements(gl.TRIANGLES, rough ? g.darkN : g.n, gl.UNSIGNED_INT, 0); }
      gl.uniform1f(p.u.floorPass, 1); gl.bindVertexArray(this.floor); gl.drawArrays(gl.TRIANGLES, 0, 6);
      gl.bindFramebuffer(gl.READ_FRAMEBUFFER, t.ms); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, t.one); gl.blitFramebuffer(0, 0, size, size, 0, 0, size, size, gl.COLOR_BUFFER_BIT, gl.NEAREST);
      gl.bindFramebuffer(gl.FRAMEBUFFER, t.sum); gl.bindVertexArray(this.bare); gl.disable(gl.DEPTH_TEST);
      if (k) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); }
      gl.useProgram(this.pCopy.p); gl.bindTexture(gl.TEXTURE_2D, t.a); gl.uniform1i(this.pCopy.u.t, 0); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST);
    }
    gl.disable(gl.DEPTH_TEST);
    if (this.canvas.width !== size) this.canvas.width = this.canvas.height = size;
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, size, size); gl.bindVertexArray(this.bare); gl.useProgram((p = this.pGrade).p);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.s); gl.generateMipmap(gl.TEXTURE_2D); gl.uniform1i(p.u.t, 0); gl.uniform1f(p.u.k, 1 / (from + passes)); gl.uniform1f(p.u.lod, Math.log2(size / 62)); gl.drawArrays(gl.TRIANGLES, 0, 3);
    return this.canvas;
  }
}
let shared;
export const studio = () => (shared ??= model().then(([a, b]) => new Studio(a, b)).catch((e) => { shared = null; throw e; }));
export const PALETTE = ["#f4441b", "#f79a52"];
