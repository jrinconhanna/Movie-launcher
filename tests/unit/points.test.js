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
const BD = d => new Date(d + 'T12:00:00'), BC = x => JSON.parse(JSON.stringify(x)), BI = ['a', 'b', 'c'];
test('U20 finish bonus: 10%, in the week the last unwatched video ends; the minutes stay as they were', () => {
  const log = { d1: { '2026-12-24': { g: 600 } } };
  assert.equal(L.bnPts(1278 * 60), 128);
  assert.equal(L.bnEnd(log, 'P', 'b', BI, false, 50, '2026-12-23').paid, false);
  assert.equal(L.bnEnd(log, 'P', 'c', BI, true, 50, '2026-12-24').paid, true);
  assert.equal(L.bnWk(log, BD('2026-12-27')), 50); assert.equal(L.bnWk(log, BD('2026-12-28')), 0);
  assert.equal(L.ptBalWk(log, true, BD('2026-12-24')), 20);
  assert.deepEqual(L.ptWeek(log, BD('2026-12-24')), { g: 10, gf: 0, f: 0 });
});
test('U21 a replay pays again only when the whole playlist is done, in any order, over weeks; the same video twice counts once', () => {
  const log = {}, end = (id, day) => L.bnEnd(log, 'P', id, BI, false, 50, day).paid;
  L.bnEnd(log, 'P', 'c', BI, true, 50, '2026-12-24');
  assert.deepEqual([end('c', '2026-12-24'), end('c', '2026-12-24'), end('a', '2026-12-25')], [false, false, false]);
  assert.equal(end('b', '2026-12-29'), true); assert.equal(L.bnRound(log, 'P'), 3);
  assert.equal(L.bnWk(log, BD('2026-12-24')), 50); assert.equal(L.bnWk(log, BD('2026-12-29')), 50);
  assert.equal(end('a', '2026-12-30'), false);
  const one = {}; ['x', 'x', 'x'].forEach(i => L.bnEnd(one, 'One', i, ['x'], false, 6, '2026-12-24')); assert.equal(L.bnWk(one, BD('2026-12-24')), 18);
});
test('U22 Undo takes the video and its bonus off on every device; finishing it again pays again; a round can be shared by two devices', () => {
  const a = {}, D = BD('2026-12-24'); let u = L.bnEnd(a, 'P', 'c', BI, true, 50, '2026-12-24');
  const b = {}; L.ptMergeInto(b, BC(a)); assert.equal(L.bnWk(b, D), 50);
  L.bnUndo(a, u); assert.equal(L.bnWk(a, D), 0); assert.equal(L.ptMergeInto(a, BC(b)), true); assert.equal(L.bnWk(a, D), 0);
  L.ptMergeInto(b, BC(a)); assert.equal(L.bnWk(b, D), 0); assert.equal(L.ptMergeInto(b, BC(a)), false);
  L.bnEnd(b, 'P', 'c', BI, true, 50, '2026-12-24'); assert.equal(L.bnWk(b, D), 50);
  const m = BC(b), i = BC(b); L.bnEnd(m, 'P', 'a', BI, false, 50, '2026-12-24'); L.bnEnd(i, 'P', 'b', BI, false, 50, '2026-12-24'); L.ptMergeInto(i, BC(m));
  assert.equal(L.bnEnd(i, 'P', 'c', BI, false, 50, '2026-12-24').paid, true); assert.equal(L.bnWk(i, D), 100);
});
test('U23 the bonus for 🔥 leaves out the Playlists category, first round and replays', () => {
  const log = {}, e = (p, b) => L.bnEnd(log, p, 'x', ['x'], true, b, '2026-12-24');
  e('TOC/GSP Series', 128); e('Steve Jobs', 7); e('Playlists/Backlog/Ryan Serhant', 6); e('Playlists/Backlog/Ryan Serhant', 6);
  assert.equal(L.bnWk(log, BD('2026-12-24')), 147); assert.equal(L.bnWk(log, BD('2026-12-24'), true), 135); assert.equal(L.bnWk(log, BD('2026-12-29'), true), 0);
});
const PK = (...a) => a.map(([id, m, d]) => ({ id, s: m * 60, d: !!d }));
test('U25 my small playlist pays 10% of its minutes when every pick is finished; each finished play counts for one small playlist; the folder pays on top', () => {
  const log = {}, D = BD('2026-12-25'), day = '2026-12-25', end = (id, vs, first) => L.pkEnd(log, 'P', id, vs, first, day);
  assert.equal(L.pkPts(log, 'P', PK(['a', 89], ['b', 27], ['c', 88])), 20);
  assert.equal(end('a', PK(['a', 89, 1], ['b', 27], ['c', 88])).paid, false); assert.equal(L.pkPts(log, 'P', PK(['a', 89, 1], ['b', 27], ['c', 88])), 20);
  assert.equal(end('b', PK(['a', 89, 1], ['b', 27, 1], ['c', 88])).paid, false);
  assert.equal(end('c', PK(['a', 89, 1], ['b', 27, 1], ['c', 88, 1]), true).paid, true); assert.equal(L.bnWk(log, D), 20);
  assert.equal(L.pkPts(log, 'P', PK(['a', 89, 1], ['d', 40])), 4);                                    // a was used up: only d pays
  assert.equal(end('d', PK(['a', 89, 1], ['d', 40, 1]), true).paid, true); assert.equal(L.bnWk(log, D), 24);
  L.bnEnd(log, 'P', 'd', ['a', 'b', 'c', 'd'], true, 24, day); assert.equal(L.bnWk(log, D), 48);     // the whole folder, on top
});
test('U26 small playlist: a full replay pays again, half a replay pays nothing; Undo takes it off; a video watched before I picked it adds nothing', () => {
  const log = {}, D = BD('2026-12-25'), day = '2026-12-25', S = PK(['a', 60, 1], ['b', 60, 1]), end = (id, vs, first) => L.pkEnd(log, 'P', id, vs, first, day);
  assert.equal(L.pkPts(log, 'P', PK(['a', 60, 1], ['b', 60])), 6);
  let u = end('b', S, true); assert.equal(L.bnWk(log, D), 6); L.bnUndo(log, u); assert.equal(L.bnWk(log, D), 0); end('b', S, true); assert.equal(L.bnWk(log, D), 6);
  end('a', S); assert.equal(L.bnWk(log, D), 6); end('b', S); assert.equal(L.bnWk(log, D), 18);
});
test('U27 small playlist: a play that wasn’t in the one that paid still counts for the next; Playlists folders pay no 🔥; it survives two devices', () => {
  const log = {}, day = '2026-12-25', D = BD(day), P = 'Playlists/Coaching', end = (l, id, vs, first) => L.pkEnd(l, P, id, vs, first, day);
  end(log, 'a', PK(['a', 50, 1], ['b', 50])); end(log, 'b', PK(['b', 50, 1]), true); assert.equal(L.bnWk(log, D), 5);
  assert.equal(L.pkPts(log, P, PK(['a', 50, 1], ['b', 50, 1], ['c', 50])), 10); end(log, 'c', PK(['a', 50, 1], ['c', 50, 1]), true); assert.equal(L.bnWk(log, D), 15); assert.equal(L.bnWk(log, D, true), 0);
  const b = {}; L.ptMergeInto(b, BC(log)); L.ptMergeInto(b, BC(log)); assert.equal(L.bnWk(b, D), 15); assert.equal(L.pkPts(b, P, PK(['a', 50, 1])), 0);
});
test('U28 the bonus for 🔥 can leave out Steve Jobs too, folders and small playlists; ⚡ keeps it', () => {
  const log = {}, D = BD('2026-12-25'); L.bnEnd(log, 'Steve Jobs/Other', 'x', ['x'], true, 7, '2026-12-25'); L.pkEnd(log, 'Steve Jobs/Other', 'x', PK(['x', 50, 1]), true, '2026-12-25'); L.bnEnd(log, 'TOC/GSP Series', 'y', ['y'], true, 128, '2026-12-25');
  assert.equal(L.bnWk(log, D), 140); assert.equal(L.bnWk(log, D, true), 140); assert.equal(L.bnWk(log, D, 2), 128);
});
test('U29 from 25 Dec Tech earns 2 ⚡, Playlists 1, Business docs half; before that, and when off, nothing changes; playlist minutes survive two devices', () => {
  const mk = day => { const l = {}; L.ptAddTo(l, 'x', 'g', 60 * 60, day); L.ptAddTo(l, 'x', 'pl', 20 * 60, day); L.ptAddTo(l, 'x', 'gf', 30 * 60, day); L.ptAddTo(l, 'x', 'f', 10 * 60, day); return l; }; // 40 min Tech, 20 Playlists, 30 Business docs, 10 fun
  const a = mk('2026-12-28'), D = BD('2026-12-30'), F = BD('2026-12-26'); L.ptSetTier(false); assert.equal(L.ptBalWk(a, true, D), 140);
  L.ptSetTier(true); assert.equal(L.ptBalWk(a, true, D), 80 + 20 + 15 - 10); assert.equal(L.ptBalWk(a, false, D), 115); assert.equal(L.ptBalWk(mk('2026-12-25'), true, F), 105); assert.equal(L.ptBalWk(mk('2026-12-24'), true, F), 140);
  const w = mk('2026-12-24'); L.ptMergeInto(w, mk('2026-12-25')); assert.equal(L.ptBalWk(w, true, F), 245); // one week, both rates
  const b = {}; assert.equal(L.ptMergeInto(b, BC(a)), false); assert.equal(L.ptBalWk(b, true, D), 105); const old = BC(a); delete old.x['2026-12-28'].pl; assert.equal(L.ptMergeInto(b, old), true); assert.equal(L.ptBalWk(b, true, D), 105);
  assert.deepEqual(L.ptWeek(a, D), { g: 60, gf: 30, f: 10 }); L.ptSetTier(false);
});
test('SB1 speed bonus: 30% of the minutes, 3 days per hour rounded up, from the day after the clock starts', () => {
  assert.equal(L.spPts(139 * 60), 42); assert.equal(L.spDays(139 * 60), 7); assert.equal(L.spDays(3600), 3); assert.equal(L.spDays(20 * 60), 1); assert.equal(L.spDays(60), 1);
  assert.equal(L.spDue('2026-12-26', 139 * 60), '2027-01-02'); assert.equal(L.spDue('2026-12-26', 139 * 60, '2026-12-27'), '2027-01-03'); assert.equal(L.spDue('2026-12-28', 3600, '2026-12-27'), '2026-12-31');
});
test('SB2 pays on the last day, not the day after, never without a clock, replays too; the next clock starts; undo', () => {
  const p = 'TOC/GSP Series', s = 139 * 60, W = (d) => new Date(d + 'T12:00:00'); let a = {};
  assert.equal(L.spEnd(a, p, 'v1', s, '2026-12-26').paid, 0); assert.equal(L.spGet(a, p), '2026-12-26');
  const u = L.spEnd(a, p, 'v2', s, '2027-01-02'); assert.equal(u.paid, 42); assert.equal(L.bnWk(a, W('2027-01-02'), 2), 42); assert.equal(L.spGet(a, p), '2027-01-02');
  L.spUndo(a, u); assert.equal(L.bnWk(a, W('2027-01-02')), 0); assert.equal(L.spGet(a, p), '2026-12-26');
  assert.equal(L.spEnd(a, p, 'v2', s, '2027-01-02').paid, 42); assert.equal(L.bnWk(a, W('2027-01-02')), 42);
  const r1 = L.spEnd(a, p, 'v2', s, '2027-01-02'); assert.equal(r1.paid, 42); assert.equal(L.bnWk(a, W('2027-01-02'), 2), 84); // a replay the same day
  L.spUndo(a, r1); assert.equal(L.bnWk(a, W('2027-01-02')), 42); assert.equal(L.spEnd(a, p, 'v2', s, '2027-01-03').paid, 42); assert.equal(L.bnWk(a, W('2027-01-03')), 84);
  assert.equal(L.spEnd(a, p, 'v3', s, '2027-01-11').paid, 0);
});
test('SB3 clocks and payments survive the merge between devices; a double start keeps the earlier day', () => {
  const p = 'TOC/X', a = {}, b = {}; L.spSet(a, p, '2026-12-27'); L.spSet(b, p, '2026-12-26'); L.ptMergeInto(a, b); assert.equal(L.spGet(a, p), '2026-12-26');
  L.spEnd(a, p, 'v', 3600, '2026-12-27'); assert.equal(L.ptMergeInto(b, a), false); assert.equal(L.spGet(b, p), '2026-12-27'); assert.equal(L.bnWk(b, new Date('2026-12-27T12:00:00')), 18);
  assert.equal(L.ptBal(a, true), 0); assert.equal(L.bnRound(a, p), 1);
});
test('LN1 a podcast bonus counts as 🔥 only, not as ⚡', () => {
  const a = {}, W = new Date('2026-12-29T12:00:00'), p = 'radio/lenny', vs = [{ id: 'a', s: 82 * 60, d: false }, { id: 'b', s: 59 * 60, d: false }]; L.spSet(a, p, '2026-12-27');
  assert.equal(L.pkPts(a, p, vs), 14); assert.equal(L.spEnd(a, p, 'a', 82 * 60, '2026-12-29').paid, 25); L.pkEnd(a, p, 'a', vs, false, '2026-12-29'); assert.equal(L.bnWk(a, W, 2), 25);
  vs[0].d = true; assert.equal(L.spEnd(a, p, 'b', 59 * 60, '2026-12-29').paid, 18); L.pkEnd(a, p, 'b', vs, true, '2026-12-29'); assert.equal(L.bnWk(a, W, 2), 57); assert.equal(L.bnWk(a, W), 0);
});
test('OC1 bnRad is only the podcast part of the bonuses', () => {
  const a = {}, W = new Date('2026-12-29T12:00:00'); L.spSet(a, 'radio/lenny', '2026-12-27'); L.spSet(a, 'TOC/X', '2026-12-27');
  assert.equal(L.spEnd(a, 'radio/lenny', 'a', 3600, '2026-12-29').paid, 18); assert.equal(L.spEnd(a, 'TOC/X', 'v', 3600, '2026-12-29').paid, 18);
  assert.equal(L.bnRad(a, W), 18); assert.equal(L.bnWk(a, W), 18); assert.equal(L.bnWk(a, W, 2), 36);
});
