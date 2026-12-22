"""Final FX materials: motion filaments, eroded fire and smoke sprites, radial crown, crater, flares, stone floor. Colours always come from NG_FX_Palette.
Scene properties read by the shaders: temps (video frame), lueur (light of the crater, 0 to 1)."""
import bpy
from noeuds import Graphe, palette, lin
import noeuds
IMP = (-.1, -3.4, 0.)

class S(Graphe):
    def xyz(s, x=0., y=0., z=0.): return s.n('ShaderNodeCombineXYZ', {0: x, 1: y, 2: z}).outputs[0]
    def sep(s, v): return s.n('ShaderNodeSeparateXYZ', {0: v}).outputs
    def bruit(s, v, ech=1., det=3., rug=.55, coul=False): return s.n('ShaderNodeTexNoise', {'Vector': v, 'Scale': ech, 'Detail': det, 'Roughness': rug}).outputs['Color' if coul else 0]
    def pal(s, x): return s.n('ShaderNodeGroup', {0: x}, node_tree=palette()).outputs[0]
    def temps(s): return s.prop('temps', 'VIEW_LAYER')
    def mul(s, *a):
        r = a[0]
        for x in a[1:]: r = s.m('MULTIPLY', r, x)
        return r
    def borne(s, x): return s.n('ShaderNodeClamp', {0: x}).outputs[0]
    def inv(s, x): return s.m('SUBTRACT', 1., x)
    def gauss(s, x, l): return s.m('EXPONENT', s.m('MULTIPLY', s.m('POWER', s.m('ABSOLUTE', s.m('DIVIDE', x, l)), 2.), -1.))
    def melange(s, f, a, b): return s.n('ShaderNodeMix', {0: f, 6: a, 7: b}, data_type='RGBA').outputs[2]

def creer(nom, faire, methode='BLENDED'):
    m = bpy.data.materials.get(nom)
    if m: bpy.data.materials.remove(m)
    m = bpy.data.materials.new(nom); m.use_nodes = True; m.node_tree.nodes.clear(); m.surface_render_method = methode; m.use_backface_culling = False; G = S(m.node_tree); sh = faire(G); G.n('ShaderNodeOutputMaterial', {'Surface': sh}); return m
def additif(G, coul, force): return G.n('ShaderNodeAddShader', {0: G.n('ShaderNodeEmission', {'Color': coul, 'Strength': force}), 1: G.n('ShaderNodeBsdfTransparent')})
def couvrant(G, coul, force, alpha): return G.n('ShaderNodeMixShader', {0: alpha, 1: G.n('ShaderNodeBsdfTransparent'), 2: G.n('ShaderNodeEmission', {'Color': coul, 'Strength': force})})

# ------------------------------------------------------------------ blade arcs: filaments stretched along the motion
def filaments(G):
    u, v, _ = G.sep(G.n('ShaderNodeTexCoord').outputs['UV']); t = G.temps(); g = G.prop('graine'); L = G.prop('longueur'); tv = G.prop('tv', 'GEOMETRY')
    age = G.m('DIVIDE', G.m('SUBTRACT', t, tv), G.prop('vie')); ne = G.m('GREATER_THAN', age, -.001); age = G.borne(age); s = G.m('MULTIPLY', u, L)
    onde = G.m('SUBTRACT', G.bruit(G.xyz(G.mul(s, .8), G.mul(v, 1.6), g), 1., 2.), .5); v2 = G.m('ADD', v, G.mul(onde, G.m('ADD', .10, G.mul(age, .28))))
    f1 = G.bruit(G.xyz(G.m('SUBTRACT', G.mul(s, .42), G.mul(t, .03)), G.mul(v2, 8.), g), 1., 4., .6); f2 = G.bruit(G.xyz(G.m('SUBTRACT', G.mul(s, .9), G.mul(t, .08)), G.mul(v2, 30.), G.m('ADD', g, 9.)), 1., 3., .6)
    return u, v, v2, age, ne, f1, f2
def arc(G):
    u, v, v2, age, ne, f1, f2 = filaments(G); fil = G.m('MAXIMUM', G.rampe(G.mul(f1, f2), .17, .40, lisse=False), G.mul(G.rampe(f1, .36, .60), .62)); bord = G.rampe(G.m('SUBTRACT', G.m('SUBTRACT', 1., v), G.mul(G.m('SUBTRACT', f1, .42), .55)), 0., .10); d = G.mul(fil, G.rampe(v, .02, .62), bord)
    seuil = G.m('ADD', G.prop('trou'), G.mul(G.m('POWER', age, 1.1), .85)); d = G.rampe(d, seuil, G.m('ADD', seuil, .38), lisse=False)
    trait = G.mul(G.gauss(G.m('SUBTRACT', v2, .84), .035), G.rampe(f2, .36, .56), G.borne(G.m('SUBTRACT', 1., G.mul(age, 2.2))), G.prop('trait')); c = G.borne(G.m('ADD', G.mul(d, G.m('SUBTRACT', 1., G.mul(age, .62))), trait)); fin = G.mul(ne, G.rampe(u, 0., .10), G.inv(G.rampe(age, .8, 1.)))
    return additif(G, G.pal(G.m('ADD', .16, G.mul(c, .80))), G.mul(G.m('ADD', G.mul(c, .55), G.mul(c, c, .75)), G.prop('force'), fin))
def arc_sombre(G):
    u, v, v2, age, ne, f1, f2 = filaments(G); fil = G.rampe(G.mul(f1, f2), .20, .36, lisse=False); bord = G.rampe(G.m('SUBTRACT', G.m('SUBTRACT', 1., v), G.mul(G.m('SUBTRACT', f1, .42), .7)), 0., .12); a = G.mul(fil, G.rampe(v, .05, .5), bord, G.rampe(age, .02, .25), G.inv(G.rampe(age, .45, 1.)), ne, G.prop('opacite'), G.rampe(u, 0., .08))
    return couvrant(G, G.pal(G.mul(G.rampe(f2, .5, .75), .28)), .55, a)
def fil(G):
    u, v, _ = G.sep(G.n('ShaderNodeTexCoord').outputs['UV']); t = G.temps(); age = G.m('DIVIDE', G.m('SUBTRACT', t, G.prop('tv', 'GEOMETRY')), G.prop('vie')); ne = G.m('GREATER_THAN', age, -.001); age = G.borne(age); n = G.bruit(G.xyz(G.mul(u, 9.), G.prop('graine'), G.mul(t, .05)), 1., 3.); c = G.mul(G.rampe(n, G.m('ADD', .28, G.mul(age, .4)), G.m('ADD', .5, G.mul(age, .4))), G.inv(G.mul(age, .7)))
    return additif(G, G.pal(G.m('ADD', .20, G.mul(c, .55))), G.mul(c, G.prop('force'), ne, G.inv(G.rampe(age, .7, 1.))))

# ------------------------------------------------------------------ sprites: noise-eroded puffs, gradient-mapped by temperature
def bouffee(G, erosion=.72):
    p = G.v('SUBTRACT', G.v('SCALE', G.n('ShaderNodeAttribute', attribute_type='GEOMETRY', attribute_name='UVMap').outputs['Vector'], k=2.), (1., 1., 0.)); ag = G.borne(G.prop('age', 'INSTANCER')); g = G.prop('graine', 'INSTANCER'); r = G.v('LENGTH', p)
    q = G.v('ADD', G.v('MULTIPLY', p, (1.15, .62, 1.)), G.xyz(G.mul(g, 13.), G.m('SUBTRACT', G.mul(g, 7.), G.mul(ag, .75)), G.m('ADD', G.mul(g, 3.), G.mul(ag, .5)))); w = G.v('SCALE', G.v('SUBTRACT', G.bruit(q, 1.7, 2., coul=True), (.5, .5, .5)), k=.95); q = G.v('ADD', q, w)
    n = G.bruit(q, 2.1, 6., .62); d = G.m('SUBTRACT', G.m('SUBTRACT', G.m('ADD', G.mul(G.rampe(n, .30, .72, lisse=False), 1.0), .44), G.mul(r, 1.22)), G.mul(ag, erosion)); sol = G.rampe(G.sep(G.n('ShaderNodeNewGeometry').outputs['Position'])[2], .0, .22); return p, r, ag, g, q, n, d, sol
def feu(G):
    p, r, ag, g, q, n, d, sol = bouffee(G); T = G.borne(G.m('ADD', .10, G.mul(d, G.m('SUBTRACT', 1.45, G.mul(ag, 1.55))))); a = G.mul(G.rampe(d, 0., .24), G.rampe(T, .16, .44), G.inv(G.rampe(ag, .6, 1.)), sol); return couvrant(G, G.pal(T), G.m('ADD', .5, G.mul(T, T, 1.5)), a)
def fumee(clair, sombre, op, lueur=1.):
    def f(G):
        p, r, ag, g, q, n, d, sol = bouffee(G, .45); n2 = G.bruit(G.v('ADD', q, (-.10, .16, 0.)), 2.1, 6., .62); pl = G.v('DOT_PRODUCT', p, (-.35, .55, 0.)); sh = G.borne(G.m('ADD', G.m('ADD', .30, G.mul(pl, .55)), G.mul(G.m('SUBTRACT', n, n2), 5.5))); a = G.mul(G.rampe(d, 0., .42), G.rampe(ag, 0., .10), G.inv(G.rampe(ag, .45, 1.)), sol, op); ds = G.v('DISTANCE', G.n('ShaderNodeNewGeometry').outputs['Position'], IMP)
        gl = G.mul(G.m('EXPONENT', G.mul(ds, -1.5)), G.prop('lueur', 'VIEW_LAYER'), G.m('ADD', .12, G.mul(G.inv(sh), 1.3)), lueur); em = G.n('ShaderNodeAddShader', {0: G.n('ShaderNodeEmission', {'Color': G.melange(sh, lin(sombre), lin(clair)), 'Strength': 1.}), 1: G.n('ShaderNodeEmission', {'Color': G.pal(.55), 'Strength': G.mul(gl, 1.5)})}); return G.n('ShaderNodeMixShader', {0: a, 1: G.n('ShaderNodeBsdfTransparent'), 2: em})
    return f
def halo(G):
    """Soft glow with a jagged radial edge."""
    p = G.n('ShaderNodeTexCoord').outputs['Object']; r = G.v('LENGTH', p); d = G.v('NORMALIZE', p); n = G.bruit(G.v('ADD', G.v('SCALE', d, k=3.4), G.xyz(0., 0., G.mul(G.temps(), .35))), 1., 4., .65); r2 = G.m('DIVIDE', r, G.m('ADD', .55, G.mul(n, .9))); c = G.borne(G.mul(G.gauss(r2, .42), G.prop('force'), G.rampe(r, 1., .7))); return additif(G, G.pal(G.m('ADD', .30, G.mul(c, .70))), G.mul(c, 1.15))
def etoile(G):
    """Lens star: thin crossed rays over a small glow."""
    x, y, _ = G.sep(G.n('ShaderNodeTexCoord').outputs['Object']); ax, ay = G.m('ABSOLUTE', x), G.m('ABSOLUTE', y); ray = lambda a, b, l, w: G.mul(G.m('EXPONENT', G.mul(a, -l)), G.gauss(b, G.m('ADD', .002, G.mul(G.m('SUBTRACT', 1., G.borne(a)), w)))); xx, yy = G.mul(G.m('ADD', x, y), .7071), G.mul(G.m('SUBTRACT', x, y), .7071)
    c = G.m('ADD', G.m('ADD', ray(ax, y, 3.2, .011), ray(ay, x, 5., .010)), G.m('ADD', G.mul(ray(G.m('ABSOLUTE', xx), yy, 6., .008), .7), G.mul(ray(G.m('ABSOLUTE', yy), xx, 8., .008), .6))); c = G.m('ADD', c, G.mul(G.gauss(G.v('LENGTH', G.xyz(x, y)), .10), 1.2)); return additif(G, G.pal(G.m('ADD', .55, G.mul(G.borne(c), .45))), G.mul(c, G.prop('force'), G.rampe(G.v('LENGTH', G.xyz(x, y)), 1., .8)))

# ------------------------------------------------------------------ ground: radial crown, shock ring, crater, soot
def rayons(G, f1=5.5, f2=15.):
    p = G.n('ShaderNodeTexCoord').outputs['Object']; x, y, _ = G.sep(p); p2 = G.xyz(x, y); r = G.v('LENGTH', p2); d = G.v('NORMALIZE', p2); g = G.prop('graine'); st = G.m('ADD', G.mul(G.bruit(G.v('ADD', G.v('SCALE', d, k=f1), G.xyz(g, 0., G.mul(r, .55))), 1., 4., .62), .55), G.mul(G.bruit(G.v('ADD', G.v('SCALE', d, k=f2), G.xyz(0., g, G.mul(r, 1.2))), 1., 3., .6), .45)); k = G.m('DIVIDE', G.m('SUBTRACT', G.temps(), G.prop('t0')), G.prop('vie')); return r, st, G.m('GREATER_THAN', k, -.001), G.borne(k)
def couronne(G, sombre=False):
    r, st, ne, k = rayons(G); front = G.mul(G.prop('rayon'), G.m('SUBTRACT', 1., G.m('EXPONENT', G.mul(k, -7.)))); ex = G.m('ADD', front, G.mul(G.m('SUBTRACT', st, .5), G.mul(G.prop('rayon'), 1.15))); m = G.mul(G.rampe(G.m('SUBTRACT', ex, r), 0., .28), G.rampe(r, G.mul(k, .5), G.m('ADD', G.mul(k, 1.2), .35))); th = G.m('ADD', .33, G.mul(k, .30)); d = G.mul(m, G.rampe(st, th, G.m('ADD', th, .16)))
    if sombre: return couvrant(G, G.pal(G.mul(G.rampe(d, .7, 1.), G.m('SUBTRACT', .13, G.mul(k, .5)))), .7, G.mul(d, ne, G.inv(G.rampe(k, .45, 1.)), .92))
    c = G.borne(G.mul(d, G.m('SUBTRACT', 1.25, G.mul(k, 1.5)))); return additif(G, G.pal(G.m('ADD', .2, G.mul(c, .75))), G.mul(c, c, G.prop('force'), ne, G.inv(G.rampe(k, .6, 1.))))
def onde(G):
    r, st, ne, k = rayons(G, 4., 11.); front = G.mul(G.prop('rayon'), G.m('SUBTRACT', 1., G.m('POWER', G.inv(k), 2.6))); e = G.m('SUBTRACT', G.m('ADD', front, G.mul(G.m('SUBTRACT', st, .5), G.mul(front, .55))), r); c = G.mul(G.rampe(e, 0., .16), G.m('EXPONENT', G.mul(G.m('MAXIMUM', e, 0.), G.m('DIVIDE', -2.2, G.m('ADD', .15, G.mul(st, .7))))), G.rampe(st, .30, .62), G.inv(k)); return additif(G, G.pal(G.m('ADD', .3, G.mul(c, .6))), G.mul(c, G.prop('force'), ne))
def suie(G):
    r, st, ne, k = rayons(G, 4.5, 13.); a = G.mul(G.rampe(G.m('SUBTRACT', G.m('ADD', .75, G.mul(st, 3.)), r), 0., .8), G.rampe(k, 0., .25), ne, .82); return couvrant(G, (.0022, .0020, .0024, 1), 1., a)
def lave(G):
    """Crater floor: veins of a warped Voronoi, cooling from the rim to the centre."""
    p = G.n('ShaderNodeTexCoord').outputs['Object']; x, y, _ = G.sep(p); r = G.v('LENGTH', G.xyz(x, y)); w = G.v('SCALE', G.v('SUBTRACT', G.bruit(p, 2.6, 3., coul=True), (.5, .5, .5)), k=.5); e = G.n('ShaderNodeTexVoronoi', {'Vector': G.v('ADD', p, w), 'Scale': 2.6}, feature='DISTANCE_TO_EDGE').outputs[0]; ch = G.prop('chaleur'); n = G.bruit(p, 5., 4.)
    vein = G.m('EXPONENT', G.mul(e, G.m('DIVIDE', -3.2, G.m('ADD', .08, ch)))); fente = G.mul(G.gauss(x, .16), G.gauss(y, .85), G.m('ADD', .55, G.mul(n, .9))); h = G.borne(G.m('ADD', G.mul(G.m('SUBTRACT', G.mul(vein, 1.15), G.mul(r, .42)), G.m('ADD', .15, ch)), G.mul(fente, G.m('POWER', ch, .55), .9))); return couvrant(G, G.pal(h), G.m('ADD', .05, G.mul(h, h, 2.6)), G.rampe(r, 1.62, 1.35))
def fissure(G):
    u, v, _ = G.sep(G.n('ShaderNodeTexCoord').outputs['UV']); ch = G.prop('chaleur'); n = G.bruit(G.n('ShaderNodeTexCoord').outputs['Object'], 6., 3.); h = G.borne(G.mul(G.m('SUBTRACT', G.m('ADD', ch, G.mul(G.m('SUBTRACT', n, .5), .9)), G.mul(u, .22)), G.m('ADD', .35, G.mul(ch, .8)))); return couvrant(G, G.pal(h), G.m('ADD', .03, G.mul(h, h, 3.)), G.m('LESS_THAN', u, G.prop('tete')))
def colonne(G):
    """Flame column: vertical tongues rising, torn at the top."""
    u, v, _ = G.sep(G.n('ShaderNodeTexCoord').outputs['UV']); t = G.temps(); g = G.prop('graine'); k = G.borne(G.m('DIVIDE', G.m('SUBTRACT', t, G.prop('t0')), G.prop('vie'))); an = G.mul(u, 6.28318); c, s = G.mul(G.m('COSINE', an), 1.5), G.mul(G.m('SINE', an), 1.5); n1 = G.bruit(G.xyz(G.m('ADD', c, g), s, G.m('SUBTRACT', G.mul(v, 1.5), G.mul(t, .22))), 1., 4., .6); n2 = G.bruit(G.xyz(G.mul(c, 3.4), G.m('ADD', G.mul(s, 3.4), g), G.m('SUBTRACT', G.mul(v, 2.6), G.mul(t, .42))), 1., 3., .6)
    d = G.m('SUBTRACT', G.m('SUBTRACT', G.m('ADD', G.mul(n1, 1.15), G.mul(n2, .75)), G.mul(v, .80)), G.m('ADD', .30, G.mul(k, .75))); f = G.rampe(G.n('ShaderNodeLayerWeight', {0: .5}).outputs['Facing'], 1., .35); c = G.mul(G.borne(G.mul(d, 2.4)), f); return additif(G, G.pal(G.m('ADD', .18, G.mul(c, .8))), G.mul(G.m('ADD', G.mul(c, .4), G.mul(c, c, .9)), G.prop('force'), G.inv(G.rampe(k, .42, .85)), G.rampe(v, 0., .16)))
def eclair(G): return additif(G, G.pal(G.prop('teinte')), G.prop('force'))
def eclair_froid(G): return additif(G, lin('59E0FF'), G.prop('force'))
def aura(G):
    p = G.n('ShaderNodeTexCoord').outputs['Object']; n = G.bruit(G.v('ADD', p, G.xyz(0., 0., G.mul(G.temps(), -.12))), 7., 4., .6); f = G.inv(G.n('ShaderNodeLayerWeight', {0: .35}).outputs['Facing']); o = G.prop('opacite'); c = G.borne(G.mul(G.m('ADD', G.rampe(n, .35, .65), G.mul(f, .25)), o)); return additif(G, G.pal(G.m('ADD', .3, G.mul(c, G.m('SUBTRACT', G.prop('teinte'), .3)))), G.mul(c, 1.3))
def etincelle(G): a = G.prop('age', 'INSTANCER'); return additif(G, G.pal(G.rampe(a, 0., 1., .90, .28, False)), G.mul(G.rampe(a, .55, 1., 1., 0.), G.rampe(a, 0., .5, 3.2, 1.7)))

# ------------------------------------------------------------------ solid materials
def solide(nom, faire):
    m = bpy.data.materials.get(nom)
    if m: bpy.data.materials.remove(m)
    m = bpy.data.materials.new(nom); m.use_nodes = True; m.surface_render_method = 'DITHERED'; faire(S(m.node_tree), next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs, m.node_tree.links.new)
def pierre_sol(G, b, lie):
    p = G.n('ShaderNodeNewGeometry').outputs['Position']; w = G.v('SCALE', G.v('SUBTRACT', G.bruit(p, 1.1, 3., coul=True), (.5, .5, .5)), k=.35); q = G.v('MULTIPLY', G.v('ADD', p, w), (1., 1., 0.)); jo = G.rampe(G.n('ShaderNodeTexVoronoi', {'Vector': q, 'Scale': .85}, feature='DISTANCE_TO_EDGE').outputs[0], .008, .055); ce = G.sep(G.n('ShaderNodeTexVoronoi', {'Vector': q, 'Scale': .85}).outputs['Color'])[0]; n = G.bruit(p, 3.2, 8., .65); gros = G.bruit(p, .45, 3.); fi = G.rampe(G.n('ShaderNodeTexVoronoi', {'Vector': G.v('ADD', q, w), 'Scale': 3.1}, feature='DISTANCE_TO_EDGE').outputs[0], 0., .02)
    c = G.melange(G.borne(G.m('ADD', G.mul(ce, .55), G.mul(G.m('SUBTRACT', n, .3), .9))), lin('141C28'), lin('35424F')); c = G.melange(G.mul(G.rampe(gros, .5, .68), .6), c, lin('212C26')); c = G.melange(jo, lin('0D1012'), c); c = G.melange(G.m('MAXIMUM', fi, .72), lin('0D1012'), c); d = G.m('ADD', G.v('DISTANCE', p, (-.1, -2.2, 0.)), G.mul(G.m('SUBTRACT', gros, .5), 6.)); c = G.melange(G.rampe(d, 3.5, 12.), c, (.0008, .0011, .002, 1)); lie(c, b['Base Color']); lie(G.m('ADD', .38, G.mul(n, .45)), b['Roughness']); lie(G.rampe(d, 5., 12., .5, 0.), b['Specular IOR Level'])
    lie(G.n('ShaderNodeBump', {'Strength': .55, 'Distance': .05, 'Height': G.m('ADD', G.mul(jo, .9), G.m('ADD', G.mul(n, .55), G.mul(fi, .2)))}).outputs[0], b['Normal'])
def pierre(chaude, c1, c2):
    def f(G, b, lie):
        p = G.n('ShaderNodeTexCoord').outputs['Object']; n = G.bruit(p, 4., 7., .65); lie(G.melange(G.rampe(n, .3, .7), lin(c1), lin(c2)), b['Base Color']); b['Roughness'].default_value = .72; lie(G.n('ShaderNodeBump', {'Strength': .5, 'Distance': .03, 'Height': n}).outputs[0], b['Normal']); lie(G.pal(.5), b['Emission Color'])
        if chaude == 'age': h = G.mul(G.rampe(G.prop('age', 'INSTANCER'), 0., .45, 1., 0.), G.rampe(n, .42, .6))
        else: ds = G.v('DISTANCE', G.n('ShaderNodeNewGeometry').outputs['Position'], IMP); z = G.sep(G.n('ShaderNodeTexCoord').outputs['Object'])[2]; h = G.mul(G.prop('lueur', 'VIEW_LAYER'), G.rampe(z, -.02, -.13), G.rampe(n, .3, .6), G.rampe(ds, 1.9, .3))
        lie(G.mul(h, 1.8), b['Emission Strength'])
    return f
def bois(c1, c2, etire, coupe=False):
    def f(G, b, lie):
        p = G.n('ShaderNodeTexCoord').outputs['Object']; n = G.bruit(G.v('MULTIPLY', p, etire), 1., 4., .6); z = G.sep(p)[2]; co = G.melange(G.rampe(n, .32, .68), lin(c1), lin(c2)); lie(co, b['Base Color']); b['Roughness'].default_value = .85; lie(G.n('ShaderNodeBump', {'Strength': .8, 'Distance': .02, 'Height': n}).outputs[0], b['Normal'])
        e = G.bruit(p, 7., 4.); br = G.prop('brulure'); d = G.m('SUBTRACT', G.rampe(e, .25, .75, .02, 1., False), br); lie(G.m('GREATER_THAN', d, 0.), b['Alpha']); lis = G.mul(G.rampe(d, 0., .16, 1., 0.), G.m('GREATER_THAN', br, .001)); fr = G.inv(G.n('ShaderNodeLayerWeight', {0: .4}).outputs['Facing']); fl = G.mul(G.prop('flash'), G.m('ADD', .35, G.mul(G.inv(fr), 1.3))); ch = G.prop('chaleur') if coupe else 0.
        lie(G.pal(G.borne(G.m('ADD', G.m('ADD', .50, G.mul(ch, .3)), G.mul(fl, .28)))), b['Emission Color']); lie(G.m('ADD', G.m('ADD', G.mul(lis, 2.4), G.mul(fl, 1.1)), G.mul(G.m('GREATER_THAN', ch, .15), ch, G.rampe(n, .38, .62), 1.8)), b['Emission Strength'])
    return f

def tout():
    for nom, f in dict(MAT_FX_Arc=arc, MAT_FX_Arc_Sombre=arc_sombre, MAT_FX_Fil=fil, MAT_FX_Feu=feu, MAT_FX_Halo=halo, MAT_FX_Etoile=etoile, MAT_FX_Couronne=couronne, MAT_FX_Onde=onde, MAT_FX_Suie=suie, MAT_FX_Lave=lave, MAT_FX_Fissure=fissure, MAT_FX_Colonne=colonne, MAT_FX_Eclair=eclair, MAT_FX_Eclair_Froid=eclair_froid, MAT_FX_Aura=aura, MAT_FX_Etincelle=etincelle).items(): creer(nom, f)
    creer('MAT_FX_Couronne_Sombre', lambda G: couronne(G, True)); creer('MAT_FX_Fumee', fumee('6A6468', '09080B', .80)); creer('MAT_FX_Poussiere', fumee('7C7F88', '2B2E36', .42, .8)); creer('MAT_FX_Brume', fumee('4A5A72', '1A222E', .10, .5))
    solide('MAT_Sol', pierre_sol); solide('MAT_Dalle', pierre('dalle', '2A2C32', '62656C')); solide('MAT_Pierre', pierre('age', '2A2A30', '5A5C64')); solide('MAT_Rocher', pierre('dalle', '22262C', '565B62')); solide('MAT_Paille', bois('7A5522', 'E0BC72', (22., 22., 2.4))); solide('MAT_Bois', bois('3A2516', '7A5636', (14., 14., 1.6))); solide('MAT_FX_Coupe', bois('3E2712', '8A6232', (9., 9., 9.), True))
