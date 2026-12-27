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
