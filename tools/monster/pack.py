"""Joins mesh, skeleton and weights into one .glb. Every bone rests unrotated, so the game can pose it by plain world turns."""
import json, struct, numpy as np; from creature import *; from weights import weigh, smooth, four
def weld(Z):
    co, vi = Z['v'], Z['vi']; key = np.concatenate([vi[:,None], np.round(Z['uv']*1e5), np.round(Z['n']*300), np.round(Z['t']*100), Z['s'][:,None]], 1).astype('i8'); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); uv = Z['uv'][first].copy(); uv[:,1] = 1-uv[:,1]; return vi[first], dict(POSITION=co[vi[first]], NORMAL=Z['n'][first], TANGENT=np.concatenate([Z['t'][first], Z['s'][first][:,None]], 1), TEXCOORD_0=uv), inv.reshape(-1).astype('u4')
P = []; Z = np.load('../../work/low_body.npz'); src, a, idx = weld(Z); W = smooth(weigh(Z['v']), Z['vi'].reshape(-1,3), 3); j, w = four(W[src]); P.append(('body', a | dict(JOINTS_0=j, WEIGHTS_0=w), idx))
Z = np.load('../../work/low_face.npz'); src, a, idx = weld(Z); j = np.zeros((len(src),4),'u2'); j[:,0] = np.where(Z['part'][src] == 0, IDX['mask'], IDX['jaw']); w = np.zeros((len(src),4),'f4'); w[:,0] = 1; P.append(('face', a | dict(JOINTS_0=j, WEIGHTS_0=w), idx))
Z = np.load('../../work/parts.npz')
for n in ('tubes','strands','teeth'):
    v, nn, uv, w, sw, f = [Z[f'{n}{i}'] for i in range(6)]; a, b, c = v[f[:,0]], v[f[:,1]], v[f[:,2]]; fl = np.einsum('ij,ij->i', np.cross(b-a, c-a), nn[f[:,0]]) < 0; f[fl] = f[fl][:, ::-1]; j, w = four(w.astype(float)); P.append((n, dict(POSITION=v, NORMAL=nn, TEXCOORD_0=uv, JOINTS_0=j, WEIGHTS_0=w, _SWAY=sw), f.ravel().astype('u4')))
buf, views, acc = bytearray(), [], []
def put(a, ty, target=None):
    a = np.ascontiguousarray(a); ct = {'f':5126,'H':5123,'I':5125}[a.dtype.char if a.dtype.char != 'L' else 'I']; buf.extend(b'\0'*(-len(buf) % 4)); views.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes) | (dict(target=target) if target else {})); buf.extend(a.tobytes()); d = dict(bufferView=len(views)-1, componentType=ct, count=len(a), type=ty)
    if ty == 'VEC3': d |= dict(min=a.min(0).tolist(), max=a.max(0).tolist())
    acc.append(d); return len(acc)-1
TY = {1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}; meshes, mats = [], []
for n, a, idx in P:
    at = {k: put(v.astype('u2') if k == 'JOINTS_0' else v.astype('f4'), TY[v.shape[1] if v.ndim > 1 else 1], 34962) for k, v in a.items()}; mats.append(dict(name=n)); meshes.append(dict(name=n, primitives=[dict(attributes=at, indices=put(idx.astype('u4'), 'SCALAR', 34963), material=len(mats)-1)])); print(n, len(a['POSITION']), 'points', len(idx)//3, 'triangles')
B = len(BONES); nodes = []
for i, (n, p, h, t) in enumerate(BONES): nodes.append(dict(name=n, translation=(h-(BONES[IDX[p]][2] if p else 0)).tolist(), children=[IDX[b[0]] for b in BONES if b[1] == n]))
for d in nodes: d['children'] or d.pop('children')
ibm = np.zeros((B,16),'f4'); ibm[:,[0,5,10,15]] = 1; ibm[:,12:15] = -np.array([b[2] for b in BONES]); acc.append(None); acc.pop(); im = put(ibm, 'MAT4')
for i, m in enumerate(meshes): nodes.append(dict(name=m['name'], mesh=i, skin=0))
g = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0]+list(range(B, B+len(meshes))))], nodes=nodes, meshes=meshes, materials=mats, skins=[dict(joints=list(range(B)), inverseBindMatrices=im, skeleton=0)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))]); js = json.dumps(g, separators=(',',':')).encode(); js += b' '*(-len(js) % 4); buf.extend(b'\0'*(-len(buf) % 4))
open('../../public/monster/monster.glb','wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(js)+len(buf)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf)); print(B, 'bones', round((len(js)+len(buf))/1e6, 1), 'MB')
