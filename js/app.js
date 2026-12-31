import * as R from './rules.js';
import { W, NEIGHBOURS, DOOR_OF } from './words.js';
import { createStage, project, wallPoint, flatX } from './gl.js';
import * as snd from './sound.js';
const $ = s => document.querySelector(s), Q = new URLSearchParams(location.search), calm = matchMedia('(prefers-reduced-motion: reduce)');
const store = { get(k) { try { return JSON.parse(localStorage.getItem('ob.' + k)); } catch { return null; } }, set(k, v) { try { localStorage.setItem('ob.' + k, JSON.stringify(v)); } catch { /* private window */ } } };
let lang = Q.get('lang') || store.get('lang') || (/^zh/i.test(navigator.language) ? 'zh' : 'en'); if (lang !== 'zh') lang = 'en';
const T = (k, o = {}) => { let v = typeof k === 'string' ? W[k] : k; v = v[lang === 'zh' ? 1 : 0]; if (typeof v === 'string') for (const q in o) v = v.replace('{' + q + '}', o[q]); return v; };
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

// ---- state ----
const shared = location.hash.startsWith('#home=') ? R.fromLink(location.hash.slice(6)) : null;
const S = {
  g: Q.has('g') ? R.clamp(+Q.get('g') || 0) : .24, own: {}, t: {}, lift: R.newLift(R.clamp(+Q.get('floor') || 3, 1, 5)), view: { type: 'building', floor: 3 }, home: shared || R.home(store.get('home')),
  desk: R.desk(store.get('desk')), tab: 'paper', editing: false, hot: -1, pan: 0, load: true, still: false
};
const cam = { eye: [0, -20, 7], at: [0, 0, 7], h: 20 }, held = Q.has('hold');
let stage, dirty = true, from = null, camT = 1, running = false, last = 0, ratio = Math.min(devicePixelRatio || 1, 2), slow = 0, fine = 0, wait = 0, touched = false;
const target = n => R.TO_LET.includes(n) ? (S.home.in && S.home.flat === n ? 1 : 0) : S.own[n] ?? R.fill(S.g)[n];
const mineAt = n => S.home.in && S.home.flat === n;
const wake = () => { dirty = true; if (!running && !document.hidden && !held) { running = true; last = performance.now(); requestAnimationFrame(frame); } };

function homes() {
  const o = {};
  for (let n = 1; n <= 10; n++) {
    const m = R.TO_LET.includes(n) && (S.home.flat === n) && (S.home.in || S.editing);
    o[n] = { t: S.t[n] ?? 0, door: m ? R.DOORS_[S.home.door] : DOOR_OF[n] || '#8a7f6c', paper: m ? R.PAPERS[S.home.paper] : '', thing: m ? S.home.thing : 0 };
  } return o;
}
// ---- camera ----
const plateShare = () => { if (innerHeight <= 480) return 0; const p = $('#plate').getBoundingClientRect(); return R.clamp((innerHeight - p.top + 4) / innerHeight, 0, .6); };
function pose(v = S.view, aspect = innerWidth / innerHeight, share = plateShare()) {
  const F = R.FLOOR, z = ((v.floor || 3) - 1) * F, free = 1 - share, head = innerWidth < 700 ? .1 : .05; let eye, at, h;
  if (v.type === 'building') {
    h = Math.max(10.2 / aspect, 6.4 / (free - head)); const all = 17.2 / (free - head * .6), mid = 7.6, cz = h >= all ? mid : R.clamp((S.lift.pos - 1) * F + 1.3, Math.min(mid, h * (free) * .5 - 1.6), Math.max(mid, 15.6 - h * free * .5));
    eye = [S.pan * 2.2, -21, cz + 1.0]; at = [0, 0, cz];
  } else if (v.type === 'lift') { h = Math.max(3.4 / aspect, 3.05 / (free - head)); const cz = (S.lift.pos - 1) * F + 1.24; eye = [S.pan * 1.1, -9.5, cz + .35]; at = [0, 0, cz]; }
  else if (v.type === 'flat') { const s = R.sideOf(v.flat), wide = aspect > 1; h = Math.max(3.15 / aspect, 2.95 / (free - head)); eye = [s * 2.7 + S.pan * 1.7, -8.5, z + 1.72]; at = [s * (wide ? 3.42 : 3.36) + S.pan * .12, 0, z + 1.24]; }
  else { const s = R.sideOf(v.flat); h = Math.max(1.5 / aspect, 2.72 / (free - head * .5)); eye = wallPoint(s, .84 - S.pan * .4, 2.75, z + 1.62); at = wallPoint(s, .84, .12, z + 1.0); }
  return { eye, at, h, shift: share - head * (v.type === 'door' ? .4 : 1) };
}
function place(t = 1) {
  const p = pose(); if (t < 1 && from) { const e = R.smooth(t), L = (a, b) => a + (b - a) * e; p.eye = p.eye.map((v, i) => L(from.eye[i], v)); p.at = p.at.map((v, i) => L(from.at[i], v)); p.h = L(from.h, p.h); p.shift = L(from.shift, p.shift); }
  Object.assign(cam, p); const d = Math.hypot(...p.eye.map((v, i) => v - p.at[i])); stage.eye = p.eye; stage.at = p.at; stage.fov = 2 * Math.atan(p.h / 2 / d); stage.shift = p.shift;
}
function go(v, quick) { from = { ...cam }; S.view = v; S.hot = -1; S.pan = 0; camT = quick || calm.matches || S.still ? 1 : 0; plate(); wake(); }

// ---- one step of time ----
function advance(dt) {
  let busy = false; const was = S.lift;
  if (S.lift.ride || S.lift.queue.length) {
    if (calm.matches && !S.lift.ride) { S.lift = { ...R.newLift(S.lift.queue.at(-1)), arrived: true }; } else S.lift = R.step(S.lift, dt); busy = true;
    if (!was.ride && S.lift.ride) snd.gate(); if (!was.moving && S.lift.moving) snd.motor(true); if (was.moving && !S.lift.moving) { snd.motor(false); snd.ding(); snd.gate(); }
    if (S.view.type === 'lift' || S.view.type === 'building') S.view.floor = Math.round(S.lift.pos); indicator();
  }
  for (let n = 1; n <= 10; n++) { const a = S.t[n] ?? 0, b = target(n); if (a !== b) { const v = calm.matches ? b : a + R.clamp(b - a, -dt * 1.5, dt * (R.TO_LET.includes(n) ? .55 : 1.1)); if (Math.floor(a * 9) < Math.floor(v * 9)) snd.thud(); S.t[n] = v; busy = true; } }
  S.load = S.g < .97;
  if (camT < 1) { camT = Math.min(1, camT + dt / 1.05); busy = true; }
  return busy;
}
function paint() { if (!stage) return; place(camT); stage.draw({ lift: S.lift, homes: homes(), floor: S.view.floor || 3, load: S.load }); spots(); }
function frame(now) {
  const raw = (now - last) / 1000, dt = Math.min(raw, .05); last = now; const busy = advance(dt); if (busy || dirty) { dirty = false; paint(); }
  tune(raw, busy); if (busy || dirty) requestAnimationFrame(frame); else running = false;
}
// Softer before slower: lower the sharpness when frames run late, and be in no hurry to raise it.
function tune(dt, busy) {
  if (!busy || dt > .4 || document.hidden) return; perf(dt); wait = Math.max(0, wait - dt);
  if (dt > .027) { fine = 0; if (++slow > 14 && ratio > .9) { ratio = Math.max(.9, ratio * .82); slow = 0; wait = 180; size(); } } else { slow = Math.max(0, slow - .5); fine += dt; if (fine > 20 && !wait && ratio < Math.min(devicePixelRatio, 2)) { ratio = Math.min(devicePixelRatio, 2, ratio * 1.15); fine = 0; size(); } }
}
let pf = []; function perf(dt) { if (!Q.has('perf')) return; pf.push(dt * 1000); if (pf.length < 20) return; let e = $('#perf'); if (!e) { e = document.createElement('div'); e.id = 'perf'; document.body.append(e); } const i = stage.gl.getExtension('WEBGL_debug_renderer_info'); e.textContent = `${Math.round(1000 * pf.length / pf.reduce((a, b) => a + b))} a second\nslowest ${Math.max(...pf).toFixed(0)} ms\nsharpness ${ratio.toFixed(2)}\n${Math.round(stage.tris / 1000)}k triangles\n${i ? stage.gl.getParameter(i.UNMASKED_RENDERER_WEBGL).slice(0, 40) : ''}`; pf = []; }
function size() { if (!stage) return; const c = $('#scene'), w = Math.round(innerWidth * ratio), h = Math.round(innerHeight * ratio); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } wake(); if (held) paint(); }

// ---- the plate at the bottom ----
const chev = d => `<svg width="12" height="18" viewBox="0 0 12 18" aria-hidden="true"><path d="${d < 0 ? 'M10 1 2 9l8 8' : 'M2 1l8 8-8 8'}" fill="none" stroke="currentColor" stroke-width="3"/></svg>`;
const slider = (v, a, b, label) => `<div class="slide"><input type="range" id="range" min="0" max="1000" value="${Math.round(v * 1000)}" style="--v:${v * 100}%" aria-label="${label}"><div class="ends" aria-hidden="true"><span>${T(a)}</span><span class="count" id="count"></span><span>${T(b)}</span></div></div>`;
const buttons = () => [1, 2, 3, 4, 5].map(f => `<button class="fl" data-floor="${f}" aria-label="${T('call', { n: f })}">${f}</button>`).join('');
const who = n => T(NEIGHBOURS[n].who);
function plate() {
  const p = $('#plate'), v = S.view, active = document.activeElement?.closest?.('#plate') && (document.activeElement.id || document.activeElement.dataset.do || document.activeElement.dataset.floor); let h = '';
  if (v.type === 'building' || v.type === 'lift') {
    h = `<div class="row sp"><div class="ind"><i class="up"></i><b id="ind"></b><i class="dn"></i></div><div class="btns">${buttons()}</div></div>${slider(S.g, 'empty', 'full', T('drag'))}${v.type === 'lift' ? `<div class="acts near"><button class="go" id="nl"></button><button class="go" id="nr"></button></div><button class="txt" data-do="back">${T('back')}</button>` : ''}`;
  } else if (S.editing) h = editor();
  else {
    const n = v.flat, let_ = R.TO_LET.includes(n), gone = let_ && S.desk.let.includes(n) && !mineAt(n);
    const nav = `<div class="row"><button class="sq" data-do="prev" aria-label="${T('prev')}">${chev(-1)}</button><button class="sq" data-do="next" aria-label="${T('next')}">${chev(1)}</button></div>`;
    if (let_) h = `<div class="row sp"><h2>${T('flat', { n })} <span>${mineAt(n) ? esc(S.home.name) || T('yours') : gone ? T('gone') : T('tolet')}</span></h2>${nav}</div><p class="plain">${mineAt(n) ? '' : gone ? T('goneLine') : T('toletLine')}</p>` + (gone ? '' : `<div class="acts"><button class="go" data-do="edit">${mineAt(n) ? T('yours') : T('mine')}</button>${mineAt(n) ? `<button class="go alt" data-do="save">${T('save')}</button>` : `<button class="go alt" data-do="ask">${T('view')}</button>`}</div>`);
    else { const m = NEIGHBOURS[n]; h = `<div class="row sp"><h2>${who(n)}${lang === 'zh' ? '，' : ', '}<span>${T(m.what)}</span></h2>${nav}</div><p class="plain" id="line">${S.hot >= 0 ? m.hot[S.hot][lang === 'zh' ? 4 : 3] : T(m.line)}</p>${slider(target(n), 'emptyF', 'fullF', `${T('flat', { n })}: ${T('emptyF')} / ${T('fullF')}`)}`; }
    h += `<button class="txt" data-do="back">${T('back')}</button>`;
  }
  const before = p.offsetHeight; p.innerHTML = h; indicator(); count(); if (active) (p.querySelector(`#${CSS.escape(active)}`) || p.querySelector(`[data-do="${CSS.escape(active)}"]`) || p.querySelector(`[data-floor="${CSS.escape(active)}"]`))?.focus({ preventScroll: true });
  if (camT === 1 && p.offsetHeight !== before && stage) { from = { ...cam }; camT = calm.matches ? 1 : .35; }
  describe(); wake();
}
function indicator() {
  const l = S.lift, f = Math.round(l.pos), e = $('#ind'); if (!e) return; e.textContent = f; $('.ind .up').classList.toggle('on', l.dir > 0); $('.ind .dn').classList.toggle('on', l.dir < 0);
  [['#nl', 2 * f - 1], ['#nr', 2 * f]].forEach(([q, n]) => { const b = $(q); if (b && b.dataset.visit !== String(n)) { b.dataset.visit = n; b.textContent = T('flat', { n }); } });
  const go = new Set([...l.queue, l.ride?.to]); document.querySelectorAll('.fl').forEach(b => { const n = +b.dataset.floor; b.classList.toggle('on', go.has(n)); if (n === f && !l.moving) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
}
function count() { const e = $('#count'); if (!e || S.view.type === 'flat') return; const n = R.ORDER.filter(i => R.livedIn(target(i))).length; e.textContent = !touched && n < 8 ? T('drag') : n === 8 ? '' : n ? T('homes', { n }) : T('none'); if (n === 8) e.textContent = T('all'); }
function describe() { $('#scene').setAttribute('aria-label', S.view.type === 'building' || S.view.type === 'lift' ? `${T('sub')}. ${T('lift', { n: Math.round(S.lift.pos) })}` : T('flat', { n: S.view.flat })); }

function editor() {
  const h = S.home, tab = (k, l) => `<button role="tab" data-tab="${k}" aria-selected="${S.tab === k}">${l}</button>`; let b;
  if (S.tab === 'paper') b = `<div class="pick">${R.PAPERS.map((p, i) => `<button class="sw" data-set="paper" data-v="${i}" aria-pressed="${h.paper === i}" aria-label="${T(W.papers[p])}" style="background-image:url(img/wp-${p}.webp)"></button>`).join('')}</div>`;
  else if (S.tab === 'door') b = `<div class="pick">${R.DOORS_.map((c, i) => `<button class="sw" data-set="door" data-v="${i}" aria-pressed="${h.door === i}" aria-label="${T('doors')[i]}" style="background:${c}"></button>`).join('')}</div><label for="nm">${T('name')}</label><input type="text" id="nm" data-text="name" maxlength="28" autocomplete="off" value="${esc(h.name)}">`;
  else b = `<label for="mt">${T('matSays')}</label><input type="text" id="mt" data-text="mat" maxlength="20" autocomplete="off" value="${esc(h.mat)}"><p class="plain">${T('beside')}</p><div class="pick" style="padding-top:6px">${T('things').map((t, i) => `<button class="chip" data-set="thing" data-v="${i}" aria-pressed="${h.thing === i}">${t}</button>`).join('')}</div>`;
  return `<div class="row sp"><h2>${T('flat', { n: h.flat })}</h2><button class="txt" data-do="leave">${T('moveout')}</button></div><div class="tabs" role="tablist">${tab('paper', T('paper'))}${tab('door', T('door'))}${tab('mat', T('mat'))}</div>${b}<div class="acts"><button class="go" data-do="save">${T('save')}</button><button class="go alt" data-do="copy">${T('copy')}</button><button class="go alt" data-do="done">${T('done')}</button></div>`;
}
const fit = (x, s, w, px, wt) => { do { x.font = `${wt} ${px}px Overpass, SC, sans-serif`; px -= 2; } while (x.measureText(s).width > w && px > 12); };
function writeDoor(n, name) { if (!stage) return; stage.decal('name' + n, (x, w, h) => { if (!name) return; x.fillStyle = '#f7f0df'; x.beginPath(); x.roundRect(2, 2, w - 4, h - 4, 10); x.fill(); x.strokeStyle = '#a87a34'; x.lineWidth = 5; x.stroke(); x.fillStyle = '#2a2220'; x.textAlign = 'center'; x.textBaseline = 'middle'; fit(x, name, w - 44, 60, 900); x.fillText(name, w / 2, h / 2 + 5); }, 384, 96); }
function writeMat(n, s) { stage?.decal('mat' + n, (x, w, h) => { x.fillStyle = '#2b1a10'; x.textAlign = 'center'; x.textBaseline = 'middle'; fit(x, s, w - 30, 150, 900); x.fillText(s, w / 2, h / 2 + 12); }, 512, 256); }
function writeAll() { if (!stage) return; for (const n in NEIGHBOURS) writeDoor(n, who(n)); for (const n of R.TO_LET) { const m = S.home.flat === n; writeDoor(n, m ? S.home.name : ''); writeMat(n, m ? S.home.mat : ''); } stage.decal('cable', (x, w, h) => { x.fillStyle = '#26221f'; x.fillRect(0, 0, w, h); }, 4, 4); }
const saveHome = () => { store.set('home', S.home); writeAll(); };

// ---- things to tap inside a home ----
function spots() {
  const e = $('#spots'), v = S.view, n = v.flat, on = v.type === 'flat' && NEIGHBOURS[n] && (S.t[n] ?? 0) > .97 && camT === 1; if (!on) { if (e.childElementCount) e.replaceChildren(); return; }
  if (e.childElementCount !== 3 || e.dataset.n !== n + lang) { e.dataset.n = n + lang; e.innerHTML = NEIGHBOURS[n].hot.map((q, i) => `<button data-hot="${i}" aria-label="${esc(q[lang === 'zh' ? 4 : 3])}"></button>`).join(''); }
  [...e.children].forEach((b, i) => { const q = NEIGHBOURS[n].hot[i], [x, y] = project(stage.vp, [flatX(n) + q[0], q[1], (v.floor - 1) * R.FLOOR + q[2]], innerWidth, innerHeight); b.style.left = R.clamp(x, 24, innerWidth - 24) + 'px'; b.style.top = y + 'px'; b.setAttribute('aria-pressed', S.hot === i); });
}
$('#spots').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const i = +b.dataset.hot; S.hot = S.hot === i ? -1 : i; const m = NEIGHBOURS[S.view.flat]; $('#line').textContent = S.hot < 0 ? T(m.line) : m.hot[S.hot][lang === 'zh' ? 4 : 3]; snd.click(); from = { ...cam }; dirty = true; wake(); });

// ---- going places ----
function call(f) { snd.click(); const l = R.press(S.lift, f), same = l === S.lift && !S.lift.ride; S.lift = l; if (S.view.type === 'building' || S.view.type === 'lift') { if (S.view.type !== 'lift') go({ type: 'lift', floor: Math.round(S.lift.pos) }); } if (same) say(T('floor', { n: f })); indicator(); wake(); }
function visit(n) { S.editing = false; go({ type: 'flat', flat: n, floor: R.floorOf(n) }); }
function back() { S.editing = false; go({ type: 'building', floor: Math.round(S.lift.pos) }); }
function edit(n) { if (S.home.flat !== n) S.home = { ...S.home, flat: n }; S.home.in = true; S.editing = true; saveHome(); go(S.tab === 'paper' ? { type: 'flat', flat: n, floor: R.floorOf(n) } : { type: 'door', flat: n, floor: R.floorOf(n) }); }
let sayT; function say(s) { const e = $('#say'); e.textContent = s; e.classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => e.classList.remove('on'), 2600); }

$('#plate').addEventListener('click', async e => {
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
  if (d.floor) return call(+d.floor);
  if (d.visit) { snd.click(); return visit(+d.visit); }
  if (d.tab) { S.tab = d.tab; snd.click(); return go({ type: d.tab === 'paper' ? 'flat' : 'door', flat: S.home.flat, floor: R.floorOf(S.home.flat) }); }
  if (d.set) { S.home = R.home({ ...S.home, [d.set]: +d.v }); snd.click(); saveHome(); document.querySelectorAll(`[data-set="${d.set}"]`).forEach(q => q.setAttribute('aria-pressed', q === b)); return wake(); }
  const n = S.view.flat, step = q => visit((n - 1 + q + 10) % 10 + 1);
  ({ back, prev: () => step(-1), next: () => step(1), edit: () => { S.tab = 'paper'; edit(n); }, done: () => { S.editing = false; go({ type: 'building', floor: S.view.floor }); }, leave: () => { S.editing = false; S.home = { ...S.home, in: false }; saveHome(); visit(S.home.flat); }, save: picture, copy: copyLink, ask: () => askForm(n) })[d.do]?.();
});
$('#plate').addEventListener('input', e => {
  const i = e.target; if (i.id === 'range') { const v = i.value / 1000; i.style.setProperty('--v', v * 100 + '%'); touched = true; if (S.view.type === 'flat') S.own[S.view.flat] = v; else { S.g = v; S.own = {}; } count(); wake(); if (held) paint(); return; }
  if (i.dataset.text) { S.home = R.home({ ...S.home, [i.dataset.text]: i.value }); if (!e.isComposing && [...i.value].length > [...S.home[i.dataset.text]].length) i.value = S.home[i.dataset.text]; saveHome(); wake(); }
});
// pointer: drag to look a little to each side, tap to visit
let ptr = null; const cv = $('#scene');
cv.addEventListener('pointerdown', e => { ptr = { x: e.clientX, y: e.clientY, p: S.pan, moved: false }; cv.setPointerCapture(e.pointerId); });
cv.addEventListener('pointermove', e => { if (!ptr) return; const dx = e.clientX - ptr.x; if (Math.hypot(dx, e.clientY - ptr.y) > 8) ptr.moved = true; if (ptr.moved && camT === 1) { S.pan = R.clamp(ptr.p - dx / innerWidth * 1.6, -1, 1); dirty = true; wake(); } });
cv.addEventListener('pointercancel', () => { ptr = null; });
cv.addEventListener('pointerup', e => {
  const p = ptr; ptr = null; if (!p || p.moved || !stage?.vp) return; const v = S.view; if (v.type === 'door') return;
  let best = null; for (let f = 1; f <= 5; f++) { const z = (f - 1) * R.FLOOR, a = project(stage.vp, [0, .6, z], innerWidth, innerHeight), b = project(stage.vp, [0, .6, z + 2.6], innerWidth, innerHeight); if (e.clientY < a[1] + 6 && e.clientY > b[1] - 6) best = f; } if (!best) return;
  const l = project(stage.vp, [-.84, 1.5, (best - 1) * R.FLOOR + 1.3], innerWidth, innerHeight)[0], r = project(stage.vp, [.84, 1.5, (best - 1) * R.FLOOR + 1.3], innerWidth, innerHeight)[0];
  if (S.editing) return; if (e.clientX < l) visit(2 * best - 1); else if (e.clientX > r) visit(2 * best); else { if (v.type !== 'lift') go({ type: 'lift', floor: Math.round(S.lift.pos) }); call(best); }
});
cv.addEventListener('wheel', e => { if (S.view.type !== 'flat' && S.view.type !== 'door') { const f = Math.round(S.lift.pos) - Math.sign(e.deltaY); if (!S.lift.ride && Math.abs(e.deltaY) > 20 && f >= 1 && f <= 5) call(f); } }, { passive: true });
addEventListener('keydown', e => { if ($('#dlg').open || /INPUT/.test(e.target.tagName)) return; if (e.key === 'Escape') back(); if (/^[1-5]$/.test(e.key)) call(+e.key); if (e.target === cv && /^Arrow(Left|Right)$/.test(e.key) && S.view.type === 'flat') visit((S.view.flat - 1 + (e.key === 'ArrowLeft' ? 9 : 1)) % 10 + 1); if (e.target === cv && /^Arrow(Up|Down)$/.test(e.key)) call(Math.round(S.lift.pos) + (e.key === 'ArrowUp' ? 1 : -1)); });

// ---- picture and link ----
const link = () => `${location.origin}${location.pathname}#home=${R.toLink(S.home)}`;
async function copyLink() { try { await navigator.clipboard.writeText(link()); say(T('copied')); } catch { dialog(`<h2>${T('copyBy')}</h2><input type="text" readonly value="${link()}" onfocus="this.select()">`); } }
function picture() {
  if (!stage) return; const c = cv, W0 = c.width, H0 = c.height, W1 = 1080, H1 = 1260, keep = { eye: stage.eye, at: stage.at, fov: stage.fov, shift: stage.shift }, n = S.home.flat, v = { type: 'door', flat: n, floor: R.floorOf(n) }, pan = S.pan; S.pan = 0;
  c.width = W1; c.height = H1; const p = pose(v, W1 / H1, 0), d = Math.hypot(...p.eye.map((q, i) => q - p.at[i])); Object.assign(stage, { eye: p.eye, at: p.at, fov: 2 * Math.atan(p.h / 2 / d), shift: 0 });
  const hs = homes(); hs[n].t = 1; Object.assign(hs[n], { door: R.DOORS_[S.home.door], paper: R.PAPERS[S.home.paper], thing: S.home.thing }); stage.draw({ lift: S.lift, homes: hs, floor: v.floor, load: S.load });
  const o = document.createElement('canvas'); o.width = 1080; o.height = 1440; const x = o.getContext('2d'); x.fillStyle = '#c23b22'; x.fillRect(0, 0, 1080, 1440); x.drawImage(c, 24, 24, 1032, 1204); x.fillStyle = '#fff'; x.textBaseline = 'alphabetic'; fit(x, T('picLine', { n }), 980, 74, 900); x.fillText(T('picLine', { n }), 34, 1330); fit(x, T('neighbour'), 1000, 36, 600); x.fillText(T('neighbour'), 34, 1392);
  c.width = W0; c.height = H0; Object.assign(stage, keep); S.pan = pan; wake(); paint(); const u = o.toDataURL('image/jpeg', .92);
  dialog(`<h2>${T('picTitle')}</h2><img src="${u}" alt="${T('picLine', { n })}"><p class="plain">${T('picHelp')}</p><div class="acts"><a class="go" style="text-decoration:none;display:grid;place-items:center" download="one-building-flat-${n}.jpg" href="${u}">${T('download')}</a></div>`);
}
// ---- dialogs ----
function dialog(html, after) { const d = $('#dlg'); d.innerHTML = html + `<button class="txt" data-x>${T('close')}</button>`; if (!d.open) d.showModal(); d.scrollTop = 0; after?.(d); }
$('#dlg').addEventListener('click', e => { if (e.target.closest('[data-x]') || e.target === $('#dlg')) $('#dlg').close(); });
function askForm(n, sel = { day: 1, slot: -1 }, name = '', err = '') {
  const free = (d, s) => !R.taken(S.desk, n, d, s); if (sel.slot < 0) sel.slot = Math.max(0, R.SLOTS.findIndex((_, i) => free(sel.day, i)));
  dialog(`<h2>${T('askTitle', { n })}</h2><label for="an">${T('yourName')}</label><input type="text" id="an" maxlength="14" autocomplete="off" value="${esc(name)}"><p class="plain" style="margin-top:12px">${T('when')}</p><div class="pick" style="padding-top:4px">${[1, 2, 3].map(d => `<button class="chip" data-day="${d}" aria-pressed="${d === sel.day}">${T('day')[d]}</button>`).join('')}</div><div class="pick">${R.SLOTS.map((s, i) => `<button class="chip" data-slot="${i}" aria-pressed="${i === sel.slot}" ${free(sel.day, i) ? '' : 'disabled'}>${s}</button>`).join('')}</div>${err ? `<p class="err" role="alert">${T(W.errs[err])}</p>` : ''}<div class="acts"><button class="go" id="send">${T('send')}</button></div>`, d => {
    const nm = () => d.querySelector('#an').value; d.querySelectorAll('[data-day]').forEach(b => b.onclick = () => askForm(n, { day: +b.dataset.day, slot: -1 }, nm())); d.querySelectorAll('[data-slot]').forEach(b => b.onclick = () => askForm(n, { ...sel, slot: +b.dataset.slot }, nm()));
    d.querySelector('#send').onclick = () => { const r = R.ask(S.desk, { flat: n, name: nm(), ...sel }); if (r.error) return askForm(n, sel, nm(), r.error); S.desk = r.desk; store.set('desk', S.desk); d.close(); say(T('sent')); snd.ding(); };
  });
}
const KEY = '<svg viewBox="0 0 24 44" aria-hidden="true"><path d="M12 0v5" stroke="#e8c67a" stroke-width="3"/><circle cx="12" cy="12" r="7" fill="none" stroke="#e8c67a" stroke-width="4"/><path d="M12 19v22M12 33h7M12 39h7" stroke="#e8c67a" stroke-width="4"/></svg>', HOOK = '<svg viewBox="0 0 24 44" aria-hidden="true"><path d="M12 0v8a4 4 0 0 0 8 0" fill="none" stroke="#e8c67a" stroke-width="3"/></svg>';
function deskView() {
  const cell = n => { const L = R.TO_LET.includes(n), my = mineAt(n), gone = S.desk.let.includes(n) || my, inn = R.livedIn(target(n)); if (!L) return `<div class="hook"><b>${n}</b>${inn ? HOOK : KEY}<span>${who(n)}</span></div>`; return my ? `<div class="hook"><b>${n}</b>${HOOK}<span>${esc(S.home.name) || T('you')}</span></div>` : `<button class="hook" data-key="${n}"><b>${n}</b>${gone ? HOOK : KEY}<span>${T(gone ? 'gone' : 'tolet')}</span></button>`; };
  dialog(`<h2>${T('desk')}</h2><p class="plain">${T('keysLine')}</p><div class="board">${[9, 7, 5, 3, 1, 10, 8, 6, 4, 2].map(cell).join('')}</div><h2 style="margin-top:18px">${T('book')}</h2><ul class="bk">${S.desk.book.map(b => `<li><span>${esc(b.name)}, ${T('flat', { n: b.flat })}<br>${T('day')[b.day]} ${R.SLOTS[b.slot]}</span>${b.state === 'new' ? `<span class="row"><button class="chip" data-yes="${b.id}">${T('yes')}</button><button class="chip" data-no="${b.id}">${T('no')}</button></span>` : `<span class="${b.state === 'yes' ? 'ok' : ''}">${T(W.st[b.state])}</span>`}</li>`).join('') || `<li>${T('none2')}</li>`}</ul>`, d => {
    const set = q => { S.desk = q; store.set('desk', q); snd.click(); const y = d.scrollTop; deskView(); d.scrollTop = y; if (S.view.type === 'flat') plate(); };
    d.querySelectorAll('[data-key]').forEach(b => b.onclick = () => { const n = +b.dataset.key; set(R.setLet(S.desk, n, !S.desk.let.includes(n))); }); d.querySelectorAll('[data-yes]').forEach(b => b.onclick = () => set(R.answer(S.desk, +b.dataset.yes, 'yes'))); d.querySelectorAll('[data-no]').forEach(b => b.onclick = () => set(R.answer(S.desk, +b.dataset.no, 'no')));
  });
}
function nav() {
  document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en'; $('#nav').innerHTML = `<button id="b-desk">${T('deskShort')}</button><button id="b-snd" aria-pressed="${snd.isOn()}" aria-label="${T(snd.isOn() ? 'soundOff' : 'soundOn')}"><svg width="20" height="18" viewBox="0 0 20 18" aria-hidden="true"><path d="M1 6h4l5-5v16l-5-5H1z" fill="currentColor"/>${snd.isOn() ? '<path d="M13 5q3 4 0 8M16 2q5 7 0 14" fill="none" stroke="currentColor" stroke-width="2"/>' : '<path d="M13 6l6 6M19 6l-6 6" stroke="currentColor" stroke-width="2"/>'}</svg></button><button id="b-lang" lang="${lang === 'zh' ? 'en' : 'zh-CN'}">${lang === 'zh' ? 'EN' : '中文'}</button><button id="b-about" aria-label="${T('about')}">?</button>`;
  $('#b-desk').onclick = deskView; $('#b-snd').onclick = () => { snd.toggle(); nav(); $('#b-snd').focus(); }; $('#b-lang').onclick = () => { lang = lang === 'zh' ? 'en' : 'zh'; store.set('lang', lang); nav(); plate(); writeAll(); wake(); $('#b-lang').focus(); }; $('#b-about').onclick = () => dialog(`<h2>One Building</h2><p class="plain">${T('aboutText')}</p>`);
}

// ---- start ----
addEventListener('resize', size); document.addEventListener('visibilitychange', () => { snd.mute(document.hidden); if (!document.hidden) { running = false; wake(); } }); addEventListener('pageshow', e => { if (e.persisted) { if (stage?.gl.isContextLost()) location.reload(); else { running = false; wake(); } } });
addEventListener('hashchange', () => { const h = location.hash.startsWith('#home=') && R.fromLink(location.hash.slice(6)); if (h) { S.home = h; saveHome(); S.editing = false; go({ type: 'door', flat: h.flat, floor: R.floorOf(h.flat) }); S.view = { type: 'door', flat: h.flat, floor: R.floorOf(h.flat) }; plate(); } });
nav(); $('#loadline').textContent = T('loading');
async function start() {
  try {
    if (Q.has('flat3d') || Q.has('flat')) throw new Error('no-webgl2');
    stage = await createStage(cv, p => { $('#pc').textContent = 1 + Math.floor(p * 4.999); }); stage.onRestore = () => { writeAll(); paint(); wake(); };
    await Promise.race([Promise.all([document.fonts.load('900 40px Overpass'), document.fonts.load('900 40px SC', '你好')]), new Promise(r => setTimeout(r, 1500))]);
    for (let n = 1; n <= 10; n++) S.t[n] = target(n); writeAll(); plate(); size(); camT = 1; paint(); 
    if (shared) { S.view = { type: 'door', flat: shared.flat, floor: R.floorOf(shared.flat) }; plate(); camT = 1; paint(); } if (Q.get('see')) { visit(+Q.get('see')); camT = 1; paint(); }
  } catch (e) {
    if (!/no-webgl2/.test(e.message)) { console.error(e); $('#loadline').textContent = T('fail'); const b = document.createElement('button'); b.textContent = T('again'); b.onclick = () => location.reload(); $('#load').append(b); return; }
    S.still = true; document.body.classList.add('still'); $('#plate').innerHTML = `<p class="plain">${T('no3d')}</p><div class="acts"><button class="go" id="sd">${T('desk')}</button></div>`; $('#sd').onclick = deskView;
  }
  $('#load').classList.add('off'); setTimeout(() => $('#load').remove(), 600);
}
start();
// for tests and filming: ?hold stops the clock, then step it by hand
window.oneBuilding = { S, run(s) { for (let i = 0; i < s * 30; i++) advance(1 / 30); indicator(); paint(); }, step(dt = 1 / 30) { advance(dt); plateQuiet(); paint(); }, call, visit, back, go, paint, settle() { for (let i = 0; i < 400; i++) advance(.05); paint(); }, stage: () => stage, homes };
function plateQuiet() { indicator(); }
