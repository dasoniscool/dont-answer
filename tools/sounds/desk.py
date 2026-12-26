# The editing desk: cut, clean, bend, layer and level real recordings. Nothing here makes sound out of nothing.
import os, numpy as np
from math import gcd
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample_poly, stft, istft, hilbert
from scipy.ndimage import minimum_filter1d, uniform_filter1d, uniform_filter
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, '..', '..', 'work', 'snd', 'raw'); USED = set(); _c = {}
db = lambda g: 10 ** (g / 20)
def fade(x, a=.004, b=.012):
    x = x.copy(); n = min(len(x) // 2, max(1, int(a * SR))); m = min(len(x) // 2, max(1, int(b * SR))); x[:n] *= .5 - .5 * np.cos(np.linspace(0, np.pi, n)); x[-m:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, m)); return x
def R(i, a=0, b=None, f=(.004, .012)):
    i = str(i); USED.add(i)
    if i not in _c:
        sr, x = wavfile.read(os.path.join(RAW, i + '.wav')); x = x.astype(np.float64) / (32768 if x.dtype == np.int16 else 2147483648); x = x.mean(1) if x.ndim > 1 else x; g = gcd(sr, SR); x = resample_poly(x, SR // g, sr // g) if sr != SR else x; _c[i] = x - x.mean()
    x = _c[i][int(a * SR):int(b * SR) if b else None]; return fade(x, *f)
def hp(x, f, o=2): return sosfiltfilt(butter(o, f, 'hp', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfiltfilt(butter(o, f, 'lp', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return lp(hp(x, a, o), b, o)
def eq(x, *bands): # (freq, dB, octaves wide)
    X = np.fft.rfft(x, len(x) + 4096); f = np.fft.rfftfreq(len(x) + 4096, 1 / SR) + 1e-3; g = np.zeros_like(f)
    for q, d, w in bands: g += d * np.exp(-.5 * (np.log2(f / q) / (w / 2)) ** 2)
    return np.fft.irfft(X * db(g))[:len(x)]
def tilt(x, d, f0=1000): # d dB per octave
    X = np.fft.rfft(x, len(x) + 4096); f = np.maximum(np.fft.rfftfreq(len(x) + 4096, 1 / SR), 30); return np.fft.irfft(X * db(np.clip(d * np.log2(f / f0), -40, 24)))[:len(x)]
def clean(x, amt=16, q=12, over=1.6): # learn the hiss and hum from the quietest moments, turn only that down
    if len(x) < 4096: return x
    p = np.pad(x, 4096, 'reflect'); f, t, Z = stft(p, SR, nperseg=2048, noverlap=1536); M = np.abs(Z); lv = M.mean(0); k = np.argsort(lv)[:max(4, int(len(lv) * q / 100))]; N = M[:, k].mean(1, keepdims=True) * 1.12
    G = np.clip((M ** 2 - over * N ** 2) / (M ** 2 + 1e-14), 0, 1) ** .5; G = uniform_filter(G, (3, 5)); Z = Z * np.maximum(G, db(-amt)); return istft(Z, SR, nperseg=2048, noverlap=1536)[1][4096:4096 + len(x)]
def speed(x, r): # tape speed: slower is lower and longer
    p = 2048; y = np.pad(x, p); n = len(y); m = int(round(n / r)); X = np.fft.rfft(y); k = m // 2 + 1; Y = np.zeros(k, complex); c = min(k, len(X)); Y[:c] = X[:c]; z = np.fft.irfft(Y, m) * m / n; q = int(p / r); return z[q:m - q]
def bend(x, pts): # speed that changes along the way: [(seconds, rate), ...]
    y = resample_poly(x, 2, 1); t, r = zip(*pts); T = np.arange(int(len(x) * 4)) / SR; rate = np.interp(T, t, r); pos = np.cumsum(rate); pos = pos[pos < len(x) - 2]; return np.interp(pos * 2, np.arange(len(y)), y)
def rev(x): return x[::-1].copy()
def drive(x, d): p = np.abs(x).max() + 1e-9; return np.tanh(x / p * d) / np.tanh(d) * p
def env(x, ms=5): return np.sqrt(np.maximum(uniform_filter1d(x ** 2, max(1, int(ms * SR / 1000))), 0) + 1e-14)
def shape(x, pts): t, g = zip(*pts); return x * np.interp(np.arange(len(x)) / SR, t, g)
def squash(x, by=.5, ms=20): e = env(x, ms); m = e.max(); return x * (np.maximum(e, m * .02) / m) ** -by
def limit(x, top=.89):
    n = 240; p = np.pad(np.abs(x), n); g = np.minimum(1, top / (uniform_filter1d(-minimum_filter1d(-p, n), 1) + 1e-9)); g = uniform_filter1d(minimum_filter1d(g, n), n // 2); return x * g[n:n + len(x)]
def level(x, rms=-17, top=.89):
    e = env(x, 60).max(); return limit(x * db(rms) / (e + 1e-9), top)
def mix(*parts, n=None): # (sound, dB, start) each first brought to the same loudness
    parts = [(x / (env(x, 40).max() + 1e-9), g, o) for x, g, o in parts]; L = max(int(o * SR) + len(x) for x, g, o in parts); y = np.zeros(L)
    for x, g, o in parts: s = int(o * SR); y[s:s + len(x)] += x * db(g)
    return y if n is None else fade(y[:int(n * SR)], .001, .05)
def hits(i, n, L=.35, pre=.004, gap=.16, a=0, b=None, den=14, low=.10, f=60, soft=.05):
    x = R(i, a, b); x = clean(x, den) if den else x; x = hp(x, f) if f else x; e = env(x, 6); st = 48; E = e[::st]; g = int(gap * SR / st); out = []
    for k in np.argsort(-E):
        if E[k] < E.max() * low: break
        if all(abs(k - o) > g for o in out): out.append(int(k))
    out.sort(); S = []
    for k in out:
        j = k; lim = max(0, k - int(.05 * SR / st))
        while j > lim and E[j] > E[k] * .07: j -= 1
        S.append(j)
    P = []
    for q, (j, k) in enumerate(zip(S, out)):
        s = max(0, j * st - int(pre * SR)); en = min(len(x), s + int(L * SR)); en = min(en, S[q + 1] * st - 200) if q + 1 < len(S) else en
        if en - s > .05 * SR: P.append((E[k], s, en))
    P.sort(key=lambda p: -p[0]); P = P[:n] if len(P) <= n + 1 else P[1:n + 1] if P[0][0] > 2 * P[1][0] else P[:n]; P.sort(key=lambda p: p[1]); return [fade(x[s:e_], .0015, soft) for _, s, e_ in P]
def loop(x, sec, xf=1.0): # seam hidden by an equal-power crossfade; .1 s of run-over on both ends so compression can't click
    n = int(sec * SR); m = int(xf * SR); x = x[:n + m]
    if len(x) < n + m: n = len(x) - m
    w = np.sin(np.linspace(0, np.pi / 2, m)); y = x[:n].copy(); y[:m] = x[:m] * w + x[n:n + m] * w[::-1]; p = int(.1 * SR); return np.concatenate([y[-p:], y, y[:p]])
def even(x, sec=.4): e = env(x, sec * 1000); return x * np.median(e) / np.maximum(e, np.median(e) * .3) # for loops: no swells to give the seam away
