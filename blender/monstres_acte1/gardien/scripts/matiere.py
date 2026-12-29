"""Materials of the Gardien. Carved parts have no uv: their scans are laid from three sides on REPOS, the place of the point at rest (so a pose does not make them slide), and their fibres follow FIB (sideways, sideways, along the limb). Iron and cloth keep the uv of formes.py.
Colours are linear, measured on the mock-up and tuned with voir.py. commun/matieres.py is only imported."""
import os, bpy, matieres as MA; from matieres import Arbre, CYAN
TX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ref', 'tex', '')
class A3(Arbre):
    def attr(s, n, sortie=1): x = s.N.new('ShaderNodeAttribute'); x.attribute_name = n; return x.outputs[sortie]
    def scan(s, f, v, brut=True, trois=False):
        x = s.N.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(TX + f, check_existing=True); x.image.colorspace_settings.name = 'Non-Color' if brut else 'sRGB'
        if trois: x.projection = 'BOX'; x.projection_blend = .35
        s.L.new(v, x.inputs[0]); return x.outputs[0]
    def gris(s, c): return s.n('RGBToBW', _0=c)
    def flott(s, f, a, b): return s.n('Mix', 0, data_type='FLOAT', _0=f, _2=a, _3=b)
    def col4(s): c = s.N.new('ShaderNodeVertexColor'); c.layer_name = 'C'; x = s.N.new('ShaderNodeSeparateColor'); s.L.new(c.outputs[0], x.inputs[0]); return (*x.outputs[:3], c.outputs[1])
    def creux(s, d, p=1.35, n=8): a = s.N.new('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value = d; a.samples = n; return s.ma('POWER', a.outputs[1], p)
    def arete(s, r, a=.03, b=.20):
        x = s.N.new('ShaderNodeBevel'); x.samples = 6; x.inputs[0].default_value = r; d = s.n('VectorMath', 1, operation='DOT_PRODUCT', _0=x.outputs[0], _1=s.N.new('ShaderNodeNewGeometry').outputs['Normal']); return s.passe(s.ma('SUBTRACT', 1., d), a, b), x.outputs[0]
c_ = lambda a, x, k, m=.5: a.mul(a.ma('SUBTRACT', x, m), k)
def noir(a, col, k, c=(.12, .10, .09)): return a.mel(k, col, c, 'MULTIPLY')

PEAU_ = dict(fonce=(.033, .0270, .0218), moyen=(.069, .0572, .0465), clair=(.160, .1360, .1110), os=(.27, .222, .170), plaie=(.022, .0105, .0075))
def peau(nom, sombre=0., **k):
    """Dry skin stretched over bone: pale dusty ridges, dark dry hollows, fine cracks (scan of old leather), torn places with a pale rim, brown stains that run down."""
    q = {**PEAU_, **k}; a = A3(nom); r, g, b, ton = a.col4(); p = a.attr('REPOS'); f = a.attr('FIB'); cu = a.creux(.16, 1.2); cu2 = a.creux(.035, 1.)
    cuir = a.gris(a.scan('Leather033A_Color.jpg', a.etire(p, (1.15, 1.15, 1.15)), trois=True)); ride = a.scan('marble_cliff_02_disp.jpg', a.etire(p, (.95, .95, .62)), trois=True)
    fib = a.bruit(a.etire(f, (6.5, 6.5, 1.5)), 1., 6, _Roughness=.60, _Distortion=1.1); fin = a.bruit(a.etire(f, (34, 34, 9)), 1., 4, _Distortion=.6); large = a.bruit(p, 1.5, 5, _Distortion=.5); tache = a.bruit(a.etire(p, (3.2, 3.2, 1.1)), 1., 6, _Roughness=.70, _Distortion=1.1)
    v = a.add(a.add(c_(a, fib, .80), c_(a, fin, .62)), a.add(a.add(c_(a, large, 1.25), c_(a, ton, .50)), a.add(c_(a, cuir, 1.9, .10), a.add(c_(a, ride, .75), a.mul(a.ma('SUBTRACT', .20, r), 3.0))))); col = a.rampe(a.add(v, .47), (.06, q['fonce']), (.46, q['moyen']), (.96, q['clair']))
    fente = a.passe(a.bruit(a.etire(f, (5.5, 5.5, 1.0)), 1., 6, _Distortion=1.6), .30, .42); col = a.mel(1., col, a.rampe(fente, (0, (.60, .53, .47)), (1, (1, 1, 1))), 'MULTIPLY')      # dry folds between two tendons
    col = a.mel(a.mul(a.passe(tache, .44, .66), .72), col, (.54, .42, .33), 'MULTIPLY'); col = a.mel(a.mul(a.passe(r, .52, .86), .80), col, q['plaie'])      # stains; bottom of the tears
    n_os = a.bruit(p, 9, 5, _Distortion=.4); cos = a.rampe(a.add(a.mul(n_os, .8), a.mul(a.ma('SUBTRACT', 1., r), .35)), (.25, (.055, .036, .024)), (.62, q['os']), (.95, (.56, .48, .37))); col = a.mel(a.passe(g, .62, .95), col, cos); col = a.mel(a.mul(a.passe(g, .10, .55), a.passe(g, .95, .6)), col, (.34, .29, .27), 'MULTIPLY')
    if sombre: col = noir(a, col, sombre)
    col = a.mel(a.mul(a.passe(a.add(a.n('SeparateXYZ', 2, _0=p), a.mul(a.ma('SUBTRACT', tache, .5), 1.4)), 1.7, .0), .62), col, (.34, .29, .26), 'MULTIPLY')      # mud and damp that climbed from the ground
    col = a.mel(.66, col, cu, 'MULTIPLY'); col = a.mel(.40, col, cu2, 'MULTIPLY')      # hollows darker, never black
    n = a.n('Bump', _0=1., _1=.022, _Height=a.add(a.add(a.mul(fib, .55), a.mul(fin, .16)), a.add(a.mul(ride, .42), a.add(a.mul(fente, .22), a.mul(cuir, .55))))); rug = a.add(.62, a.mul(a.ma('SUBTRACT', 1., fib), .22)); return a.fin(col, rug, n, force=a.mul(b, 1.1))
def pierre(nom):
    """Castle stone: a scan of dark rock on every stone, its own shade, pale chipped edges, crumbly mortar, soot and rust that run down from the iron."""
    a = A3(nom); r, g, b, ton = a.col4(); p = a.attr('REPOS'); q = a.n('VectorMath', 0, operation='ADD', _0=a.etire(p, (.62, .62, .62)), _1=a.n('CombineXYZ', _0=a.mul(ton, 7.3), _1=a.mul(ton, 3.7), _2=a.mul(ton, 5.1))); cu = a.creux(.20, 1.3); cu2 = a.creux(.045, 1.)
    d = a.gris(a.scan('dark_rock_02_Diffuse_2k.png', q, True, True)); h = a.scan('dark_rock_02_Displacement_2k.png', q, True, True); ru = a.scan('dark_rock_02_Rough_2k.png', q, True, True); fin = a.bruit(p, 30, 5, _Roughness=.7); gros = a.bruit(p, 2.4, 4)
    v = a.add(a.add(c_(a, d, 1.7, .30), c_(a, fin, 1.0)), a.add(c_(a, ton, .34), a.add(c_(a, gros, .8), a.mul(a.ma('SUBTRACT', .38, r), .6)))); col = a.rampe(a.add(v, .5), (.08, (.0125, .0130, .0135)), (.50, (.078, .0800, .0815)), (.95, (.235, .240, .242)))
    col = a.mel(a.mul(a.passe(b, .15, .75), .75), col, (.285, .288, .288)); mo = a.rampe(a.bruit(p, 24, 5), (.3, (.020, .0185, .0170)), (.7, (.100, .094, .086))); col = a.mel(a.passe(g, .35, .7), col, mo)
    cou = a.mul(a.passe(a.bruit(a.etire(p, (6.5, 6.5, .75)), 1., 5, _Distortion=.4), .57, .70), .55); col = a.mel(cou, col, (.42, .30, .23), 'MULTIPLY'); col = a.mel(.97, col, cu, 'MULTIPLY'); col = a.mel(.7, col, cu2, 'MULTIPLY')
    n = a.n('Bump', _0=1., _1=.030, _Height=a.add(a.mul(h, 1.15), a.add(a.mul(fin, .18), a.mul(a.bruit(p, 11, 4), .22)))); return a.fin(col, a.add(.55, a.mul(ru, .35)), n)
def fer_(nom, k=1., clair=1.):
    """Forged iron, brown with old rust: a scan of rusted plate (brown where it rusted, grey where it did not), hammer marks, pits, worn edges that shine a little. Neither orange nor red."""
    a = A3(nom); sale, lon, lu, ton = a.col4(); uv = a.N.new('ShaderNodeTexCoord').outputs['UV']; p = a.attr('REPOS'); us, arr = a.arete(.016); cu = a.creux(.12, 1.3); cu2 = a.creux(.03, 1.)
    d = a.scan('rusty_metal_04_diff.jpg', uv, False); h = a.scan('rusty_metal_04_disp.jpg', uv); ru = a.scan('rusty_metal_04_rough.jpg', uv); g = a.gris(d); fin = a.bruit(p, 42, 5, _Roughness=.68); large = a.bruit(p, 3.1, 5, _Distortion=.7); mart = a.n('TexVoronoi', 0, feature='SMOOTH_F1', _Vector=a.mel(.04, p, a.bruit(p, 7, 2, 1), 'ADD'), _Scale=9.)
    v = a.add(a.add(c_(a, g, 1.3, .17), c_(a, fin, .95)), a.add(c_(a, large, 1.35), c_(a, ton, .45))); rou = a.rampe(a.add(v, .48), (.08, (.0085, .0056, .0043)), (.46, (.0580, .0305, .0195)), (.95, (.205, .122, .080))); gri = a.rampe(a.add(v, .46), (.10, (.0095, .0090, .0092)), (.50, (.0440, .0415, .0420)), (.95, (.148, .144, .146)))
    f = a.passe(a.add(a.bruit(p, 4.6, 6, _Roughness=.66, _Distortion=.9), a.mul(sale, .10)), .40, .58); col = a.mel(f, gri, rou); pique = a.passe(a.n('TexVoronoi', 0, _Vector=a.mel(.03, p, a.bruit(p, 26, 2, 1), 'ADD'), _Scale=34.), .10, .27); col = a.mel(1., col, a.rampe(pique, (0, (.34, .30, .28)), (1, (1, 1, 1))), 'MULTIPLY')
    col = a.mel(a.mul(us, .85), col, (.340, .295, .262)); col = a.mel(a.mul(a.passe(lon, .4, 1.), .55), col, (.36, .34, .33)); col = a.mel(a.mul(sale, .45), col, (.36, .31, .28), 'MULTIPLY'); col = a.mel(.96, col, cu, 'MULTIPLY'); col = a.mel(.6, col, cu2, 'MULTIPLY')
    if clair != 1.: col = a.mel(1., col, (clair,) * 3, 'MULTIPLY')
    rug = a.flott(f, a.add(.34, a.mul(ru, .22)), .80); rug = a.flott(a.mul(us, .5), rug, .42); n = a.n('Bump', _0=1., _1=.020, _Height=a.add(a.add(a.mul(mart, .55), a.mul(h, .55)), a.add(a.mul(fin, .26), a.mul(pique, .12))), _Normal=arr); return a.fin(col, rug, n)
def linge(nom, fonce, moyen, clair):
    """Rotten cloth: weave, long folds of dirt, rust that climbed from the chains, darker and stiff towards its torn end."""
    a = A3(nom); sale, lon, lu, ton = a.col4(); uv = a.N.new('ShaderNodeTexCoord').outputs['UV']; p = a.attr('REPOS'); us, arr = a.arete(.010); cu = a.creux(.20, 1.25); d = a.gris(a.image('Fabric066_Color.jpg', a.etire(uv, (1.4, 1.4, 1)))); r = a.image('Fabric066_Roughness.jpg', uv)
    tr = a.bruit(a.etire(uv, (74, 6, 1)), 1., 3); fil = a.bruit(a.etire(uv, (6, 66, 1)), 1., 3); tache = a.bruit(p, 3.6, 6, _Roughness=.72, _Distortion=1.1); pli = a.bruit(a.etire(uv, (5.5, .55, 1)), 1., 5, _Distortion=.6)
    v = a.add(a.add(c_(a, d, 1.1, .32), c_(a, tache, 2.2)), a.add(a.add(c_(a, tr, .9), c_(a, fil, .8)), a.add(c_(a, ton, .8), c_(a, pli, 2.0)))); v = a.ma('SUBTRACT', v, a.mul(a.passe(lon, .35, 1.), .16)); col = a.rampe(a.add(v, .50), (.10, fonce), (.50, moyen), (.95, clair)); col = a.mel(a.mul(a.passe(a.bruit(p, 1.7, 5), .53, .68), .60), col, (1.0, .66, .47), 'MULTIPLY')
    col = a.mel(a.mul(us, .55), col, clair); col = a.mel(a.mul(sale, .30), col, (.45, .42, .40), 'MULTIPLY'); col = a.mel(.96, col, cu, 'MULTIPLY'); return a.fin(col, a.add(.74, a.mul(r, .22)), a.n('Bump', _0=1., _1=.016, _Height=a.add(a.add(a.mul(tr, .22), a.mul(fil, .20)), a.mul(pli, .95)), _Normal=arr))
def coeur(nom, c, R_=1.):
    """Cloudy light: white hot in the middle, cyan around, dark folds and threads that cross it, almost black at its rim."""
    a = A3(nom); p = a.attr('REPOS'); d = a.n('VectorMath', 1, operation='LENGTH', _0=a.n('VectorMath', 0, operation='MULTIPLY', _0=a.n('VectorMath', 0, operation='SUBTRACT', _0=p, _1=tuple(c)), _1=(.55, .72, 1.)))
    t = a.mel(.35, p, a.bruit(p, 2.6, 4, 1), 'ADD'); vo = a.passe(a.n('TexVoronoi', 0, feature='DISTANCE_TO_EDGE', _Vector=t, _Scale=3.2), .02, .20); nu = a.ma('POWER', a.passe(a.bruit(p, 3.4, 6, _Distortion=1.2, _Roughness=.64), .40, .62, .02, 1.), 1.6); f = a.add(a.mul(a.ma('EXPONENT', a.mul(a.ma('POWER', a.mul(d, 1 / (.30 * R_)), 2.), -1.)), 13.), a.mul(a.ma('EXPONENT', a.mul(d, -1 / (.20 * R_))), 5.))
    return a.fin(a.mel(vo, (.001, .003, .003), (.008, .050, .045)), .55, force=a.mul(a.mul(a.add(a.mul(vo, .75), .25), nu), f))
def oeil(nom):
    a = A3(nom); uv = a.N.new('ShaderNodeTexCoord').outputs['UV']; x, y = (a.n('SeparateXYZ', i, _0=uv) for i in (0, 1)); l = a.ma('SQRT', a.add(a.mul(x, x), a.mul(y, y))); r = a.bruit(uv, 1.9, 4, _Distortion=.8); return a.fin((.003, .012, .014), .12, force=a.add(a.passe(l, .60, .20, 0., 34.), a.mul(a.mul(a.ma('EXPONENT', a.mul(l, -2.0)), 7.), a.passe(r, .30, .66, .35, 1.))))
def toutes(c, k=1.):
    o = dict(PEAU=peau('PEAU'), CRANE=peau('CRANE', .0, fonce=(.0045, .0040, .0042), moyen=(.0150, .0128, .0122), clair=(.066, .056, .050)), PIERRE=pierre('PIERRE'), FER=fer_('FER'), LINGE=linge('LINGE', (.0072, .0068, .0068), (.0400, .0375, .0370), (.165, .174, .165)), BOURRE=linge('BOURRE', (.0040, .0032, .0028), (.019, .0148, .0120), (.066, .053, .043)), COEUR=coeur('COEUR', c), OEIL=oeil('OEIL'))
    for n, m in o.items(): m['couche'] = n
    return o
