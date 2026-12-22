"""Unity export: bakes the procedural stone floor (32 m, 8192 px). The dark fade starts further out than in the video because the orc can walk around."""
import bpy, time
OUT = '/Users/christian/Documents/repo/unity-blademaster/Assets/Orc/Textures/'; TAILLE = 32.
t0 = time.time(); m = bpy.data.materials['MAT_Sol']; nt = m.node_tree
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for n in nt.nodes:
    if n.type == 'MAP_RANGE':
        a, b = n.inputs[1].default_value, n.inputs[2].default_value
        if abs(a-3.5) < 1e-3 and abs(b-12) < 1e-3: n.inputs[1].default_value, n.inputs[2].default_value = 6.5, 15.
        elif abs(a-5) < 1e-3 and abs(b-12) < 1e-3: n.inputs[1].default_value, n.inputs[2].default_value = 8., 15.
    if n.type == 'VECT_MATH' and n.operation == 'DISTANCE': n.inputs[1].default_value = (0, 0, 0)
bpy.ops.mesh.primitive_plane_add(size=TAILLE); o = bpy.context.object; o.data.materials.append(m)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; sc.cycles.device = 'GPU'; sc.cycles.use_denoising = False
bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); em = nt.nodes.new('ShaderNodeEmission'); tex = nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active = tex; N = 8192
def cuire(nom, src, srgb, type_, spp):
    im = bpy.data.images.new(nom, N, N, alpha=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; tex.image = im
    if src is not None:
        for l in list(em.inputs[0].links): nt.links.remove(l)
        nt.links.new(src, em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    else: nt.links.new(bs.outputs[0], out.inputs[0])
    sc.cycles.samples = spp; bpy.ops.object.bake(type=type_, margin=0); im.filepath_raw = OUT+nom+'.png'; im.file_format = 'PNG'; im.save(); print('BAKED', nom, '%.0fs' % (time.time()-t0), flush=True); bpy.data.images.remove(im)
cuire('T_Sol_Couleur', bs.inputs['Base Color'].links[0].from_socket, True, 'EMIT', 2)
cuire('T_Sol_Normale', None, False, 'NORMAL', 2)
cuire('T_Sol_Rugosite', bs.inputs['Roughness'].links[0].from_socket, False, 'EMIT', 1)
