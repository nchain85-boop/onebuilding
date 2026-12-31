// The rules of the building. Nothing here draws anything, so all of it can be tested.
export const FLOOR = 2.9, FLOORS = 5;
export const TO_LET = [4, 9];
export const ORDER = [5, 6, 1, 3, 2, 8, 7, 10];           // who moves in first
export const floorOf = n => Math.ceil(n / 2);
export const sideOf = n => (n % 2 ? -1 : 1);
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const OVERLAP = 1.9;

// One drag fills the whole building: each home starts a little before the last one has finished.
export function fill(g) {
  const out = {}, span = ORDER.length - 1 + OVERLAP;
  ORDER.forEach((n, i) => { out[n] = clamp((clamp(g) * span - i) / OVERLAP); });
  return out;
}
export const livedIn = t => t >= .5;
export const countIn = f => Object.values(f).filter(livedIn).length;

// ---- the lift ----
export const DOORS = 1.0;
export const travelTime = d => (d ? .9 + .8 * Math.abs(d) : 0);
export function ride(from, to) {
  const travel = travelTime(to - from), total = from === to ? 0 : DOORS + travel + DOORS;
  return {
    from, to, total,
    at(t) {
      if (!total || t >= total) return { floor: to, open: 1, dir: 0, moving: false };
      const dir = Math.sign(to - from);
      if (t < DOORS) return { floor: from, open: 1 - smooth(t / DOORS), dir, moving: false };
      if (t < DOORS + travel) return { floor: from + (to - from) * smooth((t - DOORS) / travel), open: 0, dir, moving: true };
      return { floor: to, open: smooth((t - DOORS - travel) / DOORS), dir: 0, moving: false };
    }
  };
}
// Buttons pressed during a ride wait their turn. The same floor is never queued twice.
export function press(lift, floor) {
  floor = clamp(Math.round(floor) || 1, 1, FLOORS);
  const last = lift.queue.length ? lift.queue[lift.queue.length - 1] : (lift.ride ? lift.ride.to : lift.floor);
  return floor === last ? lift : { ...lift, queue: [...lift.queue, floor].slice(-3) };
}
export function step(lift, dt) {
  let l = { ...lift };
  if (!l.ride) {
    if (!l.queue.length) return l;
    l.ride = ride(l.floor, l.queue[0]); l.queue = l.queue.slice(1); l.t = 0;
  }
  l.t += dt;
  const s = l.ride.at(l.t); l.pos = s.floor; l.open = s.open; l.dir = s.dir; l.moving = s.moving;
  if (l.t >= l.ride.total) { l.floor = l.ride.to; l.ride = null; l.arrived = true; } else l.arrived = false;
  return l;
}
export const newLift = floor => ({ floor, pos: floor, open: 1, dir: 0, moving: false, ride: null, queue: [], t: 0, arrived: false });

// ---- your own flat ----
export const PAPERS = ['grey', 'blue', 'green', 'brown', 'baker', 'plants', 'night', 'kids', 'dusk', 'plaster'];
export const DOORS_ = ['#d2452a', '#e3a62e', '#2f7f79', '#2f4f7d', '#e79f98', '#6d5a86', '#f0eadb', '#2b2a2e'];
export const THINGS = 5, MAT_MAX = 14, NAME_MAX = 14;
const tidy = (s, n) => [...String(s ?? '').replace(/[\u0000-\u001f\u007f<>]/g, '').replace(/\s+/g, ' ').trimStart()].slice(0, n).join('');
export function home(o = {}) {
  o = o && typeof o === 'object' ? o : {};
  const pick = (v, n, d) => (Number.isInteger(v) && v >= 0 && v < n ? v : d);
  return { flat: TO_LET.includes(o.flat) ? o.flat : 4, paper: pick(o.paper, PAPERS.length, 1), door: pick(o.door, DOORS_.length, 2),
    thing: pick(o.thing, THINGS + 1, 1), mat: tidy(o.mat ?? 'HELLO', MAT_MAX), name: tidy(o.name, NAME_MAX), in: !!o.in };
}
const b64 = s => btoa(String.fromCharCode(...new TextEncoder().encode(s))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const un64 = s => new TextDecoder('utf-8', { fatal: true }).decode(Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0)));
export const toLink = h => b64(JSON.stringify([h.flat, h.paper, h.door, h.thing, h.mat, h.name]));
export function fromLink(s) {
  try {
    const a = JSON.parse(un64(s)); if (!Array.isArray(a) || !TO_LET.includes(a[0])) return null;
    return home({ flat: a[0], paper: a[1], door: a[2], thing: a[3], mat: a[4], name: a[5], in: true });
  } catch { return null; }
}

// ---- the caretaker's desk ----
export const SLOTS = ['10:00', '11:30', '14:00', '16:30'];
export const newDesk = () => ({ let: [], book: [{ id: 1, flat: 9, name: 'Mina', day: 1, slot: 1, state: 'new' }, { id: 2, flat: 4, name: 'Joel', day: 2, slot: 3, state: 'yes' }], next: 3 });
export function desk(o) {
  const d = newDesk(); if (!o || !Array.isArray(o.book) || !Array.isArray(o.let)) return d;
  const book = o.book.filter(b => b && TO_LET.includes(b.flat) && SLOTS[b.slot] && [1, 2, 3].includes(b.day) && ['new', 'yes', 'no'].includes(b.state)).map(b => ({ ...b, name: tidy(b.name, NAME_MAX) }));
  return { let: o.let.filter(n => TO_LET.includes(n)), book, next: Math.max(3, ...book.map(b => b.id + 1)) };
}
export const taken = (d, flat, day, slot) => d.book.some(b => b.flat === flat && b.day === day && b.slot === slot && b.state !== 'no');
export function ask(d, { flat, name, day, slot }) {
  name = tidy(name, NAME_MAX).trim();
  if (!name) return { desk: d, error: 'name' };
  if (d.let.includes(flat)) return { desk: d, error: 'let' };
  if (taken(d, flat, day, slot)) return { desk: d, error: 'taken' };
  return { desk: { ...d, book: [...d.book, { id: d.next, flat, name, day, slot, state: 'new', mine: true }], next: d.next + 1 } };
}
export const answer = (d, id, state) => ({ ...d, book: d.book.map(b => (b.id === id ? { ...b, state } : b)) });
export const setLet = (d, flat, on) => ({ ...d, let: on ? [...new Set([...d.let, flat])] : d.let.filter(n => n !== flat) });
