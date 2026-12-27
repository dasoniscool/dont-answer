// How everything looks: photographed surfaces, then age on top (torn paper, water, mould, dirt), and soft light that respects walls.
import * as T from 'three';
export const NL = 6, G = { tField: { value: null }, uF: { value: new T.Vector4() }, tNoise: { value: null }, tMould: { value: null }, uTime: { value: 0 }, uLP: { value: Array.from({ length: NL }, () => new T.Vector4()) }, uLC: { value: Array.from({ length: NL }, () => new T.Vector4()) }, uLN: { value: Array.from({ length: NL }, () => new T.Vector4()) }, uAmb: { value: new T.Color(.0024, .0026, .0032) }, uBack: { value: 0 } };
// when your own light stands beside your eyes, it leaves your own hands alone
const SPOTS = T.ShaderChunk.lights_fragment_begin.replace('getSpotLightInfo( spotLight, geometryPosition, directLight );', 'getSpotLightInfo( spotLight, geometryPosition, directLight );\n#if defined(SELF)||defined(MINE)\n if(dot(spotLight.position,spotLight.position)<.6) directLight.color*=1.-uBack;\n#endif\n').replace('directLight.color * spotColor.rgb : directLight.color;', 'directLight.color * spotColor.rgb : vec3(0.);'); // past the edge of the lens there is no light, not all of it
import { near } from '../fetch.js';
export const url = p => globalThis.__ASSETS?.[p] || 'public/' + p; const cache = {}; let aniso = 8; export const pending = [];
// what people wrote on the walls, before
function marks() { const c = document.createElement('canvas'); c.width = 2048; c.height = 1024; const x = c.getContext('2d'); let sd = 11; const rnd = () => (sd = Math.imul(sd, 48271) % 2147483647, Math.abs(sd) / 2147483647); x.lineCap = 'round'; const st = (pts, w) => { for (let i = 0; i < pts.length - 1; i++) { const [a, b] = [pts[i], pts[i + 1]], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, L / 2 | 0); for (let k = 0; k <= n; k++) { const t = k / n, r = w * (.75 + .35 * Math.sin((i + t) * 5 + a[0])) * (.8 + rnd() * .3); x.globalAlpha = .55 + rnd() * .45; x.beginPath(); x.arc(a[0] + (b[0] - a[0]) * t + (rnd() - .5) * 2, a[1] + (b[1] - a[1]) * t + (rnd() - .5) * 2, r, 0, 7); x.fill(); if (rnd() < .012) { const l = 14 + rnd() * 60; for (let q = 0; q < l; q += 2) { x.beginPath(); x.arc(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + q, 2.2 * (1 - q / l * .5), 0, 7); x.fill(); } } } } }; const words = { 2: "DON'T ANSWER", 3: 'it learned my voice', 6: 'QUIET', 7: 'he listens at walls', 8: 'NOT THIS WAY', 9: "that wasn't Sam", 12: 'knock back', 13: "don't run", 15: 'the phone lies' };
  x.fillStyle = '#fff'; for (let k = 0; k < 16; k++) { x.save(); x.translate(k % 4 * 512, (k >> 2) * 256); x.beginPath(); x.rect(3, 3, 506, 250); x.clip(); if (words[k]) { const w = words[k], up = w === w.toUpperCase(); x.globalAlpha = .95; let s = up ? 92 : 70; const F = z => `${up ? 700 : 400} ${z}px "Segoe Print","Ink Free","Comic Sans MS",cursive`; x.font = F(s); while (x.measureText(w).width > 470) x.font = F(s -= 3); let px = 256 - x.measureText(w).width / 2; for (const ch of w) { x.save(); x.translate(px, 150 + (rnd() - .5) * 14); x.rotate((rnd() - .5) * .14); for (let j = 0; j < 3; j++) { x.globalAlpha = .5; x.fillText(ch, (rnd() - .5) * 4, (rnd() - .5) * 4); } x.restore(); px += x.measureText(ch).width; } } else if (k < 2) { st([[60, 130], [240, 124], [430, 130]], k ? 9 : 13); st([[430, 130], [350, 70]], k ? 9 : 13); st([[432, 128], [346, 188]], k ? 9 : 13); } else if (k === 4) for (let i = 0; i < 4; i++) { const o = 40 + i * 115; for (let j = 0; j < 4; j++) st([[o + j * 20, 60 + rnd() * 12], [o + j * 20 + 4, 185 + rnd() * 12]], 4); if (i < 3) st([[o - 14, 170], [o + 78, 80]], 4); } else if (k === 5) { st([[256, 78], [250, 150], [256, 160]], 6); st([[256, 78], [262, 60], [256, 40], [246, 58], [256, 78]], 5); st([[252, 92], [205, 120], [185, 232]], 5); st([[256, 92], [305, 120], [330, 236]], 5); st([[254, 158], [236, 240]], 6); st([[256, 158], [276, 240]], 6); st([[90, 238], [94, 214], [90, 206], [94, 200], [98, 206], [94, 214], [100, 238]], 3); } else if (k === 10) { const p = []; for (let i = 0; i < 90; i++) { const a = i * .33; p.push([256 + Math.cos(a) * i * 1.2, 128 + Math.sin(a) * i * 1.2]); } st(p, 4); } else if (k === 11) for (const [ox, oy, r] of [[150, 140, -.3], [350, 120, .35]]) { x.save(); x.translate(ox, oy); x.rotate(r); for (let q = 0; q < 260; q++) { x.globalAlpha = .4 + rnd() * .5; const a = rnd() * 6.28, d = Math.sqrt(rnd()) * 34; x.beginPath(); x.arc(Math.cos(a) * d, Math.sin(a) * d * 1.05 + 20, 5, 0, 7); x.fill(); } for (const [a, l] of [[-.55, 62], [-.2, 80], [.05, 84], [.32, 74], [1.05, 46]]) st([[Math.sin(a) * 32, 20 - Math.cos(a) * 32], [Math.sin(a) * l, 20 - Math.cos(a) * l]], 9); x.restore(); } else if (k === 14) { const p = [], q = []; for (let i = 0; i <= 24; i++) { const a = i / 24 * Math.PI; p.push([110 + i * 12.2, 128 - Math.sin(a) * 72]); q.push([110 + i * 12.2, 128 + Math.sin(a) * 60]); } st(p, 6); st(q, 6); const c2 = []; for (let i = 0; i < 30; i++) c2.push([256 + Math.cos(i * .5) * 30 * (1 - i / 40), 126 + Math.sin(i * .5) * 30 * (1 - i / 40)]); st(c2, 7); } x.restore(); } const t = new T.CanvasTexture(c); t.anisotropy = aniso; t.wrapS = t.wrapT = T.RepeatWrapping; return t; }
export const tex = (n, srgb) => cache[n] ||= (() => { if (n === 'marks_c') return marks(); if (n === 'marks_n') n = 'plaster_n'; let ok; pending.push(new Promise(r => ok = r)); const t = new T.Texture(); near(url(`world/${n}.webp`)).then(async q => { t.image = await new T.ImageLoader().loadAsync(q.src); q.off(); t.needsUpdate = true; }).catch(() => console.error('missing ' + n)).then(ok); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = aniso; if (srgb) t.colorSpace = T.SRGBColorSpace; return t; })();
// metres covered by one repeat, average colour (for light bouncing off it)
export const SURF = { paper_arrows: [2.12, [.40, .31, .09]], paper_medallion: [2.12, [.47, .39, .21]], paper_damask: [2.12, [.12, .01, .01]], paper_sprig: [2.12, [.20, .23, .11]], plaster: [2, [.6, .58, .55]], decay: [2.2, [.27, .25, .21]], brick: [1.9, [.3, .36, .4]], concrete: [2.6, [.12, .12, .1]], slab: [2.4, [.3, .28, .24]], tile: [1.2, [.62, .7, .74]], carpet: [1.5, [.5, .43, .29]], felt: [1.4, [.03, .04, .06]], redcarpet: [1.3, [.36, .1, .1]], ceiling: [3.6, [.8, .8, .8]], rust: [1.3, [.25, .07, .02]], trim: [1.1, [.45, .37, .3]], darkwood: [1.2, [.01, .01, .006]], metal: [1.2, [.32, .25, .22]], stud: [1.4, [.21, .2, .19]], marks: [1, [0, 0, 0]] };
export const STYLE = {
  yellow: { wall: 'paper_arrows', under: 'decay', floor: 'carpet', floorTint: [.62, .50, .33], ceil: 'ceiling', ceilTint: [.62, .56, .42], tiles: true, wood: 'trim', board: 'plain', peel: .17, stain: .42, mould: .30, paper: true },
  parlour: { wall: 'paper_medallion', under: 'decay', floor: 'carpet', floorTint: [.34, .24, .17], ceil: 'plaster', ceilTint: [.55, .48, .38], wood: 'darkwood', board: 'wainscot', crown: true, peel: .20, stain: .5, mould: .34, paper: true },
  hotel: { wall: 'paper_damask', under: 'decay', floor: 'redcarpet', floorTint: [.42, .22, .22], ceil: 'plaster', ceilTint: [.50, .40, .33], wood: 'darkwood', board: 'tall', crown: true, peel: .10, stain: .38, mould: .22, paper: true },
  green: { wall: 'paper_sprig', under: 'decay', floor: 'felt', floorTint: [1.1, 1.1, .85], ceil: 'plaster', ceilTint: [.46, .47, .38], wood: 'trim', board: 'plain', peel: .26, stain: .55, mould: .52, paper: true },
  concrete: { wall: 'concrete', wallTint: [2.0, 1.96, 1.9], floor: 'slab', floorTint: [.78, .77, .73], ceil: 'concrete', ceilTint: [1.4, 1.38, 1.34], stain: .6, mould: .42, wet: .55, puddle: .40 },
  brick: { wall: 'brick', wallTint: [.80, .80, .71], floor: 'slab', floorTint: [.66, .66, .60], ceil: 'concrete', ceilTint: [1.3, 1.3, 1.22], stain: .75, mould: .55, wet: .6, puddle: .46 },
  tile: { wall: 'tile', wallTint: [.66, .70, .62], floor: 'tile', floorTint: [.36, .38, .33], ceil: 'plaster', ceilTint: [.45, .46, .4], stain: .6, mould: .62, wet: .35, puddle: .36, grout: true },
  inside: { wall: 'decay', wallTint: [.62, .56, .46], floor: 'slab', floorTint: [.33, .29, .23], ceil: 'stud', ceilTint: [.4, .36, .3], stain: .4, mould: .4 },
  lift: { wall: 'metal', wallTint: [.95, .92, .78], floor: 'felt', floorTint: [1.3, 1.1, .8], ceil: 'metal', ceilTint: [.8, .78, .66], stain: .5, mould: .16 },
  train: { wall: 'metal', wallTint: [.26, .40, .46], floor: 'slab', floorTint: [.40, .38, .33], ceil: 'plaster', ceilTint: [.45, .46, .4], stain: .34, mould: .2 },
  cabin: { wall: 'metal', wallTint: [.98, .90, .62], floor: 'felt', floorTint: [1.1, .9, .7], ceil: 'metal', ceilTint: [.9, .86, .7], stain: .42, mould: .18 },
  doordark: { wall: 'darkwood', wallTint: [2.6, 1.75, 1.15], floor: 'darkwood', floorTint: [2.6, 2.1, 1.6], ceil: 'darkwood', ceilTint: [2.2, 1.5, 1.0], stain: .1, mould: .1 },
  door: { wall: 'trim', wallTint: [.86, .80, .66], floor: 'darkwood', floorTint: [2.6, 2.1, 1.6], ceil: 'trim', ceilTint: [.8, .74, .62], stain: .1, mould: .1 },
};
export function noiseTexture() { // four tiling cloud patterns, spread evenly from 0 to 1 so a threshold means a percentage
  const N = 512, d = new Uint8Array(N * N * 4), lat = []; let sd = 7; const rnd = () => ((sd = Math.imul(sd ^ sd >>> 15, 0x2c1b3c6d) + 0x9e3779b9 | 0) >>> 8) / 16777216; [4, 7, 26, 64].forEach((f0, ch) => { const v = new Float32Array(N * N); let amp = 1; for (let o = 0, f = f0; o < 6 && f <= N / 2; o++, f *= 2, amp *= .55) { const g = new Float32Array(f * f).map(rnd); for (let y = 0; y < N; y++) { const fy = y * f / N, y0 = fy | 0; let ty = fy - y0; ty = ty * ty * (3 - 2 * ty); const a = y0 * f, b = (y0 + 1) % f * f; for (let x = 0; x < N; x++) { const fx = x * f / N, x0 = fx | 0, x1 = (x0 + 1) % f; let tx = fx - x0; tx = tx * tx * (3 - 2 * tx); v[y * N + x] += amp * ((g[a + x0] * (1 - tx) + g[a + x1] * tx) * (1 - ty) + (g[b + x0] * (1 - tx) + g[b + x1] * tx) * ty); } } }
    let lo = 1e9, hi = -1e9; for (const q of v) { lo = Math.min(lo, q); hi = Math.max(hi, q); } const H = new Uint32Array(4096), k = 4095 / (hi - lo); for (const q of v) H[(q - lo) * k | 0]++; let s = 0; for (let i = 0; i < 4096; i++) { s += H[i]; H[i] = s; } for (let i = 0; i < v.length; i++) d[i * 4 + ch] = H[(v[i] - lo) * k | 0] / v.length * 255; });
  const t = new T.DataTexture(d, N, N); t.wrapS = t.wrapT = T.RepeatWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t; }
const PARS = `
varying vec3 vW; varying vec3 vWN; uniform sampler2D tField,tNoise,tMould; uniform vec4 uF; uniform float uTime; uniform vec4 uLP[${NL}],uLC[${NL}],uLN[${NL}]; uniform vec3 uAmb; uniform float uBack;
#ifdef SELF
uniform vec3 uSelf;
#endif
float fld(vec2 p){ return texture2D(tField,(p-uF.xy)*uF.zw).r*2.; }
// soft shadow on the floor plan: how much of the light's width can be seen from here
float seen(vec2 a, vec2 b, float w){ vec2 d=b-a; float D=length(d); if(D<.3) return 1.; d/=D; float t=.07,r=1.; for(int i=0;i<18;i++){ float h=fld(a+d*t); if(h<.012){ return 0.; } r=min(r,(h+.015)/(w*t/D+.02)); t+=max(h*.9,.05); if(t>D-.22) break; } return smoothstep(0.,1.,clamp(r,0.,1.)); }
`;
const LIGHTS = `{ vec3 gN=normalize(vWN); for(int i=0;i<${NL};i++){ vec3 Lc=uLC[i].rgb; if(Lc.r+Lc.g+Lc.b<1e-5) continue; vec3 L=uLP[i].xyz-vW; float d2=dot(L,L),d=sqrt(d2); if(d>uLP[i].w) continue; L/=d; float em=uLN[i].w>.5?max(dot(-L,uLN[i].xyz),0.)+uLN[i].w-1.:1.; if(em<=0.||dot(L,gN)<-.12) continue; float q=d/uLP[i].w; q*=q; float at=em*(1.-q)*(1.-q)/(d2+uLC[i].a); at*=seen(vW.xz+gN.xz*.07,uLP[i].xz,.45); if(at<=1e-5) continue;
 vec3 sp0=reflectedLight.directSpecular; IncidentLight il; il.color=Lc*at*ao; il.direction=normalize((viewMatrix*vec4(L,0.)).xyz); il.visible=true; RE_Direct(il,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight); if(i<3) reflectedLight.directSpecular=sp0; }
 reflectedLight.indirectDiffuse+=uAmb*ao*diffuseColor.rgb; 
#ifdef SELF
 { vec3 e_=normalize(cameraPosition-vW); reflectedLight.indirectDiffuse+=uSelf*diffuseColor.rgb*(.30+.70*max(0.,gN.y*.6+.4)*(.35+.65*max(0.,dot(gN,e_)))); }
#endif
 reflectedLight.directDiffuse*=mix(1.,ao,.55);
 #if defined(GLOW)&&defined(K_SOLID)
 // small things worth finding answer the light that falls on them, a little warmer than they should. Never in the dark
 if(GLOW>.01){ vec3 e_=normalize(cameraPosition-vW); float got=dot(reflectedLight.directDiffuse/max(diffuseColor.rgb,vec3(.05)),vec3(.333)),fr=1.-max(dot(e_,normalize(vWN)),0.),sw=smoothstep(.93,1.,sin(dot(vW,vec3(5.,9.,4.))-uTime*1.7)); float dim=got/(got+.30)*smoothstep(.004,.05,got); reflectedLight.directDiffuse+=vec3(1.,.78,.42)*GLOW*(dim*(.10+.22*fr*fr)+min(got,5.)*(.05+.40*fr*fr+.55*sw))*(.8+.2*sin(uTime*2.3)); }
 #endif
 { vec3 sp_=reflectedLight.directSpecular; float m_=max(sp_.r,max(sp_.g,sp_.b)); reflectedLight.directSpecular=sp_*(.16*(1.-exp(-m_*1.2))/max(m_,1e-5)); } }`;
// one broken pixel becomes a black square once the glow has spread it, so none may leave here
export const SOUND_PIXEL = `gl_FragColor.rgb=min(max(gl_FragColor.rgb,vec3(0.)),vec3(48.));`; // (the larger of nothing and zero is zero; isnan() is thrown away by some compilers)
// give any ordinary material the room's soft light
export function lit(m, surf) { m.onBeforeCompile = s => { Object.assign(s.uniforms, G, m.userData.u || {});
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; varying vec3 vWN; ${surf ? 'attribute vec3 aT; attribute vec4 aI; varying vec3 vT; varying vec4 vI; varying vec2 vU;\n#ifdef VTINT\nattribute vec4 aC; varying vec3 vTn; varying float vGl;\n#endif\n' : ''}`).replace('#include <project_vertex>', `#include <project_vertex>\n vec4 wp4=vec4(transformed,1.);\n #ifdef USE_INSTANCING\n wp4=instanceMatrix*wp4;\n #endif\n vW=(modelMatrix*wp4).xyz; vWN=normalize(mat3(modelMatrix)*objectNormal); ${surf ? 'vT=normalMatrix*aT; vI=aI; vU=uv;\n#ifdef VTINT\n vTn=aC.rgb*aC.rgb*16.; vGl=1.-aC.a;\n#endif\n' : ''}`);
    let f = s.fragmentShader.replace('#include <common>', '#include <common>\n' + PARS + (surf ? SURFPARS : '')).replace('#include <lights_fragment_begin>', SPOTS).replace('#include <lights_fragment_end>', (surf ? '' : 'float ao=1.;') + '\n#include <lights_fragment_end>\n' + LIGHTS).replace('#include <opaque_fragment>', '#include <opaque_fragment>\n' + SOUND_PIXEL);
    if (surf) f = f.replace('#include <map_fragment>', LAYERS).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(ro,.16,1.);').replace('#include <normal_fragment_maps>', `{ vec3 t_=vT-normal*dot(vT,normal); if(dot(t_,t_)<1e-6) t_=cross(normal,abs(normal.y)<.9?vec3(0.,1.,0.):vec3(1.,0.,0.)); t_=normalize(t_); vec3 b_=normalize(cross(normal,t_)); if(uFlip>.5) b_=-b_; float l_=length(nx); if(l_>1.6) nx*=1.6/l_; normal=normalize(t_*nx.x+b_*nx.y+normal); }`);
    s.fragmentShader = f; }; m.customProgramCacheKey = () => (surf || 'plain') + JSON.stringify(m.defines || {}); return m; }
const SURFPARS = `varying vec3 vT; varying vec4 vI; varying vec2 vU; uniform sampler2D tC,tN,uC,uN; uniform vec3 uTint; uniform vec4 uK,uS; uniform float uPud,uFlip,uGrain;
#ifdef VTINT
varying vec3 vTn; varying float vGl;
#define TINT vTn
#define GLOW vGl
#else
#define TINT uTint
uniform float uGlow;
#define GLOW uGlow
#endif
#define NZ(p) texture2D(tNoise,p)
vec2 relief(float H){ vec2 dx=dFdx(vU),dy=dFdy(vU); float det=dx.x*dy.y-dx.y*dy.x; det=abs(det)<1e-12?1e-12:det; return -vec2(dFdx(H)*dy.y-dFdy(H)*dx.y,dFdy(H)*dx.x-dFdx(H)*dy.x)/det; }`;
// vI: height above floor, distance below ceiling, seed, spare.  uK: peel, stain, mould, wet
const LAYERS = `vec2 uv=vU; float h=vI.x,ce=vI.y; vec2 q=uv+vec2(vI.z*5.3,vI.z*3.1); vec3 gn=normalize(vWN); vec4 b0=texture2D(tC,uv*uS.x),n0=texture2D(tN,uv*uS.x); vec3 col=b0.rgb*TINT; vec2 nx=n0.xy*2.-1.; float ro=n0.z,ao=1.;
float big=NZ(q*.046).r,mid=NZ(q*.17).g,fin=NZ(q*.8).b,spk=NZ(q*2.1).a;
#ifdef K_WALL
 float corner=1.-smoothstep(0.,.30,fld(vW.xz+gn.xz*.30));
 nx+=(vec2(NZ(q*.09+.02).r,NZ(q*.09+vec2(.5,.3)).r)-.5)*.10; nx+=(vec2(NZ(q*.31).g,NZ(q*.31+.4).g)-.5)*.05;
 #ifdef K_PAPER
 float tear=mid*.55+big*.45+(fin-.5)*.13+(spk-.5)*.05+.10*smoothstep(1.1,0.,ce)+.08*smoothstep(.45,.05,h)+.05*corner; float th=1.-uK.x*1.05; float pe=smoothstep(th,th+.012,tear),rim=smoothstep(th-.035,th-.005,tear)*(1.-pe);
 float sm=abs(fract(uv.x/.53+.5)-.5)*.53; float lift=smoothstep(.022,0.,sm)*smoothstep(.55,.8,NZ(vec2(q.x*.02+floor(uv.x/.53+.5)*.37,uv.y*.13)).g); col*=1.-.35*lift; nx+=vec2(sign(fract(uv.x/.53+.5)-.5)*lift*.5,0.);
 vec3 un=texture2D(uC,uv*uS.y).rgb*vec3(.86,.78,.66); vec4 unn=texture2D(uN,uv*uS.y); col=mix(col,mix(col,vec3(.47,.40,.28),.75),rim); nx+=clamp(relief(-.0030*pe),-.9,.9); col=mix(col,un*(.75+.25*smoothstep(0.,.05,tear-th)),pe); nx=mix(nx,(unn.xy*2.-1.)*1.2+clamp(relief(-.0030*pe),-.9,.9),pe); ro=mix(ro,max(unn.z,.72),pe);
 #endif
 // water that came down from the ceiling and dried in lines
 float run=NZ(vec2(q.x*.23,uv.y*.018+vI.z)).g+(NZ(vec2(q.x*1.7,uv.y*.045)).b-.5)*.32; float reach=(run-(1.-uK.y))/max(uK.y,.01); float dn=ce/2.6+(fin-.5)*.12; float st=smoothstep(0.,.10,reach-dn); float edge=smoothstep(.0,.05,reach-dn)*(1.-smoothstep(.05,.16,reach-dn)); col*=mix(vec3(1.),vec3(.66,.52,.34),st*.75); col*=1.-.38*edge;
 float wet=uK.w*st; 
 float low=smoothstep(.9,0.,h); float mk=big*.42+NZ(q*.21+.37).r*.40+corner*.22+low*.16+st*.14+(fin-.5)*.16; float mm=texture2D(tMould,uv*.42).g; float mo=smoothstep(1.02-uK.z*.62,1.22-uK.z*.50,mk)*smoothstep(.62,.22,mm+.10*spk); col=mix(col,vec3(.018,.022,.013),mo*.88); ro=mix(ro,.95,mo);
 col*=mix(1.,.42+.4*fin,smoothstep(.30,.0,h)*.75); col*=.86+.22*big; col*=1.-.32*corner*(.6+.4*mid); ro=mix(ro,.22,clamp(wet*1.3,0.,.9)); col*=1.-.42*wet;
 #ifdef K_GROUT
 col*=1.-.55*smoothstep(.78,.60,b0.g)*(.5+.5*mid); ro=mix(ro,.12,.6*(1.-mo));
 #endif
 ao=(1.-.60*exp(-h*7.))*(1.-.50*exp(-ce*6.))*(1.-.55*corner);
#endif
#ifdef K_FLOOR
 float f=fld(vW.xz); ao=1.-.62*exp(-f*6.5); float edg=smoothstep(.45,.0,f+(fin-.5)*.22); float blot=NZ(vW.xz*.062).r*.6+NZ(vW.xz*.21).g*.4+(fin-.5)*.10; float so=smoothstep(.62,.66,blot),so2=smoothstep(.62,.64,blot)*(1.-smoothstep(.64,.70,blot)); col*=mix(vec3(1.),vec3(.52,.44,.36),so*.8); col*=1.-.3*so2; col*=1.-.55*edg; col*=.72+.5*NZ(vW.xz*.11+.3).g; col=mix(col,col*vec3(.55,.60,.42),smoothstep(.80,.95,NZ(vW.xz*.13+.6).r));
 if(uPud>0.){ float pu=smoothstep(1.02-uPud,1.10-uPud,NZ(vW.xz*.075+.2).r*.62+NZ(vW.xz*.24).g*.38+(b0.g-.45)*-.10+.10*edg); float dampf=smoothstep(.85-uPud,1.10-uPud,NZ(vW.xz*.075+.2).r*.62+NZ(vW.xz*.24).g*.38); col*=mix(1.,.55,dampf); ro=mix(ro,.42,dampf); col*=mix(1.,.45,pu); ro=mix(ro,.045,pu); nx*=1.-.97*pu; }
#endif
#ifdef K_CEIL
 float f=fld(vW.xz); ao=1.-.55*exp(-f*5.5); float bl=NZ(vW.xz*.055+.6).r*.66+NZ(vW.xz*.19+.1).g*.34+(fin-.5)*.09+(vI.w-.5)*.10; float t1=1.03-uK.y*.55; float a1=smoothstep(t1,t1+.02,bl),r1=a1*(1.-smoothstep(t1+.02,t1+.07,bl)),a2=smoothstep(t1+.10,t1+.115,bl),r2=a2*(1.-smoothstep(t1+.115,t1+.15,bl)); col*=mix(vec3(1.),vec3(.76,.62,.40),a1*.7); col*=mix(vec3(1.),vec3(.52,.36,.2),clamp(r1+r2,0.,1.)*.7); col*=mix(vec3(1.),vec3(.7,.55,.36),a2*.6); float mo=smoothstep(1.05-uK.z*.6,1.25-uK.z*.5,bl*.75+NZ(q*.3).g*.45)*smoothstep(.6,.25,texture2D(tMould,uv*.42).g); col=mix(col,vec3(.02,.022,.015),mo*.8); col*=.72+.38*big; col*=1.-.35*smoothstep(.35,0.,f); col*=.86+.28*vI.w;
#endif
#ifdef K_TRIM
 col*=.62+.5*NZ(q*vec2(.5,1.9)).g; col*=1.-.5*smoothstep(.09,0.,h+(fin-.5)*.05); float chip=smoothstep(.90,.93,NZ(q*1.3).b*.6+NZ(q*3.1).a*.4+uGrain); col=mix(col,vec3(.055,.038,.024),chip*.85); ro=mix(ro*.85,.9,chip); float cr=1.-smoothstep(0.,.25,fld(vW.xz+gn.xz*.25)); ao=(1.-.45*exp(-h*10.))*(1.-.35*cr);
#endif
#ifdef K_PATCH
 { vec2 a_=abs(vI.xy); float m=vI.z>.5?1.-pow(pow(a_.x,3.)+pow(a_.y,3.),.333)+(NZ(uv*.33).b-.5)*.75-.08:min((1.-a_.x)*vI.w,1.-a_.y); m+=(NZ(uv*.7).b-.5)*.16+(NZ(uv*2.3).a-.5)*.09; if(m<.085) discard; float r=smoothstep(.17,.10,m); col=mix(col*vec3(.86,.78,.66),vec3(.56,.49,.37),r*.8); nx+=relief(.003*smoothstep(.16,.10,m)); col*=.7+.4*big; col*=1.-.3*smoothstep(.40,.17,m)*(1.-r); ro=max(ro,.75); }
#endif
#ifdef K_MARK
 { float a=texture2D(tC,uv).r*smoothstep(.12,.42,NZ(vI.xy*.9).b*.6+NZ(vI.xy*3.1).a*.4+.18); if(a<.30) discard; col=uTint*(.6+.8*fin); nx*=.3; ro=.7; ao=1.; }
#endif
#ifdef K_FLAP
 if(!gl_FrontFacing){ col=vec3(.34,.27,.17)*(.55+.5*mid)*(.85+.3*spk); nx=vec2(0.); ro=.92; } col*=.72+.3*big; ao=.8;
#endif
#ifdef K_GOUGE
 { vec2 p=vI.xy; float a=0.,rm=0.; for(int i=0;i<4;i++){ float k=float(i); float x0=(k-1.5)*.42+.10*sin(p.y*2.1+k*1.7)+.05*p.y*p.y*(k-1.5)+(NZ(vec2(k*.23,p.y*.18)).b-.5)*.07; float w=(.115-.022*abs(k-1.3))*smoothstep(-1.,-.72+.1*k,p.y)*smoothstep(1.02,.35-.12*k,p.y)*(.65+.7*NZ(vec2(p.x*.1+k*.3,p.y*.9)).a); float d=abs(p.x-x0); a=max(a,smoothstep(w,w*.6,d)); rm=max(rm,smoothstep(w+.030,w,d+(NZ(uv*2.7).a-.5)*.05)*step(.004,w)); } if(max(a,rm)<.45) discard; col=mix(vec3(.11,.09,.07),vec3(.016,.013,.010),smoothstep(.2,.8,a))*(.7+.5*mid); nx=clamp(relief(-.004*a),-.6,.6); ro=.97; }
#endif
#ifdef K_SOLID
 col*=.7+.45*NZ(q*.4).g; ao=1.-.35*exp(-h*6.);
#endif
#if defined(K_CEIL)||defined(K_PAPER)
 ro=max(ro,.62);
#endif
diffuseColor.rgb=col;`;
const mats = {}; const V = a => new T.Vector3(...(a || [1, 1, 1]));
export const THREAD = typeof document === 'undefined';
export function surface(kind, surf, st = {}, o = {}) { const key = [kind, surf, o.name || '', JSON.stringify(o.tint || ''), o.glow || ''].join('|'); if (mats[key]) return mats[key]; if (THREAD) return mats[key] = kind === 'solid' ? { uuid: 'solid|' + surf, args: [kind, surf, {}, { name: 'v', v: 1 }], tint: o.tint || [1, 1, 1], glow: o.glow || 0, userData: { kind, surf } } : { uuid: key, args: [kind, surf, st, o], userData: { kind, surf } }; const d = { ['K_' + kind.toUpperCase()]: '' }; if (o.v) d.VTINT = ''; if (kind === 'wall' && st.paper) d.K_PAPER = ''; if (st.grout && kind === 'wall') d.K_GROUT = ''; const under = st.under || 'decay';
  const m = new T.MeshStandardMaterial({ side: kind === 'flap' ? T.DoubleSide : T.FrontSide, metalness: o.metal || 0 }); m.defines = { ...m.defines, ...d }; if (['patch', 'gouge', 'mark'].includes(kind)) { m.polygonOffset = true; m.polygonOffsetFactor = -1; m.polygonOffsetUnits = -2; }
  m.userData.u = { tC: { value: tex(surf + '_c', true) }, tN: { value: tex(surf + '_n') }, uC: { value: tex(under + '_c', true) }, uN: { value: tex(under + '_n') }, uTint: { value: V(o.tint) }, uK: { value: new T.Vector4(st.peel || 0, st.stain || .001, st.mould || 0, st.wet || 0) }, uS: { value: new T.Vector4(1 / (SURF[surf] || [1])[0], 1 / SURF[under][0], 0, 0) }, uPud: { value: st.puddle || 0 }, uFlip: { value: 0 }, uGlow: { value: o.glow || 0 }, uGrain: { value: surf === 'darkwood' ? -.05 : 0 } }; m.userData.kind = kind; m.userData.surf = surf; m.userData.args = [kind, surf, st, o]; return mats[key] = lit(m, 'surf'); }
export function setup(P, maxAniso) { aniso = Math.min(8, maxAniso); G.tNoise.value = noiseTexture(); G.tMould.value = tex('mould_c'); if (!P) return; const F = P.field(.08), t = new T.DataTexture(F.D, F.W, F.H, T.RedFormat, T.UnsignedByteType); t.unpackAlignment = 1; t.magFilter = t.minFilter = T.LinearFilter; t.needsUpdate = true; G.tField.value = t; G.uF.value.set(F.ox, F.oz, 1 / F.w, 1 / F.h); }
