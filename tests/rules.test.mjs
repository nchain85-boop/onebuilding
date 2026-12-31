import test from 'node:test'; import a from 'node:assert/strict'; import * as R from '../js/rules.js';
test('filling runs from nobody to everybody, one after another', () => {
  a.equal(R.countIn(R.fill(0)), 0); a.equal(R.countIn(R.fill(1)), 8); a.ok(Object.values(R.fill(1)).every(v => v === 1)); a.ok(!(4 in R.fill(1)));
  let last = -1; for (let g = 0; g <= 1; g += .01) { const c = R.countIn(R.fill(g)); a.ok(c >= last); last = c; }
  const f = R.fill(.4); for (let i = 1; i < 8; i++) a.ok(f[R.ORDER[i - 1]] >= f[R.ORDER[i]]);
});
test('the lift never moves with its doors open', () => {
  for (const [f, t] of [[1, 5], [3, 2], [5, 1]]) { const r = R.ride(f, t); for (let s = 0; s <= r.total + .5; s += .01) { const x = r.at(s); if (x.moving) a.equal(x.open, 0); a.ok(x.floor >= 1 && x.floor <= 5); if (x.open > 0) a.ok(Number.isInteger(x.floor)); } a.equal(r.at(r.total).floor, t); a.equal(r.at(r.total).open, 1); }
});
test('buttons pressed mid-ride wait their turn', () => {
  let l = R.press(R.newLift(3), 5); l = R.step(l, .1); l = R.press(l, 1); l = R.press(l, 1); a.deepEqual(l.queue, [1]);
  const stops = []; for (let i = 0; i < 2000; i++) { l = R.step(l, .02); if (l.arrived) { stops.push(l.floor); l.arrived = false; } } a.deepEqual(stops, [5, 1]);
  a.equal(R.press(R.newLift(3), 3).queue.length, 0); a.equal(R.press(R.newLift(3), 99).queue[0], 5);
});
test('a shared link brings back the same home, and a broken one is ignored', () => {
  const h = R.home({ flat: 9, paper: 6, door: 3, thing: 4, mat: '你好 🍞', name: 'Zoë', in: true }); a.deepEqual(R.fromLink(R.toLink(h)), h);
  for (const s of ['', 'x', '%%%', 'W10', R.toLink({ ...h, flat: 5 }), 'eyJhIjoxfQ']) a.equal(R.fromLink(s), null);
  const odd = R.fromLink(R.toLink({ ...h, paper: 99, door: -1, thing: 'x', mat: 'x'.repeat(500), name: null })); a.equal(odd.paper, 1); a.equal(odd.mat.length, R.MAT_MAX); a.equal(odd.name, '');
  a.ok(!R.home({ mat: '<b>hi' }).mat.includes('<')); a.equal(R.home(null).flat, 4);
});
test('a viewing needs a name, a free time and a flat that is still to let', () => {
  const d = R.newDesk(); a.equal(R.ask(d, { flat: 4, name: '  ', day: 1, slot: 0 }).error, 'name'); a.equal(R.ask(d, { flat: 9, name: 'Al', day: 1, slot: 1 }).error, 'taken');
  a.equal(R.ask(R.setLet(d, 4, true), { flat: 4, name: 'Al', day: 1, slot: 0 }).error, 'let');
  const r = R.ask(d, { flat: 4, name: 'Al', day: 1, slot: 0 }).desk; a.equal(r.book.length, 3); a.equal(R.answer(r, 3, 'yes').book[2].state, 'yes');
  a.ok(!R.taken(R.answer(d, 1, 'no'), 9, 1, 1)); a.deepEqual(R.desk('junk').book.length, 2); a.equal(R.desk({ let: [4, 77], book: [{ flat: 1 }] }).let.length, 1);
});
