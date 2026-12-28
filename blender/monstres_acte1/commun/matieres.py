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

def bois(nom, fonce, moyen, clair, bord, force, rug=.62, mousse=.55, eau=0., strie=1., seuil=.66, touffes=(), fentes=1., plaques=0.):
    """Fibrous bark: strands of fibre side by side, each with its own tone and height, a groove between them, long black splits, darker towards the frayed end, a little moss where it faces the sky. force: depth of the fibre. eau: how much of it is soaked, darker and shining, with sludge in the hollows; strie: contrast from one strand of fibre to the next; seuil: the lower, the more moss, .46 all around and not only on top; fentes: how black the splits are; plaques: how much the bark is broken across into scales."""
    a = Arbre(nom); sale, lon, lu, ton, creux, use, uv, arr = commun(a); d = a.image('rough_wood_diff.jpg', uv); h = a.image('rough_wood_disp.jpg', uv); g = a.bruit(uv, 2.6, 3)
    q = a.mel(.75 if strie == 1. else 1., a.etire(uv, (86, 4.4, 1) if strie == 1. else (36, 5.2, 1)), a.bruit(uv, 7, 3, 1), 'ADD'); brin = a.n('SeparateColor', 0, _0=a.n('TexVoronoi', 1, _Vector=q, _Scale=1.)); sillon = a.passe(a.n('TexVoronoi', 0, feature='DISTANCE_TO_EDGE', _Vector=q, _Scale=1.), .01, .20)       # strands 6 mm wide, 12 cm long
    fente = a.passe(a.bruit(a.etire(uv, (44, 1.7, 1) if strie == 1. else (24, 1.6, 1)), 1., 4, _Distortion=.6), .365, .405); fin = a.bruit(a.etire(uv, (170, 7, 1) if strie == 1. else (70, 5, 1)), 1., 3)
    c = lambda x, k, m=.5: a.mul(a.ma('SUBTRACT', x, m), k)
    v = a.add(a.add(c(d, 1.1, .22), c(brin, 1.05 * strie)), a.add(a.add(c(ton, .85), c(g, .8)), c(fin, 1.2))); col = a.rampe(a.add(v, .5), (.10, fonce), (.50, moyen), (.98, clair)); col = a.mel(1., col, a.rampe(sillon, (0, (.38, .34, .33) if strie == 1. else (.62, .59, .58)), (1, (1, 1, 1))), 'MULTIPLY'); col = a.mel(fentes, col, a.rampe(fente, (0, (.05, .04, .04)), (1, (1, 1, 1))), 'MULTIPLY')
    if plaques: ec = a.passe(a.n('TexVoronoi', 0, feature='DISTANCE_TO_EDGE', _Vector=a.mel(.12, a.etire(uv, (15, 4.2, 1)), a.bruit(uv, 9, 4, 1), 'ADD'), _Scale=1.), .015, .11); ec = a.ma('MAXIMUM', ec, a.passe(a.bruit(uv, 5, 2), .60, .48)); col = a.mel(plaques, col, a.rampe(ec, (0, (.16, .14, .13)), (1, (1, 1, 1))), 'MULTIPLY'); g = a.add(a.mul(g, .6), a.mul(ec, .4)); sillon = a.mul(sillon, a.add(a.mul(ec, .6), .4))
    col = a.mel(a.mul(a.mul(use, .8), sillon), col, bord); col = a.mel(a.mul(a.passe(lon, .55, 1.), .62), col, (.16, .14, .14), 'MULTIPLY'); col = a.mel(a.mul(sale, .55), col, (.25, .22, .21), 'MULTIPLY')
    z = a.n('SeparateXYZ', 2, _0=a.N.new('ShaderNodeNewGeometry').outputs['Normal']); mo = a.mul(a.passe(a.add(a.mul(z, .30), a.bruit(a.N.new('ShaderNodeTexCoord').outputs['Object'], 9, 5)), seuil, seuil + .18), mousse); col = a.mel(mo, col, (.070, .072, .020) if strie == 1. else (.054, .053, .015)); col = a.mel(.96, col, creux, 'MULTIPLY')
    n = a.n('Bump', _0=1., _1=.0105 * force, _Height=a.add(a.add(a.mul(sillon, .42), a.mul(brin, .30)), a.add(a.mul(fente, .85), a.add(a.mul(fin, .22), a.mul(h, .35)))), _Normal=arr)
    if eau: col, rug, n = trempe(a, col, rug, n, creux, uv, eau)
    if touffes: col, rug, n = moussu(a, col, rug, n, creux, touffes)
    return a.fin(col, rug, n, force=a.mul(a.mul(lu, a.ma('SUBTRACT', 1., fente)), 1.6))
def trempe(a, col, rug, n, creux, uv, eau, sec=1., boue=0.):
    """Water and sludge over a matter: sludge fills the hollows and lies in patches where it faces the sky, a film of water shines around it and darkens what it covers. Returns colour, roughness, normal."""
    p = a.N.new('ShaderNodeTexCoord').outputs['Object']; z = a.n('SeparateXYZ', 2, _0=a.N.new('ShaderNodeNewGeometry').outputs['Normal']); b = a.bruit(p, 6.5, 5, _Roughness=.62); film = a.passe(a.add(b, a.mul(z, .10)), .56 - .22 * eau, .66 - .22 * eau)
    vase = a.passe(a.add(a.add(a.mul(a.ma('SUBTRACT', 1., creux), .34), a.bruit(p, 11, 6, _Distortion=.8)), a.mul(z, .08)), .74 - .14 * eau - boue, .80 - .14 * eau - boue); vert = a.passe(a.bruit(p, 5, 3), .50, .66)
    col = a.mel(film, col, (.62 * sec, .58 * sec, .56 * sec), 'MULTIPLY'); col = a.mel(a.mul(vase, .92), col, a.mel(vert, (.0070, .0056, .0044), (.019, .0175, .0050))); g = a.bruit(uv, 60, 3); perle = a.passe(a.bruit(p, 95, 2), .52, .70)
    rug = a.add(a.mul(a.ma('SUBTRACT', 1., film), rug), a.mul(film, a.add(.19, a.mul(g, .24)))); rug = a.n('Mix', 0, data_type='FLOAT', _0=vase, _2=rug, _3=.20); return col, rug, a.n('Bump', _0=.7, _1=.004, _Height=a.add(vase, a.mul(a.mul(film, perle), .45)), _Normal=n)
def recue(a, sources, arr):
    """Light that a surface receives from small lamps [(point, reach, strength)], pixel by pixel: it fades with the distance and stops where the surface turns away. The rest pose is the pose of the baking."""
    g = a.N.new('ShaderNodeNewGeometry'); s = 0.
    for p, l, k in sources: v = a.n('VectorMath', 0, operation='SUBTRACT', _0=tuple(p), _1=g.outputs['Position']); d = a.n('VectorMath', 1, operation='LENGTH', _0=v); f = a.passe(a.n('VectorMath', 1, operation='DOT_PRODUCT', _0=a.n('VectorMath', 0, operation='NORMALIZE', _0=v), _1=arr), -.15, .75); s = a.add(a.mul(a.mul(f, k), a.ma('EXPONENT', a.mul(d, -1 / l))), s)
    return s
def os(nom, clair, moyen, fonce, bord, rug=.48, trous=1., fissures=1., grain=1., sources=(), eau=0., mousse=()):
    """Bone and claw: long streaks, cracks that split it into tiles, small dark holes, brown in the hollows, ivory on the edges. mousse: [(point, reach)], black crust and moss that eat the bone around these points."""
    a = Arbre(nom); sale, lon, lu, ton, creux, use, uv, arr = commun(a); s = a.bruit(a.etire(uv, (30, 3.6, 1)), 1., 8, _Roughness=.70, _Distortion=.35); t = a.bruit(uv, 5.5, 5, _Roughness=.55); tc = a.bruit(uv, 6, 3, 1)
    v = a.add(a.add(a.mul(sale, .62), a.mul(a.ma('SUBTRACT', s, .47), 1.9 * grain)), a.add(a.mul(a.ma('SUBTRACT', t, .5), 1.0), a.mul(a.ma('SUBTRACT', ton, .5), .26))); col = a.rampe(a.add(v, .19), (.05, clair), (.42, moyen), (.95, fonce))
    q = a.mel(.10, a.etire(uv, (7.5, 5.0, 1)), tc, 'ADD'); vo = a.n('TexVoronoi', 0, feature='DISTANCE_TO_EDGE', _Vector=q, _Scale=1.); ou = a.passe(a.bruit(uv, 3.1, 2), .40, .54); fi = a.ma('MAXIMUM', a.passe(vo, .003, .015), a.ma('SUBTRACT', 1., a.mul(ou, fissures))); col = a.mel(1., col, a.rampe(fi, (0, (.055, .040, .032)), (1, (1, 1, 1))), 'MULTIPLY')
    pt = a.n('TexVoronoi', 0, _Vector=uv, _Scale=11.); pc = a.n('TexVoronoi', 1, _Vector=uv, _Scale=11.); tr = a.ma('MAXIMUM', a.passe(pt, .07, .13), a.ma('SUBTRACT', 1., a.mul(a.passe(a.n('SeparateColor', _0=pc), .64, .68), trous))); col = a.mel(1., col, a.rampe(tr, (0, (.05, .04, .035)), (1, (1, 1, 1))), 'MULTIPLY')
    col = a.mel(a.mul(use, .8), col, bord); col = a.mel(.96, col, creux, 'MULTIPLY'); n = a.n('Bump', _0=.9, _1=.0075 if nom[:2] == 'OS' else .0025, _Height=a.add(a.add(a.mul(s, .70), a.mul(fi, .8)), a.add(a.mul(tr, .9), a.mul(t, .7))), _Normal=arr)
    if eau: col, rug, n = trempe(a, col, rug, n, creux, uv, eau, 1.25, .055)
    if mousse:
        p = a.N.new('ShaderNodeTexCoord').outputs['Object']; pres = 0.
        for m, l in mousse: pres = a.ma('MAXIMUM', pres, a.ma('SUBTRACT', 1., a.mul(a.n('VectorMath', 1, operation='DISTANCE', _0=p, _1=tuple(m)), 1 / l)))
        b = a.bruit(p, 42, 6, _Roughness=.66, _Distortion=.5); k = a.passe(a.add(a.add(a.mul(pres, .44), b), a.mul(a.ma('SUBTRACT', 1., creux), .22)), .65, .71); g = a.bruit(p, 160, 4); col = a.mel(k, col, a.mel(a.passe(a.bruit(p, 24, 3), .44, .60), (.0085, .0065, .0045), a.rampe(g, (.35, (.022, .021, .007)), (.70, (.115, .108, .030))))); rug = a.n('Mix', 0, data_type='FLOAT', _0=k, _2=rug, _3=.8); n = a.n('Bump', _0=1., _1=.006, _Height=a.mul(k, a.add(.5, a.mul(g, .8))), _Normal=n)
    return a.fin(col, rug, n, force=a.mul(a.add(lu, recue(a, sources, arr)), a.mul(a.add(a.mul(creux, .88), .12), a.add(a.mul(a.mul(fi, tr), .85), .15))) if sources else lu)

def moussu(a, col, rug, n, creux, touffes):
    """Moss that grows around some points [(place, reach)], over any matter. Returns colour, roughness, normal."""
    p = a.N.new('ShaderNodeTexCoord').outputs['Object']; pres = 0.
    for m, l in touffes: pres = a.ma('MAXIMUM', pres, a.ma('SUBTRACT', 1., a.mul(a.n('VectorMath', 1, operation='DISTANCE', _0=p, _1=tuple(m)), 1 / l)))
    b = a.bruit(p, 38, 6, _Roughness=.66, _Distortion=.5); k = a.passe(a.add(a.add(a.mul(pres, .50), b), a.mul(a.ma('SUBTRACT', 1., creux), .20)), .70, .78); g = a.add(a.mul(a.bruit(p, 210, 4, _Roughness=.7), .55), a.mul(a.bruit(p, 48, 3), .45)); col = a.mel(k, col, a.mel(.9, a.rampe(g, (.36, (.012, .011, .005)), (.50, (.052, .049, .018)), (.66, (.160, .152, .058))), creux, 'MULTIPLY')); rug = a.n('Mix', 0, data_type='FLOAT', _0=k, _2=rug, _3=.9); return col, rug, a.n('Bump', _0=1., _1=.006, _Height=a.mul(k, a.add(.5, a.mul(g, .8))), _Normal=n)
def acier(nom, fonce, moyen, clair, bord, rouille=.5, sources=(), touffes=()):
    """Old steel, never polished again: hammered bumps, dents, scratches, pits, cracks and small holes, brown rust in the hollows, bright worn edges, roughness by patches. No metalness: Solide.shader has none, the light comes from the colour, the edges and the roughness."""
    a = Arbre(nom); sale, lon, lu, ton, creux, use, uv, arr = commun(a, .0055); p = a.N.new('ShaderNodeTexCoord').outputs['Object']; c = lambda x, k, m=.5: a.mul(a.ma('SUBTRACT', x, m), k)
    d = a.image('Metal062C_Color.jpg', uv); r = a.image('Metal062C_Roughness.jpg', uv); q = a.image('Metal046B_Roughness.jpg', a.etire(uv, (1.7, 1.7, 1))); large = a.bruit(p, 7, 4, _Distortion=.6); fin = a.bruit(p, 85, 4, _Roughness=.65)
    marteau = a.n('TexVoronoi', 0, feature='SMOOTH_F1', _Vector=a.mel(.03, p, a.bruit(p, 14, 2, 1), 'ADD'), _Scale=24.); bosse = a.bruit(p, 15, 3, _Distortion=.4)
    v = a.add(a.add(c(d, .55, .62), c(large, 1.9)), a.add(a.add(c(ton, .42), c(fin, .75)), a.add(c(q, .9, .36), c(bosse, .5)))); col = a.rampe(a.add(v, .5), (.12, fonce), (.50, moyen), (.95, clair))
    # scratches: thin bright lines in two directions
    ray = a.ma('MAXIMUM', a.passe(a.bruit(a.n('Mapping', _0=uv, _2=(0, 0, .5), _3=(260, 5, 1)), 1., 2), .665, .70), a.passe(a.bruit(a.n('Mapping', _0=uv, _2=(0, 0, -.8), _3=(300, 7, 1)), 1., 2), .675, .71)); col = a.mel(a.mul(ray, .20), col, bord)
    # rust: brown, dull, in the hollows, around the rivets (a second, very short occlusion finds their foot) and in patches; never orange
    pied = a.N.new('ShaderNodeAmbientOcclusion'); pied.inputs['Distance'].default_value = .020; pied.samples = 8; tour = a.mul(a.passe(pied.outputs[1], .93, .60), a.passe(a.bruit(p, 26, 4), .36, .54))
    ro = a.mul(a.ma('MAXIMUM', a.passe(a.add(a.add(a.bruit(p, 9, 6, _Roughness=.68, _Distortion=.9), a.mul(a.ma('SUBTRACT', 1., creux), .34)), a.mul(sale, .10)), .575, .70), tour), rouille); col = a.mel(ro, col, a.rampe(fin, (.30, (.020, .0112, .0072)), (.55, (.066, .038, .0225)), (.80, (.132, .082, .050))))
    pique = a.passe(a.n('TexVoronoi', 0, _Vector=a.mel(.02, p, a.bruit(p, 60, 2, 1), 'ADD'), _Scale=95.), .10, .26); col = a.mel(1., col, a.rampe(pique, (0, (.30, .28, .27)), (1, (1, 1, 1))), 'MULTIPLY')
    # cracks, and holes with uneven edges
    t = a.mel(.10, p, a.bruit(p, 11, 5, 1, _Roughness=.7), 'ADD'); vo = a.n('TexVoronoi', 0, feature='DISTANCE_TO_EDGE', _Vector=t, _Scale=9.); fi = a.ma('MAXIMUM', a.passe(vo, .006, .020), a.passe(a.bruit(p, 6.3, 2), .63, .57)); t2 = a.mel(.035, p, a.bruit(p, 45, 3, 1), 'ADD'); tr = a.n('TexVoronoi', 0, _Vector=t2, _Scale=26.); tc = a.n('SeparateColor', _0=a.n('TexVoronoi', 1, _Vector=t2, _Scale=26.)); tr = a.ma('MAXIMUM', a.passe(tr, .13, .19), a.passe(tc, .80, .78)); trou = a.mul(fi, tr); bordt = a.mul(a.ma('SUBTRACT', 1., a.passe(a.n('TexVoronoi', 0, _Vector=t2, _Scale=26.), .20, .30)), a.passe(tc, .78, .80))
    col = a.mel(a.mul(bordt, .20), col, bord); col = a.mel(a.mul(use, .85), col, bord); col = a.mel(a.mul(sale, .35), col, (.42, .39, .37), 'MULTIPLY'); col = a.mel(.94, col, creux, 'MULTIPLY'); col = a.mel(1., col, a.rampe(trou, (0, (.020, .018, .017)), (1, (1, 1, 1))), 'MULTIPLY')
    rug = a.add(a.add(.27, a.mul(r, .22)), a.add(a.mul(large, .16), a.mul(fin, .10))); rug = a.n('Mix', 0, data_type='FLOAT', _0=ro, _2=rug, _3=.86); rug = a.n('Mix', 0, data_type='FLOAT', _0=trou, _2=1., _3=rug)
    n = a.n('Bump', _0=1., _1=.010, _Height=a.add(a.add(a.mul(marteau, .32), a.mul(bosse, .85)), a.add(a.add(a.mul(trou, .55), a.mul(pique, .05)), a.add(a.mul(fin, .10), a.mul(a.mul(ro, fin), .22)))), _Normal=arr)
    if touffes: col, rug, n = moussu(a, col, rug, n, creux, touffes)
    return a.fin(col, rug, n, force=a.mul(recue(a, sources, arr), a.mul(a.add(a.mul(creux, .8), .2), trou)) if sources else 0.)
def tissu(nom, fonce, moyen, clair):
    """Worn cloth: woven grain, long soft folds of dirt, stains, darker and full of holes towards its torn end."""
    a = Arbre(nom); sale, lon, lu, ton, creux, use, uv, arr = commun(a, .002); p = a.N.new('ShaderNodeTexCoord').outputs['Object']; c = lambda x, k, m=.5: a.mul(a.ma('SUBTRACT', x, m), k); d = a.image('Fabric066_Color.jpg', uv); r = a.image('Fabric066_Roughness.jpg', a.etire(uv, (.3, .3, 1)))
    trame = a.bruit(a.etire(uv, (150, 9, 1)), 1., 3); fil = a.bruit(a.etire(uv, (9, 130, 1)), 1., 3); tache = a.bruit(p, 13, 6, _Roughness=.72, _Distortion=1.1); pli = a.bruit(a.etire(uv, (8, .8, 1)), 1., 4, _Distortion=.5)
    v = a.add(a.add(c(d, 1.3, .32), c(tache, 3.4)), a.add(a.add(c(trame, .9), c(fil, .7)), a.add(c(ton, .8), c(pli, 1.5)))); v = a.ma('SUBTRACT', v, a.mul(a.passe(lon, .35, 1.), .24)); col = a.rampe(a.add(v, .56), (.10, fonce), (.50, moyen), (.95, clair)); col = a.mel(a.mul(a.passe(a.bruit(p, 6, 4), .52, .66), .45), col, (.62, .50, .40), 'MULTIPLY')
    t = a.mel(.05, uv, a.bruit(uv, 9, 5, 1, _Roughness=.75), 'ADD'); vo = a.n('TexVoronoi', 0, _Vector=t, _Scale=3.3); vc = a.n('SeparateColor', _0=a.n('TexVoronoi', 1, _Vector=t, _Scale=3.3)); trou = a.ma('MAXIMUM', a.passe(vo, .15, .20), a.passe(a.add(vc, a.mul(lon, .30)), .86, .84)); ourlet = a.ma('MAXIMUM', a.passe(vo, .19, .33), a.passe(a.add(vc, a.mul(lon, .30)), .86, .84))
    col = a.mel(a.mul(a.ma('SUBTRACT', 1., ourlet), .5), col, clair); col = a.mel(a.mul(use, .55), col, clair); col = a.mel(a.mul(sale, .35), col, (.45, .42, .40), 'MULTIPLY'); col = a.mel(.94, col, creux, 'MULTIPLY'); col = a.mel(1., col, a.rampe(trou, (0, (.030, .028, .028)), (1, (1, 1, 1))), 'MULTIPLY')
    return a.fin(col, a.add(.72, a.mul(r, .22)), a.n('Bump', _0=.9, _1=.0055, _Height=a.add(a.add(a.mul(trame, .22), a.mul(fil, .18)), a.add(a.mul(pli, .95), a.mul(trou, .35))), _Normal=arr))

def materiaux(noms, yeux=(), coeur=(0, 0, 0), foyer_=1., oeil='fente', large=.22, mousse=(), sources=None):
    """The dictionary needed by formes.maillage. yeux: points just in front of the pupils, they light the bone around; coeur: the middle of the heart, white hot there; foyer_: how far this heart shines, for a bigger creature; large: how little x counts in it, 1 for a round heart seen from the front; oeil: 'fente' for the slit of a beast, 'rond' for a drowned pupil; mousse: places of the wet skull eaten by moss, see os(). Colours are linear, measured on the mock-ups and tuned with voir.py; cuire takes off the 1.35 that Solide.shader adds."""
    o = {}
    o['BOIS'] = bois('BOIS', (.020, .0105, .0070), (.165, .080, .043), (.440, .255, .145), (.56, .39, .26), 1.)
    o['CHARBON'] = bois('CHARBON', (.0068, .0058, .0064), (.0360, .0295, .0305), (.128, .109, .108), (.27, .235, .225), 1., .52, .35)
    o['SOMBRE'] = bois('SOMBRE', (.003, .002, .002), (.010, .006, .005), (.028, .017, .012), (.03, .02, .015), .6, .8, 0.)
    o['OS'] = os('OS', (.50, .400, .285), (.255, .183, .120), (.034, .021, .013), (.76, .66, .51), sources=[(p, .021, 2.6) for p in yeux]); o['GRIFFE'] = os('GRIFFE', (.060, .048, .044), (.020, .015, .015), (.005, .004, .004), (.20, .17, .16), .26, 0., .0, 1.4)
    a = Arbre('MOUSSE'); sale, lon, lu, ton, creux, use, uv, arr = commun(a); b = a.bruit(uv, 30, 5); o['MOUSSE'] = a.fin(a.mel(.95, a.rampe(a.add(b, a.mul(a.ma('SUBTRACT', ton, .5), .5)), (.25, (.016, .013, .006)), (.55, (.052, .046, .015)), (.85, (.125, .115, .034))), creux, 'MULTIPLY'), .95, a.n('Bump', _0=.8, _1=.004, _Height=b))
    # dark ball; its uv are the plane of the eye, -1 to 1: a slit of white light, an iris of fibres that fades to a black rim
    a = Arbre('OEIL'); uv = a.N.new('ShaderNodeTexCoord').outputs['UV']; x = a.n('SeparateXYZ', 0, _0=uv); y = a.n('SeparateXYZ', 1, _0=uv); loin = a.ma('SQRT', a.add(a.mul(x, x), a.mul(y, y))); fente = a.add(a.ma('ABSOLUTE', a.mul(x, 4.6)), a.ma('POWER', a.ma('ABSOLUTE', a.mul(y, 1.55)), 1.5)); rayon = a.bruit(a.n('CombineXYZ', _0=a.mul(a.ma('ARCTAN2', y, x), 4.), _1=a.mul(loin, 1.4)), 1.6, 4)
    o['OEIL'] = a.fin((.003, .010, .013), .10, force=a.add(a.passe(fente, 1.0, .62, 0., 36.), a.mul(a.mul(a.ma('EXPONENT', a.mul(loin, -4.6)), 1.35), a.passe(rayon, .30, .68, .12, 1.))))
    if oeil == 'amande': f_ = a.passe(a.add(a.ma('ABSOLUTE', x), a.mul(a.ma('ABSOLUTE', y), .35)), .95, .30); o['OEIL'] = a.fin((.003, .012, .014), .12, force=a.add(a.mul(a.ma('POWER', f_, 1.8), 1.5), a.mul(a.ma('EXPONENT', a.mul(a.ma('POWER', a.mul(loin, 4.2), 2.), -1.)), 10.)))      # live embers behind the slit of a helmet
    if oeil == 'rond': o['OEIL'] = a.fin((.003, .012, .014), .07, force=a.add(a.passe(loin, .30, .12, 0., 34.), a.mul(a.mul(a.ma('EXPONENT', a.mul(loin, -3.8)), 2.4), a.passe(a.bruit(uv, 1.7, 4, _Distortion=.8), .30, .66, .25, 1.))))      # a white pupil that melts into dull cloudy light, as if under water
    # torn membranes lit from the middle: white hot there, almost black at the rim; x counts little, so that the hot spot shows on the flanks and not only deep inside
    a = Arbre('COEUR'); c = a.N.new('ShaderNodeVertexColor'); c.layer_name = 'C'; lu = a.n('SeparateColor', 2, _0=c.outputs[0]); p = a.N.new('ShaderNodeTexCoord').outputs['Object']; vo = a.n('TexVoronoi', 0, feature='DISTANCE_TO_EDGE', _Vector=a.mel(.09, p, a.bruit(p, 16, 4, 1), 'ADD'), _Scale=13.); v = a.passe(vo, .02, .22); b = a.ma('POWER', a.passe(a.bruit(p, 15, 5, _Distortion=.8), .42, .57, .07, 1.), 1.5)
    d = a.n('VectorMath', 1, operation='LENGTH', _0=a.n('VectorMath', 0, operation='MULTIPLY', _0=a.n('VectorMath', 0, operation='SUBTRACT', _0=p, _1=tuple(coeur)), _1=(large, 1, 1))); foyer = a.add(a.mul(a.ma('EXPONENT', a.mul(a.ma('POWER', a.mul(d, 1 / (.040 * foyer_)), 2.), -1.)), 38.), a.mul(a.ma('EXPONENT', a.mul(d, -1 / (.034 * foyer_))), 5.)); o['COEUR'] = a.fin(a.mel(v, (.001, .003, .003), (.008, .050, .045)), .5, force=a.mul(a.add(a.mul(v, .85), .15), a.mul(b, a.add(foyer, a.mul(lu, .35)))))
    # what comes out of the lake: the same wood soaked, rotten wood almost black, sludge, weed, bone under a film of water, drops
    o['TREMPE'] = bois('TREMPE', (.016, .0085, .0055), (.120, .060, .032), (.335, .200, .112), (.42, .29, .19), 1., .50, .30, eau=.50, strie=.5); o['POURRI'] = bois('POURRI', (.0062, .0048, .0042), (.0310, .0225, .0170), (.100, .074, .054), (.17, .20, .25), .62, .44, .60, eau=.85, strie=.5)
    o['VERDI'] = bois('VERDI', (.0072, .0062, .0030), (.045, .039, .0140), (.104, .088, .033), (.17, .20, .21), .85, .50, .85, eau=.60, strie=.5, seuil=.44)      # rotten wood under a skin of weed
    o['OSC'] = os('OSC', (.62, .50, .36), (.40, .30, .200), (.070, .046, .030), (.80, .70, .56), .50, fissures=.35, grain=1.1, eau=.45)      # ribs and hips: the palest bone, they must read against the dark of the chest
    o['OSM'] = os('OSM', (.50, .400, .285), (.250, .180, .118), (.030, .020, .013), (.74, .64, .50), .46, fissures=.35, grain=1.25, sources=[(p, .0130, 2.0) for p in yeux], eau=.80, mousse=mousse)
    a = Arbre('VASE'); sale, lon, lu, ton, creux, use, uv, arr = commun(a); d = a.image('brown_mud_03_diff.jpg', uv); h = a.image('brown_mud_03_disp.jpg', uv); r = a.image('brown_mud_03_rough.jpg', uv); b = a.bruit(uv, 7, 5, _Distortion=.6); f = a.bruit(uv, 34, 4)
    v = a.add(a.mul(d, 1.1), a.add(a.mul(b, .5), a.mul(a.ma('SUBTRACT', ton, .5), .35))); col = a.mel(.95, a.rampe(v, (.25, (.0040, .0033, .0028)), (.60, (.0115, .0090, .0065)), (1., (.050, .046, .018))), creux, 'MULTIPLY'); col = a.mel(a.mul(use, .7), col, (.13, .17, .22)); o['VASE'] = a.fin(col, a.add(a.mul(r, .18), a.mul(f, .20)), a.n('Bump', _0=.9, _1=.007, _Height=a.add(a.mul(h, .8), a.add(a.mul(b, .6), a.mul(f, .30))), _Normal=arr))
    a = Arbre('ALGUE'); sale, lon, lu, ton, creux, use, uv, arr = commun(a); fi = a.bruit(a.etire(uv, (60, 5, 1)), 1., 4, _Distortion=.5); b = a.bruit(uv, 9, 4)
    v = a.add(a.mul(fi, .75), a.add(a.mul(b, .45), a.mul(a.ma('SUBTRACT', ton, .5), .55))); col = a.mel(.92, a.rampe(v, (.30, (.0090, .0082, .0028)), (.60, (.0480, .0430, .0100)), (.95, (.115, .100, .030))), creux, 'MULTIPLY'); o['ALGUE'] = a.fin(col, a.add(.14, a.mul(b, .30)), a.n('Bump', _0=.9, _1=.004, _Height=a.add(a.mul(fi, .8), a.mul(b, .5)), _Normal=arr))
    a = Arbre('TROU'); o['TROU'] = a.fin((.0008, .0009, .0010), 1.); a.p.inputs['Specular IOR Level'].default_value = 0.      # nostril, bottom of a socket
    a = Arbre('EAU'); o['EAU'] = a.fin((.060, .085, .100), .05)
    # the dead of the battlefield: steel, dry roots, planks and beams of a shield, grey cloth, feathers of the arrows
    o['ACIER'] = acier('ACIER', (.0140, .0133, .0133), (.058, .0565, .0565), (.160, .159, .157), (.50, .505, .50), .86, sources or [(p, .020, 2.6) for p in yeux], mousse)
    o['RACINE'] = bois('RACINE', (.0145, .0084, .0048), (.090, .053, .030), (.268, .176, .106), (.43, .335, .235), .70, .60, .55, strie=.5, seuil=.62, touffes=mousse, fentes=.45, plaques=.8); o['PLANCHE'] = bois('PLANCHE', (.0330, .0235, .0172), (.178, .126, .090), (.420, .312, .226), (.60, .50, .40), .80, .60, .30, strie=.5, fentes=.65, plaques=.35); o['POUTRE'] = bois('POUTRE', (.0265, .0182, .0130), (.185, .126, .088), (.430, .318, .230), (.58, .47, .36), .80, .56, .35, strie=.5, fentes=.6, plaques=.35)
    o['TISSU'] = tissu('TISSU', (.0090, .0080, .0072), (.054, .049, .0432), (.182, .169, .150))
    a = Arbre('PLUME'); sale, lon, lu, ton, creux, use, uv, arr = commun(a); b = a.bruit(a.etire(uv, (6, 60, 1)), 1., 3); o['PLUME'] = a.fin(a.mel(.9, a.mel(a.mul(use, .6), a.rampe(a.add(a.mul(b, .8), a.mul(a.ma('SUBTRACT', ton, .5), .4)), (.25, (.006, .0065, .008)), (.60, (.026, .027, .031)), (.90, (.080, .082, .088))), (.16, .165, .175)), creux, 'MULTIPLY'), .7, a.n('Bump', _0=.8, _1=.003, _Height=b))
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
        c.inputs[0].default_value = 1 - b.inputs['Roughness'].default_value; nt.links.new(q.outputs[0], c.inputs[1])
        if b.inputs['Roughness'].links: k = nt.nodes.new('ShaderNodeMath'); k.operation = 'SUBTRACT'; k.inputs[0].default_value = 1; k.use_clamp = True; suivre(nt, b.inputs['Roughness'], k.inputs[1]); nt.links.new(k.outputs[0], c.inputs[0])      # patches of water: the roughness is a picture too
        [nt.links.remove(l) for l in list(e.inputs[0].links)]; nt.links.new(c.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1
    passe(f'T_{prefixe}_Couleur', True, spp * 2, 'EMIT', couleur); passe(f'T_{prefixe}_Masque', False, 2, 'EMIT', masque)
