// layer: unit
// Podcasts V1.2 (6 Dec): resume, played at the very end, newest save wins, what a row says.
const test = require('node:test'), assert = require('node:assert/strict'), L = require('../../logic.js');
const mm = s => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');
test('U1 resumes 2 s before where I stopped (like movies)', () => {
  assert.equal(L.rdResume({ p: { e: { t: 372, at: 1 } }, played: {} }, 'e', 3600), 370);
});
test('U2 never before 0; never started: from 0', () => {
  assert.equal(L.rdResume({ p: { e: { t: 1, at: 1 } }, played: {} }, 'e', 3600), 0);
  assert.equal(L.rdResume(L.rdEmpty(), 'x', 3600), 0);
});
test('U3 played, or stopped in the last 3 s: starts again from 0', () => {
  assert.equal(L.rdResume({ p: { e: { t: 900, at: 1 } }, played: { e: { on: true, at: 2 } } }, 'e', 3600), 0);
  assert.equal(L.rdResume({ p: { e: { t: 3598, at: 1 } }, played: {} }, 'e', 3600), 0);
});
test('U4 played = the last 3 s of the length the phone hears (ads included), not before', () => {
  assert.equal(L.rdAtEnd(3597, 3600), true);
  assert.equal(L.rdAtEnd(3596, 3600), false);
  assert.equal(L.rdAtEnd(100, NaN), false);
  assert.equal(L.rdAtEnd(100, 0), false);
});
test('U5 newest save wins per episode, in either order', () => {
  const a = { p: { e1: { t: 10, at: 1 }, e2: { t: 50, at: 9 } }, played: {} }, b = { p: { e1: { t: 99, at: 5 }, e2: { t: 70, at: 3 } }, played: { e3: { on: true, at: 4 } } };
  const m = L.rdMerge(a, b);
  assert.equal(m.p.e1.t, 99); assert.equal(m.p.e2.t, 50); assert.equal(m.played.e3.on, true);
  assert.deepEqual(L.rdMerge(b, a), m);
});
test('U6 marking played puts the place back to 0', () => {
  const s = L.rdSetPlayed(L.rdSetPos(L.rdEmpty(), 'e', 1200, 1), 'e', true, 2);
  assert.deepEqual(s.p.e, { t: 0, at: 2 }); assert.equal(s.played.e.on, true);
});
test('U7 a row says played, or where it resumes (from 5 s in), or nothing', () => {
  const s = { p: { a: { t: 752, at: 1 }, b: { t: 3, at: 1 } }, played: { c: { on: true, at: 1 } } };
  assert.equal(L.rdLabel(s, 'a', mm), 'resume at 12:30');
  assert.equal(L.rdLabel(s, 'b', mm), '');
  assert.equal(L.rdLabel(s, 'c', mm), '✓ played');
});
test('U8 the play bar picks the episode I was last in the middle of, never a played one', () => {
  const s = { p: { a: { t: 300, at: 5 }, b: { t: 900, at: 9 }, c: { t: 2, at: 20 } }, played: { b: { on: true, at: 9 } } };
  assert.deepEqual(L.rdLast(s), { id: 'a', t: 300, at: 5 });
  assert.equal(L.rdLast(L.rdEmpty()), null);
});
// V1.3: Now box and Backlog
test('U9 move between Now and Backlog; one list only; before another or at the end', () => {
  let s = L.rdEmpty(); s = L.rdMove(s, 'a', 'now', null, 1); s = L.rdMove(s, 'b', 'now', null, 2); s = L.rdMove(s, 'c', 'now', 'a', 3);
  assert.deepEqual(s.lists.now, ['c', 'a', 'b']);
  s = L.rdMove(s, 'a', 'back', null, 4); assert.deepEqual(s.lists.now, ['c', 'b']); assert.deepEqual(s.lists.back, ['a']); assert.equal(s.lists.at, 4);
  s = L.rdMove(s, 'a', 'feed', null, 5); assert.deepEqual(s.lists.back, []);
});
test('U10 the Now counter counts played ones in Now (0/3 -> 1/3)', () => {
  let s = L.rdEmpty(); ['a', 'b', 'c'].forEach((x, i) => { s = L.rdMove(s, x, 'now', null, i); });
  assert.equal(L.rdNowCount(s).text, '0/3'); s = L.rdSetPlayed(s, 'b', true, 9); assert.equal(L.rdNowCount(s).text, '1/3');
  s = L.rdSetPlayed(s, 'z', true, 9); assert.equal(L.rdNowCount(s).text, '1/3');
});
test('U11 lists: the newest change wins when two devices merge', () => {
  const a = { p: {}, played: {}, lists: { now: ['x'], back: [], at: 5 } }, b = { p: {}, played: {}, lists: { now: [], back: ['x'], at: 9 } };
  assert.deepEqual(L.rdMerge(a, b).lists.back, ['x']); assert.deepEqual(L.rdMerge(b, a).lists.back, ['x']);
  assert.equal(L.rdWhere(L.rdMerge(a, b), 'x'), 'back');
});
// V1.4: fire balance for listening
test('U12 fire: each minute of Tech earns 2, each minute of fun takes 1; can go below 0', () => {
  let s = L.rdEmpty(); s = L.rdPtsAdd(s, 'iphone', '2026-12-07', 'g', 600); assert.equal(L.rdFire(s), 20);
  s = L.rdPtsAdd(s, 'mac', '2026-12-07', 'f', 1800); assert.equal(L.rdFire(s), -10);
});
test('U13 fire: counts from 6 Dec; minutes before that earn nothing; part minutes round down', () => {
  let s = L.rdEmpty(); s = L.rdPtsAdd(s, 'a', '2026-12-05', 'g', 6000); s = L.rdPtsAdd(s, 'a', '2026-12-06', 'g', 119); assert.equal(L.rdFire(s), 2);
});
test('U14 fire: this week (Mon–Sun) in minutes', () => {
  let s = L.rdEmpty(); s = L.rdPtsAdd(s, 'a', '2026-12-07', 'g', 600); s = L.rdPtsAdd(s, 'a', '2026-12-13', 'f', 120); s = L.rdPtsAdd(s, 'a', '2026-12-14', 'g', 6000);
  assert.deepEqual(L.rdFireWeek(s, '2026-12-10'), { g: 10, f: 2 });
});
test('U15 fire: merging two copies keeps the bigger count per device and day', () => {
  const a = L.rdPtsAdd(L.rdEmpty(), 'a', '2026-12-07', 'g', 600), b = L.rdPtsAdd(L.rdPtsAdd(L.rdEmpty(), 'a', '2026-12-07', 'g', 300), 'b', '2026-12-07', 'g', 60);
  assert.equal(L.rdFire(L.rdMerge(a, b)), 22);
});

test('V2.3 per-show lists merge on their own (newest per show); Founders lists apart', () => {
  const a = { p: {}, played: {}, lists: { now: ['f1'], back: [], at: 5 }, sl: { lenny: { now: ['l1'], back: [], at: 10 }, rogan: { now: ['r1'], back: [], at: 3 } } };
  const b = { p: {}, played: {}, lists: { now: ['f2'], back: [], at: 1 }, sl: { lenny: { now: ['l2'], back: [], at: 20 } } };
  const m = L.rdMerge(a, b);
  assert.deepEqual([m.sl.lenny.now, m.sl.rogan.now, m.lists.now], [['l2'], ['r1'], ['f1']]);
  assert.deepEqual(L.rdMerge(b, a), m);
});

test('8 Dec: the fire chip is this week (Mon–Sun), fresh from 8 Dec; Monday starts at 0 again', () => {
  let s = L.rdEmpty(); s = L.rdPtsAdd(s, 'a', '2026-12-07', 'f', 3800); s = L.rdPtsAdd(s, 'a', '2026-12-08', 'g', 600); s = L.rdPtsAdd(s, 'a', '2026-12-14', 'g', 60);
  assert.equal(L.rdFireWk(s, '2026-12-08'), 20); assert.equal(L.rdFireWk(s, '2026-12-13'), 20); assert.equal(L.rdFireWk(s, '2026-12-14'), 2);
  assert.deepEqual(L.rdWeekSpan('2026-12-08'), ['2026-12-08', '2026-12-13']); assert.deepEqual(L.rdWeekSpan('2026-12-16'), ['2026-12-14', '2026-12-20']);
});

test('8 Dec 13:30: 0 from now: seconds already counted that day are the starting line; later minutes count', () => {
  let s = L.rdEmpty(); s = L.rdPtsAdd(s, 'a', '2026-12-08', 'f', 3000); const z = L.rdDaySecs(s, '2026-12-08');
  assert.equal(L.rdFireWk(s, '2026-12-08', z), 0); s = L.rdPtsAdd(s, 'a', '2026-12-08', 'g', 300); s = L.rdPtsAdd(s, 'a', '2026-12-08', 'f', 120);
  assert.equal(L.rdFireWk(s, '2026-12-08', z), 8); s = L.rdPtsAdd(s, 'a', '2026-12-15', 'g', 60); assert.equal(L.rdFireWk(s, '2026-12-15', z), 2);
});
test('U8b staging: when the last thing played is finished, the bar shows nothing (10 Dec)', () => {
  const s = { p: { a: { t: 78, at: 5 }, b: { t: 0, at: 9 } }, played: { b: { on: true, at: 9 } } };
  assert.equal(L.rdLast(s, true), null);
  assert.deepEqual(L.rdLast(s), { id: 'a', t: 78, at: 5 });
  const s2 = { p: { a: { t: 78, at: 12 }, b: { t: 0, at: 9 } }, played: { b: { on: true, at: 9 } } };
  assert.deepEqual(L.rdLast(s2, true), { id: 'a', t: 78, at: 12 });
});
test('U9b staging: one played episode alone in Now rolls on; a group in Now stays (10 Dec)', () => {
  const pl = { a: { on: true, at: 1 } };
  assert.deepEqual(L.rdRoll1({ now: ['a'], back: ['b', 'c'], at: 0 }, pl, 5), { now: ['b'], back: ['c'], at: 5 });
  assert.deepEqual(L.rdRoll1({ now: ['a'], back: [], at: 0 }, pl, 5), { now: [], back: [], at: 5 });
  assert.equal(L.rdRoll1({ now: ['a', 'x'], back: ['b'], at: 0 }, pl, 5), null);
  assert.equal(L.rdRoll1({ now: ['x'], back: ['b'], at: 0 }, pl, 5), null);
  assert.equal(L.rdRoll1({ now: [], back: ['b'], at: 0 }, pl, 5), null);
});

test('12 Dec (Javier): manual fresh start inside the week: only from that day counts; Monday starts at 0 again', () => {
  let s = L.rdEmpty(); s = L.rdPtsAdd(s, 'a', '2026-12-10', 'f', 6000); s = L.rdPtsAdd(s, 'a', '2026-12-12', 'g', 600); s = L.rdPtsAdd(s, 'a', '2026-12-14', 'f', 120);
  assert.equal(L.rdFireWk(s, '2026-12-12'), -80); assert.equal(L.rdFireWk(s, '2026-12-12', null, '2026-12-12'), 20);
  assert.deepEqual(L.rdWeekMins(s, '2026-12-13', null, '2026-12-12'), { g: 10, f: 0, gf: 0 }); // 12 Dec: gf (Tech-Chill) added
  assert.equal(L.rdFireWk(s, '2026-12-14', null, '2026-12-12'), -2);
  assert.equal(L.rdFireWk(s, '2026-12-12', { day: '2026-12-08', g: 0, f: 9999 }, '2026-12-12'), 20);
});

// 12 Dec (Javier): Tech-Chill (gf) earns 1 a minute; merge keeps the bigger gf per device and day
test('TC1-5 Tech-Chill earns 1 a minute, merges and carries through the starting line', () => {
  const st = L.rdPtsAdd(L.rdPtsAdd(L.rdPtsAdd(null, 'm', '2026-12-14', 'g', 600), 'm', '2026-12-14', 'gf', 600), 'm', '2026-12-14', 'f', 300);
  assert.equal(L.rdFireWk(st, '2026-12-14', null, '2026-12-01'), 2 * 10 + 10 - 5);
  assert.equal(L.rdWeekMins(st, '2026-12-14', null, '2026-12-01').gf, 10);
  const m = L.rdMerge(st, L.rdPtsAdd(null, 'm', '2026-12-14', 'gf', 900));
  assert.equal(m.pts.m['2026-12-14'].gf, 900); assert.equal(m.pts.m['2026-12-14'].g, 600);
  assert.equal(L.rdFireWk(st, '2026-12-14', { day: '2026-12-14', g: 0, f: 0, gf: 600 }, '2026-12-01'), 20 - 5);
  assert.equal(L.rdDaySecs(st, '2026-12-14').gf, 600);
});

// 21 Dec (Javier): stars mark favourite episodes; newest save per episode wins, states without stars still merge
test('ST star an episode, unstar it, merge with another device', () => {
  const a = L.rdSetStar(null, 'x', true, 5), b = L.rdSetStar(L.rdSetStar(null, 'x', false, 7), 'y', true, 3);
  assert.equal(L.rdStarred(a, 'x'), true); assert.equal(L.rdStarred(b, 'x'), false); assert.equal(L.rdStarred(null, 'x'), false);
  const m = L.rdMerge(a, b); assert.equal(L.rdStarred(m, 'x'), false); assert.equal(L.rdStarred(m, 'y'), true);
  const old = L.rdEmpty(); delete old.star; assert.equal(L.rdStarred(L.rdMerge(a, old), 'x'), true);
  assert.equal(L.rdLabel(m, 'x', String), ''); assert.deepEqual(m.lists.now, []);
});

test('TV22: Tech videos (not Playlists) earn 1 🔥 a minute from 22 Dec, only when switched on', () => {
  let s = L.rdEmpty(); s = L.rdPtsAdd(s, 'a', '2026-12-22', 'tv', 600); s = L.rdPtsAdd(s, 'b', '2026-12-22', 'tv', 120); s = L.rdPtsAdd(s, 'a', '2026-12-21', 'tv', 6000);
  L.rdSetTv(false); assert.equal(L.rdFireWk(s, '2026-12-22'), 0);
  L.rdSetTv(true); assert.equal(L.rdTvWk(s, '2026-12-22'), 12); assert.equal(L.rdFireWk(s, '2026-12-22'), 12); // 21 Dec not counted
  s = L.rdPtsAdd(s, 'a', '2026-12-22', 'f', 300); assert.equal(L.rdFireWk(s, '2026-12-22'), 7);
  assert.equal(L.rdTvWk(s, '2026-12-28'), 0); // new week starts at 0
  const z = L.rdDaySecs(s, '2026-12-22'); assert.equal(z.tv, 720); assert.equal(L.rdTvWk(s, '2026-12-22', z), 0);
  const m = L.rdMerge(s, L.rdPtsAdd(L.rdEmpty(), 'a', '2026-12-22', 'tv', 900)); assert.equal(m.pts.a['2026-12-22'].tv, 900); assert.equal(m.pts.b['2026-12-22'].tv, 120);
  assert.equal(L.rdMerge(L.rdPtsAdd(L.rdEmpty(), 'a', '2026-12-22', 'g', 60), null).pts.a['2026-12-22'].tv, undefined);
  assert.equal(L.ptTech({ kind: 'learn', v: { category: 'TOC' } }), true); assert.equal(L.ptTech({ kind: 'learn', v: { category: 'Playlists' } }), false);
  assert.equal(L.ptTech({ kind: 'movie' }), false); assert.equal(L.ptTech(null), false);
  L.rdSetTv(false);
});

test('RT24: from Mon 28 Dec Lenny earns 2, Founders and Tech videos 1, Tech-Chill half; before that and when off nothing changes', () => {
  const mk = d => { let s = L.rdEmpty(); s = L.rdPtsAdd(s, 'a', d, 'g', 3600); s = L.rdPtsAdd(s, 'a', d, 'fo', 1200); s = L.rdPtsAdd(s, 'b', d, 'gf', 2700); s = L.rdPtsAdd(s, 'b', d, 'f', 600); return L.rdPtsAdd(s, 'a', d, 'tv', 300); };
  L.rdSetTv(true); L.rdSetTier(false); assert.equal(L.rdFireWk(mk('2026-12-28'), '2026-12-28'), 120 + 45 - 10 + 5); // off: as before
  L.rdSetTier(true); assert.equal(L.rdFireWk(mk('2026-12-28'), '2026-12-30'), 2 * 40 + 20 + 22 - 10 + 5); // 40 min Lenny, 20 Founders, 45 Business Wars, 10 fun, 5 Tech video (1x)
  assert.equal(L.rdFireWk(mk('2026-12-24'), '2026-12-27'), 120 + 45 - 10 + 5); // this week keeps the old rules
  assert.equal(L.rdFireWk(mk('2026-12-27'), '2026-12-28'), 0); // new week from 0
  const m = L.rdMerge(mk('2026-12-28'), L.rdPtsAdd(L.rdEmpty(), 'a', '2026-12-28', 'fo', 1500)); assert.equal(m.pts.a['2026-12-28'].fo, 1500); assert.equal(m.pts.b['2026-12-28'].fo, undefined);
  assert.equal(L.rdDaySecs(mk('2026-12-28'), '2026-12-28').fo, 1200); assert.equal(L.rdWeekMins(mk('2026-12-28'), '2026-12-28').g, 60); // the popup still shows all Tech minutes
  L.rdSetTier(false); L.rdSetTv(false);
});

test('WB24: earned leaves the fun ones out, last week is its own total at its own rates, the bar keeps last week in place', () => {
  let s = L.rdEmpty(); s = L.rdPtsAdd(s, 'a', '2026-12-30', 'g', 3600); s = L.rdPtsAdd(s, 'a', '2026-12-30', 'fo', 1200); s = L.rdPtsAdd(s, 'a', '2026-12-30', 'f', 1800); s = L.rdPtsAdd(s, 'a', '2026-12-30', 'tv', 600);
  s = L.rdPtsAdd(s, 'a', '2026-12-26', 'g', 3600); s = L.rdPtsAdd(s, 'a', '2026-12-26', 'fo', 3600); s = L.rdPtsAdd(s, 'a', '2026-12-26', 'f', 600);
  L.rdSetTv(true); L.rdSetTier(true);
  assert.equal(L.rdEarnWk(s, '2026-12-30'), 2 * 40 + 20 + 10); assert.equal(L.rdFireWk(s, '2026-12-30'), 110 - 30);
  assert.equal(L.wkBack('2026-12-30'), '2026-12-23'); assert.equal(L.wkBack('2027-01-03'), '2026-12-27');
  assert.equal(L.rdEarnWk(s, L.wkBack('2026-12-30')), 120); // the whole last week, Founders still 2 then
  assert.equal(L.rdEarnWk(s, L.wkBack('2026-12-28')), 120); // the same total from Monday on
  L.rdSetTier(false); L.rdSetTv(false);
  assert.deepEqual(L.wkBar(0, 120), { w: 0, l: 83.3, ok: false }); assert.deepEqual(L.wkBar(60, 120), { w: 41.7, l: 83.3, ok: false });
  assert.equal(L.wkBar(120, 120).ok, false); assert.equal(L.wkBar(121, 120).ok, true); assert.equal(L.wkBar(240, 120).l, 50);
  assert.deepEqual(L.wkBar(30, 0), { w: 100, l: null, ok: false }); assert.deepEqual(L.wkBar(0, 0), { w: 0, l: null, ok: false });
});
