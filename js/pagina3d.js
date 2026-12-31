// Página de una zona en 3D: arma el visor, los botones de cada pieza y su ficha. Uso: <section class="stage" id="stage" data-zona="totem" data-alt="…">
import { ZONAS } from './zonas.js?v=c74a2e14';
const $ = id => document.getElementById(id), calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clave = $('stage').dataset.zona, alt = $('stage').dataset.alt, Z = ZONAS[clave], PIEZAS = Z.piezas;
$('stage').innerHTML = `
  <canvas id="scene" tabindex="0" role="img" aria-label="${alt} Usa las flechas para girar y las teclas más y menos para acercar o alejar."></canvas>
  <p class="load" id="load" role="status">Cargando…</p>
  <p class="tip" id="tip"></p>
  <div id="pins"></div>
  <div class="zoom" role="group" aria-label="Cámara"><button id="z-in" aria-label="Acercar"><svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg></button><button id="z-out" aria-label="Alejar"><svg viewBox="0 0 24 24"><path d="M5 12h14"/></svg></button><button id="z-reset" aria-label="Volver a la vista inicial"><svg viewBox="0 0 24 24"><path d="M4 11.5 12 5l8 6.5M6.5 10v9h11v-9"/></svg></button></div>
  <button class="modo" id="modo" hidden></button>
  ${Z.pie ? '<button class="modo andar" id="andar" hidden><svg viewBox="0 0 24 24"><circle cx="13" cy="4" r="2"/><path d="M13 8.5 10 14l3.5 2.5V22M10 14l-2 8M13 8.5l3 4 3 1M13 8.5 9 9.5 7.5 13"/></svg>Recorrer a pie</button>' : ''}
  <div class="chips" id="chips" role="group" aria-label="Piezas"></div>
  <article class="card" id="card" hidden aria-labelledby="c-n">
    <button class="x" id="c-x" aria-label="Cerrar detalles"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg></button>
    <h2 id="c-n" tabindex="-1"></h2><p id="c-d"></p><dl id="c-s"></dl><p class="src" id="c-m"></p>
    <button class="ver" id="c-v" hidden>Ver por dentro</button>
    <div class="nav"><button id="c-prev" aria-label="Pieza anterior"><svg viewBox="0 0 24 24"><path d="M15 5 8 12l7 7"/></svg></button><button id="c-next" aria-label="Pieza siguiente"><svg viewBox="0 0 24 24"><path d="m9 5 7 7-7 7"/></svg></button><a class="btn" id="c-q">${Z.pedir?.[0] ?? 'Cotizar esta pieza'}</a></div>
  </article>`;
const ICONO = { noche: '<svg viewBox="0 0 24 24"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5Z"/></svg>', dia: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.4M12 19.1v2.4M2.5 12h2.4M19.1 12h2.4M5.3 5.3 7 7M17 17l1.7 1.7M18.7 5.3 17 7M7 17l-1.7 1.7"/></svg>' };
const memo = { get: () => { try { return sessionStorage.getItem('modo'); } catch { return null; } }, set: v => { try { sessionStorage.setItem('modo', v); } catch {} } };
const q = new URLSearchParams(location.search); let noche = q.has('noche') || !q.has('dia') && memo.get() === 'noche';
const foto = k => `3d/${k}${noche ? '-noche' : ''}.jpg`;
const pagina = k => `${k}.html`, zonas = Object.entries(ZONAS);
$('zonas').innerHTML = zonas.map(([k, z]) => `<a href="${pagina(k)}"${k === clave ? ' aria-current="page"' : ''}>${z.nombre}</a>`).join('');
const otras = () => $('otras').innerHTML = zonas.filter(([k]) => k !== clave).map(([k, z]) => `<a href="${pagina(k)}" style="background-image:url(${foto(k)})"><span>${z.nombre}</span></a>`).join('');
otras(); if (noche) $('stage').style.backgroundImage = `url(${foto(clave)})`;
let api = null, cur = -1, back = null, dentro = false; const wide = matchMedia('(min-width:761px)');
$('pins').innerHTML = PIEZAS.map((p, i) => `<button data-i="${i}" tabindex="-1" aria-label="Ver detalles: ${p.n}"><i></i><span>${p.n}</span></button>`).join('');
$('chips').innerHTML = PIEZAS.map((p, i) => `<button data-i="${i}">${p.n}</button>`).join('');
const pins = [...$('pins').children];
const inset = () => { const c = $('card'), s = $('stage'); return wide.matches ? [Math.min(200, s.clientWidth * .15), 0] : [0, c.offsetHeight / 2 - 34]; };
const open = i => {
  const p = PIEZAS[cur = (i + PIEZAS.length) % PIEZAS.length];
  $('c-n').textContent = p.n; $('c-d').textContent = p.d; $('c-s').innerHTML = [...p.s, ...(noche && p.l ? [['De noche', p.l]] : [])].map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join(''); $('c-m').textContent = p.m ? `Manual Pemex Nivel 2, pág. ${p.m}` : Z.fuente;
  $('c-q').href = `index.html?pieza=${encodeURIComponent(Z.pedir?.[1] ?? p.n)}#contacto`;
  $('c-v').hidden = !(dentro && p.pie); $('card').hidden = false; $('card').scrollTop = 0; $('stage').classList.add('open'); api?.goTo(p.id, inset());
};
const close = () => { if (cur < 0) return; cur = -1; $('card').hidden = true; $('stage').classList.remove('open'); api?.goTo('general'); back?.focus({ preventScroll: true }); };
$('pins').onclick = $('chips').onclick = e => { const b = e.target.closest('button'); if (!b) return; back = $('chips').children[b.dataset.i]; open(+b.dataset.i); $('c-n').focus({ preventScroll: true }); };
$('c-x').onclick = close; $('c-prev').onclick = () => open(cur - 1); $('c-next').onclick = () => open(cur + 1);
addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
wide.onchange = () => { if (cur >= 0) open(cur); };
$('scene').onkeydown = e => { const k = { ArrowLeft: [-.1, 0], ArrowRight: [.1, 0], ArrowUp: [0, -.05], ArrowDown: [0, .05] }[e.key]; if (k && api) { e.preventDefault(); api.rotate(...k); used(); } if (api && '+=-'.includes(e.key)) { e.preventDefault(); near(e.key === '-' ? 1.3 : .77); } };
const rotulo = () => { $('modo').innerHTML = noche ? ICONO.dia + 'Ver de día' : ICONO.noche + 'Ver de noche'; };
$('modo').onclick = async () => {
  const b = $('modo'), st = $('stage').classList; if (!api || b.disabled) return; b.disabled = true; b.lastChild.textContent = 'Encendiendo…'; if (noche) b.lastChild.textContent = 'Cargando…';
  try {
    await api.setNoche(!noche, () => new Promise(r => { st.add('cambia'); setTimeout(r, calm ? 0 : 260); })); noche = !noche; memo.set(noche ? 'noche' : 'dia'); otras(); st.toggle('noche', noche);
    if (cur >= 0) { const p = PIEZAS[cur], h = $('card').scrollTop; open(cur); $('card').scrollTop = h; }
    rotulo();
  } catch (e) { console.error(e); b.lastChild.textContent = 'Sin conexión, reintentar'; }
  st.remove('cambia'); b.disabled = false;
};
const used = () => $('stage').classList.add('used'), near = f => { api?.zoom(f); used(); };
$('tip').textContent = matchMedia('(pointer:coarse)').matches ? 'Gira con un dedo, acerca con dos' : 'Arrastra para girar, usa la rueda para acercar';
$('z-in').onclick = () => near(.68); $('z-out').onclick = () => near(1.47); $('z-reset').onclick = () => { if (!api) return; if (cur >= 0) close(); else api.reset(); };
try {
  // si el teléfono se queda sin memoria, la página se abre otra vez en versión ligera; si aun así falla, lo dice
  const falla = m => { $('stage').classList.remove('on'); $('load').textContent = m; }, ligero = q.has('ligero');
  const { createZone } = await import('./visor3d.js?v=c74a2e14');
  api = globalThis.zona = await createZone($('scene'), Z, { reduced: calm, noche, ligero, onLost: () => { if (ligero) return falla('Tu teléfono no tiene memoria suficiente para el 3D'); q.set('ligero', ''); location.replace(`${location.pathname}?${q}`); }, onProgress: p => $('load').textContent = `Cargando ${Math.round(p * 100)} %`, onGrab: used, onFrame: a => {
    const l = a.level(), g = a.state.view === 'general'; $('z-in').disabled = l <= (g ? 0 : .5); $('z-out').disabled = l >= (g ? 1 : 1.25);
    if (a.state.view !== 'general' || a.state.pie) return; const W = $('scene').clientWidth, H = $('scene').clientHeight;
    pins.forEach((b, i) => { const [x, y, ok] = a.project(PIEZAS[i].at); b.style.transform = `translate(${x - 22}px,${y - 22}px)`; b.style.visibility = ok && a.front(PIEZAS[i].at, PIEZAS[i].f) && x > 16 && x < W - 16 && y > 96 && y < H - 84 ? '' : 'hidden'; });
  } });
  if (cur >= 0) open(cur);
  $('stage').classList.add('on'); $('stage').classList.toggle('noche', noche); rotulo(); $('modo').hidden = false;
  if (Z.pie) {
    const { crearRecorrido } = await import('./recorrido.js?v=c74a2e14'), r = globalThis.recorrido = crearRecorrido($('stage'), api, Z, { calm, onExit: () => $('andar').focus({ preventScroll: true }) });
    $('andar').hidden = false; $('andar').onclick = () => { if (cur >= 0) close(); r.entrar(); }; $('c-v').onclick = () => { const id = PIEZAS[cur].pie; close(); r.entrar(id); }; dentro = true; if (cur >= 0) open(cur); for (const a of document.querySelectorAll('[data-andar]')) a.onclick = e => { e.preventDefault(); scrollTo({ top: 0, behavior: calm ? 'auto' : 'smooth' }); $('andar').click(); };
    if (q.has('recorrido')) r.entrar(q.get('recorrido'));
  }
} catch (e) { console.error(e); $('load').textContent = navigator.onLine === false ? 'Sin conexión. Vuelve a cargar la página.' : 'No se pudo abrir el 3D. Vuelve a cargar la página.';  }
