"""Softer links between the blows: copies the original combo and smooths the upper body over time, only between contacts. Feet, legs and root are left alone. Then the two-handed action is rebuilt from that copy."""
import bpy
import numpy as np
import deux_mains as dm, mesure
ORIGINE, LIE = 'AN_Orc_Attack_Combo', 'AN_Orc_Attack_Combo_Lie'
SIGMA = [(0, 0), (9.6, 0), (11.5, 1.7), (15.5, 1.5), (18, 0), (24.6, 0), (26.5, 1.8), (35, 1.8), (40, 1.4), (44.5, 0), (50, 0), (52.5, 1.3), (62, 1.0), (65, 0)]      # action frame, strength in frames
def lisser():
    old = bpy.data.actions.get(LIE)
    if old: bpy.data.actions.remove(old)
    act = bpy.data.actions[ORIGINE].copy(); act.name = LIE; act.use_fake_user = True; G = {}
    for _, c in dm.fcurves(act):
        if '"' not in c.data_path: continue
        os = c.data_path.split('"')[1]
        if os == 'root' or os.startswith('CTRL') or any(k in os for k in ('_leg_', '_foot', '_toe')): continue
        G.setdefault(c.data_path, []).append(c)
    pas = .25; X = np.arange(-8, 73+pas/2, pas); F = np.arange(0, 65.25, .5); s = np.interp(F, *zip(*SIGMA)); W = np.exp(-.5*((F[:,None]-X[None])/np.maximum(s, 1e-3)[:,None])**2)*((X >= 0)&(X <= 65)); W /= W.sum(1, keepdims=True)
    for path, C in G.items():
        C.sort(key=lambda c: c.array_index); Y = np.array([[c.evaluate(x) for c in C] for x in X])
        if path.endswith('quaternion'):
            for i in range(1, len(Y)):
                if Y[i]@Y[i-1] < 0: Y[i] *= -1
        Z = W@Y
        if path.endswith('quaternion'): Z /= np.linalg.norm(Z, axis=1, keepdims=True)
        for j, c in enumerate(C):
            c.keyframe_points.clear(); c.keyframe_points.add(len(F)); c.keyframe_points.foreach_set('co', np.stack([F, Z[:,j]], 1).ravel().astype(np.float32))
            for k in c.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            c.update()
    return len(G)
def construire():
    n = lisser(); dm.SRC = LIE; dm.construire(); mesure.echantillonner(); print('pistes lissées', n)
