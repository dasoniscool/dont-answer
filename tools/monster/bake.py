"""Turns the sculpt into a game mesh and photographs the sculpt's detail into textures.  blender -b -P bake.py -- [body|face] size"""
import bpy, bmesh, numpy as np, sys, time
A = sys.argv[sys.argv.index('--')+1:]; what, size = A[0], int(A[1]); ROOT = 'D:/Claude/projects/dont-answer/work/'; t0 = time.time(); say = lambda *a: print('>>', what, *a, round(time.time()-t0,1), 's', flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; Z = np.load(ROOT+'high.npz')
S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type == 'OPTIX'
S.cycles.device = 'GPU'
def obj(n, v, f):
    a, b, c = v[f[:,0]], v[f[:,1]], v[f[:,2]]
    if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0: f = f[:, ::-1]
    me = bpy.data.meshes.new(n); co = np.stack([v[:,0], -v[:,2], v[:,1]], 1).astype('f'); me.vertices.add(len(v)); me.vertices.foreach_set('co', co.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', np.ascontiguousarray(f).astype('i').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0,f.size,3,dtype='i')); me.update(calc_edges=True); me.validate(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons),bool)); o = bpy.data.objects.new(n, me); S.collection.objects.link(o); return o
def only(*o):
    bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
def low_of(h, tris, n):
    m = h.modifiers.new('d','DECIMATE'); m.ratio = tris/len(h.data.polygons); me = bpy.data.meshes.new_from_object(h.evaluated_get(bpy.context.evaluated_depsgraph_get())); h.modifiers.remove(m); o = bpy.data.objects.new(n, me); S.collection.objects.link(o); return o
if what == 'body': highs = [obj('body', Z['body_v'], Z['body_f'])]; lows = [low_of(highs[0], 46000, 'low')]
else: highs = [obj('mask', Z['mask_v'], Z['mask_f']), obj('jaw', Z['jaw_v'], Z['jaw_f'])]; lows = [low_of(highs[0], 8500, 'lm'), low_of(highs[1], 3500, 'lj')]
for i, o in enumerate(lows): a = o.data.attributes.new('part','INT','POINT'); a.data.foreach_set('value', np.full(len(o.data.vertices), i, 'i'))
only(*lows[::-1]);
if len(lows) > 1: bpy.ops.object.join()
low = bpy.context.view_layer.objects.active; say('low', len(low.data.polygons), 'triangles')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.25 if what == 'body' else 1.25, island_margin=.0015 if what == 'body' else .006, area_weight=.3, correct_aspect=True); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0012 if what == 'body' else .0035, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); say('unwrapped')
def mat(o, build):
    m = bpy.data.materials.new('m'); m.use_nodes = True; build(m.node_tree); o.data.materials.clear(); o.data.materials.append(m); return m
def emitpos(t):
    n = t.nodes; n.clear(); g = n.new('ShaderNodeNewGeometry'); e = n.new('ShaderNodeEmission'); o = n.new('ShaderNodeOutputMaterial'); v = n.new('ShaderNodeVectorMath'); v.operation = 'ADD'; v.inputs[1].default_value = (4,4,4); t.links.new(g.outputs['Position'], v.inputs[0]); t.links.new(v.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0])
for h in highs: mat(h, emitpos)
lm = mat(low, lambda t: None); node = lm.node_tree.nodes.new('ShaderNodeTexImage'); lm.node_tree.nodes.active = node
def bake(kind, name, samples, alone=False, **k):
    im = bpy.data.images.new(name, size, size, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.generated_color = (0,0,0,0); node.image = im; S.cycles.samples = samples; only(*(() if alone else highs), low); bpy.ops.object.bake(type=kind, use_selected_to_active=not alone, cage_extrusion=.006 if what == 'body' else .003, max_ray_distance=.014 if what == 'body' else .007, margin=0, use_clear=True, **k); a = np.empty(size*size*4, 'f'); im.pixels.foreach_get(a); bpy.data.images.remove(im); say('baked', name); return a.reshape(size, size, 4)
S.render.bake.normal_space = 'TANGENT'; pos = bake('EMIT','pos',1); mask = pos[...,3] > .5; P = pos[...,:3]-4
# the game mesh's own surface: fills whatever a ray missed, so paint runs unbroken over the cuts between patches
emitpos(lm.node_tree); node = lm.node_tree.nodes.new('ShaderNodeTexImage'); lm.node_tree.nodes.active = node; own = bake('EMIT','own',1,True); has = own[...,0] > .5; O = own[...,:3]-4; bad = has & (~mask | (np.linalg.norm(P-O, axis=-1) > (.004 if what == 'body' else .0022))); P[bad] = O[bad]; mask = has; P[~mask] = 0; say('patched', int(bad.sum()), 'of', int(has.sum())); P = np.stack([P[...,0], P[...,2], -P[...,1]], -1)
nrm = bake('NORMAL','nrm',1)[...,:3]; nrm[bad] = (.5,.5,1)
S.world = bpy.data.worlds.new('w'); S.world.light_settings.distance = .16; ao = bake('AO','ao',48); lost = ~mask; ao = ao[...,0]; ao[lost] = .5
np.savez(ROOT+f'bake_{what}.npz', pos=P.astype('f4'), mask=mask, nrm=(np.clip(nrm,0,1)*65535).astype('u2'), ao=ao.astype('f2'))
me = low.data; me.calc_tangents(); n = len(me.loops); g = lambda d, at, k, ty='f': (lambda a: (d.foreach_get(at, a), a.reshape(-1,k) if k > 1 else a)[1])(np.empty(len(d)*k, ty))
vi = g(me.loops,'vertex_index',1,'i'); co = g(me.vertices,'co',3); part = np.empty(len(me.vertices),'i'); me.attributes['part'].data.foreach_get('value', part); swap = lambda a: np.stack([a[:,0], a[:,2], -a[:,1]], 1)
np.savez(ROOT+f'low_{what}.npz', v=swap(co), part=part, vi=vi, n=swap(g(me.loops,'normal',3)), t=swap(g(me.loops,'tangent',3)), s=g(me.loops,'bitangent_sign',1), uv=g(me.uv_layers.active.data,'uv',2)); say('saved')
