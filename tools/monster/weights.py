"""Which bone moves which bit of skin, worked out from the anatomy (no painting, no guessing)."""
import numpy as np; from creature import *
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def hats(s, mids):  # smooth hand-over between the middles of neighbouring bones
    W = np.zeros((len(s), len(mids))); i = np.clip(np.searchsorted(mids, s)-1, 0, len(mids)-2); t = np.clip((s-np.array(mids)[i])/(np.array(mids)[i+1]-np.array(mids)[i]), 0, 1); r = np.arange(len(s)); W[r,i] = 1-t; W[r,i+1] = t; return W
def poly(p, pts):  # nearest place on a chain: arc length and distance
    best = np.full(len(p), 1e9); s = np.zeros(len(p)); at = 0
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        ab = b-a; n = np.linalg.norm(ab); t = (p-a)@ab/n; t = np.clip(t, -9 if k == 0 else 0, n if k < len(pts)-2 else 9); d = np.linalg.norm(p-a-t[:,None]*ab/n, axis=1); w = d < best; best[w] = d[w]; s[w] = at+t[w]; at += n
    return s, best
CORE = ['hips','spine1','spine2','spine3','spine4','chest','neck1','neck2','neck3','neck4','neck5','neck6','neck7','head']
def weigh(p):
    p = np.asarray(p, float); n = len(p); W = np.zeros((n, len(BONES))); y = p[:,1]; put = lambda b, w: np.add.at(W, (slice(None), IDX[b]), w)
    hy = [J[c][1] for c in CORE] + [3.14]; mids = [(a+b)/2 for a, b in zip(hy, hy[1:])]; mids[0] = 1.55; mids[-1] = 2.915; core = hats(y, mids); left = np.ones(n)
    for s, S in ((1,'L'),(-1,'R')):
        m = V(s,1,1); a = [q*m for q in ARM]; l = [q*m for q in LEG]
        # arm
        sa, da = poly(p, a[1:]); u = (a[2]-a[1])/np.linalg.norm(a[2]-a[1]); t = (p-a[1])@u; perp = np.linalg.norm(p-a[1]-t[:,None]*u, axis=1); near = np.where(sa > .36, ss(.16,.12,da), ss(.100,.058,perp)) * ss(.12,.16,p[:,0]*s)
        arm = near*ss(-.030,.060,t); W_arm = arm; cl = ss(.045,.21,p[:,0]*s)*ss(2.02,2.24,y)*ss(2.52,2.36,y)*(1-arm)
        put('clav'+S, cl); left -= cl
        L1, L2, L3 = [np.linalg.norm(a[k+1]-a[k]) for k in (1,2,3)]; j2, j3, j4 = L1, L1+L2, L1+L2+L3; r = .042
        up = ss(j2+.0, j2-r, sa); fo = ss(j2, j2+r, sa)*ss(j3, j3-r*.8, sa); me = ss(j3, j3+r*.8, sa)*ss(j4+.014, j4-.020, sa); ha = ss(j4-.020, j4+.014, sa); e1 = np.clip(1-up-fo-(sa > j2+r)*1., 0, 1)*(sa < j2+r); e2 = np.clip(1-fo-me-ha, 0, 1)*(sa > j3-r)*(sa < j3+r)
        tw = 1-ss(0,.55*L1,t); put('uarmT'+S, arm*up*tw); put('uarm'+S, arm*up*(1-tw)); put('elbH'+S, arm*e1); put('fore'+S, arm*fo); put('midH'+S, arm*e2); mt = ss(j3+.35*L3, j4-.01, sa); put('meta'+S, arm*me*(1-mt)); put('metaT'+S, arm*me*mt)
        # fingers
        F = [[q*m for q in f] for f in FING]; R = [poly(p, f) for f in F]; D = np.stack([r_[1] for r_ in R], 1); e = np.exp(-(D-D.min(1, keepdims=True))/.0035); e /= e.sum(1, keepdims=True); palm = np.ones(n)
        for i, f in enumerate(F):
            sf = R[i][0]; ln = np.cumsum([0]+[np.linalg.norm(q-o) for o, q in zip(f, f[1:])]); g = ss(-.012,.016,sf)*e[:,i]; b1, b2 = ss(ln[1]-.011,ln[1]+.011,sf), ss(ln[2]-.010,ln[2]+.010,sf); palm -= g
            for k, w in enumerate(((1-b1), b1*(1-b2), b1*b2)): put(f'fing{i}{k}{S}', arm*ha*g*w)
        put('hand'+S, arm*ha*np.clip(palm,0,1)); left -= arm
        # leg
        sl, dl = poly(p, l); u = (l[1]-l[0])/np.linalg.norm(l[1]-l[0]); t = (p-l[0])@u; leg = ss(-.035,.10,t)*ss(-.004,.030,p[:,0]*s)*(p[:,0]*s > 0)*(y < 1.56)*(dl < .22)*(1-ss(.35,.45,np.abs(p[:,0]))*(y > .45)); leg *= (1-arm)
        L1, L2, L3 = [np.linalg.norm(l[k+1]-l[k]) for k in (0,1,2)]; j2, j3, j4 = L1, L1+L2, L1+L2+L3; r = .055
        up = ss(j2, j2-r, sl); fo = ss(j2, j2+r, sl)*ss(j3, j3-.030, sl); me = ss(j3, j3+.030, sl); e1 = np.clip(1-up-fo, 0, 1)*(sl < j2+r)*(sl > j2-r); e2 = np.clip(1-fo-me, 0, 1)*(sl > j3-.030)*(sl < j3+.030); tw = 1-ss(0,.55*L1,t)
        put('thighT'+S, leg*up*tw); put('thigh'+S, leg*up*(1-tw)); put('kneeH'+S, leg*e1); put('shin'+S, leg*fo); put('hockH'+S, leg*e2)
        F = [[q*m for q in f] for f in TOES]; R = [poly(p, f) for f in F]; D = np.stack([r_[1] for r_ in R], 1); e = np.exp(-(D-D.min(1, keepdims=True))/.004); e /= e.sum(1, keepdims=True); pad = np.ones(n)
        for i, f in enumerate(F):
            sf = R[i][0]; ln = np.linalg.norm(f[1]-f[0]); g = ss(-.012,.014,sf)*e[:,i]*(y < .09); b = ss(ln-.012,ln+.012,sf); pad -= g; put(f'toe{i}0{S}', leg*me*g*(1-b)); put(f'toe{i}1{S}', leg*me*g*b)
        put('foot'+S, leg*me*np.clip(pad,0,1)); left -= leg
    left = np.clip(left, 0, 1); f = np.clip((p[:,2]+.04)/.08, 0, 1); rib = .75*ss(1.93,2.04,y)*ss(2.34,2.22,y)*(.35+.65*f); bel = .8*ss(1.64,1.72,y)*ss(1.95,1.84,y)*f; thr = .7*np.exp(-(((y-2.70)/.035)**2))*ss(.045,.075,p[:,2])
    q = p-JAW; ang = np.degrees(np.arctan2(q[:,1], q[:,2]+.012)); jw = ss(-8,-42,ang)*ss(2.775,2.845,y)*ss(2.962,2.93,y)*ss(-.01,.030,p[:,2])*(y < 2.97)
    for b, w in (('ribs',rib),('belly',bel),('throat',thr),('jaw',jw)): put(b, left*w); left = left*(1-w)
    for i, c in enumerate(CORE): put(c, left*core[:,i])
    s = W.sum(1, keepdims=True); W[s[:,0] < 1e-6, IDX['hips']] = 1; return W/np.maximum(W.sum(1, keepdims=True), 1e-9)
def smooth(W, f, it=3):
    from scipy.sparse import coo_matrix; n = len(W); e = np.r_[f[:,[0,1]], f[:,[1,2]], f[:,[2,0]]]; A = coo_matrix((np.ones(len(e)*2), (np.r_[e[:,0],e[:,1]], np.r_[e[:,1],e[:,0]])), shape=(n,n)).tocsr(); A.data[:] = 1; d = np.maximum(np.asarray(A.sum(1)).ravel(), 1)
    W0 = W; lone = np.asarray(A.sum(1)).ravel() == 0
    for _ in range(it): W = .5*W + .5*(A@W)/d[:,None]
    W[lone] = W0[lone]; return W
def four(W):
    i = np.argsort(-W, 1)[:,:4]; w = np.take_along_axis(W, i, 1); w /= w.sum(1, keepdims=True); return i.astype(np.uint16), w.astype(np.float32)
