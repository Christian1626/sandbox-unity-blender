"""Quick look at the model, windowless: Blender -b travail/porte.blend --python voir.py -- <out dir>. Clay shaded by the vertex colours, one key light behind left like the game's Moon and a cool fill in front."""
import bpy, sys, os, math
from mathutils import Vector
S = sys.argv[sys.argv.index('--')+1]; os.makedirs(S, exist_ok=True); sc = bpy.context.scene; D = bpy.data
for n, c in (('Pierre', (.16, .17, .19)), ('Chene', (.045, .038, .034)), ('Fer', (.035, .036, .04)), ('Os', (.42, .38, .31))):
    m = D.materials[n]; m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); b = t.nodes.new('ShaderNodeBsdfPrincipled'); a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; s = t.nodes.new('ShaderNodeSeparateColor'); x = t.nodes.new('ShaderNodeMath'); x.operation = 'MULTIPLY'; k = t.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = 1.6; k.inputs[2].default_value = .2; v = t.nodes.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[0].default_value = c
    l = t.links.new; l(a.outputs[0], s.inputs[0]); l(s.outputs[0], k.inputs[0]); l(k.outputs[0], x.inputs[0]); l(s.outputs[1], x.inputs[1]); l(x.outputs[0], v.inputs['Scale']); l(v.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .5 if n == 'Fer' else .8; b.inputs['Metallic'].default_value = .6 if n == 'Fer' else 0; l(b.outputs[0], o.inputs[0])
w = D.worlds.new('n') if not sc.world else sc.world; sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.25, .32, .42, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
def soleil(e, d, c): l = D.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = .05; o = D.objects.new('s', l); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
soleil(2.2, (.6, .45, -.75), (.75, .85, 1))
c = D.objects.new('c', D.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.device = 'GPU'
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]
except Exception as e: print(e)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = 1.0
for n, o, v, f, r in (('face', (0, -34, 6), (0, 0, 9.5), 36, (1100, 1200)), ('heurtoir', (.9, -5.5, 3.8), (0, 0, 4.6), 40, (1200, 1000)), ('trois_quarts', (-9, -11, 2.4), (1.5, 0, 6.5), 28, (1200, 1000)), ('trophees', (3.2, -5.5, 9), (2.6, 0, 9), 45, (1200, 1000)), ('pilier', (-28, -20, 3.2), (-28, -6, 3), 40, (1300, 800)), ('rempart', (20, -17, 3), (24, 0, 5.4), 30, (1300, 800))):
    if len(sys.argv) > sys.argv.index('--')+2 and n not in sys.argv: continue
    c.location = o; c.rotation_euler = (Vector(v)-Vector(o)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = f; sc.render.resolution_x, sc.render.resolution_y = r; sc.render.filepath = f'{S}/{n}.png'; bpy.ops.render.render(write_still=True)
