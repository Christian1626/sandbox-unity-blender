"""Second hand on the grip during the blows. Reads AN_Orc_Attack_Combo, writes AN_Orc_Attack_Combo_2M: only the arms and the left fingers change."""
import bpy, sys, math
import numpy as np
from mathutils import Matrix
RACINE = '/Users/christian/Documents/repo/blender/'
for p in ('orc_blademaster_opus/scripts', 'orc_blademaster_opus_anim/scripts'):
    if RACINE+p not in sys.path: sys.path.append(RACINE+p)
import pose
from pose import A, M, SH, EL, WR, unit, solve, axang, frame, m4, now, rest, delta, put, ob, upd

SRC, DST = 'AN_Orc_Attack_Combo', 'AN_Orc_Attack_Combo_2M'
PRISES = ((8, 13), (23, 28.5), (36.5, 55))     # both hands on the grip, in action frames
FONDU, PAS, SHIFT = 2.5, .5, .24                 # blend length, sampling step, longest move of the grip towards the left shoulder
OS = ['L_clavicle', 'L_arm_upper', 'L_arm_lower', 'L_hand', 'R_arm_upper', 'R_arm_lower', 'R_hand']
DOIGTS = [f'L_{n}_{k}' for n in ('index', 'middle', 'ring', 'little', 'thumb') for k in ('01', '02')]

def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def poids(f): return max(ss(a-FONDU, a, f)*(1-ss(b, b+FONDU, f)) for a, b in PRISES)
def jouer(nom):
    a = ob().animation_data
    for t in a.nla_tracks: t.mute = True
    a.action = bpy.data.actions[nom]; a.action_slot = a.action.slots[0]
def temps(f): bpy.context.scene.frame_set(int(math.floor(f)), subframe=f-math.floor(f)); upd()
def vers(a, b):
    a, b = unit(a), unit(b); v = np.cross(a, b); s = np.linalg.norm(v); return np.eye(3) if s < 1e-7 else axang(v/s, math.degrees(math.atan2(s, a@b)))
def fcurves(act):
    return [(bag, c) for l in act.layers for st in l.strips for bag in st.channelbags for c in list(bag.fcurves)]

def construire():
    o = bpy.data.objects['WP_Sabre']; c, g2, h = (np.array(o[k][:]) for k in ('prise_D', 'prise_G', 'axe')); cm, hm = c*M, h*M; F = np.arange(0, 65+PAS/2, PAS); cl = rest('L_clavicle')[:3,3]
    jouer(SRC); rec = []
    for f in F: temps(f); rec.append({b: delta(b) for b in OS}|{'Rcl': delta('R_clavicle')}|{'basis': {b: ob().pose.bones[b].matrix_basis.copy() for b in OS+DOIGTS}})
    W = np.array([poids(f) for f in F]); PHI = np.arange(0, 360, 15); cout = np.full((len(F), len(PHI)), 0.); data = {}
    for i, f in enumerate(F):
        if W[i] == 0: continue
        r = rec[i]; D = r['R_hand']; dh = unit(D[:3,:3]@h); g = (D@np.r_[g2, 1])[:3]; X = r['L_clavicle']; C0 = (X@np.r_[cl, 1])[:3]; S0 = (X@np.r_[SH, 1])[:3]
        ang = math.degrees(math.acos(np.clip(unit(S0-C0)@unit(g-C0), -1, 1))); q = axang(unit(np.cross(S0-C0, g-C0)), min(18, .35*ang)); X = m4(q, C0-q@C0)@X; S = (X@np.r_[SH, 1])[:3]; 
        for j, a in enumerate(PHI):
            R = axang(dh, a)@vers(hm, dh); w = g+R@(WR-cm); d = np.linalg.norm(w-S); lack = max(0, d-.985*(np.linalg.norm(EL-SH)+np.linalg.norm(WR-EL))); mv = min(lack+.01 if lack else 0, SHIFT); w2 = w+unit(S-w)*mv
            el = (rec[i]['L_clavicle'][:3,:3])@A(.55, .25, -.8); s = solve('L', S, X[:3,:3], w2, el, R); cout[i, j] = s[0]+9*mv+30*max(0, lack-SHIFT); data[i, j] = (X, S, R, w, s, unit(S-w)*mv)
    # smoothest roll of the left hand over time
    best = {}
    for a, b in PRISES:
        I = [i for i in range(len(F)) if W[i] > 0 and a-FONDU <= F[i] <= b+FONDU]; J = cout[I[0]].copy(); back = []
        turn = np.abs((PHI[:,None]-PHI[None]+180) % 360-180)/15.
        for i in I[1:]: K = J[:,None]+.35*turn**2; back.append(K.argmin(0)); J = K.min(0)+cout[i]
        j = int(J.argmin()); path = [j]
        for k in back[::-1]: j = int(k[j]); path.append(j)
        best.update(zip(I, path[::-1]))
    shift = np.zeros((len(F), 3))
    for i, j in best.items(): shift[i] = data[i, j][5]*W[i]
    k = np.exp(-.5*(np.arange(-4, 5)*PAS/.9)**2); k /= k.sum(); shift = np.stack([np.convolve(np.pad(shift[:,x], 4, 'edge'), k, 'valid') for x in range(3)], 1)
    act = bpy.data.actions.get(DST)
    if act: bpy.data.actions.remove(act)
    act = bpy.data.actions[SRC].copy(); act.name = DST; act.use_fake_user = True
    for bag, c_ in fcurves(act):
        if any(f'"{b}"' in c_.data_path for b in OS+DOIGTS): bag.fcurves.remove(c_)
    jouer(DST); ecart = []; prev = {}
    for i, f in enumerate(F):
        temps(f); r = rec[i]; P = ob().pose.bones; w = W[i]
        for b in OS+DOIGTS: P[b].matrix_basis = r['basis'][b]
        upd()
        # right arm: same hand orientation, grip moved, twist carried over from the source
        Sr = (r['Rcl']@np.r_[SH*M, 1])[:3]; E = (r['R_arm_upper']@np.r_[EL*M, 1])[:3]; H = (r['R_hand']@np.r_[WR*M, 1])[:3]; H2 = H+shift[i]; a, b = np.linalg.norm(E-Sr), np.linalg.norm(H-E); u = H2-Sr; d = min(np.linalg.norm(u), .995*(a+b)); u = unit(u); n = E-Sr-((E-Sr)@u)*u; n = unit(n); ca = np.clip((a*a+d*d-b*b)/(2*a*d), -1, 1); E2 = Sr+a*(ca*u+math.sqrt(1-ca*ca)*n); H2 = Sr+u*d
        q1, q2 = vers(E-Sr, E2-Sr), vers(H-E, H2-E2)
        put('R_arm_upper', m4(q1, Sr-q1@Sr)@r['R_arm_upper']); put('R_arm_lower', m4(q2, E2-q2@E)@r['R_arm_lower']); put('R_hand', m4(np.eye(3), H2-H)@r['R_hand'])
        if w > 0:
            X, S, R, w0, _, _ = data[i, best[i]]; D = delta('R_hand'); wr = (D@np.r_[g2, 1])[:3]+R@(WR-cm); el = r['L_clavicle'][:3,:3]@A(.55, .25, -.8); s = solve('L', S, X[:3,:3], wr, el, R); _, E, Ru, Rl, ax, Rh, tw, hu, H, over, wb = s; Rl = axang(ax, tw*.55)@Rl
            put('L_clavicle', X); put('L_arm_upper', m4(Ru, S-Ru@SH)); put('L_arm_lower', m4(Rl, E-Rl@EL)); put('L_hand', m4(Rh, H-Rh@WR))
            if w > .999: ecart.append((round(over*100, 1), round(wb), round(tw), f))
            goal = {b: P[b].matrix_basis.to_quaternion() for b in OS[:4]}
            for b in OS[:4]: q = r['basis'][b].to_quaternion(); g = goal[b]; g = -g if q.dot(g) < 0 else g; P[b].matrix_basis = q.slerp(g, w).to_matrix().to_4x4()
            for b in DOIGTS:
                a = (58 if b.endswith('01') else 66) if 'thumb' not in b else 34; q = r['basis'][b].to_quaternion(); g = Matrix.Rotation(-math.radians(a), 3, 'X').to_quaternion(); g = -g if q.dot(g) < 0 else g; P[b].matrix_basis = q.slerp(g, min(1, w*1.0)).to_matrix().to_4x4()
        for b in OS+DOIGTS:
            pb = P[b]; path = 'rotation_quaternion' if pb.rotation_mode == 'QUATERNION' else 'rotation_euler'
            if path == 'rotation_quaternion':
                q = pb.rotation_quaternion.copy()
                if b in prev and prev[b].dot(q) < 0: q.negate(); pb.rotation_quaternion = q
                prev[b] = q
            pb.location = (0, 0, 0); pb.keyframe_insert(path, frame=float(f))
    for _, c_ in fcurves(act):
        if any(f'"{b}"' in c_.data_path for b in OS+DOIGTS):
            for k_ in c_.keyframe_points: k_.interpolation = 'BEZIER'; k_.handle_left_type = k_.handle_right_type = 'AUTO_CLAMPED'
            c_.update()
    print('déplacement max de la prise cm', round(np.linalg.norm(shift, axis=1).max()*100, 1), 'à A', F[np.linalg.norm(shift, axis=1).argmax()])
    print('main gauche trop courte cm (max)', max(e[0] for e in ecart), 'images', [(float(e[3]), float(e[0])) for e in ecart if e[0] > .5]); print('poignet max', max((e[1], float(e[3])) for e in ecart), 'torsion max', max((abs(e[2]), float(e[3])) for e in ecart))

if __name__ == '__main__': construire()
