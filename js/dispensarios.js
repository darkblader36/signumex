// Zona de dispensarios realista: luz y sombras calculadas en Blender (tools/realista) y guardadas en texturas
import * as T from 'three';
import { GLTFLoader } from '../vendor/GLTFLoader.js';
import { HDRLoader } from '../vendor/HDRLoader.js';
import { MeshoptDecoder } from '../vendor/meshopt_decoder.module.js';

import { PIEZAS } from './piezas.js';
export const VIEWS = { general: { p: [6.0, 1.8, 3.1], t: [.2, 1.62, .1], h: 60 } };
for (const k of PIEZAS) VIEWS[k.id] = k;
const RANGE = 12; // luz máxima guardada en los mapas (raíz cuadrada, 8 bits)
const ease = x => x < .5 ? 4 * x ** 3 : 1 - ((-2 * x + 2) ** 3) / 2, clamp = (v, a, b) => Math.min(b, Math.max(a, v));

export async function createForecourt(canvas, { reduced = false, onProgress = () => {}, onFrame = () => {} } = {}) {
  const small = matchMedia('(max-width:700px)').matches, base = new URL('../3d/', import.meta.url).href;
  const R = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.5;
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(40, 1, .05, 400), aniso = Math.min(8, R.capabilities.getMaxAnisotropy());
  const man = new T.LoadingManager(); man.onProgress = (_, n, t) => onProgress(n / t);
  const tl = new T.TextureLoader(man), tex = async (f, srgb, rep) => { const t = await tl.loadAsync(base + f); t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.anisotropy = aniso; if (rep) t.wrapS = t.wrapT = T.RepeatWrapping; return t; };
  const lm = async g => { const t = await tex(`luz-${g}.webp`); t.flipY = false; t.channel = 1; if (g !== 'piso') { t.generateMipmaps = false; t.minFilter = T.LinearFilter; } return t; };
  const [glb, pano, sky, li, lt, ls, lp, piso, pisoN, conc] = await Promise.all([
    new GLTFLoader(man).setMeshoptDecoder(MeshoptDecoder).loadAsync(base + 'dispensarios.glb'), new HDRLoader(man).loadAsync(base + 'reflejos.hdr'),
    tex('cielo.jpg', true), lm('isla'), lm('techo'), lm('tienda'), lm('piso'), tex('piso.jpg', true, 1), tex('piso-n.jpg', false, 1), tex('concreto.jpg', true, 1),
  ]);
  piso.flipY = pisoN.flipY = conc.flipY = false;
  pano.mapping = sky.mapping = T.EquirectangularReflectionMapping;
  scene.background = sky; scene.backgroundRotation.y = scene.environmentRotation.y = 0; scene.backgroundIntensity = 1.35;
  const pm = new T.PMREMGenerator(R); scene.environment = pm.fromEquirectangular(pano).texture; pano.dispose();

  // La luz difusa viene del mapa; el entorno solo aporta reflejos, atenuados donde hay sombra
  const patch = m => { m.onBeforeCompile = s => {
    s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', T.ShaderChunk.lights_fragment_maps
      .replace(/vec3 lightMapIrradiance = [^;]+;/, `vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapTexel.rgb * ${(RANGE * Math.PI).toFixed(3)};`)
      .replace('irradiance += getIBLIrradiance( geometryNormal );', '')
      .replace('radiance += iblRadiance;', 'radiance += iblRadiance; { float lz = dot( lightMapTexel.rgb * lightMapTexel.rgb, vec3( .33 ) ) * ' + RANGE.toFixed(1) + '; radiance *= smoothstep( -.02, .22, lz ) * .92 + .08; }'));
  }; return m; };
  const maps = { isla: li, techo: lt, tienda: ls, piso: lp }, done = new Map();
  glb.scene.traverse(o => {
    if (!o.isMesh) return; let g = o; while (g && !/^(isla|techo|tienda|piso|vidrio)/.test(g.name)) g = g.parent; const k = g ? g.name.match(/^[a-z]+/)[0] : 'isla', src = o.material, id = k + src.name;
    if (!done.has(id)) {
      const m = src.clone(); m.side = T.FrontSide;
      if (src.name === 'vidrio') { m.transparent = true; m.opacity = .22; m.roughness = .02; m.envMapIntensity = 1.6; m.depthWrite = false; }
      else {
        m.lightMap = maps[k]; patch(m);
        if (src.name === 'piso') { m.map = piso; m.normalMap = pisoN; m.normalScale.set(.6, .6); m.roughness = .62; }
        if (src.name === 'concreto') m.map = conc;
        if (src.name === 'lampara' || src.name === 'luztienda') { m.emissiveIntensity = 3; } if (src.name === 'led') { m.emissive.set('#12e05a'); m.emissiveIntensity = .75; }
      }
      for (const t of [m.map, m.emissiveMap]) if (t) t.anisotropy = aniso;
      done.set(id, m);
    }
    o.material = done.get(id);
  });
  scene.add(glb.scene);

  const S = { view: 'general', t: 1, yaw: 0, pitch: 0, dirty: true, inset: [0, 0] };
  const cur = { p: new T.Vector3(...VIEWS.general.p), t: new T.Vector3(...VIEWS.general.t), h: 60, x: 0, y: 0 }, from = { p: new T.Vector3(), t: new T.Vector3(), h: 50, x: 0, y: 0 }, sph = new T.Spherical(), v = new T.Vector3();
  const orbit = () => { v.copy(cur.p).sub(cur.t); sph.setFromVector3(v); sph.theta += S.yaw; sph.phi = clamp(sph.phi + S.pitch, .9, 1.62); return v.setFromSpherical(sph).add(cur.t); };
  const place = () => {
    const as = cam.aspect, tan = Math.tan(T.MathUtils.degToRad(cur.h) / 2);
    cam.fov = clamp(T.MathUtils.radToDeg(2 * Math.atan(tan / Math.max(as, .72))), 24, 62); orbit(); v.y = Math.max(.5, v.y); cam.position.copy(v); cam.lookAt(cur.t);
    const w = canvas.clientWidth, H = canvas.clientHeight; cam.setViewOffset(w, H, cur.x, cur.y, w, H);
  };
  const goTo = (k, inset = [0, 0]) => { from.x = cur.x; from.y = cur.y; S.inset = inset; from.p.copy(orbit()); from.t.copy(cur.t); from.h = cur.h; S.yaw = S.pitch = 0; S.view = k; S.t = reduced ? 1 : 0; S.dirty = true; };
  const step = dt => {
    if (S.t >= 1 && !S.dirty) return false; S.dirty = false; S.t = Math.min(1, S.t + dt / 1.5);
    const q = VIEWS[S.view], e = ease(S.t);
    if (S.t < 1) { cur.p.lerpVectors(from.p, v.set(...q.p), e); cur.t.lerpVectors(from.t, v.set(...q.t), e); cur.h = from.h + (q.h - from.h) * e; cur.x = from.x + (S.inset[0] - from.x) * e; cur.y = from.y + (S.inset[1] - from.y) * e; } else { cur.p.set(...q.p); cur.t.set(...q.t); cur.h = q.h; [cur.x, cur.y] = S.inset; }
    place(); R.render(scene, cam); onFrame(api); return true;
  };
  const resize = () => { const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return; R.setPixelRatio(Math.min(devicePixelRatio, small ? 1.75 : 2)); R.setSize(w, h, false); cam.aspect = w / h; S.dirty = true; };
  new ResizeObserver(resize).observe(canvas);
  let drag = null, seen = true, last = 0; canvas.style.touchAction = 'pan-y';
  const rotate = (y, p) => { const m = S.view === 'general' ? .75 : .5; S.yaw = clamp(S.yaw + y, -m, m); S.pitch = clamp(S.pitch + p, -.3, .2); S.dirty = true; };
  canvas.addEventListener('pointerdown', e => { drag = [e.clientX, e.clientY]; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener('pointermove', e => { if (!drag) return; rotate((drag[0] - e.clientX) * .004, (drag[1] - e.clientY) * .0025); drag = [e.clientX, e.clientY]; });
  for (const k of ['pointerup', 'pointercancel']) canvas.addEventListener(k, () => drag = null);
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) S.dirty = true; }).observe(canvas);
  const api = { state: S, goTo, rotate, step, info: R.info, hold: () => R.setAnimationLoop(null),
    project: a => { v.set(...a).project(cam); return [(v.x + 1) / 2 * canvas.clientWidth, (1 - v.y) / 2 * canvas.clientHeight, v.z < 1]; } };
  resize(); step(0);
  R.setAnimationLoop(t => { const dt = Math.min(.05, (t - last) / 1000); last = t; if (seen && !document.hidden) step(dt); });
  return api;
}
