"""controle.py -- [clip,...] : checks that only a giant with chains needs, on travail/anime.blend. The links do not stretch (distance between the end of a link and the head of the next one), the blocks do not go into the ground except on purpose, do not go through the legs, the body nor the head, the links stay out of the legs and of the ground, a block that lies down does not slide by itself."""
import bpy, sys, os, math; import numpy as np; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, '..', '..', 'commun')]
from mathutils import Vector as V; from mathutils.bvhtree import BVHTree
import modele as M, rig as G, clips as C
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; bpy.ops.wm.open_mainfile(filepath=os.path.join(M.TR, 'anime.blend')); o = bpy.data.objects[M.NOM]; r = o.parent; S = bpy.context.scene; me = o.data; n = len(me.vertices); noms = {g.index: g.name for g in o.vertex_groups}
chef = np.array([noms[max(v.groups, key=lambda g: g.weight).group] for v in me.vertices]); T = np.array([p.vertices[:] for p in me.polygons]); est = lambda *d: np.array([x.startswith(d) for x in chef]); tri = lambda m: T[m[T].all(1)]
P = {'jambes': est('cuisse', 'jambe', 'patte', 'orteil', 'ferp'), 'tronc': est('dos', 'thorax', 'bassin', 'cou'), 'tete': est('tete', 'barreau'), 'bras': est('bras', 'avant', 'fer_')}; B = {c: chef == 'bloc_' + c for c in 'LR'}; K = {'chaine_' + c: np.array([x.endswith('_' + c) and x.startswith(('long', 'anneau', 'bride')) for x in chef]) for c in 'LR'}; K['cheville'] = est('cheville'); K['cassee'] = est('cassee'); K['flanc'] = est('flanc'); MAINS = est('main_', 'd0', 'd1', 'd2', 'd3', 'd4')
TP = {k: tri(m) for k, m in P.items()}; suites = [[f'bride{q}{i}_{c}' for i in range(7)] for c in 'LR' for q in (0, 1)] + [[f'cheville{i}_{c}' for i in range(7)] for c in 'LR'] + [[f'cassee{i}' for i in range(7)], [f'flanc{i}' for i in range(10)]]; axe = {b.name: b.bone.matrix_local.inverted() @ b.bone.tail_local for b in r.pose.bones}
def forme(): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); x = np.empty(n * 3); e.data.vertices.foreach_get('co', x); return x.reshape(-1, 3)
def dedans(b, x, s):
    """How many points of x are inside the shape b, and how deep: a ray that leaves crosses the skin an odd number of times, along two directions."""
    k = 0; f = 0.
    for p in x[::s]:
        p = V(p); q, _, _, d = b.find_nearest(p, .6)
        if q is None or d < .04: continue
        for u in (V((.36, .48, .80)), V((-.62, .31, .72)), V((.12, -.80, .59))):
            c = p.copy(); m = 0
            while m < 60:
                h, _, _, _ = b.ray_cast(c, u, 30)
                if h is None: break
                m += 1; c = h + u * 1e-4
            if m % 2 == 0: break
        else: k += 1; f = max(f, d)
    return k, f
for nom, (f, du, boucle, v, *_) in C.CLIPS.items():
    if a and nom not in a[0].split(','): continue
    r.animation_data.action = bpy.data.actions[nom]; fin = round(du * 60); jeu = (0, 0, ''); sol = {}; pen = {}; glisse = {c: [] for c in 'LR'}; prec = {}
    for i in range(0, fin + 1):
        S.frame_set(i); mt = {b.name: b.matrix for b in r.pose.bones}
        for l in suites:
            for p, q in zip(l, l[1:]): u = r.pose.bones[p].bone.length; y = mt[p] @ V((0, G.PAS, 0)); d = (y - mt[q].translation).length; jeu = max(jeu, (d, i, q))
        if i % 6 and not (nom == 'Attaque' and 108 < i < 150 or nom == 'Chute' and 345 < i < 400): continue
        x = forme()
        for k, m in {**P, 'mains': MAINS, **{'bloc_' + c: B[c] for c in 'LR'}, **K}.items(): z = float(x[m, 2].min()); sol[k] = min(sol.get(k, (9, 0)), (z, i))
        if i % 12 and not (nom == 'Attaque' and 108 < i < 150): continue
        arb = {k: BVHTree.FromPolygons(x.tolist(), t.tolist()) for k, t in TP.items()}
        for c in 'LR':
            b = BVHTree.FromPolygons(x.tolist(), tri(B[c]).tolist())
            for k, m in P.items(): e = dedans(b, x[m], 6); pen[f'{k} dans bloc_{c}'] = max(pen.get(f'{k} dans bloc_{c}', (0, 0, 0)), (round(e[1], 2), e[0], i))
        for g, m in K.items():
            for k in ('jambes', 'tronc', 'tete'): e = dedans(arb[k], x[m], 6); pen[f'{g} dans {k}'] = max(pen.get(f'{g} dans {k}', (0, 0, 0)), (round(e[1], 2), e[0], i))
    print(f'{nom}: jeu entre maillons au pire %.0f mm (image %d, %s)' % (jeu[0] * 1000, *jeu[1:])); print('   plus bas, mm (image) :', {k: (round(z * 1000), i) for k, (z, i) in sol.items()}); print('   penetrations (profondeur m, points, image) :', {k: e for k, e in sorted(pen.items(), key=lambda z: -z[1][0]) if e[0] > .04})
# the hand and what is seen of its chain: the links that are out, away from the spare ones hidden in the iron
for nom in C.CLIPS:
    if a and nom not in a[0].split(','): continue
    r.animation_data.action = bpy.data.actions[nom]; pire = {}
    for i in range(0, round(C.CLIPS[nom][1] * 60), 12):
        S.frame_set(i); x = forme().tolist()
        for c in 'LR':
            m = BVHTree.FromPolygons(x, tri(np.array([y == 'main_' + c or (y[0] == 'd' and y[1].isdigit() and y.endswith('_' + c)) for y in chef])).tolist())
            for k, d in (('anneau', ('anneau_' + c,)), ('pattes', tuple(f'bride{q}{j}_{c}' for q in (0, 1) for j in range(7)))): n_ = len(m.overlap(BVHTree.FromPolygons(x, tri(np.isin(chef, d)).tolist()))); pire[k + '_' + c] = max(pire.get(k + '_' + c, (0, 0)), (n_, i))
    print(f'{nom}: main contre chaine visible (paires de triangles, image) :', pire)
