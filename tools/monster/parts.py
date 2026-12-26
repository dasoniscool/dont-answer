"""Everything that hangs off it: tube hair, horn, wires, neck cables, loops, shreds, quills, teeth, strands of spit."""
import numpy as np; from creature import *; from weights import weigh, hats
R = np.random.default_rng(23); nrm = lambda v: v/np.linalg.norm(v)
class Bag:
    def __init__(s): s.v, s.n, s.uv, s.w, s.sw, s.f, s.c = [], [], [], [], [], [], 0
    def tube(s, pts, rad, W, sway, sides=8, vs=24., cap=True):
        """pts: curve, rad: radius per point, W: weights per point (n x bones), sway: how freely each point swings"""
        P = np.array(pts, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:,None]; N = np.cross(T[0], (0,0,1) if abs(T[0][2]) < .9 else (1,0,0)); N = nrm(N); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; a = np.linspace(0, 2*np.pi, sides+1); b0 = s.c
        for i in range(n):
            N = nrm(N - T[i]*(N@T[i])); B = np.cross(T[i], N); d = np.cos(a)[:,None]*N + np.sin(a)[:,None]*B; s.v.append(P[i] + d*rad[i]); s.n.append(d); s.uv.append(np.stack([a/(2*np.pi), np.full(sides+1, L[i]*vs)], 1)); s.w.append(np.repeat(W[i][None], sides+1, 0)); s.sw.append(np.full(sides+1, sway[i])); s.c += sides+1
        for i in range(n-1):
            for k in range(sides): q = b0+i*(sides+1)+k; s.f += [(q, q+1, q+sides+1), (q+1, q+sides+2, q+sides+1)]
    def out(s): return [np.concatenate(x) for x in (s.v, s.n, s.uv, s.w, s.sw)] + [np.array(s.f)]
def spline(pts, n):
    p = np.array(pts, float); p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); o = []
    for t in np.linspace(0, len(p)-3-1e-6, n): i = int(t); f = t-i; a, b, c, d = p[i:i+4]; o.append(.5*(2*b + (c-a)*f + (2*a-5*b+4*c-d)*f*f + (3*b-a-3*c+d)*f**3))
    return np.array(o)
def one(b, n): W = np.zeros((n, len(BONES))); W[:, IDX[b]] = 1; return W
def anchored(p, n): return np.repeat(weigh(np.array([p])), n, 0)
def surface(d, o, lo=.0, hi=.3):  # walk in from outside to the skin
    from sdf import evaluate; t = hi
    for _ in range(40):
        q = o+d*t; e = float(evaluate(BODY, q[None], .3, q, 0)[0]); t -= e*.9
        if abs(e) < .0008: break
    return o+d*t
def build():
    global BODY; from sculpt import body; BODY = body(); tubes, strands, teeth = Bag(), Bag(), Bag()
    for i, (pts, r) in enumerate(HAIR):  # swinging hair: weights handed from link to link
        n = 24; c = spline(pts, n); s = np.linspace(0, 4, n); W = np.zeros((n, len(BONES))); H = hats(s, [-.35,.5,1.5,2.5,3.5]); W[:, IDX['head']] = H[:,0]
        for k in range(4): W[:, IDX[f'hair{i:02d}{k}']] = H[:,k+1]
        rad = r*(1+.08*np.sin(s*3+i))*np.clip(1.10-.05*s, 0, 1); rad[-1] *= .04; rad[-2] *= .55; rad[-3] *= .85; tubes.tube(c, rad, W, np.zeros(n))
        for j in range(2):  # thinner companions wound loosely round it
            q = c.copy(); ph = R.uniform(0,6.3); am = R.uniform(.014,.024)*np.linspace(.5,1,n); q += np.stack([np.cos(s*1.5+ph)*am, R.normal(0,.004)+0*s, np.sin(s*1.5+ph)*am], 1); rd = np.full(n, R.uniform(.0055,.0085)); rd[-1] *= .3; m = n - R.integers(0,6); rd[m-1] *= .04; rd[m-2] *= .6; tubes.tube(q[:m], rd[:m], W[:m], .10*np.linspace(0,1,m)**2, 7)
    crown = V(-.020,3.128,.020); hs = lambda az, up: HC + V(np.sin(az)*np.sqrt(1-up*up)*.100, .118*up, np.cos(az)*np.sqrt(1-up*up)*.108)
    for i in range(58):  # hair lying over the scalp, spilling over the edge of the face
        az = i/58*2*np.pi + R.normal(0,.07); front = np.cos(az) > .5; e = R.uniform(.30,.44) if front else R.uniform(-.25,.25); r = R.uniform(.0068,.0112); pts = [crown+R.normal(0,.010,3)]
        for t in (.25,.5,.75,1): up = .985*(1-t)+e*t; p = hs(az+R.normal(0,.10)*t, up); pts.append(HC+(p-HC)*(1.02+.09*np.sin(t*3)+R.uniform(0,.07)))
        if not front: pts.append(pts[-1]+V(np.sin(az)*.012,-.05,np.cos(az)*.012))
        n = 13; tubes.tube(spline(pts, n), r*np.r_[.8,np.ones(n-3),.8,.05], one('head', n), np.zeros(n))
    for i in range(9):  # second, looser layer: bent loops standing off the head
        az = R.uniform(.75, 2*np.pi-.75); a, b = hs(az-.35,.72), hs(az+.35,R.uniform(.0,.3)); m = hs(az,.45); m = HC+(m-HC)*R.uniform(1.35,1.62); n = 16; tubes.tube(spline([a, (a+m)/2+V(0,.02,0), m, (b+m)/2-V(0,.02,0), b], n), np.full(n, R.uniform(.009,.013)), one('head', n), np.zeros(n))
    for i in range(11):  # the tuft on top: strands dragged up into one crooked point, some giving up early
        n = 16; k = i/10; far = 1-.62*k; a0 = i*2.4; o = V(np.cos(a0),0,np.sin(a0))*R.uniform(.018,.034); path = [V(-.018,3.075,.022), V(-.030,3.135,.012), V(-.038,3.190,.004), V(-.068,3.236,-.002), V(-.108,3.272,.004)]; c = spline(path, 24)[:max(9,int(24*far))]; c = spline(c[::2], n); t = np.linspace(0,1,n)
        c = c + o*(1-t[:,None])**.8*1.25 + np.stack([np.cos(t*5+a0), 0*t, np.sin(t*5+a0)],1)*.007*(1-t[:,None]*.6) + (V(R.normal(0,.03),-.018,R.normal(0,.03))*(t[:,None]**3) if k > .3 else 0); tubes.tube(c, np.linspace(R.uniform(.009,.0135),.0014,n), one('head', n), .25*t**2)
    for i in range(3):  # cables going down the neck into the collar
        n = 26; a0 = (1.9,-2.2,3.0)[i]; ys = np.linspace(2.90,2.37,9); pts = [surface(nrm(V(np.sin(a0+(2.9-y)*(1.6,-1.3,.8)[i]),0,np.cos(a0+(2.9-y)*(1.6,-1.3,.8)[i]))), V(0,y,np.interp(y,[2.38,2.87],[-.005,.040])))+V(0,0,0) for y in ys]; c = spline(pts, n); tubes.tube(c, np.full(n,(.0105,.0095,.012)[i]), weigh(c), np.zeros(n))
    for i in range(16):  # loops under the arms and round the shoulders
        s = 1 if i % 2 else -1; m = V(s,1,1); a = V(R.uniform(.12,.22),R.uniform(2.12,2.30),R.uniform(-.10,.06))*m; b = (V(.245,2.27,-.03)+(ARM[2]-ARM[1])*R.uniform(.03,.16))*m; a = surface(nrm(V(s*.9,0,.35 if i % 4 < 2 else -.5)), V(0,a[1],-.03)) if i < 12 else a; drop = R.uniform(.07,.20); mid = (a+b)/2-V(0,drop,0)+V(0,0,R.uniform(-.05,.05)); n = 18; c = spline([a, a*.65+mid*.35-V(0,drop*.35,0), mid, b*.65+mid*.35-V(0,drop*.35,0), b], n); t = np.linspace(0,1,n)[:,None]; W = weigh(np.array([a]))*(1-t)+weigh(np.array([b]))*t; tubes.tube(c, np.full(n,R.uniform(.0055,.0095)), W, .55*np.sin(t[:,0]*np.pi)**2)
    # thin wires feeling their way up from the crown
    for i in range(11):
        n = 26; L = R.uniform(.16,.42); p = crown+R.normal(0,.028,3)*V(1,.3,1); v = nrm(V(R.normal(0,.5),1,R.normal(0,.3))); pts = [p]
        for k in range(8): v = nrm(v+R.normal(0,.50,3)+V(0,.16,0)); pts.append(pts[-1]+v*L/8)
        strands.tube(spline(pts, n), np.linspace(.0017,.0006,n), one('head', n), np.linspace(0,1,n)**1.5, 4)
    def hang(p, L, r, k=5, wob=.10, w=None, sides=4):
        n = 9; v = V(0,-1,0); pts = [p]
        for _ in range(k): v = nrm(v+R.normal(0,wob,3)+V(0,-.25,0)); pts.append(pts[-1]+v*L/k)
        strands.tube(spline(pts, n), r*np.linspace(1,.08,n), anchored(p, n) if w is None else w, .9*np.linspace(0,1,n)**1.4, sides)
    for i in range(210):  # rags of skin from the ribs, armpits and hips
        k = i % 13; a = R.uniform(0,2*np.pi); y = R.uniform(1.90,2.02) if k < 6 else R.uniform(2.04,2.20) if k < 9 else R.uniform(1.46,1.63); p = surface(V(np.sin(a),0,np.cos(a)), V(0,y,-.045)); hang(p, R.uniform(.05,.20)*(2.1 if R.random() < .15 else 1)*(1.7 if k > 8 else 1), R.uniform(.0022,.0062)*(1.25 if k > 8 else 1))
    for i in range(70):  # and from the arms
        s = 1 if i % 2 else -1; k = R.choice([1,1,1,2,2,3]); t = R.random(); p = (ARM[k]+(ARM[k+1]-ARM[k])*t)*V(s,1,1)-V(0,.012,0)+V(0,0,R.uniform(-.02,.012)); hang(p, R.uniform(.03,.16)*(1.8 if R.random() < .12 else 1), R.uniform(.0014,.0036))
    for i in range(150):  # quills over the shoulders, back and nape
        u = R.random(); s = R.choice([1,-1]); y = R.uniform(2.10,2.40); a = np.pi+s*R.uniform(.05,1.5)
        o = V(0,y,-.03) if u < .6 else (ARM[1]*V(s,1,1) if u < .85 else V(0,R.uniform(2.45,2.85),.02)); d = nrm(V(np.sin(a),R.uniform(-.1,.7),np.cos(a))); p = surface(d, o); L = R.uniform(.025,.085)*(1.9 if R.random() < .12 else 1); d2 = nrm(d+V(0,-.35,0)+R.normal(0,.25,3)); n = 4; strands.tube(np.array([p-d*.004, p+d*L*.35, p+d*L*.6+d2*L*.1, p+d*L*.7+d2*L*.35]), np.array([.0024,.0017,.0010,.0003]), anchored(p, n), np.array([0,.02,.05,.12]), 3)
    # teeth: too many, too long, too thin, set back behind the lips
    MY = 2.909
    for up in (1,0):
        for i in range(15):
            t = (i/14-.5)*2; x = t*.031+R.normal(0,.0006); z = .108-.034*t*t - (0 if up else .006); L = R.uniform(.012,.021)*(1.25 if R.random() < .2 else 1); y0 = MY+.012 if up else MY-.017; d = nrm(V(R.normal(0,.10),-1 if up else 1,R.normal(-.05,.10))); n = 5; p = V(x,y0,z); teeth.tube(np.array([p+d*L*q for q in (0,.3,.62,.88,1)]), R.uniform(.0014,.0021)*np.array([1,1.05,.86,.5,.12]), one('head' if up else 'jaw', n), np.zeros(n), 5)
    for i in range(9):  # wet strands that stretch when the jaw drops
        t = R.uniform(-1,1); n = 9; a, b = V(t*.030,MY+.010,.094-.030*t*t), V(t*.028+R.normal(0,.004),MY-.014,.090-.030*t*t); q = np.linspace(0,1,n)[:,None]; W = one('head',n)*(1-q)+one('jaw',n)*q; strands.tube(a+(b-a)*q, .0016*(.35+1.3*np.abs(q[:,0]-.5)**1.5*2), W, .25*np.sin(q[:,0]*np.pi), 4)
    return dict(tubes=tubes.out(), strands=strands.out(), teeth=teeth.out())
if __name__ == '__main__':
    P = build(); np.savez('../../work/parts.npz', **{f'{k}{i}': x.astype(np.float32) if x.dtype.kind == 'f' else x for k, a in P.items() for i, x in enumerate(a)})
    for k, a in P.items(): print(k, len(a[0]), 'points', len(a[5]), 'triangles')
