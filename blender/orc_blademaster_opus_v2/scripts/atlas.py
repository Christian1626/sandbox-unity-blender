"""atlas.py -- Corps|Tenue|Sabre : joins one third of the orc, unwraps it with more pixels where the eye looks, bakes its textures and writes the mesh to travail/atlas_X.blend. Opens travail/orc_v2.blend, never saved. The three run together."""
import bpy, sys, os, time, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); OUT = ICI+'/../../../unity-blademaster/Assets/Orc/Textures/'; g = sys.argv[sys.argv.index('--')+1]; N = 4096; t0 = time.time(); sc = bpy.context.scene; D = bpy.data
PRE = dict(Corps=('SK_', 'HR_', 'HF_', 'AC_'), Tenue=('AR_', 'CL_'), Sabre=('WP_',)); dit = lambda *a: print('ATLAS', g, *a, '%.0fs' % (time.time()-t0), flush=True)
POIDS = dict(SK_Head=1.9, SK_Ears=1.6, SK_Eyes=2.4, SK_Teeth=1.2, SK_Hand_L=1.35, SK_Hand_R=1.35, SK_Torso=1.2, HR_Ponytail=.55, HR_Strands=.6, HR_Cap=.8, HF_Hair=.8, AC_Beads=.8, CL_Under=.6, CL_Back_Under=.6, CL_Banner=1.3, CL_Shins=.7, CL_Pants=.85, AR_Pauldron=1.25, AR_Bracers=1.15)      # texel density, 1 for the rest
D.objects['ARM_Orc'].data.pose_position = 'REST'; tous = [o for o in D.objects if o.type == 'MESH' and o.name.startswith(sum(PRE.values(), ()))]
for o in list(D.objects):
    if o not in tous and o.name != 'ARM_Orc': D.objects.remove(o)
for o in tous: o.hide_viewport = o.hide_render = False; o.hide_set(False); assert np.allclose(np.array(o.matrix_world), np.eye(4), atol=1e-5), o.name
L = [o for o in tous if o.name.startswith(PRE[g])]
for o in L: o.data.attributes.new('poids', 'FLOAT', 'FACE').data.foreach_set('value', np.full(len(o.data.polygons), POIDS.get(o.name, 1.), np.float32))
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; a = L[0]; bpy.context.view_layer.objects.active = a; bpy.ops.object.join(); a.name = a.data.name = 'Orc_'+g; me = a.data
me.uv_layers.new(name='ATLAS'); me.uv_layers['ATLAS'].active = True; me.uv_layers['ATLAS'].active_render = True
def edit(f): bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.reveal(); bpy.ops.mesh.select_all(action='SELECT'); f(); bpy.ops.object.mode_set(mode='OBJECT')
edit(lambda: (bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0., area_weight=0., correct_aspect=False, scale_to_bounds=False), bpy.ops.uv.select_all(action='SELECT'), bpy.ops.uv.average_islands_scale()))
u = np.empty(len(me.loops)*2, np.float32); me.uv_layers['ATLAS'].data.foreach_get('uv', u); w = np.empty(len(me.polygons), np.float32); me.attributes['poids'].data.foreach_get('value', w); n = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', n); u *= np.repeat(np.repeat(w, n), 2); me.uv_layers['ATLAS'].data.foreach_set('uv', u)
edit(lambda: (bpy.ops.uv.select_all(action='SELECT'), bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0006, shape_method='CONCAVE' if g != 'Corps' else 'CONVEX')))
me.uv_layers['ATLAS'].data.foreach_get('uv', u); u = u.reshape(-1, 2); me.calc_loop_triangles(); tr = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('loops', tr); q = u[tr.reshape(-1, 3)]; dit('tris', len(tr)//3, 'uv', u.min(), u.max(), 'coverage %.2f' % (np.abs(np.cross(q[:,1]-q[:,0], q[:,2]-q[:,0])).sum()/2))
sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; sc.cycles.device = 'GPU'; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False
info = []
for m in {m for m in me.materials if m}:
    nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeTexImage'); t.select = True; nt.nodes.active = t; nt.links.new(e.outputs[0], next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0]); info.append((nt, b, e, t))
def passe(srgb, spp, sortie):
    im = D.images.new('cuisson', N, N, alpha=False, float_buffer=not srgb); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    for nt, b, e, t in info:
        for x in nt.nodes:
            if x.type == 'AMBIENT_OCCLUSION': x.only_local = True                   # contacts between parts change with the pose: baking them left dark patches
        t.image = im; [nt.links.remove(l) for l in list(e.inputs[0].links)]; s = sortie(nt, b)
        if hasattr(s, 'node'): nt.links.new(s, e.inputs[0])
        else: e.inputs[0].default_value = s
    sc.cycles.samples = spp; bpy.ops.object.bake(type='EMIT', margin=8, margin_type='EXTEND', use_clear=True); return im
def lien(i): return i.links[0].from_socket if i.links else tuple(i.default_value)
def masque(nt, b):
    c = nt.nodes.new('ShaderNodeCombineColor'); r = nt.nodes.new('ShaderNodeMath'); r.operation = 'SUBTRACT'; r.inputs[0].default_value = 1.; nt.links.new(r.outputs[0], c.inputs[1])
    for k, d in ((b.inputs['Metallic'], c.inputs[0]), (b.inputs['Roughness'], r.inputs[1])):
        if k.links: nt.links.new(k.links[0].from_socket, d)
        else: d.default_value = k.default_value
    nt.links.new(nt.nodes['HAUTEUR'].outputs[0], c.inputs[2]); return c.outputs[0]
def creux(nt, b): n = nt.nodes.new('ShaderNodeAmbientOcclusion'); n.inputs['Distance'].default_value = .14; n.samples = 8; return n.outputs[1]
im = passe(True, 10, lambda nt, b: lien(b.inputs['Base Color'])); im.filepath_raw = f'{OUT}T_Orc_{g}_Couleur.png'; im.file_format = 'PNG'; im.save(); dit('couleur')
def lire(im): x = np.empty(N*N*4, np.float32); im.pixels.foreach_get(x); D.images.remove(im); return x.reshape(-1, 4)
m = lire(passe(False, 6, masque)); o = lire(passe(False, 12, creux)); m = np.c_[m[:,0], o[:,0], m[:,2], m[:,1]]; im = D.images.new('m', N, N, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(m.ravel()); im.filepath_raw = f'{OUT}T_Orc_{g}_Metal.png'; im.file_format = 'PNG'; im.save(); dit('masque: metal %.2f creux %.2f hauteur %.2f lissage %.2f' % tuple(m.mean(0)))      # R metal, G crevices, B height, A smoothness
a.modifiers.clear(); a.parent = None; D.libraries.write(f'{ICI}/../travail/atlas_{g}.blend', {a}, fake_user=True); dit('FAIT')
