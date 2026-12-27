// How much noise you are making: the last few seconds of it, and one plain word for now.
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), LO = 26, HI = 82, N = 46, WORDS = [[.06, 'Silent'], [.48, 'Quiet'], [.68, 'Medium'], [.86, 'Loud'], [9, 'Too loud']];
export class Loud {
  constructor() { this.c = document.getElementById('loudC'); this.w = document.getElementById('loudW'); this.box = document.getElementById('loud'); this.x = this.c.getContext('2d'); this.h = new Float32Array(N); this.v = 0; this.t = 0; this.peak = 0; this.hold = 0; this.top = 0; this.on = true; this.shown = null; this.m = document.getElementById('loudM'); }
  // the little microphone beside it: struck through when it is off, alight while it hears you
  mic(on, lv) { const s = on ? lv > 0 ? 'hears' : 'on' : 'off'; if (s !== this.ms) { this.ms = s; this.m.dataset.s = s; this.m.lastElementChild.textContent = on ? '' : 'Microphone off'; } }
  hit(db) { const k = clamp((db - LO) / (HI - LO)); if (k > this.v) this.v = k; if (k > this.peak) this.peak = k; }
  update(dt, voice, show) { show = show && this.on; if (show !== this.shown) { this.shown = show; this.box.classList.toggle('on', show); } if (voice > 0) this.hit(voice); const now = this.v; this.v *= Math.exp(-dt * 7);
    if (now >= this.top || (this.hold -= dt) < 0) { this.top = now; this.hold = .9; const s = WORDS.find(q => now < q[0])[1]; if (s !== this.say) { this.say = s; this.w.textContent = s; this.box.dataset.k = [0, 1, 1, 2, 3][WORDS.findIndex(q => q[1] === s)]; } }
    if ((this.t -= dt) > 0) return; this.t = Math.max(-.05, this.t) + .06; this.h.copyWithin(0, 1); this.h[N - 1] = Math.max(this.peak, this.v); this.peak = 0; if (!show) return; const x = this.x, w = this.c.width, H = this.c.height, s = w / N; x.clearRect(0, 0, w, H); for (let i = 0; i < N; i++) { const v = this.h[i], l = Math.max(2, v * H), a = .25 + .75 * (i / N); x.fillStyle = v < WORDS[1][0] ? `rgba(190,182,160,${a * .75})` : v < WORDS[2][0] ? `rgba(206,186,128,${a * .9})` : v < WORDS[3][0] ? `rgba(222,160,62,${a})` : `rgba(226,74,48,${a})`; x.fillRect(i * s + 1, (H - l) / 2, s - 2, l); } }
  clear() { this.h.fill(0); this.v = this.peak = this.top = 0; }
}
