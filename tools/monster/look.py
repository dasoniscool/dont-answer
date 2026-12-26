"""Quick picture of the raw sculpt: blender -b -P look.py -- out.png"""
import bpy, numpy as np, sys, math
from mathutils import Vector
out = sys.argv[sys.argv.index('--')+1]; bpy.ops.wm.read_factory_settings(use_empty=True); Z = np.load('D:/Claude/projects/dont-answer/work/high.npz'); S = bpy.context.scene
def mat(n, c, r):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c,1); b.inputs['Roughness'].default_value = r; return m
MM = dict(body=mat('b',(.045,.042,.04),.42), mask=mat('m',(.72,.62,.52),.4), jaw=mat('j',(.72,.62,.52),.4))
for n in ('body','mask','jaw'):
    v, f = Z[n+'_v'], Z[n+'_f']; me = bpy.data.meshes.new(n); v = np.stack([v[:,0], -v[:,2], v[:,1]], 1); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype('f').ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype('i').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0,f.size,3,dtype='i')); me.update(calc_edges=True); me.validate(); me.polygons.foreach_set('use_smooth', np.ones(len(f),bool)); o = bpy.data.objects.new(n, me); o.data.materials.append(MM[n]); S.collection.objects.link(o)
def lamp(p, e, s, c=(1,1,1)):
    l = bpy.data.lights.new('l','AREA'); l.energy = e; l.size = s; l.color = c; o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (Vector((0,0,1.9))-Vector(p)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
lamp((2.5,-3.5,3.6), 260, .6); lamp((-3.5,1.5,2.4), 200, .5, (.7,.8,1)); lamp((-2,-4,.6), 40, 2)
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.10,.095,.09,1)
S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.use_denoising = True; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type == 'OPTIX'
S.cycles.device = 'GPU'; S.view_settings.view_transform = 'AgX'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam
VIEWS = [('front',(0,-6,1.6),(0,0,1.6),50,620,1000),('side',(6,0,1.6),(0,0,1.6),50,480,1000),('back',(-2.6,5.2,1.9),(0,0,1.6),50,620,1000),('chest',(1.0,-2.6,2.6),(0,0,2.25),50,900,1000),('face',(.16,-1.0,3.02),(0,-.1,2.97),75,800,1000),('face2',(.75,-.75,2.98),(0,-.06,2.95),75,700,1000),('hand',(1.7,-1.1,.55),(.89,-.07,.42),60,700,1000)]
want = sys.argv[sys.argv.index('--')+2:]
for n, a, b, f, w, h in VIEWS:
    if want and n not in want: continue
    cam.location = a; cam.rotation_euler = (Vector(b)-Vector(a)).to_track_quat('-Z','Y').to_euler(); cam.data.lens = f; S.render.resolution_x, S.render.resolution_y = w, h; S.render.filepath = f'{out}/{n}.png'; bpy.ops.render.render(write_still=True)
