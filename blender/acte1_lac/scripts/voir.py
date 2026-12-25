"""Look at a place before Unity, windowless: Blender -b travail/lac.blend --python voir.py -- <out dir> [views...]. Moon ahead, a little left, 20 degrees up; night mist by distance; black water or pale ash; a 2.18 m figure stands for the orc."""
import bpy, sys, os, math
from mathutils import Vector
A = sys.argv[sys.argv.index('--')+1:]; S = A[0]; os.makedirs(S, exist_ok=True); sc = bpy.context.scene; D = bpy.data; lac = os.path.basename(D.filepath) == 'lac.blend'; TEINTE = {'Noye': (.050, .048, .047), 'Dalle': (.085, .09, .10), 'Os': (.40, .36, .32), 'Herbe': (.20, .16, .10), 'Brule': (.012, .012, .013), 'Pierre': (.09, .095, .10), 'Eclat': (.55, .56, .60)}; BRUME = (.045, .062, .100)
AIR = []
def noeuds(m, c, eau=False, lueur=False):
    m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; l = t.links.new; o = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .04 if eau else .7; b.inputs['Base Color'].default_value = (*c, 1)
    if not eau and m.name != 'sol':
        a = N('ShaderNodeVertexColor'); a.layer_name = 'Col'; s = N('ShaderNodeSeparateColor'); k = N('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = 2.6; k.inputs[2].default_value = -.3; x = N('ShaderNodeMath'); x.operation = 'MULTIPLY'; v = N('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[0].default_value = c; l(a.outputs[0], s.inputs[0]); l(s.outputs[0], k.inputs[0]); l(k.outputs[0], x.inputs[0]); l(s.outputs[1], x.inputs[1]); l(x.outputs[0], v.inputs['Scale']); l(v.outputs[0], b.inputs['Base Color'])
    if lueur: u = N('ShaderNodeUVMap'); u.uv_map = 'UV'; y = N('ShaderNodeSeparateXYZ'); g = N('ShaderNodeMath'); g.operation = 'POWER'; g.inputs[1].default_value = 1.6; l(u.outputs[0], y.inputs[0]); l(y.outputs[1], g.inputs[0]); l(g.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (.8, .88, 1, 1)
    e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*BRUME, 1); d = N('ShaderNodeCameraData'); f = N('ShaderNodeMath'); f.operation = 'MULTIPLY_ADD'; f.inputs[1].default_value = -.026; AIR.append(f); f.inputs[2].default_value = .4; h = N('ShaderNodeMath'); h.operation = 'EXPONENT'; h.use_clamp = True; i = N('ShaderNodeMixShader'); r = N('ShaderNodeLightPath'); l(d.outputs[2], f.inputs[0]); l(f.outputs[0], h.inputs[0]); l(h.outputs[0], i.inputs[0]); l(e.outputs[0], i.inputs[1]); l(b.outputs[0], i.inputs[2]); l(i.outputs[0], o.inputs[0])
for n, c in TEINTE.items():
    if n in D.materials: noeuds(D.materials[n], c, lueur=n == 'Eclat')
w = sc.world or D.worlds.new('n'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; gr = t.nodes.new('ShaderNodeValToRGB'); tc = t.nodes.new('ShaderNodeTexCoord'); sx = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'], sx.inputs[0]); t.links.new(sx.outputs[2], gr.inputs[0]); t.links.new(gr.outputs[0], bg.inputs[0]); gr.color_ramp.elements[0].color = (*BRUME, 1); gr.color_ramp.elements[1].color = (.004, .006, .014, 1); gr.color_ramp.elements[1].position = .55; bg.inputs[1].default_value = 1
az = math.radians(11 if lac else 7); LUNE = Vector((-math.sin(az)*.94, math.cos(az)*.94, .342))
def soleil(e, d, c): l = D.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = .01; o = D.objects.new('s', l); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
soleil(3.2, -LUNE, (.62, .78, 1)); soleil(.35, (.26, .74, -.62), (.62, .8, 1))
bpy.ops.mesh.primitive_uv_sphere_add(radius=60, location=LUNE*900); m = D.materials.new('lune'); m.use_nodes = True; m.node_tree.nodes.clear(); e = m.node_tree.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (.8, .86, 1, 1); e.inputs[1].default_value = 1.2; m.node_tree.links.new(e.outputs[0], m.node_tree.nodes.new('ShaderNodeOutputMaterial').inputs[0]); bpy.context.object.data.materials.append(m)
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); m = D.materials.new('sol'); noeuds(m, (.002, .003, .006) if lac else (.20, .21, .23), eau=lac); bpy.context.object.data.materials.append(m)
ox, oy = (0, -14) if lac else (0, -6); m = D.materials.new('orc'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.10, .13, .05, 1)
P = {o.name: o for o in D.objects}
for z, r, h in ((.5, .32, 1.0), (1.35, .48, .95), (1.95, .2, .4)): bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(ox, oy, z)); bpy.context.object.data.materials.append(m)
c = D.objects.new('c', D.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.clip_end = 2000; c.data.sensor_fit = 'VERTICAL'; sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.cycles.device = 'GPU'; sc.cycles.max_bounces = 4
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]
except Exception as x: print(x)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = 1.6
def jeu(x, y, cap, incl, dist, fov, haut=1.75): a, i = math.radians(cap), math.radians(incl); d = Vector((math.sin(a)*math.cos(i), math.cos(a)*math.cos(i), -math.sin(i))); v = Vector((x, y, haut)); return v-d*dist, v, fov
def tour(n, dist, haut, fov, az=-20): p = Vector((D.objects[n].location)); a = math.radians(az); return p+Vector((math.sin(a)*dist, -math.cos(a)*dist, haut)), p+Vector((0, 0, haut)), fov
V = dict(maquette=(*jeu(0, -14, -3.6, 14, 4.2, 84, 2.4), (1536, 1024)), jeu=(*jeu(0, -14, -3.6, 16, 9, 50), (1600, 900)), bas=(*jeu(0, -14, -3.6, 4, 9, 56), (1600, 900)), gue=(*jeu(0, 8, 0, 14, 9, 50), (1600, 900)), gauche=(*jeu(0, 0, -60, 10, 9, 50), (1600, 900)), arriere=(*jeu(0, 0, 180, 10, 9, 50), (1600, 900)), dessus=(Vector((0, -2, 95)), Vector((0, 0, 0)), 50, (1100, 1100))) if lac else dict(maquette=(*jeu(0, -29, 0, 14, 4.2, 84, 2.4), (1536, 1024)), lune=(*jeu(-6, -3, -16, 14, 4.2, 84, 2.4), (1536, 1024)), jeu=(*jeu(0, -6, 0, 16, 9, 50), (1600, 900)), entree=(*jeu(0, -26, 0, 10, 9, 50), (1600, 900)), annonce=(*jeu(-2, -50, 0, 8, 9, 50), (1600, 900)), eclat=(*jeu(-5, 2, -34, 10, 9, 50), (1600, 900)), sortie=(*jeu(0, 14, 0, 12, 9, 50), (1600, 900)), droite=(*jeu(8, 0, 70, 10, 9, 50), (1600, 900)), dessus=(Vector((0, -2, 105)), Vector((0, 0, 0)), 50, (1100, 1100)))
for n in A[1:]:
    if n[0].isupper(): o, d, h, f = (n.split(':')+['14', '4', '45'])[:4]; V[n] = (*tour(o, float(d), float(h), float(f)), (900, 900))
for n, (o, v, f, r) in V.items():
    if len(A) > 1 and n not in A: continue
    for a in AIR: a.inputs[1].default_value = 0 if n[0].isupper() else -.026
    c.location = o; c.rotation_euler = (Vector(v)-Vector(o)).to_track_quat('-Z', 'Y').to_euler(); c.data.angle_y = math.radians(f); sc.render.resolution_x, sc.render.resolution_y = r; sc.render.filepath = f"{S}/{n.split(':')[0]}.png"; bpy.ops.render.render(write_still=True)
