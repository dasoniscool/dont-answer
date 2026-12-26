// The skeleton and how it may bend. Every bone rests unrotated, so a bone's turn is simply "how far from rest", in its parent's frame.
import * as T from 'three'; import SK from './skeleton.json';
const V = (x, y, z) => new T.Vector3(x, y, z), Q = () => new T.Quaternion(), arr = a => V(a[0], a[1], a[2]);
export const REST = {}; for (const b of SK) REST[b.name] = { ...b, head: arr(b.head), tail: arr(b.tail) };
const basis = (d, n, q) => { const x = d.clone().normalize(), z = n.clone().addScaledVector(x, -n.dot(x)).normalize(), y = z.clone().cross(x); return q.setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z)); };
const seg = (a, b) => REST[b].head.clone().sub(REST[a].head);
// limbs: three long bones each; `face` is the side of the joint that points at the pole (elbows backwards, knees forwards)
const LIMB = {}; for (const s of 'LR') {
  LIMB['arm' + s] = { up: 'clav' + s, b: ['uarm' + s, 'fore' + s, 'meta' + s], end: 'hand' + s, face: V(0, 0, -1) };
  LIMB['leg' + s] = { up: 'hips', b: ['thigh' + s, 'shin' + s, 'foot' + s], end: null, face: V(0, 0, 1) };
}
for (const [k, l] of Object.entries(LIMB)) { const [a, b, c] = l.b, e = l.end ? REST[l.end].head : REST[c].tail; l.d = [seg(a, b), seg(b, c), e.clone().sub(REST[c].head)]; l.len = l.d.map(v => v.length()); l.rest = l.d.map(d => basis(d, d.clone().cross(l.face), Q()).invert()); l.reach = l.len[0] + l.len[1] + l.len[2]; }
export { LIMB };
const PALM = {}; for (const s of 'LR') PALM[s] = REST['fing11' + s].tail.clone().sub(REST['hand' + s].head).multiplyScalar(.62);
const FING = {}, HANDR = {}; for (const s of 'LR') { const h = REST['hand' + s]; FING[s] = [0, 1, 2, 3].map(i => { const B = [0, 1, 2].map(k => REST[`fing${i}${k}${s}`]), d = B.map(b => b.tail.clone().sub(b.head)), pal = V(0, 0, -1); return { off: B[0].head.clone().sub(h.head), len: d.map(v => v.length()), rest: d.map(v => basis(v, v.clone().cross(pal), Q()).invert()) }; }); const x = REST['fing11' + s].tail.clone().sub(h.head).normalize(), y = V(0, 0, -1); y.addScaledVector(x, -y.dot(x)).normalize(); HANDR[s] = Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, x.clone().cross(y))).invert(); }
export { FING };
const swing = (q, ax, out) => { const p = V(q.x, q.y, q.z).dot(ax), tw = Q().set(ax.x * p, ax.y * p, ax.z * p, q.w); if (tw.lengthSq() < 1e-9) tw.identity(); tw.normalize(); return out.copy(q).multiply(tw.invert()); }; // q = swing * twist
export class Rig {
  constructor(root) { this.bone = {}; this.wq = {}; this.wp = {}; root.traverse(o => { if (REST[o.name]) this.bone[o.name] = o; }); this.order = SK.map(b => b.name).filter(n => this.bone[n]); this.reset(); }
  reset() { for (const n of this.order) { const b = this.bone[n], p = REST[n].parent; b.quaternion.identity(); b.scale.set(1, 1, 1); b.position.copy(REST[n].head); if (p) b.position.sub(REST[p].head); } this.update(); }
  turn(n, x = 0, y = 0, z = 0) { this.bone[n].quaternion.setFromEuler(new T.Euler(x, y, z, 'YXZ')); return this; }
  // where every joint is, relative to the creature's own feet
  update(from) { for (const n of this.order) { const b = this.bone[n], p = REST[n].parent, q = this.wq[n] ||= Q(), w = this.wp[n] ||= V(); if (!p) { q.copy(b.quaternion); w.copy(b.position); } else { q.copy(this.wq[p]).multiply(b.quaternion); w.copy(b.position).applyQuaternion(this.wq[p]).add(this.wp[p]); } } }
  world(n, q) { const p = REST[n].parent; this.bone[n].quaternion.copy(p ? this.wq[p].clone().invert().multiply(q) : q); this.wq[n].copy(q); } // give a bone a turn in the creature's space
  // Reach: end joint to `target`, middle joint towards `pole`, `open` bends the third segment against the second (radians, + folds inwards)
  reach(name, target, pole, open = .1) {
    const l = LIMB[name], S = this.wp[l.b[0]], [A, B, C] = l.len, t = target.clone().sub(S); let D = t.length(); const BC = Math.sqrt(Math.max(1e-6, B * B + C * C + 2 * B * C * Math.cos(open))); D = T.MathUtils.clamp(D, Math.abs(A - BC) + .004, A + BC - .0005);
    const dir = t.normalize(), n = dir.clone().cross(pole.clone().sub(S)); if (n.lengthSq() < 1e-7) n.set(1, 0, 0); n.normalize(); const side = n.clone().cross(dir).normalize(), ca = (A * A + D * D - BC * BC) / (2 * A * D), a = Math.acos(T.MathUtils.clamp(ca, -1, 1));
    const E = S.clone().addScaledVector(dir, Math.cos(a) * A).addScaledVector(side, Math.sin(a) * A), W = S.clone().addScaledVector(dir, D), ew = W.clone().sub(E).normalize(), g = Math.asin(T.MathUtils.clamp(C * Math.sin(open) / BC, -1, 1)), out = n.clone().cross(ew), M = E.clone().addScaledVector(ew, Math.cos(g) * B).addScaledVector(out, Math.sin(g) * B);
    const P = [S.clone(), E, M, W]; l.b.forEach((b, i) => { const d = P[i + 1].clone().sub(P[i]), q = basis(d, n, Q()); q.multiply(l.rest[i]); this.world(b, q); this.wp[b].copy(P[i]); });
    if (l.end) { this.wp[l.end].copy(W); } return P;
  }
  // lay bones already posed along P onto the joints in R, turning each no more than it needs
  bend(bones, P, R) { bones.forEach((b, i) => { const a = P[i + 1].clone().sub(P[i]).normalize(), c = R[i + 1].clone().sub(R[i]).normalize(); this.world(b, Q().setFromUnitVectors(a, c).multiply(this.wq[b])); this.wp[b].copy(R[i]); }); }
  // Leg: the ball of the foot stays exactly where it is; the heel lifts only as much as the leg needs
  leg(s, ball, yaw, pitch, knee) { const l = LIMB['leg' + s], S = this.wp['thigh' + s], [A, B] = l.len, f0 = l.d[2], q = Q(), ank = V(), at = p => { q.setFromEuler(new T.Euler(p, yaw, 0, 'YXZ')); return ank.copy(f0).applyQuaternion(q).negate().add(ball).distanceTo(S); }, M = (A + B) * .994; let p = pitch, D = at(p), over = 0; if (D > M) { let a = p, b = Math.max(p, 1.25); if (at(b) > M) { p = b; over = at(b) - M; } else { for (let i = 0; i < 14; i++) { const m = (a + b) / 2; at(m) > M ? a = m : b = m; } p = b; } D = at(p); }
    D = T.MathUtils.clamp(D, .16, A + B - .0005); const dir = ank.clone().sub(S).normalize(), n = dir.clone().cross(knee); if (n.lengthSq() < 1e-7) n.set(1, 0, 0); n.normalize(); const side = n.clone().cross(dir).normalize(), ca = (A * A + D * D - B * B) / (2 * A * D), a = Math.acos(T.MathUtils.clamp(ca, -1, 1)), E = S.clone().addScaledVector(dir, Math.cos(a) * A).addScaledVector(side, Math.sin(a) * A), W = S.clone().addScaledVector(dir, D);
    [[S, E], [E, W]].forEach(([u, v], i) => { const g = basis(v.clone().sub(u), n, Q()); g.multiply(l.rest[i]); this.world(l.b[i], g); this.wp[l.b[i]].copy(u); }); this.world('foot' + s, q); this.wp['foot' + s].copy(W); return { pitch: p, over, knee: E }; }
  // Finger: three joints curl together until the tip rests on a point; the knuckles stand away from the surface along `up`
  tip(s, i, target, up, k = 1) { const n0 = `fing${i}0${s}`, n1 = `fing${i}1${s}`, n2 = `fing${i}2${s}`, F = FING[s][i], h = this.wq['hand' + s], K = F.off.clone().applyQuaternion(h).add(this.wp['hand' + s]), [a, b, c] = F.len, d = target.clone().sub(K), D = T.MathUtils.clamp(d.length(), .05, (a + b + c) * .998), ch = t => Math.hypot(a + b * Math.cos(t) + c * Math.cos(1.8 * t), b * Math.sin(t) + c * Math.sin(1.8 * t)); let lo = 0, hi = 1.9; for (let j = 0; j < 14; j++) { const m = (lo + hi) / 2; ch(m) > D ? lo = m : hi = m; } const t = (lo + hi) / 2, g = Math.atan2(b * Math.sin(t) + c * Math.sin(1.8 * t), a + b * Math.cos(t) + c * Math.cos(1.8 * t)); d.normalize(); const n = up.clone().addScaledVector(d, -up.dot(d)); if (n.lengthSq() < 1e-6) n.set(0, 1, 0).addScaledVector(d, -d.y); n.normalize(); const ax = d.clone().cross(n.clone().negate()).normalize();
    [n0, n1, n2].forEach((b_, j) => { const an = g - [0, t, 1.8 * t][j], l = d.clone().multiplyScalar(Math.cos(an)).addScaledVector(n, Math.sin(an)), q = basis(l, ax, Q()).multiply(F.rest[j]); if (k >= 1) this.world(b_, q); else { const o = this.bone[b_].quaternion.clone(), p = this.wq[REST[b_].parent], loc = p.clone().invert().multiply(q); this.bone[b_].quaternion.copy(o.slerp(loc, k)); this.wq[b_].copy(p).multiply(this.bone[b_].quaternion); } }); }
  // turn a hand so its fingers point along `dir` with the palm facing `palm`
  handQ(s, dir, palm) { const x = dir.clone().normalize(), y = palm.clone().addScaledVector(x, -palm.dot(x)).normalize(), z = x.clone().cross(y); return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z)).multiply(HANDR[s]); }
  // a run of bones laid along a curve that starts along one frame and ends in another
  chain(names, B, end, q0, q1, bend0 = .4, bend1 = .3) { const n = names.length, len = names.map(m => REST[m].tail.distanceTo(REST[m].head)), L = len.reduce((a, b) => a + b), D = end.clone().sub(B); if (D.length() > L * .995) end = B.clone().addScaledVector(D.normalize(), L * .995); const u0 = V(0, 1, 0).applyQuaternion(q0), u1 = V(0, 1, 0).applyQuaternion(q1), P1 = B.clone().addScaledVector(u0, L * bend0), P2 = end.clone().addScaledVector(u1, -L * bend1), P = [B.clone()]; let c = 0; for (const l of len) { c += l; const t = c / L, i = 1 - t; P.push(V().addScaledVector(B, i * i * i).addScaledVector(P1, 3 * i * i * t).addScaledVector(P2, 3 * i * t * t).addScaledVector(end, t * t * t)); }
    const pull = (a, b, l) => a.sub(b).normalize().multiplyScalar(l).add(b); for (let k = 0; k < 9; k++) { P[n].copy(end); for (let i = n - 1; i > 0; i--) pull(P[i], P[i + 1], len[i]); for (let i = 0; i < n; i++) pull(P[i + 1], P[i], len[i]); } names.forEach((m, i) => { const q = q0.clone().slerp(q1, (i + .6) / n), d = P[i + 1].clone().sub(P[i]).normalize(), r = REST[m].tail.clone().sub(REST[m].head).normalize().applyQuaternion(q); this.world(m, Q().setFromUnitVectors(r, d).multiply(q)); this.wp[m].copy(P[i]); }); return P[n]; }
  hand(s, q) { this.world('hand' + s, q); }
  get palmOff() { return PALM; }
  // in-between bones: half-turn helpers keep elbows and knees full, twist bones stop skin wringing at shoulders and wrists
  finish() {
    const b = this.bone, half = (h, n) => b[h].quaternion.identity().slerp(b[n].quaternion, .5), I = Q();
    for (const s of 'LR') { half('elbH' + s, 'fore' + s); half('midH' + s, 'meta' + s); half('kneeH' + s, 'shin' + s); half('hockH' + s, 'foot' + s); for (const [t, n] of [['uarmT' + s, 'uarm' + s], ['thighT' + s, 'thigh' + s]]) swing(b[n].quaternion, REST[n].tail.clone().sub(REST[n].head).normalize(), b[t].quaternion);
      const ax = REST['hand' + s].head.clone().sub(REST['meta' + s].head).normalize(), h = b['hand' + s].quaternion, sw = swing(h, ax, Q()), tw = sw.invert().multiply(h); b['metaT' + s].quaternion.copy(I).slerp(tw, .7); }
  }
  curl(s, c, spread = 0) { // fingers: c = curl per finger (radians at the knuckle; further joints follow), positive closes the hand
    for (let i = 0; i < 4; i++) { const f = Array.isArray(c) ? c[i] : c, d0 = REST[`fing${i}1${s}`].head.clone().sub(REST[`fing${i}0${s}`].head).normalize(), pal = V(0, 0, -1), ax = d0.clone().cross(pal).normalize(); if (i === 3) ax.set(0, 1, 0).multiplyScalar(s === 'L' ? .5 : -.5).add(d0.clone().cross(pal)).normalize(); for (let k = 0; k < 3; k++) this.bone[`fing${i}${k}${s}`].quaternion.setFromAxisAngle(ax, f * [.8, 1, .75][k]); if (spread) this.bone[`fing${i}0${s}`].quaternion.premultiply(Q().setFromAxisAngle(V(0, 0, 1), spread * [-1, 0, 1, -.6][i] * (s === 'L' ? -1 : 1))); }
  }
}
