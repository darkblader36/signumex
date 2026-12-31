// Recorrido a pie: cámara a la altura de los ojos. Guiado (camina solo por las paradas) o libre (palanca, teclas o tocar el piso).
// El camino, las paradas y los muros están en js/zonas.js, campo «pie».
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), TAU = Math.PI * 2, OJOS = 1.62, CUERPO = .4;
const giro = d => { d %= TAU; return d > Math.PI ? d - TAU : d < -Math.PI ? d + TAU : d; };

export function crearRecorrido(stage, api, zone, { calm = false, onExit = () => {} } = {}) {
  const Z = zone.pie, N = Z.camino, paradas = N.map((n, i) => n.t ? i : -1).filter(i => i >= 0), S = api.state;
  const coarse = matchMedia('(pointer:coarse)').matches;
  const ui = document.createElement('div'); ui.className = 'pie'; ui.hidden = true;
  ui.innerHTML = `<div class="palanca" id="palanca" aria-hidden="true"><i></i></div>
    <section class="guia" aria-label="Recorrido a pie"><div aria-live="polite"><p class="paso" id="g-n"></p><h2 id="g-t"></h2><p id="g-d"></p></div>
    <div class="mandos"><button id="g-p"></button><button id="g-s">Siguiente</button><button id="g-x">Salir</button></div></section>`;
  stage.append(ui); const $ = id => ui.querySelector('#' + id);

  const P = { x: 0, z: 0, y: OJOS, n: 0 }, L = { a: 0, p: 0 }, off = { a: 0, p: 0, t: 0 }, stick = { x: 0, y: 0 }, keys = new Set();
  let i = 0, libre = false, pausa = false, espera = 0, v = 0, destino = null, quieto = 0, fase = 0, sucio = true, visto = -1, corte = false;
  const dist = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), aNodo = n => ({ x: n.p[0], z: n.p[1] });
  // distancia de un punto a un muro [x0, z0, x1, z1, radio extra]
  const roce = (x, z, [a, b, c, d]) => { const ux = c - a, uz = d - b, k = clamp(((x - a) * ux + (z - b) * uz) / (ux * ux + uz * uz || 1), 0, 1), dx = x - a - ux * k, dz = z - b - uz * k; return [Math.hypot(dx, dz), dx, dz]; };
  const choca = q => { // empuja hacia afuera de los muros
    for (let r = 0; r < 3; r++) for (const m of P.n ? Z.altos : Z.muros) { const [h, dx, dz] = roce(q.x, q.z, m), R = CUERPO + (m[4] || 0); if (h < R && h > 1e-6) { q.x += dx / h * (R - h); q.z += dz / h * (R - h); } }
    q.x = clamp(q.x, Z.limite[0], Z.limite[1]); q.z = clamp(q.z, Z.limite[2], Z.limite[3]);
  };
  // escalera de dos tramos: x = [fondo, descanso, arranque], z = [tramo que llega arriba, centro, tramo que sale de abajo]. En el descanso se cambia de planta
  const enEscalera = () => { const e = Z.escalera; return !!e && P.x > e.x[0] - .3 && P.x < e.x[2] && P.z > e.z[0] - .1 && P.z < e.z[2] + .1; };
  const piso = () => {
    if (enEscalera()) { const e = Z.escalera, [a, b, c] = e.y, sube = P.z < e.z[1], k = clamp((P.x - e.x[1]) / (e.x[2] - e.x[1]), 0, 1); if (P.x < e.x[1]) P.n = sube ? 1 : 0; return sube ? b + (c - b) * k : b + (a - b) * k; }
    return P.n ? Z.escalera.y[2] : suelo();
  };
  const suelo = () => Z.interior(P.x, P.z) || Z.dentro?.(P.x, P.z) || Z.edificio.some(m => roce(P.x, P.z, m)[0] < 1.3) ? .15 : 0;
  const mirar = (n) => { const [x, y, z] = n.v; return { a: Math.atan2(x - P.x, z - P.z), p: Math.atan2(y - P.y, Math.hypot(x - P.x, z - P.z)) }; };

  const cartel = k => { // k: índice de parada, −1 = libre sin parada cerca
    if (k === visto) return; visto = k; const n = paradas[k];
    $('g-n').textContent = k < 0 ? 'Recorrido libre' : `${libre ? 'Recorrido libre · ' : ''}${k + 1} de ${paradas.length}`;
    $('g-t').textContent = k < 0 ? 'Camina por donde quieras' : N[n].t; $('g-d').textContent = k < 0 ? (coarse ? 'Usa la palanca o toca el piso para avanzar. Desliza para mirar.' : 'Camina con W A S D o las flechas, o haz clic en el piso. Arrastra para mirar.') : N[n].d;
  };
  const mandos = () => { $('g-p').textContent = libre ? 'Guiado' : pausa ? 'Continuar' : 'Pausa'; ui.classList.toggle('libre', libre); };
  const soltar = () => { if (libre) return; libre = true; pausa = false; L.a += off.a; L.p += off.p; off.a = off.p = 0; visto = -2; mandos(); };
  const poner = n => { const q = N[n]; P.x = q.p[0]; P.z = q.p[1]; P.n = q.n || 0; P.y = OJOS + piso(); i = n; v = 0; destino = null; const m = mirar(q.v ? q : { v: [N[n + 1].p[0], P.y, N[n + 1].p[1]] }); L.a = m.a; L.p = m.p; off.a = off.p = 0; if (q.t) espera = 0; sucio = true; };
  const fundido = async f => { if (corte) return; corte = true; stage.classList.add('cambia'); await new Promise(r => setTimeout(r, calm ? 0 : 260)); f(); S.dirty = true; stage.classList.remove('cambia'); corte = false; };

  const guiar = dt => {
    const n = N[i], q = aNodo(n), d = dist(P, q), alto = n.t && d < .06; let m;
    if (alto || calm) {
      v = 0; cartel(paradas.indexOf(i)); m = mirar(n); if (!pausa && !calm) espera += dt;
      if (espera > 3.5 + n.d.length * .05 && i < N.length - 1) { espera = 0; i++; if (N[i].salta) { const k = i; fundido(() => poner(k)); } }
    } else if (!pausa) {
      const din = Z.dentro?.(P.x, P.z), tope = din ? 1.5 : 2.3, meta = n.t ? Math.min(tope, .25 + d * 1.5) : tope; v += clamp(meta - v, -4 * dt, 2 * dt); const s = Math.min(v * dt, d); if (d > 0) { P.x += (q.x - P.x) / d * s; P.z += (q.z - P.z) / d * s; }
      if (!n.t && dist(P, q) < (din ? .15 : .35)) i++;
      // al caminar mira hacia adelante; al llegar, voltea a la parada
      m = n.t && d < 3 ? mirar(n) : (() => { const f = d < 2.2 && !n.t && N[i + 1] ? aNodo(N[Math.min(i + 1, N.length - 1)]) : q; return { a: Math.atan2(f.x - P.x, f.z - P.z), p: -.03 }; })();
    } else { v = 0; m = L; }
    const k = 1 - Math.exp(-dt * 2.6), da = giro(m.a - L.a); L.a += clamp(da * k, -1.5 * dt, 1.5 * dt); L.p += (m.p - L.p) * k; if (calm) { L.a = m.a; L.p = m.p; }
    if (performance.now() - off.t > 2500) { off.a *= 1 - k; off.p *= 1 - k; }
    return v;
  };
  const andar = dt => {
    let f = -stick.y, l = stick.x; const h = (...c) => c.some(k => keys.has(k)); if (h('w', 'arrowup')) f++; if (h('s', 'arrowdown')) f--; if (h('a')) l--; if (h('d')) l++;
    if (h('arrowleft')) { L.a += 1.7 * dt; sucio = true; } if (h('arrowright')) { L.a -= 1.7 * dt; sucio = true; }
    let dx = 0, dz = 0, r = Math.min(1, Math.hypot(f, l));
    if (r > .06) { destino = null; const s = Math.sin(L.a), c = Math.cos(L.a), g = Math.hypot(f, l); dx = (s * f - c * l) / g * r; dz = (c * f + s * l) / g * r; }
    else if (destino) { const d = dist(P, destino); if (d < .15 || quieto > .5) { destino = null; r = 0; } else { r = Math.min(1, d); dx = (destino.x - P.x) / d * r; dz = (destino.z - P.z) / d * r; } } else r = 0;
    v += clamp((r ? (h('shift') ? 4.4 : 2.4) : 0) - v, -9 * dt, 6 * dt); if (!r) { if (v < .05) v = 0; return v = 0; }
    const q = { x: P.x, z: P.z }, s = Math.max(1, Math.ceil(v * dt / .15)); for (let k = 0; k < s; k++) { q.x += dx * v * dt / s; q.z += dz * v * dt / s; choca(q); }
    if (performance.now() - off.t > 900) L.p *= Math.exp(-dt * 1.6); // al caminar, la vista vuelve al horizonte
    const w = dist(P, q); quieto = w < v * r * dt * .25 ? quieto + dt : 0; P.x = q.x; P.z = q.z; return w / dt;
  };
  // la llama el visor en cada cuadro; null = nada cambió
  const paso = dt => {
    if (corte) return null; const antes = P.x + P.z * 3 + L.a * 5 + L.p * 7 + off.a + off.p; dt = Math.max(dt, 1e-4); const w = libre ? andar(dt) : guiar(dt);
    if (libre) { let k = -1, m = 3.2; paradas.forEach((n, j) => { if ((N[n].n || 0) !== P.n) return; const d = dist(P, aNodo(N[n])); if (d < m) { m = d; k = j; } }); cartel(k); }
    const y = OJOS + piso(), dy = y - P.y; P.y += dy * (1 - Math.exp(-dt * 9)); fase += w * dt * 4.2;
    const abre = api.puertas?.(P, dt); api.marca(destino && [destino.x, destino.z, y - OJOS + .04]);
    if (!sucio && !abre && Math.abs(dy) < .002 && antes === P.x + P.z * 3 + L.a * 5 + L.p * 7 + off.a + off.p) return null; sucio = false;
    const a = L.a + off.a, p = clamp(L.p + off.p, -1.1, 1.1), b = calm ? 0 : Math.sin(fase) * .018 * Math.min(1, w / 2);
    return { p: [P.x, P.y + b, P.z], t: [P.x + Math.sin(a) * Math.cos(p), P.y + b + Math.sin(p), P.z + Math.cos(a) * Math.cos(p)] };
  };
  paso.gira = (y, p) => { const o = libre ? L : off; o.a -= y * .8; o.p = clamp(o.p - p, -1.1, 1.1); off.t = performance.now(); sucio = true; };
  paso.suelo = piso;
  paso.toque = (x, z) => { if (dist(P, { x, z }) > 32) return; soltar(); destino = { x, z }; quieto = 0; };

  /* ---------- controles ---------- */
  const pal = $('palanca'), bola = pal.firstChild; let id = null;
  const mover = e => { const r = pal.getBoundingClientRect(), R = r.width / 2; let x = (e.clientX - r.left - R) / R, y = (e.clientY - r.top - R) / R; const h = Math.hypot(x, y); if (h > 1) { x /= h; y /= h; } stick.x = x; stick.y = y; bola.style.transform = `translate(${x * R * .55}px,${y * R * .55}px)`; };
  pal.addEventListener('pointerdown', e => { id = e.pointerId; pal.setPointerCapture(id); soltar(); mover(e); e.preventDefault(); });
  pal.addEventListener('pointermove', e => { if (e.pointerId === id) mover(e); });
  for (const k of ['pointerup', 'pointercancel']) pal.addEventListener(k, () => { id = null; stick.x = stick.y = 0; bola.style.transform = ''; });
  const TECLAS = /^(w|a|s|d|shift|arrow(up|down|left|right))$/;
  const baja = e => { const k = e.key.toLowerCase(); if (!S.pie || e.ctrlKey || e.metaKey || e.altKey || /^(input|textarea|select)$/i.test(e.target.tagName)) return; if (k === 'escape') return salir(); if (!TECLAS.test(k)) return; if (k !== 'shift') { soltar(); e.preventDefault(); e.stopImmediatePropagation(); } keys.add(k); };
  addEventListener('keydown', baja, true); addEventListener('keyup', e => keys.delete(e.key.toLowerCase())); addEventListener('blur', () => keys.clear());
  $('g-p').onclick = () => {
    if (libre) { const n = paradas.find(k => k >= i) ?? 0; return fundido(() => { libre = false; poner(n); visto = -2; mandos(); }); }
    pausa = !pausa; mandos();
  };
  $('g-s').onclick = () => { // en una parada: camina a la siguiente; caminando: llega de una vez
    const k = visto >= 0 && !libre && N[i].t && dist(P, aNodo(N[i])) < .1; let n = paradas.find(j => k ? j > i : j >= i); if (n === undefined) n = paradas[0];
    if (k && n > i && !calm && !pausa && !N[i + 1].salta) { espera = 0; i++; return; }
    fundido(() => { libre = false; pausa = false; poner(n); visto = -2; mandos(); });
  };
  const entrar = id => fundido(() => { libre = false; pausa = false; visto = -2; poner(Math.max(0, N.findIndex(n => id && n.id === id))); ui.hidden = false; stage.classList.add('a-pie', 'used'); api.pie(paso); mandos(); });
  const salir = () => fundido(() => { ui.hidden = true; stage.classList.remove('a-pie'); keys.clear(); api.marca(null); api.pie(null); onExit(); });
  $('g-x').onclick = () => salir();
  return { entrar, salir, P, L, estado: () => ({ i, libre, pausa, v, x: P.x, z: P.z, y: P.y, n: P.n, parada: visto }), ir: k => { libre = false; pausa = true; poner(paradas[k]); visto = -2; cartel(k); mandos(); S.dirty = true; }, muros: Z.muros };
}
