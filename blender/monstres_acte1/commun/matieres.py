"""Materials shared by the monsters, and their baking. Colour C of the vertices: r dirt, g along, b glow, a shade of the piece."""
import bpy, os as os_, math
TEX = os_.path.join(os_.path.dirname(os_.path.abspath(__file__)), 'tex', '')
CYAN = (.10, .95, .78)                                                          # eyes and heart only, same as Solide.shader

class Arbre:
    """Short way to write a node tree: every method returns a socket."""
    def __init__(s, nom): s.m = bpy.data.materials.new(nom); s.m.use_nodes = True; s.N, s.L = s.m.node_tree.nodes, s.m.node_tree.links; s.p = next(n for n in s.N if n.type == 'BSDF_PRINCIPLED')
    def met(s, prise, v):
        if hasattr(v, 'links'): s.L.new(v, prise)
        else: prise.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and len(prise.default_value) == 4 else v
    def n(s, type_, sortie=0, **k):
        x = s.N.new('ShaderNode' + type_)
        for a, b in k.items():
            if a.startswith('_'): s.met(x.inputs[int(a[1:]) if a[1:].isdigit() else a[1:]], b)
            else: setattr(x, a, b)
        return x.outputs[sortie]
    def ma(s, op, a, b=0.): return s.n('Math', operation=op, _0=a, _1=b)
    def mul(s, a, b): return s.ma('MULTIPLY', a, b)
    def add(s, a, b): return s.ma('ADD', a, b)
    def passe(s, v, a, b, c=0., d=1.): return s.n('MapRange', interpolation_type='SMOOTHSTEP', _0=v, _1=a, _2=b, _3=c, _4=d)
    def mel(s, f, a, b, mode='MIX'): return s.n('Mix', 2, data_type='RGBA', blend_type=mode, _0=f, _6=a, _7=b)
    def rampe(s, v, *pas):
        x = s.N.new('ShaderNodeValToRGB'); E = x.color_ramp.elements; s.L.new(v, x.inputs[0])
        while len(E) < len(pas): E.new(.5)
        for e, (p, c) in zip(E, pas): e.position = p; e.color = (*c, 1)
        return x.outputs[0]
    def image(s, f, uv, brut=True): x = s.N.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(TEX + f, check_existing=True); x.image.colorspace_settings.name = 'Non-Color' if brut else 'sRGB'; s.L.new(uv, x.inputs[0]); return x.outputs[0]
    def bruit(s, v, e, d=4, sortie=0, **k): return s.n('TexNoise', sortie, _Vector=v, _Scale=e, _Detail=d, **k)
    def etire(s, v, e): return s.n('Mapping', _0=v, _3=e)
    def fin(s, coul, rug, normale=None, eclat=None, force=None):
        s.met(s.p.inputs['Base Color'], coul); s.met(s.p.inputs['Roughness'], rug); s.p.inputs['Specular IOR Level'].default_value = .4
        if normale is not None: s.met(s.p.inputs['Normal'], normale)
        s.p.inputs['Emission Color'].default_value = (*(eclat or CYAN), 1); s.met(s.p.inputs['Emission Strength'], force if force is not None else 0.); return s.m

def commun(a, arete=.0045):
    """dirt, along, glow, shade; hollows; worn edges; uv; rounded normal."""
    c = a.N.new('ShaderNodeVertexColor'); c.layer_name = 'C'; s = a.N.new('ShaderNodeSeparateColor'); a.L.new(c.outputs[0], s.inputs[0]); ao = a.N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .055; ao.samples = 8; creux = a.ma('POWER', ao.outputs[1], 1.35)
    b = a.N.new('ShaderNodeBevel'); b.samples = 6; b.inputs[0].default_value = arete; g = a.N.new('ShaderNodeNewGeometry'); d = a.n('VectorMath', 1, operation='DOT_PRODUCT', _0=b.outputs[0], _1=g.outputs['Normal']); use = a.mul(a.passe(a.ma('SUBTRACT', 1., d), .03, .20), a.passe(ao.outputs[1], .35, .75)); uv = a.N.new('ShaderNodeTexCoord').outputs['UV']
    return s.outputs[0], s.outputs[1], s.outputs[2], c.outputs[1], creux, use, uv, b.outputs[0]

def bois(nom, fonce, moyen, clair, bord, force, rug=.62, mousse=.55):
    """Split wood: scanned grain, long black cracks along the fibre, paler worn edges, a little moss where it faces the sky."""
    a = Arbre(nom); sale, lon, lu, ton, creux, use, uv, arr = commun(a); d = a.image('rough_wood_diff.jpg', uv); h = a.image('rough_wood_disp.jpg', uv); f = a.bruit(a.etire(uv, (52, 2.4, 1)), 1., 6, _Distortion=.5); g = a.bruit(uv, 2.6, 3)
    fin = a.bruit(a.etire(uv, (90, 5, 1)), 1., 4); v = a.add(a.add(a.mul(a.ma('SUBTRACT', d, .22), 1.6), a.mul(a.ma('SUBTRACT', f, .5), 1.5)), a.add(a.mul(a.ma('SUBTRACT', ton, .5), .42), a.add(a.mul(a.ma('SUBTRACT', g, .5), .7), a.mul(a.ma('SUBTRACT', fin, .5), .9)))); col = a.rampe(a.add(v, .5), (.12, fonce), (.50, moyen), (.98, clair)); fente = a.passe(f, .36, .47); col = a.mel(1., col, a.rampe(fente, (0, (.11, .09, .085)), (1, (1, 1, 1))), 'MULTIPLY')
    col = a.mel(a.mul(use, .75), col, bord); col = a.mel(a.mul(sale, .55), col, (.25, .22, .21), 'MULTIPLY'); z = a.n('SeparateXYZ', 2, _0=a.N.new('ShaderNodeNewGeometry').outputs['Normal']); mo = a.mul(a.passe(a.add(a.mul(z, .30), a.bruit(a.N.new('ShaderNodeTexCoord').outputs['Object'], 9, 5)), .66, .84), mousse); col = a.mel(mo, col, (.070, .072, .020)); col = a.mel(.96, col, creux, 'MULTIPLY')
    n = a.n('NormalMap', _0=force, _1=a.image('rough_wood_nor_gl.jpg', uv)); n = a.n('Bump', _0=1., _1=.016, _Height=a.add(a.add(a.mul(h, .9), a.mul(fente, .75)), a.add(a.mul(f, .45), a.mul(fin, .30))), _Normal=n); mix = a.N.new('ShaderNodeMix'); mix.data_type = 'VECTOR'; mix.inputs[0].default_value = .5; a.L.new(n, mix.inputs[4]); a.L.new(arr, mix.inputs[5])
    return a.fin(col, rug, a.n('VectorMath', operation='NORMALIZE', _0=mix.outputs[1]), force=a.mul(a.mul(lu, a.passe(f, .52, .36)), 1.6))
def os(nom, clair, moyen, fonce, bord, rug=.48, trous=1., fissures=1., grain=1.):
    """Bone and claw: long streaks, cracks that split it into tiles, small dark holes, brown in the hollows, ivory on the edges."""
    a = Arbre(nom); sale, lon, lu, ton, creux, use, uv, arr = commun(a); s = a.bruit(a.etire(uv, (17, 5.5, 1)), 1., 8, _Roughness=.72, _Distortion=.5); t = a.bruit(uv, 7.5, 7, _Roughness=.65); tc = a.bruit(uv, 6, 3, 1)
    v = a.add(a.add(a.mul(sale, .62), a.mul(a.ma('SUBTRACT', s, .47), 1.15 * grain)), a.add(a.mul(a.ma('SUBTRACT', t, .5), 1.7), a.mul(a.ma('SUBTRACT', ton, .5), .26))); col = a.rampe(a.add(v, .19), (.05, clair), (.42, moyen), (.95, fonce))
    q = a.mel(.10, a.etire(uv, (7.5, 5.0, 1)), tc, 'ADD'); vo = a.n('TexVoronoi', 0, feature='DISTANCE_TO_EDGE', _Vector=q, _Scale=1.); ou = a.passe(a.bruit(uv, 3.1, 2), .42, .58); fi = a.ma('MAXIMUM', a.passe(vo, .003, .020), a.ma('SUBTRACT', 1., a.mul(ou, fissures))); col = a.mel(1., col, a.rampe(fi, (0, (.10, .075, .06)), (1, (1, 1, 1))), 'MULTIPLY')
    pt = a.n('TexVoronoi', 0, _Vector=uv, _Scale=11.); pc = a.n('TexVoronoi', 1, _Vector=uv, _Scale=11.); tr = a.ma('MAXIMUM', a.passe(pt, .07, .13), a.ma('SUBTRACT', 1., a.mul(a.passe(a.n('SeparateColor', _0=pc), .74, .78), trous))); col = a.mel(1., col, a.rampe(tr, (0, (.05, .04, .035)), (1, (1, 1, 1))), 'MULTIPLY')
    col = a.mel(a.mul(use, .8), col, bord); col = a.mel(.96, col, creux, 'MULTIPLY'); n = a.n('Bump', _0=.9, _1=.0075 if nom == 'OS' else .0025, _Height=a.add(a.add(a.mul(s, .70), a.mul(fi, .8)), a.add(a.mul(tr, .9), a.mul(t, .7))), _Normal=arr); return a.fin(col, rug, n, force=a.mul(lu, 1.))

def materiaux(noms):
    """The dictionary needed by formes.maillage. Colours are linear, measured on the mock-ups and tuned with voir.py; cuire takes off the 1.35 that Solide.shader adds."""
    o = {}
    o['BOIS'] = bois('BOIS', (.0085, .0040, .0026), (.088, .041, .022), (.265, .148, .084), (.42, .285, .18), 1.8)
    o['CHARBON'] = bois('CHARBON', (.0030, .0026, .0030), (.0190, .0150, .0158), (.072, .060, .060), (.19, .160, .150), 1.8, .52, .35)
    o['SOMBRE'] = bois('SOMBRE', (.003, .002, .002), (.010, .006, .005), (.028, .017, .012), (.03, .02, .015), .8, .8, 0.)
    o['OS'] = os('OS', (.50, .400, .285), (.255, .183, .120), (.034, .021, .013), (.76, .66, .51)); o['GRIFFE'] = os('GRIFFE', (.060, .048, .044), (.020, .015, .015), (.005, .004, .004), (.20, .17, .16), .26, 0., .0, 1.4)
    a = Arbre('MOUSSE'); sale, lon, lu, ton, creux, use, uv, arr = commun(a); b = a.bruit(uv, 30, 5); o['MOUSSE'] = a.fin(a.mel(.95, a.rampe(a.add(b, a.mul(a.ma('SUBTRACT', ton, .5), .5)), (.25, (.012, .010, .006)), (.55, (.045, .034, .017)), (.85, (.105, .095, .032))), creux, 'MULTIPLY'), .95, a.n('Bump', _0=.8, _1=.004, _Height=b))
    a = Arbre('OEIL'); uv = a.N.new('ShaderNodeTexCoord').outputs['UV']; x = a.n('SeparateXYZ', 0, _0=uv); y = a.n('SeparateXYZ', 1, _0=uv); fente = a.ma('SQRT', a.add(a.ma('POWER', a.mul(x, 4.0), 2.), a.ma('POWER', a.mul(y, 1.25), 2.))); r = a.ma('SQRT', a.add(a.mul(x, x), a.mul(y, y))); f = a.add(a.passe(fente, .95, .55, 0., 34.), a.passe(r, 1.05, .1, 0., .25)); o['OEIL'] = a.fin((.004, .016, .020), .12, force=f)      # slit pupil of light in a dark ball: its uv are the plane of the eye, -1 to 1
    a = Arbre('COEUR'); c = a.N.new('ShaderNodeVertexColor'); c.layer_name = 'C'; lu = a.n('SeparateColor', 2, _0=c.outputs[0]); p = a.N.new('ShaderNodeTexCoord').outputs['Object']; vo = a.n('TexVoronoi', 0, feature='DISTANCE_TO_EDGE', _Vector=a.mel(.09, p, a.bruit(p, 16, 4, 1), 'ADD'), _Scale=13.); v = a.passe(vo, .02, .22); b = a.ma('POWER', a.passe(a.bruit(p, 15, 5, _Distortion=.8), .36, .70, .06, 1.), 1.5); o['COEUR'] = a.fin(a.mel(v, (.001, .004, .004), (.02, .13, .12)), .5, force=a.mul(a.mul(a.mul(v, b), lu), 4.5))      # torn membranes lit from inside
    for n, m in o.items(): m['couche'] = n
    return {n: o[n] for n in noms}

def cuire(o, prefixe, dossier, N, spp=16):
    """Colour, normal, mask (red smoothness, green glow as a square root, 1 = 40) on the ATLAS uv, read by Solide.shader."""
    S = bpy.context.scene; S.render.engine = 'CYCLES'; P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'METAL'; P.get_devices(); [setattr(z, 'use', z.type != 'CPU') for z in P.devices]; S.cycles.device = 'GPU'; S.cycles.use_denoising = False; S.cycles.use_adaptive_sampling = False
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.uv_layers['ATLAS'].active = True; o.data.uv_layers['UV'].active_render = True; info = []
    for m in o.data.materials: A = m.node_tree.nodes; t = A.new('ShaderNodeTexImage'); [setattr(n, 'select', False) for n in A]; t.select = True; A.active = t; info.append((m.node_tree, next(n for n in A if n.type == 'BSDF_PRINCIPLED'), next(n for n in A if n.type == 'OUTPUT_MATERIAL'), t, A.new('ShaderNodeEmission')))
    def passe(nom, srgb, n, genre, regler):
        im = bpy.data.images.new(nom, N, N, alpha=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; S.cycles.samples = n
        for nt, b, s, t, e in info: t.image = im; regler(nt, b, s, e)
        bpy.ops.object.bake(type=genre, margin=8, margin_type='EXTEND', use_clear=True); im.filepath_raw = os_.path.join(dossier, nom + '.png'); im.file_format = 'PNG'; im.save(); print('CUIT', nom, flush=True)
    def suivre(nt, x, y): nt.links.new(x.links[0].from_socket, y) if x.links else setattr(y, 'default_value', x.default_value)
    passe(f'T_{prefixe}_Normale', False, spp, 'NORMAL', lambda nt, b, s, e: None)
    def couleur(nt, b, s, e): suivre(nt, b.inputs['Base Color'], e.inputs[0]); nt.links.new(e.outputs[0], s.inputs[0]); e.inputs[1].default_value = 1 / 1.35      # Solide.shader brightens the colour by 1.35: taken off here, so that the game shows what was tuned
    def masque(nt, b, s, e):
        c = nt.nodes.new('ShaderNodeCombineColor'); d = nt.nodes.new('ShaderNodeMath'); d.operation = 'DIVIDE'; q = nt.nodes.new('ShaderNodeMath'); q.operation = 'SQRT'; suivre(nt, b.inputs['Emission Strength'], d.inputs[0]); d.inputs[1].default_value = 40; nt.links.new(d.outputs[0], q.inputs[0])
        c.inputs[0].default_value = 1 - b.inputs['Roughness'].default_value; nt.links.new(q.outputs[0], c.inputs[1]); [nt.links.remove(l) for l in list(e.inputs[0].links)]; nt.links.new(c.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1
    passe(f'T_{prefixe}_Couleur', True, spp * 2, 'EMIT', couleur); passe(f'T_{prefixe}_Masque', False, 2, 'EMIT', masque)
