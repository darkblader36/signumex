// Visor de zonas realistas: luz y sombras calculadas en Blender (tools/realista) y guardadas en texturas
import * as T from 'three';
import { GLTFLoader } from '../vendor/GLTFLoader.js';
import { HDRLoader } from '../vendor/HDRLoader.js';
import { MeshoptDecoder } from '../vendor/meshopt_decoder.module.js';

/* Cada escena: modelo, reflejos y mapas de luz (grupo del modelo → archivo). El archivo de la isla se comparte. */
const ESCENAS = {
  dispensarios: { glb: 'dispensarios.glb', hdr: 'reflejos.hdr', luz: { isla: 'luz-isla', techo: 'luz-techo', tienda: 'luz-tienda', piso: 'luz-piso' } },
  exterior: { glb: 'exterior.glb', hdr: 'reflejos-ext.hdr', jardin: true, luz: { isla: 'luz-isla', techo: 'luz-ext-techo', totem: 'luz-ext-totem', tienda: 'luz-ext-tienda', jardin: 'luz-ext-jardin', pintura: 'luz-ext-pintura', patio: 'luz-ext-patio', calle: 'luz-ext-calle' } },
};
// Logistics: el camión se agrega a la misma escena exterior
ESCENAS.logistics = { ...ESCENAS.exterior, hdr: 'reflejos-log.hdr', extra: 'camion.glb', sombra: ['sombra-camion.webp', 26, 12.1, -1, 29.5], luz: { ...ESCENAS.exterior.luz, tractor: 'luz-log-tractor', remolque: 'luz-log-remolque', rotulo: 'luz-log-rotulo' } };
// Estación completa, según el plano de conjunto (tools/realista/plaza.py)
ESCENAS.plaza = { glb: 'plaza.glb', hdr: 'reflejos-plz.hdr', jardin: true, piedra: true, chicos: ['plaza', 'oficina', 'jardin', 'tractor', 'remolque'], extra: 'camion.glb', camion: [20.95, 14.7], cerca: .25, fundido: [0, 6, 430, 598], postes: [[-50, 47.6, 1], [-22, 47.6, 1], [44, 47.6, 1], [72, 47.6, 1]], halos: [[-28.15, 6.06, -20], [-28.15, 6.06, -2], [-28.15, 6.06, 17], [28.15, 6.06, -22], [28.15, 6.06, -4], [28.15, 6.06, 14], [-13, 6.06, -30.65], [9.5, 6.06, -30.65]],
  luz: Object.fromEntries(['isla', 'techo', 'totem', 'plaza', 'oficina', 'jardin', 'diesel', 'arbol', 'arbusto', 'pintura', 'patio', 'calle', 'tractor', 'remolque', 'rotulo'].map(g => [g, 'luz-plz-' + g])) };
/* Día y noche: cada modo trae sus mapas de luz (luz-… / luz-n-…), reflejos y cielo; solo se descarga el que se usa.
   rango: luz máxima guardada en los mapas (raíz cuadrada, 8 bits). umbral: luz con la que un reflejo se ve completo. */
const MODOS = {
  dia: { cielo: 'cielo.jpg', fondo: 1.35, rango: 12, umbral: .22, expo: [1.5, 1], luz: [1, 1, 1] },
  noche: { cielo: 'cielo-noche.jpg', fondo: 1.15, rango: 3, umbral: .05, expo: [1.7, 1.5], luz: [1, 1.3, 1.05] },
};
// Lo que se enciende de noche: grupo del modelo → material → intensidad
const LUCES = {
  techo: { lampara: 3, led: 1.1, verde: .8, acrilico: 1.15, rojoluz: .72 },
  totem: { led: 1.1, acrilico: 1.15, rojoluz: .72, tabletas: .9 },
  isla: { led: 1, letras: .75, verde: .16, lcd: .8, panel: .6, agua: .3 },
  plaza: { luztienda: 3, luzplaza: 3, lineaplaza: 1.3, letraluz: 1.1, cristalb: .5, oxluzr: .85, oxluza: .9, oxluzb: 1, refri: .9, lcd: .8 }, jardin: { lampara: 3, oxluzr: .85, oxluza: .9, oxluzb: 1 }, diesel: { led: 1, letras: .75, verde: .3, tapa: .3, lcd: .8, panel: .6, agua: .3 },
  tienda: { luztienda: 3, led: 1.1, letras: 1 },
  oficina: { luzof: 3, pantof: .9 },
  tractor: { faro: 3, ambar: 2.2, calavera: 1.4 }, remolque: { ambar: 2.2, calavera: 2 },
};
const FAROLES = [[-33.5, 36.9, -35.4], [-16, 36.9, -35.4], [19, 36.9, -35.4], [46, 36.9, -35.4], [39.2, 6, 0], [39.2, -22, 0]]; // postes de la avenida
const ease = x => x < .5 ? 4 * x ** 3 : 1 - ((-2 * x + 2) ** 3) / 2, clamp = (v, a, b) => Math.min(b, Math.max(a, v));

export async function createZone(canvas, zone, { reduced = false, onProgress = () => {}, onFrame = () => {}, onGrab = () => {}, onLost = () => {}, noche = false, ligero = false } = {}) {
  const small = matchMedia('(max-width:700px)').matches, G = small && zone.movil || zone.general, VIEWS = { general: G }; for (const k of zone.piezas) VIEWS[k.id] = k;
  const E = ESCENAS[zone.escena], plano = /^(piso|patio|calle)$/;
  const base = new URL('../3d/', import.meta.url).href;
  const R = new T.WebGLRenderer({ canvas, antialias: !ligero, powerPreference: 'high-performance' });
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); onLost(); }); // el teléfono se quedó sin memoria de video
  R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.5;
  if (E.jardin) { R.toneMapping = T.NeutralToneMapping; R.toneMappingExposure = 1; } // al sol, este tono conserva los colores de marca
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(40, 1, E.cerca || .05, E.cerca ? 1000 : 400), aniso = Math.min(8, R.capabilities.getMaxAnisotropy());
  const man = new T.LoadingManager(); man.onProgress = (_, n, t) => onProgress(n / t);
  const tl = new T.TextureLoader(man), tex = async (f, srgb, rep) => { const t = await tl.loadAsync(base + f); if (ligero && t.image.width > 512) { const c = document.createElement('canvas'), i = t.image; c.width = i.width / 2; c.height = i.height / 2; c.getContext('2d').drawImage(i, 0, 0, c.width, c.height); t.image = c; } t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.anisotropy = aniso; if (rep) t.wrapS = t.wrapT = T.RepeatWrapping; return t; };
  const lm = async ([g, f]) => { const t = await tex(f + '.webp'); t.flipY = false; t.channel = 1; if (!plano.test(g)) { t.generateMipmaps = false; t.minFilter = T.LinearFilter; } return [g, t]; };
  const gl = new GLTFLoader(man).setMeshoptDecoder(MeshoptDecoder);
  const pm = new T.PMREMGenerator(R), modos = {};
  // luz de un modo: mapas, reflejos, cielo y (Logistics) el tramo de avenida bajo el camión
  const cargar = k => modos[k] ??= (async () => {
    const n = k === 'noche', [pano, cielo, luces, suelo] = await Promise.all([new HDRLoader(man).loadAsync(base + (n ? E.hdr.replace('reflejos', 'reflejos-n') : E.hdr)), tex(small ? MODOS[k].cielo.replace('.jpg', '-m.jpg') : MODOS[k].cielo, true),
      Promise.all(Object.entries(E.luz).map(([g, f]) => lm([g, (n ? f.replace('luz-', 'luz-n-') : f) + (small && E.chicos?.includes(g) ? '-m' : '')]))), E.sombra && tex(n ? 'luz-n-log-sombra.webp' : E.sombra[0])]);
    pano.mapping = cielo.mapping = T.EquirectangularReflectionMapping; const env = pm.fromEquirectangular(pano).texture; pano.dispose(); return { env, cielo, luces: Object.fromEntries(luces), suelo };
  })().catch(e => { delete modos[k]; throw e; });
  const inicio = noche ? 'noche' : 'dia', U = { uRango: { value: 12 }, uUmbral: { value: .22 } }, UI = { uRango: { value: 3 }, uUmbral: U.uUmbral }; // UI: interior de oficinas, con mapa de rango corto
  const [glb, extra, luz0, piso, pisoN, conc, pasto, grava] = await Promise.all([
    gl.loadAsync(base + E.glb), E.extra && gl.loadAsync(base + E.extra), cargar(inicio), tex('piso.jpg', true, 1), tex('piso-n.jpg', false, 1), tex('concreto.jpg', true, 1), E.jardin && tex('pasto.jpg', true, 1), E.jardin && tex('grava.jpg', true, 1),
  ]);
  const piedra = E.piedra && Object.fromEntries(await Promise.all([['piedra', 4], ['pizarra', 3]].map(async ([k, m]) => { const t = await Promise.all([tex(k + '.jpg', true, 1), tex(k + '-n.jpg', false, 1)]); return [k, t.map(x => { x.flipY = false; x.repeat.set(1 / m, 1 / m); return x; })]; })));
  const maps = luz0.luces, metros = (t, m) => { const c = t.clone(); c.repeat.set(1 / m, 1 / m); c.needsUpdate = true; return c; };
  piso.flipY = pisoN.flipY = conc.flipY = false;

  // La luz difusa viene del mapa; el entorno solo aporta reflejos, atenuados donde hay sombra
  const F = i => (E.fundido || [4, 2, 46, 74])[i].toFixed(1);
  const patch = (m, lejos, u = U) => { m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uRango, uUmbral;');
    if (lejos) { // el suelo se funde con el paisaje a lo lejos
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vSuelo;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvSuelo = ( modelMatrix * vec4( position, 1. ) ).xz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vSuelo;').replace('#include <map_fragment>', `#include <map_fragment>\ndiffuseColor.a *= 1. - smoothstep( ${F(2)}, ${F(3)}, distance( vSuelo, vec2( ${F(0)}, ${F(1)} ) ) );`);
    }
    s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', T.ShaderChunk.lights_fragment_maps
      .replace(/vec3 lightMapIrradiance = [^;]+;/, 'vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapTexel.rgb * uRango * PI;')
      .replace('irradiance += getIBLIrradiance( geometryNormal );', '')
      .replace('radiance += iblRadiance;', 'radiance += iblRadiance; { float lz = dot( lightMapTexel.rgb * lightMapTexel.rgb, vec3( .33 ) ) * uRango; radiance *= smoothstep( -.1 * uUmbral, uUmbral, lz ) * .92 + .08; }'));
  }; m.customProgramCacheKey = () => lejos ? 'lejos' : u === UI ? 'interior' : 'cerca'; return m; };
  if (extra) { glb.scene.add(extra.scene); if (E.camion) { const c = new T.Group(); c.rotation.y = Math.PI / 2; c.position.set(E.camion[0] - 32.35, 0, E.camion[1] - 2.5); c.add(extra.scene); glb.scene.add(c); } } // estacionado, de frente al fondo
  // al comprimir quedan triángulos casi sin área que se dibujan como puntitos sobre lo demás: se descartan
  const limpiar = g => {
    const p = g.attributes.position, i = g.index; if (!i) return; const A = new T.Vector3(), B = new T.Vector3(), D = new T.Vector3(), keep = [];
    for (let k = 0; k < i.count; k += 3) {
      const [a, b, c] = [i.getX(k), i.getX(k + 1), i.getX(k + 2)]; A.fromBufferAttribute(p, a); B.fromBufferAttribute(p, b).sub(A); D.fromBufferAttribute(p, c).sub(A);
      const lado = Math.max(B.length(), D.length(), B.distanceTo(D)); if (B.cross(D).length() > lado * lado * 1.7e-4) keep.push(a, b, c);
    }
    if (keep.length < i.count) g.setIndex(keep);
  };
  const done = new Map(), grupos = new RegExp(`^(${Object.keys(maps).join('|')}|vidrio)`);
  glb.scene.traverse(o => {
    // una malla sin textura solo trae las coordenadas de luz
    if (!o.isMesh) return; const uv = o.geometry.attributes; if (!uv.uv1 && uv.uv) o.geometry.setAttribute('uv1', uv.uv); let g = o; while (g && !grupos.test(g.name)) g = g.parent; const k = g ? g.name.match(/^[a-z]+/)[0] : 'isla'; if (k === 'techo') limpiar(o.geometry); const src = o.material, n = src.name.replace(/\W?\d+$/, ''), id = k + n;
    if (!done.has(id)) {
      const m = src.clone(); m.side = T.FrontSide;
      if (n === 'vidrio') { m.transparent = true; m.opacity = .22; m.roughness = .02; m.envMapIntensity = 1.6; m.depthWrite = false; }
      else {
        const lejos = k === 'calle'; m.lightMap = maps[k]; patch(m, lejos, k === 'oficina' ? UI : U); if (k === 'oficina') m.envMapIntensity = .35; if (lejos) { m.transparent = true; m.depthWrite = false; }
        if (n === 'piso' || n === 'patio') { m.color.set('#fff'); m.map = piso; m.normalMap = pisoN; m.normalScale.set(.6, .6); m.roughness = .62; }
        if (n === 'concreto' || n === 'banqueta') m.map = conc;
        if (n === 'asfalto') { m.map = metros(piso, 2.4); m.normalMap = metros(pisoN, 2.4); m.normalScale.set(.8, .8); m.color.set('#6c6d70'); m.roughness = .8; }
        if (piedra?.[n]) { [m.map, m.normalMap] = piedra[n]; m.color.set('#fff'); m.normalScale.set(.8, .8); m.roughness = n === 'piedra' ? .75 : .5; } if (/^cristal/.test(n)) { m.metalness = 1; m.roughness = .06; m.color.set('#6d7d87'); m.envMapIntensity = 1; } if (n === 'murof') { m.emissive.set('#ffffff'); m.emissiveIntensity = .08; } if (n === 'muro' && E.piedra) { m.emissive.set('#fff1dc'); m.emissiveIntensity = .14; } if (E.piedra && /^(letras|tapa)$/.test(n)) { m.emissive.set('#fff'); m.emissiveMap = m.map; m.emissiveIntensity = n === 'tapa' ? .22 : .3; } if (n === 'hoja') { m.side = T.DoubleSide; m.color.multiplyScalar(1.9); } if (/^(luz|linea)plaza$/.test(n)) m.emissiveIntensity = 1.6;
        if (n === 'pasto') { m.map = metros(pasto, 3.1); m.color.set(E.piedra ? (lejos ? '#c0c2b2' : '#c2cda2') : '#cfe0a8'); } if (n === 'grava' && E.piedra) { m.map = metros(conc, 3); m.color.set('#d5d6d6'); } else if (n === 'grava') { m.map = metros(grava, 1.1); m.color.set('#fff'); } if (n === 'agave') m.side = T.DoubleSide;
        if (/^(lampara|luztienda|luzof)$/.test(n)) { m.emissiveIntensity = 3; } if (n === 'led') { m.emissive.set('#12e05a'); m.emissiveIntensity = .75; }
      }
      if (n === 'pintura') m.color.set('#cdd0d1'); // blanco del camión, sin quemarse al sol
      if (E.jardin) m.emissiveIntensity *= { tabletas: .25, rojoluz: .15, acrilico: .3 }[n] ?? 1;
      for (const t of [m.map, m.emissiveMap]) if (t) t.anisotropy = aniso;
      m.userData.g = k; m.userData.n = n; done.set(id, m);
    }
    o.material = done.get(id); if (k === 'rotulo') { o.renderOrder = 2; o.material.transparent = true; o.material.depthWrite = false; }
  });
  scene.add(glb.scene);
  const deDia = new T.Group(), deNoche = new T.Group(); scene.add(deDia, deNoche);
  if (E.sombra) { // de día, la sombra del camión encima del pavimento
    const [, w, d, x, z] = E.sombra, s = new T.Mesh(new T.PlaneGeometry(w, d), new T.MeshBasicMaterial({ color: 0, transparent: true, depthWrite: false, toneMapped: false }));
    s.rotation.x = -Math.PI / 2; s.position.set(x, .012, z); s.renderOrder = 1; deDia.add(s); deDia.userData.s = s;
    // de noche, el tramo completo de avenida: lleva la luz de los faros y se desvanece en las puntas
    const g = new T.PlaneGeometry(47, 12.1, 47, 1), p = g.attributes.position, c = new Float32Array(p.count * 4), q = new Float32Array(p.count * 2); g.setAttribute('uv1', g.attributes.uv);
    for (let i = 0; i < p.count; i++) { const X = p.getX(i); c.set([1, 1, 1, clamp((23.5 - Math.abs(X)) / 4, 0, 1)], i * 4); q.set([X + 3.5, p.getY(i) - 29.5], i * 2); }
    g.setAttribute('uv', new T.BufferAttribute(q, 2)); g.setAttribute('color', new T.BufferAttribute(c, 4));
    const m = patch(done.get('calleasfalto').clone(), false); m.vertexColors = true; m.transparent = true; m.depthWrite = false; const a = new T.Mesh(g, m); a.rotation.x = -Math.PI / 2; a.position.set(3.5, .003, 29.5); a.renderOrder = 1; deNoche.add(a); deNoche.userData.s = m;
  }
  if (E.jardin) { // postes de la avenida, y el resplandor de lo que alumbra
    const metal = new T.MeshStandardMaterial({ color: '#5d6266', roughness: .6, metalness: .3 }), foco = new T.MeshBasicMaterial({ color: '#dfe2e4' }), cil = (r, l) => new T.CylinderGeometry(r, r * 1.3, l, 10), caja = new T.BoxGeometry(.62, .1, .26); deNoche.userData.foco = foco; deNoche.userData.metal = metal;
    const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x2 = cv.getContext('2d'), gr = x2.createRadialGradient(64, 64, 0, 64, 64, 64); for (const [s, a] of [[0, 1], [.08, .62], [.22, .2], [.5, .05], [1, 0]]) gr.addColorStop(s, `rgba(255,255,255,${a})`); x2.fillStyle = gr; x2.fillRect(0, 0, 128, 128);
    const halo = (x, y, z, d, color, o) => { const s = new T.Sprite(new T.SpriteMaterial({ map: deNoche.userData.h ??= new T.CanvasTexture(cv), color, opacity: o, blending: T.AdditiveBlending, depthWrite: false, toneMapped: false })); s.position.set(x, y, z); s.scale.setScalar(d); s.renderOrder = 5; deNoche.add(s); return s; };
    for (const [x, y, z] of E.halos || []) halo(x, y, z, 2.2, '#ffe2b4', .8);
    for (const [x, z, l] of E.postes || FAROLES) {
      const cruza = l !== 0, b = new T.Group(), p = new T.Mesh(cil(.075, 8.4), metal), br = new T.Mesh(cil(.045, 1.6), metal), f = new T.Mesh(caja, metal), v = new T.Mesh(new T.PlaneGeometry(.5, .2), foco);
      p.position.y = 4.2; br.rotation.z = Math.PI / 2 - .12; br.position.set(-.75, 8.45, 0); f.position.set(-1.55, 8.58, 0); v.rotation.x = Math.PI / 2; v.position.set(-1.55, 8.52, 0); b.add(p, br, f, v); b.position.set(x, 0, z); if (cruza) b.rotation.y = -Math.PI / 2; scene.add(b);
      halo(x - (cruza ? 0 : 1.55), 8.5, z - (cruza ? 1.55 : 0), 3.4, '#ffd9a0', .85);
    }
    if (E.sombra) deNoche.userData.faros = [-1, 1].map(s => { const h = halo(0, 0, 0, 2.6, '#fff3dc', 1); h.userData.p = new T.Vector3(8.3, 1.15, 32.35 + s * .97); return h; });
  }
  for (const m of done.values()) m.userData.dia = { e: m.emissive.clone(), i: m.emissiveIntensity, m: m.emissiveMap, c: m.color.clone() };
  const poner = (k, L) => {
    const M = MODOS[k], n = k === 'noche'; U.uRango.value = M.rango * M.luz[E.sombra ? 2 : E.jardin ? 1 : 0]; UI.uRango.value = 3 * M.luz[1]; U.uUmbral.value = M.umbral; R.toneMappingExposure = M.expo[E.jardin ? 1 : 0];
    scene.background = L.cielo; scene.backgroundIntensity = M.fondo; scene.environment = L.env; deDia.visible = !n; deNoche.visible = n;
    for (const m of done.values()) {
      const { g, n: nom, dia } = m.userData, w = E.camion && /^(tractor|remolque)$/.test(g) ? 0 : LUCES[g]?.[nom]; if (L.luces[g] && m.lightMap) m.lightMap = L.luces[g];
      if (!n) { m.emissive.copy(dia.e); m.emissiveIntensity = dia.i; m.emissiveMap = dia.m; }
      else if (w) { m.emissiveIntensity = w; if (!/^(led|lampara|luztienda|luzof|luzplaza|lineaplaza)$/.test(nom)) { m.emissiveMap = m.map; nom === 'cristalb' ? m.emissive.set('#ffcf8f') : m.emissive.copy(dia.c); } }
      else m.emissiveIntensity = 0;
      m.color.copy(dia.c); if (n && nom === 'pasto') m.color.multiply(new T.Color('#6d7a72')); // de noche el pasto pierde color
      m.needsUpdate = true;
    }
    if (E.sombra) { const s = n ? deNoche.userData.s : deDia.userData.s.material; if (n) { L.suelo.channel = 1; s.lightMap = L.suelo; } else s.alphaMap = L.suelo; s.needsUpdate = true; }
    if (E.jardin) { deNoche.userData.foco.color.set(n ? '#fff2dc' : '#dfe2e4'); deNoche.userData.metal.color.set(n ? '#a89a86' : '#a3a8ab'); }
  };
  poner(inicio, luz0); let modo = inicio;
  const setNoche = async (si, antes) => { // antes(): se espera justo antes de cambiar, para el fundido
    const k = si ? 'noche' : 'dia'; if (k === modo) return; const L = await cargar(k); await antes?.(); const V = await modos[modo]; poner(k, L); modo = k; S.dirty = true;
    for (const t of [V.cielo, V.suelo, ...Object.values(V.luces)]) t?.dispose(); // libera la memoria de video del otro modo
  };

  /* ---------- cámara ----------
     General: gira 360° alrededor de la isla. La distancia va de una elipse pegada a la isla (acercamiento)
     a otra que cabe entre las islas vecinas y la tienda (alejamiento), así nunca atraviesa nada.
     Ficha: cámara fija de cada pieza, con giro corto y acercamiento. */
  const NEAR = zone.cerca, FAR = zone.lejos, C = zone.centro || [0, 0], RODEO = zone.rodeo, PAN = zone.mover, YL = zone.altura, PH = zone.inclina, TAU = Math.PI * 2;
  const d0 = new T.Spherical().setFromVector3(new T.Vector3(...G.p).sub(new T.Vector3(...G.t)));
  const orb = () => ({ th: d0.theta, ph: d0.phi, z: 1, t: new T.Vector3(...G.t) });
  const S = { view: 'general', t: 1, dirty: true, inset: [0, 0], goal: orb(), now: orb(), d: { th: 0, ph: 0, z: 1 }, dn: { th: 0, ph: 0, z: 1 } };
  const pose = { p: new T.Vector3(), t: new T.Vector3(), h: 60, x: 0, y: 0 }, from = { p: new T.Vector3(), t: new T.Vector3(), h: 60, x: 0, y: 0 }, live = { p: new T.Vector3(), t: new T.Vector3(), h: 60 }, sph = new T.Spherical(), v = new T.Vector3();
  // distancia desde o hasta el contorno a×b alrededor de C en la dirección (dx, dz); n alto = contorno casi rectangular
  const reach = (o, dx, dz, [a, b, n = 2, cx = C[0], cz = C[1]]) => {
    let lo = 0, hi = 4 * Math.max(a, b); for (let i = 0; i < 26; i++) { const r = (lo + hi) / 2; Math.abs((o.x - cx + dx * r) / a) ** n + Math.abs((o.z - cz + dz * r) / b) ** n < 1 ? lo = r : hi = r; } return hi; };
  const aim = () => { // hacia dónde debe ir la cámara ahora
    if (S.view === 'general') {
      const n = S.now, s = Math.sin(n.ph), dx = Math.sin(n.th), dz = Math.cos(n.th), a = reach(n.t, dx, dz, NEAR), b = reach(n.t, dx, dz, FAR), r = a * (b / a) ** n.z;
      live.t.copy(n.t); live.p.set(n.t.x + dx * r, clamp(n.t.y + r * Math.cos(n.ph) / s, YL[0], YL[1]), n.t.z + dz * r); live.h = G.h;
      if (zone.techos) { const [z0, z1, y] = zone.techos, k = T.MathUtils.smoothstep(-live.p.z, -z0, -z1); live.p.y = Math.max(live.p.y, y * k); }
      if (zone.barda) { const [bx, bz, y] = zone.barda, k = Math.max(T.MathUtils.smoothstep(Math.abs(live.p.x), bx - 5, bx), T.MathUtils.smoothstep(-live.p.z, bz - 5, bz)); live.p.y = Math.max(live.p.y, y * k); } // por atrás pasa sobre la tienda
    } else {
      const q = VIEWS[S.view]; live.t.set(...q.t); v.set(...q.p).sub(live.t); sph.setFromVector3(v); sph.theta += S.dn.th; sph.phi = clamp(sph.phi + S.dn.ph, .9, Math.max(1.62, sph.phi)); sph.radius *= S.dn.z; live.p.setFromSpherical(sph).add(live.t); live.p.y = Math.max(.4, live.p.y); live.h = q.h;
    }
  };
  const travel = e => { // viaje entre vistas rodeando la isla en vez de cruzarla
    const ax = from.p.x - C[0], az = from.p.z - C[1], bx = live.p.x - C[0], bz = live.p.z - C[1], a0 = Math.atan2(ax, az), a1 = Math.atan2(bx, bz); let da = (a1 - a0) % TAU; if (da > Math.PI) da -= TAU; if (da < -Math.PI) da += TAU;
    const a = a0 + da * e, r0 = Math.hypot(ax, az), r1 = Math.hypot(bx, bz), out = 1 / Math.hypot(Math.sin(a) / RODEO[0], Math.cos(a) / RODEO[1]), k = clamp((Math.abs(da) - .5) * 1.4, 0, 1) * Math.sin(Math.PI * e), r = r0 + (r1 - r0) * e;
    pose.p.set(Math.sin(a), 0, Math.cos(a)).multiplyScalar(r + Math.max(0, out - r) * Math.min(1, k * 1.6)); pose.p.x += C[0]; pose.p.z += C[1]; pose.p.y = from.p.y + (live.p.y - from.p.y) * e;
    pose.t.lerpVectors(from.t, live.t, e); pose.h = from.h + (live.h - from.h) * e; pose.x = from.x + (S.inset[0] - from.x) * e; pose.y = from.y + (S.inset[1] - from.y) * e;
  };
  const place = () => {
    const as = cam.aspect, tan = Math.tan(T.MathUtils.degToRad(pose.h) / 2), w = canvas.clientWidth, h = canvas.clientHeight;
    cam.fov = clamp(T.MathUtils.radToDeg(2 * Math.atan(tan / Math.max(as, .72))), 24, 62); cam.position.copy(pose.p); cam.lookAt(pose.t); cam.setViewOffset(w, h, pose.x, pose.y, w, h); cam.updateMatrixWorld();
  };
  const goTo = (k, inset = [0, 0]) => {
    for (const q of ['h', 'x', 'y']) from[q] = pose[q]; from.p.copy(pose.p); from.t.copy(pose.t);
    if (k === 'general') { S.goal = orb(); S.now = orb(); }
    S.d = { th: 0, ph: 0, z: 1 }; S.dn = { ...S.d }; S.inset = inset; S.view = k; S.t = reduced ? 1 : 0; S.dirty = true; touch();
  };
  const near = (a, b) => Math.abs(a - b) < 4e-4;
  const step = dt => {
    const f = reduced ? 1 : 1 - Math.exp(-dt * 11); let moving = false;
    const ease1 = (n, g) => { for (const q of ['th', 'ph', 'z']) { if (n[q] !== g[q]) { moving = true; n[q] = near(n[q], g[q]) ? g[q] : n[q] + (g[q] - n[q]) * f; } } };
    ease1(S.now, S.goal); ease1(S.dn, S.d); if (!S.now.t.equals(S.goal.t)) { moving = true; S.now.t.distanceTo(S.goal.t) < 1e-3 ? S.now.t.copy(S.goal.t) : S.now.t.lerp(S.goal.t, f); }
    if (S.pie) { // recorrido a pie
      const q = S.pie(dt); if (!q && !S.dirty) return false; S.dirty = false; if (q) { pose.p.set(...q.p); pose.t.set(...q.t); }
      cam.clearViewOffset(); cam.fov = cam.aspect < 1 ? 76 : 54; cam.position.copy(pose.p); cam.lookAt(pose.t); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); R.render(scene, cam); onFrame(api); return true;
    }
    if (S.t >= 1 && !S.dirty && !moving) return false; S.dirty = false; S.t = Math.min(1, S.t + dt / 1.5);
    aim(); travel(S.t < 1 ? ease(S.t) : 1); if (S.t >= 1) pose.p.copy(live.p);
    place(); for (const h of deNoche.userData.faros || []) { v.copy(cam.position).sub(h.userData.p).normalize(); h.material.opacity = Math.max(0, v.x) ** .8; h.position.copy(h.userData.p).addScaledVector(v, .45); } // el destello del faro solo se ve de frente
    R.render(scene, cam); onFrame(api); return true;
  };
  const resize = () => { const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return; R.setPixelRatio(Math.min(devicePixelRatio, ligero ? 1 : small ? 1.75 : 2)); R.setSize(w, h, false); cam.aspect = w / h; S.dirty = true; };
  new ResizeObserver(resize).observe(canvas);

  /* ---------- gestos ---------- */
  const area = canvas.parentElement; // incluye los botones encimados: un dedo puede caer sobre uno de ellos
  const level = () => S.view === 'general' ? S.goal.z : S.d.z;
  // Con la vista alejada, el dedo en vertical desplaza la página; ya acercado, mueve la cámara
  const touch = () => { area.style.touchAction = !S.pie && level() > .93 ? 'pan-y' : 'none'; };
  const rotate = (y, p) => {
    if (S.pie) return S.pie.gira(y, p);
    if (S.view === 'general') { S.goal.th += y; S.goal.ph = clamp(S.goal.ph + p, PH[0], PH[1]); }
    else { S.d.th = clamp(S.d.th + y, -.6, .6); S.d.ph = clamp(S.d.ph + p, -.35, .2); } S.dirty = true;
  };
  const pan = (dx, dy) => { // en pixeles, a la distancia del punto de mira
    if (S.pie || S.view !== 'general') return; const k = 2 * pose.p.distanceTo(pose.t) * Math.tan(T.MathUtils.degToRad(cam.fov) / 2) / canvas.clientHeight, t = S.goal.t;
    t.x = clamp(t.x - dx * k * Math.cos(S.now.th), ...PAN.x); t.z = clamp(t.z + dx * k * Math.sin(S.now.th), ...PAN.z); t.y = clamp(t.y + dy * k, ...PAN.y); S.dirty = true;
  };
  // f < 1 acerca. (x, y): punto del lienzo que debe quedar en su lugar
  const zoom = (f, x = canvas.clientWidth / 2, y = canvas.clientHeight / 2) => {
    if (S.pie) return false; const was = level(), u = Math.log(f);
    if (S.view === 'general') {
      S.goal.z = clamp(was + u / 1.5, 0, 1); const g = Math.exp((S.goal.z - was) * 1.5);
      if (g < 1) pan((canvas.clientWidth / 2 - x) * (1 - g), (canvas.clientHeight / 2 - y) * (1 - g));
      if (g < 1 && zone.mira) { const t = S.goal.t, d = pose.p.distanceTo(pose.t) * (1 - g); t.x = clamp(t.x + Math.sin(S.goal.th) * d, ...PAN.x); t.z = clamp(t.z + Math.cos(S.goal.th) * d, ...PAN.z); t.y += (zone.mira - t.y) * (1 - g); } // la mira se acerca a la cara que se está viendo
      else if (g > 1 && S.goal.z > .5) S.goal.t.lerp(v.set(...G.t), clamp((S.goal.z - was) / (1 - was + 1e-6), 0, 1));
    } else S.d.z = clamp(was * f, .5, 1.25);
    touch(); S.dirty = true; return level() !== was;
  };
  const pts = new Map(); let two = null;
  const pair = () => { const [a, b] = [...pts.values()], r = canvas.getBoundingClientRect(); return { d: Math.max(20, Math.hypot(a.x - b.x, a.y - b.y)), x: (a.x + b.x) / 2 - r.left, y: (a.y + b.y) / 2 - r.top }; };
  let moved = 0;
  area.addEventListener('pointerdown', e => {
    if (e.target.closest('.card,.chips,.zoom,.modo,.palanca,.guia')) return; if (e.isPrimary) { pts.clear(); moved = 0; }
    pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); two = pts.size === 2 ? pair() : null;
  });
  area.addEventListener('pointermove', e => {
    const o = pts.get(e.pointerId); if (!o) return; const dx = e.clientX - o.x, dy = e.clientY - o.y; o.x = e.clientX; o.y = e.clientY; moved += Math.abs(dx) + Math.abs(dy);
    if (moved > 6) { onGrab(); if (!area.hasPointerCapture(e.pointerId)) area.setPointerCapture(e.pointerId); }
    if (pts.size === 2) { const n = pair(); zoom(two.d / n.d, n.x, n.y); pan(n.x - two.x, n.y - two.y); two = n; }
    else if (pts.size === 1) e.shiftKey || e.buttons === 2 ? pan(dx, dy) : rotate(-dx * .0055, -dy * .003);
  });
  for (const k of ['pointerup', 'pointercancel']) area.addEventListener(k, e => { pts.delete(e.pointerId); two = pts.size === 2 ? pair() : null; });
  area.addEventListener('click', e => { if (moved > 6 && !e.target.closest('.card,.chips,.zoom,.modo,.palanca,.guia')) e.stopPropagation(); else if (S.pie && e.target === canvas) { const r = canvas.getBoundingClientRect(); v.set((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2, .5).unproject(cam).sub(cam.position); { const h = Math.hypot(v.x, v.z), k = Math.min(v.y < 0 ? (S.pie.suelo() - cam.position.y) / v.y : 1e9, 12 / h); // arriba del horizonte: avanza hacia ese lado
      S.pie.toque(cam.position.x + v.x * k, cam.position.z + v.z * k); } } moved = 0; }, true); // arrastrar sobre un botón no lo abre
  // La rueda acerca; si ya no hay más que alejar, la página se desplaza normal
  area.addEventListener('wheel', e => { if (e.target.closest('.card,.chips')) return; const r = canvas.getBoundingClientRect(), d = clamp(e.deltaY * (e.deltaMode ? 16 : 1), -120, 120); if (zoom(Math.exp(d * .0022 * (e.ctrlKey ? 3 : 1)), e.clientX - r.left, e.clientY - r.top)) { e.preventDefault(); onGrab(); } }, { passive: false });
  area.addEventListener('contextmenu', e => e.preventDefault());
  for (const k of ['gesturestart', 'gesturechange']) area.addEventListener(k, e => e.preventDefault());
  area.addEventListener('touchmove', e => { if (e.touches.length > 1 && e.cancelable) e.preventDefault(); }, { passive: false });

  let seen = true, last = 0;
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) S.dirty = true; }).observe(canvas);
  // ¿un edificio tapa el punto? tapa: cajas [x0, x1, z0, z1, alto]
  const tapado = a => (zone.tapa || []).some(([x0, x1, z0, z1, h]) => {
    const c = cam.position; let lo = 0, hi = .97;
    for (const [p, q, m, n] of [[c.x, a[0], x0, x1], [c.z, a[2], z0, z1], [c.y, a[1], -1, h]]) { const d = q - p || 1e-6, u = (m - p) / d, w = (n - p) / d; lo = Math.max(lo, Math.min(u, w)); hi = Math.min(hi, Math.max(u, w)); }
    return lo < hi;
  });
  let puertas = null, aro = null; const automaticas = [];
  for (const PU of zone.pie?.puerta || []) { // puertas de la tienda (corrediza) y de las oficinas (abatible): se quita la fija del modelo y se ponen dos hojas que se abren al acercarse
    let abierta = 0;
    const fija = new T.Group(); fija.position.set(PU.x, 0, PU.z); fija.rotation.y = PU.giro; fija.updateMatrixWorld(); const inv = fija.matrixWorld.clone().invert(), A = new T.Vector3(), B = new T.Vector3(), M = new T.Matrix4(); let vid = null; glb.scene.updateMatrixWorld(true);
    glb.scene.traverse(o => {
      if (!o.isMesh) return; if (o.material.name.startsWith('vidrio')) { if (o.name.startsWith('vidrio')) vid = o; return; } if (o.material.userData.g !== 'plaza' || !/^(grafito|acero)$/.test(o.material.userData.n)) return;
      const g = o.geometry, p = g.attributes.position, x = g.index, keep = []; M.multiplyMatrices(inv, o.matrixWorld);
      for (let k = 0; k < x.count; k += 3) { A.set(0, 0, 0); for (let j = 0; j < 3; j++) A.add(B.fromBufferAttribute(p, x.getX(k + j)).applyMatrix4(M)); A.divideScalar(3); if (!(Math.abs(A.x) < PU.ancho / 2 - .09 && A.y > .24 && A.y < PU.alto + .05 && A.z > -.3 && A.z < .2)) keep.push(x.getX(k), x.getX(k + 1), x.getX(k + 2)); }
      if (keep.length < x.count) g.setIndex(keep);
    });
    const luna = vid.material, metal = new T.MeshStandardMaterial({ color: PU.marco || '#17191b', roughness: .45, metalness: .3, envMapIntensity: .6 }), rojo = PU.barra && new T.MeshStandardMaterial({ color: PU.barra, roughness: .4 }), jala = new T.MeshStandardMaterial({ color: '#b9bec2', roughness: .3, metalness: 1 }), base = .15, H = PU.alto, w = PU.ancho / 2, gira = PU.hojas === 'abatibles'; vid.visible = false;
    const vidrio = (a, x, an, z) => { const m = new T.Mesh(new T.PlaneGeometry(an, H), luna); m.position.set(x, base + H / 2, z); a.add(m); const n = new T.Mesh(m.geometry, luna); n.position.copy(m.position); n.rotation.y = Math.PI; a.add(n); };
    if (PU.lados) { const [iz, de] = PU.lados; vidrio(fija, -w - (iz - w) / 2, iz - w, -.12); vidrio(fija, w + (de - w) / 2, de - w, -.12); }
    const caja = (a, x, y, an, al, m = metal, z = .03, f = .05) => { const b = new T.Mesh(new T.BoxGeometry(an, al, f), m); b.position.set(x, y, z); a.add(b); };
    const hojas = [-1, 1].map(s => { const h = new T.Group(), c = s * w / 2; for (const q of [0, 1]) { caja(h, c + (q - .5) * (w - .06), base + H / 2, .06, H); caja(h, c, base + .05 + q * (H - .1), w, .1); } if (rojo) { caja(h, c, 1.15, w - .1, .13, rojo, .07, .03); caja(h, c, 1.15, w - .1, .13, rojo, -.01, .03); } else { caja(h, s * .11, 1.2, .03, .8, jala, .08, .03); caja(h, s * .11, 1.2, .03, .8, jala, -.02, .03); } vidrio(h, c, w - .1, .03); if (gira) { const e = new T.Group(); e.position.x = s * w; h.position.x = -s * w; e.add(h); fija.add(e); return e; } fija.add(h); return h; });
    scene.add(fija);
    automaticas.push((p, dt) => { const m = !p ? 0 : clamp((3.4 - Math.hypot(p.x - PU.x, p.z - PU.z)) / 1.4, 0, 1), a = abierta; abierta = dt ? a + (m - a) * (1 - Math.exp(-dt * 5)) : m; if (Math.abs(abierta - m) < .002) abierta = m; hojas.forEach((h, k) => { const s = k ? 1 : -1; if (gira) h.rotation.y = -s * abierta * 1.45; else h.position.x = s * abierta * (w - .08); }); return a !== abierta; });
  }
  if (automaticas.length) puertas = (p, dt) => automaticas.map(f => f(p, dt)).some(Boolean);
  const marca = q => { // aro en el piso: a dónde va a caminar
    if (!q) { if (aro?.visible) { aro.visible = false; S.dirty = true; } return; }
    if (!aro) { aro = new T.Mesh(new T.RingGeometry(.2, .3, 40), new T.MeshBasicMaterial({ color: '#d6007f', transparent: true, opacity: .9, depthWrite: false, toneMapped: false })); aro.rotation.x = -Math.PI / 2; aro.renderOrder = 4; scene.add(aro); }
    aro.position.set(q[0], q[2], q[1]); aro.visible = true;
  };
  const pie = f => { S.pie = f; cam.near = f ? .1 : E.cerca || .05; if (!f) { puertas?.(null); goTo('general'); S.t = 1; } touch(); S.dirty = true; };
  const api = { pie, marca, puertas, state: S, setNoche, goTo, rotate, zoom, pan, step, level, reset: () => { S.goal = orb(); S.now.th -= Math.round((S.now.th - S.goal.th) / TAU) * TAU; touch(); S.dirty = true; }, front: (a, n = zone.frente) => { if (tapado(a)) return false; if (!n[0] && !n[1]) return true; const dx = cam.position.x - a[0], dz = cam.position.z - a[2]; return dx * n[0] + dz * n[1] > (zone.angulo ?? .5) * Math.hypot(dx, dz); }, info: R.info, hold: () => R.setAnimationLoop(null),
    project: a => { v.set(...a).project(cam); return [(v.x + 1) / 2 * canvas.clientWidth, (1 - v.y) / 2 * canvas.clientHeight, v.z < 1]; } };
  touch(); resize(); step(0);
  R.setAnimationLoop(t => { const dt = Math.min(.05, (t - last) / 1000); last = t; if (seen && !document.hidden) step(dt); });
  return api;
}
