// layer: unit
// V-Test1.1 (3 Dec): points for learning (V3.7), pure logic from logic.js, no browser. Run: node --test tests/unit
const test = require('node:test'), assert = require('node:assert/strict'), L = require('../../logic.js');
const day = (y, m, d) => new Date(y, m - 1, d, 12);

test('U1 groups: Tech and Playlists = Growth, Business docs = Growth-fun, the rest = Fun', () => {
  assert.equal(L.ptGrp({ kind: 'learn' }), 'g');
  assert.equal(L.ptGrp({ group: 'Docs', category: 'Business', kind: 'movie' }), 'gf');
  assert.equal(L.ptGrp({ group: 'Docs', category: 'Tennis', kind: 'tv' }), 'f');
  assert.equal(L.ptGrp({ group: 'Movies', kind: 'movie' }), 'f');
  assert.equal(L.ptGrp(null), 'f');
});
test('U2 points per minute: Growth 2, Growth-fun 1, Fun 0', () => {
  assert.deepEqual([L.ptRate({ kind: 'learn' }), L.ptRate({ group: 'Docs', category: 'Business' }), L.ptRate({ group: 'Series' })], [2, 1, 0]);
});
test('U3 balance = 2 x Growth + 1 x Growth-fun minutes, Fun adds nothing', () => {
  assert.equal(L.ptBal({ a: { '2026-12-03': { g: 600, gf: 300, f: 180 } } }), 25);
});
test('U4 balance adds every device and every day since 3 Dec, nothing before', () => {
  assert.equal(L.ptBal({ a: { '2026-12-03': { g: 60 } , '2026-12-02': { g: 6000 } }, b: { '2026-12-04': { g: 120 } } }), 6);
});
test('U5 balance rounds down to whole points', () => {
  assert.equal(L.ptBal({ a: { '2026-12-03': { g: 59 } } }), 1);
  assert.equal(L.ptBal({ a: { '2026-12-03': { g: 29 } } }), 0);
});
test('U5b spend (V3.7.2): Fun minutes are taken off the balance', () => {
  assert.equal(L.ptBal({ a: { '2026-12-03': { g: 600, gf: 300, f: 180 } } }, true), 22);
  assert.equal(L.ptBal({ a: { '2026-12-03': { g: 600, gf: 300, f: 180 } } }, false), 25);
});
test('U5c spend: the balance can go below 0, whole minutes only', () => {
  assert.equal(L.ptBal({ a: { '2026-12-03': { g: 60, f: 900 } } }, true), -13);
  assert.equal(L.ptBal({ a: { '2026-12-03': { f: 59 } } }, true), 0);
  assert.equal(L.ptBal({ a: { '2026-12-02': { f: 6000 } } }, true), 0);
});
test('U6 adding seconds goes to today, this device, that group; rounded to 0.1 s', () => {
  const log = {};
  assert.equal(L.ptAddTo(log, 'd1', 'g', 1.234, '2026-12-03'), true);
  L.ptAddTo(log, 'd1', 'g', 2, '2026-12-03');
  assert.deepEqual(log, { d1: { '2026-12-03': { g: 3.2 } } });
});
test('U7 nothing added for 0 or negative seconds, or an unknown group', () => {
  const log = {};
  assert.equal(L.ptAddTo(log, 'd1', 'g', 0), false);
  assert.equal(L.ptAddTo(log, 'd1', 'g', -5), false);
  assert.equal(L.ptAddTo(log, 'd1', 'x', 5), false);
  assert.deepEqual(log, {});
});
test('U8 merge: another device is added; the bigger number wins per day and group', () => {
  const log = { d1: { '2026-12-03': { g: 100, f: 50 } } };
  L.ptMergeInto(log, { d1: { '2026-12-03': { g: 40, f: 90 } }, d2: { '2026-12-03': { gf: 300 } } });
  assert.deepEqual(log, { d1: { '2026-12-03': { g: 100, f: 90 } }, d2: { '2026-12-03': { gf: 300 } } });
});
test('U9 merge says to push back only when ours has something the other copy lacks', () => {
  assert.equal(L.ptMergeInto({ d1: { '2026-12-03': { g: 100 } } }, { d1: { '2026-12-03': { g: 40 } } }), true);
  assert.equal(L.ptMergeInto({ d1: { '2026-12-03': { g: 40 } } }, { d1: { '2026-12-03': { g: 100 } } }), false);
  assert.equal(L.ptMergeInto({}, null), false);
});
test('U10 merge never lowers a number and leaves the other copy untouched', () => {
  const R = { d1: { '2026-12-03': { g: 1 } } }, log = { d1: { '2026-12-03': { g: 5 } } };
  L.ptMergeInto(log, R);
  assert.equal(log.d1['2026-12-03'].g, 5); assert.equal(R.d1['2026-12-03'].g, 1);
});
test('U11 first-version logs (one weighted number a day) read as Growth', () => {
  assert.deepEqual(L.ptFix({ old: { '2026-12-03': 120 } }), { old: { '2026-12-03': { g: 60 } } });
  const log = {}; L.ptMergeInto(log, { old: { '2026-12-03': 120 } });
  assert.deepEqual(log, { old: { '2026-12-03': { g: 60 } } });
});
test('U12 the week runs Monday to Sunday', () => {
  assert.deepEqual(L.ptWeekRange(day(2026, 12, 3)), ['2026-11-30', '2026-12-06']);
  assert.deepEqual(L.ptWeekRange(day(2026, 12, 6)), ['2026-11-30', '2026-12-06']);
  assert.deepEqual(L.ptWeekRange(day(2026, 12, 7)), ['2026-12-07', '2026-12-13']);
});
test('U13 week totals in minutes per group, only this week, every device', () => {
  const log = { a: { '2026-12-01': { g: 600, f: 180 }, '2026-11-29': { g: 6000 } }, b: { '2026-12-06': { gf: 300 } } };
  assert.deepEqual(L.ptWeek(log, day(2026, 12, 3)), { g: 10, gf: 5, f: 3 });
});
test('U14 only real watching counts: normal play yes; skips, rewinds, pauses and gaps no', () => {
  assert.equal(L.ptCount(0.25, 0.25), 0.25);
  assert.equal(L.ptCount(300, 0.25), 0);
  assert.equal(L.ptCount(-10, 0.25), 0);
  assert.equal(L.ptCount(0, 5), 0);
  assert.equal(L.ptCount(2.5, 1), 0);
});
test('U15 day keys are local dates (YYYY-MM-DD)', () => {
  assert.equal(L.ptDay(day(2026, 1, 5)), '2026-01-05');
});

// 8 Dec 22:24 Javier: movie points weekly, Monday to Sunday, from 0 each Monday
test('ptBalWk: only this week counts, fun costs 1 a minute', () => {
  const L2 = { a: { '2026-12-06': { f: 540 }, '2026-12-07': { f: 540 }, '2026-12-08': { g: 0 } } };
  assert.equal(L.ptBalWk(L2, true, new Date('2026-12-08T22:00:00')), -9);
  assert.equal(L.ptBal(L2, true), -18);
  assert.equal(L.ptBalWk({ a: { '2026-12-14': { g: 60, gf: 60 } } }, true, new Date('2026-12-14T09:00:00')), 3);
  assert.equal(L.ptBalWk({ a: { '2026-12-08': { g: 600 } } }, true, new Date('2026-12-14T09:00:00')), 0);
});
test('U20 finish bonus: 10% of the minutes, once, in the week it was paid, and the minutes stay as they were', () => {
  const log = { d1: { '2026-12-24': { g: 600 } } }, D = d => new Date(d + 'T12:00:00');
  assert.equal(L.bnPts(1278 * 60), 128);
  assert.equal(L.bnPay(log, 'TOC/GSP Series', 128, '2026-12-24'), true);
  assert.equal(L.bnPay(log, 'TOC/GSP Series', 128, '2026-12-29'), false);
  assert.equal(L.bnPay(log, 'TOC/Empty', 0, '2026-12-24'), false);
  assert.equal(L.bnWk(log, D('2026-12-27')), 128);
  assert.equal(L.bnWk(log, D('2026-12-28')), 0);
  assert.equal(L.ptBalWk(log, true, D('2026-12-24')), 20);
  assert.deepEqual(L.ptWeek(log, D('2026-12-24')), { g: 10, gf: 0, f: 0 });
});
test('U21 finish bonus: Undo takes it off on every device, and finishing again pays again', () => {
  const a = {}, D = new Date('2026-12-24T12:00:00'), cp = x => JSON.parse(JSON.stringify(x));
  L.bnPay(a, 'P', 50, '2026-12-24'); const b = {}; L.ptMergeInto(b, cp(a)); assert.equal(L.bnWk(b, D), 50);
  L.bnUndo(a, 'P'); assert.equal(L.bnWk(a, D), 0);
  assert.equal(L.ptMergeInto(a, cp(b)), true); assert.equal(L.bnWk(a, D), 0);
  L.ptMergeInto(b, cp(a)); assert.equal(L.bnWk(b, D), 0); assert.equal(L.ptMergeInto(b, cp(a)), false);
  assert.equal(L.bnPay(b, 'P', 50, '2026-12-24'), true); assert.equal(L.bnWk(b, D), 50);
});
