"""monte.py -- [haut,bas,pieces] : puts all the parts in travail/monte.blend, with their weights. haut_<part>: carved; bas_<part>: light; pieces: iron, chains, cloth, heart."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assemble import *; import apercu, time; t0 = time.time(); apercu.neuf(); garde = []
def repos(o): me = o.data; P = coord(me); me.attributes.new('REPOS', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', P.astype(np.float32).ravel())
fer.construire()
o = boite_objet(); repos(o); [o.data.materials.append(bpy.data.materials.new(n)) for n in F.MATS]
import collections; n_ = collections.Counter(); [n_.update({F.MATS[m]: len(f) - 2}) for m, f in zip(F.B.m, F.B.f)]; total = sum(n_.values()); print('PIECES', dict(n_))
bpy.data.materials.new('PEAU'); bpy.data.materials.new('CRANE'); bpy.data.materials.new('PIERRE')
for n, k in SCULPT.items():
    h = charge(n); b = leger(h, k); noms, W = os_de(b, n); copie_poids(h, b, noms, W); h.name = 'haut_' + n; b.name = 'bas_' + n; [(repos(x), x.data.materials.append(bpy.data.materials[MAT(n)])) for x in (h, b)]; total += len(b.data.polygons); print('  %-8s haut %7d faces, bas %6d triangles  %.0f s' % (n, len(h.data.polygons), len(b.data.polygons), time.time() - t0), flush=True)
G.squelette(); noms = {g.name for o in bpy.data.objects if o.type == 'MESH' for g in o.vertex_groups}; print('TOTAL', total, 'triangles,', len(G.OS), 'os ; inconnus', noms - set(G.OS), '; os sans maille', sorted(set(G.OS) - noms))
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(M.TR, 'monte.blend')); print('ECRIT monte.blend %.0f s' % (time.time() - t0))
