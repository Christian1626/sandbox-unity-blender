"""Painted materials, light rig, cameras, renders."""
from lib import *
import os
ROOT = '/Users/christian/Documents/repo/blender/orc_blademaster_opus/'

def material(name, base=None, edge=None, edge_amt=.6, edge_r=.006, rough=.6, metal=0., var=.16, scale=9., stretch=(1,1,1),
             dark=None, dark_amt=.7, spec=.35, image=None, streak=None, bump=0., emit=0., ao=.06, planes=False, brush=.55):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    out = N('ShaderNodeOutputMaterial'); bs = N('ShaderNodeBsdfPrincipled'); L(bs.outputs[0], out.inputs[0])
    bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal; bs.inputs['Specular IOR Level'].default_value = spec
    def mix(a, b, f, mode='MIX'):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode; n.clamp_factor = True
        for sock, v in ((n.inputs[0], f), (n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, bpy.types.NodeSocket): L(v, sock)
            else: sock.default_value = v if sock.type == 'VALUE' else (*v, 1)
        return n.outputs[2]
    def ramp(v, *stops, interp='LINEAR'):
        n = N('ShaderNodeValToRGB'); n.color_ramp.interpolation = interp; e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for el, (p, c) in zip(e, stops): el.position = p; el.color = (c, c, c, 1) if np.isscalar(c) else (*c, 1)
        L(v, n.inputs[0]); return n.outputs[0]
    if base is None:
        a = N('ShaderNodeAttribute'); a.attribute_name = 'Col'; col = a.outputs['Color']; ref = srgb('#8d7a2b')
    else: col = tuple(base); ref = base
    if image:
        t = N('ShaderNodeTexImage'); t.image = image; t.extension = 'EXTEND'; col = t.outputs[0]
        u = N('ShaderNodeUVMap'); u.uv_map = 'UV'; L(u.outputs[0], t.inputs[0])
    tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L(tc.outputs['Object'], mp.inputs[0])
    # brush patches: distorted cells with a random value each
    nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale*.6; nz.inputs['Detail'].default_value = 3; L(mp.outputs[0], nz.inputs[0])
    ad = N('ShaderNodeVectorMath'); ad.operation = 'MULTIPLY_ADD'; L(nz.outputs[1], ad.inputs[0]); ad.inputs[1].default_value = (.22,)*3; L(mp.outputs[0], ad.inputs[2])
    vo = N('ShaderNodeTexVoronoi'); vo.feature = 'SMOOTH_F1'; vo.inputs['Smoothness'].default_value = .22; vo.inputs['Scale'].default_value = scale; L(ad.outputs[0], vo.inputs[0])
    sx = N('ShaderNodeSeparateColor'); L(vo.outputs['Color'], sx.inputs[0])
    col = mix(col, ramp(sx.outputs[0], (0, 1-var*1.5), (1, 1+var*1.1)), 1., 'MULTIPLY')
    fine = N('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = scale*5; fine.inputs['Detail'].default_value = 4; L(mp.outputs[0], fine.inputs[0])
    col = mix(col, ramp(fine.outputs[0], (.35, 1-var*.4), (.65, 1+var*.35)), 1., 'MULTIPLY')
    if var and brush:                                # dry-brush strokes
        ms = N('ShaderNodeMapping'); ms.inputs['Scale'].default_value = (30,30,9); ms.inputs['Rotation'].default_value = (.5,.35,0); L(tc.outputs['Object'], ms.inputs[0])
        ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.6; ns.inputs['Detail'].default_value = 2; L(ms.outputs[0], ns.inputs[0])
        col = mix(col, ramp(ns.outputs[0], (.415, 1-var*.9*brush), (.445, 1.), (.555, 1.), (.585, 1+var*1.2*brush)), 1., 'MULTIPLY')
    if streak is not None:
        wv = N('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 7; wv.inputs['Detail'].default_value = 2
        m2 = N('ShaderNodeMapping'); m2.inputs['Scale'].default_value = streak[2]; L(tc.outputs['Object'], m2.inputs[0]); L(m2.outputs[0], wv.inputs[0])
        col = mix(col, streak[0], ramp(wv.outputs[0], (.52, 0.), (.62, streak[1])))
    # crevices and worn edges
    if ao:
        aon = N('ShaderNodeAmbientOcclusion'); aon.inputs['Distance'].default_value = ao; aon.samples = 8
        col = mix(tuple((dark if dark is not None else np.asarray(ref)*.30)), col, ramp(aon.outputs[1], (.15, 1-dark_amt), (.75, 1.)))
    if edge is not None:
        bv = N('ShaderNodeBevel'); bv.samples = 6; bv.inputs[0].default_value = edge_r; ge = N('ShaderNodeNewGeometry')
        dt = N('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L(bv.outputs[0], dt.inputs[0]); L(ge.outputs['Normal'], dt.inputs[1])
        ad2 = N('ShaderNodeMath'); ad2.operation = 'SUBTRACT'; ad2.inputs[0].default_value = 1; L(dt.outputs['Value'], ad2.inputs[1])
        ml = N('ShaderNodeMath'); ml.operation = 'MULTIPLY'; L(ramp(ad2.outputs[0], (.012, 0.), (.06, edge_amt)), ml.inputs[0]); L(ramp(fine.outputs[0], (.30, .25), (.55, 1.)), ml.inputs[1])
        col = mix(col, tuple(edge), ml.outputs[0])
    L(col, bs.inputs['Base Color'])
    if emit: L(col, bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = emit
    if planes:
        fa = N('ShaderNodeAttribute'); fa.attribute_name = 'FN'; L(fa.outputs['Vector'], bs.inputs['Normal'])
    if bump:
        bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .004; L(fine.outputs[0], bp.inputs['Height']); L(bp.outputs[0], bs.inputs['Normal'])
    m.diffuse_color = (*(ref if base is None else base), 1)
    return m

def materials():
    s = srgb; M = material; BLK = s('#1b1420')
    M('M_Skin', None, s('#c2a347'), .22, .004, rough=.56, var=.12, scale=19, brush=.35, dark=s('#3a2f0c'), dark_amt=.62, spec=.28, ao=.05, planes=True)
    M('M_Nail', s('#3c3f30'), s('#8d8f6c'), .6, .003, rough=.35)
    M('M_Eye', s('#ecc682'), rough=.25, var=.04, ao=.012, dark=s('#5a3410'), emit=.12)
    M('M_Iris', s('#dd8a1c'), rough=.2, var=.05, ao=0, emit=.18)
    M('M_Pupil', s('#120a08'), rough=.15, var=0, ao=0)
    M('M_Ivory', s('#e0c3a2'), s('#fff0dc'), .4, .003, rough=.40, var=.08, scale=30, dark=s('#8a5a40'), ao=.02)
    M('M_Hair', s('#33282d'), s('#8a737c'), .55, .004, rough=.60, var=.24, scale=16, stretch=(1,1,.35), dark=s('#120c10'), spec=.22)
    M('M_Red', s('#86261f'), s('#c24d3c'), .45, .005, rough=.75, var=.15, scale=13, stretch=(1,1,.5), dark=s('#35100e'), spec=.15)
    M('M_RedDark', s('#56201b'), s('#863a30'), .4, .005, rough=.8, var=.14, scale=13, stretch=(1,1,.5), dark=s('#220a0a'), spec=.12)
    M('M_Lacquer', s('#80261f'), s('#d4735a'), .75, .006, rough=.46, var=.18, scale=13, brush=.8, dark=s('#33100e'), spec=.4)
    M('M_Steel', s('#a8938d'), s('#fbe9dc'), 1., .010, rough=.38, metal=.25, var=.13, scale=13, brush=.7, dark=s('#48383a'), spec=.5)
    M('M_SteelDark', s('#6c5658'), s('#b89f98'), .7, .006, rough=.46, metal=.25, var=.32, scale=16, stretch=(1,1,.55), dark=s('#2b2024'), spec=.4)
    M('M_Gold', s('#a5702f'), s('#ffd293'), .85, .005, rough=.34, metal=.35, var=.32, scale=22, dark=s('#43210f'), spec=.5)
    M('M_Bronze', s('#8f5b35'), s('#dd9a60'), .75, .005, rough=.55, metal=.15, var=.18, scale=14, dark=s('#3a1d10'))
    M('M_Tan', s('#80604f'), s('#cda182'), .7, .007, rough=.78, var=.18, scale=11, dark=s('#3a271f'), spec=.2)
    M('M_Hide', s('#9c7a64'), s('#e0bb9a'), .7, .007, rough=.80, var=.22, scale=14, dark=s('#46302a'), spec=.15)
    M('M_Leather', s('#4a332d'), s('#86604c'), .55, .006, rough=.68, var=.20, scale=11, dark=s('#1c1110'), spec=.25)
    M('M_LeatherWarm', s('#5f3c2d'), s('#a0704f'), .6, .006, rough=.62, var=.18, scale=12, dark=s('#24140e'), spec=.25)
    M('M_Plate', s('#574240'), s('#a08780'), .6, .006, rough=.55, metal=.12, var=.20, scale=10, dark=s('#21171a'))
    M('M_Pants', s('#3d3137'), s('#6b565c'), .35, .010, rough=.88, var=.16, scale=9, dark=s('#170f13'), spec=.12, planes=True)
    M('M_Boot', s('#46342f'), s('#806452'), .5, .006, rough=.72, var=.2, scale=13, dark=s('#1a1110'), planes=False)
    M('M_Toe', s('#6a4a2d'), s('#d3a066'), .85, .006, rough=.5, var=.2, scale=15, dark=s('#281a0e'), planes=True)
    M('M_Bead', s('#5a332b'), s('#8a5444'), .2, .004, rough=.36, var=.20, scale=15, dark=s('#1e0e0c'), spec=.55)
    M('M_Blade', s('#7a686c'), s('#f6e8de'), .9, .003, rough=.30, metal=.5, var=.16, scale=7, stretch=(3,3,1), dark=s('#3a2f34'), spec=.6)
    M('M_BladeEdge', s('#cdbab2'), s('#ffffff'), .8, .003, rough=.26, metal=.45, var=.10, scale=7, dark=s('#80706e'), spec=.6, streak=(s('#ecc08f'), .6, (1,1,1)))
    M('M_BladeLine', s('#fbf0e6'), rough=.3, metal=.2, var=.02, ao=0, emit=.12)
    M('M_Cream', s('#b08468'), s('#e8c8a4'), .5, .005, rough=.8, var=.16, scale=14, dark=s('#4c2f24'), spec=.12)
    M('M_Banner', s('#86261f'), s('#c24d3c'), .4, .005, rough=.78, var=.15, scale=13, stretch=(1,1,.5), dark=s('#35100e'), spec=.12, image=banner())

def banner():
    """Red cloth with the clan mark taken from the drawing, packed in the file."""
    im = bpy.data.images.get('T_Banner')
    if im: bpy.data.images.remove(im)
    mk = bpy.data.images.load(ROOT+'textures/emblem_mask.png'); w, h = mk.size; a = np.array(mk.pixels[:], np.float32).reshape(h, w, -1)[:,:,0]; bpy.data.images.remove(mk)
    H, W = 1050, 405; red, cream = np.array([0x86,0x26,0x1f])/255, np.array([0xc4,0x96,0x7a])/255              # 0.70 m x 0.27 m
    m = np.zeros((H, W), np.float32); eh = 330; ew = int(eh*w/h*1.12); y0, x0 = 105, (W-ew)//2+8
    yy, xx = np.mgrid[0:eh,0:ew]; m[y0:y0+eh, x0:x0+ew] = a[(yy*h/eh).astype(int), (xx*w/ew).astype(int)]
    rgb = red+(cream-red)*m[...,None]*.95; px = np.dstack([rgb, np.ones((H, W))]).astype(np.float32)
    im = bpy.data.images.new('T_Banner', W, H); im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im

def light(name, kind, energy, color, rotd=None, loc=None, size=1., parent=None):
    d = bpy.data.lights.get(name) or bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == 'SUN': d.angle = math.radians(size)
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, d)
    if not o.users_collection: coll('Studio').objects.link(o)
    o.parent = parent
    if rotd is not None: o.rotation_euler = rotd
    return o

def aim(d):
    """Euler for a sun shining along d."""
    return Vector(d).to_track_quat('-Z', 'Y').to_euler()

def studio():
    sc = bpy.context.scene; sc.name = 'Maitre des Lames'
    rig = bpy.data.objects.get('LGT_Rig') or bpy.data.objects.new('LGT_Rig', None)
    if not rig.users_collection: coll('Studio').objects.link(rig)
    # camera-relative: x right, y into the picture, z up
    light('LGT_Key', 'SUN', 4.5, (1,.945,.86), aim((.55,.75,-.80)), size=6, parent=rig)
    light('LGT_Fill', 'SUN', .80, (.92,.86,.90), aim((-.85,.65,-.15)), size=40, parent=rig)
    light('LGT_Rim', 'SUN', 2.0, (1,.93,.88), aim((-.65,-.75,-.45)), size=8, parent=rig)
    w = sc.world or bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.88,.78,.74,1); b.inputs[1].default_value = .38
    r = sc.render; r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.resolution_percentage = 100
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'GPU'; c.use_denoising = True; c.max_bounces = 5

# name: (orthographic centre, view azimuth, ortho height, crop size)
ORTHO = {'front': ((.044,0,1.224), 0, 2.64, (960,1320)), 'side': ((0,.16,1.224), 90, 2.64, (760,1320)), 'back': ((-.021,0,1.224), 180, 2.64, (940,1320))}
# name: (target, azimuth, elevation, distance, lens, size)   azimuth 0 = in front, 90 = on the character's left
PERSP = {'zl': ((0,-.1,.75), -18, 0, 4, 100, (1000,900)), 'zt': ((0,-.1,1.66), 14, 0, 4, 120, (1000,900)), 'zb': ((0,.1,1.66), 180, 0, 4, 120, (1000,900)), 'zf': ((0,-.06,2.05), 0, -4, 1.4, 100, (900,900)), 'zq': ((-.02,-.05,2.05), -40, -18, 1.4, 100, (900,900)), 'hero': ((-.03,.0,1.135), -23, -17, 2.80, 34, (1080,1500)), 'face': ((-.052,-.045,2.050), -36, -19, 2.30, 160, (1149,1190))}

# delivery framings, wide enough for the sabre
FINAL = {'front': ((.0,0,1.235), 0, 2.72, (1400,1800)), 'side': ((0,-.07,1.235), 90, 2.72, (1500,1800)), 'back': ((-.02,0,1.235), 180, 2.72, (1400,1800))}
def camera(name):
    d = bpy.data.cameras.get('CAM_'+name) or bpy.data.cameras.new('CAM_'+name)
    o = bpy.data.objects.get('CAM_'+name) or bpy.data.objects.new('CAM_'+name, d)
    if not o.users_collection: coll('Studio').objects.link(o)
    if name in ORTHO:
        c, az, h, size = ORTHO[name]; el, dist = 0, 6; d.type = 'ORTHO'; d.ortho_scale = max(h, h*size[0]/size[1])
    else:
        c, az, el, dist, d.lens, size = PERSP[name]; d.type = 'PERSP'; d.sensor_width = 36; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36
    a, e = math.radians(az), math.radians(el)
    v = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
    o.location = Vector(c)+v*dist; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    return o, size, a

def render(name, path, samples=24, scale=.5, clay=False, final=False):
    sc = bpy.context.scene; keep = dict(ORTHO); ORTHO.update(FINAL if final else {}); o, size, a = camera(name); ORTHO.update(keep); sc.camera = o
    bpy.data.objects['LGT_Rig'].rotation_euler = (0, 0, a)
    sc.render.resolution_x, sc.render.resolution_y = int(size[0]*scale), int(size[1]*scale); sc.cycles.samples = samples
    vl = bpy.context.view_layer; vl.material_override = None
    if clay:
        m = bpy.data.materials.get('M_Clay') or bpy.data.materials.new('M_Clay'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.30,.30,.30,1); vl.material_override = m
    sc.render.filepath = path; bpy.ops.render.render(write_still=True); vl.material_override = None

def tris():
    dg = bpy.context.evaluated_depsgraph_get(); n = 0
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.hide_render:
            me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); n += len(me.loop_triangles)
    return n
