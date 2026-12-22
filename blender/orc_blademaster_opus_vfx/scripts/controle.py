"""blender -b fichier.blend --python controle.py -- partie : measured checks. Parts: lame, corps, pose, ruban"""
import bpy, sys, math; sys.path.insert(0, '/Users/christian/Documents/repo/blender/orc_blademaster_opus_vfx/scripts')
import numpy as np, mesure, blocage as B, deux_mains as dm
from mathutils.bvhtree import BVHTree
part = sys.argv[sys.argv.index('--')+1]; sc = bpy.context.scene; D = [o for o in bpy.data.objects if o.name.startswith('FX_Dummy')]
def arbre(o, dg, garde=None):
    e = o.evaluated_get(dg); m = e.to_mesh(); V = [e.matrix_world@v.co for v in m.vertices]; F = [tuple(p.vertices) for p in m.polygons if garde is None or p.material_index in garde]; e.to_mesh_clear(); return BVHTree.FromPolygons(V, F)
if part in ('lame', 'corps'):
    s = bpy.data.objects['WP_Sabre']; blade = {i for i, m in enumerate(s.data.materials) if 'Blade' in m.name}; corps = [bpy.data.objects[n] for n in ('SK_Torso', 'SK_Head', 'CL_Pants', 'AR_Boots', 'AR_Skirt', 'AR_Bracers', 'AR_Pauldron', 'SK_Hand_L')]; use = {s} if part == 'lame' else set(corps)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o not in use and o not in D: o.hide_viewport = True
    R = {}
    for v2 in range(0, 2*B.FIN+1, 1 if part == 'lame' else 2):
        v = v2/2; sc.frame_set(int(v), subframe=v % 1); dg = bpy.context.evaluated_depsgraph_get(); T = [arbre(s, dg, blade)] if part == 'lame' else [arbre(o, dg) for o in corps]
        for d in D:
            if not d.hide_render and d['brulure'] < .95 and any(t.overlap(arbre(d, dg)) for t in T): R.setdefault(d.name, []).append(v)
    print('CONTROLE', part, 'traverse', R or 'rien')
if part == 'pose':
    arm = bpy.data.objects['ARM_Orc']; H = [o for o in bpy.data.objects if o.type == 'MESH']; [setattr(o, 'hide_viewport', True) for o in H]; bras = set(dm.OS+dm.DOIGTS); P = {}
    fils = lambda b: any(p.name in bras for p in [b]+b.parent_recursive)
    for a in (dm.SRC, dm.DST):
        dm.jouer(a); P[a] = []
        for f in range(66): sc.frame_set(f); P[a].append({b.name: np.array(b.matrix) for b in arm.pose.bones if not fils(b) and not b.name.startswith('CTRL')})
    print('CONTROLE pose', len(P[dm.SRC][0]), 'os hors bras, écart max mm', round(max(np.linalg.norm(x[k][:3,3]-y[k][:3,3]) for x, y in zip(*P.values()) for k in x)*1000, 4))
if part == 'ruban':
    S = mesure.lire()
    for c, p in B.COUPS.items():
        t, R = B.trace(*p['a'], S); T = R[:,3:]; X = S[(S[:,0] >= p['a'][0])&(S[:,0] <= p['a'][1]), 4:7]; A, E = T[:-1], np.diff(T, axis=0); q = np.clip(((X[:,None]-A)*E).sum(2)/(E**2).sum(1), 0, 1); d = np.linalg.norm(X[:,None]-A-q[...,None]*E, axis=2).min(1); print('CONTROLE ruban', c, 'écart max à la pointe cm', round(float(d.max())*100, 2))
