/* FamilyFlix pure logic (V-Test1.1, 3 Dec 2026): functions with no screen, no storage and no network,
   so they can be unit-tested in Node (tests/unit/*.test.js) and used by the page as window.FFLogic.
   Points for learning (V3.7): minutes actually played, per group: g = Growth (Tech + Playlists), gf = Growth-fun (Business docs), f = Fun (the rest).
   Log shape: { device: { 'YYYY-MM-DD': { g: seconds, gf: seconds, f: seconds } } }. Points = 2 a Growth minute + 1 a Growth-fun minute, since PT0. */
(function (root) {
  var PT0 = '2026-12-03', PTG = ['g', 'gf', 'f'], PTX = PTG.concat('pl') /* pl = the part of g watched in Playlists or Steve Jobs (25 Dec) */, RATE = { g: 2, gf: 1, f: 0 };
  function ptGrp(it) { if (!it) return 'f'; if (it.kind === 'learn') return 'g'; if (it.group === 'Docs' && it.category === 'Business') return 'gf'; return 'f'; }
  function ptRate(it) { return RATE[ptGrp(it)]; }
  function ptDay(d) { d = d || new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
  /* the first version kept one weighted number a day: it was all Growth (x2) */
  function ptFix(L) { Object.keys(L || {}).forEach(function (dv) { Object.keys(L[dv] || {}).forEach(function (k) { if (typeof L[dv][k] === 'number') L[dv][k] = { g: L[dv][k] / 2 }; }); }); return L; }
  function ptSum(L, from, to) { var o = { g: 0, gf: 0, f: 0 }; Object.keys(L || {}).forEach(function (dv) { Object.keys(L[dv] || {}).forEach(function (k) { if (k < from || (to && k > to)) return; PTG.forEach(function (x) { o[x] += +(L[dv][k] || {})[x] || 0; }); }); }); return o; }
  /* spend (V3.7.2, 4 Dec): Fun minutes are taken off, so the balance is what's left to spend; it can go below 0 */
  /* 8 Dec 22:24 Javier: weekly balance, Monday to Sunday, from 0 each Monday (same as the Radio 🔥): Growth +2, Growth-fun +1, Fun -1 a minute */
  /* V3.7.3 (9 Dec): points lock. Fun locks at PTLK (−40) or below and opens again only at 0 or above; in between it keeps what it was */
  var PTLK = -40;
  function ptLock(was, bal) { if (typeof bal !== 'number' || isNaN(bal)) return !!was; if (bal <= PTLK) return true; if (bal >= 0) return false; return !!was; }
  /* 26 Dec: Radio's lock with minutes shared through Whatbox. fresh: true = the latest minutes are in; false = couldn't load them (can still lock, never opens); null = loading (stays as it was) */
  function rdLockNext(was, bal, fresh) { if (fresh === true) return ptLock(was, bal); if (fresh === false) return !!was || ptLock(false, bal); return !!was; }
  function ptLocked(it, locked) { return !!locked && ptGrp(it) === 'f'; }
  /* 25 Dec 12:54 (Javier, PR25): from 25 Dec (12:57: from today, not Monday), day by day, Tech keeps 2 a minute, Playlists (Steve Jobs too) earn 1 and Business docs half; the days before keep theirs */
  var PT_TIER_FROM = '2026-12-25', ptTierOn = false;
  function ptSetTier(on) { ptTierOn = !!on; }
  function ptPl(L, from, to) { var n = 0; Object.keys(L || {}).forEach(function (dv) { Object.keys(L[dv] || {}).forEach(function (k) { if (k >= from && k <= to) n += Math.min(+(L[dv][k] || {}).pl || 0, +(L[dv][k] || {}).g || 0); }); }); return n; }
  function ptBalWk(L, spend, d) { var r = ptWeekRange(d), o = ptSum(L, r[0] < PT0 ? PT0 : r[0], r[1]), lo = r[0] < PT_TIER_FROM ? PT_TIER_FROM : r[0], x = 2 * o.g + o.gf - (ptTierOn && lo <= r[1] ? ptPl(L, lo, r[1]) + ptSum(L, lo, r[1]).gf / 2 : 0) - (spend ? o.f : 0), n = Math.trunc(x / 60); return n === 0 ? 0 : n; }
  function ptBal(L, spend) { var o = ptSum(L, PT0), x = 2 * o.g + o.gf - (spend ? o.f : 0), n = Math.trunc(x / 60); return n === 0 ? 0 : n; }
  /* this week, Monday to Sunday, around the given day */
  function ptWeekRange(d) { d = d || new Date(); var m = new Date(d); m.setDate(d.getDate() - ((d.getDay() + 6) % 7)); var e = new Date(m); e.setDate(m.getDate() + 6); return [ptDay(m), ptDay(e)]; }
  function ptWeek(L, d) { var r = ptWeekRange(d), o = ptSum(L, r[0], r[1]); return { g: Math.round(o.g / 60), gf: Math.round(o.gf / 60), f: Math.round(o.f / 60) }; }
  /* add seconds for a group to today's line of one device (rounded to 0.1 s); returns false when nothing was added */
  function ptAddTo(L, dev, grp, sec, day) { if (!(sec > 0) || PTX.indexOf(grp) < 0) return false; var D = L[dev] = L[dev] || {}, k = day || ptDay(), o = D[k] = D[k] || {}; o[grp] = Math.round(((o[grp] || 0) + sec) * 10) / 10; return true; }
  /* merge another device's copy into ours by taking the bigger number; returns true when ours has something the other copy lacks (so it should be pushed back) */
  function ptMergeInto(L, R) { if (!R || typeof R !== 'object') return false; R = ptFix(JSON.parse(JSON.stringify(R))); var more = false;
    Object.keys(R).forEach(function (dv) { var A = L[dv] = L[dv] || {}; Object.keys(R[dv] || {}).forEach(function (k) { var a = A[k] = A[k] || {}; PTX.forEach(function (x) { var r = +(R[dv][k] || {})[x] || 0; if (r > (a[x] || 0)) a[x] = r; }); var rb = R[dv][k] || {}; if ((+rb.n || 0) > (+a.n || 0)) { a.n = +rb.n; a.b = +rb.b || 0; } else if (dv.indexOf('sp:') === 0 && +rb.n && +rb.n === +a.n && +rb.b && +rb.b < +a.b) a.b = +rb.b; /* two devices started the same clock: the earlier day */ }); });
    Object.keys(L).forEach(function (dv) { Object.keys(L[dv]).forEach(function (k) { PTX.forEach(function (x) { var l = +L[dv][k][x] || 0; if (l && (!R[dv] || !R[dv][k] || (+R[dv][k][x] || 0) < l)) more = true; }); if ((+L[dv][k].n || 0) > (+((R[dv] || {})[k] || {}).n || 0)) more = true; }); });
    return more; }
  /* finish bonus (24 Dec, BN24): 10% of a playlist's minutes every time the whole playlist is played to the end, in the week its last video ends. Kept in the same log, one line per round:
     'bn:<playlist>' (round 1) or 'bn:<playlist>#2'…: { day: { b: points, n: changes } } and, for the videos finished in a round, 'br:<playlist>#1'…: { video: { n: changes } }.
     n goes up by 1 with every change (1 = on, 2 = undone, 3 = on again), so an undo survives the merge between devices; odd = it counts. The minutes above ignore these lines. */
  function bnPts(secs) { return Math.round(secs / 600); }
  function bnKey(path, r) { return 'bn:' + path + (r > 1 ? '#' + r : ''); }
  function bnOdd(o) { return (+(o && o.n) || 0) % 2 === 1; }
  function bnPaid(L, path, r) { var D = (L || {})[bnKey(path, r || 1)] || {}; return Object.keys(D).some(function (k) { return bnOdd(D[k]); }); }
  /* the round I'm in: the first one not paid yet */
  function bnRound(L, path) { var r = 1; while (bnPaid(L, path, r)) r++; return r; }
  /* a video played to the end: ids = the playlist's videos, first = this one was the last unwatched video (then everything watched before counts too, in round 1). Pays when the round is complete; returns what to undo */
  function bnEnd(L, path, id, ids, first, pts, day) { var r = bnRound(L, path), B = L['br:' + path + '#' + r] = L['br:' + path + '#' + r] || {}, o = B[id] = B[id] || {}, isNew = !bnOdd(o), u = { p: path, r: r, id: isNew ? id : null, paid: false };
    if (isNew) o.n = (+o.n || 0) + 1;
    if (pts > 0 && ((r === 1 && first) || ids.every(function (x) { return bnOdd(B[x]); }))) { var D = L[bnKey(path, r)] = L[bnKey(path, r)] || {}, k = day || ptDay(), e = D[k] = D[k] || {}; e.b = pts; e.n = (+e.n || 0) + 1; u.paid = true; }
    return u; }
  function bnUndo(L, u) { if (!u) return false; var B = L['br:' + u.p + '#' + u.r]; if (u.id !== null && B && bnOdd(B[u.id])) B[u.id].n++; if (u.paid) { var D = L[bnKey(u.p, u.r)] || {}; Object.keys(D).forEach(function (k) { if (bnOdd(D[k])) D[k].n++; }); } return true; }
  /* my own small playlist (25 Dec 12:26, PM25): the videos in Now pay 10% of their minutes when every one is watched. Same rounds and log lines as above under '<playlist>*'.
     vs = my picks [{ id, s: seconds, d: watched }]. A finished play counts for one small playlist only: it is noted in the open round and used up when that round pays; the plays of videos that weren't in it move to the next round.
     A video watched before I picked it adds nothing until it's played again. first = the video just finished was the last unwatched one; a replay pays when every pick was played again */
  function pkRound(L, path) { return L['br:' + path + '*#' + bnRound(L, path + '*')] || {}; }
  function pkPts(L, path, vs) { var B = pkRound(L, path); return bnPts(vs.reduce(function (t, v) { return t + (!v.d || bnOdd(B[v.id]) ? v.s : 0); }, 0)); }
  function pkEnd(L, path, id, vs, first, day) { var p = path + '*', r = bnRound(L, p), B = pkRound(L, path), pts, u;
    pts = bnPts(vs.reduce(function (t, v) { return t + (v.id === id || bnOdd(B[v.id]) ? v.s : 0); }, 0)); u = bnEnd(L, p, id, vs.map(function (v) { return v.id; }), false, 0, day); B = pkRound(L, path);
    if (pts > 0 && (first || vs.every(function (v) { return bnOdd(B[v.id]); }))) { var D = L[bnKey(p, r)] = L[bnKey(p, r)] || {}, k = day || ptDay(), e = D[k] = D[k] || {}; e.b = pts; e.n = (+e.n || 0) + 1; u.paid = true;
      Object.keys(B).forEach(function (x) { if (!bnOdd(B[x]) || vs.some(function (v) { return v.id === x; })) return; var N = L['br:' + p + '#' + (r + 1)] = L['br:' + p + '#' + (r + 1)] || {}, o = N[x] = N[x] || {}; if (!bnOdd(o)) o.n = (+o.n || 0) + 1; }); }
    return u; }
  /* speed bonus (26 Dec, SB26): a Tech video finished on time pays 30% of its minutes. On time = 3 days per hour of video (rounded up) after the day its clock started: the day the video before it ended,
     or the first play of a new playlist. The clock is one line per playlist in the same log, 'sp:<playlist>': { c: { b: day as 20261226, n: changes } }; what a video paid is 'bn:<playlist>^<video>' ('#2'… for a replay, which pays too: Javier 23:45), so it counts with the finish bonuses */
  function spPts(secs) { return Math.round(secs / 200); }
  var SPH = false; function spHalf(on) { SPH = !!on; } /* 27 Dec (Javier): 3 days an hour, up to and including half a day rounds down (4.1 and 4.5 give 4, 4.6 gives 5); off = always up. index.html switches it on */
  function spDays(secs) { return Math.max(1, Math.ceil(secs / 1200 - (SPH ? 0.5 : 0) - 1e-6)); }
  function spGet(L, path) { var b = String(+(((L || {})['sp:' + path] || {}).c || {}).b || ''); return b.length === 8 ? b.slice(0, 4) + '-' + b.slice(4, 6) + '-' + b.slice(6) : null; }
  function spSet(L, path, day) { var D = L['sp:' + path] = L['sp:' + path] || {}, c = D.c = D.c || {}; c.b = day ? +day.replace(/-/g, '') : 0; c.n = (+c.n || 0) + 1; }
  function spDue(start, secs, from) { var t = new Date((from && from > start ? from : start) + 'T12:00:00'); t.setDate(t.getDate() + spDays(secs)); return ptDay(t); }
  /* a video played to the end, also a replay: pays when it's on time, and the next one's clock starts. Returns what to undo */
  function spLate(L, path, secs, day, from) { var was = spGet(L, path); return !!was && (day || ptDay()) > spDue(was, secs, from); }
  function spEnd(L, path, id, secs, day, from) { var k = day || ptDay(), was = spGet(L, path), pts = spPts(secs), u = { p: path, id: id, was: was, paid: 0 };
    if (was && pts > 0 && !spLate(L, path, secs, k, from)) { var q = path + '^' + id; u.r = bnRound(L, q); var y = bnKey(q, u.r), D = L[y] = L[y] || {}, e = D[k] = D[k] || {}; e.b = pts; e.n = (+e.n || 0) + 1; u.paid = pts; }
    spSet(L, path, k); return u; }
  function spUndo(L, u) { if (!u) return false; if (u.paid) { var D = L[bnKey(u.p + '^' + u.id, u.r)] || {}; Object.keys(D).forEach(function (k) { if (bnOdd(D[k])) D[k].n++; }); } spSet(L, u.p, u.was); return true; }
  /* tech = only the playlists whose minutes earn 🔥 too, so not the Playlists category (24 Dec 21:45, FB24); 2 = and not Steve Jobs either (25 Dec 12:45) */
  /* 28 Dec (one currency): only the bonuses of podcasts (Lenny), the part of the bonuses that belongs to Radio's box */
  function bnRad(L, d) { var o = {}; Object.keys(L || {}).forEach(function (k) { if (k.indexOf('bn:radio/') === 0) o[k] = L[k]; }); return bnWk(o, d, true); }
  function bnWk(L, d, tech) { var r = ptWeekRange(d), t = 0; Object.keys(L || {}).forEach(function (dv) { if (dv.indexOf('bn:') !== 0 || (!tech && dv.indexOf('bn:radio/') === 0) /* 27 Dec: a podcast's bonus is 🔥 on Radio only, never ⚡ */ || (tech && /^bn:Playlists(\/|#|$)/.test(dv)) || (tech === 2 && /^bn:Steve Jobs(\/|#|$)/.test(dv))) return; Object.keys(L[dv]).forEach(function (k) { var o = L[dv][k]; if (k >= r[0] && k <= r[1] && (+o.n || 0) % 2 === 1) t += +o.b || 0; }); }); return t; }
  /* how much of a stretch of playback counts: media time moved forward by dt while wall time moved by rw (seconds); skips, rewinds and gaps count 0 */
  function ptCount(dt, rw) { return dt > 0 && dt <= 3 && dt <= rw + 0.5 ? dt : 0; }
  /* Profiles (V4.2 piece 1, 4 Dec): each person gets their own space on the device. Javier keeps the existing, unlabelled space
     (so live and staging share his data, nothing moves); everyone else's keys carry their name ("chrissi:proto2"). A few keys are the device's, not a person's. */
  var PROFILES = ['javier', 'chrissi'], DEVICE_KEYS = ['ff-profile'];
  function profOk(p) { return PROFILES.indexOf(p) >= 0; }
  function profKey(p, k) { k = String(k); if (!p || p === 'javier' || DEVICE_KEYS.indexOf(k) >= 0) return k; return p + ':' + k; }
  /* can this profile see that stored key? (used by tests: a profile only ever sees its own space) */
  function profSees(p, stored) { var other = PROFILES.some(function (q) { return q !== 'javier' && stored.indexOf(q + ':') === 0; }); if (DEVICE_KEYS.indexOf(stored) >= 0) return true; if (!p || p === 'javier') return !other; return stored.indexOf(p + ':') === 0; }
  /* Season counts (V3.7.1 fix, 4 Dec): the counter on a series row always counts the season of the next episode, never the whole show.
     ne = next episode {s, e, sn (season size, 0 if unknown), sw (watched in that season)}; seasons = the show's episode list by season (eps/<tmdb>.json); lw = watched in that season from the live Trakt list. */
  function seasonSize(ne, seasons) { if (!ne) return 0; if (ne.sn) return ne.sn; var L = seasons && seasons[ne.s]; return L && L.length ? L.length : 0; }
  function seasonCount(ne, seasons, lw) { var of = seasonSize(ne, seasons); if (!of) return null; return { n: Math.min(Math.max(ne.sw || 0, lw || 0), of), of: of }; }
  /* Radio (Podcasts V1.2, 6 Dec): where I stopped in each Founders episode and which ones I played.
     State shape (same as radio/state.py on Whatbox): { p: { id: { t: seconds, at: ms } }, played: { id: { on: bool, at: ms } } }; newest save per episode wins. */
  var RD_BACK = 2, RD_END = 3;
  function rdEmpty() { return { p: {}, played: {}, lists: { now: [], back: [], at: 0 }, pts: {}, sl: {}, star: {} }; }
  function rdMerge(a, b) { a = a || rdEmpty(); b = b || rdEmpty(); var o = rdEmpty(); ['p', 'played', 'star'].forEach(function (k) { var A = a[k] || {}, B = b[k] || {}; Object.keys(A).concat(Object.keys(B)).forEach(function (id) { var x = A[id], y = B[id]; o[k][id] = !y || (x && x.at >= y.at) ? x : y; }); }); var la = (a.lists && a.lists.at) || 0, lb = (b.lists && b.lists.at) || 0; o.lists = la >= lb ? (a.lists || o.lists) : b.lists; var SA = a.sl || {}, SB = b.sl || {}; Object.keys(SA).concat(Object.keys(SB)).forEach(function (k) { var x = SA[k], y = SB[k]; o.sl[k] = !y || (x && (x.at || 0) >= (y.at || 0)) ? x : y; }); /* V2.3: each other show's lists, newest change per show wins */ var A = a.pts || {}, B = b.pts || {}; Object.keys(A).concat(Object.keys(B)).forEach(function (dv) { var x = A[dv] || {}, y = B[dv] || {}; o.pts[dv] = o.pts[dv] || {}; Object.keys(x).concat(Object.keys(y)).forEach(function (d) { var p = x[d] || {}, q = y[d] || {}; o.pts[dv][d] = { g: Math.max(p.g || 0, q.g || 0), f: Math.max(p.f || 0, q.f || 0), gf: Math.max(p.gf || 0, q.gf || 0) }; if (p.tv || q.tv) o.pts[dv][d].tv = Math.max(p.tv || 0, q.tv || 0); if (p.fo || q.fo) o.pts[dv][d].fo = Math.max(p.fo || 0, q.fo || 0); }); }); var ka = a.lock, kb = b.lock; if (ka || kb) o.lock = !kb || (ka && ka.at >= kb.at) ? ka : kb; /* 26 Dec: the lock, newest change wins */ ['books', 'move'].forEach(function (pt) { var BA = a[pt], BB = b[pt]; if (!BA && !BB) return; BA = BA || {}; BB = BB || {}; o[pt] = {}; Object.keys(BA).concat(Object.keys(BB)).forEach(function (k) { var x = BA[k], y = BB[k]; o[pt][k] = !y || (x && x.at >= y.at) ? x : y; }); }); return o; }
  /* 27 Dec (Javier): Library. b = the book as typed in index.html, s = what's saved on Whatbox. A goal is the next 5 chapters; done within 3 days (from + 2 more) pays pts + fast, later only pts; the last goal pays for the chapters it has */
  /* a book's goals: its own list when it has one (1 Jan 2027, Javier: by this book's pages and chapters), each {to: last chapter, pg: pages, min: minutes}: 1 point a minute, half again in time; else every 5 chapters */
  /* 1 Jan 21:14: a goal can set its own pay (late) and fast (extra in time), and a book its own days */
  function bkGoals(b) { if (b.goals) return b.goals; var G = [], i; for (i = 5; i < b.ch + 5; i += 5) G.push({ to: Math.min(i, b.ch), pg: Math.min(i, b.ch) - i + 5 }); return G; }
  function bkView(b, s) { var o = {}; Object.keys(b).forEach(function (k) { o[k] = b[k]; }); if (s && s.done >= b.done) { o.done = s.done; o.got = s.got; o.from = s.from; } o.end = o.done >= b.ch; o.at = o.end ? 0 : o.done + 1; var G = bkGoals(b), g = G.filter(function (x) { return x.to > o.done; })[0], to = g ? g.to : b.ch, n = to - o.done; o.to = o.end ? 0 : to; o.pts = g ? (b.goals ? (g.pay || g.min) : Math.round((b.pts || 0) * n / 5)) : 0; o.fast = g ? (b.goals ? (g.fast || Math.round(g.min / 2)) : Math.round((b.fast || 0) * n / 5)) : 0; o.what = o.end ? '' : n === 1 ? 'chapter ' + to : 'chapters ' + o.at + (n > 2 ? ' to ' : ' and ') + to;
    if (b.per || b.goals) { var h = Math.round((b.goals ? G.reduce(function (a, x) { return a + (x.to > o.done ? x.min : 0); }, 0) : (b.ch - o.done) * b.per) / 30) / 2, w = Math.floor(h); o.line = o.end ? 'Read' : h < 0.5 ? 'Less than half an hour left' : 'About ' + (w || '') + (h % 1 ? '\u00bd' : '') + ' hour' + (h > 1 ? 's' : '') + ' left'; } return o; }
  /* 27 Dec (Javier): reading points moved to movies (m) or Radio (r), 1 point = 1 minute of fun; they count in the week they were moved, Monday to Sunday */
  function mvWk(st, k, d) { var r = ptWeekRange(d), M = (st && st.move) || {}, n = 0; Object.keys(M).forEach(function (i) { var x = M[i]; if (x.k === k && x.day >= r[0] && x.day <= r[1]) n += x.n; }); return n; }
  function mvAll(st) { var M = (st && st.move) || {}, n = 0; Object.keys(M).forEach(function (i) { n += M[i].n; }); return n; }
  function bkDone(v, inTime, day, now) { return { done: v.to, got: (v.got || 0) + v.pts + (inTime ? v.fast : 0), from: day, at: now }; }
  /* played = reaching the last 3 s of the length the phone hears (Megaphone adds ads, so not the feed's length) */
  function rdAtEnd(t, dur) { return dur > 0 && isFinite(dur) && t >= dur - RD_END; }
  /* resume 2 s before where I stopped (like movies); played, or stopped in the last 3 s: start again from 0 */
  function rdResume(st, id, dur) { var pl = st && st.played && st.played[id], p = st && st.p && st.p[id]; if (pl && pl.on) return 0; if (!p || !(p.t > 0)) return 0; if (dur && rdAtEnd(p.t, dur)) return 0; return Math.max(0, p.t - RD_BACK); }
  function rdSetPos(st, id, t, now) { st = st || rdEmpty(); st.p[id] = { t: Math.round(t * 10) / 10, at: now }; return st; }
  function rdSetPlayed(st, id, on, now) { st = st || rdEmpty(); st.played[id] = { on: !!on, at: now }; if (on) st.p[id] = { t: 0, at: now }; return st; }
  /* 21 Dec (Javier): star = one of my favourites; only a mark, moves nothing, newest save per episode wins */
  function rdSetStar(st, id, on, now) { st = st || rdEmpty(); st.star = st.star || {}; st.star[id] = { on: !!on, at: now }; return st; }
  function rdStarred(st, id) { var s = st && st.star && st.star[id]; return !!(s && s.on); }
  /* what a row says: played, or where I'd resume (from 5 s in), or nothing */
  function rdLabel(st, id, mmss) { var pl = st && st.played && st.played[id], p = st && st.p && st.p[id]; if (pl && pl.on) return '✓ played'; if (p && p.t >= 5) return 'resume at ' + mmss(Math.max(0, p.t - RD_BACK)); return ''; }
  /* the episode I was last in the middle of (not played), for the play bar */
  function rdLast(st, fin) { if (fin) { var top = null; [['p', 0], ['played', 1]].forEach(function (k) { Object.keys((st && st[k[0]]) || {}).forEach(function (id) { var x = st[k[0]][id]; if (x && x.at != null && (!top || x.at > top.at)) top = { id: id, at: x.at }; }); }); var tp = top && st.played && st.played[top.id]; if (tp && tp.on) return null; } /* 10 Dec (Javier): staging, when the last thing I played is finished, the bar shows nothing (no older half-heard episode) */ var best = null; Object.keys((st && st.p) || {}).forEach(function (id) { var p = st.p[id], pl = st.played && st.played[id]; if (p.t >= 5 && !(pl && pl.on) && (!best || p.at > best.at)) best = { id: id, t: p.t, at: p.at }; }); return best; }
  /* V1.3: Now box and Backlog. Move an episode into 'now', 'back' or out ('feed'), before another or at the end; an episode sits in one list only */
  function rdMove(st, id, to, beforeId, now) { st = st || rdEmpty(); var L = st.lists || { now: [], back: [] }, n = { now: L.now.filter(function (x) { return x !== id; }), back: L.back.filter(function (x) { return x !== id; }), at: now };
    if (to === 'now' || to === 'back') { var at = beforeId ? n[to].indexOf(beforeId) : -1; if (at >= 0) n[to].splice(at, 0, id); else n[to].push(id); } st.lists = n; return st; }
  /* the Now counter: how many in Now I've played (0/3 -> 1/3) */
  function rdNowCount(st) { var L = (st && st.lists && st.lists.now) || [], d = L.filter(function (id) { var p = st.played && st.played[id]; return p && p.on; }).length; return { done: d, n: L.length, text: d + '/' + L.length }; }
  /* 10 Dec (Javier, staging): Now holds one episode and it's played -> it leaves Now, the top of Backlog moves up (a group in Now, e.g. 1/4, stays as is). Returns new lists, or null when nothing changes */
  function rdRoll1(L, played, now) { if (!L || !L.now || L.now.length !== 1) return null; var pl = played && played[L.now[0]]; if (!(pl && pl.on)) return null; var back = (L.back || []).slice(), nx = back.shift(); return { now: nx ? [nx] : [], back: back, at: now }; }
  function rdWhere(st, id) { var L = (st && st.lists) || {}; return (L.now || []).indexOf(id) >= 0 ? 'now' : (L.back || []).indexOf(id) >= 0 ? 'back' : ''; }
  /* V1.4 fire (6 Dec): listening balance, the same rule as the points for watching: each minute of Tech or Playlists earns 2, each minute of fun (Chill, Sleep: V3) takes 1; can go below 0; counted from 6 Dec */
  var RD_FIRE_FROM = '2026-12-06';
  var RD_WEEK_FROM = '2026-12-08'; /* 8 Dec (Javier 13:15): fresh start; the chip is this week's balance, Monday to Sunday (Madrid), from 0 every Monday */
  function rdWeekSpan(today, from) { var t = new Date(today + 'T12:00:00'), dow = (t.getDay() + 6) % 7, mon = new Date(t); mon.setDate(t.getDate() - dow); var sun = new Date(mon); sun.setDate(mon.getDate() + 6); var f = function (d) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }; var a = f(mon), lo = from && from > RD_WEEK_FROM ? from : RD_WEEK_FROM; return [a < lo ? lo : a, f(sun)]; } /* 12 Dec (Javier): from = a manual fresh start inside this week; Monday starts at 0 again */
  var RD_TV_FROM = '2026-12-22', rdTvOn = false; /* 22 Dec (Javier, Triage Ideas · 4 → Radio V1-F Plus 1): every Tech video (not Playlists) earns 🔥 too, 1 a minute, from 22 Dec on; minutes saved as 'tv' with the Radio state; the page switches it on (staging, then TV22) */
  function rdSetTv(on) { rdTvOn = !!on; }
  function ptTech(it) { var v = it && (it.v || it); return !!it && it.kind === 'learn' && !!v && v.category !== 'Playlists'; }
  function rdTvWk(st, today, zero, from) { var w = rdWeekSpan(today, from), lo = w[0] < RD_TV_FROM ? RD_TV_FROM : w[0], tv = 0; Object.keys((st && st.pts) || {}).forEach(function (dv) { Object.keys(st.pts[dv]).forEach(function (d) { if (d >= lo && d <= w[1]) tv += st.pts[dv][d].tv || 0; }); }); if (zero && zero.day >= lo && zero.day <= w[1]) tv = Math.max(0, tv - (zero.tv || 0)); return Math.floor(tv / 60); }
/* 24 Dec 00:38 (Javier): from Monday 28 Dec a minute earns 2 🔥 for Lenny, 1 for Founders and Tech videos (24 Dec 09:39, Javier: TOC counts 1x), half for Tech-Chill (Business Wars, All-In); fun still takes 1. fo = Founders seconds, a part of g (so g stays all Tech and older copies of the page still count right). The page switches it on (staging, then RT24) */
  var RD_TIER_FROM = '2026-12-28', rdTierOn = false;
  function rdSetTier(on) { rdTierOn = !!on; }
  function rdFoWk(st, today, zero, from) { var w = rdWeekSpan(today, from), n = 0; Object.keys((st && st.pts) || {}).forEach(function (dv) { Object.keys(st.pts[dv]).forEach(function (d) { if (d >= w[0] && d <= w[1]) n += st.pts[dv][d].fo || 0; }); }); if (zero && zero.day >= w[0] && zero.day <= w[1]) n = Math.max(0, n - (zero.fo || 0)); return Math.floor(n / 60); }
  function rdFireWk(st, today, zero, from) { var m = rdWeekMins(st, today, zero, from), tv = rdTvOn ? rdTvWk(st, today, zero, from) : 0; if (rdTierOn && today >= RD_TIER_FROM) { var fo = Math.min(m.g, rdFoWk(st, today, zero, from)); return 2 * (m.g - fo) + fo + Math.floor(m.gf / 2) - m.f + tv; } return 2 * m.g + m.gf - m.f + tv; } /* 12 Dec (Javier): Tech-Chill (gf) earns 1 a minute, like Business docs on ⚡ */
  function rdWeekMins(st, today, zero, from) { var w = rdWeekSpan(today, from), g = 0, f = 0, gf = 0; Object.keys((st && st.pts) || {}).forEach(function (dv) { Object.keys(st.pts[dv]).forEach(function (d) { if (d >= w[0] && d <= w[1]) { g += st.pts[dv][d].g || 0; f += st.pts[dv][d].f || 0; gf += st.pts[dv][d].gf || 0; } }); }); if (zero && zero.day >= w[0] && zero.day <= w[1]) { g = Math.max(0, g - (zero.g || 0)); f = Math.max(0, f - (zero.f || 0)); gf = Math.max(0, gf - (zero.gf || 0)); } return { g: Math.floor(g / 60), f: Math.floor(f / 60), gf: Math.floor(gf / 60) }; } /* 8 Dec 13:30 (Javier): 0 from now: the seconds already counted that day are the starting line */
  /* WB24, 24 Dec 12:29 (Javier): the week box compares with last week's total. Earned = before the fun ones are taken off, at the rates of that week */
  function wkBack(day) { var t = new Date(day + 'T12:00:00'); t.setDate(t.getDate() - 7); return ptDay(t); }
  function rdEarnWk(st, today, zero, from) { return rdFireWk(st, today, zero, from) + rdWeekMins(st, today, zero, from).f; }
  function wkBar(v, last, full) { /* full (24 Dec, NL24): what counts as a full bar when there is no last week */ var max = Math.max(last > 0 ? last * 1.2 : (full || 0), v, 1); return { w: Math.round(Math.max(0, v) / max * 1000) / 10, l: last > 0 ? Math.round(last / max * 1000) / 10 : null, ok: last > 0 && v > last }; }
  function rdDaySecs(st, day) { var g = 0, f = 0, gf = 0, tv = 0, fo = 0; Object.keys((st && st.pts) || {}).forEach(function (dv) { var x = st.pts[dv][day]; if (x) { g += x.g || 0; f += x.f || 0; gf += x.gf || 0; tv += x.tv || 0; fo += x.fo || 0; } }); var o = { day: day, g: g, f: f, gf: gf }; if (tv) o.tv = tv; if (fo) o.fo = fo; return o; }
  function rdPtsAdd(st, dev, day, grp, secs) { st = st || rdEmpty(); st.pts = st.pts || {}; var D = st.pts[dev] = st.pts[dev] || {}, v = D[day] = D[day] || { g: 0, f: 0 }; v[grp] = (v[grp] || 0) + secs; return st; }
  function rdMins(st, from, to) { var g = 0, f = 0; Object.keys((st && st.pts) || {}).forEach(function (dv) { Object.keys(st.pts[dv]).forEach(function (d) { if (d >= from && (!to || d <= to)) { g += st.pts[dv][d].g || 0; f += st.pts[dv][d].f || 0; } }); }); return { g: Math.floor(g / 60), f: Math.floor(f / 60) }; }
  function rdFire(st) { var m = rdMins(st, RD_FIRE_FROM); return 2 * m.g - m.f; }
  function rdFireWeek(st, today) { var t = new Date(today + 'T12:00:00'), dow = (t.getDay() + 6) % 7, mon = new Date(t); mon.setDate(t.getDate() - dow); var sun = new Date(mon); sun.setDate(mon.getDate() + 6); var f = function (d) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }; return rdMins(st, f(mon), f(sun)); }
  var api = { bkGoals: bkGoals, bnRad: bnRad, spHalf: spHalf, mvWk: mvWk, mvAll: mvAll, bkView: bkView, bkDone: bkDone, spPts: spPts, spDays: spDays, spGet: spGet, spSet: spSet, spDue: spDue, spLate: spLate, spEnd: spEnd, spUndo: spUndo, rdLockNext: rdLockNext, ptSetTier: ptSetTier, pkPts: pkPts, pkEnd: pkEnd, bnPts: bnPts, bnRound: bnRound, bnEnd: bnEnd, bnUndo: bnUndo, bnWk: bnWk, wkBack: wkBack, rdEarnWk: rdEarnWk, wkBar: wkBar, rdSetTier: rdSetTier, rdFoWk: rdFoWk, rdSetTv: rdSetTv, ptTech: ptTech, rdTvWk: rdTvWk, rdPtsAdd: rdPtsAdd, rdFire: rdFire, rdFireWeek: rdFireWeek, rdFireWk: rdFireWk, rdWeekMins: rdWeekMins, rdWeekSpan: rdWeekSpan, rdDaySecs: rdDaySecs, rdMove: rdMove, rdNowCount: rdNowCount, rdWhere: rdWhere, rdRoll1: rdRoll1, rdEmpty: rdEmpty, rdMerge: rdMerge, rdAtEnd: rdAtEnd, rdResume: rdResume, rdSetPos: rdSetPos, rdSetPlayed: rdSetPlayed, rdSetStar: rdSetStar, rdStarred: rdStarred, rdLabel: rdLabel, rdLast: rdLast, seasonSize: seasonSize, seasonCount: seasonCount, PROFILES: PROFILES, DEVICE_KEYS: DEVICE_KEYS, profOk: profOk, profKey: profKey, profSees: profSees, PT0: PT0, PTG: PTG, ptGrp: ptGrp, ptRate: ptRate, ptDay: ptDay, ptFix: ptFix, ptSum: ptSum, ptBal: ptBal, ptBalWk: ptBalWk, ptWeekRange: ptWeekRange, ptWeek: ptWeek, ptAddTo: ptAddTo, ptMergeInto: ptMergeInto, ptCount: ptCount, PTLK: PTLK, ptLock: ptLock, ptLocked: ptLocked };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.FFLogic = api;
})(typeof window !== 'undefined' ? window : this);
