"""effets.py : what the ground does under a giant. Used by scene.py: Effets(S, clip, sens, depart) once, then .image(t) before every picture.
    cratere     slabs broken, sunk, heaved and tilted around a blow; the hole is real
    sillon      trench ploughed by a dragged block, slabs pushed on both sides
    poussiere   low, heavy, rolls outwards, falls back slowly
    eclats      stones of very unequal sizes, they bounce and stay
    etincelles  cold, where iron scrapes stone
No simulation: every piece is a function of the time and of a fixed seed. The numbers to take to Unity are all below; metres, seconds, and the space of the creature (it looks towards -y).
The slabs are the cells of the floor itself, cut along its own joints: a piece keeps, as texture coordinate, the place it had before it broke (attribute `repos`). In Unity: same trick with the world position given to Sol.shader."""
import bpy, math, os, sys, numpy as np
from mathutils import Vector as V, Matrix, noise
ICI = os.path.dirname(os.path.abspath(__file__)); G_ = 9.8; sys.path[:0] = [ICI, os.path.join(ICI, '..', '..', 'commun')]
import modele as M, clips as C, herse as H, phare as F_
PIEDS = [(H.CENTRE[0] + H.TRACTIONS[0][1] * math.sin(math.radians(a)), H.CENTRE[1] + H.TRACTIONS[0][1] * math.cos(math.radians(a))) for a in H.AZ]; DEDANS = [(H.CENTRE[0] + H.TRACTIONS[-1][2] * math.sin(math.radians(a)), H.CENTRE[1] + H.TRACTIONS[-1][2] * math.cos(math.radians(a))) for a in H.AZ]      # Herse: where each bar comes out, where it ends
# ------------------------------------------------------------ numbers for Unity
EPAIS = .34                                                                       # thickness of a slab
ONDE = 26.                                                                        # m/s: the shock runs through the paving, the slabs do not all jump at once
CRATERES = dict(                                                                  # time, x, y, radius, depth, height the slabs jump (m), stones thrown, dust (1: a block falls from fifteen metres)
    Attaque=[dict(t=C.IMPACT - .02, x=-1.1, y=-6.85, r=2.75, prof=.80, saut=2.4, eclats=260, poussiere=1.)],
    Pietinement=[dict(t=C.ECRASE, x=1.48, y=-2.45, r=2.45, prof=.52, saut=1.7, eclats=190, poussiere=.50)],
    Moulinet=[dict(t=1.22, de='patte_L', r=1.15, prof=.24, saut=.45, eclats=40, poussiere=.30), *(dict(t=C.quand(a), de='patte_R', r=.80, prof=.14, saut=.26, eclats=14, poussiere=.14) for a, _ in C.APPUIS[1:]),
        dict(t=9.70, de='bloc_R', r=2.7, prof=.85, saut=2.2, eclats=240, poussiere=1.), dict(t=9.86, de='bloc_L', r=2.1, prof=.55, saut=1.3, eclats=130, poussiere=.7), dict(t=C.GENOU_M, de='jambe_R', r=1.25, prof=.26, saut=.7, eclats=60, poussiere=.5)],
    Fleau=[dict(t=C.TAPE, de='patte_L', r=1.35, prof=.28, saut=.55, eclats=50, poussiere=.35), dict(t=C.PLANTE - .02, de='bloc_R', r=3.1, prof=1.05, saut=2.8, eclats=320, poussiere=1.1), *(dict(t=t, de='bloc_R', r=1.2, prof=.1, saut=.25, eclats=24, poussiere=.22) for t in (6.12, 6.92, 8.85))],
    Herse=[dict(t=C.FICHE - .02, de='bloc_R', r=2.0, prof=.60, saut=1.5, eclats=130, poussiere=.6), dict(t=C.FICHE + .05, de='bloc_L', r=1.9, prof=.55, saut=1.4, eclats=120, poussiere=.55), *(dict(t=H.SORTENT + r + .03, x=x, y=y, r=1.0, prof=.34, saut=1.1, eclats=14, poussiere=.13) for r, (x, y) in zip(H.RETARD, PIEDS)), dict(t=H.TOMBENT + .85, x=H.CENTRE[0], y=H.CENTRE[1], r=2.1, prof=.14, saut=.22, eclats=40, poussiere=.45)],
    Cage=[dict(t=C.POSE[c] - .02, de='bloc_' + c, r=2.1, prof=.60, saut=1.6, eclats=150, poussiere=.7) for c in 'RL'],
    Chute=[dict(t=C.CONTACTS['bassin'] - .02, de='bassin', r=1.7, prof=.26, saut=1.6, eclats=110, poussiere=.32), dict(t=C.CONTACTS['torse'] - .02, de='thorax', r=2.6, prof=.48, saut=2.4, eclats=240, poussiere=.50), *(dict(t=C.CONTACTS['bras'] - .02, de='main_' + c, r=1.15, prof=.20, saut=1.0, eclats=44, poussiere=.18) for c in 'LR'), *(dict(t=C.CONTACTS['blocs'] - .02, de='bloc_' + c, r=2.4, prof=.95, saut=2.6, eclats=230, poussiere=.55) for c in 'LR'), dict(t=C.CONTACTS['tete'] - .02, de='tete', r=1.45, prof=.46, saut=1.3, eclats=90, poussiere=.22)])      # de: the place is read in the clip, under this bone
SILLONS = dict(                                                                   # block, from, to (s), share of the block that bites, depth (m)
    Attaque=[dict(c='R', t0=4.05, t1=5.50, large=.72, prof=.20)],
    Moulinet=[dict(c=c, t0=1.0, t1=9.9, large=.86, vers=-1) for c in 'RL'] + [dict(c=c, t0=a, t1=15.0, large=.72, prof=.20) for c, a in (('R', 12.95), ('L', 13.1))],
    Fleau=[dict(c='R', t0=C.ARRACHE + .04, t1=11.3, large=.86)],
    Herse=[dict(c=c, t0=H.SORTENT - .1, t1=8.3, large=.80) for c in 'RL'] + [dict(c=c, t0=10.4, t1=11.45, large=.70, prof=.18) for c in 'RL'],
    Cage=[dict(c=c, t0=12.40, t1=14.0, large=.80) for c in 'RL'],
    Chute=[dict(c=c, t0=C.K_(12.2), t1=C.K_(15.2), large=.80) for c in 'RL'])      # without prof: as deep as the block really is in the clip. vers: the side that gets most of the dust, -1 to the right of its way
FISSURES = dict(                                                                  # a crack that runs through the paving and opens it: second, from, to, metres a second, half width, depth
    Fleau=[dict(t=C.TAPE + .02, de=(1.75, -4.6), a=(-.2, -18.0), v=14., w=.38, pr=.95), *(dict(t=C.TAPE + .06 + r / 14., de=p, a=q, v=11., w=.17, pr=.55) for r, p, q in ((3.0, (1.15, -7.6), (2.9, -9.1)), (5.6, (.75, -10.2), (-1.3, -11.7)), (7.6, (.45, -12.2), (2.3, -14.0))))],
    Herse=[dict(t=C.FICHE + .04 + .03 * (s > 0), de=(s * 3.35, -7.3), a=(s * 3.0, -7.9), v=9., w=.17, pr=.5) for s in (-1, 1)] + [dict(t=C.FICHE + .12, g=9. * s + e, arc=(*H.CENTRE, H.TRACTIONS[0][1], s * 34., e), v=14., w=.24, pr=.70) for s, e in ((-1, -178.), (1, 178.), (-1, 0.), (1, 0.))] + [dict(t=0., g=p[0] * 5, quand=H.quand, de=p, a=q, v=9., w=.19, pr=.50) for p, q in zip(PIEDS, DEDANS)],
    Cage=[dict(t=C.POSE[c] + .02, g=3. * s + x, de=(s * 5.4, -8.8), a=(s * (5.4 + x), y), v=11., w=.18, pr=.5) for c, s in (('L', 1), ('R', -1)) for x, y in ((-3.6, -11.9), (2.9, -12.6))],
    Chute=[dict(t=C.CONTACTS['torse'] + .02, de=p, a=q, v=15., w=w, pr=pr) for p, q, w, pr in (((1.6, -9.), (8.6, -6.6), .26, .7), ((-1.6, -8.6), (-8.9, -7.4), .28, .7), ((1.2, -6.2), (6.4, -2.6), .18, .5), ((-1.2, -5.8), (-6.2, -1.6), .18, .5), ((.5, -13.2), (1.6, -20.), .24, .65), ((-.6, -13.2), (-3.4, -18.6), .17, .5))])
ETINCELLES = dict(                                                                # time, x, y, how many, speed; a blow of iron on stone, white blue
    Attaque=[(C.IMPACT - .02, -1.1, -6.85, 130, 9.)], Pietinement=[(C.ECRASE + .03, 2.1, -1.9, 26, 4.5)], Moulinet=[(9.70, None, 'bloc_R', 110, 9.), (9.86, None, 'bloc_L', 50, 7.)], Fleau=[(C.PLANTE - .02, None, 'bloc_R', 140, 10.)],
    Herse=[(C.FICHE - .02, None, 'bloc_R', 60, 8.), (C.FICHE + .05, None, 'bloc_L', 60, 8.)] + [(H.SORTENT + r + .02, x, y, 7, 5.) for r, (x, y) in zip(H.RETARD, PIEDS)],
    Cage=[(C.POSE[c] - .02, None, 'bloc_' + c, 60, 8.) for c in 'RL'] + [(C.CLAQUE + .01, None, 'barreau3_b', 120, 7.)],
    Chute=[(C.CONTACTS['blocs'] - .02, None, 'bloc_' + c, 90, 9.) for c in 'RL'])
LUMIERE = dict(Cage=dict(n=1100, blocs=520, poudre=190))                        # cold light of phare.py: chips it tears off the ground and off the blocks, puffs of powder
GRAVIER = dict(                                                                   # loose gravel that jumps while the blow is coming: x, y, inner and outer radius, from, to (s)
    Attaque=(-1.1, -6.85, 0., 3.4, .7, C.IMPACT), Pietinement=(1.48, -2.45, .6, 2.8, .4, C.ECRASE), Moulinet=(*C.AXE, 3.2, 7.4, .55, 2.6), Fleau=(C.PLANT[0], C.PLANT[1] + .5, 0., 3.4, C.TAPE + .68, C.PLANTE), Herse=(*H.CENTRE, 4.2, 6.5, H.POINTENT - .2, H.SORTENT + .2), Cage=(0., -9., 0., 6., C.OUVRE - .1, C.FAISCEAU + .1), Chute=(0., -8.5, 0., 6.5, C.CULBUTE + .2, C.SOLC + .1))
NAIT = ('Fleau', 'Herse')                                                         # here the gravel is not there before: the crack throws it up
SECOUSSE = dict(Moulinet=(1.24, 4.0, 6.9, .17, 5.2), Herse=(H.POINTENT, 4.2, 6.4, .14, H.SORTENT + 1.))                                  # his foot comes down: a ring of paving jumps, there where the blocks are about to pass, and shakes until they come. Second, inner and outer radius, height of the jump, the slabs broken after this second do not move
CENTRE = dict(Chute=(0., -9.4, 14.2), Cage=(0., -10.2, 13.2), Fleau=(-2., -9.5, 14.5), Herse=(*H.CENTRE, 11.5))                                            # middle and half side of the paving that can break, when the mean of the blows does not do
SIGNE = dict(Attaque=[('bloc_R', C.SOL['Attaque'])], Pietinement=[('patte_R', C.SOL['Pietinement'])], Fleau=[('bloc_R', C.SOL['Fleau'])], Cage=[('bloc_' + c, (*C.LOIN[c], 1.8, C.LACHE - .75, C.POSE[c])) for c in 'RL'])                               # whose shadow warns; clips.SOL says where and when
OMBRE = dict(Chute=(C.CULBUTE - .55, C.CONTACTS['bras'], 1.15))                       # the shadow of the whole body and of the two blocks: from, to (s), how many seconds ahead of him it runs at first
VAGUE = dict(Chute=dict(t=C.CONTACTS['bassin'], suite=.030, v=12., h=2.3, tau=6., loin=12.5, duree=.95))      # wave of slabs that leaves the whole body, not a point: second, delay for each metre from the hips to the head, m/s, height near him, metres over which it dies, last metre, seconds in the air
PLAQUES = 2.1                                                                     # metres between two of the great plates that come up in one piece
SILLAGE = dict(v=(8., 17.), h=(1.6, 4.2), n=62)                                   # torn mist behind a block: from which speed to which one it grows (m/s), up to which height, rags in a second
P_VIE, P_LARGE, P_HAUT = (1.5, 2.9), (.7, 1.9), .40                              # dust: life (s), size when born and when it dies (m), height it climbs to (m)
# ------------------------------------------------------------ small tools
lis = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def rotations(axe, angle):
    """(n, 3) unit axes, (n) angles -> (n, 3, 3)."""
    a = axe / np.maximum(np.linalg.norm(axe, axis=1, keepdims=True), 1e-9); s, c = np.sin(angle), np.cos(angle); K = np.zeros((len(a), 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 2] = -a[:, 2], a[:, 1], -a[:, 0]; K -= K.transpose(0, 2, 1); return np.eye(3) + s[:, None, None] * K + (1 - c)[:, None, None] * (K @ K)
def coupe(P, n, d):
    """Convex polygon P kept where p.n <= d."""
    out = []; h = P @ n - d
    for i in range(len(P)):
        j = (i + 1) % len(P)
        if h[i] <= 0: out.append(P[i])
        if (h[i] < 0) != (h[j] < 0) and h[i] != h[j]: out.append(P[i] + (P[j] - P[i]) * (h[i] / (h[i] - h[j])))
    return np.array(out)
aire = lambda P: .5 * float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]))
def graines(cx, cy, w, ech=.95):
    """Seeds of the slabs drawn by the floor of decor.py, read through the same Voronoi node."""
    nt = bpy.data.node_groups.new('graines', 'GeometryNodeTree'); [nt.interface.new_socket('Geometry', in_out=x, socket_type='NodeSocketGeometry') for x in ('INPUT', 'OUTPUT')]; N, L = nt.nodes, nt.links; a, b = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = ech; L.new(N.new('GeometryNodeInputPosition').outputs[0], v.inputs['Vector'])
    s = N.new('GeometryNodeStoreNamedAttribute'); s.data_type = 'FLOAT_VECTOR'; s.inputs['Name'].default_value = 'graine'; L.new(a.outputs[0], s.inputs['Geometry']); L.new(v.outputs['Position'], s.inputs['Value']); L.new(s.outputs[0], b.inputs[0]); g = np.arange(-w - 1, w + 1, .10); X = np.stack(np.meshgrid(cx + g, cy + g), -1).reshape(-1, 2)
    me = bpy.data.meshes.new('graines'); me.vertices.add(len(X)); me.vertices.foreach_set('co', np.c_[X, np.zeros(len(X))].astype('f').ravel()); o = bpy.data.objects.new('graines', me); bpy.context.scene.collection.objects.link(o); o.modifiers.new('g', 'NODES').node_group = nt; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); A = np.empty(len(X) * 3, 'f'); e.data.attributes['graine'].data.foreach_get('vector', A); bpy.data.objects.remove(o); return np.unique(A.reshape(-1, 3).astype(float).round(4), axis=0)
def cellules(cx, cy, w):
    """The slabs, as polygons, in a square of half side w."""
    S = graines(cx, cy, w); carre = np.array([(cx - w, cy - w), (cx + w, cy - w), (cx + w, cy + w), (cx - w, cy + w)], float); out = []
    for s in S:
        P = carre; d = np.linalg.norm(S - s, axis=1);
        for q in S[np.argsort(d)[1:46]]:
            n = 2 * (q - s)[:2]; P = coupe(P, n, float(q @ q - s @ s)) if len(P) > 2 else P
        if len(P) > 2 and aire(P) > .02: out.append(P)
    return out
# ------------------------------------------------------------ pieces: many small solids in one mesh, each with its own turn and place
class Pieces:
    """formes: [(vertices, faces, materials, texture place)] around their own centre, in the order of the pieces."""
    def __init__(s, nom, formes, mats, lisse=False):
        nv = [len(f[0]) for f in formes]; s.v = np.concatenate([f[0] for f in formes]); s.p = np.repeat(np.arange(len(formes)), nv); de = np.cumsum([0] + nv); F = [tuple(int(i) + int(de[k]) for i in q) for k, f in enumerate(formes) for q in f[1]]; me = bpy.data.meshes.new(nom); me.from_pydata([(0, 0, 0)] * len(s.v), [], F); me.polygons.foreach_set('material_index', np.concatenate([f[2] for f in formes]).astype('i')); me.polygons.foreach_set('use_smooth', [lisse] * len(F)); [me.materials.append(m) for m in mats]
        me.attributes.new('repos', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.concatenate([f[3] for f in formes]).astype('f').ravel()); s.me = me; s.o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(s.o)
    def poser(s, R, T, vu):
        x = np.einsum('nij,nj->ni', R[s.p], s.v) + T[s.p]; x[~vu[s.p]] = (0, 0, -6.); s.me.vertices.foreach_set('co', x.astype('f').ravel()); s.me.update()
def dalle(P, r, ep, casse):
    """A slab from its outline: walked face flat, edges chipped, sides broken. casse 0: still whole and in its place."""
    c = P.mean(0); Q = []; pas = .13
    for a, b in zip(P, np.roll(P, -1, 0)):
        n = max(int(np.linalg.norm(b - a) / pas), 1) if casse else 1; Q += [a + (b - a) * k / n for k in range(n)]
    Q = np.array(Q) - c; n = len(Q); L = np.maximum(np.linalg.norm(Q, axis=1), .05); u = Q / L[:, None]; g = r.uniform(0, 50)
    if not casse: z = [(Q - u * .008, 0.), (Q - u * .012, -ep)]
    else:
        f = lambda k, a: a * np.array([.5 + .9 * noise.noise(V((*(q * 3.1), g + k))) + .5 * noise.noise(V((*(q * 9.), g + k))) for q in Q]); e0 = np.clip(f(0, .075), .008, L * .5); e1, e2, e3 = f(3, .05), f(6, .10), f(9, .13); hz = lambda k, a: a * np.array([noise.noise(V((*(q * 4.), g + k))) for q in Q])
        z = [(Q - u * (e0 + .02)[:, None], 0.), (Q - u * np.minimum(e1, L * .4)[:, None], -ep * .15 + hz(1, .04) * min(ep * 3, 1)), (Q - u * np.minimum(e2 - .03, L * .4)[:, None], -ep * .5 + hz(2, .07) * min(ep * 3, 1)), (Q - u * np.minimum(e3 + .05, L * .6)[:, None], -ep + hz(4, .09) * min(ep * 3, 1))]
    v = np.concatenate([np.c_[q, np.broadcast_to(h, n)] for q, h in z]); m = len(z); F = [tuple(range(n)), tuple(range(m * n - 1, (m - 1) * n - 1, -1))] + [((k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n, k * n + i) for k in range(m - 1) for i in range(n)]
    t = v + (*c, 0.); t[:n, 2] = 0; return v, F, [0] + [1 if casse else 2] * (len(F) - 1), t, c
def brise(P, r, n):
    """A slab broken into about n pieces of very unequal sizes: a cut takes a corner off, and what is small breaks again as often as what is large."""
    L = [P]
    for _ in range(4 * n):
        if len(L) >= n: break
        L.sort(key=aire); q = L.pop(-1 if r.random() < .40 else int(r.integers(0, len(L)))); a = r.uniform(0, math.pi); d = np.array((math.cos(a), math.sin(a))); h = q @ d; m = h.min() + np.ptp(h) * r.uniform(.14, .55); x = [y for y in (coupe(q, d, m), coupe(q, -d, -m)) if len(y) > 2 and aire(y) > .004]; L += x if len(x) == 2 else [q]
    return L
def soude(P, Q):
    """Two slabs that share a joint, still held together by the mortar: one outline, or None."""
    proche = lambda a, b: np.abs(a - b).max() < .004
    for i in range(len(P)):
        for j in range(len(Q)):
            if proche(P[i], Q[(j + 1) % len(Q)]) and proche(P[(i + 1) % len(P)], Q[j]) and np.linalg.norm(P[i] - P[(i + 1) % len(P)]) > .25:
                V_ = [*np.roll(P, -i - 1, 0), *np.roll(Q, -j - 1, 0)[1:-1]]; k = 0
                while k < len(V_) and len(V_) > 4:                                # the outline goes in and straight back out: a second joint they share
                    if proche(V_[k - 1], V_[(k + 1) % len(V_)]): V_ = [v for z, v in enumerate(V_) if z not in (k, (k + 1) % len(V_))]; k = 0
                    else: k += 1
                return np.array(V_)
def pierre(r):
    """A stone: a hull cut by large planes, a few chips, no soft noise."""
    import bmesh; bm = bmesh.new(); bmesh.ops.convex_hull(bm, input=[bm.verts.new(V(r.normal(0, 1, 3) * (1.2, .85, .7)).normalized() * r.uniform(.75, 1.05)) for _ in range(13)]); [bm.verts.remove(v) for v in list(bm.verts) if not v.link_faces]
    for _ in range(3):
        d = V(r.normal(0, 1, 3)).normalized(); g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=d * r.uniform(.45, .7), plane_no=d, clear_outer=True); e = [x for x in g['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]; e and bmesh.ops.contextual_create(bm, geom=e)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.045, segments=1, affect='EDGES'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.index_update(); v = np.array([x.co[:] for x in bm.verts]); F = [tuple(x.index for x in f.verts) for f in bm.faces]; bm.free(); return v - v.mean(0), F
def pose_plat(v, F):
    """Turns a stone so that it lies on its largest face: on a corner it looks as if it floated."""
    n = [sum((V(v[f[k]] - v[f[0]]).cross(V(v[f[k + 1]] - v[f[0]])) for k in range(1, len(f) - 1)), V()) for f in F]; return np.array(max(n, key=lambda x: x.length).normalized().rotation_difference(V((0, 0, -1.))).to_matrix())
# ------------------------------------------------------------ materials
def arbre(nom, methode='DITHERED'): m = bpy.data.materials.new(nom); m.use_nodes = True; m.surface_render_method = methode; return m, m.node_tree.nodes, m.node_tree.links
def nd(N, L, t, e={}, **k):
    n = N.new(t); [setattr(n, a, v) for a, v in k.items()]
    for a, v in e.items(): L.new(v, n.inputs[a]) if hasattr(v, 'links') else setattr(n.inputs[a], 'default_value', v)
    return n
def mat_sol():
    """The floor of the game scene, but its drawing follows the slab."""
    m = bpy.data.materials['Sol'].copy(); N, L = m.node_tree.nodes, m.node_tree.links; a = nd(N, L, 'ShaderNodeAttribute', attribute_name='repos'); tc = next(n for n in N if n.type == 'TEX_COORD')
    for l in [l for l in L if l.from_node == tc]: L.new(a.outputs['Vector'], l.to_socket)
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); bu = next(n for n in N if n.type == 'BUMP'); f, h = (nd(N, L, 'ShaderNodeTexImage', {'Vector': nd(N, L, 'ShaderNodeVectorMath', {0: a.outputs['Vector'], 'Scale': e}, operation='SCALE').outputs[0]}, image=scan(k)).outputs[0] for k, e in (('Diffuse', .52), ('Displacement', .52)))      # the walked face has its grain and its wear too
    g = nd(N, L, 'ShaderNodeMapRange', {0: f, 1: .03, 2: .20, 3: .62, 4: 3.1}).outputs[0]; co = p.inputs['Base Color'].links[0].from_socket; L.new(nd(N, L, 'ShaderNodeVectorMath', {0: co, 'Scale': g}, operation='SCALE').outputs[0], p.inputs['Base Color']); L.new(nd(N, L, 'ShaderNodeBump', {'Height': h, 'Distance': .13, 'Strength': 1., 'Normal': bu.outputs[0]}).outputs[0], p.inputs['Normal']); return m
def scan(k): im = bpy.data.images.load(os.path.join(ICI, '..', 'ref', 'tex', f'dark_rock_02_{k}_2k.png'), check_existing=True); im.colorspace_settings.name = 'sRGB' if k == 'Diffuse' else 'Non-Color'; return im
def mat_pierre(nom, c1, c2, ech, relief):
    """Fresh break: the scanned rock already on the blocks (dark_rock_02, CC0), laid from three sides."""
    m, N, L = arbre(nom); p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); a = nd(N, L, 'ShaderNodeAttribute', attribute_name='repos').outputs['Vector']; T = {}
    for k, f in (('d', 'Diffuse'), ('h', 'Displacement'), ('r', 'Rough')):
        im = scan(f)
        for j, e in ((0, ech), (1, ech * 3.7)): T[k, j] = nd(N, L, 'ShaderNodeTexImage', {'Vector': nd(N, L, 'ShaderNodeVectorMath', {0: a, 'Scale': e}, operation='SCALE').outputs[0]}, image=im, projection='BOX', projection_blend=.25).outputs[0]
    ma = lambda op, x, y, z=0.: nd(N, L, 'ShaderNodeMath', {0: x, 1: y, 2: z}, operation=op).outputs[0]; g = ma('MULTIPLY_ADD', T['d', 0], .65, ma('MULTIPLY', T['d', 1], .35)); r = nd(N, L, 'ShaderNodeValToRGB', {0: g}); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .04, .30; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*c1, 1), (*c2, 1)
    L.new(r.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .82; p.inputs['Specular IOR Level'].default_value = .25; L.new(nd(N, L, 'ShaderNodeBump', {'Height': ma('MULTIPLY_ADD', T['h', 0], 1., ma('MULTIPLY', T['h', 1], .30)), 'Distance': relief, 'Strength': .9}).outputs[0], p.inputs['Normal']); return m
def mat_poussiere(nom='FX_Poussiere', c1=(.030, .032, .036, 1), c2=(.125, .128, .132, 1), lueur=.030):
    """One puff: torn by a noise that rolls, lit by the moon on its own round normal, never a smooth ball. Attributes: age 0..1, graine, force, sens (stretch)."""
    m, N, L = arbre(nom, 'BLENDED'); N.clear(); n_ = lambda t, e={}, **k: nd(N, L, 'ShaderNode' + t, e, **k); ma = lambda op, x, y=0., z=0.: n_('Math', {0: x, 1: y, 2: z}, operation=op).outputs[0]; at = lambda s: n_('Attribute', attribute_name=s).outputs['Fac']; mr = lambda v, a, b, c=0., d=1.: n_('MapRange', {0: v, 1: a, 2: b, 3: c, 4: d}, interpolation_type='SMOOTHSTEP').outputs[0]
    uv = n_('Attribute', attribute_name='uvp').outputs['Vector']; ag, gr, fo = at('age'), at('graine'), at('force'); r = n_('VectorMath', {0: uv}, operation='LENGTH').outputs['Value']; dec = n_('CombineXYZ', {0: ma('MULTIPLY', gr, 17.), 1: ma('MULTIPLY_ADD', ag, -1.1, ma('MULTIPLY', gr, 9.)), 2: ma('MULTIPLY_ADD', ag, .7, ma('MULTIPLY', gr, 5.))}).outputs[0]
    q = n_('VectorMath', {0: uv, 1: dec}, operation='ADD').outputs[0]; w = n_('TexNoise', {'Vector': q, 'Scale': 1.5, 'Detail': 2.}).outputs['Color']; q2 = n_('VectorMath', {0: q, 1: n_('VectorMath', {0: n_('VectorMath', {0: w, 1: (.5, .5, .5)}, operation='SUBTRACT').outputs[0], 'Scale': .42}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0]
    n1 = n_('TexNoise', {'Vector': q2, 'Scale': 1.25, 'Detail': 5., 'Roughness': .58}).outputs[0]; d = ma('SUBTRACT', ma('SUBTRACT', ma('ADD', mr(n1, .30, .70), .34), ma('MULTIPLY', r, 1.16)), ma('MULTIPLY', ma('POWER', ag, 1.4), .74)); z = n_('SeparateXYZ', {0: n_('NewGeometry').outputs['Position']}).outputs[2]
    al = ma('MULTIPLY', ma('MULTIPLY', mr(d, 0., .62), fo), ma('MULTIPLY', ma('MULTIPLY', mr(ag, 0., .05), mr(ag, 1., .30)), mr(z, -.05, .45))); s = n_('SeparateXYZ', {0: uv}); prof = ma('POWER', ma('MAXIMUM', ma('SUBTRACT', 1., ma('MULTIPLY', r, r)), .02), .5)
    no = n_('VectorTransform', {0: n_('CombineXYZ', {0: s.outputs[0], 1: s.outputs[1], 2: ma('MULTIPLY', prof, -.8)}).outputs[0]}, vector_type='NORMAL', convert_from='CAMERA', convert_to='WORLD').outputs[0]; bu = n_('Bump', {'Height': n1, 'Distance': .55, 'Strength': .34, 'Normal': no}).outputs[0]
    co = n_('Mix', {0: mr(n1, .32, .66), 6: c1, 7: c2}, data_type='RGBA').outputs[2]; di = n_('BsdfDiffuse', {'Color': co, 'Normal': bu}).outputs[0]; em = n_('Emission', {'Color': co, 'Strength': lueur}).outputs[0]; su = n_('AddShader', {0: di, 1: em}).outputs[0]; L.new(n_('MixShader', {0: al, 1: n_('BsdfTransparent').outputs[0], 2: su}).outputs[0], n_('OutputMaterial').inputs[0]); return m
def mat_etincelle():
    m, N, L = arbre('FX_Etincelle', 'BLENDED'); N.clear(); n_ = lambda t, e={}, **k: nd(N, L, 'ShaderNode' + t, e, **k); at = lambda s: n_('Attribute', attribute_name=s).outputs['Fac']; r = n_('ValToRGB', {0: at('age')}); e = r.color_ramp.elements; e[0].color, e[1].color = (.80, .93, 1, 1), (.04, .12, .42, 1); x = e.new(.35); x.color = (.30, .60, 1., 1); u = n_('SeparateXYZ', {0: n_('Attribute', attribute_name='uvp').outputs['Vector']}); ma = lambda op, x, y: n_('Math', {0: x, 1: y}, operation=op).outputs[0]
    k = n_('MapRange', {0: u.outputs[1], 1: -1., 2: .80, 3: 0., 4: 1.}).outputs[0]; w = ma('MULTIPLY', ma('POWER', k, 1.25), n_('MapRange', {0: u.outputs[1], 1: 1., 2: .72, 3: 0., 4: 1.}, interpolation_type='SMOOTHERSTEP').outputs[0]); x_ = ma('DIVIDE', u.outputs[0], ma('MAXIMUM', w, .001))      # w: half width along the way, nothing at the tail, widest near the head, round in front
    f = ma('MULTIPLY', ma('MAXIMUM', ma('SUBTRACT', 1., ma('MULTIPLY', x_, x_)), 0.), ma('MULTIPLY', at('force'), ma('ADD', ma('MULTIPLY', k, k), .06))); L.new(n_('AddShader', {0: n_('Emission', {'Color': r.outputs[0], 'Strength': f}).outputs[0], 1: n_('BsdfTransparent').outputs[0]}).outputs[0], n_('OutputMaterial').inputs[0]); return m
class Cartes:
    """n flat cards that face the lens; sorted from far to near at every image."""
    def __init__(s, nom, n, mat):
        s.n = n; me = bpy.data.meshes.new(nom); me.from_pydata([(0, 0, -6)] * (4 * n), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)]); me.materials.append(mat); s.uv = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float); [me.attributes.new(k, 'FLOAT', 'POINT') for k in ('age', 'graine', 'force')]; me.attributes.new('uvp', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.tile(np.c_[s.uv, np.zeros(4)], (n, 1)).astype('f').ravel()); s.me = me; s.o = bpy.data.objects.new(nom, me); s.o.visible_shadow = False; bpy.context.scene.collection.objects.link(s.o)
    def poser(s, P, X, Y, cam, vu, **a):
        """P: centres; X, Y: half sides (n, 3)."""
        o = np.argsort(-np.linalg.norm(P - cam, axis=1)); P, X, Y, vu = P[o], X[o], Y[o], vu[o]; c = (P[:, None] + X[:, None] * s.uv[None, :, :1] + Y[:, None] * s.uv[None, :, 1:]); c[~vu] = (0, 0, -6.); s.me.vertices.foreach_set('co', c.astype('f').ravel())
        for k, v in a.items(): s.me.attributes[k].data.foreach_set('value', np.repeat(v[o], 4).astype('f'))
        s.me.update(); s.o.hide_render = not vu.any()
class Signe:
    """The shadow of what is about to fall: the outline of the block (or of the foot) itself, straight below where it lands. Far up it is wide, pale and blurred; it draws in, hardens and darkens until the blow. It only takes light away: the joints stay in sight."""
    N, A = 90, 9
    def __init__(s, S, nom, sens, depart, k=0):
        s.nom, s.R0, s.d0 = nom, np.array(sens)[:2, :2], np.array(depart)[:2]; s.os, s.sol = SIGNE[nom][k]; n, a = s.N, s.A; me = bpy.data.meshes.new('signe'); me.from_pydata([(0, 0, 0)] * (1 + n * a), [], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(1 + i * n + k, 1 + (i + 1) * n + k, 1 + (i + 1) * n + (k + 1) % n, 1 + i * n + (k + 1) % n) for i in range(a - 1) for k in range(n)])
        me.attributes.new('noir', 'FLOAT', 'POINT'); s.me = me; s.o = bpy.data.objects.new('signe', me); S.collection.objects.link(s.o); s.o.visible_shadow = False; m, N, L = arbre('signe', 'BLENDED'); N.clear(); c = nd(N, L, 'ShaderNodeMix', {0: nd(N, L, 'ShaderNodeAttribute', attribute_name='noir').outputs['Fac'], 6: (1, 1, 1, 1), 7: (.36, .39, .46, 1)}, data_type='RGBA').outputs[2]; L.new(nd(N, L, 'ShaderNodeBsdfTransparent', {0: c}).outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0]); me.materials.append(m); C.G.OS or C.G.squelette()
        bloc = s.os[:4] == 'bloc'; o = S.objects['Gardien_Corps']; g = {x.index for x in o.vertex_groups if (x.name == s.os if bloc else x.name.startswith(('patte_' + s.os[-1], 'orteil')) and s.os[-1] in x.name.split('_')[-1])}      # its own points; toes included for the foot
        s.h = np.array(C.bloc_repos(s.os[-1]).translation if bloc else C.G.OS[s.os][1]); s.q = np.array([v.co[:] for v in o.data.vertices if max(v.groups, key=lambda z: z.weight).group in g]) - s.h
    def image(s, t):
        x, y, r, t0, t1 = s.sol; u = (t - t0) / (t1 - t0); s.o.hide_render = not 0 < u < 1
        if s.o.hide_render: return
        o = C.G.poser(C.place(C.CLIPS[s.nom][0](t)))[s.os]; q = (s.q @ np.array(o[1]).T)[:, :2]; q = (q - (q.min(0) + q.max(0)) / 2) @ s.R0.T; a = np.arange(s.N) * math.tau / s.N; D = np.c_[np.cos(a), np.sin(a)]
        l = np.linalg.norm(q, axis=1); b = np.round(np.arctan2(q[:, 1], q[:, 0]) / math.tau * s.N).astype(int) % s.N; R = np.array([max(l[np.abs((b - k + s.N // 2) % s.N - s.N // 2) <= 1].max(initial=.5), .5) for k in range(s.N)])
        w = u ** 1.4; f = .55 - .51 * w; e = np.linspace(0, 1, s.A); ray = np.clip(1 + f * (2 * e - 1), .02, None) * (1.30 - .28 * w); P = (R[None, :, None] * ray[:, None, None] * D[None]).reshape(-1, 2) + s.R0 @ (x, y) + s.d0; n = (1 - lis(e, 0, 1)) * (.36 + .64 * w) * min(u * 6, 1)
        s.me.vertices.foreach_set('co', np.r_[[(*(s.R0 @ (x, y) + s.d0), .02)], np.c_[P, np.full(len(P), .02)]].astype('f').ravel()); s.me.attributes['noir'].data.foreach_set('value', np.r_[n[0], np.repeat(n, s.N)].astype('f')); s.me.update()
class Ombre:
    """The same warning for a whole body: every point of him and of his blocks, seen from straight above, as he will be a moment later. At first it is ahead of him, wide, pale and blurred; it closes in, hardens and darkens until he lies on it."""
    Z, PAS = (-10., -21., 10., 3.), .08                                           # ground it can reach (space of the creature), size of a dot (m)
    def __init__(s, S, nom, sens, depart):
        s.nom = nom; x0, y0, x1, y1 = s.Z; s.n = round((y1 - y0) / s.PAS), round((x1 - x0) / s.PAS); me = bpy.data.meshes.new('ombre'); co = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; me.from_pydata([tuple(depart + sens @ V((x, y, .02))) for x, y in co], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(l, 'uv', c) for l, c in zip(u.data, ((0, 0), (1, 0), (1, 1), (0, 1)))]; s.o = bpy.data.objects.new('ombre', me); S.collection.objects.link(s.o); s.o.visible_shadow = False
        s.im = bpy.data.images.new('ombre', s.n[1], s.n[0], alpha=False, float_buffer=True, is_data=True); m, N, L = arbre('ombre', 'BLENDED'); N.clear(); c = nd(N, L, 'ShaderNodeMix', {0: nd(N, L, 'ShaderNodeTexImage', image=s.im, extension='CLIP').outputs[0], 6: (1, 1, 1, 1), 7: (.34, .37, .44, 1)}, data_type='RGBA').outputs[2]; L.new(nd(N, L, 'ShaderNodeBsdfTransparent', {0: c}).outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0]); me.materials.append(m)
        o = S.objects['Gardien_Corps']; g = {x.index: x.name for x in o.vertex_groups}; C.G.OS or C.G.squelette(); w = np.array([g[max(v.groups, key=lambda z: z.weight).group] for v in o.data.vertices]); P = np.array([v.co[:] for v in o.data.vertices]); s.p = [(n, P[w == n] - np.array(C.G.OS[n][1] if n[:4] != 'bloc' else C.bloc_repos(n[-1]).translation)) for n in set(w) if n in C.G.OS and not n.startswith(('long', 'anneau', 'bride', 'cheville', 'cassee', 'flanc'))]; f = [np.fft.fftfreq(s.n[0], s.PAS)[:, None], np.fft.rfftfreq(s.n[1], s.PAS)[None]]; s.f2 = f[0] ** 2 + f[1] ** 2
    def image(s, t):
        a, b, av = OMBRE[s.nom]; u = (t - a) / (b - a); s.o.hide_render = not 0 < u < 1.12
        if s.o.hide_render: return
        u = min(u, 1.); o = C.G.poser(C.place(C.CLIPS[s.nom][0](min(t + av * (1 - u), b + .06)))); q = np.concatenate([p @ np.array(o[n][1]).T + np.array(o[n][0]) for n, p in s.p if n in o])[:, :2]; i = ((q - s.Z[:2]) / s.PAS).astype(int); k = (i >= 1).all(1) & (i[:, 0] < s.n[1] - 1) & (i[:, 1] < s.n[0] - 1); G = np.zeros(s.n)
        for d in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): G[i[k, 1] + d[0], i[k, 0] + d[1]] = 1.
        flou = lambda G, r: np.fft.irfft2(np.fft.rfft2(G) * np.exp(-2 * math.pi ** 2 * r * r * s.f2), s.n); G = lis(flou(G, .10), .10, .42); G = np.clip(flou(G, .07 + .85 * (1 - u) ** 1.1), 0, 1) * (.42 + .58 * u ** 1.3) * min(u * 5, 1) * (1 - lis(t, b, b + .1)); s.im.pixels.foreach_set(np.repeat(G[..., None], 4, 2).astype('f').ravel()); s.im.update()
# ------------------------------------------------------------ the whole ground of a clip
def rebonds(z0, vz, t, sol, n=4, e=.34):
    """Height of a thrown thing and the share of its flat speed it still has, after up to n bounces. All in arrays."""
    z = np.zeros_like(t); d = np.zeros_like(t); reste = t.copy(); h, v = z0 - sol, vz.copy(); f = np.ones_like(t); fini = np.zeros(t.shape, bool)
    for k in range(n):
        T = (v + np.sqrt(np.maximum(v * v + 2 * G_ * h, 0))) / G_; dans = ~fini & (reste < T); z = np.where(dans, h + v * reste - .5 * G_ * reste ** 2, z); d = np.where(dans, d + f * reste, np.where(fini, d, d + f * T)); fini |= dans; reste = np.where(fini, reste, reste - T); v = np.where(fini, v, np.abs(v - G_ * T) * e); h = np.where(fini, h, 0.); f = np.where(fini, f, f * .55)
    return sol + np.maximum(z, 0), d, fini                                        # height, seconds of flight that carried it, still moving
class Effets:
    def __init__(s, S, nom, sens, depart, champ=16.):
        s.S, s.nom, r = S, nom, np.random.default_rng(7); s.R0 = np.array(sens)[:2, :2]; s.d0 = np.array(depart)[:2]; monde = lambda x, y: (s.R0 @ np.array((x, y), float)) + s.d0; s.nom = nom; s.monde = monde; s.cr = [dict(c, p=monde(*(s.sous(c['de'], c['t']) if 'de' in c else (c['x'], c['y'])))) for c in CRATERES.get(nom, [])]; s.si = [s.trace(z, monde) for z in SILLONS.get(nom, [])]; s.fi = [s.fissure(z) for z in FISSURES.get(nom, [])]
        ctr = monde(*C.AXE) if nom == 'Moulinet' else np.mean([c['p'] for c in s.cr] + [z['p'].mean(0) for z in s.si + s.fi], 0) if nom not in CENTRE else monde(*CENTRE[nom][:2]); W = 18. if nom == 'Moulinet' else CENTRE[nom][2] if nom in CENTRE else champ; s.ctr = ctr; CE = cellules(*ctr, W); dedans = np.array([np.abs(c.mean(0) - ctr).max() < W - 1.2 for c in CE]); mi = np.array([c.mean(0) for c in CE]); F_.carte(S, sens, depart) if nom in LUMIERE else None; D, t0, k, u, z_, l_ = s.champ(mi);
        # --- floor: every slab whole, and a frame of plain floor around
        F_.carte(S, sens, depart) if nom in LUMIERE else None; ms, mp = mat_sol(), mat_pierre('FX_Cassure', (.058, .060, .066), (.64, .65, .67), .62, .21); mf = mat_pierre('FX_Fond', (.010, .011, .013), (.080, .084, .094), .36, .20); [F_.blanchir(m) for m in (ms, mp, mf) if nom in LUMIERE]; sol = S.objects['Sol']; sol.hide_render = True
        F = [dalle(c, r, EPAIS, 0) for c in CE]; s.entier = Pieces('FX_Dalles', F, (ms, mp, mf)); s.ce = np.array([np.r_[f[4], 0.] for f in F]); s.hz = np.random.default_rng(3).random(len(CE)); B = 110.; x0, y0 = ctr; q = [(x0 - B, y0 - B, x0 + B, y0 - W), (x0 - B, y0 + W, x0 + B, y0 + B), (x0 - B, y0 - W, x0 - W, y0 + W), (x0 + W, y0 - W, x0 + B, y0 + W)]; v = np.array([(x, y, 0.) for a, b, c, d in q for x, y in ((a, b), (c, b), (c, d), (a, d))]); Pieces('FX_Cadre', [(v, [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11), (12, 13, 14, 15)], [0] * 4, v)], (ms,)).poser(np.eye(3)[None], np.zeros((1, 3)), np.array([True]))
        # --- the slabs that break: pieces with a last place, a jump, a moment
        s.casse = np.where((k > 0) & dedans, t0, 1e9); f, X = [], []
        def morceau(P, i, ep, g=0, u=(0., 0.)): e = dalle(P, r, ep, 1 if k[i] != 3 else 0); f.append(e); X.append((*e[4], i, g, *u))
        plaque = s.plaques(r, CE, mi, k, l_)
        for (i, *_), P in plaque: morceau(P, i, EPAIS * r.uniform(1., 1.2), 1)
        pris = {j for g, _ in plaque for j in g}
        for i in np.nonzero((s.casse > 1e8) & dedans)[0]:                         # the crack goes through the slabs: two halves, their lips come up
            c = s.fendre(CE[i], mi[i])
            if c: pris.add(i); s.casse[i] = c[0]; k[i] = 4; [morceau(P, i, EPAIS * r.uniform(.85, 1.1), 2, u) for u, P in c[1]]
        s.cache = s.casse.copy(); h, H = [], []                                   # the slabs a later blow will crush open at the crack too, until that blow
        for i in np.nonzero((s.casse < 1e8) & (k != 4))[0]:
            c = s.fendre(CE[i], mi[i])
            if c and c[0] < s.casse[i] - .2:
                s.cache[i] = c[0]
                for u, P in c[1]: e = dalle(P, r, EPAIS * r.uniform(.85, 1.1), 1); h.append(e); w = r.uniform(.10, .30); H.append((*e[4], c[0], s.casse[i], *u, w, r.uniform(.12, .26), r.uniform(.0, .05)))
        s.fh = np.array(H); s.fp = Pieces('FX_Levres', h, (ms, mp, mf)) if h else None
        for i in np.nonzero(s.casse < 1e8)[0]:
            if i in pris: continue
            n = (1 if r.random() < .22 else int(r.integers(8, 17))) if k[i] == 1 else (1 if r.random() < .42 else int(r.integers(4, 11))) if k[i] == 2 else 1
            for P in brise(CE[i], r, n): morceau(P, i, min(EPAIS * r.uniform(.75, 1.15), 1.0 * aire(P) ** .5) if n > 1 else EPAIS * r.uniform(.8, 1.15))
        X = np.array(X); s.f = f; s.pc = X[:, :2]; s.gros = X[:, 3] == 1; s.levre = X[:, 4:6]; s.morceaux(r, X[:, 2].astype(int), k); s.brise_ = Pieces('FX_Morceaux', f, (ms, mp, mf))
        # --- bottom of the holes and banks of crushed stone: one sheet
        if nom in VAGUE:                                                          # how far each slab is from the body that lies there, and when the wave reaches it
            z = VAGUE[nom]; o = C.G.poser(C.place(C.CLIPS[nom][0](C.CONTACTS['tete'] + .1))); q = lambda n: monde(*o[n][0][:2]); A = [(q('bassin'), q('thorax'), 1.1), (q('thorax'), q('tete'), 1.0), *((q('bras_' + c), q('main_' + c), .5) for c in 'LR'), *((q('bloc_' + c), q('bloc_' + c) + .01, 1.3) for c in 'LR')]
            def loin(p):
                D = []
                for a, b, e in A: v = b - a; h = np.clip((p - a) @ v / (v @ v), 0, 1); D.append(np.linalg.norm(p - a - h[:, None] * v, axis=1) - e)
                return np.maximum(np.min(D, 0), 0.)
            dos = (q('bassin') - q('tete')) / np.linalg.norm(q('bassin') - q('tete')); s.calme = lambda p: 1 - lis((p - q('bassin')) @ dos, 3., 7.)      # the wave dies at his feet: behind them the ground stays still, that is the shelter
            s.vague = lambda p: (loin(p), z['t'] + loin(p) / z['v'] + z['suite'] * np.linalg.norm(p - q('bassin'), axis=1)); s.vs = s.vague(s.ce[:, :2]); s.vcalme = s.calme(s.ce[:, :2]); e = 1e-2; s.vd = np.stack([(loin(s.ce[:, :2] + d) - s.vs[0]) / e for d in ((e, 0.), (0., e))], 1)
        s.nappe(r, mf); s.pierres(r, mp); s.ecailles(r) if nom in LUMIERE else None; s.voiles(r); s.feu(r); s.brume(r)
    def fendre(s, P, m0):
        """A slab the crack goes through: when, and its two halves with the way each one leans."""
        for z in s.fi:
            j = int(np.argmin(np.linalg.norm(z['p'] - m0, axis=1))); n = z['n'][j]; m = float(z['p'][j] @ n); h = P @ n - m
            if h.min() < -.10 and h.max() > .10 and abs((m0 - z['p'][j]) @ z['d'][j]) < np.ptp(P @ z['d'][j]) * .35: return z['T'][j], [(u, Q) for u, Q in ((-n, coupe(P, n, m)), (n, coupe(P, -n, -m))) if len(Q) > 2 and aire(Q) > .01]
    def plaques(s, r, CE, mi, k, l_):
        """A few great plates on the rim of the holes: two or three slabs that come up in one piece. [(the slabs, outline)]"""
        out = []; pris = set(); lieux = []
        for i in r.permutation(np.nonzero((s.casse < 1e8) & ((k == 2) & (l_ < 1.3) | (k == 1) & (l_ > .55)))[0]):
            if i in pris or s.nom in LUMIERE and F_.lire(mi[i:i + 1])[0] < 1e8 or any(np.linalg.norm(mi[i] - q) < PLAQUES * (.8 + .9 * r.random()) for q in lieux): continue
            g, P = [i], CE[i]
            for j in np.argsort(np.linalg.norm(mi - mi[i], axis=1))[1:8]:
                if len(g) > 2 or j in pris or k[j] not in (1, 2): continue
                Q = soude(P, CE[j])
                if Q is not None: g.append(j); P = Q
            if len(g) > 1: out.append((g, P)); pris |= set(g); lieux.append(mi[i]); s.casse[g] = s.casse[g].min()
        return out
    # ........................................ where the ground is hurt
    def sous(s, os_, t):
        o = C.G.OS or C.G.squelette(); o = C.G.poser(C.place(C.CLIPS[s.nom][0](t)))
        if os_[:4] == 'bloc': q = C.coque_bloc(os_[-1]) @ np.array(o[os_][1] @ C.bloc_repos(os_[-1]).to_3x3()).T + np.array(o[os_][0]); return q[q[:, 2] < q[:, 2].min() + .7][:, :2].mean(0)
        return (o[os_][0] + (o[os_][1] @ V((0, -1., -.8)) if os_[:5] == 'patte' else V()))[:2]
    def trace(s, z, monde):
        """Track of a dragged block, read in the clip: place, speed, half width, how deep it bites."""
        C.G.OS or C.G.squelette(); f = C.CLIPS[s.nom][0]; T = np.arange(z['t0'], z['t1'], 1 / 60); c = z['c']; p, w, h = [], [], []
        for t in T: o, m = C.G.poser(C.place(f(t)))['bloc_' + c]; R = np.array(m @ C.bloc_repos(c).to_3x3()); q = C.coque_bloc(c) @ R.T + np.array(o); b = q[q[:, 2] < q[:, 2].min() + .55]; p.append(monde(*b[:, :2].mean(0))); w.append(b); h.append(q[:, 2].min())
        p = np.array(p); d = np.gradient(p, axis=0) * 60; v = np.linalg.norm(d, axis=1); d /= np.maximum(v, 1e-6)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; w = np.array([np.ptp((b[:, :2] @ s.R0.T) @ n[i]) * .5 for i, b in enumerate(w)]); h = np.array(h); return dict(z, p=p, d=d, n=n, v=v, w=w * z['large'], h=h, T=T, sol=v * np.clip(1 - np.clip(h, 0, 9) / .85, 0, 1), mord=v * (h < .03), pr=np.full(len(T), z['prof']) if 'prof' in z else np.clip(-h, 0, 1.))
    def fissure(s, z):
        """The way of a crack: it wanders, thins out at its far end. Same table as a trench."""
        if 'arc' in z: x, y, r, a0, a1 = z['arc']; l = r * math.radians(abs(a1 - a0)); n = int(l / .12); u = np.linspace(0, 1, n); q = np.radians(a0 + (a1 - a0) * u); n0 = np.c_[np.sin(q), np.cos(q)] @ s.R0.T; a = s.monde(x, y) + r * n0; suit = np.zeros((n, 2))
        else: a, b = (s.monde(*z[k]) for k in ('de', 'a')); l = np.linalg.norm(b - a); n = max(int(l / .12), 3); u = np.linspace(0, 1, n); suit = (b - a) * u[:, None]; d0 = (b - a) / l; n0 = np.array((-d0[1], d0[0]))
        g = z.get('g', z['t'] * 7.); k = np.array([noise.noise(V((x * l * .55, g, 1.))) * .75 + noise.noise(V((x * l * 1.9, g, 5.))) * .30 for x in u]) * np.minimum(u * 6, 1); p = a + suit + n0 * (k * (.45 if 'quand' in z else 1))[:, None]; d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; w = z['w'] * (1.15 - .55 * u) * np.array([1 + .55 * noise.noise(V((x * l * 1.3, g, 9.))) for x in u]); q = np.full(n, 12.)
        return dict(z, fente=True, p=p, d=d, n=np.c_[-d[:, 1], d[:, 0]], v=np.full(n, 5.), w=w, h=np.full(n, 9.), T=np.array([z['quand'](x * l) for x in u]) if 'quand' in z else z['t'] + u * l / z['v'], sol=q * .9, mord=q, pr=np.full(n, z['pr']))
    def champ(s, q, fente=False):
        """For points q (n, 2): depth, moment, kind of a slab there (0 left alone, 1 crushed, 2 heaved, 3 jolted), way out of the hole, height it jumps, level across 0..1."""
        n = len(q); D, T, K, U, Z, L = np.zeros(n), np.full(n, 1e9), np.zeros(n, int), np.zeros((n, 2)), np.zeros(n), np.full(n, 9.)
        def pose(m, d, t, k, u, z, l): m = m & ((K == 0) | (k < K) | ((k == K) & (t < T))); D[m], T[m], K[m], U[m], Z[m], L[m] = np.maximum(d, D)[m], t[m], k[m], u[m], z[m], l[m]
        for c in s.cr:
            e = q - c['p']; a = np.linalg.norm(e, axis=1); on = np.array([noise.noise(V((x * 1.4 / max(b, .2), y * 1.4 / max(b, .2), 3.7))) * .30 + noise.noise(V((x * 1.1, y * 1.1, 8.))) * .22 for (x, y), b in zip(e, a)]); l = a / (c['r'] * (1 + on)); k = np.where(l < .80, 1, np.where(l < 1.22, 2, np.where(l < 1.85, 3, 0))); pose(k > 0, c['prof'] * np.clip(1 - l ** 2.2, 0, 1) ** .75, c['t'] + a / ONDE, k, e / np.maximum(a, .05)[:, None], c['saut'] * np.clip(1.35 - l * .72, .05, 1), l)
        if s.nom in LUMIERE:                                                      # the crust that the light has reached goes to pieces, by patches
            t = F_.lire(q); k = np.array([noise.noise(V((x * .42, y * .42, 31.))) + .35 * noise.noise(V((x * 1.3, y * 1.3, 32.))) for x, y in q]); e = q - s.monde(0, -4.); pose(t < 1e8, .05 + .34 * np.clip(k - .08, 0, .5), t + .10, np.where(k > .10, 1, np.where(k > .03, 2, 3)), e / np.maximum(np.linalg.norm(e, axis=1), .1)[:, None], .10 + .30 * np.clip(k + .3, 0, 1), np.where(k > .10, .86, 1.15))
        for z in s.si + (s.fi if fente else []):
            for a in range(0, len(q), 4000):
                b = slice(a, a + 4000); e = q[b][:, None] - z['p'][None]; g_ = np.linalg.norm(e, axis=2) + 9. * (z['pr'] < .05); i = (g_ <= g_.min(1)[:, None] + .30 * z['w']).argmax(1); m = np.arange(len(i)); lat = np.einsum('ij,ij->i', e[m, i], z['n'][i]); lo = np.einsum('ij,ij->i', e[m, i], z['d'][i]); on = np.array([noise.noise(V((x * .8, y * .8, 21.))) for x, y in q[b]]); l = np.abs(lat) / np.maximum(z['w'][i] * (1 + .32 * on), .1); bout = np.abs(lo) < .45; pr = z['pr'][i]; k = np.where((pr < .05) | ~bout, 0, np.where(l < .92, 1, np.where(l < 1.40, 2, np.where(l < 1.75, 3, 0)))); k = np.where((l < 1.) & (np.abs(lo) < .2), 1, 0) if 'fente' in z else k; u = z['n'][i] * np.sign(lat)[:, None] * .80 + z['d'][i] * .60
                g = [np.zeros(n) for _ in range(4)]; kk, uu = np.zeros(n, int), np.zeros((n, 2)); kk[b], uu[b] = k, u; g[0][b] = pr * np.clip(1 - l ** 3, 0, 1) ** .6 * (1 + .25 * on); g[1][b] = z['T'][i]; g[2][b] = np.clip(z['v'][i] * .055, .05, .9) * np.clip(1.4 - l * .7, .1, 1); g[3][b] = l; pose(kk > 0, g[0], g[1], kk, uu, g[2], g[3])
        return D, T, K, U, Z, L
    def morceaux(s, r, i, kc):
        """Last place of every broken piece, and its jump."""
        n = len(i); s.dans = i; D, T, K, U, Z, L = s.champ(s.pc); q = kc[i] == 4; U[q] = s.levre[q]; T = np.where(T > 1e8, s.casse[i], T); k = kc[i]; K = np.where(K == 0, k, K); s.t0 = np.maximum(T, s.casse[i] - .02); s.t0 = np.where(k == 3, s.casse[i], s.t0); ax = np.c_[-U[:, 1], U[:, 0], np.zeros(n)]
        if s.nom == 'Moulinet': e = s.pc - s.ctr; e /= np.maximum(np.linalg.norm(e, axis=1), .1)[:, None]; q = np.einsum('ij,ij->i', U, e); f_ = (k == 1) & (q < 0) & (r.random(n) < .85); U[f_] -= 2 * (q[f_, None] * e[f_])      # thrown outwards: the ground near him stays whole
        # crushed: sunk in the hole, thrown about; heaved: the edge near the hole stands up; jolted: barely out of true
        s.croute = F_.lire(s.pc) < 1e8 if s.nom in LUMIERE else np.zeros(n, bool); trou = np.min([np.linalg.norm(s.pc - c['p'], axis=1) - c['r'] for c in s.cr] or [np.full(n, 9.)], 0) < 0; jet = (k == 1) & (r.random(n) < np.where(trou, .30, .58))      # a dragged block pushes the pieces aside, the trench stays open
        ang = np.where(k == 1, r.normal(.0, .42, n), np.where(k == 2, r.uniform(.20, .62, n) * np.clip(1.75 - L * .75, .4, 1), r.normal(0, .045, n))); ang[jet] = r.uniform(-.9, 1.1, jet.sum()); jet &= ~(s.gros | s.croute); long = np.array([np.linalg.norm(q[0][:, :2], axis=1).max() for q in s.f]); ang = np.where(s.gros, np.minimum(r.uniform(.42, .85, n), np.arcsin(np.minimum(1.15 / (2 * long), 1))), ang); k = np.where(s.gros, 2, k); ang = np.where(k == 4, r.uniform(.10, .34, n), ang); R = rotations(ax + r.normal(0, .32, (n, 3)) * np.where(k == 3, 1.5, np.where(s.gros, 2.6, 1))[:, None], ang); la = rotations(np.tile((0, 0, 1.), (n, 1)), np.where(k == 1, r.normal(0, .7, n), r.normal(0, .10, n) * (k == 2))); s.Rf = R @ la
        dep = np.where(jet, np.where(trou, r.uniform(.9, 2.2, n), 1.35 * (1 - L) + r.uniform(.1, .8, n)), np.where(k == 1, r.uniform(-.1, .35, n), np.where(k == 2, r.uniform(.10, .38, n), np.where(k == 4, r.uniform(.12, .28, n), 0.)))); xy = s.pc + U * dep[:, None]; fond = s.champ(xy)[0]; bas = np.array([(f[0] @ a.T)[:, 2].min() for f, a in zip(s.f, s.Rf)]); haut = np.array([(f[0] @ a.T)[:, 2].max() for f, a in zip(s.f, s.Rf)]); z = np.where(k == 3, r.normal(0, .022, n), np.where(k == 2, -EPAIS * r.uniform(.55, .95, n) - bas * 1., -fond - bas - r.uniform(.05, .22, n))); z = np.where(jet, -fond - bas - .05, z); z = np.where(k == 4, r.uniform(-.01, .05, n), z); z = np.where(s.gros, -.7 * fond - EPAIS * r.uniform(.45, .8, n) - bas, z); s.Tf = np.c_[xy, z]
        s.saut = np.where(jet, 1.25, 1.) * Z * r.uniform(.45, 1.15, n) * np.where(k == 3, .10, np.where(k == 2, .55, 1.)); s.saut = np.where(k == 4, r.uniform(.12, .45, n), s.saut); s.duree = np.maximum(2 * np.sqrt(2 * np.maximum(s.saut, .01) / G_), .12); s.vrille = ang * 0 + r.normal(0, 1.1, n) * (k == 1) * np.minimum(s.saut, 1.2); s.axe = r.normal(0, 1, (n, 3)); tl = np.array([aire(q[0][q[1][0], :2]) for q in s.f]); s.reste = (s.gros | (tl < .06) | (tl > .45) | (k > 1) | (r.random(n) < .35)) & (s.gros | ~((k == 1) & (L < .80) & (r.random(n) < np.where(trou, .62, .90)) & (trou | ~jet)))      # crushed to dust: they leave the bottom of the hole in sight
    def nappe(s, r, mat):
        """The sheet under the slabs: a hole where they broke, banks of rubble on its sides. Kept under the paving everywhere else."""
        pas = .11; P = []
        for q, m in [(c['p'][None], c['r'] * 1.7) for c in s.cr] + [(z['p'], z['w'].max() * 1.9 + .6) for z in s.si + s.fi]: P.append((q, m))
        if s.nom in LUMIERE: P.append((np.array([s.ctr - CENTRE[s.nom][2] + .3, s.ctr + CENTRE[s.nom][2] - .3]), .01))
        a = np.min([q.min(0) - m for q, m in P], 0); b = np.max([q.max(0) + m for q, m in P], 0); nx, ny = np.ceil((b - a) / pas).astype(int) + 1; X = np.stack(np.meshgrid(a[0] + pas * np.arange(nx), a[1] + pas * np.arange(ny)), -1).reshape(-1, 2); pres = np.zeros(len(X), bool)
        for q, m in P:
            for j in range(0, len(X), 8000): pres[j:j + 8000] |= (np.linalg.norm(X[j:j + 8000, None] - q[None, ::4], axis=2).min(1) < m)
        if s.nom in LUMIERE: d_ = np.array([(x, y) for x in (-.5, 0, .5) for y in (-.5, 0, .5)]); pres |= (np.stack([F_.lire(X + e) for e in d_]) < 1e8).any(0)
        num = np.cumsum(pres) - 1; g = np.arange(nx * ny).reshape(ny, nx); Q = np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4); Q = num[Q[pres[Q].all(1)]]; X = X[pres]; D, T, K, U, Z, L = s.champ(X, True); gros = np.array([noise.fractal(V((*(x * 1.9), 4.)), 1., 2.1, 3) for x in X]); fin = np.array([noise.noise(V((*(x * 6.1), 11.))) for x in X])
        crete = np.exp(-((L - 1.12) / .20) ** 2) * (K > 0); prm = np.where(D > 0, D, 0); ep = max([c['prof'] for c in s.cr] + [float(z['pr'].max()) * 1.3 for z in s.si + s.fi]); z = np.where(L < 1., -np.maximum(D * (1 + .30 * gros) + .05 * fin, .02) - .04 * (L > .85), -.16) + crete * (.13 + .30 * ep * (.45 + 1.1 * gros) + .06 * fin); s.nz = np.where(K > 0, z, -.30); s.nT = np.where(T > 1e8, 0., T); s.nX = X
        me = bpy.data.meshes.new('FX_Fond'); me.vertices.add(len(X)); me.loops.add(Q.size); me.polygons.add(len(Q)); me.loops.foreach_set('vertex_index', Q.ravel().astype('i')); me.polygons.foreach_set('loop_start', np.arange(0, Q.size, 4)); me.polygons.foreach_set('use_smooth', [True] * len(Q)); me.materials.append(mat); me.attributes.new('repos', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.c_[X, s.nz].astype('f').ravel()); me.update(calc_edges=True); s.nme = me; S = bpy.data.objects.new('FX_Fond', me); s.S.collection.objects.link(S)
    # ........................................ stones
    def pierres(s, r, mat):
        F = [pierre(r) for _ in range(9)]; N = []
        for c in s.cr:
            n = c['eclats']; a = r.uniform(0, math.tau, n); ta = np.clip(.045 * (1 - r.random(n)) ** -.62, .045, .62); v = r.uniform(.35, 1., n) ** .7 * (3.2 + 5.2 * c['saut'] ** .5) / (1 + ta * 2.2); el = r.uniform(.55, 1.28, n); d = c['r'] * r.uniform(.25, .95, n); N.append(np.c_[c['p'] + np.c_[np.cos(a), np.sin(a)] * d[:, None], np.zeros(n), np.cos(a) * v * np.cos(el), np.sin(a) * v * np.cos(el), v * np.sin(el), np.full(n, c['t']) + d / ONDE, ta])
        for z in s.si + s.fi:
            n = int(np.sum(z['mord']) / 60 * 4.); i = r.choice(len(z['T']), n, p=z['mord'] / z['mord'].sum()); sg = r.choice((-1, 1), n, p=(lambda q: (q, 1 - q))({-1: .85, 0: .5, 1: .15}[z.get('vers', 0)])); ta = np.clip(.04 * (1 - r.random(n)) ** -.6, .04, .42); v = np.minimum(z['v'][i], 16) * r.uniform(.15, .55, n) / (1 + ta * 2); e = z['n'][i] * (sg * v * r.uniform(.3, .9, n))[:, None] + z['d'][i] * (v * r.uniform(.2, 1., n))[:, None]; N.append(np.c_[z['p'][i] + z['n'][i] * (sg * z['w'][i] * r.uniform(.5, 1.1, n))[:, None], np.zeros(n), e, v * r.uniform(.35, .9, n), z['T'][i], ta])
        N = np.concatenate(N); n = len(N); s.g = N; w = r.integers(0, len(F), n); f = []
        but = N[:, :2] + N[:, 3:5] * rebonds(np.zeros(n), N[:, 5], np.full(n, 30.), 0.)[1][:, None]
        for i in range(n): v, q = F[w[i]]; v = v * N[i, 7]; e = r.uniform(-20, 20, 3); f.append((v, q, [0] * len(q), v + ((*but[i], e[2]) if s.nom in LUMIERE else e)))      # Cage: a stone turns white by the light of the place where it lies
        plat = np.array([pose_plat(*z) for z in F]); r.normal(0, 1, (n, 3)); s.gR = rotations(np.tile((0, 0, 1.), (n, 1)), r.uniform(0, 6, n)) @ plat[w]; s.gb = np.array([(a[0] @ R.T)[:, 2].min() for a, R in zip(f, s.gR)]); s.gw = r.normal(0, 1, (n, 3)); s.gp = Pieces('FX_Eclats', f, (mat,))
        s.gv = GRAVIER.get(s.nom)
        if s.gv:                                                                  # loose gravel, always there, that hops
            x, y, r0, r1, *_ = s.gv; m = int(40 * (r1 * r1 - r0 * r0) ** .72); a, d = r.uniform(0, math.tau, m), np.sqrt(r.uniform(r0 * r0, r1 * r1, m)); s.vp = np.array([s.monde(x + u, y + v) for u, v in zip(d * np.cos(a), d * np.sin(a))]); ta = np.clip(.035 * (1 - r.random(m)) ** -.6, .035, .20); w2 = r.integers(0, len(F), m); s.vR = rotations(r.normal(0, 1, (m, 3)), r.uniform(0, 6, m)); de = [r.uniform(-20, 20, 3) for _ in w2]; fv = [(F[j][0] * e, F[j][1], [0] * len(F[j][1]), F[j][0] * e + ((*p, d[2]) if s.nom in LUMIERE else d)) for j, e, p, d in zip(w2, ta, s.vp, de)]; s.vb = np.array([(q[0] @ R.T)[:, 2].min() for q, R in zip(fv, s.vR)]); s.vh = r.uniform(.25, 1., m) * .42 / (1 + ta * 7); s.vf = r.random(m); s.vw = r.normal(0, 1, (m, 3)); s.vq = Pieces('FX_Gravier', fv, (mat,)); s.vc = s.champ(s.vp)[1]
        x = N[:, :2].copy(); _, dd, _ = rebonds(np.zeros(n), N[:, 5], np.full(n, 30.), 0.); s.gs = -s.champ(x + N[:, 3:5] * dd[:, None])[0]      # it comes to rest on the ground, or on the bottom of the hole
    def ecailles(s, r):
        """The chalk peels: chips that jump off the ground and off the lit side of the blocks when the light comes, pushed away from it."""
        l = LUMIERE[s.nom]; T, x0, m = F_._c['T'], F_.ZONE, F_.MAILLE; j, i = np.nonzero(T < 1e8); k = r.choice(len(j), l['n']); q = np.array([s.monde(x0[0] + (i[a] + r.random()) * m, x0[1] + (j[a] + r.random()) * m) for a in k]); t = T[j[k], i[k]] + .1 + .9 * r.random(l['n']) ** 1.6; e = q - s.monde(0, -4.); e /= np.linalg.norm(e, axis=1)[:, None]; O = F_.ombres(s.S); b = np.nonzero(O.quand(np.array([v[:] for v in O.V]) + np.array([v[:] for v in O.n]) * .05, dos=np.array([v[:] for v in O.n])) < 98)[0]; tb = O.quand(np.array([v[:] for v in O.V]) + np.array([v[:] for v in O.n]) * .05, dos=np.array([v[:] for v in O.n])); k = r.choice(b, l['blocs']); nb = np.array([O.n[a][:] for a in k]); pb = np.array([O.V[a][:] for a in k]) + nb * .04
        n1, n2 = l['n'], l['blocs']; v = r.uniform(.4, 2.4, n1); w = r.uniform(.4, 1.9, n2); G = np.r_[np.c_[q, np.full(n1, .02), e * v[:, None] + r.normal(0, .4, (n1, 2)), r.uniform(.8, 3.0, n1), t, np.clip(.022 * (1 - r.random(n1)) ** -.55, .022, .13)], np.c_[np.array([s.monde(*p[:2]) for p in pb]), pb[:, 2], (nb[:, :2] * w[:, None]) @ s.R0.T, nb[:, 2] * .4 + r.uniform(-.2, 1.2, n2), tb[k] + .1 + 1.9 * r.random(n2) ** 1.4, np.clip(.026 * (1 - r.random(n2)) ** -.6, .026, .20)]]; s.cg = G; n = len(G); F = [pierre(r) for _ in range(7)]; f = []
        for g in G: v, p = F[r.integers(0, 7)]; v = v * g[7] * (1, .85, .34); f.append((v, p, [0] * len(p), v + r.uniform(-20, 20, 3)))
        s.cR = rotations(r.normal(0, 1, (n, 3)), r.uniform(0, .5, n)) @ rotations(np.tile((0, 0, 1.), (n, 1)), r.uniform(0, 6, n)); s.cb = np.array([(a[0] @ R.T)[:, 2].min() for a, R in zip(f, s.cR)]); s.cw = r.normal(0, 1, (n, 3)); s.cp = Pieces('FX_Ecailles', f, (mat_pierre('FX_Craie', (.13, .145, .15), (.36, .40, .41), .62, .10),)); s.poudre = (np.r_[q[:, :2], np.array([s.monde(*p[:2]) for p in pb])], np.r_[np.zeros(n1), pb[:, 2] * .8], np.r_[t, tb[k] + .8 * r.random(n2)], np.r_[e, nb[:, :2] @ s.R0.T])
    # ........................................ dust
    def voiles(s, r):
        """Three layers round a blow: jets thrown at once, a low roll that runs along the ground, a slow plume over the hole. Along a trench: the roll only."""
        A = []
        for c in s.cr:
            f = c['poussiere']; p = np.r_[c['p'], 0.]
            for n, vie, ta, course, haut, tau, fo, r0, el in ((int(26 * f + 8), (.55, 1.0), (.7, 2.3), (3.6, 6.8), (.5, 2.2), .16, .75, .7, 0), (int(120 * f + 16), P_VIE, P_LARGE, (3.0, 7.2), (.05, P_HAUT), .80, .60, .85, 0), (int(16 * f + 5), (1.2, 2.3), (.9, 2.5), (.4, 1.6), (.8, 2.3), .42, .42, .55, 0)):
                a = (np.arange(n) + r.uniform(-.5, .5, n)) * math.tau * .618034; k = math.sqrt(f); A.append(np.c_[p + np.c_[np.cos(a), np.sin(a), np.zeros(n)] * (c['r'] * r0 * r.uniform(.6, 1.1, n))[:, None], np.cos(a), np.sin(a), r.uniform(*course, n) * k, r.uniform(*haut, n) * k, np.full(n, tau) * r.uniform(.8, 1.3, n), c['t'] + r.uniform(0, .10, n), r.uniform(*vie, n), ta[0] * k * r.uniform(.7, 1.3, n), ta[1] * k * r.uniform(.7, 1.3, n), fo * r.uniform(.6, 1.1, n), r.random(n)])
        for z in s.si + s.fi:
            n = int(np.sum(z['sol']) / 60 * 2.5); i = r.choice(len(z['T']), n, p=z['sol'] / z['sol'].sum()); sg = r.choice((-1, 1), n, p=(lambda q: (q, 1 - q))({-1: .85, 0: .5, 1: .15}[z.get('vers', 0)])); e = z['n'][i] * sg[:, None] * r.uniform(.5, 1., n)[:, None] + z['d'][i] * r.uniform(-.1, .5, n)[:, None]; k = np.clip(z['v'][i] / 9, .35, 1.2); A.append(np.c_[z['p'][i] + z['n'][i] * (sg * z['w'][i] * r.uniform(.2, 1., n))[:, None], np.zeros(n), e, r.uniform(.8, 2.6, n) * k, r.uniform(.25, 1.0, n) * k, np.full(n, .7), z['T'][i] + r.uniform(0, .12, n), r.uniform(1.6, 3.2, n), .8 * k, r.uniform(1.6, 2.9, n) * k, r.uniform(.30, .60, n) * k * (.45 if z.get('vers') else 1.) ** (sg == -z.get('vers', 1)), r.random(n)])
        if s.nom in SECOUSSE:                                                    # and dust comes out of its joints
            t1, r0, r1, *_ = SECOUSSE[s.nom]; n = 90; a = r.uniform(0, math.tau, n); d = r.uniform(r0, r1, n); A.append(np.c_[s.ctr + np.c_[np.cos(a), np.sin(a)] * d[:, None], np.zeros(n), np.cos(a), np.sin(a), r.uniform(.1, .7, n), r.uniform(.15, .75, n), np.full(n, .35), t1 + d / ONDE + r.uniform(0, .25, n), r.uniform(.9, 1.7, n), r.uniform(.35, .6, n), r.uniform(1., 1.9, n), r.uniform(.25, .55, n), r.random(n)])
        if s.nom in LUMIERE:                                                      # powder that runs before the light, close to the ground, and falls from the blocks
            q, h, t, e = s.poudre; n = LUMIERE[s.nom]['poudre']; i = r.choice(len(q), n); A.append(np.c_[q[i], h[i], e[i], r.uniform(.5, 2.4, n), r.uniform(.15, .9, n), np.full(n, .8), t[i], r.uniform(1.0, 2.3, n), r.uniform(.25, .5, n), r.uniform(.8, 1.9, n), r.uniform(.22, .50, n), r.random(n)])
        if s.nom in VAGUE:                                                        # the wave breathes dust out of the joints as it goes by
            n = 190; q = s.ctr + r.uniform(-13, 13, (n, 2)); d, t = s.vague(q); k = (d > .2) & (d < VAGUE[s.nom]['loin'] * .8) & (r.random(n) < (1.1 - d / 10) * s.calme(q)); q, d, t = q[k], d[k], t[k]; n = len(q); a = r.uniform(0, math.tau, n); A.append(np.c_[q, np.zeros(n), np.cos(a), np.sin(a), r.uniform(.3, 1.3, n), r.uniform(.2, .9, n), np.full(n, .5), t + r.uniform(0, .2, n), r.uniform(1.0, 2.2, n), r.uniform(.4, .8, n), r.uniform(1.1, 2.3, n), r.uniform(.25, .60, n) * np.exp(-d / 9), r.random(n)])
        s.p = np.concatenate(A); s.pp = Cartes('FX_Poussiere', len(s.p), mat_poussiere())
    def brume(s, r):
        """A block that goes fast low down tears the mist: the hole follows it, rags of mist run after it on both sides, then close behind it."""
        s.vol = []; A = []; d_ = C.CLIPS[s.nom][1]; m = bpy.data.materials['Brume']; N, L = m.node_tree.nodes, m.node_tree.links; vs = next(n for n in N if n.type == 'VOLUME_SCATTER'); de = vs.inputs['Density'].links[0].from_socket; pos = nd(N, L, 'ShaderNodeNewGeometry').outputs['Position']; ma = lambda op, x, y=0., z=0.: nd(N, L, 'ShaderNodeMath', {0: x, 1: y, 2: z}, operation=op).outputs[0]
        for c in 'RL':
            z = s.trace(dict(c=c, t0=0., t1=d_, large=1., prof=0.), s.monde); z['h'] = np.maximum(z['h'], 0.); z['f'] = lis(z['v'], *SILLAGE['v']) * (1 - lis(z['h'], *SILLAGE['h']))
            if z['f'].max() < .1: continue
            s.vol.append((z, [])); n = int(z['f'].sum() / 60 * SILLAGE['n']); i = r.choice(len(z['T']), n, p=z['f'] / z['f'].sum()); sg = r.choice((-1, 1), n); w = z['w'][i]; A.append(np.c_[z['p'][i], z['h'][i] * .5 + r.uniform(.10, 1.0, n), z['d'][i], z['n'][i] * sg[:, None], w * r.uniform(.45, 1.15, n), np.minimum(z['v'][i], 26.) * r.uniform(.10, .34, n), z['T'][i] + r.uniform(.02, .10, n), r.uniform(.8, 1.9, n), r.uniform(1.0, 2.5, n), r.uniform(.35, .80, n), r.uniform(.10, .30, n) * z['f'][i], r.random(n)])
            for j in range(5):                                                    # the hole: five balls along the way it came
                v = nd(N, L, 'ShaderNodeVectorMath', {0: pos}, operation='SUBTRACT'); g = ma('MULTIPLY', nd(N, L, 'ShaderNodeVectorMath', {0: v.outputs[0]}, operation='LENGTH').outputs['Value'], 1.); e = ma('EXPONENT', ma('MULTIPLY', ma('POWER', ma('MULTIPLY', g, 1 / (1.5 + .22 * j)), 3.), -1.)); q = ma('SUBTRACT', 1., ma('MULTIPLY', e, 0.)); de = ma('MULTIPLY', de, q); s.vol[-1][1].append((v, q.node.inputs[1].links[0].from_node))
        L.new(de, vs.inputs['Density']); s.b = np.concatenate(A) if A else None; s.bp = Cartes('FX_Sillage', len(s.b), mat_poussiere('FX_Sillage', (.050, .058, .070, 1), (.105, .118, .138, 1), .11)) if A else None
    def feu(s, r):
        A = []; K = []
        for t, x, y, n, v in ETINCELLES.get(s.nom, []): K.append(n); z0 = .08 if x is not None or y[:7] != 'barreau' else float((lambda o: o[y][0].z)(C.G.poser(C.place(C.CLIPS[s.nom][0](t))))); a = r.uniform(0, math.tau, n); el = r.uniform(.08, .95, n); w = v * r.uniform(.35, 1.2, n); p = s.monde(*(s.sous(y, t) if x is None else (x, y))); A.append(np.c_[p + np.c_[np.cos(a), np.sin(a)] * (r.uniform(.8, 1.35, n) if z0 < 1 else r.uniform(.1, .45, n))[:, None], np.full(n, z0), np.cos(a) * w * np.cos(el), np.sin(a) * w * np.cos(el), w * np.sin(el), t + r.uniform(0, .05, n), r.uniform(.15, .75, n), .16 + 1.25 * r.random(n) ** 2.6])
        for z in s.si:
            f_ = np.clip(z['mord'] - 2, 0, 40); n = int(np.sum(f_) / 60 * 7.)
            if not n: continue
            K.append(n)
            i = r.choice(len(z['T']), n, p=f_ / f_.sum()); sg = r.choice((-1, 1), n); w = np.minimum(z['v'][i], 15) * r.uniform(.25, .7, n); e = -z['d'][i] * (w * r.uniform(-.7, .6, n))[:, None] + z['n'][i] * (sg * w * r.uniform(.2, .8, n))[:, None]; A.append(np.c_[z['p'][i] + z['n'][i] * (sg * z['w'][i])[:, None], np.full(n, .06), e, w * r.uniform(.15, .7, n), z['T'][i], r.uniform(.10, .38, n), .18 + 1.0 * r.random(n) ** 2.2])
        s.e = np.concatenate(A) if A else None; s.e = np.c_[s.e, r.uniform(.018, .10, len(s.e))] if A else None; s.src = np.repeat(np.arange(len(K)), K); s.ep = Cartes('FX_Etincelles', len(s.e), mat_etincelle()) if A else None; s.lu = []
        for _ in range(2): l = bpy.data.lights.new('FX_Lueur', 'POINT'); l.color = (.45, .72, 1.); l.shadow_soft_size = .5; l.use_shadow = False; l.energy = 0; s.lu.append(bpy.data.objects.new('FX_Lueur', l)); s.S.collection.objects.link(s.lu[-1])      # one for each block that scrapes
    # ........................................ one picture
    def image(s, t):
        cam = s.S.camera; co = np.array(cam.location); m = np.array(cam.rotation_euler.to_matrix()); X, Y, Zc = m[:, 0], m[:, 1], m[:, 2]; n = len(s.ce); q = s.ce
        if s.nom in SECOUSSE:
            t1, r0, r1, h, fin = SECOUSSE[s.nom]; d = np.linalg.norm(q[:, :2] - s.ctr, axis=1); k = (d > r0) & (d < r1) & (s.casse < fin); a = t - t1 - d / ONDE; u = np.clip(a / .42, 0, 1); q = q + np.c_[np.zeros((n, 2)), k * (h * (.5 + s.hz) * 4 * u * (1 - u) + (a > .42) * .035 * np.abs(np.sin(17 * t + 40 * s.hz)))]; A = rotations(np.c_[np.sin(s.hz * 40), np.cos(s.hz * 40), np.zeros(n)], k * (.13 * np.sin(math.pi * u) + .02 * (a > .42) * np.sin(21 * t + 30 * s.hz)))
        if s.nom in VAGUE:                                                        # each slab is thrown up by the edge nearest to him, turns over a little, and falls back beside its place
            z = VAGUE[s.nom]; d, t1 = s.vs; f = np.exp(-d / z['tau']) * (1 - lis(d, z['loin'] * .7, z['loin'])) * s.vcalme * (.55 + .75 * s.hz); du = z['duree'] * (.55 + .5 * f); u = np.clip((t - t1) / du, 0, 1); v2 = np.clip((t - t1 - du) / (du * .4), 0, 1); q = q + np.c_[s.vd * (.10 * f * u)[:, None], z['h'] * f * 4 * u * (1 - u) + .10 * f * 4 * v2 * (1 - v2) + .035 * f * (u >= 1) * s.hz]; A = rotations(np.c_[-s.vd[:, 1], s.vd[:, 0], np.zeros(n)] + .35 * np.c_[np.sin(s.hz * 40), np.cos(s.hz * 40), np.zeros(n)], f * (.95 * np.sin(math.pi * u) ** 1.2 * (1 - .4 * u) + .07 * lis(u, .6, 1.) * np.sin(s.hz * 90)))
        s.entier.poser(A if s.nom in SECOUSSE or s.nom in VAGUE else np.tile(np.eye(3), (n, 1, 1)), q, t < s.cache)
        if s.fp: h = s.fh; a = t - h[:, 2]; w = lis(a, 0, .16) * (1 + .5 * np.sin(np.clip(a / .4, 0, 1) * math.pi)); s.fp.poser(rotations(np.c_[-h[:, 5], h[:, 4], np.zeros(len(h))], h[:, 6] * w), np.c_[h[:, :2] + h[:, 4:6] * (h[:, 7] * w)[:, None], h[:, 8] * w], (a >= 0) & (t < h[:, 3]))
        # pieces: thrown up, they turn, they settle with one small knock
        a = np.clip(t - s.t0, 0, None); u = np.clip(a / s.duree, 0, 1); v2 = np.clip((a - s.duree) / (s.duree * .42), 0, 1); w = 1 - (1 - u) ** 1.7; de = np.c_[s.pc, np.zeros(len(u))]; T = de + (s.Tf - de) * w[:, None]; T[:, 2] += s.saut * 4 * u * (1 - u) + s.saut * .10 * 4 * v2 * (1 - v2)
        tr = np.arccos(np.clip((np.einsum('nii->n', s.Rf) - 1) / 2, -1, 1)); ax = np.c_[s.Rf[:, 2, 1] - s.Rf[:, 1, 2], s.Rf[:, 0, 2] - s.Rf[:, 2, 0], s.Rf[:, 1, 0] - s.Rf[:, 0, 1]]; R = rotations(ax, tr * w) @ rotations(s.axe, s.vrille * np.sin(math.pi * u)); s.brise_.poser(R, T, (t >= s.casse[s.dans]) & (s.reste | (a < s.duree * .5)))
        z = np.where(s.nz < -.29, s.nz, -.30 + (s.nz + .30) * lis(t - s.nT, 0., .09)); s.nme.vertices.foreach_set('co', np.c_[s.nX, z].astype('f').ravel()); s.nme.update()
        # stones
        g = s.g; a = np.clip(t - g[:, 6], 0, None); z, d, vol = rebonds(np.zeros(len(g)), g[:, 5], a, 0.); xy = g[:, :2] + g[:, 3:5] * d[:, None]; fin = lis(d, .0, .5); T = np.c_[xy, z - s.gb * .92 + s.gs * lis(a, .2, .9)]; tour = np.linalg.norm(g[:, 3:6], axis=1) * .9 / np.maximum(g[:, 7] * 6, .5); dm = rebonds(np.zeros(len(g)), g[:, 5], np.full(len(g), 30.), 0.)[1]; s.gp.poser(rotations(s.gw, (d - dm) * tour) @ s.gR, T, a > 0)
        if s.nom in LUMIERE: g = s.cg; a = np.clip(t - g[:, 6], 0, None); z, d, _ = rebonds(g[:, 2], g[:, 5], a, 0., 3, .25); T = np.c_[g[:, :2] + g[:, 3:5] * d[:, None], z - s.cb * .9]; dm = rebonds(g[:, 2], g[:, 5], np.full(len(g), 30.), 0., 3, .25)[1]; s.cp.poser(rotations(s.cw, (d - dm) * 7.) @ s.cR, T, a > 0)
        if s.gv:                                                                  # it jumps in short parabolas, higher and higher, and leaves with the slab it lies on
            *_, a, b = s.gv; f = lis(t, a, a + (b - a) * .7) * (1 - lis(t, b, b + .25)); n0 = a + .40 * s.vf if s.nom in NAIT else np.full(len(s.vf), -9.); q = np.maximum(t - n0, 0); mont = np.maximum((1.4 + 2.2 * s.vh) * q - G_ / 2 * q * q, 0) * (q < 2) - .4 * (1 - lis(t, n0, n0 + .07)); per = 2 * np.sqrt(2 * s.vh / G_) + .02; u = ((t - a) / per + s.vf) % 1; s.vq.poser(rotations(s.vw, np.floor((t - a) / per + s.vf) * 2.1 * (f > 0)) @ s.vR, np.c_[s.vp, s.vh * f * 4 * u * (1 - u) - s.vb * .9 + mont], (t < s.vc) & (t > n0))
        # dust: runs out and slows down, climbs, then falls back
        p = s.p; a = t - p[:, 8]; vu = (a > 0) & (a < p[:, 9]); ag = np.clip(a / p[:, 9], 0, 1); q = p[:, :3] + 0; q[:, :2] += p[:, 3:5] * (p[:, 5] * (1 - np.exp(-np.clip(a, 0, None) / p[:, 7])))[:, None]; hm = np.clip(a, 0, None) / (p[:, 7] * 1.5); ta = p[:, 10] + (p[:, 11] - p[:, 10]) * (1 - np.exp(-np.clip(a, 0, None) / .75)); q[:, 2] += ta * .30 + p[:, 6] * hm * np.exp(1 - hm); s.pp.poser(q, X * ta[:, None] * 1.10, Y * ta[:, None] * .90, co, vu, age=ag, graine=p[:, 13], force=p[:, 12])
        for z, L in s.vol:
            for j, (v, k) in enumerate(L): i = min(max(int((t - .02 - .055 * j) * 60), 0), len(z['T']) - 1); v.inputs[1].default_value = (*z['p'][i], z['h'][i] + 1.3); k.inputs[1].default_value = float(z['f'][i]) * (.72 - .12 * j)
        if s.bp:                                                                  # pulled along by the block, thrown aside, then sucked back behind it
            b = s.b; a = t - b[:, 9]; vu = (a > 0) & (a < b[:, 10]); u = np.clip(a / b[:, 10], 0, 1); lat = b[:, 7] * (1 + .75 * np.sin(math.pi * np.minimum(u * 1.5, 1)) * (1 - u) - .85 * lis(u, .15, 1.)); q = np.c_[b[:, :2] + b[:, 3:5] * (b[:, 8] * .38 * (1 - np.exp(-np.clip(a, 0, None) / .38)))[:, None] + b[:, 5:7] * lat[:, None], b[:, 2] * (1 - .45 * u)]
            vue = q - co; vue /= np.linalg.norm(vue, axis=1)[:, None]; d = np.c_[b[:, 3:5] - b[:, 5:7] * (.5 * u)[:, None], np.zeros(len(b))]; d -= vue * np.einsum('ij,ij->i', d, vue)[:, None]; f = np.linalg.norm(d, axis=1); d /= np.maximum(f, 1e-6)[:, None]; h = np.cross(d, vue); g = .35 + .65 * lis(a, 0, .30); s.bp.poser(q, d * (b[:, 11] * g * (.35 + .65 * f))[:, None], h * (b[:, 12] * (.7 + .9 * u))[:, None], co, vu, age=.12 + .80 * u, graine=b[:, 14], force=b[:, 13])
        if s.ep:
            e = s.e; a = np.clip(t - e[:, 6], 0, None); z, d, _ = rebonds(e[:, 2], e[:, 5], a, .02, 3, .45); q = np.c_[e[:, :2] + e[:, 3:5] * d[:, None], z]; z2, d2, _ = rebonds(e[:, 2], e[:, 5], np.clip(a - e[:, 9], 0, None), .02, 3, .45); q2 = np.c_[e[:, :2] + e[:, 3:5] * d2[:, None], z2]; ax = (q - q2) / 2; vue = q - co; di = np.linalg.norm(vue, axis=1) * math.tan(cam.data.angle_y / 2) * 2 / s.S.render.resolution_y; la = np.cross(ax, vue); la /= np.maximum(np.linalg.norm(la, axis=1), 1e-6)[:, None]; px = di * .75; vu = (t > e[:, 6]) & (a < e[:, 7]); ax += ax / np.maximum(np.linalg.norm(ax, axis=1), 1e-6)[:, None] * .02; s.ep.poser((q + q2) / 2, la * np.maximum(px * 1.1, .006 + .022 * e[:, 8] ** 2)[:, None], ax, co, vu, age=np.clip(a / e[:, 7], 0, 1), force=11. * e[:, 8] ** 1.5 * (1 - np.clip(a / e[:, 7], 0, 1)) ** .7, graine=a)
            k = vu & (a < .16); f = np.bincount(s.src[k], e[k, 8], minlength=2)
            for l, j in zip(s.lu, np.argsort(-f)[:2]): m = k & (s.src == j); l.data.energy = 3.6 * min(float(f[j]), 45.) * (.8 + .2 * math.sin(t * 190 + j)); l.location = (*(q[m].mean(0)[:2] if m.any() else (0, 0)), .55)
if __name__ == '__main__':                                                        # a stone thrown up comes back down on the ground, and stays there
    z, d, vol = rebonds(np.zeros(3), np.array((3., 5., 7.)), np.array((.1, 1., 30.)), 0.); assert z[0] > 0 and z[2] == 0 and not vol[2] and (d <= (.1, 1., 30.)).all(); R = rotations(np.array(((0, 0, 1.),)), np.array((math.pi / 2,))); assert np.allclose(R[0] @ (1, 0, 0), (0, 1, 0)); P = np.array(((0, 0), (2, 0), (2, 2), (0, 2.))); assert abs(sum(map(aire, brise(P, np.random.default_rng(1), 4))) - 4) < 1e-6; print('effets : ok')
