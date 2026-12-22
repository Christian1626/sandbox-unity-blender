"""Unity export, step 2a. Bakes the painted materials of the orc: base colour (4096) and metal/roughness (2048). No normal map: the materials have none."""
import bpy, time, sys
OUT = '/Users/christian/Documents/repo/unity-blademaster/Assets/Orc/Textures/'; t0 = time.time(); sc = bpy.context.scene
bpy.data.objects['ARM_Orc'].data.pose_position = 'REST'; bpy.data.objects['FX_Lame_Aura'].hide_render = True
sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; sc.cycles.device = 'GPU'; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False
G = {'Orc_Corps': 4096, 'Orc_Tenue': 4096, 'Orc_Sabre': 2048}; mats = {m for g in G for m in bpy.data.objects[g].data.materials if m}; info = {}
for m in mats:
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeTexImage'); t.select = True; nt.nodes.active = t; nt.links.new(e.outputs[0], out.inputs[0]); info[m] = (nt, b, e, t)
def passe(nom, g, n, srgb, spp, regler):
    im = bpy.data.images.new(nom, n, n, alpha=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    for m, (nt, b, e, t) in info.items():
        t.image = im; [nt.links.remove(l) for l in list(e.inputs[0].links)]; regler(nt, b, e)
    o = bpy.data.objects[g]; o.data.uv_layers['ATLAS'].active = True; o.data.uv_layers['ATLAS'].active_render = True; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.cycles.samples = spp
    bpy.ops.object.bake(type='EMIT', margin=6, margin_type='EXTEND', use_clear=True); im.filepath_raw = OUT+nom+'.png'; im.file_format = 'PNG'; im.save(); print('BAKED', nom, '%.0fs' % (time.time()-t0), flush=True)
def couleur(nt, b, e):
    i = b.inputs['Base Color']
    if i.links: nt.links.new(i.links[0].from_socket, e.inputs[0])
    else: e.inputs[0].default_value = i.default_value
def masque(nt, b, e): e.inputs[0].default_value = (b.inputs['Metallic'].default_value, 1-b.inputs['Roughness'].default_value, b.inputs['Specular IOR Level'].default_value, 1)
for g, n in G.items(): passe('T_'+g+'_Couleur', g, n, True, 24, couleur); passe('T_'+g+'_Masque', g, n//2, False, 1, masque)
