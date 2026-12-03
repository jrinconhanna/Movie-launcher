// layer: unit
// V4.2 piece 1 (4 Dec): who's watching. Each person has their own space on the device; Javier keeps today's.
const test = require('node:test'), assert = require('node:assert/strict'), L = require('../../logic.js');

test('U1 only Javier and Chrissi are profiles', () => {
  assert.equal(L.profOk('javier'), true); assert.equal(L.profOk('chrissi'), true);
  assert.equal(L.profOk('pick'), false); assert.equal(L.profOk(null), false); assert.equal(L.profOk('Chrissi'), false);
});
test('U2 Javier keeps today’s keys, so live and staging share his data', () => {
  for (const k of ['proto2', 'trakt-token', 'jf_s', 'ptlog', 'ownrate']) assert.equal(L.profKey('javier', k), k);
});
test('U3 Chrissi’s keys carry her name', () => {
  assert.equal(L.profKey('chrissi', 'proto2'), 'chrissi:proto2');
  assert.equal(L.profKey('chrissi', 'jf_s'), 'chrissi:jf_s');
});
test('U4 before anyone is picked, nothing is read from or written to anyone’s space', () => {
  assert.equal(L.profKey('pick', 'proto2'), 'pick:proto2');
});
test('U5 the device keeps who was picked, outside anyone’s space', () => {
  assert.equal(L.profKey('chrissi', 'ff-profile'), 'ff-profile'); assert.equal(L.profKey('javier', 'ff-profile'), 'ff-profile');
});
test('U6 Chrissi never sees Javier’s sign-ins or lists, Javier never sees hers', () => {
  const stored = ['trakt-token', 'jf_s', 'proto2', 'chrissi:trakt-token', 'chrissi:proto2', 'ff-profile'];
  const sees = p => stored.filter(k => L.profSees(p, k));
  assert.deepEqual(sees('chrissi'), ['chrissi:trakt-token', 'chrissi:proto2', 'ff-profile']);
  assert.deepEqual(sees('javier'), ['trakt-token', 'jf_s', 'proto2', 'ff-profile']);
});
test('U7 every key a profile writes is one it can see back (no leaks across)', () => {
  for (const p of ['javier', 'chrissi']) for (const k of ['proto2', 'trakt-token', 'ptlog', 'ff-profile'])
    assert.equal(L.profSees(p, L.profKey(p, k)), true, p + ' ' + k);
  assert.equal(L.profSees('javier', L.profKey('chrissi', 'trakt-token')), false);
  assert.equal(L.profSees('chrissi', L.profKey('javier', 'trakt-token')), false);
});
