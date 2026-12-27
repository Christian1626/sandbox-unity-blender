"""mesures.py -- <monster folder> [clip] : checks travail/anime.blend. Bones that spin, feet that skate, floor, loop, faces turned inside out, limbs that cross. Ends with an error if a bone turns more than SEUIL between two images, or if a loop does not close. rig.GROUPES gives {part of the body: starts of the names of its bones}, clips.CLIPS the speeds."""
import bpy, sys, os, math, itertools; import numpy as np
from mathutils import Vector as V; from mathutils.bvhtree import BVHTree
ICI = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index('--') + 1:]; D = os.path.join(ICI, '..', a[0]); sys.path[:0] = [ICI, os.path.join(D, 'scripts')]
import modele as M, rig as G, clips as C
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, 'travail', 'anime.blend')); o = bpy.data.objects[M.NOM]; r = o.parent; S = bpy.context.scene; me = o.data; n = len(me.vertices); noms = {g.index: g.name for g in o.vertex_groups}
chef = [noms[max(v.groups, key=lambda g: g.weight).group] for v in me.vertices]; print('POIDS', max(len([g for g in v.groups if g.weight > 0]) for v in me.vertices), 'os par sommet au plus,', len(r.data.bones), 'os,', len(me.polygons), 'triangles, hauteur %.2f m' % max(v.co.z for v in me.vertices))
piece = np.empty(n, int); me.attributes['piece'].data.foreach_get('value', piece); T = np.array([p.vertices[:] for p in me.polygons]); repos = np.empty(n * 3); me.vertices.foreach_get('co', repos); repos = repos.reshape(-1, 3); q = repos[T]; vol = np.bincount(piece[T[:, 0]], np.einsum('ij,ij->i', q[:, 0], np.cross(q[:, 1], q[:, 2])) / 6); aretes = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); _, c = np.unique(aretes, axis=0, return_counts=True); print('PIECES', len(vol), 'retournees', int((vol < 0).sum()), 'aretes ouvertes', int((c != 2).sum()))
groupe = {g: np.array([any(x.startswith(d) for d in ds) for x in chef]) for g, ds in G.GROUPES.items()}; tri = {g: T[m[T].all(1)] for g, m in groupe.items()}; ecartes = {frozenset(x) for x in getattr(G, 'VOISINS', ())}
SEUIL = 60; rates = []      # degrees between two images at 60 per second: the fastest true moves of the Rodeur make 38 (forearm in the strike) and 45 (strip of bark); a bone that flips makes up to 180
def tourne(p, q): d = q @ p.inverted(); y = V((0, 1, 0)); w = (p @ y).rotation_difference(q @ y).inverted() @ d; return tuple(math.degrees(2 * math.acos(min(1, abs(x.w)))) for x in (d, w))      # whole turn, and the part around the length of the bone
def forme(): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); x = np.empty(n * 3); e.data.vertices.foreach_get('co', x); return x.reshape(-1, 3)
for nom, (f, duree, boucle, v, *_) in C.CLIPS.items():
    if len(a) > 1 and a[1] != nom: continue
    r.animation_data.action = bpy.data.actions[nom]; fin = round(duree * 60); av = getattr(C, 'avance', None) if nom == 'Attaque' else None; bas = (9, 0, ''); glisse = {}; croise = {}; prec = None; F = []; Q = []
    for i in range(fin + 1):
        S.frame_set(i); Q.append({b.name: b.matrix.to_quaternion() for b in r.pose.bones}); x = forme(); F.append(x) if i in (0, fin) else None; k = int(x[:, 2].argmin())
        if x[k, 2] < bas[0]: bas = (x[k, 2], i, chef[k])
        y = x.copy(); y[:, 1] -= v * i / 60 + (av(i / 60) if av else 0)
        if prec is not None:
            for g, m in groupe.items():
                if g.startswith('patte'):
                    s = m & (x[:, 2] < .010) & (prec[1][:, 2] < .010)
                    if s.sum() > 3: glisse.setdefault(g, []).append((float(np.median(np.linalg.norm((y - prec[0])[s, :2], axis=1))) * 1000, i))
        prec = (y, x)
        if i % 3 == 0:
            B = {g: BVHTree.FromPolygons(x.tolist(), t.tolist()) for g, t in tri.items()}
            for g, h in itertools.combinations(B, 2):
                if frozenset((g, h)) not in ecartes:
                    k = len(B[g].overlap(B[h]))
                    if k > croise.get((g, h), (0, 0))[0]: croise[(g, h)] = (k, i)
    print(f'{nom}: {fin} images, vitesse {v} m/s,', 'ecart de boucle %.2f mm,' % (1000 * np.linalg.norm(F[0] - F[1], axis=1).max()) if boucle else '', 'point le plus bas %.0f mm (image %d, %s)' % (bas[0] * 1000, bas[1], bas[2]))
    print('   glissement par image, mm : ' + ', '.join('%s %.1f (max %.1f a l image %d, %d images au sol)' % (g, sum(x[0] for x in l) / len(l), *max(l), len(l)) for g, l in glisse.items())); print('   croisements (paires de triangles, image) :', {f'{g}/{h}': k for (g, h), k in sorted(croise.items(), key=lambda z: -z[1][0])[:8]})
    tours = {b: [(*tourne(Q[i - 1][b], Q[i][b]), i) for i in range(1, fin + 1)] for b in Q[0]}; pire = sorted(((*max(l), b) for b, l in tours.items()), reverse=True); joint = max((tourne(Q[fin][b], Q[0][b])[0], b) for b in Q[0]); faux = {b: [x[2] for x in l if x[0] > SEUIL] for b, l in tours.items()}; faux = {b: l for b, l in faux.items() if l}
    print('   rotation entre deux images, degres (dont autour de sa longueur, image) :', ', '.join('%s %.0f (%.0f, %d)' % (b, x, w, i) for x, w, i, b in pire[:6]) + '; de la derniere image a la premiere %.2f (%s)' % joint)
    if faux: rates.append(nom); print('   ECHEC, os qui se retournent :', ', '.join(f'{b} {l}' for b, l in faux.items()))
    if boucle and joint[0] > .1: rates.append(nom); print('   ECHEC, la boucle ne se ferme pas')
print('ROTATIONS', 'ECHEC ' + ', '.join(rates) if rates else 'bonnes, moins de %d degres par image' % SEUIL); sys.exit(bool(rates))
