"""phare.py : the cold light that comes out of the mask (clip Cage). Used by scene.py and effets.py.
    source      a real spot, deep in the skull: the bars, the fingers and the blocks cut it, that is what tears its edges
    souffle     mist that the light wakes up in its cone: threads that follow the rays, eddies that cross them
    touche      when each point of the ground and of the blocks is reached by the light for the first time; what stays in the shadow of a block is never reached
    blanchir    from that moment the stone turns to chalk; effets.py breaks it, sheds its flakes
No simulation: everything is read in the clip. The numbers to take to Unity are below; metres, seconds, and the space of the creature (it looks towards -y).
In Unity: a spot with real shadows and a mask texture painted from GOBO, volumetric fog in its cone, and one ray per point against the two blocks for the shelter: the game must use the same test as the picture."""
import bpy, math, os, sys, numpy as np
from mathutils import Vector as V, noise
from mathutils.bvhtree import BVHTree
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, '..', '..', 'commun')]
import modele as M, clips as C
# ------------------------------------------------------------ numbers for Unity
SOURCE = V((0., .35, -.16)); VERS = V((-.02, -.60, -.27))                         # in the head: where the light is born, middle of the opening it goes through
ANGLE, FONDU = 112., .30                                                          # cone of the spot (degrees), soft share: the bars cut it long before that
COULEUR = (.035, .78, .80); PUISSANCE = 9500.                                    # colder than his eyes, never white; watts when it is whole
FORCE = [(2.95, 0.), (3.30, .10), (3.44, .30), (3.90, .30), (4.05, .24), (4.32, .36), (4.47, .07), (5.24, .07), (5.40, .80), (5.48, .66), (5.62, 1.), (9.06, 1.), (9.12, .35), (9.17, 0.)]      # it seeps out as soon as the fingers dig in, draws back when the bars are open, turns to his right, bursts out and is cut off when the bars snap shut
DENSITE, PORTEE, VOLUME, FACE = .034, (17., 30.), 1.9, .55                                                 # mist woken by the light; from where to where it dies out (m); how much more the mist takes than the stone; share of it that goes when the beam points at the camera, or it drowns the picture
CRAIE, PRISE, TOMBE = (.205, .232, .238), .55, (12.4, 14.6)                         # stone turned to chalk; seconds it takes; the blocks shed it when he drags them
DEBUT, FIN, PAS = 5.32, 9.10, .06                                                 # the light hurts between these two seconds
ZONE = (-32., -34., 32., 6.); MAILLE = .20; LOINTAIN = (13., 25.)                                        # ground looked at: x, y, x, y; metres
# ------------------------------------------------------------ where the light is
force = lambda t: float(np.interp(t, *zip(*FORCE)))
def tete(t): C.G.OS or C.G.squelette(); o = C.G.poser(C.place(C.CLIPS['Cage'][0](t))); return o, lambda p: o['tete'][0] + o['tete'][1] @ (M.TETE @ p - C.G.OS['tete'][1])
def lampe(t): _, h = tete(t); a = h(SOURCE); return a, (h(VERS) - a).normalized()
def lisse(x, a, b): u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
class Ombres:
    """What stops the light: a grid of the directions that the bars and the fingers leave open (GOBO, the same during the whole sweep), and the two blocks, which stand still."""
    N, OUV = 160, 1.5                                                             # directions: tangents from -OUV to OUV, sideways and upwards
    def __init__(s, corps, ecran):
        g = {x.index: x.name for x in corps.vertex_groups}; me = corps.data; P = [v.co.copy() for v in me.vertices]; w = [g[max(v.groups, key=lambda z: z.weight).group] for v in me.vertices]; o, h = tete(7.); q = {n: (o[n][0], o[n][1], C.G.OS[n][1]) for n in set(w) if n in o}; rend = lambda i: (lambda z: z[0] + z[1] @ (P[i] - z[2]))(q[w[i]]) if w[i] in q else P[i]
        s.bl = np.array([i for i, n in enumerate(w) if n.startswith('bloc_')]); W = {int(i): rend(i) for i in s.bl}; num = {i: k for k, i in enumerate(W)}; s.F = [tuple(num[i] for i in p.vertices) for p in me.polygons if all(i in num for i in p.vertices)]; s.V = list(W.values()); s.bvh = BVHTree.FromPolygons(s.V, s.F); s.n = [me.vertices[i].normal.copy() for i in W]; s.n = [q[w[i]][1] @ n for i, n in zip(W, s.n)]
        inv = (lambda p: M.TETE.inverted() @ (o['tete'][1].transposed() @ (p - o['tete'][0]) + C.G.OS['tete'][1])); e = {i: inv(rend(i)) for i in ecran}; num = {i: k for k, i in enumerate(e)}; b = BVHTree.FromPolygons(list(e.values()), [tuple(num[i] for i in p.vertices) for p in me.polygons if all(i in num for i in p.vertices)])
        u = (np.arange(s.N) + .5) / s.N * 2 * s.OUV - s.OUV; s.gobo = np.array([[b.ray_cast(SOURCE, V((x, -1., z)).normalized(), 2.6)[0] is None for x in u] for z in u]) & (np.hypot(*np.meshgrid(u, u)) < math.tan(math.radians(ANGLE / 2 * (1 - FONDU * .5)))); s.pas_ = [(t, *tete(t)) for t in np.arange(DEBUT, FIN, PAS)]
    def passe(s, P, t_o_h, blocs=True, dos=None):
        """Which of the points P (n, 3) the light reaches."""
        t, o, h = t_o_h; a = h(SOURCE); R = np.array(o['tete'][1] @ M.TETE.to_3x3()); d = P - np.array(a); q = d @ R; y = np.minimum(q[:, 1], -1e-3); i = ((q[:, 0] / -y + s.OUV) / (2 * s.OUV) * s.N).astype(int); j = ((q[:, 2] / -y + s.OUV) / (2 * s.OUV) * s.N).astype(int); k = (q[:, 1] < -.5) & (i >= 0) & (i < s.N) & (j >= 0) & (j < s.N); k[k] = s.gobo[j[k], i[k]]
        if dos is not None: k &= np.einsum('ij,ij->i', d, dos) < 0
        if blocs:
            for m in np.nonzero(k)[0]: e = V(d[m]); l = e.length; k[m] = s.bvh.ray_cast(a, e / l, l - .06)[0] is None
        return k
    def quand(s, P, **a):
        """First second at which each point is reached; 99 where it never is."""
        T = np.full(len(P), 99.); P = np.asarray(P, float)
        for z in s.pas_: r = np.nonzero(T > 98)[0]; r = r[s.passe(P[r], z, **({**a, 'dos': a['dos'][r]} if 'dos' in a else a))]; T[r] = z[0]
        return T
def groupes(corps):
    """Points of the body that can stop the light in front of the face: the seven bars that bend, the rest of the cage, the hands and their irons. Not the skull."""
    g = {x.index: x.name for x in corps.vertex_groups}; inv = M.TETE.inverted(); out = []
    for v in corps.data.vertices:
        n = g[max(v.groups, key=lambda z: z.weight).group]; p = inv @ v.co
        if n.startswith(('barreau', 'main_', 'd0', 'd1', 'd2', 'd3', 'd4', 'fer_')) or n == 'tete' and (math.hypot(p.x, p.y / 1.06) > .488 and not (abs(p.x) < .34 and p.y < 0 and p.z < .34) or p.z > .50 or p.z < -.80 and math.hypot(p.x, p.y) > .33): out.append(v.index)
    return out
_o = {}
def ombres(S):
    if S.name not in _o: c = S.objects['Gardien_Corps']; _o[S.name] = Ombres(c, groupes(c))
    return _o[S.name]
_c = {}
def carte(S, sens, depart):
    """Hit times of the ground, as an image laid on the world: red the second, green 1 where the light came."""
    if 'im' in _c: return _c['im']
    x0, y0, x1, y1 = ZONE; nx, ny = round((x1 - x0) / MAILLE), round((y1 - y0) / MAILLE); X, Y = np.meshgrid(x0 + (np.arange(nx) + .5) * MAILLE, y0 + (np.arange(ny) + .5) * MAILLE); T = ombres(S).quand(np.c_[X.ravel(), Y.ravel(), np.zeros(nx * ny)]).reshape(ny, nx); ok = T < 98
    for _ in range(2): Q = np.pad(ok * 1., 2, mode='edge'); ok = sum(Q[i:i + ny, j:j + nx] for i in range(5) for j in range(5)) > 12.5      # no stray row at grazing light
    Z = np.where(ok, T, 99.)
    for _ in range(6):                                                            # the time runs over the border, so that the picture can be read between two points
        Q = np.pad(Z, 1, constant_values=99.); v = np.min([Q[1:-1, :-2], Q[1:-1, 2:], Q[:-2, 1:-1], Q[2:, 1:-1]], 0); Z = np.where(Z > 98, v, Z)
    im = bpy.data.images.new('FX_Touche', nx, ny, alpha=False, float_buffer=True, is_data=True); im.pixels.foreach_set(np.stack([Z, ok * 1., Z * 0, Z * 0 + 1], -1).astype('f').ravel()); im.update(); _c.update(im=im, T=np.where(ok, Z, 1e9), sens=np.array(sens)[:2, :2], dep=np.array(depart)[:2]); return im
def lire(q):
    """Hit time at world points (n, 2)."""
    p = (np.asarray(q) - _c['dep']) @ _c['sens']; i = np.clip(((p - ZONE[:2]) / MAILLE).astype(int), 0, np.array(_c['T'].shape)[::-1] - 1); hors = (p < ZONE[:2]).any(1) | (p > ZONE[2:]).any(1); return np.where(hors, 1e9, _c['T'][i[:, 1], i[:, 0]])
TEMPS = []
def blanchir(m, sol=True, tombe=False):
    """Turn a stone material to chalk where and when the light came: from the image for what lies on the ground, from the attribute `touche` for the blocks."""
    N, L = m.node_tree.nodes, m.node_tree.links; p = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    def nd(t, e={}, **k):
        n = N.new('ShaderNode' + t); [setattr(n, a, v) for a, v in k.items()]
        for a, v in e.items(): L.new(v, n.inputs[a]) if hasattr(v, 'links') else setattr(n.inputs[a], 'default_value', v)
        return n
    ma = lambda op, x, y=0., z=0.: nd('Math', {0: x, 1: y, 2: z}, operation=op).outputs[0]; mr = lambda v, a, b: nd('MapRange', {0: v, 1: a, 2: b}, interpolation_type='SMOOTHSTEP').outputs[0]
    if sol:
        a = nd('Attribute', attribute_name='repos').outputs['Vector']; R, d = _c['sens'], _c['dep']; s = nd('SeparateXYZ', {0: a}); x, y = (ma('SUBTRACT', s.outputs[i], float(d[i])) for i in (0, 1)); u = [ma('MULTIPLY_ADD', x, float(R[0, i]), ma('MULTIPLY', y, float(R[1, i]))) for i in (0, 1)]; de = nd('SeparateColor', {0: nd('TexNoise', {'Vector': a, 'Scale': .8, 'Detail': 5., 'Roughness': .6}).outputs['Color']}).outputs; uv = nd('CombineXYZ', {i: ma('DIVIDE', ma('SUBTRACT', ma('MULTIPLY_ADD', de[i], 1.5, u[i]), ZONE[i] + .75), ZONE[i + 2] - ZONE[i]) for i in (0, 1)}).outputs[0]; t = nd('SeparateColor', {0: nd('TexImage', {'Vector': uv}, image=_c['im'], extension='EXTEND').outputs[0]}).outputs; quand, ici = t[0], ma('MULTIPLY', mr(t[1], .30, .70), ma('SUBTRACT', 1., mr(nd('VectorMath', {0: nd('CombineXYZ', {0: u[0], 1: ma('ADD', u[1], 4.)}).outputs[0]}, operation='LENGTH').outputs['Value'], *LOINTAIN)))
    else: a = nd('TexCoord').outputs['Object']; quand = nd('Attribute', attribute_name='touche').outputs['Fac']; ici = mr(nd('Attribute', attribute_name='touche_ici').outputs['Fac'], .25, .75)
    T = N.new('ShaderNodeValue'); TEMPS.append(T); n1 = nd('TexNoise', {'Vector': a, 'Scale': 2.3, 'Detail': 6., 'Roughness': .62}).outputs[0]; n2 = nd('TexNoise', {'Vector': a, 'Scale': 14., 'Detail': 4.}).outputs[0]; age = ma('SUBTRACT', ma('SUBTRACT', T.outputs[0], quand), ma('MULTIPLY', n1, .45)); w = ma('MULTIPLY', ma('MULTIPLY', mr(age, 0., PRISE), ici), ma('MULTIPLY_ADD', mr(n1, .36, .60), .45, .55))
    if p.inputs['Metallic'].links: w = ma('MULTIPLY', w, ma('SUBTRACT', 1., p.inputs['Metallic'].links[0].from_socket))      # the irons stay iron
    if tombe: w = ma('MULTIPLY', w, ma('SUBTRACT', 1., mr(ma('MULTIPLY_ADD', n1, 1.2, T.outputs[0]), TOMBE[0] + .6, TOMBE[1])))
    lk = p.inputs['Base Color'].links; b = lk[0].from_socket if lk else None; g = nd('VectorMath', {0: (*CRAIE,), 'Scale': ma('MULTIPLY_ADD', n2, 1.1, .45)}, operation='SCALE').outputs[0]; g = nd('VectorMath', {0: g, 'Scale': mr(nd('RGBToBW', {0: b}).outputs[0], .004, .016)}, operation='SCALE').outputs[0] if b and sol else g; x = nd('Mix', {0: w, 7: g}, data_type='RGBA'); L.new(b, x.inputs[6]) if b else setattr(x.inputs[6], 'default_value', p.inputs['Base Color'].default_value); L.new(x.outputs[2], p.inputs['Base Color'])
    nk = p.inputs['Normal'].links; bu = nd('Bump', {'Height': ma('MULTIPLY', w, n2), 'Distance': .10, 'Strength': .8}); L.new(nk[0].from_socket, bu.inputs['Normal']) if nk else None; L.new(bu.outputs[0], p.inputs['Normal']); return m
class Phare:
    """The lamp, the mist it wakes, the chalk on the blocks."""
    def __init__(s, S, sens, depart):
        s.S, s.sens, s.dep = S, sens, depart; c = S.objects['Gardien_Corps']; carte(S, sens, depart); O = ombres(S); l = bpy.data.lights.new('FX_Phare', 'SPOT'); l.color = COULEUR; l.spot_size = math.radians(ANGLE); l.spot_blend = FONDU; l.shadow_soft_size = .018; l.volume_factor = VOLUME; s.l = bpy.data.objects.new('FX_Phare', l); S.collection.objects.link(s.l)
        T = O.quand(np.array([v[:] for v in O.V]) + np.array([n[:] for n in O.n]) * .05, dos=np.array([n[:] for n in O.n])); s.bt = T; n = len(c.data.vertices); t, i = np.full(n, 99.), np.zeros(n); t[O.bl] = np.where(T < 98, T, 9.); i[O.bl] = T < 98
        for k_, v in (('touche', t), ('touche_ici', i)): c.data.attributes.new(k_, 'FLOAT', 'POINT').data.foreach_set('value', v.astype('f'))
        bl = set(map(int, O.bl)); import bmesh
        def part(nom, g):                                                         # same points, same bones
            e = c.copy(); e.data = c.data.copy(); e.name = nom; S.collection.objects.link(e); b = bmesh.new(); b.from_mesh(e.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[v for v in b.verts if v.index not in g], context='VERTS'); b.to_mesh(e.data); b.free(); return e
        def seul(nom, l, o, etat): k = bpy.data.collections.new(nom); k.objects.link(o); k.collection_objects[0].light_linking.link_state = etat; setattr(l.light_linking, nom, k)
        s.ec = part('FX_Ecran', set(groupes(c))); s.bc = part('FX_Blocs', bl); [setattr(v, 'co', v.co + v.normal * .004) for v in s.bc.data.vertices]      # the lamp ignores the body, or the skull would stop it and the bars, half a metre away, would burn white: a copy of the bars and hands stops it, a copy of the blocks receives it
        v = bpy.data.lights.new('FX_Barreaux', 'SPOT'); v.color, v.spot_size, v.spot_blend, v.shadow_soft_size, v.volume_factor = l.color, l.spot_size, l.spot_blend, .03, 0.; s.m = bpy.data.objects.new('FX_Barreaux', v); S.collection.objects.link(s.m); s.m.parent = s.l      # the same light, a hundred times weaker, for the mask and the hands
        for q in (s.l, s.m): seul('blocker_collection', q, c, 'EXCLUDE')
        seul('receiver_collection', s.l, c, 'EXCLUDE'); seul('receiver_collection', s.m, c, 'INCLUDE'); [blanchir(c.material_slots[j].material, False, True) for j in {p.material_index for p in c.data.polygons if p.vertices[0] in bl}]; s.v = s.visage_(); s.souffle()
    def visage_(s): l = bpy.data.lights.new('FX_Visage', 'POINT'); l.color = (.06, .82, .78); l.shadow_soft_size = .10; l.use_shadow = False; o = bpy.data.objects.new('FX_Visage', l); s.S.collection.objects.link(o); return o
    def souffle(s):
        m = bpy.data.materials['Brume']; N, L = m.node_tree.nodes, m.node_tree.links; vs = next(n for n in N if n.type == 'VOLUME_SCATTER')
        def nd(t, e={}, **k):
            n = N.new('ShaderNode' + t); [setattr(n, a, v) for a, v in k.items()]
            for a, v in e.items(): L.new(v, n.inputs[a]) if hasattr(v, 'links') else setattr(n.inputs[a], 'default_value', v)
            return n
        ma = lambda op, x, y=0., z=0.: nd('Math', {0: x, 1: y, 2: z}, operation=op).outputs[0]; mr = lambda v, a, b, c=0., d=1.: nd('MapRange', {0: v, 1: a, 2: b, 3: c, 4: d}, interpolation_type='SMOOTHSTEP').outputs[0]; ve = lambda op, **k: nd('VectorMath', {0 if a == 'a' else 1 if a == 'b' else a: v for a, v in k.items()}, operation=op)
        pos = nd('NewGeometry').outputs['Position']; s.n0 = ve('SUBTRACT', a=pos); r = s.n0.outputs[0]; d = ve('LENGTH', a=r).outputs['Value']; u = ve('NORMALIZE', a=r).outputs[0]; s.n1 = ve('DOT_PRODUCT', a=u); c = s.n1.outputs['Value']; s.w0, s.w1, s.f = (N.new('ShaderNodeValue') for _ in range(3))
        fil = nd('TexNoise', {'Vector': u, 'W': s.w0.outputs[0], 'Scale': 6.5, 'Detail': 3., 'Roughness': .55}, noise_dimensions='4D').outputs[0]      # threads: only the direction counts, so they run along the rays
        re = nd('TexNoise', {'Vector': pos, 'W': s.w1.outputs[0], 'Scale': .42, 'Detail': 4., 'Roughness': .58, 'Distortion': .9}, noise_dimensions='4D').outputs[0]
        k = ma('MULTIPLY', mr(fil, .40, .62, .10, 1.9), mr(re, .36, .64, .06, 2.0)); cone = mr(c, math.cos(math.radians(52)), math.cos(math.radians(36))); q = ma('MULTIPLY', cone, ma('SUBTRACT', 1., mr(d, *PORTEE))); q = ma('MULTIPLY', q, ma('MULTIPLY', ma('MINIMUM', ma('POWER', ma('DIVIDE', d, 8.), 1.5), 1.2), mr(d, 1.2, 4.)))      # thinner close to the lamp, where the light is a hundred times stronger
        s.g = N.new('ShaderNodeValue'); fond = ma('MULTIPLY', vs.inputs['Density'].links[0].from_socket, ma('SUBTRACT', 1., ma('MULTIPLY', ma('MULTIPLY', cone, s.g.outputs[0]), ma('SUBTRACT', 1., ma('MULTIPLY', mr(re, .36, .64, .12, 1.), mr(d, 1.5, 5.)))))); L.new(ma('ADD', fond, ma('MULTIPLY', ma('MULTIPLY', q, k), s.f.outputs[0])), vs.inputs['Density'])      # the still mist would fill the cone with one flat colour: the same eddies tear it
    def image(s, t):
        f = force(t); a, d = lampe(t); a, d = s.dep + s.sens @ a, s.sens @ d; vit = 1 + .10 * math.sin(math.tau * 3.1 * t) + .07 * math.sin(math.tau * 7.7 * t + 1) + .05 * noise.noise(V((t * 9., 2., 5.))); s.l.data.energy = PUISSANCE * f * vit; s.m.data.energy = 85. * f * vit; s.l.hide_render = s.m.hide_render = f <= 0; s.l.location = a; s.l.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        s.n0.inputs[1].default_value = a; s.n1.inputs[1].default_value = d; s.w0.outputs[0].default_value = t * .55; s.w1.outputs[0].default_value = t * .30; voile = 1 - FACE * float(lisse(d.dot((s.S.camera.matrix_world.translation - a).normalized()), .72, .96)); s.l.data.volume_factor = VOLUME * voile; s.f.outputs[0].default_value = DENSITE * voile * min(f * 1.1, 1.); s.g.outputs[0].default_value = min(f * 1.4, 1.); _, h = tete(t); s.v.location = s.dep + s.sens @ h(V((-.05, -1.05, -.62))); s.v.data.energy = 24. * float(np.interp(t, (3.4, 4.45, 4.55, 4.85, 5.1, 9.0, 9.15), (0., .35, 1., 1., .5, .5, 0.))) * vit
        for n in TEMPS: n.outputs[0].default_value = t
        s.ec.hide_render = f <= 0
if __name__ == '__main__':                                                        # b.sh phare.py : the player (2.2 m) on his way through Cage is never in the light; map of the shelters
    bpy.ops.wm.open_mainfile(filepath=os.path.join(M.TR, 'anime.blend')); corps = bpy.data.objects[M.NOM]; O = Ombres(corps, groupes(corps)); K = np.array(C.TRAJET['Cage']); pts = np.array([(r * math.cos(a), r * math.sin(a), z) for z in (.1, .8, 1.5, 2.2) for r, a in ((0, 0), *((.35, k * math.tau / 6) for k in range(6)))]); mal = []
    print('ouverture du masque : %.0f %% des directions, de %.0f a %.0f degres en largeur' % (O.gobo.mean() * 100, *(math.degrees(math.atan((k + .5) / O.N * 2 * O.OUV - O.OUV)) for k in np.nonzero(O.gobo.sum(0) > 6)[0][[0, -1]])))
    for z in O.pas_:
        p = np.array([np.interp(z[0], K[:, 0], K[:, k]) for k in (1, 2)]); k = O.passe(pts + (*p, 0), z)
        if k.any(): mal.append((round(float(z[0]), 2), int(k.sum()), p.round(1).tolist()))
    gx, gy = np.arange(-11, 11.1, .5), np.arange(-16, -3.9, .5); G = np.array([(x, y, h) for y in gy for x in gx for h in (.1, 1.1, 2.2)]); T = O.quand(G).reshape(len(gy), len(gx), 3).min(2); print('. jamais eclaire de 0 a 2,2 m ; sinon la seconde ou la lumiere arrive ; x de -11 a 11'); [print('%6.1f ' % y + ''.join('  .' if v > 98 else ' %2.0f' % (v * 10 % 100) for v in l)) for y, l in zip(gy, T)]
    print('phare : ok' if not mal else f'JOUEUR ECLAIRE {mal[:8]}'); sys.exit(bool(mal))
