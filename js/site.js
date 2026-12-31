// Interfaz del sitio. El contenido editable está en estas listas.
const C = ['--c:#00a7d8;--t:#0c1a20', '--c:#d6008f;--t:#fff', '--c:#ffe11a;--t:#282828', '--c:#282828;--t:#fff'];
const ico = d => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
const I = {
  general: 'M3 8h18v3H3zM6 11v9M18 11v9M10 20v-6h4v6', totem: 'M7 21V4l10 3v14M10 11h4M10 15h4', faldon: 'M2 7h20l-2 6H4L2 7ZM7 13v7M17 13v7',
  dispensario: 'M5 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16M3 21h14M8 7h4M15 9l4 2v6a1.5 1.5 0 0 1-3 0', senales: 'M4 4h16v11H4zM12 15v6M8 9.5h7M13 7l2.5 2.5L13 12',
  estructura: 'M3 8 12 4l9 4H3ZM3 8l4.5 4L12 8l4.500 4L21 8M3 12h18M6 12v8M18 12v8', autotanque: 'M2 7h12v9H2zM14 10h4l4 3v3h-8M6 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4ZM18 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4Z',
  tabletas: 'M3 5h18v6H3zM3 14h18v6H3zM12 5v6M12 14v6', letras: 'M5 20 11 4h2l6 16M8 14h8',
};
const stops = [
  { id: 'general', c: 3, name: 'Tu estación', text: 'Toca una parte para acercarte y ver qué hacemos ahí.' },
  { id: 'totem', c: 1, name: 'Tótem', at: [16.6, 9.4, 5.3], text: 'Lo primero que ve tu cliente. Hacemos la estructura, las lonas y las tabletas de precio.' },
  { id: 'faldon', c: 2, name: 'Faldón y letras 3D', at: [-3.6, 5.8, 6.6], text: 'Paneles de aluminio y letras con luz interior que se leen de día y de noche.' },
  { id: 'dispensario', c: 0, name: 'Dispensarios', at: [.4, 2.6, 1.35], text: 'Vestimos cada bomba: copete, carátulas de producto y tapa con la gota águila.' },
  { id: 'senales', c: 1, name: 'Señalamientos', at: [11.6, 2.7, 3.4], text: 'Seguridad, servicios y directorio, con los pictogramas del manual de Pemex.' },
  { id: 'estructura', c: 3, name: 'Construcción', at: [1, 4.6, -9], text: 'Quitamos los recubrimientos para que veas la obra: columnas, techumbre y edificio.' },
  { id: 'autotanque', c: 2, name: 'Logistics', at: [-17.6, 3.9, 1.5], text: 'Nuestra pipa lleva combustible Pemex a otras gasolineras.' },
];
const pieces = [['Tótem', 'totem', 0, 'totem'], ['Tabletas', 'tabletas', 1, 'totem'], ['Letras 3D', 'letras', 3, 'faldon'], ['Faldón', 'faldon', 2, 'faldon'], ['Dispensarios', 'dispensario', 3, 'dispensario'], ['Señalamientos', 'senales', 0, 'senales']];
const projects = [
  ['general-noche', 'Remodelación a Nivel 2', 'Tótem, faldón, dispensarios y señalamientos'], ['estructura', 'Estación nueva', 'Estructura, techumbre y edificio'],
  ['dispensario', 'Vestido de dispensarios', 'Copetes, carátulas y tapas'], ['faldon', 'Faldón y letras 3D', 'Panel de aluminio e iluminación'], ['senales', 'Señalización de islas', 'Seguridad, servicios y directorio'],
];

const $ = id => document.getElementById(id), calm = matchMedia('(prefers-reduced-motion: reduce)').matches, swipe = matchMedia('(max-width:960px)'), smooth = calm ? 'auto' : 'smooth';
let api = null, cur = 0, wait = 0, mute = 0;
$('deck').innerHTML = stops.map((s, i) => `<button data-i="${i}" style="${C[s.c]}"><span class="hx">${ico(I[s.id])}</span><span><b>${s.name}</b><small>${s.text}</small></span></button>`).join('');
$('pins').innerHTML = stops.map((s, i) => s.at ? `<button data-i="${i}" style="${C[s.c]}" aria-label="Ver ${s.name}"><i></i></button>` : '').join('');
$('comb').innerHTML = pieces.map(([n, i, c, go]) => `<button data-go="${go}" style="${C[c]}">${ico(I[i])}${n}</button>`).join('');
$('rail').innerHTML = projects.map(([i, t, d]) => `<article><img src="${globalThis.PACK?.[i + '.jpg'] || `img/${i}.jpg`}" alt="${t}, imagen 3D de ejemplo" loading="lazy"><h3>${t}</h3><p>${d}</p></article>`).join('');
const cards = [...$('deck').children], pins = [...$('pins').children];

const show = (i, slide = true) => {
  cur = i; cards.forEach((b, k) => b.setAttribute('aria-current', k === i));
  $('stage').classList.toggle('touring', i > 0); api?.goTo(stops[i].id);
  if (slide && swipe.matches) { mute = Date.now() + 700; $('deck').scrollTo({ left: cards[i].offsetLeft - ($('deck').clientWidth - cards[i].offsetWidth) / 2, behavior: smooth }); }
};
$('deck').onclick = $('pins').onclick = e => { const b = e.target.closest('button'); if (b) show(+b.dataset.i === cur ? 0 : +b.dataset.i); };
// En celular, deslizar las tarjetas mueve la cámara
$('deck').addEventListener('scroll', () => { if (!swipe.matches) return; clearTimeout(wait); wait = setTimeout(() => {
  if (Date.now() < mute) return; const m = $('deck').scrollLeft + $('deck').clientWidth / 2, d = cards.map(c => Math.abs(c.offsetLeft + c.offsetWidth / 2 - m)), k = d.indexOf(Math.min(...d)); if (k !== cur) show(k, false);
}, 110); }, { passive: true });
document.querySelectorAll('[data-go]').forEach(b => b.onclick = () => { scrollTo({ top: 0, behavior: smooth }); show(stops.findIndex(s => s.id === b.dataset.go)); });
document.querySelectorAll('[data-ask]').forEach(b => b.onclick = () => { $(b.dataset.ask).click(); $('contacto').scrollIntoView({ behavior: smooth }); });

const flip = (id, on, a, b) => { $(id).setAttribute('aria-pressed', on); $(id).lastElementChild.textContent = on ? b : a; };
const pressed = id => $(id).getAttribute('aria-pressed') === 'true';
$('b-time').onclick = () => { const n = !pressed('b-time'); flip('b-time', n, 'Ver de noche', 'Ver de día'); $('stage').classList.toggle('night', n); api?.setNight(n); try { sessionStorage.setItem('modo', n ? 'noche' : 'dia'); } catch {} };
$('b-look').onclick = () => { const o = !pressed('b-look'); flip('b-look', o, 'Ver el antes', 'Ver el después'); api?.setAfter(!o); };
$('scene').onkeydown = e => { const k = { ArrowLeft: [-.12, 0], ArrowRight: [.12, 0], ArrowUp: [0, -.06], ArrowDown: [0, .06] }[e.key]; if (k && api) { e.preventDefault(); api.rotate(...k); } };
const rail = d => $('rail').scrollBy({ left: d * ($('rail').firstElementChild.offsetWidth + 20), behavior: smooth });
$('p-prev').onclick = () => rail(-1); $('p-next').onclick = () => rail(1);
$('rail').onkeydown = e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { e.preventDefault(); rail(d); } };
$('ba-range').oninput = e => $('ba').style.setProperty('--x', e.target.value + '%');
$('form').onsubmit = e => {
  e.preventDefault(); const miss = ['f-name', 'f-tel'].find(i => !$(i).value.trim());
  if (miss) { $('f-out').textContent = 'Nos falta tu nombre o tu teléfono para poder llamarte.'; $(miss).focus(); return; }
  $('f-out').textContent = 'Esto es un prototipo: la solicitud no se envió. El envío se conecta en la versión final.';
};

const ask = new URLSearchParams(location.search).get('pieza'); if (ask) $('f-msg').value = `Me interesa: ${ask.slice(0, 60)}`;
show(0, false);
try {
  const { createStation } = await import('./station.js?v=c74a2e14');
  api = await createStation($('scene'), { reduced: calm, onFrame: a => {
    if (a.state.stop !== 'general') return; const W = $('scene').clientWidth, H = $('scene').clientHeight;
    pins.forEach(p => { const [x, y, ok] = a.project(stops[+p.dataset.i].at); p.style.transform = `translate(${x - 24}px,${y - 24}px)`; p.style.visibility = ok && x > 14 && x < W - 14 && y > 90 && y < H - 60 ? '' : 'hidden'; });
  } });
  globalThis.estacion = api;
  if (cur) api.goTo(stops[cur].id);
  if (pressed('b-time')) api.setNight(true);
  if (pressed('b-look')) api.setAfter(false);
  $('stage').classList.add('on'); $('hint').textContent = 'Arrastra para girar';
} catch (err) {
  console.error(err); $('hint').textContent = 'Tu navegador no pudo abrir el 3D. Te mostramos una imagen fija.'; document.querySelector('.tools').hidden = true;
}
