// Your eyes close now and then, as eyes do. More often when you are afraid. Whatever wants to come or go waits for that moment.
const R = (a, b) => a + Math.random() * (b - a), ease = x => x * x * (3 - 2 * x);
const KIND = { calm: [.085, .05, .17], slow: [.17, .16, .34], quick: [.06, .05, .12] }; // closing, shut, opening, in seconds
export class Lids {
  constructor() { const [a, b] = document.querySelectorAll('#lids i'); this.a = a; this.b = b; this.on = true; this.k = 0; this.next = R(6, 12); this.q = []; this.now = null; }
  // o: called once, in the dark
  go(kind = 'calm', o) { if (this.now) { if (o) this.now.shut ? this.q.push(['quick', o]) : this.now.do.push(o); return; } this.now = { p: KIND[kind], t: 0, shut: 0, do: o ? [o] : [] }; }
  clear() { this.now = null; this.q = []; this.draw(0); }
  draw(k) { if (k === this.k) return; this.k = k; const v = k > 0 ? 'visible' : 'hidden'; if (v !== this.v) { this.v = v; this.a.style.visibility = this.b.style.visibility = v; } this.a.style.transform = `translateY(${-100 + 100 * k}%)`; this.b.style.transform = `translateY(${100 - 100 * k}%)`; }
  // may: is there a pair of open eyes at all; fear: 0 to 1; dark: told whenever they are shut
  update(dt, may, fear, dark) { if (!may) { if (this.now || this.k) { for (const f of this.now?.do || []) f(); this.clear(); } return; }
    const w = this.now; if (!w) { if (this.q.length) { this.go(...this.q.shift()); return; } if ((this.next -= dt * (1 + 1.1 * fear)) < 0) { this.next = R(12, 28); if (!this.on) return; const r = Math.random(); this.go(r < .14 ? 'slow' : 'calm'); if (r > .84) this.q.push(['quick']); } return; }
    w.t += dt; const [c, h, o] = w.p; let k; if (w.t < c) k = ease(w.t / c); else if (w.t < c + h || !w.shut) { k = 1; if (!w.shut) { w.shut = 1; w.t = c; for (const f of w.do) f(); dark?.(); } } else k = 1 - ease(Math.min(1, (w.t - c - h) / o)); if (w.t >= c + h + o) { this.now = null; k = 0; } this.draw(k); }
}
