// layer: unit
// V3.7.3 (9 Dec): points lock, pure logic from logic.js. Run: node --test tests/unit
const test = require('node:test'), assert = require('node:assert/strict'), L = require('../../logic.js');

test('PL1 locks at -40 and below', () => {
  assert.equal(L.ptLock(false, -40), true);
  assert.equal(L.ptLock(false, -55), true);
  assert.equal(L.ptLock(false, -39), false);
});
test('PL2 once locked, it stays locked until the balance is back to 0', () => {
  assert.equal(L.ptLock(true, -39), true);
  assert.equal(L.ptLock(true, -1), true);
  assert.equal(L.ptLock(true, 0), false);
  assert.equal(L.ptLock(true, 12), false);
});
test('PL3 not locked stays open between -39 and -1', () => {
  assert.equal(L.ptLock(false, -20), false);
});
test('PL4 no balance yet keeps the state', () => {
  assert.equal(L.ptLock(true, undefined), true);
  assert.equal(L.ptLock(false, NaN), false);
});
test('PL5 only Fun locks: Tech, Playlists and Business docs stay open', () => {
  assert.equal(L.ptLocked({ kind: 'learn' }, true), false);
  assert.equal(L.ptLocked({ group: 'Docs', category: 'Business' }, true), false);
  assert.equal(L.ptLocked({ group: 'Docs', category: 'Tennis' }, true), true);
  assert.equal(L.ptLocked({ group: 'Movies', kind: 'movie' }, true), true);
  assert.equal(L.ptLocked({ group: 'Movies', kind: 'movie' }, false), false);
});
