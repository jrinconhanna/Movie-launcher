const test = require('node:test'), assert = require('node:assert/strict'), L = require('../../logic.js');
const B = { ch: 27, done: 5, got: 45, from: '2026-12-27', pts: 30, fast: 15, per: 6.8 };
test('BK1 goals of 5 chapters: 6 to 10, then on, the last one pays for its 2 chapters', () => {
  let v = L.bkView(B), s = null; const seen = [];
  while (!v.end) { seen.push([v.what, v.pts, v.fast]); s = L.bkDone(v, true, '2026-12-28', 1); v = L.bkView(B, s); }
  assert.deepEqual(seen, [['chapters 6 to 10', 30, 15], ['chapters 11 to 15', 30, 15], ['chapters 16 to 20', 30, 15], ['chapters 21 to 25', 30, 15], ['chapters 26 and 27', 12, 6]]);
  assert.deepEqual([v.done, v.got, v.at, v.to, v.line], [27, 243, 0, 0, 'Read']);
});
test('BK2 late pays only the points; the new goal starts that day', () => { assert.deepEqual(L.bkDone(L.bkView(B), false, '2027-01-05', 7), { done: 10, got: 75, from: '2027-01-05', at: 7 }); });
test('BK3 time left goes down; older saves never take chapters away', () => {
  assert.equal(L.bkView(B).line, 'About 2\u00bd hours left'); assert.equal(L.bkView(B, { done: 10, got: 90, from: '2026-12-28' }).line, 'About 2 hours left'); assert.equal(L.bkView(B, { done: 25, got: 225, from: '2026-12-28' }).line, 'Less than half an hour left'); assert.equal(L.bkView(B, { done: 0, got: 0, from: '2026-12-26' }).done, 5);
});
test('BK4 books merge, newest save wins, none stays none', () => {
  const a = { books: { x: { done: 10, at: 5 } } }, b = { books: { x: { done: 5, at: 9 }, y: { done: 1, at: 1 } } };
  assert.deepEqual(L.rdMerge(a, b).books, b.books); assert.deepEqual(L.rdMerge(b, a).books, b.books); assert.deepEqual(L.rdMerge({}, a).books, a.books); assert.equal('books' in L.rdMerge({}, {}), false);
});
test('BK5 a book with its own goals follows them: pages, points, time left (Mastering Flow, 1 Jan)', () => {
  const M = { ch: 11, done: 0, pts: 1, fast: 1, goals: [{ to: 2, pg: 36, min: 25 }, { to: 4, pg: 39, min: 26 }, { to: 6, pg: 35, min: 24 }, { to: 8, pg: 44, min: 33 }, { to: 9, pg: 23, min: 17 }, { to: 11, pg: 34, min: 24 }] };
  let v = L.bkView(M), s = null; const seen = [];
  while (!v.end) { seen.push([v.what, v.pts, v.fast, v.line]); s = L.bkDone(v, true, '2027-01-02', 1); v = L.bkView(M, s); }
  assert.deepEqual(seen.map(x => x.slice(0, 3)), [['chapters 1 and 2', 25, 13], ['chapters 3 and 4', 26, 13], ['chapters 5 and 6', 24, 12], ['chapters 7 and 8', 33, 17], ['chapter 9', 17, 9], ['chapters 10 and 11', 24, 12]]);
  assert.equal(seen[0][3], 'About 2\u00bd hours left'); assert.deepEqual([v.done, v.got, v.line], [11, 225, 'Read']);
  assert.deepEqual(L.bkGoals({ ch: 27 }).map(g => [g.to, g.pg]), [[5, 5], [10, 5], [15, 5], [20, 5], [25, 5], [27, 2]]);
});
test('BK6 a goal with its own pay and fast: one chapter each, in time 3 times the late points (1 Jan 21:14)', () => {
  const M = { ch: 2, done: 0, pts: 1, fast: 1, days: 2, goals: [{ to: 1, pg: 15, min: 15, pay: 8, fast: 15 }, { to: 2, pg: 21, min: 20, pay: 10, fast: 20 }] };
  const v = L.bkView(M), late = L.bkDone(v, false, '2027-01-03', 1), fast = L.bkDone(v, true, '2027-01-02', 1), n = L.bkView(M, fast);
  assert.deepEqual([v.what, v.pts, v.fast, late.got, fast.got, n.what, n.pts, n.fast, v.days], ['chapter 1', 8, 15, 8, 23, 'chapter 2', 10, 20, 2]);
});
