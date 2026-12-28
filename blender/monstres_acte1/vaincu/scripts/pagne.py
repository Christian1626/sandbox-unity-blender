"""pagne.py [clip] : does the loincloth go through the legs? commun/mesures.py compares the limbs with each other, not the cloth. For every third image: how many points of the hanging cloth are inside a thigh, a shin or a knee plate, how deep, and at which image. Then how many pairs of triangles of this cloth cross the shield and the spear (without its own rags)."""
import bpy, sys, os; import numpy as np
from mathutils import Vector as V; from mathutils.bvhtree import BVHTree
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, '..', '..', 'commun')]
import modele as M, clips as C
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
bpy.ops.wm.open_mainfile(filepath=os.path.join(ICI, '..', 'travail', 'anime.blend')); o = bpy.data.objects[M.NOM]; r = o.parent; S = bpy.context.scene; me = o.data; n = len(me.vertices); noms = {g.index: g.name for g in o.vertex_groups}
chef = [noms[max(v.groups, key=lambda g: g.weight).group] for v in me.vertices]; T = np.array([p.vertices[:] for p in me.polygons]); tissu = np.array([me.materials[p.material_index].name.startswith('TISSU') for p in me.polygons]); sombre = np.array([me.materials[p.material_index].name.startswith('SOMBRE') for p in me.polygons])
jambe = np.array([x.startswith(('cuisse_', 'jambe_')) for x in chef]); libre = np.array([x.startswith(('toile_pagne', 'toile_dos0', 'toile_dos1', 'toile_dos2')) and not x.startswith(('toile_dos20', 'toile_dos21')) for x in chef]); J_ = T[jambe[T].all(1) & ~tissu]; Q = T[libre[T].all(1) & tissu]; P = sorted(set(Q.ravel().tolist())); armes = {n: T[np.array([x == n for x in chef])[T].all(1)] for n in ('bouclier', 'lance')}; print('PAGNE', len(P), 'points de tissu,', len(J_), 'triangles de jambe')
for nom, (f, duree, *_) in C.CLIPS.items():
    if a and a[0] != nom: continue
    r.animation_data.action = bpy.data.actions[nom]; L = []; croise = {n: (0, 0) for n in armes}
    for i in range(0, round(duree * 60) + 1, 3):
        S.frame_set(i); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); x = np.empty(n * 3); e.data.vertices.foreach_get('co', x); x = x.reshape(-1, 3); B = BVHTree.FromPolygons(x.tolist(), J_.tolist()); d = []
        for k in P:      # inside: the nearest face of the leg turns its back, and most rays meet the inner side of a face
            p = V(x[k]); q, nn, _, l = B.find_nearest(p, .10)
            if q is not None and (p - q).dot(nn) < 0 and l > .004:
                h = [B.ray_cast(p, V(u), .5) for u in ((0, -1, 0), (1, 0, .2), (-1, 0, .2), (0, 1, .1))]
                if sum(1 for c, w, *_ in h if c is not None and w.dot(c - p) > 0) >= 3: d.append(l * 1000)
        tissu_ = BVHTree.FromPolygons(x.tolist(), Q.tolist())
        for n_, t in armes.items(): croise[n_] = max(croise[n_], (len(tissu_.overlap(BVHTree.FromPolygons(x.tolist(), t.tolist()))), i))
        L.append((len(d), max(d, default=0.), i))
    print(f'{nom}: au pire {max(L)[0]} points sur {len(P)} (image {max(L)[2]}), en moyenne {sum(x[0] for x in L) / len(L):.1f}, au plus profond {max(x[1] for x in L):.0f} mm ; paires de triangles avec', ', '.join(f'{n_} {k} (image {i})' for n_, (k, i) in croise.items()))
