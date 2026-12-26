"""Flesh as a mathematical volume: every bone, muscle and hollow is a simple solid; they melt together with a chosen softness."""
import numpy as np
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a-b), 0)/k; return np.minimum(a, b) - h*h*h*k/6
def smax(a, b, k): return -smin(-a, -b, k)
class Cone:  # round cone a->b, radii ra->rb, optionally flattened across `flat` axis by factor f
    def __init__(s, a, b, ra, rb, k=.02, op='+', flat=None, f=1.0): s.a, s.b, s.ra, s.rb, s.k, s.op = np.array(a,float), np.array(b,float), ra, rb, k, op; s.flat = None if flat is None else np.array(flat,float)/np.linalg.norm(flat); s.f = f; s.c = (s.a+s.b)/2; s.R = np.linalg.norm(s.b-s.a)/2 + max(ra, rb)*max(1, f)
    def d(s, p):
        q = p - s.a
        ba = s.b - s.a; L = ba@ba + 1e-12; t = np.clip(q@ba/L, 0, 1); r = q - t[...,None]*ba
        if s.flat is not None: u = r@s.flat; r = r + (u*(1/s.f - 1))[...,None]*s.flat; n = np.sqrt((r*r).sum(-1)); return (n - (s.ra + (s.rb-s.ra)*t))*min(1, s.f)
        return np.sqrt((r*r).sum(-1)) - (s.ra + (s.rb-s.ra)*t)
class Ell:  # ellipsoid with radii r and rotation M (rows = local axes)
    def __init__(s, c, r, k=.02, op='+', M=None): s.c, s.r, s.k, s.op = np.array(c,float), np.array(r,float), k, op; s.M = np.eye(3) if M is None else M; s.R = max(r)
    def d(s, p): q = (p - s.c)@s.M.T; a = np.sqrt(((q/s.r)**2).sum(-1)); b = np.sqrt(((q/s.r**2)**2).sum(-1)) + 1e-9; return a*(a-1)/b
def rot(ax, ay, az):
    cx, sx, cy, sy, cz, sz = np.cos(ax), np.sin(ax), np.cos(ay), np.sin(ay), np.cos(az), np.sin(az)
    return np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
def evaluate(prims, p, reach=.12, c=None, R=0):
    d = np.full(p.shape[:-1], reach, np.float32)
    for q in prims:
        if c is not None and np.linalg.norm(q.c - c) > q.R + R + reach + q.k: continue
        e = q.d(p)
        if q.op == '+': d = smin(d, e, q.k)
        elif q.op == '-': d = smax(d, -e, q.k)
        else: d = smax(d, e, q.k)
    return d.astype(np.float32)
def _block(a):
    prims, lo, n, h, fn = a; ax = [lo[i] + h*np.arange(n[i]) for i in range(3)]; p = np.stack(np.meshgrid(*ax, indexing='ij'), -1); c = lo + h*(np.array(n)-1)/2; R = h*np.linalg.norm(np.array(n)-1)/2
    if not any(np.linalg.norm(q.c-c) < q.R + R + q.k + .03 for q in prims if q.op == '+'): return None
    d = evaluate(prims, p, .12, c, R)
    if fn is not None and np.abs(d).min() < .03: d = fn(p, d)
    return d
def mesh(prims, lo, hi, h, pool=None, fn=None, B=40):
    from skimage.measure import marching_cubes
    lo, hi = np.array(lo,float), np.array(hi,float); N = np.ceil((hi-lo)/h).astype(int)+1; F = np.full(N, .12, np.float32); jobs, at = [], []
    for i in range(0,N[0],B):
        for j in range(0,N[1],B):
            for k in range(0,N[2],B): n = tuple(np.minimum(B, N-(i,j,k))); jobs.append((prims, lo+h*np.array([i,j,k]), n, h, fn)); at.append((i,j,k))
    for (i,j,k), r in zip(at, (pool.imap(_block, jobs, 8) if pool else map(_block, jobs))):
        if r is not None: F[i:i+r.shape[0], j:j+r.shape[1], k:k+r.shape[2]] = r
    v, f, _, _ = marching_cubes(F, 0, spacing=(h,h,h)); return v + lo, f[:, ::-1].copy() if False else f
# smooth value noise, vectorised
_rng = np.random.default_rng(5); _T = _rng.random(65536).astype(np.float32)
def noise(p, s=0):
    i = np.floor(p).astype(np.int64); f = p - i; f = f*f*(3-2*f); r = 0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                n = _T[((i[...,0]+a)*7919 ^ (i[...,1]+b)*104729 ^ (i[...,2]+c)*1299709 ^ s*15485863) & 65535]
                r = r + n*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return r*2-1
def fbm(p, o=4, s=0): return sum(noise(p*2**i, s+i)*.5**i for i in range(o))/(2-2*.5**o)
