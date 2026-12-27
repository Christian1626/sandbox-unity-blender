"""Quick pictures without a window: mist blue background, cold key light, blue light from behind, as on the mock-ups."""
import bpy, math, os
os.environ['CYCLES_METAL_DISABLE_BINARY_ARCHIVES'] = '1'      # Blender 5.2 crashes now and then on its cache of Metal kernels
from mathutils import Vector as V
def neuf():
    """Empty scene. Never read_factory_settings: it uninstalls the Python libraries of the extensions."""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def lampe(genre, p, but, e, coul, taille):
    l = bpy.data.lights.new('l', genre); l.energy = e; l.color = coul
    if genre == 'SUN': l.angle = taille
    elif genre == 'AREA': l.size = taille
    else: l.shadow_soft_size = taille
    o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (V(but) - V(p)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def decor(cote=1, lum=1., sol=True):
    """cote: 1 when the camera stands on the left of the creature (x > 0), -1 on its right."""
    S = bpy.context.scene; w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; b = next(n for n in N if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.020, .040, .075, 1); b.inputs[1].default_value = .8 * lum
    if sol:
        me = bpy.data.meshes.new('sol'); me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('sol', me); m = bpy.data.materials.new('sol'); m.use_nodes = True; p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value = (.004, .006, .010, 1); p.inputs['Roughness'].default_value = .9; p.inputs['Specular IOR Level'].default_value = .05; me.materials.append(m); S.collection.objects.link(o)
    lampe('SUN', (cote * 2.2, -2.4, 3.6), (0, 0, 0), 3.6 * lum, (.93, .95, 1), .10); lampe('SUN', (-cote * 3, 1.6, 2.4), (0, 0, 0), 5.0 * lum, (.45, .70, 1), .05); lampe('SUN', (cote * 3, -.6, .5), (0, 0, 0), .5 * lum, (.80, .88, 1), .3)
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = 0; S.render.image_settings.file_format = 'PNG'
def lueurs(points):
    """Light of the eyes and of the heart: [(place, energy)]."""
    for p, e in points: lampe('POINT', p, p + V((0, 0, 1)), e, (.10, .95, .78), .02)
def camera(p, but, focale=None, largeur=None):
    """Lens in millimetres, or width of the picture in metres for a flat side view."""
    S = bpy.context.scene; c = bpy.data.cameras.new('c')
    if largeur: c.type = 'ORTHO'; c.ortho_scale = largeur
    else: c.lens = focale
    o = bpy.data.objects.new('c', c); o.location = p; o.rotation_euler = (V(but) - V(p)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); S.camera = o; return o
def rendre(f, w, h, spp=32, rapide=False):
    """rapide: EEVEE, for long series of pictures; else Cycles on the graphics card."""
    S = bpy.context.scene; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = w, h, 100; S.render.filepath = f
    if rapide: S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = spp
    else:
        S.render.engine = 'CYCLES'; P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'METAL'; P.get_devices(); [setattr(z, 'use', z.type != 'CPU') for z in P.devices]; S.cycles.device = 'GPU'; S.cycles.samples = spp; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.sample_clamp_indirect = 4
    bpy.ops.render.render(write_still=True)
