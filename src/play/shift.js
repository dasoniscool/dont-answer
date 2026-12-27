// When nobody is looking, somewhere behind you becomes somewhere else.
import { CH } from '../gen/chunk.js'; const F = Math.floor;
export class Shifts {
  constructor(g) { this.g = g; this.t = 60; this.n = 0; }
  tick(dt) { if ((this.t -= dt) > 0) return; this.t = 3; const g = this.g, P = g.P, b = g.mind, me = g.pl.p, busy = new Set(g.floor.sites.map(s => s.cx + ',' + s.cz)), others = g.everyone().filter(p => !p.me), L = []; if (g.k === 0 && g.time < 150) return; for (const c of P.ch.values()) { if (busy.has(c.k) || !c.geo) continue; const d = P.away(c.cx, c.cz, me); if (d < 2.2 || d > 26 || others.some(o => P.away(c.cx, c.cz, o) < 25) || P.away(c.cx, c.cz, b) < 7) continue; if (g.items.free.some(f => P.c(f.p.x, f.p.z) === c) || (g.torch.down && P.c(g.torch.down.p.x, g.torch.down.p.z) === c)) continue; let seen = false; for (let j = 0; j < 3 && !seen; j++) for (let i = 0; i < 3; i++) if (P.seen((c.cx * 3 + i) * 8 + 4, (c.cz * 3 + j) * 8 + 4)) { seen = true; break; } if (seen) continue; // somewhere we have walked is worth more than somewhere we have not
      L.push([c, (g.walked?.has(c.k) ? 5 : 1) / (4 + d)]); } if (!L.length) return; let r = Math.random() * L.reduce((a, q) => a + q[1], 0); const c = (L.find(q => (r -= q[1]) <= 0) || L[0])[0]; this.t = 22 + Math.random() * 55; g.send('shift', { x: c.cx, z: c.cz, e: (P.epoch.get(c.k) || 0) + 1 }); }
  do(d) { const g = this.g; this.n++; g.st.epochs[d.x + ',' + d.z] = d.e; for (const k in g.st.wedges) if (k.startsWith(d.x + ',' + d.z + ',')) delete g.st.wedges[k]; g.P.shift(d.x, d.z, d.e); }
  view() { const g = this.g, p = g.pl.p, k = F(p.x / CH) + ',' + F(p.z / CH); if (k !== this.k) { this.k = k; (g.walked ||= new Set()).add(k); } }
}
