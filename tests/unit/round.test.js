const test = require('node:test'), assert = require('node:assert/strict'), L = require('../../logic.js');
const m = x => L.spDays(x * 60);
test('RD1 days for the speed bonus: up to half a day rounds down, more rounds up, never under 1; off = always up', () => {
  const T = [5, 30, 31, 60, 70, 71, 82, 90, 91, 139];
  L.spHalf(true); assert.deepEqual(T.map(m), [1, 1, 2, 3, 3, 4, 4, 4, 5, 7]); assert.equal(L.spDue('2026-12-27', 82 * 60), '2026-12-31');
  L.spHalf(false); assert.deepEqual(T.map(m), [1, 2, 2, 3, 4, 4, 5, 5, 5, 7]); assert.equal(L.spDue('2026-12-27', 82 * 60), '2027-01-01');
});
