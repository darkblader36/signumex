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
const RANGE = 12; // luz máxima guardada en los mapas (raíz cuadrada, 8 bits)
const ease = x => x < .5 ? 4 * x ** 3 : 1 - ((-2 * x + 2) ** 3) / 2, clamp = (v, a, b) => Math.min(b, Math.max(a, v));

export async function createZone(canvas, zone, { reduced = false, onProgress = () => {}, onFrame = () => {}, onGrab = () => {} } = {}) {
  const VIEWS = { general: zone.general }; for (const k of zone.piezas) VIEWS[k.id] = k;
  const E = ESCENAS[zone.escena], plano = /^(piso|patio|calle)$/;
  const small = matchMedia('(max-width:700px)').matches, base = new URL('../3d/', import.meta.url).href;
  const R = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.5;
  if (E.jardin) { R.toneMapping = T.NeutralToneMapping; R.toneMappingExposure = 1; } // al sol, este tono conserva los colores de marca
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(40, 1, .05, 400), aniso = Math.min(8, R.capabilities.getMaxAnisotropy());
  const man = new T.LoadingManager(); man.onProgress = (_, n, t) => onProgress(n / t);
  const tl = new T.TextureLoader(man), tex = async (f, srgb, rep) => { const t = await tl.loadAsync(base + f); t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.anisotropy = aniso; if (rep) t.wrapS = t.wrapT = T.RepeatWrapping; return t; };
  const lm = async ([g, f]) => { const t = await tex(f + '.webp'); t.flipY = false; t.channel = 1; if (!plano.test(g)) { t.generateMipmaps = false; t.minFilter = T.LinearFilter; } return [g, t]; };
  const gl = new GLTFLoader(man).setMeshoptDecoder(MeshoptDecoder);
  const [glb, extra, sombra, pano, sky, piso, pisoN, conc, pasto, grava, luces] = await Promise.all([
    gl.loadAsync(base + E.glb), E.extra && gl.loadAsync(base + E.extra), E.sombra && tex(E.sombra[0]), new HDRLoader(man).loadAsync(base + E.hdr),
    tex('cielo.jpg', true), tex('piso.jpg', true, 1), tex('piso-n.jpg', false, 1), tex('concreto.jpg', true, 1), E.jardin && tex('pasto.jpg', true, 1), E.jardin && tex('grava.jpg', true, 1), Promise.all(Object.entries(E.luz).map(lm)),
  ]);
  const maps = Object.fromEntries(luces), metros = (t, m) => { const c = t.clone(); c.repeat.set(1 / m, 1 / m); c.needsUpdate = true; return c; };
  piso.flipY = pisoN.flipY = conc.flipY = false;
  pano.mapping = sky.mapping = T.EquirectangularReflectionMapping;
  scene.background = sky; scene.backgroundRotation.y = scene.environmentRotation.y = 0; scene.backgroundIntensity = 1.35;
  const pm = new T.PMREMGenerator(R); scene.environment = pm.fromEquirectangular(pano).texture; pano.dispose();

  // La luz difusa viene del mapa; el entorno solo aporta reflejos, atenuados donde hay sombra
  const patch = (m, lejos) => { m.onBeforeCompile = s => {
    if (lejos) { // el suelo se funde con el paisaje a lo lejos
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vSuelo;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvSuelo = ( modelMatrix * vec4( position, 1. ) ).xz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vSuelo;').replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.a *= 1. - smoothstep( 46., 74., distance( vSuelo, vec2( 4., 2. ) ) );');
    }
    s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', T.ShaderChunk.lights_fragment_maps
      .replace(/vec3 lightMapIrradiance = [^;]+;/, `vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapTexel.rgb * ${(RANGE * Math.PI).toFixed(3)};`)
      .replace('irradiance += getIBLIrradiance( geometryNormal );', '')
      .replace('radiance += iblRadiance;', 'radiance += iblRadiance; { float lz = dot( lightMapTexel.rgb * lightMapTexel.rgb, vec3( .33 ) ) * ' + RANGE.toFixed(1) + '; radiance *= smoothstep( -.02, .22, lz ) * .92 + .08; }'));
  }; m.customProgramCacheKey = () => lejos ? 'lejos' : 'cerca'; return m; };
  if (extra) glb.scene.add(extra.scene);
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
        const lejos = k === 'calle'; m.lightMap = maps[k]; patch(m, lejos); if (lejos) m.transparent = true;
        if (n === 'piso' || n === 'patio') { m.color.set('#fff'); m.map = piso; m.normalMap = pisoN; m.normalScale.set(.6, .6); m.roughness = .62; }
        if (n === 'concreto' || n === 'banqueta') m.map = conc;
        if (n === 'asfalto') { m.map = metros(piso, 2.4); m.normalMap = metros(pisoN, 2.4); m.normalScale.set(.8, .8); m.color.set('#6c6d70'); m.roughness = .8; }
        if (n === 'pasto') { m.map = metros(pasto, 3.1); m.color.set('#cfe0a8'); } if (n === 'grava') { m.map = metros(grava, 1.1); m.color.set('#fff'); } if (n === 'agave') m.side = T.DoubleSide;
        if (n === 'lampara' || n === 'luztienda') { m.emissiveIntensity = 3; } if (n === 'led') { m.emissive.set('#12e05a'); m.emissiveIntensity = .75; }
      }
      if (n === 'pintura') m.color.set('#cdd0d1'); // blanco del camión, sin quemarse al sol
      if (E.jardin) m.emissiveIntensity *= { tabletas: .25, rojoluz: .15, acrilico: .3 }[n] ?? 1;
      for (const t of [m.map, m.emissiveMap]) if (t) t.anisotropy = aniso;
      done.set(id, m);
    }
    o.material = done.get(id); if (k === 'rotulo') { o.renderOrder = 2; o.material.transparent = true; o.material.depthWrite = false; }
  });
  scene.add(glb.scene);
  if (sombra) { // sombra calculada del camión, encima del pavimento
    const [, w, d, x, z] = E.sombra, s = new T.Mesh(new T.PlaneGeometry(w, d), new T.MeshBasicMaterial({ color: 0, alphaMap: sombra, transparent: true, depthWrite: false, toneMapped: false }));
    s.rotation.x = -Math.PI / 2; s.position.set(x, .012, z); s.renderOrder = 1; scene.add(s);
  }

  /* ---------- cámara ----------
     General: gira 360° alrededor de la isla. La distancia va de una elipse pegada a la isla (acercamiento)
     a otra que cabe entre las islas vecinas y la tienda (alejamiento), así nunca atraviesa nada.
     Ficha: cámara fija de cada pieza, con giro corto y acercamiento. */
  const G = zone.general, NEAR = zone.cerca, FAR = zone.lejos, C = zone.centro || [0, 0], RODEO = zone.rodeo, PAN = zone.mover, YL = zone.altura, PH = zone.inclina, TAU = Math.PI * 2;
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
      if (zone.techos) { const [z0, z1, y] = zone.techos, k = T.MathUtils.smoothstep(-live.p.z, -z0, -z1); live.p.y = Math.max(live.p.y, y * k); } // por atrás pasa sobre la tienda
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
    if (S.t >= 1 && !S.dirty && !moving) return false; S.dirty = false; S.t = Math.min(1, S.t + dt / 1.5);
    aim(); travel(S.t < 1 ? ease(S.t) : 1); if (S.t >= 1) pose.p.copy(live.p);
    place(); R.render(scene, cam); onFrame(api); return true;
  };
  const resize = () => { const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return; R.setPixelRatio(Math.min(devicePixelRatio, small ? 1.75 : 2)); R.setSize(w, h, false); cam.aspect = w / h; S.dirty = true; };
  new ResizeObserver(resize).observe(canvas);

  /* ---------- gestos ---------- */
  const area = canvas.parentElement; // incluye los botones encimados: un dedo puede caer sobre uno de ellos
  const level = () => S.view === 'general' ? S.goal.z : S.d.z;
  // Con la vista alejada, el dedo en vertical desplaza la página; ya acercado, mueve la cámara
  const touch = () => { area.style.touchAction = level() > .93 ? 'pan-y' : 'none'; };
  const rotate = (y, p) => {
    if (S.view === 'general') { S.goal.th += y; S.goal.ph = clamp(S.goal.ph + p, PH[0], PH[1]); }
    else { S.d.th = clamp(S.d.th + y, -.6, .6); S.d.ph = clamp(S.d.ph + p, -.35, .2); } S.dirty = true;
  };
  const pan = (dx, dy) => { // en pixeles, a la distancia del punto de mira
    if (S.view !== 'general') return; const k = 2 * pose.p.distanceTo(pose.t) * Math.tan(T.MathUtils.degToRad(cam.fov) / 2) / canvas.clientHeight, t = S.goal.t;
    t.x = clamp(t.x - dx * k * Math.cos(S.now.th), ...PAN.x); t.z = clamp(t.z + dx * k * Math.sin(S.now.th), ...PAN.z); t.y = clamp(t.y + dy * k, ...PAN.y); S.dirty = true;
  };
  // f < 1 acerca. (x, y): punto del lienzo que debe quedar en su lugar
  const zoom = (f, x = canvas.clientWidth / 2, y = canvas.clientHeight / 2) => {
    const was = level(), u = Math.log(f);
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
    if (e.target.closest('.card,.chips,.zoom')) return; if (e.isPrimary) { pts.clear(); moved = 0; }
    pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); two = pts.size === 2 ? pair() : null;
  });
  area.addEventListener('pointermove', e => {
    const o = pts.get(e.pointerId); if (!o) return; const dx = e.clientX - o.x, dy = e.clientY - o.y; o.x = e.clientX; o.y = e.clientY; moved += Math.abs(dx) + Math.abs(dy);
    if (moved > 6) { onGrab(); if (!area.hasPointerCapture(e.pointerId)) area.setPointerCapture(e.pointerId); }
    if (pts.size === 2) { const n = pair(); zoom(two.d / n.d, n.x, n.y); pan(n.x - two.x, n.y - two.y); two = n; }
    else if (pts.size === 1) e.shiftKey || e.buttons === 2 ? pan(dx, dy) : rotate(-dx * .0055, -dy * .003);
  });
  for (const k of ['pointerup', 'pointercancel']) area.addEventListener(k, e => { pts.delete(e.pointerId); two = pts.size === 2 ? pair() : null; });
  area.addEventListener('click', e => { if (moved > 6 && !e.target.closest('.card,.chips,.zoom')) e.stopPropagation(); moved = 0; }, true); // arrastrar sobre un botón no lo abre
  // La rueda acerca; si ya no hay más que alejar, la página se desplaza normal
  area.addEventListener('wheel', e => { if (e.target.closest('.card,.chips')) return; const r = canvas.getBoundingClientRect(), d = clamp(e.deltaY * (e.deltaMode ? 16 : 1), -120, 120); if (zoom(Math.exp(d * .0022 * (e.ctrlKey ? 3 : 1)), e.clientX - r.left, e.clientY - r.top)) { e.preventDefault(); onGrab(); } }, { passive: false });
  area.addEventListener('contextmenu', e => e.preventDefault());
  for (const k of ['gesturestart', 'gesturechange']) area.addEventListener(k, e => e.preventDefault());
  area.addEventListener('touchmove', e => { if (e.touches.length > 1 && e.cancelable) e.preventDefault(); }, { passive: false });

  let seen = true, last = 0;
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) S.dirty = true; }).observe(canvas);
  const api = { state: S, goTo, rotate, zoom, pan, step, level, reset: () => { S.goal = orb(); S.now.th -= Math.round((S.now.th - S.goal.th) / TAU) * TAU; touch(); S.dirty = true; }, front: (a, n = zone.frente) => { const dx = cam.position.x - a[0], dz = cam.position.z - a[2]; return dx * n[0] + dz * n[1] > (zone.angulo ?? .5) * Math.hypot(dx, dz); }, info: R.info, hold: () => R.setAnimationLoop(null),
    project: a => { v.set(...a).project(cam); return [(v.x + 1) / 2 * canvas.clientWidth, (1 - v.y) / 2 * canvas.clientHeight, v.z < 1]; } };
  touch(); resize(); step(0);
  R.setAnimationLoop(t => { const dt = Math.min(.05, (t - last) / 1000); last = t; if (seen && !document.hidden) step(dt); });
  return api;
}
