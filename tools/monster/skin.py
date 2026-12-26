"""Paints the skin from the real 3D position of every texel.  python skin.py body|face"""
import sys, time, numpy as np, os
from creature import *; from sdf import noise, fbm
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); mix = lambda a, b, t: a+(b-a)*t[...,None]; C = lambda *c: np.array(c, np.float32); MY = 2.909
seg = lambda p, a, b: (lambda t: (np.linalg.norm(p-a-t[...,None]*(b-a), axis=-1), t))(np.clip((p-a)@(b-a)/((b-a)@(b-a)), 0, 1))
def ridge(p, s, w): return np.clip(1-np.abs(noise(p, s))/w, 0, 1)   # hair-thin branching lines
def body(a):
    p, ao = a; x, y, z = p[...,0], p[...,1], p[...,2]; q = p.copy(); q[...,0] = np.abs(x)
    lim = [(ARM[1],ARM[2]),(ARM[2],ARM[3]),(ARM[3],ARM[4]),(LEG[0],LEG[1]),(LEG[1],LEG[2])]; best = np.full(x.shape, 9., np.float32); l = np.zeros_like(best); u = p*1.0
    for i, (A, B) in enumerate(lim): d, t = seg(q, A, B); w = d < best; best = np.where(w, d, best); l = np.where(w, t*np.linalg.norm(B-A)+i, l); u = np.where(w[...,None], q-A-t[...,None]*(B-A), u)
    limb = np.exp(-(best/.075)**2)*(y < 2.32)
    big, med, fine, grit = fbm(p*7, 4, 40), fbm(p*31, 3, 45), noise(p*210, 50), noise(p*620, 51)
    fib = noise(np.stack([u[...,0]*330, l*16, u[...,2]*330], -1), 52)*limb + noise(p*np.array([260,20,260]), 53)*(1-limb); cross = ridge(p*np.array([55,190,55])+2.2*noise(p*30, 54)[...,None], 55, .16)*(1-.4*limb); crack = ridge(p*46, 56, .055)*ss(-.1,.35,big)
    bone = np.zeros_like(best)
    for c, r in [(ARM[1],.05),(ARM[2],.040),(ARM[3],.032),(ARM[4],.028),(LEG[1],.050),(LEG[2],.034),(V(.13,1.63,-.03),.04)] + [(f[k],.017) for f in FING for k in range(3)] + [(f[k],.015) for f in TOES for k in range(2)]: bone = np.maximum(bone, np.exp(-(np.linalg.norm(q-c, axis=-1)/r)**2))
    ribs = ss(1.98,2.06,y)*ss(2.34,2.22,y)*ss(.10,.16,np.abs(x))*ss(.45,.9,ao); pale = np.clip(bone*.9+ribs*.55, 0, 1)*ss(.25,.75,ao)*(.65+.5*med)
    tip = np.zeros_like(best)
    for f in FING+TOES: d, t = seg(q, f[-2], f[-1]); tip = np.maximum(tip, ss(.016,.009,d)*ss(.25,.6,t))
    c = mix(C(.0095,.0085,.0082), C(.024,.020,.018), ss(-.4,.6,big+.4*med)); c = mix(c, C(.105,.083,.068), np.clip(pale*.62,0,1)); c = mix(c, C(.045,.010,.007), .55*ss(.62,.30,ao)*ss(-.1,.5,fbm(p*13,3,60))); c = mix(c, C(.004,.0035,.0035), .7*np.clip(cross*.5+crack,0,1)); c = mix(c, C(.006,.005,.005), tip)
    cav = np.sqrt(((p-V(0,MY,.075))/V(.046,.036,.075))**2 @ np.ones(3)); thr = seg(p, V(0,2.902,.08), V(0,2.80,.036))[0]; maw = np.maximum(ss(1.12,.98,cav), ss(.031,.026,thr))*(z < .125); c = mix(c, C(.040,.0035,.0025), maw); eh = np.maximum(ss(.032,.026,np.hypot(x-EYE[0][0],y-EYE[0][1])), ss(.032,.026,np.hypot(x-EYE[1][0],y-EYE[1][1])))*(z > .03); c = mix(c, C(.0015,.0012,.0012), eh); nk = ss(2.93,2.90,y)*ss(2.80,2.88,y)*(1-maw); c = mix(c, C(.040,.009,.007), .5*nk*ss(-.2,.4,med))
    drip = ss(.05,.45,noise(p*np.array([38,3.2,38]), 61)+.3*noise(p*np.array([90,8,90]), 62)); wet = np.clip(.55*drip + .35*ss(.0,.5,big), 0, 1); r = .62 - .34*wet + .10*med + .05*fine; r = r*(1-.55*tip); r = np.where(maw > .3, .16+.1*med, r); r = np.clip(r + .10*pale, .13, .85)
    h = .00042*fib + .00020*fine + .00007*grit - .00055*cross*(1-tip) - .0007*crack*(1-tip) + .0004*med*maw; return (c*(.85+.3*(fine*.5+.5))[...,None]).astype('f4'), r.astype('f4'), h.astype('f4')
def face(a):
    p, ao = a; x, y, z = p[...,0], p[...,1], p[...,2]; big, med, fine, grit = fbm(p*16, 4, 70), fbm(p*60, 3, 74), noise(p*420, 77), noise(p*1100, 78)
    c = mix(C(.60,.455,.325), C(.76,.655,.53), ss(-.5,.45,big+.35*med)); c = mix(c, C(.52,.27,.115), .50*ss(.034,.0,np.hypot((np.abs(x)-.030)*1.0,(y-(MY+.022))*.7))*ss(-.35,.4,med+big)); c = mix(c, C(.46,.34,.24), .6*ss(-.05,.6,fbm(p*np.array([30,9,30]),3,80)))
    soot = np.zeros_like(x); smear = noise(p*np.array([190,16,190]), 81)*.5+.5
    for i, e in enumerate(EYE):
        dx, dy = x-e[0], y-e[1]; d = np.hypot(dx, dy); r = (.0150,.0180)[i]; soot = np.maximum(soot, ss(r+.0055,r-.0005,d)); soot = np.maximum(soot, .62*np.exp(-((d-r)/(.0065,.0115)[i])**2)*(d > r)*(.55+.6*smear)); w = np.exp(-(dx/((.0115,.0165)[i]))**2)
        soot = np.maximum(soot, w*(dy < 0)*ss(-(.050,.095)[i],-.006,dy)*ss(.52,.86,noise(np.stack([x*520, y*7, z*90], -1), 82+i)*.5+.5+.16*w)*.95)
    lipd = np.abs(y-(MY-.0025) + .12*np.abs(x)*0); lip = ss(.0150,.0095,lipd+.0016*med)*ss(.037,.030,np.abs(x))*(z > .092); line = MY-.001+np.maximum(0,np.abs(x)-.028)*1.25; seam = np.exp(-((y-line)/.0022)**2)*(np.abs(x) > .024) + .45*np.exp(-((y-line)/.007)**2)*(np.abs(x) > .024)*(.5+.5*smear)
    ns = np.exp(-((x-.0105)/.0050)**2)*ss(2.950,2.965,y)*ss(3.052,3.03,y); nos = np.exp(-(np.hypot(np.abs(x-.0012)-.0054,(y-2.9500)*.8)/.0036)**2)*(z > .115)
    c = mix(c, C(.30,.155,.080), .55*np.clip(ns,0,1)); vein = ridge(p*34+.8*med[...,None], 90, .035)*ss(.1,.5,big+.3)*ss(.02,.055,np.abs(x)); c = mix(c, C(.30,.26,.27), .38*vein); crack = ridge(p*np.array([58,40,58])+.5*med[...,None], 91, .030)*ss(.0,.42,fbm(p*22,2,92)); c = mix(c, C(.075,.040,.026), .85*crack)
    speck = ss(.72,.86,noise(p*300, 93))*ss(.1,.5,fbm(p*28,2,94)); c = mix(c, C(.16,.075,.04), .6*speck); c = mix(c, C(.27,.085,.050), .50*np.clip(seam,0,1)); c = mix(c, C(.021,.0065,.0065), np.clip(lip*(.8+.35*smear),0,1)*.96)
    edge = np.maximum(ss(.090,.060,z + .012*fbm(p*50,3,95)), ss(3.070,3.100,y+.010*med)); c = mix(c, C(.20,.045,.022), .75*ss(.05,.5,edge)*(1-ss(.55,.95,edge))); c = mix(c, C(.010,.007,.006), ss(.45,.95,edge)); 
    for i, e in enumerate(EYE): soot = np.maximum(soot, np.maximum(ss((.0168,.0204)[i],(.0156,.0190)[i],np.hypot(x-e[0],y-e[1])), ss((.0215,.0250)[i],(.0185,.0220)[i],np.hypot(x-e[0],y-e[1]))*ss(.62,.40,ao)))
    c = mix(c, C(.0018,.0014,.0014), np.clip(soot,0,1)); c = mix(c, C(.006,.003,.003), np.clip(nos*1.2,0,1)); c = c*(1-.55*ss(.75,.25,ao))[...,None]
    inner = ((p-V(0,2.985,.014))/V(.067,.125,.080))**2 @ np.ones(3); back = ss(1.10,1.05,inner); c = mix(c, C(.006,.002,.002), back)
    hole = np.maximum(ss(.0175,.0155,np.hypot(x-EYE[0][0],y-EYE[0][1])), ss(.0210,.0190,np.hypot(x-EYE[1][0],y-EYE[1][1])))
    r = np.clip(.44 + .9*hole + .12*med + .07*fine - .17*ss(.1,.6,big) - .20*lip - .18*np.clip(soot,0,1)*smear + .2*crack - .15*np.clip(seam,0,1), .15, 1); h = .000085*fine*(1-lip) + .00004*grit + .00012*med - .00042*crack - .00006*vein + .00030*lip*ridge(np.stack([x*420, y*30, z*30], -1), 96, .5)*-1; return (c*(.94+.12*(fine*.5+.5))[...,None]).astype('f4'), r.astype('f4'), h.astype('f4')
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor; from scipy.ndimage import distance_transform_edt; from PIL import Image
    what = sys.argv[1]; t0 = time.time(); Z = np.load(f'../../work/bake_{what}.npz'); P, M, N, A = Z['pos'], Z['mask'], Z['nrm'].astype('f4')/65535*2-1, Z['ao'].astype('f4'); q_ = int(sys.argv[2]) if len(sys.argv) > 2 else 1; P, M, N, A = P[::q_,::q_], M[::q_,::q_], N[::q_,::q_], A[::q_,::q_]; n = len(P); idx = np.flatnonzero(M); parts = np.array_split(idx, 48); c = np.zeros((n*n,3),'f4'); r = np.zeros(n*n,'f4'); h = np.zeros(n*n,'f4'); PF, AF = P.reshape(-1,3), A.ravel()
    with ProcessPoolExecutor(8) as ex:
        for i, (a, b, d) in zip(parts, ex.map({'body':body,'face':face}[what], [(PF[i], AF[i]) for i in parts])): c[i], r[i], h[i] = a, b, d
    print('painted', round(time.time()-t0,1), flush=True); h = h.reshape(n,n)
    def slope(ax):  # height change per metre along the picture, only between touching texels
        dh, dp = np.diff(h, axis=ax), np.linalg.norm(np.diff(P, axis=ax), axis=-1); ok = np.take(M, range(1,n), ax) & np.take(M, range(n-1), ax) & (dp < .01); g = np.where(ok, dh/np.maximum(dp, 1e-5), 0); z = np.zeros((n,n),'f4'); a, b = [slice(None)]*2, [slice(None)]*2; a[ax], b[ax] = slice(0,n-1), slice(1,n); z[tuple(a)] += g*.5; z[tuple(b)] += g*.5; return np.clip(z, -1.6, 1.6)
    N[...,2] = np.maximum(N[...,2], .15); nx, ny = N[...,0]/N[...,2]-slope(1), N[...,1]/N[...,2]-slope(0); l = 1/np.sqrt(nx*nx+ny*ny+1); nn = np.stack([nx*l, ny*l, l], -1); nn[~M] = (0,0,1)
    _, ij = distance_transform_edt(~M, return_indices=True); far = lambda a: a[ij[0], ij[1]]; srgb = lambda x: np.where(x < .0031308, x*12.92, 1.055*np.power(np.maximum(x,1e-8), 1/2.4)-.055); sv = lambda a, f, q: Image.fromarray((np.clip(a[::-1],0,1)*255+.5).astype('u1')).save(f'../../public/monster/{what}_{f}.webp', quality=q, method=3)
    os.makedirs('../../public/monster', exist_ok=True); dither = np.random.default_rng(1).random((n,n,1))/255-.5/255; sv(far(srgb(c.reshape(n,n,3)))+dither, 'color', 93); sv(far(nn)*.5+.5, 'normal', 95); sv(far(np.stack([A, r.reshape(n,n), np.zeros((n,n),'f4')], -1)), 'orm', 90); print('saved', round(time.time()-t0,1))
