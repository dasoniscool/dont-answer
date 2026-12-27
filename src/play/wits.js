// What he makes of it all. Nothing here knows more than he has heard, seen, smelled or felt; it only thinks harder about it:
// who is listening for him, where somebody is heading, who has fallen behind, how you got away the last time, and what he means to do after this.
const hyp = Math.hypot, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), rnd = (a, b) => a + Math.random() * (b - a);
// how far the finder's ping goes and still feels like something: the plain one passes over the walls near you, the red tube goes looking for him
const FEEL = [36, 75], STING = [.15, .22], COOLS = 200;
// what being tracked does to his taste: less wandering about, more of you
const TASTE = { roam: -.55, linger: -.8, corner: -.5, heap: -.3, dark: .2, shadow: .9, close: .7, above: .5, statue: .5, ambush: .6, peek: .3, stare: .3, advance: .3, cross: .3, orbit: .7, guard: -.3, crumbs: -.2, vigil: .2 };
// longer thoughts. Each step has to make sense at the moment he gets to it; if it no longer does, he drops the whole idea
const seesHim = b => b.sees || b.players().find(p => !p.out && !p.hidden && p.clear && b.d(p) < 16), ready = b => b.ready >= 1 && b.rest <= 0 && b.met && b.t - b.met > 18, body = b => !b.ghost;
const CAMPS = {
  // show himself on one side, be waiting on the other
  pincer: [(b, c) => c.d < 26 && b.met ? 1 + .25 * b.mem.esc.run : 0, ['lurk', 'herd', 'lurk', 'shadow']],
  // small sounds from every side, then right behind you
  nerves: [(b, c) => c.d < 24 && b.met ? 1.1 : 0, ['knock', 'vigil', 'nails', 'peek', 'close']],
  // goes away, really goes away, and comes back when you have stopped listening
  gone: [(b, c) => c.d < 26 && b.met ? .8 + .1 * b.mem.esc.hide : 0, [['fake', body], 'absent', 'cutoff', 'above']],
  // the lights out first, then the way out
  denial: [(b, c) => c.d < 34 ? .8 : 0, ['dark', 'guard', 'lurk', 'vigil']],
  // the one who has fallen behind
  straggler: [(b, c) => b.folk().length > 1 && c.g && !b.folk().find(f => f.id === c.g.id)?.n ? 2.2 : 0, ['shadow', 'between', 'call', 'lurk']],
  // whoever keeps asking where he is gets an answer
  answer: [(b, c) => b.wary > .3 && b.hunted_() ? 1 + 4 * b.wary : 0, ['edge', 'cutoff', 'orbit', ['bluff', b => ready(b) && seesHim(b), b => [seesHim(b)]], 'shadow']],
  patient: [(b, c) => c.d < 40 && b.met ? .6 + .2 * b.mem.esc.corner : 0, ['cutoff', 'vigil', 'overtop', 'close']],
};
export const wits = {
  wake_() { const m = this.mem; m.esc ||= { hide: 0, hole: 0, run: 0, corner: 0, door: 0 }; this.wary = (m.wary || 0) * .6; this.fix = new Map(); this.cool = {}; this.acts = {}; this.camp = null; this.campT = 0; this.felt = null; this.carrier = null; this.beat = null; this.lights = new Map(); },
  get haste() { return 1 + .24 * this.wary; },
  did(n) { this.acts[n] = (this.acts[n] || 0) + 1; },
  // not again for a while
  rested(n) { return !(this.cool[n] > this.t); }, tire(n, s) { this.cool[n] = this.t + s; },
  // ── being listened for
  // something went over him just now. He knows roughly which way it came from, and better every time
  pinged(s) { if (!s || this.deafT > this.t || this.show || ![s.x, s.z].every(Number.isFinite)) return; const tube = s.tube ? 1 : 0, d = this.d(s); if (d > FEEL[tube]) return; const o = this.beat?.id === s.id && this.t - this.beat.t < 100 ? this.beat : null, gap = o ? this.t - o.t : 0; if (o && gap < 5) return;
    this.beat = { id: s.id, t: this.t, n: (o?.n || 0) + 1, gap: gap || 0, sure: o?.gap && Math.abs(gap - o.gap) < 5 ? (o.sure || 0) + 1 : 0 }; this.wary += (1 - this.wary) * STING[tube] * (1 - .35 * d / FEEL[tube]); const er = Math.max(1.2, d * (tube ? .22 : .28) * (1 - .13 * Math.min(4, this.beat.n - 1))), x = s.x + rnd(-er, er), z = s.z + rnd(-er, er); this.learn(s.id, x, z, clamp(.32 + .4 * this.wary, 0, .66)); this.carrier = { id: s.id, t: this.t }; this.felt = { x, z, d, t: this.t, fresh: 1 }; this.rest = Math.max(0, this.rest - 8 * this.wary); this.bored = Math.max(0, this.bored - .5); },
  // it comes round like a clock, and after a few times he knows the clock
  due() { const q = this.beat; if (!q || !q.gap || q.n < 3 || !q.sure) return null; const l = q.t + q.gap - this.t; return l < -4 ? null : l; },
  // is somebody still at it?
  hunted_() { const c = this.carrier, p = c && this.t - c.t < 80 && this.players().find(q => q.id === c.id); return p && !p.out ? p : null; },
  // ── where people are going
  mark(id, x, z, sure) { const l = this.fix.get(id) || this.fix.set(id, []).get(id), e = l[l.length - 1]; if (e && this.t - e.t < 1.2 && sure <= e.sure) return; if (e && this.t - e.t < 1.2) l.pop(); l.push({ x, z, t: this.t, sure }); while (l.length > 12 || this.t - l[0].t > 75) l.shift(); },
  // two places somebody was make a line, if they are far enough apart to be sure of it
  course(id) { const l = this.fix.get(id); if (!l || l.length < 2) return null; const e = l[l.length - 1]; if (this.t - e.t > 45) return null; for (let i = l.length - 2; i >= 0; i--) { const a = l[i], D = hyp(e.x - a.x, e.z - a.z), T = e.t - a.t; if (T < 1.5) continue; if (D > 2.5 + 5 * (1 - Math.min(a.sure, e.sure))) return { x: (e.x - a.x) / D, z: (e.z - a.z) / D, v: clamp(D / T, .25, 2.6), at: e }; if (T > 50) break; } return null; },
  ahead(id, secs) { const c = this.course(id); if (!c) return null; const r = clamp(c.v * (this.t - c.at.t + secs), 6, 20); return { x: c.at.x + c.x * r, z: c.at.z + c.z * r, dx: c.x, dz: c.z }; },
  // ── who is with whom, as far as he can tell
  folk() { if (this.fk && this.t - this.fk.t < .5) return this.fk; const P = this.players(), L = []; for (const [id, q] of this.know) { const p = P.find(p => p.id === id); if (!p || p.out || q.sure * Math.exp(-(this.t - q.t) / 45) < .1) continue; L.push({ id, x: q.x, z: q.z, n: 0 }); } for (const a of L) for (const b of L) if (a !== b && hyp(a.x - b.x, a.z - b.z) < 6.5) a.n++; L.t = this.t; return this.fk = L; },
  // whom he would rather have: the one with the thing that listens, the one on their own, the one he had in mind already
  draw(id) { let w = 1; const f = this.folk(), q = f.length > 1 && f.find(k => k.id === id); if (this.carrier?.id === id && this.t - this.carrier.t < 90) w += .8 * this.wary; if (q) w += q.n ? -.12 * Math.min(2, q.n) : .4; if (this.camp?.id === id) w += .25; if (f.length > 1 && this.mine === id) w += .5; return w; },
  // two lamps in his face are not one lamp
  odds(s) { let n = 0; const P = this.players(); for (const p of P) if (p !== s && !p.out && p.clear && !p.hidden && hyp(p.x - s.x, p.z - s.z) < 6) n += p.torch ? 1 : .5; return .10 * this.wary - .11 * Math.min(3, n) + (n || P.length < 2 ? 0 : .05); },
  // ── how you got away. He is slow to learn it and slow to forget
  escaped(how) { const e = this.mem.esc; for (const k in e) e[k] *= .85; e[how] = Math.min(5, (e[how] || 0) + 1); this.camp = null; },
  // ── what comes after this
  taste(n) { return 1 + (TASTE[n] || 0) * Math.min(1, this.wary * 1.25); },
  next(c) { if (!this.camp) { if (this.t < this.campT || !c.g || c.g.now < .22 || Math.random() > (this.ready >= 1 ? .42 + .3 * this.wary : .1)) return null; let l = Object.entries(CAMPS).map(([n, q]) => [n, q[0](this, c) * (n === this.lastCamp ? .15 : 1) * (this.mem.w['~' + n] ?? 1)]).filter(q => q[1] > 0), r = Math.random() * l.reduce((a, q) => a + q[1], 0); const n = l.find(q => (r -= q[1]) <= 0)?.[0]; if (!n) return null; this.camp = { n, i: 0, id: c.g.id, t: this.t, k: 0 }; this.lastCamp = n; this.did('~' + n); }
    const C = this.camp, S = CAMPS[C.n][1]; if (this.t - C.t > 210) { this.camp = null; this.campT = this.t + 20; return null; } let miss = 0; while (C.i < S.length) { const s = S[C.i++], [n, ok, args] = Array.isArray(s) ? s : [s]; if (n === this.hist[this.hist.length - 1]) continue; if (ok ? ok(this, c) : this.can(n, c)) { C.k++; return [n, ...(args?.(this) || [])]; } if (++miss > 1) break; }
    // it is not going to work: he stands there for a moment, and then it is something else
    const done = C.i >= S.length && miss < 2; this.learned('~' + C.n, done && C.k > 1); this.camp = null; this.campT = this.t + rnd(15, 45); return !done && C.k && !this.ghost ? ['mull'] : null; },
  // ── all the time
  think(dt) { this.simmer(dt); this.wary *= Math.exp(-dt / COOLS); this.mem.wary = this.wary; this.rest = Math.max(0, this.rest - dt * .35 * this.wary); if (this.felt && this.t - this.felt.t > 1.5) this.felt.fresh = 0; if (this.ghost || (this.lt_ = (this.lt_ || 0) - dt) > 0) return; this.lt_ = .7; const h = this.m.hp; for (const f of this.glows?.() || []) if (!this.lights.has(f.id)) { const d = this.d(f.p); if (d < 4 || d < 18 && this.los(h.x, h.y, h.z, f.p.x, f.p.y + .12, f.p.z)) this.lights.set(f.id, this.t); } },
};
