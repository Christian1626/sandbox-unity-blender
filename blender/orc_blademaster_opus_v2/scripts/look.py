"""Painted materials, light rig, cameras, renders."""
from lib import *
import os
ROOT = '/Users/christian/Documents/repo/blender/orc_blademaster_opus/'

def material(name, base=None, edge=None, edge_amt=.6, edge_r=.006, rough=.6, metal=0., var=.16, scale=9., stretch=(1,1,1), dark=None, dark_amt=.7, spec=.35, image=None, streak=None, emit=0., ao=.06, brush=.55,
             tint=None, wear=None, grain=None, rvar=.10, scratch=0., scars=False, bump=.35, terre=0.):
    """Painted surface. Colour, roughness, metal and height ('HAUTEUR') are all sockets: the bake reads them one by one.
    tint: (colour, scale, amount) broad patches of a second hue. wear: (colour, amount) chips of what lies under. grain: (kind, scale, amount, height) cloth, leather, wood or brushed."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    if name not in ('M_Skin', 'M_Bead', 'M_Ivory', 'M_Nail', 'M_Hair', 'M_Eye', 'M_Iris'): var *= .55; brush *= .5; grain = grain and (*grain[:2], grain[2]*.35, grain[3]*.3)
    out = N('ShaderNodeOutputMaterial'); bs = N('ShaderNodeBsdfPrincipled'); L(bs.outputs[0], out.inputs[0]); bs.inputs['Specular IOR Level'].default_value = spec
    S = bpy.types.NodeSocket
    def put(v, sock):
        if isinstance(v, S): L(v, sock)
        else: sock.default_value = v if np.isscalar(v) or sock.type != 'RGBA' else (*v, 1)
    def mix(a, b, f, mode='MIX'):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode; n.clamp_factor = True; put(f, n.inputs[0]); put(a, n.inputs[6]); put(b, n.inputs[7]); return n.outputs[2]
    def math_(op, a, b=0., c=0.):
        n = N('ShaderNodeMath'); n.operation = op; put(a, n.inputs[0]); put(b, n.inputs[1])
        if op in ('MULTIPLY_ADD', 'COMPARE', 'SMOOTH_MIN'): put(c, n.inputs[2])
        return n.outputs[0]
    def ramp(v, *stops):
        n = N('ShaderNodeValToRGB'); e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for el, (p, c) in zip(e, stops): el.position = p; el.color = (c, c, c, 1) if np.isscalar(c) else (*c, 1)
        L(v, n.inputs[0]); return n.outputs[0]
    def rng(v, a, b, lo=0., hi=1.):
        n = N('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; put(v, n.inputs[0]); [put(x, n.inputs[k+1]) for k, x in enumerate((a, b, lo, hi))]; return n.outputs[0]
    tc = N('ShaderNodeTexCoord').outputs['Object']
    def coord(sc, ro=(0,0,0)): n = N('ShaderNodeMapping'); n.inputs['Scale'].default_value = sc; n.inputs['Rotation'].default_value = ro; L(tc, n.inputs[0]); return n.outputs[0]
    def noise(v, sc, det=3, rg=.5): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rg; L(v, n.inputs[0]); return n
    if base is None: a = N('ShaderNodeAttribute'); a.attribute_name = 'Col'; col = a.outputs['Color']; ref = srgb('#8d7a2b')
    else: col = tuple(base); ref = base
    if image: t = N('ShaderNodeTexImage'); t.image = image; t.extension = 'EXTEND'; col = t.outputs[0]; u = N('ShaderNodeUVMap'); u.uv_map = 'UV'; L(u.outputs[0], t.inputs[0])
    mp = coord(stretch); H = 0.
    # flat brush patches with visible borders, then a second hue in broad areas
    nz = noise(mp, scale*.6); ad = N('ShaderNodeVectorMath'); ad.operation = 'MULTIPLY_ADD'; L(nz.outputs[1], ad.inputs[0]); ad.inputs[1].default_value = (.22,)*3; L(mp, ad.inputs[2])
    vo = N('ShaderNodeTexVoronoi'); vo.feature = 'SMOOTH_F1'; vo.inputs['Smoothness'].default_value = .16; vo.inputs['Scale'].default_value = scale; L(ad.outputs[0], vo.inputs[0]); sx = N('ShaderNodeSeparateColor'); L(vo.outputs['Color'], sx.inputs[0])
    if tint: f = noise(ad.outputs[0], tint[1], 2).outputs[0]; col = mix(col, tuple(tint[0]), rng(f, .44, .60, 0., tint[2]))
    col = mix(col, ramp(sx.outputs[0], (0, 1-var*1.5), (1, 1+var*1.1)), 1., 'MULTIPLY')
    fine = noise(mp, scale*5, 4).outputs[0]; col = mix(col, ramp(fine, (.35, 1-var*.4), (.65, 1+var*.35)), 1., 'MULTIPLY')
    if var and brush:
        ns = noise(coord((30,30,9), (.5,.35,0)), 1.6, 2).outputs[0]; col = mix(col, ramp(ns, (.415, 1-var*.9*brush), (.445, 1.), (.555, 1.), (.585, 1+var*1.2*brush)), 1., 'MULTIPLY')
    if streak is not None: w = noise(coord(streak[2]), 7, 2).outputs[0]; col = mix(col, tuple(streak[0]), rng(w, .54, .60, 0., streak[1]))
    if grain:
        kind, gs, ga, gh = grain
        if kind == 'cloth':                                                       # crossed threads, faded by a noise
            a_, b_ = (noise(coord(k, (.3,.2,.1)), 1., 1).outputs[0] for k in ((gs*.12, gs*.12, gs), (gs, gs, gs*.12))); g = math_('MULTIPLY', math_('ADD', a_, b_), .5)
        elif kind == 'leather': v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = gs; L(noise_mix(N, L, tc, noise(tc, gs*.5)), v.inputs[0]); g = rng(v.outputs[0], .0, .20, .32, .60)
        elif kind == 'wood': g = noise(coord((gs*.10, gs, gs), (.4,.9,.2)), 1., 4, .62).outputs[0]
        else: g = noise(coord((gs, gs*.05, gs*.8), (.35,.5,.2)), 1., 3, .6).outputs[0]                                                      # brushed metal, long thin lines
        col = mix(col, ramp(g, (.34, 1-ga), (.50, 1.), (.66, 1+ga*.8)), 1., 'MULTIPLY'); H = math_('MULTIPLY', math_('SUBTRACT', g, .5), gh)
    H = math_('MULTIPLY_ADD', math_('SUBTRACT', fine, .5), .30*bump, H if isinstance(H, S) else 0.)
    if scratch:                                                                    # a few straight cuts, light on one side
        for ro, k in (((.2,.9,.3), 23.), ((1.1,.3,.8), 31.)):
            v = noise(coord((k*3.2, k*.10, k*.32), ro), 1., 1, .3).outputs[0]; c_ = rng(v, .735, .765); col = mix(col, tuple(np.asarray(edge if edge is not None else ref)), math_('MULTIPLY', c_, scratch)); H = math_('MULTIPLY_ADD', c_, -.5*scratch, H)
    # crevices, then worn edges
    crev = 1.
    if ao:
        aon = N('ShaderNodeAmbientOcclusion'); aon.inputs['Distance'].default_value = ao; aon.samples = 8; crev = aon.outputs[1]
        col = mix(tuple((dark if dark is not None else np.asarray(ref)*.30)), col, ramp(crev, (.15, 1-dark_amt), (.75, 1.)))
    us = 0.
    if edge is not None:
        bv = N('ShaderNodeBevel'); bv.samples = 6; bv.inputs[0].default_value = edge_r; ge = N('ShaderNodeNewGeometry'); dt = N('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L(bv.outputs[0], dt.inputs[0]); L(ge.outputs['Normal'], dt.inputs[1])
        e1 = rng(math_('SUBTRACT', 1., dt.outputs['Value']), .008, .055); us = math_('MULTIPLY', e1, rng(fine, .30, .55, .30, 1.))
        if wear is not None:                                                       # broken paint: chips along the edges and a few in the open
            chip = noise(tc, 38, 4, .62).outputs[0]; cf = math_('MAXIMUM', math_('MULTIPLY', rng(chip, .47, .51), rng(e1, .15, .55)), rng(chip, .66, .68)); col = mix(col, tuple(wear[0]), math_('MULTIPLY', cf, wear[1])); H = math_('MULTIPLY_ADD', cf, -.35, H)
        col = mix(col, tuple(edge), math_('MULTIPLY', us, edge_amt))
    if scars:
        for k in range(6):
            a = N('ShaderNodeAttribute'); a.attribute_name = 'S%d' % k; x = N('ShaderNodeSeparateXYZ'); L(a.outputs['Vector'], x.inputs[0]); d = math_('ABSOLUTE', math_('MULTIPLY_ADD', math_('SUBTRACT', noise(tc, 95, 2).outputs[0], .5), .0042, x.outputs[0]))
            u = math_('MULTIPLY', math_('MULTIPLY', x.outputs[1], math_('SUBTRACT', 1., x.outputs[1])), 4.); tp = math_('POWER', math_('MAXIMUM', u, 0.), .55); w = math_('MAXIMUM', math_('MULTIPLY', x.outputs[2], tp), 1e-5); q = math_('DIVIDE', d, w); on = rng(x.outputs[2], .0004, .0010)
            halo = math_('MULTIPLY', rng(q, 2.3, 1.2), on); core = math_('MULTIPLY', rng(q, 1.05, .70), on); deep = math_('MULTIPLY', rng(q, .50, .22), on)
            col = mix(col, srgb('#b98a4c'), math_('MULTIPLY', halo, .55)); col = mix(col, srgb('#8f5236'), math_('MULTIPLY', core, .80)); col = mix(col, srgb('#5c2a1e'), math_('MULTIPLY', deep, .70)); H = math_('MULTIPLY_ADD', core, -.55, math_('MULTIPLY_ADD', halo, .25, H))
    if terre:                                                                      # dust of the ground: thick on the feet, gone at the belt
        xz = N('ShaderNodeSeparateXYZ'); L(tc, xz.inputs[0]); sale = math_('MULTIPLY', rng(math_('MULTIPLY_ADD', math_('SUBTRACT', noise(tc, 9, 5, .65).outputs[0], .5), .9, xz.outputs[2]), .52, -.12), terre); col = mix(col, srgb('#6d5c4d'), sale)
    L(col, bs.inputs['Base Color'])
    r = math_('MULTIPLY_ADD', math_('SUBTRACT', sx.outputs[1], .5), rvar*1.6, rough); r = math_('MULTIPLY_ADD', math_('SUBTRACT', fine, .5), rvar*1.4, r)
    if isinstance(us, S): r = math_('MULTIPLY_ADD', us, -.12, r)
    if isinstance(crev, S): r = math_('MULTIPLY_ADD', math_('SUBTRACT', 1., crev), .18, r)
    mt = metal
    if terre: r = math_('MULTIPLY_ADD', sale, .30, r)
    if terre and metal: mt = math_('MULTIPLY', metal, math_('SUBTRACT', 1., sale))
    if wear is not None and metal < .1 and edge is not None: mt = math_('MULTIPLY', cf, .45); r = math_('MULTIPLY_ADD', cf, -.08, r)
    n = N('ShaderNodeClamp'); L(r, n.inputs[0]); n.inputs[1].default_value = .12; n.inputs[2].default_value = .97; L(n.outputs[0], bs.inputs['Roughness']); put(mt, bs.inputs['Metallic'])
    h = N('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; h.name = 'HAUTEUR'; h.inputs[1].default_value = .5; h.inputs[2].default_value = .5; h.use_clamp = True; put(H, h.inputs[0])
    if emit: L(col, bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = emit
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = .006; L(h.outputs[0], bp.inputs['Height']); L(bp.outputs[0], bs.inputs['Normal'])
    if base is None or name in ('M_Pants', 'M_Toe'): fa = N('ShaderNodeAttribute'); fa.attribute_name = 'FN'; L(fa.outputs['Vector'], bp.inputs['Normal'])
    m.diffuse_color = (*(ref if base is None else base), 1)
    return m

def noise_mix(N, L, tc, n):
    a = N('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; L(n.outputs[1], a.inputs[0]); a.inputs[1].default_value = (.012,)*3; L(tc, a.inputs[2]); return a.outputs[0]

def materials():
    s = srgb; M = material
    M('M_Skin', None, s('#c9b355'), .24, .004, rough=.55, var=.13, scale=17, brush=.45, dark=s('#352b0c'), dark_amt=.62, spec=.30, ao=.05, scars=True, tint=(s('#7e8a34'), 5.5, .30), rvar=.10, bump=.5)
    M('M_Nail', s('#343a2c'), s('#8f9a72'), .7, .003, rough=.32, var=.22, scale=40, stretch=(1,1,.3))
    M('M_Eye', s('#ecc682'), rough=.22, var=.04, ao=.012, dark=s('#5a3410'), emit=.12, rvar=0, bump=0)
    M('M_Iris', s('#e89520'), rough=.18, var=.18, scale=160, ao=0, emit=.22, rvar=0, bump=0)
    M('M_Pupil', s('#120a08'), rough=.12, var=0, ao=0, rvar=0, bump=0)
    M('M_Ivory', s('#dcc0a0'), s('#fff0dc'), .45, .003, rough=.38, var=.12, scale=30, stretch=(1,1,.35), dark=s('#7d4c34'), dark_amt=.85, ao=.025, tint=(s('#b98d62'), 26, .45))
    M('M_Hair', s('#2c2329'), s('#7a656f'), .60, .004, rough=.52, var=.26, scale=16, stretch=(1,1,.35), dark=s('#0e0a10'), spec=.30, tint=(s('#443341'), 7, .55), rvar=.16)
    M('M_Red', s('#7f211c'), s('#b04a3a'), .26, .004, rough=.78, var=.17, scale=13, stretch=(1,1,.5), dark=s('#2f0d0d'), spec=.15, tint=(s('#6d1820'), 6, .50), grain=('cloth', 210, .10, .5), terre=0.4)
    M('M_RedDark', s('#561d1b'), s('#7a332a'), .24, .005, rough=.82, var=.16, scale=13, stretch=(1,1,.5), dark=s('#1e0909'), spec=.12, tint=(s('#401421'), 6, .5), grain=('cloth', 210, .10, .5))
    M('M_Lacquer', s('#86241c'), s('#b8604a'), .50, .004, rough=.54, var=.20, scale=11, brush=.8, dark=s('#2c0d0c'), spec=.45, tint=(s('#651722'), 5, .55), wear=(s('#6f5149'), .90), scratch=.40, rvar=.16)
    M('M_Steel', s('#a39a9b'), s('#eadccf'), .95, .010, rough=.34, metal=.88, var=.15, scale=11, brush=.7, dark=s('#3d3036'), spec=.5, tint=(s('#a8917f'), 6, .60), grain=('brushed', 120, .11, .35), scratch=.40, rvar=.20)
    M('M_SteelDark', s('#7d7276'), s('#bda8a4'), .8, .006, rough=.42, metal=.82, var=.26, scale=13, stretch=(1,1,.55), dark=s('#221a20'), spec=.4, tint=(s('#7a655f'), 6, .5), grain=('brushed', 110, .12, .35), scratch=.30, rvar=.18)
    M('M_Gold', s('#c18a38'), s('#ffdc9a'), .95, .006, rough=.30, metal=.90, var=.12, scale=10, dark=s('#3d1f0e'), spec=.5, tint=(s('#c08a3a'), 5, .55), grain=('brushed', 90, .07, .25), scratch=.35, rvar=.14)
    M('M_Bronze', s('#ab7040'), s('#e6a869'), .80, .005, rough=.48, metal=.80, var=.17, scale=12, dark=s('#331909'), tint=(s('#744426'), 6, .5), grain=('brushed', 100, .08, .3), scratch=.40, rvar=.16, terre=0.25)
    M('M_Tan', s('#80604f'), s('#d3a887'), .50, .006, rough=.76, var=.18, scale=11, dark=s('#33221b'), spec=.2, tint=(s('#654a40'), 5, .55), grain=('leather', 85, 0.05, 0.3), scratch=.15, terre=0.45)
    M('M_Hide', s('#98765f'), s('#e3bf9d'), .48, .006, rough=.82, var=.22, scale=14, dark=s('#3d2922'), spec=.15, tint=(s('#765745'), 6, .60), grain=('leather', 60, 0.06, 0.35), scratch=.25, terre=0.55)
    M('M_Bone', s('#93827a'), s('#f1dcc6'), .90, .009, rough=.52, metal=.22, var=.17, scale=10, dark=s('#392c2a'), spec=.35, tint=(s('#75636a'), 5, .55), grain=('brushed', 80, .08, .35), scratch=.35, rvar=.18, terre=0.5)
    M('M_Leather', s('#46302c'), s('#8d6650'), .42, .005, rough=.64, var=.20, scale=11, dark=s('#160d0d'), spec=.28, tint=(s('#362632'), 5, .5), grain=('leather', 90, 0.07, 0.4), scratch=.18, rvar=.14)
    M('M_LeatherWarm', s('#613c2b'), s('#a87755'), .45, .005, rough=.58, var=.18, scale=12, dark=s('#200f0b'), spec=.28, tint=(s('#4a2c26'), 6, .5), grain=('leather', 90, 0.07, 0.4), scratch=.18, rvar=.14)
    M('M_Plate', s('#4e3b38'), s('#a68d80'), .65, .006, rough=.56, metal=.10, var=.20, scale=9, dark=s('#1a1216'), tint=(s('#5f4a43'), 5, .55), grain=('brushed', 90, .11, .35), scratch=.25, rvar=.18)
    M('M_Pants', s('#352b36'), s('#5f4f5b'), .25, .010, rough=.90, var=.17, scale=9, dark=s('#120c12'), spec=.12, tint=(s('#443648'), 4.5, .55), grain=('cloth', 170, .10, .5), terre=0.45)
    M('M_Boot', s('#46342f'), s('#8a6b57'), .40, .005, rough=.70, var=.2, scale=13, dark=s('#160d0d'), tint=(s('#362a2c'), 6, .5), grain=('leather', 80, 0.07, 0.4), scratch=.25, terre=0.6)
    M('M_Toe', s('#6b4b2e'), s('#dbab70'), .85, .006, rough=.46, metal=.15, var=.2, scale=13, dark=s('#21140b'), tint=(s('#523824'), 7, .5), scratch=.45, rvar=.18, terre=0.45)
    M('M_Bead', s('#55302a'), s('#95604c'), .30, .004, rough=.42, var=.16, scale=13, dark=s('#1a0b0a'), spec=.50, tint=(s('#3f2226'), 8, .5), grain=('wood', 105, .20, .5), rvar=.12)
    M('M_Blade', s('#57525b'), s('#c9c0c4'), .8, .003, rough=.36, metal=.92, var=.13, scale=4, dark=s('#2a242c'), spec=.6, tint=(s('#4a4347'), 2.2, .6), grain=('brushed', 75, .12, .3), scratch=.45, rvar=.18)
    M('M_BladeEdge', s('#6a646b'), s('#d8cfcc'), .8, .003, rough=.28, metal=.92, var=.09, scale=4, dark=s('#6f6468'), spec=.6, tint=(s('#80766f'), 2.0, .6), grain=('brushed', 95, .09, .3), scratch=.40, rvar=.14)
    M('M_BladeLine', s('#fbf0e6'), rough=.3, metal=.3, var=.02, ao=0, emit=.10, bump=0, rvar=0)
    M('M_Cream', s('#ab8166'), s('#d9b993'), .30, .005, rough=.84, var=.18, scale=14, dark=s('#42271e'), spec=.12, tint=(s('#8a6450'), 6, .55), grain=('cloth', 190, .11, .5), terre=0.4)
    M('M_Banner', s('#8c241d'), s('#b04a3a'), .22, .005, rough=.80, var=.17, scale=13, stretch=(1,1,.5), dark=s('#2f0d0d'), spec=.12, image=banner(), grain=('cloth', 210, .10, .5), terre=0.35)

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
PERSP = {'jambes': ((0,-.05,.42), -25, 6, 4, 130, (1000,900)), 'taille': ((0,-.1,1.10), -25, 4, 4, 130, (1000,900)), 'dos': ((-.05,0,1.05), 160, 4, 4, 110, (1000,900)), 'epaule': ((-.35,0,1.72), -40, 12, 4, 160, (1000,900)), 'cote': ((0,.15,1.95), 90, 2, 5, 110, (1000,900)), 'brasg': ((.62,0,1.22), 50, 6, 4, 190, (1000,900)), 'hautdos': ((0,.1,1.9), 190, 8, 5, 130, (1000,900)), 'manche': ((-.74,.36,1.14), -60, 10, 4, 170, (1100,900)), 'garde': ((-.62,-.18,.76), -60, 10, 4, 190, (1100,900)), 'zl': ((0,-.1,.75), -18, 0, 4, 100, (1000,900)), 'zt': ((0,-.1,1.66), 14, 0, 4, 120, (1000,900)), 'zb': ((0,.1,1.66), 180, 0, 4, 120, (1000,900)), 'zf': ((0,-.06,2.05), 0, -4, 1.4, 100, (900,900)), 'zq': ((-.02,-.05,2.05), -40, -18, 1.4, 100, (900,900)), 'hero': ((-.03,.0,1.135), -23, -17, 2.80, 34, (1080,1500)), 'face': ((-.052,-.045,2.050), -36, -19, 2.30, 160, (1149,1190))}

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
