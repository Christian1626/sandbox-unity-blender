"""Unity export, step 0. The blade validated on 2026-12-22 (proposal B, planches/proposition_lame.png): longer, much wider towards the tip, notched back. Grip and guard untouched.
Reads the VFX file, writes travail/tryndamere.blend with the combo and its effects rebuilt around the new blade. The source is never saved."""
import bpy, sys, numpy as np
R = '/Users/christian/Documents/repo/blender/'
for p in ('orc_blademaster_opus/scripts', 'orc_blademaster_opus_anim/scripts', 'orc_blademaster_opus_vfx/scripts'):
    if R+p not in sys.path: sys.path.append(R+p)
from pose import B0, E0, unit
LONG, BAS, HAUT, COURBE, EPAIS, CRANS, CREUX = 1.50, 1.30, 2.35, 1.05, 1.5, 5, .075      # length, width at the guard and near the tip, curvature, thickness, notches and their depth in metres

def forger():
    o = bpy.data.objects['WP_Sabre']; me = o.data
    if o.get('tryndamere'): return
    P = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); lame = {i for i, m in enumerate(me.materials) if 'Blade' in m.name}; bl = np.array(sorted({v for p in me.polygons if p.material_index in lame for v in p.vertices})); c = np.array(o['prise_D'][:])
    B = P[bl]; T = np.linalg.svd(B-B.mean(0), full_matrices=False)[2][2]; s = (B-c)@B0; L = unit(B0-(B0@T)*T); W = unit(np.cross(L, T)); W = W if W@E0 > 0 else -W; r = B[s < s.min()+.03].mean(0); d = B-r; u, w, t = d@L, d@W, d@T; U = u.max()
    k = np.linspace(0, U, 60); f = lambda y: np.interp(u, k, np.convolve(np.pad(y, 3, 'edge'), np.ones(7)/7, 'valid')); lo = np.array([w[np.abs(u-x) < U/40].min() for x in k]); hi = np.array([w[np.abs(u-x) < U/40].max() for x in k]); mid = f((lo+hi)/2); demi = np.interp(u, k, (hi-lo)/2)
    x = u/U; e = np.clip((x-.02)/.60, 0, 1); y = (w-mid)*(BAS+(HAUT-BAS)*e*e*(3-2*e)); dos = np.clip((mid-w)/np.maximum(demi, 1e-3), 0, 1); q = (x-.10)/.68*CRANS; y -= CREUX*(q % 1)**1.6*((q > 0)&(q < CRANS))*dos**2
    P[bl] = r+np.outer(u*LONG, L)+np.outer(mid*LONG*COURBE+y, W)+np.outer(t*EPAIS, T); me.vertices.foreach_set('co', P.ravel()); me.update(); o['tryndamere'] = True; n = P[bl]-r; print('lame %.2f m' % (n@L).max(), flush=True)

# ------------------------------------------------------------------ blade against the floor
def points(nom='WP_Sabre'):
    """Blade vertices at rest, homogeneous."""
    me = bpy.data.objects[nom].data; lame = {i for i, m in enumerate(me.materials) if 'Blade' in m.name}; return np.array([(*me.vertices[v].co, 1) for v in sorted({v for p in me.polygons if p.material_index in lame for v in p.vertices})])
def tourner(D, w, axe, deg):
    """Hand motion D turned by deg around the wrist w."""
    from pose import axang, m4
    p = (D@np.r_[w, 1])[:3]; q = axang(axe, deg); return m4(q, p-q@p)@D
def bas(D, X): return float((X@D[2]).min())
def lever(D, w, X, z, lo=-30., hi=45.):
    """Angle that brings the lowest blade point to height z, and its axis: horizontal, square to the blade."""
    axe = unit(np.cross(D[:3, :3]@B0, (0, 0, 1.)))
    for _ in range(24):
        m = (lo+hi)/2; lo, hi = (m, hi) if bas(tourner(D, w, axe, m), X) < z else (lo, m)
    return hi, axe

def combo():
    """Same blows. The blade rests on the floor in guard, bites as deep as the old one in the slam, then scrapes the floor on the way back."""
    import deux_mains as dm, mesure, lisse; from pose import delta, ob, WR, M, rest; from mathutils import Matrix
    mesure.CACHE = R+'orc_blademaster_opus_unity/travail/lame.json'; NEUF = 'AN_Orc_Attack_Combo_Tryn'; act = bpy.data.actions[lisse.LIE].copy(); act.name = NEUF; act.use_fake_user = True; dm.SRC = NEUF; X = points(); w = WR*M; F = np.arange(0, 65.25, .5); ss = dm.ss; visible = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_viewport]
    for o in visible: o.hide_viewport = True
    fond = lambda f: float(np.interp(f, (48, 48.5, 49, 53, 54, 55, 56, 57), (0, -.12, -.22, -.24, -.20, -.12, -.03, 0)))
    for passe in range(2):
        dm.jouer(dm.DST); D = []
        for f in F: dm.temps(f); D.append(delta('R_hand'))
        ang, ax = np.zeros(len(F)), [np.array((1., 0, 0))]*len(F)
        for i, f in enumerate(F):
            if f < 4: a, ax[i] = lever(D[i], w, X, 0.); ang[i] = a*(1-ss(0, 4, f))
            if f >= 48.5: a, ax[i] = lever(D[i], w, X, fond(f)); ang[i] = max(a, 0) if f < 61 else a*ss(61, 64, f)+max(a, 0)*(1-ss(61, 64, f))
        k = int(np.argmax(F >= 49)); la = D[k][:3, :3].T@ax[k]
        for i, f in enumerate(F):
            if 41 < f < 49: ang[i] = ang[k]*ss(41, 48.5, f); ax[i] = D[i][:3, :3]@la                  # prepared overhead, where nobody sees it
        print('passe', passe, 'angles', {float(f): round(float(a), 1) for f, a in zip(F, ang) if abs(a) > .3 and f % 2 == 0}, flush=True)
        dm.jouer(NEUF); P = ob().pose.bones['R_hand']; Q = []
        for i, f in enumerate(F):
            dm.temps(f); P.matrix = Matrix((tourner(delta('R_hand'), w, ax[i], ang[i])@rest('R_hand')).tolist()); q = P.matrix_basis.to_quaternion(); Q.append(-q if Q and Q[-1].dot(q) < 0 else q)
        for bag, c in dm.fcurves(act):
            if '"R_hand"' in c.data_path and c.data_path.endswith('quaternion'):
                c.keyframe_points.clear(); c.keyframe_points.add(len(F)); c.keyframe_points.foreach_set('co', np.array([(f, q[c.array_index]) for f, q in zip(F, Q)], np.float32).ravel())
                for k_ in c.keyframe_points: k_.interpolation = 'BEZIER'; k_.handle_left_type = k_.handle_right_type = 'AUTO_CLAMPED'
                c.update()
        dm.construire()
    for o in visible: o.hide_viewport = False
    mesure.echantillonner(); L = []; dm.jouer(dm.DST)
    for f in F: dm.temps(f); L.append(bas(delta('R_hand'), X))
    print('BAS garde %.3f, coup 3 %.3f, retour %.3f, fin %.3f' % (L[0], min(L[96:112]), min(L[114:]), L[-1]))

if __name__ == '__main__':
    forger(); combo(); c = bpy.data.collections['FX_Lame']                       # left behind by effets.py: glow and light of the old blade
    for o in list(c.objects): bpy.data.objects.remove(o)
    import effets; effets.construire(); c = bpy.data.collections['FX_Lame']; c.objects.link(bpy.data.objects['FX_Lame_Lumiere'].copy())      # the validated render has this light twice
    assert sorted(o.name for o in c.objects) == ['FX_Lame_Aura', 'FX_Lame_Lumiere', 'FX_Lame_Lumiere.001'], list(c.objects)
    bpy.ops.wm.save_as_mainfile(filepath=R+'orc_blademaster_opus_unity/travail/tryndamere.blend', copy=True); print('FAIT', flush=True)
