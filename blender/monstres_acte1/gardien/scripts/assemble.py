"""Puts the Gardien together: light skin and stones taken from the carved ones, iron, chains, cloth, and who follows which bone. haut(): the carved parts themselves, for the baking and for good pictures; bas(): the mesh of the game."""
import bpy, sys, os, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modele as M, fer, formes as F, rig as G, corps as K; from modele import *; from mathutils.kdtree import KDTree
SCULPT = dict(tronc=36000, main_L=4200, main_R=4200, pied_L=4600, pied_R=4600, crane=3000, bloc_L=6600, bloc_R=6600)
MAT = lambda n: 'PIERRE' if n.startswith('bloc') else 'CRANE' if n == 'crane' else 'PEAU'
def charge(n, P=None, Q=None, C=None, FI=None):
    d = np.load(os.path.join(M.TR, n + '.npz')); P, Q, C, FI = d['P'], d['Q'], d['C'], d['F']; me = bpy.data.meshes.new(n); me.vertices.add(len(P)); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, Q.size, 4))
    if n.startswith('bloc'): B = np.array(bloc_repos(n[-1])); P = P @ B[:3, :3].T + B[:3, 3]
    me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.update(); me.shade_smooth(); me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', C.ravel()); me.attributes.new('FIB', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', FI.ravel()); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); return o
def leger(o, tris):
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / (2 * len(o.data.polygons))); m.use_collapse_triangulate = True; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); me.name = o.name + '_bas'; q = bpy.data.objects.new(o.name + '_bas', me); bpy.context.scene.collection.objects.link(q); return q
def coord(me): P = np.empty(3 * len(me.vertices)); me.vertices.foreach_get('co', P); return P.reshape(-1, 3)
def aretes(me): e = np.empty(2 * len(me.edges), int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); a = np.concatenate([e[:, 0], e[:, 1]]); b = np.concatenate([e[:, 1], e[:, 0]]); return a, b, np.maximum(np.bincount(a, minlength=len(me.vertices)).astype(float), 1)
def seg(P, a, b): a, b = np.array(tuple(a)), np.array(tuple(b)); u = b - a; t = np.clip((P - a) @ u / (u @ u), 0, 1); return np.linalg.norm(P - a - t[:, None] * u, axis=1)
pas = K.pas
def poids(n, P):
    """Dense weights {bone: array} of the points of a carved part."""
    if n == 'crane': return {'tete': np.ones(len(P))}
    if n.startswith('bloc'): return {n: np.ones(len(P))}
    c = n[-1]
    if n.startswith('main'):
        S = [('main_' + c, seg(P, J['avant_' + c].lerp(J['main_' + c], .5), J['main_' + c]) - .12), ('main_' + c, seg(P, J['main_' + c], J['paume_' + c]) - .20)]; Jt = {i: doigt(c, i) for i in range(5)}
        for i, (p, _, r) in Jt.items(): S += [('main_' + c, seg(P, J['main_' + c], p[0]) - r)] + [(f'd{i}{j}_{c}', seg(P, p[j], p[j + 1]) - r * (.95 - .12 * j)) for j in range(3)]
        d = np.stack([x for _, x in S], 1); w = np.exp(-(d - d.min(1, keepdims=True)) / .022); o = {}; [o.__setitem__(k, o.get(k, 0) + w[:, i]) for i, (k, _) in enumerate(S)]; return o
    if n.startswith('pied'):
        A_ = J['patte_' + c]; x, y = (P[:, 0] - A_.x) * cote(c), -(P[:, 1] - A_.y); r = np.hypot(x, y); a = np.degrees(np.arctan2(x, y)); f = pas(.86, 1.22, r) * (np.abs(a) < 62); k = np.where(a < 2.5, 1, np.where(a < 17.5, 2, 3)); o = {'patte_' + c: 1 - f}; [o.__setitem__(f'orteil{i}_{c}', f * (k == i)) for i in (1, 2, 3)]; return o
    # trunk: nearest limb, then the place along it
    n_ = len(P); D = {}; U = {}
    X = np.array([tuple(corps(t)[0]) for t in np.linspace(0, 9, 91)]); r = np.array([max(corps(t)[2:5]) * .95 for t in np.linspace(0, 9, 91)])
    def pres(X, r): d2 = ((P[:, None] - X[None]) ** 2).sum(2); i = (np.sqrt(d2) / r).argmin(1); return np.sqrt(d2[np.arange(n_), i]) / r[i], i
    d, i = pres(X, r); D['T'] = d; U['T'] = i / 10
    for k, L in (('BL', LB['L']), ('BR', LB['R']), ('JL', LJ['L']), ('JR', LJ['R'])): X = np.array([tuple(q[0]) for q in L.T]); r = np.array([L.ray(j / L.m * L.n) for j in range(L.m + 1)]); d, i = pres(X, r); D[k] = d + (.9 * pas(1.2, .3, i / L.m * L.n)); U[k] = i / L.m * L.n
    N_ = list(D); d = np.stack([D[k] for k in N_], 1); w = np.exp(-(d - d.min(1, keepdims=True)) * 9); w /= w.sum(1, keepdims=True); o = {}
    def plus(b, x): o[b] = o.get(b, 0) + x
    for j, k in enumerate(N_):
        q, u = w[:, j], U[k]
        if k == 'T':
            t = u; C_ = M.CENTRES; T_ = np.array([x[1] for x in C_]); acc = [pas(0, 1, np.interp(t, T_, np.arange(len(T_))) - m + 1) if m else np.ones(n_) for m in range(len(T_))] + [np.zeros(n_)]
            om = {c: .85 * pas(1.0, .42, seg(P, J['omoplate_' + c] + V((0, .3, 0)), J['bras_' + c])) for c in 'LR'}; reste = 1 - np.maximum(om['L'], om['R'])
            for m, (b, _) in enumerate(C_): plus(b, q * (acc[m] - acc[m + 1]) * reste)
            for c in 'LR': plus('omoplate_' + c, q * om[c] * (1 if c == 'L' else 1) * np.where((om['L'] > om['R']) == (c == 'L'), 1, 0))
        elif k[0] == 'B': c = k[1]; a, b, e = pas(.55, 1.55, u), pas(3.05, 3.95, u), pas(4.3, 6.6, u); plus('omoplate_' + c, q * (1 - a)); plus('bras_' + c, q * a * (1 - b)); plus('avant_' + c, q * b * (1 - e)); plus('avant2_' + c, q * e)
        else: c = k[1]; a, b = pas(.55, 1.65, u), pas(2.85, 3.55, u); plus('bassin', q * (1 - a)); plus('cuisse_' + c, q * a * (1 - b)); plus('jambe_' + c, q * b)
    return o
LISSE = dict(tronc=7, main=2, pied=5)
def os_de(o, n, tours=None):
    """Writes the weights of a part on its mesh: smoothed along the skin, four bones at most."""
    P = coord(o.data); w = poids(n, P); noms = list(w); W = np.stack([w[k] for k in noms], 1).astype(float); W /= W.sum(1, keepdims=True); a, b, c = aretes(o.data)
    for _ in range(LISSE.get(n.split('_')[0], 0) if tours is None else tours): W = np.stack([np.bincount(a, W[b, j], len(P)) for j in range(W.shape[1])], 1) / c[:, None] * .7 + W * .3
    if W.shape[1] > 4: s = np.sort(W, 1)[:, -4][:, None]; W = np.where(W < s, 0, W)
    W[W < .01] = 0; W /= W.sum(1, keepdims=True); ecrit(o, noms, W); return noms, W
def ecrit(o, noms, W):
    for j, k in enumerate(noms):
        g = o.vertex_groups.new(name=k); q = np.round(W[:, j], 3)
        for x in np.unique(q[q > 0]): g.add(np.nonzero(q == x)[0].tolist(), float(x), 'REPLACE')
def boite_objet(nom='pieces', mats=None):
    """The Boite of fer.py as a mesh, same attributes as the carved parts."""
    B = F.B; me = bpy.data.meshes.new(nom); me.from_pydata(B.v, [], B.f); me.polygons.foreach_set('material_index', B.m); me.uv_layers.new(name='UV').data.foreach_set('uv', [k for f in B.uv for p in f for k in p]); me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', [k for c in B.c for k in c]); me.attributes.new('piece', 'INT', 'POINT').data.foreach_set('value', B.piece); me.shade_smooth()
    import bmesh; bm = bmesh.new(); bm.from_mesh(me)
    for x in bm.edges: x.smooth = x.calc_face_angle(math.pi) < rad(F.PLI.get(F.MATS[x.link_faces[0].material_index], 24))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); d = {}
    for i, w in enumerate(B.w):
        s = sum(w.values())
        for k, x in w.items():
            if x / s > .01: d.setdefault(k, {}).setdefault(round(x / s, 3), []).append(i)
    for k, z in d.items(): g = o.vertex_groups.new(name=k); [g.add(ix, x, 'REPLACE') for x, ix in z.items()]
    return o
def materiaux(o, D, noms): o.data.materials.clear(); [o.data.materials.append(D[n]) for n in noms]
def copie_poids(h, b, noms, W, k=1):
    """Weights of the light mesh given to the carved one: nearest point."""
    P, Q = coord(b.data), coord(h.data); t = KDTree(len(P)); [t.insert(p, i) for i, p in enumerate(P)]; t.balance(); ix = np.array([t.find(q)[1] for q in Q]); ecrit(h, noms, W[ix])
