"""Quick look, windowless: Blender -b travail/<lot>.blend --python voir.py -- <out dir> <prefix> face|jeu <view> [<view> ...]
view: name[@Piece]:cam x,y,z:look x,y,z:lens:width x height. The orc stands where orc=x,y,cap says (several: orc=...;...; x,y,cap@Piece: beside it). face: light on the wood, to judge the shapes; jeu: moon behind and mist, as in the game."""
import bpy, sys, os, numpy as np
from mathutils import Vector
ICI = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index('--')+1:]; S, pre, mode = A[:3]; os.makedirs(S, exist_ok=True); sc = bpy.context.scene; D = bpy.data; REF = ICI+'/../ref/bark_willow_02/bark_willow_02_'
def orc(x, y, cap):
    f = ICI+'/../travail/orc.npz'
    if not os.path.exists(f):
        av = set(D.objects); bpy.ops.import_scene.fbx(filepath=os.environ['ORC_DEPOT']+'/Assets/Orc/Modele/Orc.fbx'); bpy.context.scene.frame_set(1); P, F, n = [], [], 0
        for o in [o for o in D.objects if o not in av and o.type == 'MESH']:
            q = o.modifiers.new('d', 'DECIMATE'); q.ratio = min(1, 30000/max(1, len(o.data.polygons))); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); m.calc_loop_triangles(); print(o.name, len(m.loop_triangles)); P.append(np.array([o.matrix_world@v.co for v in m.vertices])); F.append(np.array([t.vertices for t in m.loop_triangles])+n); n += len(P[-1])
        for o in set(D.objects)-av: D.objects.remove(o)
        np.savez(f, P=np.concatenate(P), F=np.concatenate(F))
    d = np.load(f); P = d['P']; print('orc', P.min(0), P.max(0)); me = D.meshes.new('orc'); me.from_pydata((P-[0, 0, P[:, 2].min()]).tolist(), [], d['F'].tolist()); o = D.objects.new('orc', me); o.location = (x, y, 0); o.rotation_euler = (0, 0, np.radians(cap)); sc.collection.objects.link(o); m = D.materials.get('orc') or D.materials.new('orc'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.16, .06, .04, 1); me.materials.append(m)
for w in A:
    if w.startswith('orc='): [orc(*((np.array(list(map(float, q.split('@')[0].split(','))))+(np.array([*D.objects[q.split('@')[1]].location[:2], 0]) if '@' in q else 0)))) for q in w[4:].split(';')]
for n, c1, c2 in (('Ecorce', (.012, .010, .009), (.115, .094, .078)), ('Pierre', (.016, .018, .022), (.12, .13, .145))):
    m = D.materials.get(n)
    if not m: continue
    m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; l = t.links.new; o = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled'); a = N('ShaderNodeVertexColor'); a.layer_name = 'Col'; s = N('ShaderNodeSeparateColor'); l(a.outputs[0], s.inputs[0]); uv = N('ShaderNodeUVMap'); uv.uv_map = 'UV'; u2 = N('ShaderNodeUVMap'); u2.uv_map = 'UV2'; x2 = N('ShaderNodeSeparateXYZ'); l(u2.outputs[0], x2.inputs[0])
    def math(op, x, y): q = N('ShaderNodeMath'); q.operation = op; q.use_clamp = op == 'ADD'; [l(z, q.inputs[i]) if hasattr(z, 'links') else setattr(q.inputs[i], 'default_value', z) for i, z in enumerate((x, y))]; return q.outputs[0]
    def mel(f, x, y): q = N('ShaderNodeMix'); q.data_type = 'RGBA'; l(f, q.inputs[0]); [l(z, q.inputs[i]) if hasattr(z, 'links') else setattr(q.inputs[i], 'default_value', (*z, 1)) for i, z in ((6, x), (7, y))]; return q.outputs[2]
    if n == 'Ecorce':
        im = N('ShaderNodeTexImage'); im.image = D.images.load(REF+'diff.jpg'); im.image.colorspace_settings.name = 'Non-Color'; l(uv.outputs[0], im.inputs[0]); no = N('ShaderNodeTexImage'); no.image = D.images.load(REF+'nor_gl.jpg'); no.image.colorspace_settings.name = 'Non-Color'; l(uv.outputs[0], no.inputs[0]); nm = N('ShaderNodeNormalMap'); nm.uv_map = 'UV'; nm.inputs[0].default_value = 1.1; l(no.outputs[0], nm.inputs[1]); l(nm.outputs[0], b.inputs['Normal'])
        g = math('MULTIPLY', math('SUBTRACT', im.outputs[0], .30), 1.6); f = math('ADD', math('ADD', g, math('MULTIPLY', math('SUBTRACT', s.outputs[0], .5), 1.1)), .28); coul = mel(f, c1, c2); coul = mel(x2.outputs[0], coul, mel(f, (.004, .004, .0045), (.022, .021, .022))); b.inputs['Roughness'].default_value = .75
    else: coul = mel(x2.outputs[0], mel(s.outputs[0], c1, c2), mel(s.outputs[0], (.012, .011, .010), (.05, .042, .034))); b.inputs['Roughness'].default_value = .7
    ao = mel(s.outputs[1], (0, 0, 0), coul) if 'cuit' in A else coul; l(ao, b.inputs[0]); l(b.outputs[0], o.inputs[0])
sol = D.meshes.new('sol'); sol.from_pydata([(-400, -400, 0), (600, -400, 0), (600, 400, 0), (-400, 400, 0)], [], [(0, 1, 2, 3)]); so = D.objects.new('sol', sol); sc.collection.objects.link(so); m = D.materials.new('sol'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.05, .055, .065, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .55; sol.materials.append(m)
w = sc.world or D.worlds.new('n'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; jeu = mode == 'jeu'; bg.inputs[0].default_value = (.10, .15, .26, 1) if jeu else (.35, .40, .50, 1); bg.inputs[1].default_value = .32 if jeu else .6
if jeu:                                                                            # mist: a block of air, not the whole world, or no sunlight would come through
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 25, 6)); q = bpy.context.object; q.scale = (150, 130, 12.2); m = D.materials.new('brume'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); v = t.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value = .011; v.inputs['Anisotropy'].default_value = .5; v.inputs[0].default_value = (.72, .84, 1, 1); t.links.new(v.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[1]); q.data.materials.append(m); bg.inputs[1].default_value = .35
def soleil(e, d, c, a=.03): l = D.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = a; o = D.objects.new('s', l); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
if jeu: soleil(5.5, (.147, -.93, -.342), (.62, .80, 1)); soleil(.35, (.10, .74, -.62), (.62, .80, 1), .3)
else: soleil(3.2, (.55, .75, -.62), (1, .96, .9))
c = D.objects.new('c', D.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.clip_end = 300; sc.render.engine = 'CYCLES'; sc.cycles.samples = 40 if jeu else 20; sc.cycles.use_denoising = True; sc.cycles.device = 'GPU'; sc.cycles.volume_step_rate = 4; sc.cycles.max_bounces = 3
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]
except Exception as e: print(e)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .8 if jeu else 1.6
for q in A[3:]:
    if ':' not in q: continue
    n, o, v, f, r = q.split(':'); ic = D.objects[n.split('@')[1]].location if '@' in n else Vector((0, 0, 0)); o, v = (list(Vector([float(x) for x in z.split(',')])+ic) for z in (o, v)); c.location = o; c.rotation_euler = (Vector(v)-Vector(o)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = float(f); sc.render.resolution_x, sc.render.resolution_y = map(int, r.split('x')); sc.render.filepath = f'{S}/{pre}_{n}.png'; bpy.ops.render.render(write_still=True)
