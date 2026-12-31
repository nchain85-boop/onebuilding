// Draws the building. Light and colour are baked into every corner; this adds reflections, the lift and people moving in.
import { FLOOR, FLOORS, PAPERS, floorOf, sideOf, clamp, smooth } from './rules.js';
const PAPER0 = 18, PAPER_LAYER = { baker: 18, plants: 19, blue: 20, green: 21, brown: 22, grey: 23, night: 24, kids: 25, plaster: 26, dusk: 27 }, LAYERS = 28;
const VS = `#version 300 es
precision highp float;
layout(location=0) in vec3 aP; layout(location=1) in vec2 aT; layout(location=2) in vec3 aN; layout(location=3) in float aG; layout(location=4) in vec2 aUV;
layout(location=5) in vec3 aC; layout(location=6) in float aY; layout(location=7) in vec3 aL; layout(location=8) in float aF; layout(location=9) in vec4 aM; layout(location=10) in vec2 aLM;
uniform mat4 uVP; uniform vec3 uLo, uSp, uOff, uEye; uniform float uT, uIn, uThing, uGate, uSpread, uSpin, uAll;
out vec3 vP, vN, vC, vL; out vec2 vUV, vLM; flat out float vY, vF; out vec4 vM; out float vA; out vec3 vLocal;
void main(){
  vec3 p = uLo + aP*uSp, n = aN; vec2 t = aT*255./127.;
  float a = uGate>.5 ? 1. : t.x<.004 ? 1. : smoothstep(t.x, t.x+.075, uT*1.09), b = t.y>1.9 ? 0. : smoothstep(t.y, t.y+.07, uT);
  a *= 1.-b; if(uAll>.5) a = 1.;
  p.x += uIn*(1.-a)*.3; p.z += (1.-a)*.015;
  if(uGate>.5) p.x += t.x*8.*uSpread;
  if(uSpin!=0.){ vec3 c = vec3(-.1,0.,.62); float s=sin(uSpin), k=cos(uSpin); vec3 q=p-vec3(-.1,2.05,.62); q.xz=mat2(k,s,-s,k)*q.xz; p=q+vec3(-.1,2.05,.62); n.xz=mat2(k,s,-s,k)*n.xz; }
  if(aG>.5 && uThing>-.5 && abs(aG-uThing)>.5) a = 0.;
  vLocal = p; p += uOff; vP = p; vN = n; vC = aC; vL = aL; vUV = aUV*16.; vLM = aLM; vY = aY; vF = aF; vM = aM; vA = a;
  gl_Position = a<.004 ? vec4(2.,2.,2.,1.) : uVP*vec4(p,1.);
}`;
const FS = `#version 300 es
precision highp float; precision highp sampler2DArray;
in vec3 vP, vN, vC, vL, vLocal; in vec2 vUV, vLM; flat in float vY, vF; in vec4 vM; in float vA; out vec4 o;
uniform sampler2DArray uTex; uniform sampler2D uL0, uL1; uniform vec3 uEye, uDoor[2]; uniform float uShow, uMap, uMix, uPaper, uLit, uDir, uExp, uDim;
vec3 lin(vec3 c){ return mix(c/12.92, pow((c+.055)/1.055, vec3(2.4)), step(.04045, c)); }
vec3 agx(vec3 v){
  const mat3 A = mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859);
  const mat3 B = mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405);
  const mat3 S = mat3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956), Z = mat3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187);
  v = A*(S*v); v = clamp((log2(max(v,1e-10))+12.47393)/(4.026069+12.47393),0.,1.);
  vec3 x2=v*v, x4=x2*x2; v = 15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232;
  v = mix(vec3(dot(v,vec3(.2126,.7152,.0722))), pow(max(v,0.),vec3(1.28))*1.03, 1.06);
  v = B*v; v = pow(max(v,0.), vec3(2.2)); return clamp(Z*v,0.,1.);
}
vec3 enc(vec3 c){ return mix(c*12.92, 1.055*pow(c,vec3(1./2.4))-.055, step(.0031308,c)); }
float hash(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
void main(){
  if(vA<.996 && hash(floor(gl_FragCoord.xy))>vA) discard;
  float layer = vF==8. && uPaper>.5 ? uPaper : vY; vec4 t = texture(uTex, vec3(vUV, layer));
  vec3 base = lin(vC)*lin(t.rgb), N = normalize(vN), V = normalize(uEye-vP);
  if(vF==1.) base = uDoor[0]; else if(vF==2.) base = uDoor[1];
  if(dot(N,V)<0.) N = -N;
  if((layer>2.5&&layer<5.5)||(layer>6.5&&layer<8.5)){     // raise the tiles, bricks and boards
    vec3 dx=dFdx(vP), dy=dFdy(vP); float h=t.a*(layer<3.5?.009:layer<5.5?.0036:.0022), hx=dFdx(h), hy=dFdy(h);
    vec3 r1=cross(dy,N), r2=cross(N,dx); float det=dot(dx,r1); N = normalize(abs(det)*N-sign(det)*(hx*r1+hy*r2)+1e-9*N);
  }
  vec3 L = vL*vL*4.; if(uMap>.5){ vec3 a=texture(uL0,vLM).rgb, b=texture(uL1,vLM).rgb; L = mix(a*a,b*b,uMix)*4.; }
  if(uShow>.5&&uShow<1.5) base = vec3(.72); if(uShow>1.5) L = vec3(.62);
  float rough=vM.x, metal=vM.y, emit=vM.z*6.375, coat=vM.w;
  vec3 R = reflect(-V,N); float lum = dot(L,vec3(.3,.6,.1)), nv = clamp(dot(N,V),0.,1.);
  float front = smoothstep(-.25-rough*.4,.35+rough*.4,-R.y); vec3 sky = mix(vec3(.30,.33,.36),vec3(.46,.54,.64),smoothstep(-.3,.6,R.z));
  vec3 inside = L*mix(vec3(.5),vec3(.95,.8,.62),.6)+.02;
  float occ = clamp(lum*3.2+.12,0.,1.); vec3 env = mix(inside, sky*occ, front);
  vec3 S = normalize(vec3(-.52,-.8,.44)); float sun = smoothstep(.32,.75,lum)*pow(max(dot(R,S),0.),mix(900.,14.,sqrt(rough)))*mix(9.,.35,sqrt(rough));
  env += vec3(1.,.85,.65)*sun; vec3 F0 = mix(vec3(.04),base,metal); float gl = 1.-rough;
  vec3 F = F0+(max(vec3(gl*gl*.55),F0)-F0)*pow(1.-nv,5.); F += coat*(.02+.22*pow(1.-nv,5.))*(1.-metal)*gl;
  vec3 c = base*L*(1.-metal)+F*env*(metal>.5?1.25:1.);
  if(uShow>1.5) c = base*.62; if(emit>0.&&uShow<1.5) c += (layer==17.?lin(t.rgb):lin(vC))*emit;
  if(vF==3.) c = mix(vec3(.10,.06,.03),vec3(2.6,1.0,.22),uLit); if(vF==4.) c = mix(vec3(.10,.06,.03),vec3(2.6,1.0,.22),step(.5,uDir)); if(vF==5.) c = mix(vec3(.10,.06,.03),vec3(2.6,1.0,.22),step(.5,-uDir));
  if(vF==6.) c += vec3(1.4,.6,.15)*uLit;
  if(vF==7.){  // the lift mirror sees the roofs across the road, and the far side of the landing
    vec2 q = vec2(R.x*1.7+.36, R.z*1.7+.32+ (vLocal.z-1.48)*.34); vec3 m = lin(texture(uTex,vec3(vec2(q.x+(vLocal.x)*.5,1.-0.)*vec2(1.,0.)+vec2(0.,q.y),17.)).rgb)*.62;
    float gx=abs(vLocal.x*1.35+R.x*2.); m = mix(m, vec3(.34,.055,.03)*1.1, smoothstep(.49,.495,gx)); m = mix(m, vec3(.40,.35,.27), smoothstep(.545,.55,gx)); c = m; }
  c *= uExp; o = vec4(enc(agx(c)),1.);
  if(uDim>0.) o.rgb = mix(o.rgb, vec3(.66,.78,.86), uDim);
}`;
const DVS = `#version 300 es
in vec2 q; uniform mat4 uVP; uniform vec3 uO,uX,uY; out vec2 u; void main(){ u=q; gl_Position=uVP*vec4(uO+uX*(q.x-.5)+uY*(q.y-.5),1.); }`;
const DFS = `#version 300 es
precision mediump float; in vec2 u; out vec4 o; uniform sampler2D uT; uniform float uA; void main(){ vec4 c=texture(uT,vec2(u.x,1.-u.y)); o=vec4(c.rgb,c.a*uA); if(o.a<.02) discard; }`;

// ---- small matrix kit, column major, Z up ----
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], norm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); };
function viewProj(eye, at, fov, aspect) {
  const f = norm(sub(at, eye)), r = norm(cross(f, [0, 0, 1])), u = cross(r, f), n = .6, F = 60, k = 1 / Math.tan(fov / 2), z = (F + n) / (n - F), w = 2 * F * n / (n - F);
  const X = k / aspect, V = [r[0], u[0], -f[0], r[1], u[1], -f[1], r[2], u[2], -f[2], -dot(r, eye), -dot(u, eye), dot(f, eye)], m = new Float32Array(16);
  for (let i = 0; i < 4; i++) { const a = V[i * 3], b = V[i * 3 + 1], c = V[i * 3 + 2], d = i === 3 ? 1 : 0; m[i * 4] = a * X; m[i * 4 + 1] = b * k; m[i * 4 + 2] = c * z + d * w; m[i * 4 + 3] = -c; }
  return m;
}
export function project(vp, p, W, H) { const x = vp[0] * p[0] + vp[4] * p[1] + vp[8] * p[2] + vp[12], y = vp[1] * p[0] + vp[5] * p[1] + vp[9] * p[2] + vp[13], w = vp[3] * p[0] + vp[7] * p[1] + vp[11] * p[2] + vp[15]; return [(x / w * .5 + .5) * W, (.5 - y / w * .5) * H, w]; }

// slanted landing walls, as in models/parts.py
const SX = .8, SY = 1.6, FX = 1.7, LW = Math.hypot(FX - SX, SY), HW = 4.9;
export function wallPoint(side, along, out, z) {     // along: metres from the front edge
  const d = [side * -(FX - SX) / LW, SY / LW, 0], n = [-side * SY / LW, -(FX - SX) / LW, 0]; return [side * FX + d[0] * along + n[0] * out, d[1] * along + n[1] * out, z];
}
export const flatX = n => (sideOf(n) < 0 ? -HW : HW - 2.75);

export async function createStage(canvas, onProgress = () => {}) {
  const gl = canvas.getContext('webgl2', { antialias: true, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: false }); if (!gl) throw new Error('no-webgl2');
  const S = { gl, eye: [0, -18, 6], at: [0, 0, 6], fov: .5, parts: {}, tris: 0 };
  let prog, dprog, U, DU, tex, quad, raws = {}, bitmaps = {}, decals = {};
  const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); return x; };
  const link = (v, f) => { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, v)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, f)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p) || p && gl.getError()); return new Proxy({ p }, { get: (o, k) => (k in o ? o[k] : (o[k] = gl.getUniformLocation(p, k))) }); };
  const mips = n => 1 + Math.floor(Math.log2(n));

  async function load(url) {
    const r = await fetch(url); if (!r.ok) throw new Error(url); const b = new Uint8Array(await r.arrayBuffer());
    if (b[0] !== 31 || b[1] !== 139) return b.buffer;                     // some servers unpack it for us
    return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  }
  const image = async url => { const i = new Image(); i.src = url; await i.decode(); return i; };
  function upload(name) {
    const buf = raws[name], dv = new DataView(buf), hl = dv.getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hl))), at = 4 + hl, ST = 28, vb = new Uint8Array(buf, at, h.n * ST);
    const vao = gl.createVertexArray(); gl.bindVertexArray(vao); const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, vb, gl.STATIC_DRAW);
    const A = (i, n, t, o) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, true, ST, o); }, B = gl.UNSIGNED_BYTE;
    A(0, 3, gl.UNSIGNED_SHORT, 0); A(1, 2, B, 6); A(2, 3, gl.BYTE, 8); A(4, 2, gl.SHORT, 12); A(5, 3, B, 16); A(7, 3, B, 20); A(9, 4, B, 24);
    for (const [i, o] of [[3, 11], [6, 19], [8, 23]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 1, B, false, ST, o); }
    let q = at + h.n * ST; if (h.lm) { const e = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, e); gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(buf, q, h.n * 4), gl.STATIC_DRAW); gl.enableVertexAttribArray(10); gl.vertexAttribPointer(10, 2, gl.UNSIGNED_SHORT, true, 4, 0); q += h.n * 4; }
    const e = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, e); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint8Array(buf, q, h.i * (h.wide ? 4 : 2)), gl.STATIC_DRAW); gl.bindVertexArray(null);
    S.parts[name] = { vao, n: h.i, t: h.wide ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT, lo: h.lo, sp: h.sp };
  }
  function lightMap(name) {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, bitmaps[name]); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); S.parts[name] = t;
  }
  function surfaces() {
    const im = bitmaps.surfaces, s = im.width, c = document.createElement('canvas'); c.width = c.height = s; const x = c.getContext('2d', { willReadFrequently: true });
    tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D_ARRAY, tex); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, mips(s), gl.RGBA8, s, s, LAYERS);
    for (let i = 0; i < LAYERS; i++) { x.clearRect(0, 0, s, s); x.drawImage(im, 0, -i * s); const d = x.getImageData(0, 0, s, s), f = new Uint8Array(d.data.length); for (let y = 0; y < s; y++) f.set(d.data.subarray((s - 1 - y) * s * 4, (s - y) * s * 4), y * s * 4); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, s, s, 1, gl.RGBA, gl.UNSIGNED_BYTE, f); }
    gl.generateMipmap(gl.TEXTURE_2D_ARRAY); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    const e = gl.getExtension('EXT_texture_filter_anisotropic'); if (e) gl.texParameterf(gl.TEXTURE_2D_ARRAY, e.TEXTURE_MAX_ANISOTROPY_EXT, 4);
  }
  function setup() {
    prog = link(VS, FS); dprog = link(DVS, DFS); U = prog; DU = dprog; S.parts = {}; surfaces();
    quad = gl.createVertexArray(); gl.bindVertexArray(quad); const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); gl.bindAttribLocation(dprog.p, 0, 'q'); const l = gl.getAttribLocation(dprog.p, 'q'); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null);
    for (const n in raws) upload(n); for (const n in bitmaps) if (n !== 'surfaces') lightMap(n); for (const k in decals) decals[k].t = null;
  }
  S.restore = setup;

  const flats = Array.from({ length: 10 }, (_, i) => i + 1), first = ['landing', 'leafL', 'leafR', 'car', 'load', 'gate', 'no1', 'no2', 'no3', 'no4', 'no5', 'roof', 'sheave', 'ground', 'thingsL', 'thingsR'], jobs = [];
  const maps = flats.flatMap(n => [`light${n}-empty`, `light${n}-full`]), names = [...first, ...flats.flatMap(n => [`flat${n}`, `shell${n}`])]; let done = 0; const total = names.length + maps.length + 1, tick = () => onProgress(++done / total);
  jobs.push(image('data/surfaces.webp').then(i => { bitmaps.surfaces = i; tick(); }), ...names.map(n => load(`data/${n}.bin.gz`).then(b => { raws[n] = b; tick(); })), ...maps.map(n => image(`data/${n}.webp`).then(i => { bitmaps[n] = i; tick(); })));
  await Promise.all(jobs); setup();

  // words written on mats and doors
  S.decal = (key, draw, w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); decals[key] = { ...decals[key], c, t: null }; };
  const decalTex = d => { if (!d.t) { d.t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, d.t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, d.c); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); } return d.t; };

  const srgb = h => [1, 3, 5].map(i => { const c = parseInt(h.slice(i, i + 2), 16) / 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; }), GREY = [srgb('#8a7f6c'), srgb('#7b8583')], mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
  S.draw = st => {
    const W = canvas.width, H = canvas.height; gl.viewport(0, 0, W, H); gl.enable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.clearColor(.70, .805, .875, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const vp = S.vp = viewProj(S.eye, S.at, S.fov, W / H), up = S.shift || 0; for (let i = 0; i < 4; i++) vp[i * 4 + 1] += up * vp[i * 4 + 3]; gl.useProgram(prog.p); S.tris = 0;
    gl.uniformMatrix4fv(U.uVP, false, vp); gl.uniform3fv(U.uEye, S.eye); gl.uniform1f(U.uExp, st.exposure ?? 1.46); gl.uniform1f(U.uDim, 0); gl.uniform1f(U.uShow, st.show || 0);
    gl.activeTexture(gl.TEXTURE1); gl.uniform1i(U.uL0, 1); gl.uniform1i(U.uL1, 2); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, tex); gl.uniform1i(U.uTex, 0);
    const reset = () => { gl.uniform1f(U.uT, 1); gl.uniform1f(U.uAll, 0); gl.uniform1f(U.uIn, 0); gl.uniform1f(U.uThing, -1); gl.uniform1f(U.uGate, 0); gl.uniform1f(U.uSpin, 0); gl.uniform1f(U.uMap, 0); gl.uniform1f(U.uPaper, 0); gl.uniform1f(U.uLit, 0); gl.uniform1f(U.uDir, 0); }; reset();
    const put = (name, x, z) => { const p = S.parts[name]; if (!p) return; gl.uniform3fv(U.uLo, p.lo); gl.uniform3fv(U.uSp, p.sp); gl.uniform3f(U.uOff, x, 0, z); gl.bindVertexArray(p.vao); gl.drawElements(gl.TRIANGLES, p.n, p.t, 0); S.tris += p.n / 3; };
    const half = Math.tan(S.fov / 2) * Math.abs(S.eye[1] - 0) * (1.02 + Math.abs(up)), mid = S.eye[2] + (S.at[2] - S.eye[2]) * (S.eye[1] / (S.eye[1] - S.at[1] || -1)), top = Math.max(mid + half, S.at[2] + half), low = Math.min(mid - half, S.at[2] - half) ;
    const seen = (a, b) => b > low - .3 && a < top + .3, near = Math.abs(S.eye[1]) < 3;
    const L = st.lift, carZ = (L.pos - 1) * FLOOR;
    for (let f = 1; f <= FLOORS; f++) {
      const z = (f - 1) * FLOOR; if (!near && !seen(z - .3 - 1.2, z + 2.6)) continue; if (near && Math.abs(f - st.floor) > .5) continue;
      const nl = 2 * f - 1, nr = 2 * f, col = n => { const h = st.homes[n]; return mix(GREY[n % 2 ? 0 : 1], srgb(h.door), smooth((h.t - .68) / .06)); };
      const here = L.pos === f && !L.moving ? 1 : 0, open = here ? L.open : 0;
      gl.uniform3fv(U['uDoor[0]'], [...col(nl), ...col(nr)]); gl.uniform1f(U.uDir, L.moving || L.ride ? L.dir * (Math.abs(L.pos - f) < 1.01 || f === st.floor ? 1 : 0) : 0); gl.uniform1f(U.uLit, Math.abs(L.pos - f) < .5 ? 1 : 0);
      put('landing', 0, z); put('no' + f, 0, z); put('leafL', -open * .385, z); put('leafR', open * .385, z); reset();
      for (const n of [nl, nr]) {
        const h = st.homes[n], sx = sideOf(n); gl.uniform1f(U.uT, h.t); gl.uniform1f(U.uIn, -sx);
        if (h.paper) gl.uniform1f(U.uPaper, PAPER_LAYER[h.paper]);
        gl.uniform1f(U.uMap, 1); gl.uniform1f(U.uMix, smooth((h.t - .2) / .72)); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, S.parts[`light${n}-empty`]); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, S.parts[`light${n}-full`]); gl.activeTexture(gl.TEXTURE0);
        put('shell' + n, 0, z); gl.uniform1f(U.uMap, 0); put('flat' + n, 0, z);
        if (h.thing && h.t > .6) { gl.uniform1f(U.uAll, 1); gl.uniform1f(U.uThing, h.thing); put(sx < 0 ? 'thingsL' : 'thingsR', 0, z); } reset();
      }
    }
    // the lift itself
    gl.uniform1f(U.uLit, 1); put('car', 0, carZ); gl.uniform1f(U.uAll, 1); gl.uniform1f(U.uThing, st.load ? 1 : 9); put('load', 0, carZ); gl.uniform1f(U.uAll, 0); gl.uniform1f(U.uThing, -1);
    gl.uniform1f(U.uGate, 1); gl.uniform1f(U.uSpread, (1 - L.open) * .079); put('gate', 0, carZ); reset();
    if (seen(FLOOR * 5 - .3, FLOOR * 5 + 2.4)) { put('roof', 0, FLOOR * 5 - .3); gl.uniform1f(U.uSpin, L.pos * FLOOR / .255 + 1e-4); put('sheave', 0, FLOOR * 5 - .3); reset(); }
    if (seen(-2.6, -.3)) put('ground', 0, -.3);
    // cables, words on mats, names on doors
    gl.useProgram(dprog.p); gl.uniformMatrix4fv(DU.uVP, false, vp); gl.bindVertexArray(quad); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.uniform1i(DU.uT, 0); gl.activeTexture(gl.TEXTURE0);
    const flat = (d, o, x, y, a = 1) => { gl.bindTexture(gl.TEXTURE_2D, decalTex(d)); gl.uniform3fv(DU.uO, o); gl.uniform3fv(DU.uX, x); gl.uniform3fv(DU.uY, y); gl.uniform1f(DU.uA, a); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
    if (decals.cable) for (const x of [-.06, 0, .06]) { const a = carZ + 2.25, b = FLOOR * 5 + .1; if (b > a) flat(decals.cable, [x, 2.2, (a + b) / 2], [.014, 0, 0], [0, 0, b - a]); }
    for (const n in st.homes) {
      const h = st.homes[n], f = floorOf(+n), z = (f - 1) * FLOOR, s = sideOf(+n); if (near ? f !== Math.round(st.floor) : !seen(z, z + 2.6)) continue;
      const r = wallPoint(s, 1, 0, 0), r0 = wallPoint(s, 0, 0, 0), along = sub(r, r0), right = along.map(v => v * -s * -1 * -1), o = wallPoint(s, 0, 1, 0), out = sub(o, r0), sc = (v, k) => v.map(c => c * k);
      const X = sc(along, s > 0 ? -1 : 1);
      if (decals['name' + n] && h.t > .74) flat(decals['name' + n], wallPoint(s, .84, .003, z + 1.125), sc(X, .3), [0, 0, .075], smooth((h.t - .74) / .1));
      if (decals['mat' + n] && h.t > .8) flat(decals['mat' + n], wallPoint(s, .84, .33, z + .024), sc(X, .52), sc(out, -.26), smooth((h.t - .8) / .1));
    }
    gl.disable(gl.BLEND); gl.bindVertexArray(null);
  };
  canvas.addEventListener('webglcontextlost', e => e.preventDefault()); canvas.addEventListener('webglcontextrestored', () => { setup(); S.onRestore && S.onRestore(); });
  return S;
}
