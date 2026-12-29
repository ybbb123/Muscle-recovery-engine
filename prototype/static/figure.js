const vertex = `#version 300 es
layout(location=0) in vec3 position;
layout(location=1) in vec3 normal;
layout(location=2) in vec2 coords;
layout(location=3) in float material;
uniform float angle, aspect, zoom;
out vec3 n,point;
out vec2 uv;
flat out int mat;
void main(){
  float c=cos(angle), s=sin(angle);
  mat=int(material); uv=coords;
  mat3 turn=mat3(c,0.,-s, 0.,1.,0., s,0.,c);
  n=turn*normal;
  point=turn*(position-vec3(0.,mix(.92,1.35,(zoom-1.)/1.1),.04));
  gl_Position=vec4(point.xy*vec2(1./aspect,1.)*min(1.04,aspect*1.44)*zoom,-point.z,1.);
}`;
const fragment = `#version 300 es
precision highp float;
in vec3 n,point;
in vec2 uv;
flat in int mat;
uniform sampler2D regions, relief, fibre;
uniform int style, selected, used, pick;
out vec4 color;
void main(){
  int id=mat==0?int(round(texture(regions,uv).r*255.)):0;
  int groupID=id>=1&&id<=4?1:id==5||id==6?2:id>=21&&id<=24?3:0;
  if(pick==1){color=vec4(float(groupID)/255.,float(id)/255.,0.,1.);return;}
  vec3 N=normalize(n);
  float height=texture(relief,uv).r;
  float lines=texture(fibre,uv).r;
  vec3 a=dFdx(point), b=dFdy(point);
  vec3 u=cross(b,N), v=cross(N,a);
  float d=dot(a,u);
  vec3 slope=(dFdx(height)*u+dFdy(height)*v)*sign(d)/max(abs(d),1.e-8);
  if(mat==0) N=normalize(N-(style==1?.002:.008)*slope);
  float l=dot(N,normalize(vec3(-.52,.74,.63)));
  float edge=pow(1.-abs(N.z),2.);
  vec3 base=mat==0?vec3(.67,.735,.76):vec3(.15,.2,.255);
  if(id>0&&id<77)base*=.82+.22*height;
  if(groupID>0&&(used & (1<<groupID))!=0)base=vec3(.23,.8,.72);
  if(groupID!=0&&groupID==selected)base=vec3(1.,.57,.27);
  vec3 rgb=base*(.6+.52*l+.12*N.z)+vec3(.33,.43,.54)*edge;
  if(style==0){
    rgb+=.24*pow(max(dot(N,normalize(vec3(-.35,.48,1.))),0.),24.);
    if(id!=0)rgb+=.14*(lines-.5);
  }else if(style==1){
    rgb=base*(.88+.17*l)+.08*edge;
  }else{
    vec2 stepUV=clamp(fwidth(uv)*.68,vec2(.0005),vec2(.0028));
    float border=0.;
    if(mat==0){
      for(int k=-1;k<=1;k+=2){
        border=max(border,abs(float(id)-round(texture(regions,uv+vec2(float(k)*stepUV.x,0.)).r*255.)));
        border=max(border,abs(float(id)-round(texture(regions,uv+vec2(0.,float(k)*stepUV.y)).r*255.)));
      }
    }
    float hatch=step(.78,fract((gl_FragCoord.x+gl_FragCoord.y)*.15));
    rgb=mix(base,vec3(1.),.22)*(.8+.22*step(.15,l)-.14*hatch*step(l,.2));
    if(border>.1||edge>.55)rgb=mix(rgb,vec3(.09,.18,.23),.78);
  }
  color=vec4(rgb,1.);
}`;

export async function figure(canvas, select) {
  const g = canvas.getContext("webgl2", {
    antialias: true,
    preserveDrawingBuffer: true,
  });
  if (!g) throw Error("WebGL 2 required");
  const program = g.createProgram();
  for (const [type, source] of [
    [g.VERTEX_SHADER, vertex],
    [g.FRAGMENT_SHADER, fragment],
  ]) {
    const shader = g.createShader(type);
    g.shaderSource(shader, source);
    g.compileShader(shader);
    if (!g.getShaderParameter(shader, g.COMPILE_STATUS))
      throw Error(g.getShaderInfoLog(shader));
    g.attachShader(program, shader);
  }
  g.linkProgram(program);
  if (!g.getProgramParameter(program, g.LINK_STATUS))
    throw Error(g.getProgramInfoLog(program));
  g.useProgram(program);
  const loc = (name) => g.getUniformLocation(program, name);
  const parts = [];
  const data = await (await fetch("/body.bin")).arrayBuffer();
  for (let offset = 0; offset < data.byteLength; ) {
    const [size, count] = new Uint32Array(data, offset, 2);
    const vao = g.createVertexArray();
    g.bindVertexArray(vao);
    offset += 8;
    g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer());
    g.bufferData(
      g.ARRAY_BUFFER,
      new Float32Array(data, offset, size),
      g.STATIC_DRAW,
    );
    offset += 4 * size;
    g.bindBuffer(g.ELEMENT_ARRAY_BUFFER, g.createBuffer());
    g.bufferData(
      g.ELEMENT_ARRAY_BUFFER,
      new Uint32Array(data, offset, count),
      g.STATIC_DRAW,
    );
    offset += 4 * count;
    [3, 3, 2, 1].forEach((size, i) => {
      g.enableVertexAttribArray(i);
      g.vertexAttribPointer(i, size, g.FLOAT, false, 36, [0, 12, 24, 32][i]);
    });
    parts.push({ vao, count });
  }
  await Promise.all(
    ["regions", "relief", "fibre"].map(async (name, i) => {
      const image = new Image();
      image.src = "/atlas-" + name + ".webp";
      await image.decode();
      g.activeTexture(g.TEXTURE0 + i);
      g.bindTexture(g.TEXTURE_2D, g.createTexture());
      g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, image);
      g.generateMipmap(g.TEXTURE_2D);
      g.texParameteri(
        g.TEXTURE_2D,
        g.TEXTURE_MAG_FILTER,
        i ? g.LINEAR : g.NEAREST,
      );
      g.texParameteri(
        g.TEXTURE_2D,
        g.TEXTURE_MIN_FILTER,
        i ? g.LINEAR_MIPMAP_LINEAR : g.NEAREST,
      );
      g.uniform1i(loc(name), i);
    }),
  );
  g.enable(g.DEPTH_TEST);
  g.disable(g.DITHER);
  let angle = 0,
    zoom = 1,
    style = 0,
    start;
  function draw(pick = 0) {
    g.clear(g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT);
    g.uniform1i(loc("pick"), pick);
    g.uniform1f(loc("angle"), angle);
    g.uniform1f(loc("zoom"), zoom);
    for (const { vao, count } of parts) {
      g.bindVertexArray(vao);
      g.drawElements(g.TRIANGLES, count, g.UNSIGNED_INT, 0);
    }
  }
  function resize() {
    if (!canvas.clientWidth || !canvas.clientHeight) return;
    const scale = Math.min(devicePixelRatio + 0.5, 2.5);
    canvas.width = canvas.clientWidth * scale;
    canvas.height = canvas.clientHeight * scale;
    g.viewport(0, 0, canvas.width, canvas.height);
    g.uniform1f(loc("aspect"), canvas.width / canvas.height);
    draw();
  }
  new ResizeObserver(resize).observe(canvas);
  canvas.onpointerdown = (e) => {
    canvas.setPointerCapture(e.pointerId);
    start = { x: e.clientX, y: e.clientY, angle };
  };
  canvas.onpointercancel = () => (start = null);
  canvas.onpointermove = (e) => {
    if (start && style !== 2) {
      angle = start.angle + (e.clientX - start.x) * 0.013;
      draw();
    }
  };
  canvas.onpointerup = (e) => {
    if (!start) return;
    const tap = Math.hypot(e.clientX - start.x, e.clientY - start.y) < 7;
    start = null;
    if (!tap) return;
    const rect = canvas.getBoundingClientRect(),
      px = new Uint8Array(4);
    draw(1);
    g.readPixels(
      ((e.clientX - rect.left) * canvas.width) / rect.width,
      ((rect.bottom - e.clientY) * canvas.height) / rect.height,
      1,
      1,
      g.RGBA,
      g.UNSIGNED_BYTE,
      px,
    );
    draw();
    if (px[3]) select(px[0]);
  };
  return {
    compare() {
      const previous = angle,
        scale = zoom;
      zoom = 1;
      const views = [0, 1, 2].map((i) => {
        g.uniform1i(loc("style"), i);
        return [0, Math.PI].map((a) => {
          angle = a;
          draw();
          const copy = document.createElement("canvas");
          copy.width = canvas.width;
          copy.height = canvas.height;
          copy.getContext("2d").drawImage(canvas, 0, 0);
          return copy;
        });
      });
      angle = previous;
      zoom = scale;
      g.uniform1i(loc("style"), style);
      draw();
      return views;
    },
    turn(back) {
      angle = back ? Math.PI : 0;
      draw();
    },
    zoom() {
      zoom = zoom === 1 ? 2.1 : 1;
      draw();
      return zoom;
    },
    update(mode, selected, used) {
      if (style !== mode) angle = Math.round(angle / Math.PI) * Math.PI;
      style = mode;
      for (const [key, value] of Object.entries({ style, selected, used }))
        g.uniform1i(loc(key), value);
      draw();
    },
  };
}
