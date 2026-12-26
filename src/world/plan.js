// The building is solid; rooms, doorways, gaps and holes are carved out of it. Walls are simply where the carving stops,
// so everything has true thickness, and the same data later serves the eyes, the ears and the creature's hands.
const R = v => Math.round(v * 1000) / 1000;
export class Plan {
  constructor() { this.spaces = []; this.slabs = []; this.doors = []; }
  // carve a box of air. Later calls win where they overlap. solid: put the building back.
  carve(x0, z0, x1, z1, y0, y1, style, o = {}) { const s = { id: this.spaces.length, x0: R(Math.min(x0, x1)), z0: R(Math.min(z0, z1)), x1: R(Math.max(x0, x1)), z1: R(Math.max(z0, z1)), y0: R(y0), y1: R(y1), style, ...o }; this.spaces.push(s); return s; }
  solid(x0, z0, x1, z1) { return this.carve(x0, z0, x1, z1, 0, 0, null, { solid: true }); }
  slab(cx, cz, hx, hz, rot, y0, y1, style) { const s = { cx, cz, hx, hz, rot, y0, y1, style, c: Math.cos(rot), s: Math.sin(rot) }; this.slabs.push(s); return s; } // free-standing wall at any angle
  compile() {
    const u = k => { const v = [...new Set(this.spaces.flatMap(s => k.map(q => s[q])))].sort((a, b) => a - b); return [v[0] - 1.5, ...v, v[v.length - 1] + 1.5]; }, X = this.X = u(['x0', 'x1']), Z = this.Z = u(['z0', 'z1']), nx = this.nx = X.length - 1, nz = this.nz = Z.length - 1, C = this.C = new Int16Array(nx * nz).fill(-1), at = (A, v) => A.indexOf(v);
    for (const s of this.spaces) for (let j = at(Z, s.z0); j < at(Z, s.z1); j++) for (let i = at(X, s.x0); i < at(X, s.x1); i++) C[j * nx + i] = s.solid ? -1 : s.id;
    this.box = { x0: X[0], x1: X[nx], z0: Z[0], z1: Z[nz] }; this.faces(); this.flats(); return this;
  }
  cell(i, j) { return i < 0 || j < 0 || i >= this.nx || j >= this.nz ? null : this.spaces[this.C[j * this.nx + i]] || null; }
  find(A, v) { let a = 0, b = A.length - 1; if (v < A[0] || v >= A[b]) return -1; while (b - a > 1) { const m = a + b >> 1; A[m] <= v ? a = m : b = m; } return a; }
  at(x, z) { return this.cell(this.find(this.X, x), this.find(this.Z, z)); }
  // upright faces: for each open cell, whatever its neighbour does not open is wall
  faces() {
    const out = this.walls = [], { X, Z, nx, nz } = this;
    for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const alongZ = dx !== 0, L = alongZ ? nx : nz, M = alongZ ? nz : nx, S = alongZ ? Z : X, get = (l, m) => alongZ ? this.cell(l, m) : this.cell(m, l), step = dx + dz;
      for (let l = 0; l < L; l++) { let open = new Map(); for (let m = 0; m <= M; m++) { const now = new Map(), A = m < M ? get(l, m) : null, B = m < M ? get(l + step, m) : null;
            if (A) for (const [y0, y1] of !B ? [[A.y0, A.y1]] : [[A.y0, Math.min(B.y0, A.y1)], [Math.max(B.y1, A.y0), A.y1]]) if (y1 - y0 > .002) now.set(`${A.id}|${y0}|${y1}`, { y0, y1, A, B });
            for (const [k, f] of open) if (!now.has(k)) { f.t1 = S[m]; f.m1 = m; out.push(f); open.delete(k); }
            for (const [k, f] of now) if (!open.has(k)) open.set(k, { ...f, line: (alongZ ? X : Z)[l + (step > 0 ? 1 : 0)], alongZ, step, l, m0: m, t0: S[m], get }); } } }
    // how each face ends: 99 = runs on or meets another wall; otherwise a sharp outer corner, up to the given heights
    for (const f of out) { const end = m => { const a = f.get(f.l, m), b = f.get(f.l + f.step, m); if (!a || !b) return null; const lo = Math.max(f.y0, b.y0, a.y0), hi = Math.min(f.y1, b.y1, a.y1); return hi - lo > .02 ? [lo, hi] : null; }; f.e0 = end(f.m0 - 1); f.e1 = end(f.m1); f.s0 = f.e0 && f.get(f.l + f.step, f.m0 - 1); f.s1 = f.e1 && f.get(f.l + f.step, f.m1); f.n = f.alongZ ? [-f.step, 0, 0] : [0, 0, -f.step]; f.floor = f.y0 === f.A.y0; f.ceil = f.y1 === f.A.y1; f.lintel = !f.floor; delete f.get; }
  }
  flats() { // floors and ceilings, merged into the largest rectangles
    const { nx, nz, C } = this, done = new Uint8Array(nx * nz); this.rects = []; for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const c = C[j * nx + i]; if (c < 0 || done[j * nx + i]) continue; let w = 1, h = 1; while (i + w < nx && C[j * nx + i + w] === c && !done[j * nx + i + w]) w++; for (; j + h < nz; h++) { let ok = 1; for (let k = 0; k < w && ok; k++) ok = C[(j + h) * nx + i + k] === c && !done[(j + h) * nx + i + k]; if (!ok) break; } for (let b = 0; b < h; b++) for (let a = 0; a < w; a++) done[(j + b) * nx + i + a] = 1; this.rects.push({ s: this.spaces[c], x0: this.X[i], x1: this.X[i + w], z0: this.Z[j], z1: this.Z[j + h] }); }
  }
  // ── bodies: a standing circle of radius r. Returns the pushed-out place.
  solids(x, z, r, feet, tall, step, cb) {
    const { X, Z } = this, i0 = Math.max(0, this.find(X, Math.max(X[0], x - r - .01))), j0 = Math.max(0, this.find(Z, Math.max(Z[0], z - r - .01))); for (let j = j0; j < this.nz && Z[j] < z + r + .01; j++) for (let i = i0; i < this.nx && X[i] < x + r + .01; i++) { const s = this.cell(i, j); if (s && s.y0 <= feet + step && s.y1 >= Math.max(feet, s.y0) + tall) continue; cb(X[i], Z[j], X[i + 1], Z[j + 1]); } }
  push(p, r, feet, tall, step = .36, extra = []) {
    let hit = 0; for (let k = 0; k < 6; k++) { let best = 0, bx = 0, bz = 0; const test = (qx, qz, inside) => { const dx = p.x - qx, dz = p.z - qz, d = Math.hypot(dx, dz); if (d < r && r - d > best && d > 1e-6) { best = r - d; bx = dx / d; bz = dz / d; } };
      this.solids(p.x, p.z, r, feet, tall, step, (x0, z0, x1, z1) => { const qx = Math.max(x0, Math.min(p.x, x1)), qz = Math.max(z0, Math.min(p.z, z1)); if (qx === p.x && qz === p.z) { const m = [[p.x - x0, -1, 0], [x1 - p.x, 1, 0], [p.z - z0, 0, -1], [z1 - p.z, 0, 1]].sort((a, b) => a[0] - b[0])[0]; if (m[0] + r > best) { best = m[0] + r; bx = m[1]; bz = m[2]; } } else test(qx, qz); });
      for (const s of [...this.by(p.x, p.z), ...extra]) { if (s.y0 > feet + tall || s.y1 < feet + step) continue; const dx = p.x - s.cx, dz = p.z - s.cz, u = dx * s.c + dz * s.s, v = -dx * s.s + dz * s.c, qu = Math.max(-s.hx, Math.min(u, s.hx)), qv = Math.max(-s.hz, Math.min(v, s.hz)); let du = u - qu, dv = v - qv, d = Math.hypot(du, dv), pen; if (d > r) continue; if (d < 1e-6) { const a = s.hx - Math.abs(u), b = s.hz - Math.abs(v); if (a < b) { du = Math.sign(u) || 1; dv = 0; pen = a + r; } else { du = 0; dv = Math.sign(v) || 1; pen = b + r; } } else { pen = r - d; du /= d; dv /= d; } if (pen > best) { best = pen; bx = du * s.c - dv * s.s; bz = du * s.s + dv * s.c; } }
      if (best < 1e-5) break; hit = Math.max(hit, best); p.x += bx * best; p.z += bz * best; } return hit; }
  ground(x, z, feet, step = .36) { let g = -1e9; for (const [a, b] of [[0, 0], [.09, 0], [-.09, 0], [0, .09], [0, -.09]]) { const s = this.at(x + a, z + b); if (s && s.y0 <= feet + step) g = Math.max(g, s.y0); } return g; }
  roof(x, z, r) { let c = 1e9; for (const [a, b] of [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]]) { const s = this.at(x + a, z + b); if (s) c = Math.min(c, s.y1); } return c; }
  by() { return this.slabs; } along() { return this.slabs; }
  // ── a straight line through the building: distance to the first surface and which way it faces
  march(ox, oy, oz, dx, dy, dz, max) {
    let best = { d: max, n: [0, 0, 0], miss: true }; const { X, Z } = this; let i = this.find(X, ox), j = this.find(Z, oz), t = 0, s = this.cell(i, j); if (!s) return { d: 0, n: [0, 1, 0] }; const sx = dx > 0 ? 1 : -1, sz = dz > 0 ? 1 : -1;
    for (let g = 0; g < 4000; g++) { const tx = Math.abs(dx) < 1e-9 ? 1e9 : (X[i + (sx > 0 ? 1 : 0)] - ox) / dx, tz = Math.abs(dz) < 1e-9 ? 1e9 : (Z[j + (sz > 0 ? 1 : 0)] - oz) / dz, tn = Math.min(tx, tz), ty = dy < -1e-9 ? (s.y0 - oy) / dy : dy > 1e-9 ? (s.y1 - oy) / dy : 1e9; if (ty <= tn) { best = { d: Math.min(ty, max), n: [0, dy < 0 ? 1 : -1, 0], s, miss: ty > max }; break; } if (tn >= max) break; if (tx < tz) i += sx; else j += sz; const q = this.cell(i, j), y = oy + dy * tn; if (!q || y < q.y0 || y > q.y1) { best = { d: tn, n: tx < tz ? [-sx, 0, 0] : [0, 0, -sz], s }; break; } s = q; t = tn; } best.s ||= s; return best; }
  ray(ox, oy, oz, dx, dy, dz, max = 40, extra = []) { let best = this.march(ox, oy, oz, dx, dy, dz, max);
    for (const b of [...this.along(ox, oz, dx, dz, best.d), ...extra]) { const px = ox - b.cx, pz = oz - b.cz, u = px * b.c + pz * b.s, v = -px * b.s + pz * b.c, du = dx * b.c + dz * b.s, dv = -dx * b.s + dz * b.c; let a = 0, e = best.d, ax = -1; for (const [o, d, lo, hi, k] of [[u, du, -b.hx, b.hx, 0], [oy, dy, b.y0, b.y1, 1], [v, dv, -b.hz, b.hz, 2]]) { if (Math.abs(d) < 1e-9) { if (o < lo || o > hi) { a = 1e9; break; } continue; } let p = (lo - o) / d, q = (hi - o) / d; if (p > q) [p, q] = [q, p]; if (p > a) { a = p; ax = k; } e = Math.min(e, q); } if (a < e && ax >= 0) { const g = ax === 0 ? -Math.sign(du) : -Math.sign(dv); best = { d: a, n: ax === 1 ? [0, -Math.sign(dy), 0] : ax === 0 ? [b.c * g, 0, b.s * g] : [-b.s * g, 0, b.c * g], s: best.s }; } } return best; }
  // ── how far every spot is from the nearest wall, as a small picture (used for grime and soft corner shadow)
  field(res = .1) {
    const { x0, x1, z0, z1 } = this.box, W = Math.ceil((x1 - x0) / res) + 4, H = Math.ceil((z1 - z0) / res) + 4, INF = 1e6, F = new Float32Array(W * H), ox = x0 - 2 * res, oz = z0 - 2 * res; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const x = ox + (i + .5) * res, z = oz + (j + .5) * res; let o = !!this.at(x, z); if (o) for (const s of this.slabs) { const dx = x - s.cx, dz = z - s.cz; if (Math.abs(dx * s.c + dz * s.s) < s.hx && Math.abs(-dx * s.s + dz * s.c) < s.hz) { o = false; break; } } F[j * W + i] = o ? INF : 0; }
    const line = (n, g, p) => { const v = new Int32Array(n), q = new Float64Array(n + 1), f = new Float64Array(n); for (let i = 0; i < n; i++) f[i] = g(i); let k = 0; v[0] = 0; q[0] = -INF; q[1] = INF; for (let i = 1; i < n; i++) { let s; do { s = (f[i] + i * i - f[v[k]] - v[k] * v[k]) / (2 * i - 2 * v[k]); } while (s <= q[k] && --k > -1); k++; v[k] = i; q[k] = s; q[k + 1] = INF; } k = 0; for (let i = 0; i < n; i++) { while (q[k + 1] < i) k++; p(i, (i - v[k]) ** 2 + f[v[k]]); } };
    for (let i = 0; i < W; i++) line(H, j => F[j * W + i], (j, v) => { F[j * W + i] = v; }); const D = new Uint8Array(W * H); for (let j = 0; j < H; j++) { const row = F.slice(j * W, j * W + W); line(W, i => row[i], (i, v) => { D[j * W + i] = Math.min(255, Math.max(0, Math.sqrt(v) - .5) * res / 2 * 255); }); } return { D, W, H, ox, oz, w: W * res, h: H * res }; }
}
