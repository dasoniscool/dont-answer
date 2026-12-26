"""The creature's anatomy: every joint and bone. Axes as in the game: +X its left, +Y up, +Z the way it faces. Metres.
Reference: The Locust. Upright, black, long neck, pale long face, tube hair. The forearm hides a second elbow that opens on all fours."""
import json, numpy as np
V = lambda *a: np.array(a, float)
J = {'hips': V(0,1.50,-.02), 'spine1': V(0,1.64,-.035), 'spine2': V(0,1.79,-.05), 'spine3': V(0,1.94,-.06), 'spine4': V(0,2.08,-.055), 'chest': V(0,2.21,-.04),
 'neck1': V(0,2.38,-.005), 'neck2': V(0,2.45,.008), 'neck3': V(0,2.52,.018), 'neck4': V(0,2.59,.026), 'neck5': V(0,2.66,.032), 'neck6': V(0,2.73,.037), 'neck7': V(0,2.80,.040), 'head': V(0,2.87,.040)}
FC = V(0,2.965,.105)  # centre of the face
BONES = []
def bone(n, p, h, t): BONES.append((n, p, np.array(h, float), np.array(t, float)))
bone('root', None, V(0,0,0), V(0,.3,0)); bone('hips', 'root', J['hips'], J['spine1'])
chain = ['spine1','spine2','spine3','spine4','chest','neck1','neck2','neck3','neck4','neck5','neck6','neck7','head']; prev = 'hips'
for a, b in zip(chain, chain[1:] + [None]): bone(a, prev, J[a], J[b] if b else V(0,3.14,.05)); prev = a
JAW = V(0,2.925,.055); JAW2 = V(0,2.880,.115)
bone('mask','head',FC-V(0,0,.03),FC+V(0,0,.09)); bone('jaw','head',JAW,JAW2); bone('jaw2','jaw',JAW2,JAW2+V(0,-.05,.02))
bone('throat','neck5',V(0,2.70,.085),V(0,2.66,.12)); bone('belly','spine2',V(0,1.80,.03),V(0,1.72,.06)); bone('ribs','chest',V(0,2.14,.0),V(0,2.02,.0))
EYE = [V(.040,3.018,.118), V(-.041,3.014,.118)]
bone('eyeL','mask',EYE[0],EYE[0]+V(0,0,.04)); bone('eyeR','mask',EYE[1],EYE[1]+V(0,0,.04))
ARM = [V(.05,2.33,.0), V(.245,2.285,-.03), V(.575,1.647,-.07), V(.755,1.036,-.005), V(.85,.553,.065)]      # collar, shoulder, elbow, hidden elbow, wrist
LEG = [V(.105,1.47,-.02), V(.150,.80,.055), V(.165,.170,-.085), V(.175,.038,.075)]                       # hip, knee, heel, ball of foot
W = ARM[4]; D = (ARM[4]-ARM[3])/np.linalg.norm(ARM[4]-ARM[3]); S_ = np.cross(D, V(0,0,1)); S_ /= np.linalg.norm(S_); F_ = np.cross(S_, D)  # hand frame: D along, S_ across, F_ palm-ward/forward
if F_[2] < 0: F_ = -F_; S_ = -S_
at = lambda s, d, f: W + (S_*s + D*d + F_*f)*.84
FING = [[at(-.026,.085,.004), at(-.040,.215,.022), at(-.046,.325,.010), at(-.048,.420,-.022)],   # long, thin, pointed like needles; bend towards -F_
        [at( .000,.092,.006), at( .000,.235,.026), at( .000,.355,.012), at( .000,.460,-.024)],
        [at( .025,.084,.002), at( .040,.205,.020), at( .047,.310,.008), at( .049,.400,-.022)],
        [at(-.022,.030,.012), at(-.070,.105,.040), at(-.095,.185,.040), at(-.105,.255,.020)]]
B = LEG[3]; TOES = [[B+V(-.022,.004,.012), B+V(-.034,.004,.080), B+V(-.040,-.028,.150)], [B+V(.003,.006,.016), B+V(.006,.006,.095), B+V(.008,-.028,.175)], [B+V(.026,.002,.010), B+V(.043,.002,.070), B+V(.052,-.028,.132)]]
def side(s):
    m = V(s,1,1); S = 'L' if s > 0 else 'R'; a = [p*m for p in ARM]; l = [p*m for p in LEG]; mid = lambda p, q, t: p+(q-p)*t
    bone('clav'+S,'chest',a[0],a[1]); bone('uarmT'+S,'clav'+S,a[1],mid(a[1],a[2],.5)); bone('uarm'+S,'clav'+S,a[1],a[2]); bone('elbH'+S,'uarm'+S,a[2],a[2]-V(0,0,.05))
    bone('fore'+S,'uarm'+S,a[2],a[3]); bone('midH'+S,'fore'+S,a[3],a[3]+V(0,0,.05)); bone('meta'+S,'fore'+S,a[3],a[4]); bone('metaT'+S,'meta'+S,mid(a[3],a[4],.5),a[4]); bone('hand'+S,'meta'+S,a[4],FING[1][0]*m)
    for i, f in enumerate(FING):
        p = 'hand'+S
        for k in range(3): n = f'fing{i}{k}{S}'; bone(n, p, f[k]*m, f[k+1]*m); p = n
    bone('thighT'+S,'hips',l[0],mid(l[0],l[1],.5)); bone('thigh'+S,'hips',l[0],l[1]); bone('kneeH'+S,'thigh'+S,l[1],l[1]+V(0,0,.05)); bone('shin'+S,'thigh'+S,l[1],l[2]); bone('hockH'+S,'shin'+S,l[2],l[2]-V(0,0,.05)); bone('foot'+S,'shin'+S,l[2],l[3])
    for i, f in enumerate(TOES):
        p = 'foot'+S
        for k in range(2): n = f'toe{i}{k}{S}'; bone(n, p, f[k]*m, f[k+1]*m); p = n
side(1); side(-1)
# hair: heavy black tubes. Each hangs from the scalp beside the face or down the back, four links; a few curl back up into loops.
rng = np.random.default_rng(4); HAIR = []; HC = V(0,3.02,.035)
for i, (az, up, L, r, curl) in enumerate([(56,.62,.40,.0118,.0),(74,.50,.50,.0130,.9),(98,.58,.46,.0112,.0),(122,.45,.56,.0125,.8),(148,.55,.48,.0118,.0),(174,.48,.60,.0132,.5),(-162,.55,.50,.0112,.0),(-136,.45,.58,.0125,1.),(-110,.55,.44,.0118,.0),(-88,.48,.54,.0130,.8),(-70,.58,.48,.0112,.0),(-54,.64,.36,.0118,.6)]):
    a = np.radians(az); d = V(np.sin(a),0,np.cos(a)); rr = np.sqrt(1-up*up); p0 = HC + V(d[0]*rr*.100, up*.115, d[2]*rr*.107); pts = [p0]; v = V(d[0]*1.05,.10,d[2]*.8); side = np.cross(d, V(0,1,0))*(1 if i % 2 else -1)
    for k in range(4):
        out = (.62,.10,-.16,-.05)[k]; v = V(0,-1,0)*(.62,1,1,1)[k] + d*out + rng.normal(0,.07,3)
        if curl and k == 2: v = v + side*.75*curl + d*.35*curl
        if curl and k == 3: v = V(0,1,0)*.95*curl - V(0,1,0)*(1-curl) - side*.35*curl - d*.55*curl
        v /= np.linalg.norm(v); pts.append(pts[-1] + v*L*(.20,.30,.27,.23)[k])
    HAIR.append((pts, r)); p = 'head'
    for k in range(4): n = f'hair{i:02d}{k}'; bone(n, p, pts[k], pts[k+1]); p = n
IDX = {b[0]: i for i, b in enumerate(BONES)}
if __name__ == '__main__':
    f = lambda p: [round(float(x), 5) for x in p]
    json.dump([dict(name=n, parent=p, head=f(h), tail=f(t)) for n, p, h, t in BONES], open('../../src/monster/skeleton.json', 'w'), separators=(',', ':'))
    print(len(BONES), 'bones')
    for n, a in (('arm', ARM), ('leg', LEG)): print(n, [round(float(np.linalg.norm(q-p)), 3) for p, q in zip(a, a[1:])])
    print('lowest fingertip', min(f[3][1] for f in FING), 'lowest hair', min(p[1] for h, _ in HAIR for p in h))
