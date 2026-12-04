// layer: unit
// V3.7.1 fix (4 Dec): a series counter always counts the season of the next episode, never the whole show.
const test = require('node:test'), assert = require('node:assert/strict'), L = require('../../logic.js');
const S = { 5: Array(10).fill({}), 6: Array(10).fill({}), 1: Array(18).fill({}) };

test('U1 known season size: counts that season', () => {
  assert.deepEqual(L.seasonCount({ s: 1, e: 6, sn: 18, sw: 4 }, S, 0), { n: 4, of: 18 });
});
test('U2 next episode opens a new season with no size yet: the size comes from the episode list (Rick and Morty S6 E1 = 0/10, not 30/50)', () => {
  assert.deepEqual(L.seasonCount({ s: 6, e: 1, sn: 0, sw: 0 }, S, 0), { n: 0, of: 10 });
});
test('U3 the live Trakt list wins when it has more watched in that season', () => {
  assert.deepEqual(L.seasonCount({ s: 1, e: 3, sn: 0, sw: 2 }, S, 3), { n: 3, of: 18 });
});
test('U4 never more watched than the season has', () => {
  assert.deepEqual(L.seasonCount({ s: 5, e: 10, sn: 10, sw: 12 }, S, 0), { n: 10, of: 10 });
});
test('U5 size unknown and no episode list yet: no count (never the whole show)', () => {
  assert.equal(L.seasonCount({ s: 7, e: 1, sn: 0 }, S, 0), null);
  assert.equal(L.seasonCount({ s: 6, e: 1, sn: 0 }, null, 0), null);
  assert.equal(L.seasonCount(null, S, 0), null);
});
test('U6 season size: from the next episode first, else the episode list, else 0', () => {
  assert.equal(L.seasonSize({ s: 6, sn: 12 }, S), 12);
  assert.equal(L.seasonSize({ s: 6, sn: 0 }, S), 10);
  assert.equal(L.seasonSize({ s: 9, sn: 0 }, S), 0);
});
