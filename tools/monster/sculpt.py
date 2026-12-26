"""Sculpts the creature. python sculpt.py [voxel size of the body in metres]"""
import sys, time, numpy as np
from creature import *; from sdf import *
C, L = Cone, np.linalg.norm
def limbs(s):
    m = V(s,1,1); a = [p*m for p in ARM]; l = [p*m for p in LEG]; P = []; add = lambda *x, **k: P.append(C(*x, **k)); mix = lambda p, q, t: p+(q-p)*t
    X, Z = V(s,0,0), V(0,0,1)
    # shoulder: a hard angular point, like a coat hanger under skin
    add(V(.02*s,2.37,-.02), a[1]+V(.012*s,.028,0), .058, .030, k=.05); add(V(.035*s,2.50,-.012), V(.17*s,2.335,-.045), .034, .022, k=.05); add(V(.018*s,2.335,.068), a[1]+V(0,.022,.018), .010, .012, k=.018)
    P.append(Ell(a[1]+V(.004*s,0,0), (.044,.050,.044), .03)); add(V(.10*s,2.27,.055), a[1]+V(.01*s,-.05,.02), .040, .020, k=.03); add(V(.06*s,2.24,-.115), a[1]+V(0,-.02,-.02), .030, .024, k=.035)
    add(V(.085*s,2.32,-.115), V(.115*s,2.10,-.125), .016, .010, k=.03); add(V(.085*s,2.32,-.115), a[1]+V(0,.02,-.02), .012, .012, k=.02)
    # upper arm: bone with two thin cords of muscle
    add(a[1], a[2], .030, .020, k=.02); add(mix(a[1],a[2],.10)+Z*.020, mix(a[1],a[2],.58)+Z*.016, .014, .021, k=.018); add(mix(a[1],a[2],.58)+Z*.016, mix(a[1],a[2],.96)+Z*.016, .019, .008, k=.016); add(mix(a[1],a[2],.08)-Z*.022, mix(a[1],a[2],.62)-Z*.017, .017, .017, k=.018); add(mix(a[1],a[2],.62)-Z*.017, a[2]-Z*.022, .016, .009, k=.014)
    # elbow, then forearm of two visible bones, the hidden elbow, and the last long bone
    P.append(Ell(a[2]-Z*.006, (.029,.034,.032), .018)); P.append(Ell(a[2]-Z*.028+V(0,.004,0), (.013,.020,.014), .012))
    add(a[2]+Z*.010+X*.012, mix(a[2],a[3],.35)+Z*.012+X*.020, .017, .0165, k=.014); add(mix(a[2],a[3],.35)+Z*.012+X*.020, a[3]+Z*.006, .0155, .011, k=.012); add(a[2]-Z*.010-X*.006, mix(a[2],a[3],.45)-Z*.012-X*.018, .014, .0105, k=.010); add(mix(a[2],a[3],.45)-Z*.012-X*.018, a[3]-Z*.008, .0105, .011, k=.010); add(mix(a[2],a[3],.55)+Z*.010+X*.012, a[3]-Z*.004-X*.010, .006, .007, k=.008)
    P.append(Ell(a[3], (.021,.027,.023), .016)); add(a[3]+Z*.006+X*.004, mix(a[3],a[4],.45)+Z*.006+X*.013, .0135, .0120, k=.009); add(mix(a[3],a[4],.45)+Z*.006+X*.013, a[4]+Z*.004, .0120, .0110, k=.008); add(a[3]-Z*.006, mix(a[3],a[4],.45)-Z*.008-X*.013, .0110, .0085, k=.008); add(mix(a[3],a[4],.45)-Z*.008-X*.013, a[4]-Z*.006, .0085, .0095, k=.008); pass
    P.append(Ell(a[4], (.021,.022,.017), .012))
    for i, f in enumerate(FING):
        f = [q*m for q in f]; r = (.0112,.0092,.0072,.0030) if i < 3 else (.0105,.0085,.0062,.0030); add(a[4], f[0], .0125, r[0], k=.012)
        for k in range(3): add(f[k], f[k+1], r[k]*.88, r[k+1]*.86, k=.004); P.append(Ell(f[k], (r[k]*1.22,)*3, .006))
    # legs
    add(l[0], l[1], .044, .024, k=.05); P.append(Ell(l[0]+V(.018*s,.02,.004), (.042,.055,.042), .04)); add(mix(l[0],l[1],.05)+Z*.034+X*.012, mix(l[0],l[1],.5)+Z*.028+X*.010, .026, .024, k=.018); add(mix(l[0],l[1],.5)+Z*.028+X*.010, l[1]+Z*.022, .023, .010, k=.014); add(mix(l[0],l[1],.1)+Z*.018-X*.030, mix(l[0],l[1],.7)+Z*.012-X*.016, .022, .012, k=.014); add(mix(l[0],l[1],.12)-Z*.004+X*.036, l[1]+X*.024, .016, .009, k=.012); add(mix(l[0],l[1],.1)-Z*.034, mix(l[0],l[1],.97)-Z*.028, .026, .009, k=.016)
    P.append(Ell(l[1]+Z*.010, (.036,.044,.038), .02)); P.append(Ell(l[1]+Z*.036+V(0,.004,0), (.022,.027,.015), .012))
    add(l[1], l[2], .029, .018, k=.02); add(l[1]+Z*.018-V(0,.03,0), mix(l[1],l[2],.9)+Z*.014, .015, .009, k=.010); add(mix(l[1],l[2],.08)-Z*.022, mix(l[1],l[2],.42)-Z*.026, .020, .024, k=.02); add(mix(l[1],l[2],.42)-Z*.026, l[2]-Z*.020, .021, .0085, k=.014)
    P.append(Ell(l[2], (.022,.024,.024), .014)); add(l[2], l[3], .020, .021, k=.016); P.append(Ell(l[2]-Z*.022-V(0,.008,0), (.016,.018,.016), .012)); P.append(Ell(l[3], (.034,.018,.026), .014))
    for f in TOES:
        f = [q*m for q in f]; add(l[3], f[0], .016, .012, k=.012); add(f[0], f[1], .011, .0095, k=.006); add(f[1], f[2], .009, .0030, k=.005); P.append(Ell(f[1], (.0115,)*3, .005))
    return P
def body():
    MY = 2.909
    P = [Ell(V(0,2.12,-.035), (.148,.185,.110), .05), Ell(V(0,2.255,-.030), (.212,.095,.100), .05), Ell(V(0,2.31,-.02), (.12,.075,.085), .05)]
    # hollow under the ribs, then a waist like a rope
    P += [C(V(0,1.96,-.055), V(0,1.76,-.045), .078, .052, k=.045, flat=(1,0,0), f=1.12), C(V(0,1.78,-.045), V(0,1.62,-.035), .050, .058, k=.04, flat=(1,0,0), f=1.15)]
    P += [C(V(.150*q,2.23,-.035), V(.060*q,1.93,-.055), .058, .040, k=.06) for q in (1,-1)]
    P += [Ell(V(0,1.955,.070), (.080,.055,.040), .05, '-'), Ell(V(0,2.16,.105), (.018,.12,.022), .035, '-')]
    for s in (1,-1):
        m = V(s,1,1)
        for i in range(9):  # ribs, back to front, falling as they come round
            y, w, d = 2.315-.043*i, (.120,.160,.182,.188,.180,.166,.148,.126,.100)[i], (.085,.098,.106,.111,.112,.109,.103,.094,.080)[i]; end = 2.72-.13*max(0, i-5); pts = []
            for t in np.linspace(.18, end, 9): pts.append(V(s*np.sin(t)*w, y - .075*(t/np.pi)**1.2 - .012*np.sin(t*2) + (.05*max(0,(t-2.1))**1.5 if i > 3 else 0), -.035 - np.cos(t)*d))
            for p, q in zip(pts, pts[1:]): P.append(C(p, q, (.0080+.0016*np.sin(i*2.1+s)), .0080, k=.016))
        P += [C(V(.014,2.36,-.10)*m, V(.030,1.66,-.10)*m, .016, .014, k=.02), C(V(.045,1.98,-.075)*m, V(.040,1.62,-.075)*m, .022, .024, k=.03), C(V(.022,2.02,.030)*m, V(.020,1.64,.018)*m, .015, .013, k=.02), C(V(.062,1.95,-.02)*m, V(.075,1.63,-.02)*m, .012, .012, k=.02)]
        # hip bones flare out like the brim of a hat
        P += [C(V(.030,1.615,-.085)*m, V(.128,1.632,-.030)*m, .022, .017, k=.025), C(V(.128,1.632,-.030)*m, V(.122,1.52,.030)*m, .016, .020, k=.035), C(V(.122,1.52,.030)*m, V(.050,1.43,.030)*m, .024, .026, k=.05), C(V(.030,1.610,-.088)*m, V(.012,1.47,-.080)*m, .012, .008, k=.018), C(V(.105,1.585,-.055)*m, V(.112,1.40,-.062)*m, .017, .013, k=.022), C(V(.050,1.56,-.080)*m, V(.092,1.40,-.066)*m, .012, .012, k=.018), Ell(V(.070,1.485,-.104)*m, (.026,.050,.030), .030, '-')]
        P += limbs(s)
        # neck cords
        P += [C(V(.052,2.90,.018)*m, V(.016,2.35,.066)*m, .014, .012, k=.016), C(V(.030,2.87,-.012)*m, V(.050,2.38,-.050)*m, .022, .030, k=.045), C(V(.018,2.84,.052)*m, V(.022,2.42,.060)*m, .009, .010, k=.012)]
    P += [Ell(V(0,1.55,-.035), (.120,.085,.058), .05), C(V(0,1.50,-.02), V(0,1.425,-.015), .040, .026, k=.045), C(V(0,1.60,.020), V(0,1.44,.010), .012, .010, k=.02), Ell(V(.052,1.53,.052), (.030,.050,.022), .03, '-'), Ell(V(-.052,1.53,.052), (.030,.050,.022), .03, '-'), Ell(V(0,1.60,.045), (.050,.045,.022), .045, '-')]
    P += [C(V(0,2.36,-.012), V(0,2.60,.024), .060, .049, k=.05), C(V(0,2.60,.024), V(0,2.88,.032), .049, .053, k=.04), Ell(V(0,2.70,.072), (.014,.026,.013), .016)]
    for i in range(27):  # spine
        y = 1.60 + i*.0465; z = np.interp(y, [1.5,1.64,1.79,1.94,2.08,2.21,2.38,2.59,2.87], [-.02,-.035,-.05,-.06,-.055,-.04,-.005,.026,.04]) - np.interp(y, [1.6,1.8,1.95,2.2,2.38,2.5,2.84], [.078,.058,.082,.108,.075,.056,.056]); P.append(Ell(V(0,y,z), (.0105,.014,.0165), .012))
    # head: skull, muzzle behind the face, jaw bars, and the hole
    P += [Ell(V(0,3.03,.022), (.090,.112,.098), .03), Ell(V(0,2.955,.045), (.068,.105,.062), .03)]
    for s in (1,-1): P += [C(V(.058*s,2.945,.045), V(.034*s,2.885,.084), .016, .012, k=.014), C(V(.034*s,2.885,.084), V(0,2.866,.096), .012, .011, k=.012), C(EYE[0 if s > 0 else 1]-V(0,0,.075), EYE[0 if s > 0 else 1]+V(0,0,.05), .019, .021, k=.006, op='-')]
    P += [Ell(V(0,MY,.095), (.040,.026,.060), .008, '-'), C(V(0,MY-.004,.080), V(0,2.80,.036), .026, .017, k=.010, op='-')]
    return P
SEG = [(h, t, n) for n, p, h, t in BONES if n[:-1] in ('uarm','fore','meta','thigh','shin','foot') or n.startswith('fing')]
SA, SB = np.array([s[0] for s in SEG]), np.array([s[1] for s in SEG])
OFF = np.zeros(len(SEG)); _n = [s[2] for s in SEG]
for q in 'LR':
    for c in (('uarm','fore','meta'),('thigh','shin','foot')):
        z_ = 0
        for b_ in c: i_ = _n.index(b_+q); OFF[i_] = z_; z_ += L(SEG[i_][1]-SEG[i_][0])
JOINTS = np.array([p*V(s,1,1) for s in (1,-1) for p in (ARM[1],ARM[2],ARM[3],ARM[4],LEG[1],LEG[2])])
def skin(p, d):
    """Medium detail pressed into the volume: fibres along the limbs, slack folds at joints, sagging skin over the ribs."""
    near = np.abs(d) < .03; q = p[near]; out = d.copy()
    ab = SB-SA; best = np.full(len(q), 9.); u = np.zeros((len(q),3), np.float32); L_ = np.zeros(len(q), np.float32)
    for i in range(len(SEG)):
        l2 = ab[i]@ab[i]; t = np.clip((q-SA[i])@ab[i]/l2, -.05, 1.05); r = q-SA[i]-t[:,None]*ab[i]; e = L(r, axis=1); w = e < best; best[w] = e[w]; ln = np.sqrt(l2); u[w] = r[w]; L_[w] = t[w]*ln + OFF[i]
    k = np.exp(-(best/.10)**2)                                            # on a limb
    fib = noise(np.stack([u[:,0]*85, u[:,1]*85 + L_*6, u[:,2]*85], -1), 1)*.6 + noise(np.stack([u[:,0]*170, L_*14, u[:,2]*170], -1), 2)*.4
    j = np.min(L(q[:,None]-JOINTS[None], axis=2), axis=1); jn = np.exp(-(j/.055)**2); ring = np.sin(L_*420 + 3*noise(q*40, 3))*(.5+.5*noise(q*25, 4))
    big = fbm(q*V(16,9,16), 3, 5); sag = np.sin((q[:,1]*150 + 5*noise(q*V(9,5,9), 6) + np.abs(q[:,0])*30)); tors = np.clip((q[:,1]-1.55)/.1,0,1)*np.clip((2.45-q[:,1])/.1,0,1)*(1-k)
    neck = np.clip((q[:,1]-2.36)/.08,0,1)*np.clip((2.93-q[:,1])/.06,0,1); a = np.arctan2(q[:,0], q[:,2]-.02); cord = noise(np.stack([np.cos(a)*5.2, q[:,1]*7, np.sin(a)*5.2], -1), 7)
    out[near] -= np.clip(best/.03, .25, 1)*((.0046*fib + .0016*noise(q*V(60,26,60),12))*k*(1-.6*jn) + .0016*ring*jn*k) + .0045*big*(1-.7*k) + .0022*sag*tors*(.6+.4*noise(q*12, 8)) + .0062*cord*neck
    return out
MY = 2.909  # height of the mouth
def face(which):
    F = [Ell(V(0,3.045,.046), (.079,.080,.078), .04), Ell(V(0,2.990,.043), (.0755,.090,.083), .05)]
    F += [C(V(.026*s,2.955,.074), V(.004*s,2.862,.108), .043, .0085, k=.05) for s in (1,-1)] + [C(V(0,2.955,.088), V(.001,2.850,.113), .038, .0060, k=.045)]
    for s in (1,-1): F += [C(V(.050*s,3.000,.104), V(.066*s,3.012,.076), .011, .010, k=.035), Ell(V(.062*s,2.945,.120), (.018,.046,.022), .040, '-')]
    F += [C(V(0,3.056,.117), V(.0010,3.000,.1335), .0062, .0072, k=.014), C(V(.0010,3.000,.1335), V(.0020,2.958,.1470), .0072, .0084, k=.012), Ell(V(.0112,2.9565,.133), (.0058,.0058,.0095), .008), Ell(V(-.0088,2.9575,.133), (.0058,.0058,.0095), .008), Ell(V(.0066,2.9500,.139), (.0028,.0038,.006), .003, '-'), Ell(V(-.0042,2.9505,.139), (.0028,.0038,.006), .003, '-')]
    F += [C(V(.0008,2.944,.134), V(.0004,2.926,.137), .0030, .0042, k=.006, op='-')]
    up = [V(-.034,MY-.004,.098), V(-.018,MY+.0075,.1175), V(-.005,MY+.0095,.1245), V(.005,MY+.0085,.1245), V(.018,MY+.0070,.1175), V(.033,MY-.001,.098)]; lo = [V(-.033,MY-.005,.098), V(-.016,MY-.0125,.1170), V(.001,MY-.0145,.1220), V(.017,MY-.0115,.1170), V(.032,MY-.003,.098)]
    for q, r in ((up,.0052),(lo,.0062)):
        for a, b in zip(q, q[1:]): F.append(C(a, b, r, r, k=.007))
    F += [Ell(V(0,MY-.024,.128), (.016,.005,.008), .010, '-'), Ell(V(0,MY-.0008,.120), (.027,.0068,.055), .004, '-'), Ell(V(.010,MY-.0015,.120), (.012,.0078,.055), .005, '-')]
    F += [Ell(EYE[0]+V(0,0,.028), (.0205,.0180,.022), .016, '-'), Ell(EYE[1]+V(-.001,-.002,.028), (.0250,.0225,.025), .018, '-'), C(EYE[0]-V(0,0,.09), EYE[0]+V(0,0,.05), .0138, .0146, k=.003, op='-'), C(EYE[1]-V(0,0,.09), EYE[1]+V(0,0,.05), .0168, .0180, k=.005, op='-')]
    F += [Ell(V(0,2.985,.014), (.067,.125,.080), .004, '-')]   # hollow behind: a shell, not a head
    return F
def face_cut(which):
    def fn(p, d):
        x, y, z = p[...,0], p[...,1], p[...,2]; line = MY-.001 + np.maximum(0, np.abs(x)-.028)*1.25 + .0012*np.sin(x*260)
        d = d - .0016*fbm(p*V(30,18,30), 3, 20) - .0007*noise(p*V(170,60,170), 24)
        d = smax(d, (.052 + .012*noise(p*22, 21)) - z, .004); top = 3.098 - 2.2*x*x*10*.35 + .010*noise(p*40, 22); d = smax(d, y - top, .004)
        return np.maximum(d, (line+.0006) - y) if which == 'mask' else np.maximum(d, y - (line-.0006))
    return fn
_MF, _JF = face_cut('mask'), face_cut('jaw')
def mf(p, d): return _MF(p, d)
def jf(p, d): return _JF(p, d)
def whole(v, f):  # keep the one big piece, drop crumbs
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, c = connected_components(coo_matrix((np.ones(len(f)*2), (np.r_[f[:,0],f[:,1]], np.r_[f[:,1],f[:,2]])), shape=(len(v),)*2), directed=False); keep = c == np.bincount(c).argmax(); m = np.cumsum(keep)-1; return v[keep], m[f[keep[f[:,0]]]]
if __name__ == '__main__':
    import multiprocessing as mp; h = float(sys.argv[1]) if len(sys.argv) > 1 else .007; t = time.time(); only = sys.argv[2].split(',') if len(sys.argv) > 2 else ['body','mask','jaw']; out = dict(np.load('../../work/high.npz')) if len(sys.argv) > 2 else {}
    with mp.Pool(8) as pool:
        for n, P, lo, hi, hh, fn in (('body', body(), (-1.02,-.03,-.24), (1.02,3.17,.34), h, skin), ('mask', face('mask'), (-.10,2.84,.03), (.10,3.13,.19), h/3.2, mf), ('jaw', face('jaw'), (-.10,2.83,.03), (.10,3.0,.19), h/3.2, jf)):
            if n not in only: continue
            out[n+'_v'], out[n+'_f'] = whole(*mesh(P, lo, hi, hh, pool, fn)); print(n, len(out[n+'_v']), 'points', round(time.time()-t, 1), 's', flush=True)
    np.savez('../../work/high.npz', **out)
