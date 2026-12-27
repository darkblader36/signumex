// Estación 3D de Grupo Signumex. Unidades en metros.
import * as T from 'three';
import { RoomEnvironment } from '../vendor/RoomEnvironment.js';
import { RoundedBoxGeometry } from '../vendor/RoundedBoxGeometry.js';
import { TextGeometry } from '../vendor/TextGeometry.js';
import { FontLoader } from '../vendor/FontLoader.js';
import { SVGLoader } from '../vendor/SVGLoader.js';

// Marca Signumex: colores provisionales, cambiar aquí cuando llegue el logotipo oficial.
const BRAND = { main: '#00a7d8', dark: '#282828', accent: '#e6009a' };
// Imagen Pemex Nivel 2, según el manual MOF-C10-03 versión 2024-1
const PMX = { green: '#009d51', black: '#141414', red: '#e12627', glow: '#3dff7c' };

// Techumbre
const W = 23, D = 12.5, H = 5.3, FH = 0.95, TILT = Math.PI / 6;
const ISLANDS = [-7.4, 0, 7.4];

// Paradas del recorrido: posición de cámara, punto de mira, ángulo horizontal mínimo
export const STOPS = {
  general:   { p: [12, 3.4, 33.5],   t: [.6, 5.4, 0],      h: 62 },
  totem:     { p: [15.5, 3.4, 27],   t: [16.6, 6.2, 5],    h: 40, f: 38 },
  faldon:    { p: [-3.6, 3.2, 16.5], t: [-6.4, 5.2, 6.4],  h: 42 },
  dispensario: { p: [5.3, 1.9, 2.6], t: [.3, 1.35, .1],    h: 50 },
  senales:   { p: [13.6, 1.8, 7.9],  t: [9.7, 1.75, 2.8],  h: 44 },
  estructura:{ p: [-17, 9.4, 21],    t: [0, 3.9, -1.5],    h: 58 },
  autotanque:{ p: [-6.7, 2.5, 14.5], t: [-16.7, 2.1, -.4], h: 54 },
};

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const ease = x => x < .5 ? 4 * x ** 3 : 1 - ((-2 * x + 2) ** 3) / 2;
const rand = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(77);

export async function createStation(canvas, { reduced = false, onFrame = () => {} } = {}) {
  const small = matchMedia('(max-width:700px)').matches;
  const R = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  R.shadowMap.enabled = true;
  R.shadowMap.type = T.PCFShadowMap;
  R.toneMapping = T.NeutralToneMapping;
  const scene = new T.Scene();
  const cam = new T.PerspectiveCamera(36, 1, .1, 500);
  const pm = new T.PMREMGenerator(R);
  scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture;
  scene.fog = new T.Fog('#fff', 60, 230);

  // PACK existe solo en la versión de un archivo (tools/empacar.js)
  const pack = globalThis.PACK, name = p => p.split('/').pop();
  const asset = p => pack ? pack[name(p)] : new URL(p, import.meta.url).href;
  const json = async p => pack ? pack[name(p)] : (await fetch(asset(p))).json();
  const texture = async p => { const x = await new T.TextureLoader().loadAsync(asset(p)); x.colorSpace = T.SRGBColorSpace; x.anisotropy = 8; return x; };
  const [font, logo, totemTex, signTex, logiTex] = await Promise.all([
    json('./letras.json').then(j => new FontLoader().parse(j)),
    json('./pemex.json'), texture('../tex/totem.jpg'), texture('../tex/senales.png'), texture('../tex/logistics.png'),
    document.fonts.load('800 40px Outfit'), document.fonts.load('500 40px Outfit'),
  ]);

  /* ---------- utilidades ---------- */
  const std = (color, o = {}) => new T.MeshStandardMaterial({ color, roughness: .6, metalness: 0, ...o });
  const glow = []; // materiales que cambian de brillo entre día y noche
  const lit = (color, day, night, o = {}) => {
    const m = std(o.base || color, { emissive: color, ...o.m });
    glow.push([m, day, night]); return m;
  };
  const M = {
    green: std(PMX.green, { roughness: .36, metalness: .1 }), pblack: std(PMX.black, { roughness: .42, metalness: .15 }),
    main: std(BRAND.main, { roughness: .38, metalness: .15 }),
    dark: std(BRAND.dark, { roughness: .5 }),
    white: std('#f3f4f5', { roughness: .5 }),
    alu: std('#c4c9d0', { roughness: .32, metalness: .85 }),
    steel: std('#8d949d', { roughness: .45, metalness: .6 }),
    primer: std('#c2452a', { roughness: .7, metalness: .2 }),
    black: std('#17191e', { roughness: .55 }),
    rubber: std('#0d0e10', { roughness: .9 }),
    yellow: std('#f5bd1c', { roughness: .65 }),
    red: std('#d42a1c', { roughness: .4 }),
    concrete: std('#b5b3ad', { roughness: .92 }),
    asphalt: std('#4a4c50', { roughness: .95 }),
    glass: std('#14202e', { roughness: .08, metalness: .6 }),
    oldWhite: std('#cfc9b8', { roughness: .9 }),
    oldBand: std('#7d8f8b', { roughness: .95 }),
    oldMetal: std('#8f8b80', { roughness: .85, metalness: .2 }),
  };
  const led = lit(PMX.glow, .35, 2.4, { base: '#2fc968' });
  const lamp = lit('#fff4dd', .5, 3.4);
  const oldLamp = lit('#d9e0b8', .1, 1.1);
  M.green.emissive.set(PMX.green); glow.push([M.green, 0, .42]);
  const letterFace = lit('#ffffff', .25, 1.7);

  const mesh = (g, m, x = 0, y = 0, z = 0, parent = scene, shadow = true) => {
    const o = new T.Mesh(g, m); o.position.set(x, y, z);
    o.castShadow = o.receiveShadow = shadow; parent.add(o); return o;
  };
  const box = (w, h, d, m, x, y, z, parent, shadow) => mesh(new T.BoxGeometry(w, h, d), m, x, y, z, parent, shadow);
  const rbox = (w, h, d, r, m, x, y, z, parent) => mesh(new RoundedBoxGeometry(w, h, d, 4, r), m, x, y, z, parent);
  const cyl = (r, h, m, x, y, z, parent, r2 = r, seg = 24) => mesh(new T.CylinderGeometry(r2, r, h, seg), m, x, y, z, parent);
  const group = (x = 0, y = 0, z = 0, parent = scene) => { const g = new T.Group(); g.position.set(x, y, z); parent.add(g); return g; };

  // Elementos que aparecen o se van: imagen nueva, imagen anterior, recubrimientos
  const items = [];
  const reg = (o, when, skin = false, order = 0) => { items.push({ o, when, skin, order, s: 1 }); return o; };

  // Texturas dibujadas con texto
  const tex = (w, h, draw) => {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    const x = c.getContext('2d'); draw(x, w, h);
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace;
    t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy()); return t;
  };
  const write = (x, s, px, py, size, color, align = 'left', wt = 800, wide = true) => {
    x.font = `${wt} ${size}px Outfit, Arial, sans-serif`;
    if ('fontStretch' in x) x.fontStretch = wide ? 'expanded' : 'normal';
    x.fillStyle = color; x.textAlign = align; x.textBaseline = 'middle'; x.fillText(s, px, py);
  };
  const screen = (t, day, night) => {
    const m = new T.MeshStandardMaterial({ color: '#fff', map: t, emissive: '#fff', emissiveMap: t, roughness: .45 });
    glow.push([m, day, night]); return m;
  };
  const letters = (s, size, depth, face, side, parent, x, y, z) => {
    const g = new TextGeometry(s, { font, size, depth, curveSegments: 6, bevelEnabled: true, bevelThickness: .008, bevelSize: .006, bevelSegments: 2 });
    g.computeBoundingBox(); const o = mesh(g, [face, side], x, y, z, parent); o.userData.w = g.boundingBox.max.x; return o;
  };

  // Logotipo Pemex en vector: palabra (contorno para extruir) y gota águila
  const WX = 367.98, WY = 234.78, WW = 142.2, WH = 25.14; // caja de la palabra sin el signo ®
  const wordP = new Path2D(logo.word), whiteP = new Path2D(logo.white), redP = new Path2D(logo.red);
  const drawWord = (x, px, py, w, color = '#fff') => { x.save(); x.translate(px, py); x.scale(w / WW, w / WW); x.translate(-WX, -WY); x.fillStyle = color; x.fill(wordP); x.restore(); };
  const drawEagle = (x, px, py, h) => { x.save(); x.translate(px, py); x.scale(h / 99.8, h / 99.8); x.translate(-157.06, -192.87); x.fillStyle = '#fff'; x.fill(whiteP); x.fillStyle = PMX.red; x.fill(redP); x.restore(); };
  const wordShapes = new SVGLoader().parse(`<svg><path d="${logo.word}"/></svg>`).paths[0].toShapes();
  const wordGeo = w => { const g = new T.ExtrudeGeometry(wordShapes, { depth: 4, bevelEnabled: false, curveSegments: 6 }), s = w / WW; g.translate(-WX, -WY - WH, 0); g.scale(s, -s, s); 
    const i = g.index; if (i) { for (let k = 0; k < i.count; k += 3) { const a = i.getX(k); i.setX(k, i.getX(k + 2)); i.setX(k + 2, a); } } else { for (const n of ['position', 'uv']) { const a = g.attributes[n]; for (let k = 0; k < a.count; k += 3) for (let c = 0; c < a.itemSize; c++) { const q = a.getComponent(k, c); a.setComponent(k, c, a.getComponent(k + 2, c)); a.setComponent(k + 2, c, q); } } }
    g.computeVertexNormals(); return g; };
  const eagleT = tex(1024, 640, (x, w, h) => drawEagle(x, 0, -h * .4, 926));

  /* ---------- cielo, cerros y suelo ---------- */
  const skyU = { a: { value: new T.Color() }, b: { value: new T.Color() }, c: { value: new T.Color() } };
  const sky = mesh(new T.SphereGeometry(300, 32, 20), new T.ShaderMaterial({
    side: T.BackSide, depthWrite: false, fog: false, uniforms: skyU,
    vertexShader: 'varying vec3 v;void main(){v=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 v;uniform vec3 a,b,c;void main(){float h=clamp(v.y,0.,1.);
      vec3 k=mix(c,b,smoothstep(0.,.16,h));k=mix(k,a,smoothstep(.1,.55,h));gl_FragColor=vec4(k,1.);
      #include <colorspace_fragment>
      }`,
  }), 0, 0, 0, scene, false);
  sky.renderOrder = -1;

  const hills = [[150, 15, 3.1, '#bcd3e6', '#4a3a78'], [118, 9.5, 5.3, '#9dbbd2', '#33296a'], [92, 5, 8.7, '#86a79f', '#1f1c4e']].map(([r, h, seed, day, night]) => {
    const n = 220, pos = [], idx = [];
    for (let i = 0; i <= n; i++) {
      const a = i / n * Math.PI * 2;
      const y = h * (.55 + .28 * Math.sin(a * 5 + seed) + .2 * Math.sin(a * 11 + seed * 2) + .09 * Math.sin(a * 27 + seed * 3));
      pos.push(Math.cos(a) * r, -2, Math.sin(a) * r, Math.cos(a) * r, y, Math.sin(a) * r);
      if (i < n) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
    }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
    const m = new T.MeshBasicMaterial({ side: T.DoubleSide, fog: false }); mesh(g, m, 0, 0, 0, scene, false);
    return { m, day: new T.Color(day), night: new T.Color(night) };
  });

  const speckle = (base, amp, joints) => tex(512, 512, (x, w, h) => {
    x.fillStyle = base; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 9000; i++) { x.fillStyle = `rgba(${rand() > .5 ? '255,255,255' : '0,0,0'},${rand() * amp})`; x.fillRect(rand() * w, rand() * h, 2, 2); }
    if (joints) { x.strokeStyle = 'rgba(40,40,45,.45)'; x.lineWidth = 3; x.strokeRect(0, 0, w, h); }
  });
  const tile = (t, a, b) => { t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(a, b); return t; };
  const flat = (w, d, m, x, y, z) => { const o = mesh(new T.PlaneGeometry(w, d), m, x, y, z); o.rotation.x = -Math.PI / 2; o.castShadow = false; return o; };

  flat(400, 400, std('#7f8268', { roughness: 1 }), 0, -.05, 0);
  flat(64, 34, new T.MeshStandardMaterial({ map: tile(speckle('#8b8c8e', .08, true), 16, 8.5), roughness: .78 }), -2, 0, 1);
  flat(300, 11, new T.MeshStandardMaterial({ map: tile(speckle('#4b4d52', .1), 60, 2), roughness: .9 }), 0, -.02, 25.5);
  for (let i = -14; i <= 14; i++) flat(2.6, .16, M.white, i * 6, .0, 25.5);
  box(300, .16, 1.6, M.concrete, 0, .04, 19.1, scene).castShadow = false;
  // flechas de circulación
  const arrow = new T.Shape([[-.14, -1], [.14, -1], [.14, .3], [.42, .3], [0, 1.1], [-.42, .3], [-.14, .3]].map(p => new T.Vector2(...p)));
  for (const x of [-11, -3.7, 3.7, 11]) { const a = mesh(new T.ShapeGeometry(arrow), M.yellow, x, .012, 9.4); a.rotation.x = -Math.PI / 2; a.castShadow = false; }

  /* ---------- estructura (Construcción) ---------- */
  const bars = []; // [inicio, fin, grosor]
  const zs = [-D / 2 + .5, -2.7, 2.7, D / 2 - .5];
  for (const y of [H + .14, H + .72]) {
    for (const z of zs) bars.push([[-W / 2 + .4, y, z], [W / 2 - .4, y, z], .11]);
    for (let i = 0; i <= 9; i++) { const x = -W / 2 + .4 + i * (W - .8) / 9; bars.push([[x, y, zs[0]], [x, y, zs[3]], .08]); }
  }
  for (const z of zs) for (let i = 0; i < 18; i++) {
    const s = (W - .8) / 18, x = -W / 2 + .4 + i * s, up = i % 2;
    bars.push([[x, H + (up ? .72 : .14), z], [x + s, H + (up ? .14 : .72), z], .055]);
  }
  for (let i = 0; i <= 9; i++) for (let k = 0; k < 8; k++) {
    const s = (zs[3] - zs[0]) / 8, x = -W / 2 + .4 + i * (W - .8) / 9, z = zs[0] + k * s, up = k % 2;
    bars.push([[x, H + (up ? .72 : .14), z], [x, H + (up ? .14 : .72), z + s], .045]);
  }
  const truss = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), M.primer, bars.length);
  const d = new T.Object3D();
  bars.forEach(([a, b, t], i) => {
    const A = new T.Vector3(...a), B = new T.Vector3(...b);
    d.position.copy(A).add(B).multiplyScalar(.5); d.lookAt(B); d.scale.set(t, t, A.distanceTo(B)); d.updateMatrix(); truss.setMatrixAt(i, d.matrix);
  });
  truss.castShadow = true; scene.add(truss);

  const COL = [];
  for (const x of ISLANDS) for (const z of [-2.7, 2.7]) COL.push([x, z]);
  COL.forEach(([x, z]) => {
    box(.3, H + .1, .06, M.primer, x, H / 2, z - .12); box(.3, H + .1, .06, M.primer, x, H / 2, z + .12); box(.05, H, .24, M.primer, x, H / 2, z);
    box(.7, .05, .7, M.steel, x, .2, z);
  });

  /* ---------- recubrimientos ---------- */
  const ceiling = reg(group(0, H, 0), null, true, 2);
  box(W, .06, D, std('#eceef0', { roughness: .55 }), 0, .02, 0, ceiling);
  for (let i = 0; i < 26; i++) box(.02, .012, D, M.steel, -W / 2 + .45 + i * .88, -.015, 0, ceiling, false);
  const roof = reg(group(0, H + .82, 0), null, true, 3);
  box(W + .7, .06, D + .7, M.white, 0, 0, 0, roof);
  const newLamps = reg(group(0, H - .03, 0), 'new', true, 3), oldLamps = reg(group(0, H - .06, 0), 'old', true, 0);
  for (const x of [-9.4, -5.6, -1.9, 1.9, 5.6, 9.4]) for (const z of [-4, 0, 4]) {
    box(.75, .04, .75, lamp, x, 0, z, newLamps, false);
    if (z) box(1.5, .1, .2, oldLamp, x, 0, z, oldLamps, false);
  }

  // Faldón Nivel 2: cara inclinada 120°, 95 cm de alto, panel verde sobre fondo negro y esquina curva
  const K = FH * Math.sin(TILT);
  const poly = (x0, x1, e0, e1) => {
    const s = new T.Shape();
    if (e0) { s.moveTo(x0 + .95, 0); } else s.moveTo(x0, 0);
    if (e1) { s.lineTo(x1 - .95, 0); s.quadraticCurveTo(x1 - .55, .02, x1 - .32, .38); s.lineTo(x1 + K - .36, FH); } else { s.lineTo(x1, 0); s.lineTo(x1, FH); }
    if (e0) { s.lineTo(x0 - K + .36, FH); s.lineTo(x0 + .32, .38); s.quadraticCurveTo(x0 + .55, .02, x0 + .95, 0); } else s.lineTo(x0, FH);
    return s;
  };
  const ext = (s, dep) => new T.ExtrudeGeometry(s, { depth: dep, bevelEnabled: false, curveSegments: 10 });
  const sides = [[W, 0, D / 2, 0], [D, W / 2, 0, Math.PI / 2], [W, 0, -D / 2, Math.PI], [D, -W / 2, 0, -Math.PI / 2]];
  const eagleM = new T.MeshStandardMaterial({ map: eagleT, emissiveMap: eagleT, emissive: '#fff', alphaTest: .5, roughness: .4 }); glow.push([eagleM, .15, 1.1]);
  const wordG = wordGeo(2.65), eagleG = new T.PlaneGeometry(1.54, .95);
  sides.forEach(([L, x, z, ry], si) => {
    const hold = group(x, H - .02, z); hold.rotation.y = ry;
    const fold = reg(group(0, 0, 0, hold), 'new', true, 4 + si);
    const g = group(0, 0, 0, fold); g.rotation.x = TILT;
    const bk = new T.Shape([[-L / 2, 0], [L / 2, 0], [L / 2 + K, FH], [-L / 2 - K, FH]].map(q => new T.Vector2(...q)));
    mesh(ext(bk, .04), M.pblack, 0, 0, -.06, g);
    box(L + .02, .22, .1, M.pblack, 0, -.09, -.06, fold);
    const n = Math.round(L / 3.3), p = L / n;
    for (let i = 0; i < n; i++) mesh(ext(poly(-L / 2 + i * p + .01, -L / 2 + (i + 1) * p - .01, i === 0, i === n - 1), .04), M.green, 0, 0, 0, g);
    box(L - 1.9, .035, .03, led, 0, -.03, .02, g, false);
    mesh(eagleG, eagleM, -L / 2 + 1 + .77, FH / 2, .046, g, false);
    mesh(wordG, letterFace, -L / 2 + p + .3, .24, .04, g, false);
  });

  // Imagen anterior: faldón vertical desgastado
  const oldF = reg(group(0, H - .05, 0), 'old', true, 0);
  sides.forEach(([L, x, z, ry]) => {
    const g = group(x, 0, z, oldF); g.rotation.y = ry;
    box(L + .1, .95, .08, M.oldWhite, 0, .47, 0, g); box(L + .12, .2, .09, M.oldBand, 0, .2, 0, g);
    const t = tex(512, 96, (c, w, h) => { c.fillStyle = '#cfc9b8'; c.fillRect(0, 0, w, h); write(c, 'GASOLINERA', w / 2, h / 2 + 4, 60, '#8b8f88', 'center', 700, false); });
    mesh(new T.PlaneGeometry(3, .5), new T.MeshStandardMaterial({ map: t, roughness: .95 }), 0, .64, .05, g, false);
  });

  COL.forEach(([x, z], i) => {
    const a = reg(group(x, .2, z), 'new', true, 1 + i * .3);
    rbox(.56, H - .2, .56, .05, M.alu, 0, (H - .2) / 2, 0, a);
    
    const b = reg(group(x, .2, z), 'old', true, 0);
    cyl(.24, H - .2, M.oldWhite, 0, (H - .2) / 2, 0, b); cyl(.25, .8, M.oldBand, 0, .5, 0, b);
  });

  /* ---------- islas y dispensarios ---------- */
  const hose = (side, z, col, parent) => {
    const c = new T.CatmullRomCurve3([[.36, 1.32, z], [.5, .9, z + .04], [.46, .42, z + .1], [.42, .62, z + .16], [.37, 1.95, z + .17]].map(([x, y, k]) => new T.Vector3(x * side, y, k)));
    mesh(new T.TubeGeometry(c, 26, .017, 6), M.rubber, 0, 0, 0, parent);
    const n = rbox(.09, .24, .07, .02, col, .36 * side, 1.34, z, parent); n.rotation.z = -.35 * side;
  };
  const face = tex(512, 640, (x, w, h) => {
    x.fillStyle = '#1a1b1e'; x.fillRect(0, 0, w, h);
    x.fillStyle = '#26282c'; x.beginPath(); x.roundRect(90, 14, 332, 612, [120, 120, 18, 18]); x.fill();
    x.fillStyle = '#c9dbe3'; x.fillRect(156, 74, 200, 62); x.fillRect(142, 160, 228, 104);
    write(x, '000.00', 356, 188, 42, '#17232b', 'right', 700, false); write(x, '00.000', 356, 236, 42, '#17232b', 'right', 700, false);
    x.fillStyle = '#0d0e10'; x.beginPath(); x.roundRect(176, 290, 160, 126, 8); x.fill();
    for (let i = 0; i < 12; i++) { x.fillStyle = '#8b919b'; x.fillRect(194 + (i % 4) * 33, 306 + Math.floor(i / 4) * 34, 24, 24); }
    [['Magna', '87', PMX.green, 106], ['Premium', '91', PMX.red, 260]].forEach(([s, n, c, px]) => {
      x.fillStyle = c; x.fillRect(px, 446, 146, 150); drawWord(x, px + 12, 484, 50); write(x, s, px + 10, 520, 33, '#fff', 'left', 700, false); write(x, n, px + 134, 572, 36, '#fff', 'right', 800, false);
    });
  });
  const faceM = screen(face, .15, .75);
  const lowerT = tex(800, 380, (x, w, h) => { x.fillStyle = PMX.black; x.fillRect(0, 0, w, h); drawEagle(x, 20, -90, h * 1.75); });
  const lowerM = screen(lowerT, .12, .6);
  const topTex = n => tex(1024, 280, (x, w, h) => {
    x.fillStyle = PMX.black; x.fillRect(0, 0, w, h); x.fillStyle = PMX.green;
    x.beginPath(); x.moveTo(w, 0); x.lineTo(850, 0); x.lineTo(780, 150); x.quadraticCurveTo(730, h, 620, h); x.lineTo(w, h); x.fill();
    drawWord(x, 110, 92, 560); write(x, n, 910, 100, 120, '#101010', 'center', 700, false);
  });
  const exW = wordGeo(.48);
  let num = 1;
  for (const ix of ISLANDS) {
    const isl = group(ix, 0, 0);
    rbox(1.5, .2, 7.6, .09, M.concrete, 0, .1, 0, isl);
    const oldCurb = reg(group(0, 0, 0, isl), 'old', false, 0), curb = reg(group(0, 0, 0, isl), 'new', false, 1);
    rbox(1.54, .15, 7.64, .07, M.yellow, 0, .085, 0, curb); rbox(1.54, .15, 7.64, .07, M.oldMetal, 0, .085, 0, oldCurb);
    for (const z of [-4.15, 4.15]) for (const x of [-.45, .45]) {
      cyl(.075, 1, M.black, x, .5, z, isl); cyl(.078, .1, M.yellow, x, .62, z, isl); cyl(.078, .1, M.yellow, x, .85, z, isl);
    }
    for (const z of [-1.15, 1.35]) {
      const nd = reg(group(0, .2, z, isl), 'new', false, 2 + rand() * 2);
      rbox(.66, 1.55, .98, .04, M.black, 0, .78, 0, nd);
      for (const k of [-.56, .56]) rbox(.6, 2.15, .13, .03, M.alu, 0, 1.08, k, nd);
      rbox(.84, .44, 1.46, .05, M.pblack, 0, 2.33, 0, nd);
      box(.86, .035, 1.48, led, 0, 2.1, 0, nd, false);
      const tm = [screen(topTex(num++), .12, 1.05), screen(topTex(num++), .12, 1.05)];
      [1, -1].forEach((s, i) => {
        const a = mesh(new T.PlaneGeometry(1.4, .383), tm[i], .425 * s, 2.33, 0, nd, false); a.rotation.y = s * Math.PI / 2;
        const f = mesh(new T.PlaneGeometry(.8, 1), faceM, .336 * s, 1.0, 0, nd, false); f.rotation.y = s * Math.PI / 2;
        const p = mesh(new T.PlaneGeometry(.92, .437), lowerM, .336 * s, .265, 0, nd, false); p.rotation.y = s * Math.PI / 2;
        hose(s, -.44, s > 0 ? M.red : M.green, nd); hose(s, .28, s > 0 ? M.green : M.red, nd);
      });
      const od = reg(group(0, .2, z, isl), 'old', false, 0);
      rbox(.7, 1.9, 1, .02, M.oldWhite, 0, .95, 0, od); box(.72, .35, 1.02, M.oldBand, 0, 1.72, 0, od);
      for (const s of [1, -1]) { box(.02, .5, .7, M.black, .355 * s, 1.2, 0, od); hose(s, .1, M.black, od); }
    }
    // exhibidor y bote
    const ex = reg(group(0, .2, 3.45, isl), 'new', false, 5);
    rbox(.62, 1.6, .5, .03, M.pblack, 0, .8, 0, ex);
    for (const y of [.35, .7, 1.05]) for (let i = 0; i < 4; i++) rbox(.09, .2, .06, .015, i % 2 ? M.main : M.red, -.2 + i * .135, y + .1, .27, ex);
    mesh(exW, letterFace, -.24, 1.38, .25, ex, false); box(.02, 1.5, .05, led, .315, .8, .16, ex, false);
  }

  /* ---------- señalamientos ---------- */
  const signs = [0, 1, 2, 3, 6].map(i => {
    const t = tex(256, 256, x => { x.beginPath(); x.roundRect(3, 3, 250, 250, 24); x.clip(); x.drawImage(signTex.image, i * 256, 0, 256, 256, 0, 0, 256, 256); });
    return new T.MeshStandardMaterial({ map: t, transparent: true, roughness: .5, emissive: '#fff', emissiveMap: t, emissiveIntensity: .12 });
  });
  COL.forEach(([x, z]) => {
    if (z < 0) return;
    const g = reg(group(x, 0, z), 'new', false, 6);
    signs.slice(0, 4).forEach((m, i) => [[0, .291, 0], [.291, 0, Math.PI / 2]].forEach(([sx, sz, ry]) => { const p = mesh(new T.PlaneGeometry(.44, .44), m, sx, 1.45 + i * .5, sz, g, false); p.rotation.y = ry; }));
  });
  // directorio de servicios junto a la isla derecha
  const dir = reg(group(11.6, 0, 3.4), 'new', false, 7); dir.rotation.y = .75;
  const dirT = tex(512, 1000, (x, w, h) => {
    x.fillStyle = PMX.black; x.fillRect(0, 0, w, h); drawWord(x, 96, 40, 320);
    [['Comedor', 8], ['Baños', 6], ['Aire', 5], ['Agua', 4], ['Cafetería', 7]].forEach(([s, n], i) => {
      const y = 150 + i * 112; x.fillStyle = '#232427'; x.fillRect(24, y, w - 48, 100); x.drawImage(signTex.image, n * 256 + 6, 6, 244, 244, 392, y + 4, 92, 92);
      write(x, s, 132, y + 54, 44, '#fff', 'left', 600, false); x.strokeStyle = '#33d06f'; x.lineWidth = 8; x.lineCap = x.lineJoin = 'round';
      x.beginPath(); x.moveTo(48, y + 50); x.lineTo(98, y + 50); x.moveTo(78, y + 28); x.lineTo(100, y + 50); x.lineTo(78, y + 72); x.stroke();
    });
    x.fillStyle = '#b9bec4'; x.beginPath(); x.moveTo(0, 770); x.quadraticCurveTo(6, 850, 110, 872); x.lineTo(w, 960); x.lineTo(w, h); x.lineTo(0, h); x.fill();
  });
  rbox(1.3, 2.5, .16, .05, M.pblack, 0, 1.4, 0, dir); box(1.36, .16, .3, M.alu, 0, .08, 0, dir); box(.03, 2.3, .1, led, .665, 1.42, 0, dir, false);
  mesh(new T.PlaneGeometry(1.24, 2.42), screen(dirT, .2, 1), 0, 1.4, .085, dir, false);

  /* ---------- tótem ---------- */
  const totem = reg(group(16.6, 0, 5), 'new', false, 8); totem.rotation.y = .12;
  const TW = 3.64, TH = TW * 3356 / 1024, TB = .45;
  const ts = new T.Shape(), tp = (u, k) => [(u - .5) * TW, (1 - k) * TH];
  ts.moveTo(...tp(0, .003)); ts.lineTo(...tp(.79, .065)); ts.quadraticCurveTo(...tp(1, .085), ...tp(1, .135)); ts.lineTo(...tp(1, 1)); ts.lineTo(...tp(.2, .937)); ts.quadraticCurveTo(...tp(0, .92), ...tp(0, .868)); ts.closePath();
  mesh(new T.ExtrudeGeometry(ts, { depth: .56, bevelEnabled: true, bevelSize: .03, bevelThickness: .03, bevelSegments: 2, curveSegments: 14 }), M.pblack, 0, TB, -.28, totem);
  box(TW - .1, 1.5, .44, M.alu, 0, .75, 0, totem); box(TW, .16, .6, M.pblack, 0, .08, 0, totem); box(TW + .7, .1, 1.4, M.concrete, 0, .03, 0, totem);
  const faceShape = new T.ShapeGeometry(ts, 14), uv = faceShape.attributes.uv, ps = faceShape.attributes.position;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, ps.getX(i) / TW + .5, ps.getY(i) / TH);
  const ttm = screen(totemTex, .1, .8);
  mesh(faceShape, ttm, 0, TB, .316, totem, false); const back = mesh(faceShape, ttm, 0, TB, -.316, totem, false); back.rotation.y = Math.PI;
  box(.03, TH * .84, .14, led, -TW / 2 - .035, TB + TH * .56, 0, totem, false); box(.03, TH * .84, .14, led, TW / 2 + .035, TB + TH * .44, 0, totem, false);

  const oldT = reg(group(16.6, 0, 5), 'old', false, 0); oldT.rotation.y = .12;
  cyl(.2, 7.4, M.oldMetal, 0, 3.7, 0, oldT); box(3, 2, .3, M.oldWhite, 0, 8.2, 0, oldT); box(2.2, 1.6, .22, M.oldBand, 0, 6.2, 0, oldT);
  const ot = tex(512, 340, (x, w, h) => { x.fillStyle = '#cfc9b8'; x.fillRect(0, 0, w, h); x.fillStyle = '#7d8f8b'; x.fillRect(0, 250, w, 90); write(x, 'GASOLINA', w / 2, 130, 84, '#8b8f88', 'center', 700, false); });
  mesh(new T.PlaneGeometry(2.96, 1.96), new T.MeshStandardMaterial({ map: ot, roughness: .95 }), 0, 8.2, .156, oldT, false);

  /* ---------- edificio (Construcción) ---------- */
  const shop = group(1, 0, -13);
  box(21, 4.3, 7, std('#e9e7e1', { roughness: .85 }), 0, 2.15, -.4, shop);
  box(21.6, .5, 7.8, M.pblack, 0, 4.45, -.2, shop); box(21.6, .05, .05, led, 0, 4.2, 3.72, shop, false);
  const inside = tex(1024, 300, (x, w, h) => {
    const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#fff7e4'); g.addColorStop(1, '#d9c39a'); x.fillStyle = g; x.fillRect(0, 0, w, h);
    for (let s = 0; s < 6; s++) for (let r = 0; r < 4; r++) for (let i = 0; i < 9; i++) { x.fillStyle = ['#c8452c', '#2b57c9', '#e2b13c', '#3c8b62', '#f3efe4', '#6a4b86'][Math.floor(rand() * 6)]; x.fillRect(24 + s * 170 + i * 15, 104 + r * 48, 12, 30); }
    x.fillStyle = 'rgba(70,60,50,.7)'; for (let s = 0; s < 6; s++) for (let r = 0; r < 4; r++) x.fillRect(18 + s * 170, 135 + r * 48, 146, 5);
  });
  mesh(new T.PlaneGeometry(13, 3), screen(inside, .12, 1.25), -2.6, 1.7, 3.12, shop, false);
  for (let i = 0; i <= 8; i++) box(.09, 3.1, .12, M.black, -9.1 + i * 1.625, 1.65, 3.16, shop); box(13.1, .1, .12, M.black, -2.6, 3.2, 3.16, shop); box(13.1, .1, .12, M.black, -2.6, 2.4, 3.16, shop);
  const canopy = box(14, .16, 2, M.white, -2.6, 3.55, 4, shop);
  letters('TIENDA', .62, .12, letterFace, M.white, shop, -8.8, 3.72, 4.75);
  for (const x of [6, 8.6]) { box(1.1, 2.3, .06, M.steel, x, 1.2, 3.14, shop); mesh(new T.PlaneGeometry(.46, .46), signs[4], x, 1.75, 3.18, shop, false); }

  /* ---------- autotanque (Logistics) ---------- */
  const truck = group(-17.6, 0, 1.5); truck.rotation.y = .1;
  const tank = group(0, 2.45, -1.6, truck); tank.rotation.x = Math.PI / 2; tank.scale.set(1.18, 1, 1);
  const tankW = std('#f7f8f9', { roughness: .3, metalness: .05 }), cabW = std('#f4f5f6', { roughness: .28 }), cabR = std('#d5152f', { roughness: .35 });
  const chrome = std('#dde1e6', { roughness: .2, metalness: .92 });
  mesh(new T.CylinderGeometry(1.1, 1.1, 9.4, 48), tankW, 0, 0, 0, tank);
  for (const s of [1, -1]) { const e = mesh(new T.SphereGeometry(1.1, 40, 16, 0, Math.PI * 2, 0, Math.PI / 2), chrome, 0, 4.7 * s, 0, tank); e.scale.y = .3 * s; }
  for (const y of [-4.4, -2.2, 0, 2.2, 4.4]) { const b = mesh(new T.TorusGeometry(1.095, .014, 8, 48), chrome, 0, y, 0, tank); b.rotation.x = Math.PI / 2; }
  const lt = tex(2048, 610, (x, w, h) => {
    x.fillStyle = '#f7f8f9'; x.fillRect(0, 0, w, h);
    x.fillStyle = '#d5152f'; x.fillRect(0, h - 26, w, 26); x.fillStyle = '#f2a13c'; x.fillRect(0, h - 40, w, 9);
    const k = h - 62; x.drawImage(logiTex.image, w / 2 - k * 1.1765, 8, k * 2.353, k);
  });
  // banda curva pegada a los costados del tanque
  for (const s of [1, -1]) {
    const n = 14, pos = [], uvs = [], idx = [], a = 2.2;
    for (let i = 0; i <= n; i++) { const th = -a / 2 + a * i / n, r = 1.112; for (const e of [0, 1]) { pos.push(Math.cos(th) * r * s, (e - .5) * 8.2, -Math.sin(th) * r); uvs.push(s > 0 ? e === 0 ? 1 : 0 : e, 1 - (1 - i / n)); } if (i < n) { const k = i * 2; s > 0 ? idx.push(k, k + 2, k + 1, k + 1, k + 2, k + 3) : idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uvs, 2)); g.setIndex(idx); g.computeVertexNormals();
    const m = new T.MeshStandardMaterial({ map: lt, roughness: .35, side: T.DoubleSide, emissive: '#fff', emissiveMap: lt, emissiveIntensity: .12 }); mesh(g, m, 0, 0, 0, tank, false);
  }
  box(1.3, .22, 12.6, M.black, 0, 1.12, -.1, truck); box(.5, .06, 8, M.steel, 0, 3.58, -1.6, truck);
  for (const z of [-4, -1.6, .8]) cyl(.28, .14, M.steel, 0, 3.62, z, truck);
  const cs = new T.Shape(); cs.moveTo(0, .75); cs.lineTo(2.5, .75); cs.lineTo(2.55, 1.75); cs.quadraticCurveTo(2.5, 3.1, 2.1, 3.45); cs.lineTo(.1, 3.6); cs.lineTo(0, 3.4);
  const cab = mesh(new T.ExtrudeGeometry(cs, { depth: 2.3, bevelEnabled: true, bevelSize: .06, bevelThickness: .06, bevelSegments: 4 }), cabW, 1.15, 0, 3.75, truck); box(2.44, .24, 2.5, cabR, 0, 1.3, 5.02, truck); cab.rotation.y = -Math.PI / 2;
  const ws = box(2.1, 1.15, .05, M.glass, 0, 2.72, 6.27, truck); ws.rotation.x = -.18;
  for (const s of [1, -1]) { box(.03, .85, 1.15, M.glass, 1.225 * s, 2.65, 5.35, truck); rbox(.12, .6, .3, .04, M.black, 1.5 * s, 2.6, 6.2, truck); rbox(.45, .2, .06, .03, lamp, .85 * s, 1.15, 6.4, truck); }
  box(2.2, .4, .08, M.black, 0, 1.55, 6.36, truck); box(2.4, .3, .2, M.alu, 0, .8, 6.35, truck);
  for (const z of [5, 2.6, -3.6, -4.9]) for (const s of [1, -1]) { const w = cyl(.52, .34, M.rubber, 1.08 * s, .52, z, truck); w.rotation.z = Math.PI / 2; const h = cyl(.27, .36, M.alu, 1.09 * s, .52, z, truck); h.rotation.z = Math.PI / 2; }

  /* ---------- autos y vegetación ---------- */
  const carMade = (x, z, ry, color) => {
    const g = group(x, 0, z); g.rotation.y = ry;
    const b = new T.Shape(); b.moveTo(-2.15, .35); b.lineTo(2.1, .35); b.quadraticCurveTo(2.25, .75, 2.05, .85); b.lineTo(1.1, .98); b.lineTo(-1.9, 1.02); b.quadraticCurveTo(-2.25, .9, -2.15, .35);
    const c = new T.Shape(); c.moveTo(1.15, .95); c.quadraticCurveTo(.5, 1.45, .2, 1.48); c.lineTo(-1, 1.48); c.quadraticCurveTo(-1.5, 1.4, -1.95, 1);
    const e = (s, w, m) => mesh(new T.ExtrudeGeometry(s, { depth: w, bevelEnabled: true, bevelSize: .06, bevelThickness: .08, bevelSegments: 4 }), m, 0, 0, -w / 2, g);
    e(b, 1.62, std(color, { roughness: .25, metalness: .4 })); e(c, 1.3, M.glass); rbox(1.35, .05, 1.3, .02, std(color, { roughness: .25, metalness: .4 }), -.42, 1.55, 0, g);
    for (const wx of [-1.35, 1.35]) for (const s of [1, -1]) { const w = cyl(.33, .22, M.rubber, wx, .33, .8 * s, g); w.rotation.x = Math.PI / 2; const h = cyl(.2, .23, M.alu, wx, .33, .8 * s, g); h.rotation.x = Math.PI / 2; }
    for (const s of [1, -1]) { box(.06, .12, .34, lamp, 2.17, .72, .58 * s, g, false); box(.06, .12, .34, M.red, -2.22, .78, .58 * s, g, false); }
  };
  carMade(-3.6, 1.2, -Math.PI / 2, '#b9bec6'); carMade(10.1, -1.2, Math.PI / 2, '#8a2f24'); carMade(-24, 24, 0, '#e8e9ea');

  const leafA = std('#4b7a3c', { roughness: .95, flatShading: true }), leafB = std('#5f8f46', { roughness: .95, flatShading: true }), bark = std('#6b5140', { roughness: 1 });
  const tree = (x, z, s) => { const g = group(x, 0, z); g.scale.setScalar(s); cyl(.16, 2.4, bark, 0, 1.2, 0, g, .1, 8); for (let i = 0; i < 6; i++) { const a = i * 1.1, o = mesh(new T.IcosahedronGeometry(.8 + rand() * .45, 1), i % 2 ? leafA : leafB, Math.cos(a) * .75, 2.9 + rand() * 1.1, Math.sin(a) * .75, g); o.rotation.set(rand() * 3, rand() * 3, 0); } };
  [[-13, -14, 1.5], [15.5, -13, 1.6], [19, -9, 1.25], [-28, -8, 1.7], [25, 3, 1.4], [28, -12, 1.9], [-30, 8, 1.5], [-22, -15, 1.4], [27, 9, 1.2]].forEach(a => tree(...a));
  const agave = (x, z, s) => { const g = group(x, .1, z); g.scale.setScalar(s); for (let i = 0; i < 15; i++) { const h = group(0, 0, 0, g); h.rotation.y = i * 2.4; const l = mesh(new T.ConeGeometry(.085, 1, 5), std(i % 2 ? '#6d9a8b' : '#58877a', { flatShading: true }), 0, .38, .28 - i * .012, h); l.rotation.x = .85 - i * .045; l.scale.z = .4; } };
  rbox(7.6, .34, 2.3, .1, M.concrete, 17, .17, 7.6); [14.2, 15.6, 17, 18.4, 19.8].forEach((x, i) => agave(x, 7.6 + (i % 2 ? .35 : -.3), .95 + (i % 3) * .15));
  rbox(9, .34, 1.8, .1, M.concrete, -6, .17, 16); [-9.4, -7.7, -6, -4.3, -2.6].forEach((x, i) => agave(x, 16 + (i % 2 ? .2 : -.2), .8 + (i % 3) * .14));

  /* ---------- luces ---------- */
  const hemi = new T.HemisphereLight(); scene.add(hemi);
  const sun = new T.DirectionalLight(); sun.position.set(24, 30, 26); sun.castShadow = true;
  sun.shadow.mapSize.setScalar(small ? 1024 : 2048); Object.assign(sun.shadow.camera, { left: -32, right: 32, top: 26, bottom: -26, near: 5, far: 90 }); sun.shadow.bias = -.0004; sun.shadow.normalBias = .03; scene.add(sun);
  const spots = [-7.4, 0, 7.4].map(x => { const s = new T.SpotLight('#fff1d6', 0, 26, 1.12, .7, 1.4); s.position.set(x, H - .1, 0); s.target.position.set(x, 0, 0); scene.add(s, s.target); return s; });
  const shopL = new T.PointLight('#ffdca3', 0, 16, 1.5); shopL.position.set(-2, 2.6, -7.6); scene.add(shopL);
  const totL = new T.PointLight('#b8ffd0', 0, 14, 1.6); totL.position.set(16.5, 4, 8.6); scene.add(totL);
  const trkL = new T.PointLight('#ffe9cc', 0, 22, 1.4); trkL.position.set(-14.5, 6, 6); scene.add(trkL);

  /* ---------- estado ---------- */
  const C = { a: ['#6cc4f2', '#121a52'], b: ['#b5e2fa', '#6a4a9e'], c: ['#fff4e2', '#ff8b6b'], fog: ['#e9f1f3', '#7d5486'], sun: ['#fff3dc', '#ff9d77'], hs: ['#d4e6ff', '#7680d8'], hg: ['#8b8576', '#4a3650'] };
  for (const k in C) C[k] = C[k].map(c => new T.Color(c));
  const mix = (o, k, n) => o.copy(C[k][0]).lerp(C[k][1], n), lerp = (a, b, n) => a + (b - a) * n;
  const S = { stop: 'general', night: 0, after: true, n: 0, t: 1, yaw: 0, pitch: 0, dirty: true, anim: 0 };
  const from = { p: new T.Vector3(), t: new T.Vector3(), h: 56, f: 36, o: 1 }, cur = { p: new T.Vector3(...STOPS.general.p), t: new T.Vector3(...STOPS.general.t), h: 56, f: 36, o: 1 };
  let install = 99;

  const light = () => {
    const n = S.n, k = S.after ? 1 : .35;
    mix(skyU.a.value, 'a', n); mix(skyU.b.value, 'b', n); mix(skyU.c.value, 'c', n); mix(scene.fog.color, 'fog', n);
    mix(sun.color, 'sun', n); mix(hemi.color, 'hs', n); mix(hemi.groundColor, 'hg', n);
    sun.intensity = lerp(3.1, .5, n); hemi.intensity = lerp(1.1, .75, n); scene.environmentIntensity = lerp(.5, .2, n); R.toneMappingExposure = lerp(.92, 1.05, n);
    hills.forEach(h => h.m.color.copy(h.day).lerp(h.night, n)); glow.forEach(([m, a, b]) => m.emissiveIntensity = lerp(a, b, n));
    const skin = S.stop === 'estructura' ? .7 : 1;
    spots.forEach(s => s.intensity = 190 * n * k * skin); shopL.intensity = 45 * n; totL.intensity = S.after ? 9 * n : 0; trkL.intensity = 90 * n;
  };
  const pieces = () => {
    let moving = false;
    for (const i of items) {
      const on = (!i.when || (i.when === 'new') === S.after) && !(i.skin && S.stop === 'estructura');
      const goal = on ? 1 : 0;
      if (i.s !== goal) {
        const wait = on ? i.order * .09 : 0;
        if (reduced || install > wait) i.s = reduced ? goal : clamp(i.s + (on ? .045 : -.09), 0, 1);
        moving = true;
      }
      i.o.visible = i.s > .001; i.o.scale.y = Math.max(.001, ease(i.s));
    }
    return moving;
  };
  const sph = new T.Spherical(), v = new T.Vector3();
  const place = () => {
    const as = cam.aspect, hf = T.MathUtils.degToRad(cur.h);
    cam.fov = Math.max(cur.f, T.MathUtils.radToDeg(2 * Math.atan(Math.tan(hf / 2) / as))); cam.fov = Math.min(cam.fov, 88);
    v.copy(cur.p).sub(cur.t); sph.setFromVector3(v); sph.theta += S.yaw; sph.phi = clamp(sph.phi + S.pitch, .5, 1.62);
    v.setFromSpherical(sph).add(cur.t); v.y = Math.max(.7, v.y); cam.position.copy(v); cam.lookAt(cur.t);
    // en pantallas verticales la estación baja para dejar libre el título
    const w = canvas.clientWidth, h = canvas.clientHeight; cam.setViewOffset(w, h, 0, (as < .95 ? -.13 : -.055) * h * cur.o, w, h);
  };
  const goTo = stop => {
    from.p.copy(cur.p).sub(cur.t); sph.setFromVector3(from.p); sph.theta += S.yaw; sph.phi = clamp(sph.phi + S.pitch, .5, 1.62); from.p.setFromSpherical(sph).add(cur.t);
    from.t.copy(cur.t); from.h = cur.h; from.f = cur.f; from.o = cur.o; S.yaw = S.pitch = 0; S.stop = stop; S.t = reduced ? 1 : 0; install = 0; S.dirty = true;
  };
  const step = dt => {
    let busy = S.dirty; S.dirty = false; install += dt;
    if (S.t < 1 || busy) {
      S.t = Math.min(1, S.t + dt / 1.7); const q = STOPS[S.stop], e = ease(S.t);
      if (S.t < 1 || from.f) { cur.p.lerpVectors(S.t < 1 ? from.p : v.set(...q.p), v.set(...q.p), e); cur.t.lerpVectors(from.t, v.set(...q.t), e); if (S.t === 1) { cur.p.set(...q.p); cur.t.set(...q.t); } cur.h = lerp(from.h, q.h, e); cur.f = lerp(from.f, q.f || 36, e); cur.o = lerp(from.o, S.stop === 'general' ? 1 : 0, e); }
      busy = true;
    }
    if (S.n !== S.night) { const s = dt / 1.2; S.n = reduced || Math.abs(S.night - S.n) < s ? S.night : S.n + Math.sign(S.night - S.n) * s; busy = true; }
    if (pieces()) busy = true;
    if (busy) { light(); place(); R.render(scene, cam); onFrame(api); }
    return busy;
  };

  const resize = () => {
    const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return;
    R.setPixelRatio(Math.min(devicePixelRatio, small ? 1.6 : 2)); R.setSize(w, h, false); cam.aspect = w / h; S.dirty = true;
  };
  const ro = new ResizeObserver(resize); ro.observe(canvas);

  // Arrastre horizontal para girar; en táctil el gesto vertical sigue desplazando la página
  let drag = null; canvas.style.touchAction = 'pan-y';
  canvas.addEventListener('pointerdown', e => { drag = [e.clientX, e.clientY]; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener('pointermove', e => { if (!drag) return; S.yaw = clamp(S.yaw - (e.clientX - drag[0]) * .005, -1.1, 1.1); S.pitch = clamp(S.pitch - (e.clientY - drag[1]) * .003, -.5, .25); drag = [e.clientX, e.clientY]; S.dirty = true; });
  for (const k of ['pointerup', 'pointercancel']) canvas.addEventListener(k, () => drag = null);

  let seen = true, last = 0;
  const io = new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) S.dirty = true; }); io.observe(canvas);
  R.setAnimationLoop(t => { const dt = Math.min(.05, (t - last) / 1000); last = t; if (seen && !document.hidden) step(dt); });

  const api = {
    // control cuadro por cuadro, usado para grabar el video
    hold: () => R.setAnimationLoop(null), step,
    state: S, goTo,
    rotate: (y, p) => { S.yaw = clamp(S.yaw + y, -1.1, 1.1); S.pitch = clamp(S.pitch + p, -.5, .25); S.dirty = true; },
    setNight: b => { S.night = b ? 1 : 0; S.dirty = true; },
    setAfter: b => { S.after = b; install = 0; S.dirty = true; },
    project: ([x, y, z]) => { v.set(x, y, z).project(cam); return [(v.x + 1) / 2 * canvas.clientWidth, (1 - v.y) / 2 * canvas.clientHeight, v.z < 1]; },
    // salto inmediato, usado para generar las imágenes provisionales
    snap: (stop, night, after) => { const r = reduced; reduced = true; S.after = after; S.night = night; goTo(stop); step(1); step(1); step(1); reduced = r; },
  };
  resize(); S.dirty = true; step(0);
  return api;
}
