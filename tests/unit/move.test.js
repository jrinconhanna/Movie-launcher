const test = require('node:test'), assert = require('node:assert/strict'), L = require('../../logic.js');
const S = { move: { a: { k: 'r', n: 25, day: '2026-12-30', at: 5 }, b: { k: 'm', n: 10, day: '2026-12-28', at: 5 }, c: { k: 'r', n: 5, day: '2026-12-27', at: 5 }, d: { k: 'r', n: 0, day: '2026-12-30', at: 9 } } };
test('MV1 moved points count in their own week, Monday to Sunday, and stay spent', () => {
  const w = new Date('2027-01-03T12:00:00'), n = new Date('2027-01-04T12:00:00'), l = new Date('2026-12-27T12:00:00');
  assert.deepEqual([L.mvWk(S, 'r', w), L.mvWk(S, 'm', w), L.mvWk(S, 'r', n), L.mvWk(S, 'r', l), L.mvAll(S)], [25, 10, 0, 5, 40]); assert.deepEqual([L.mvWk({}, 'r', w), L.mvAll(null)], [0, 0]);
});
test('MV2 merge: every run kept once, newest save wins (Undo), books still merge', () => {
  const u = { move: { a: { k: 'r', n: 0, day: '2026-12-30', at: 6 } }, books: { x: { done: 5, at: 1 } } }; const m = L.rdMerge(S, u);
  assert.equal(L.mvAll(m), 15); assert.equal(L.mvAll(L.rdMerge(u, S)), 15); assert.equal(L.mvAll(L.rdMerge(m, m)), 15); assert.equal(m.books.x.done, 5); assert.equal('move' in L.rdMerge({}, {}), false);
});
