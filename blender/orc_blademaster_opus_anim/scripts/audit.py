"""Figures measured on every frame of an action."""
import bpy, math, numpy as np
from mathutils import Vector
import pose, follow, actions, curves, boards
from pose import *
from follow import BVHTree
from rig import A, M

def bvh(n, keep=None, D=None):
    P, X, names, F = follow.skinned(n); V = follow.posed(n); return BVHTree.FromPolygons(V.tolist(), F if keep is None else [f for f in F if keep(P[f[0]])])
REST_X = [0]
def rest_cross(): pose.reset(); REST_X[0] = len(bvh('AR_Skirt').overlap(bvh('CL_Pants')))
def audit(name):
    boards.use(name); loop = name in curves.LOOP; end = actions.ACT[name][0]; v = curves.LOOP.get(name, 0.); r = dict(images=end+1); prev = None; slip = {}; sink = []; blade = []; low = []; skirt = []; cross = []; pau = []; grip = []; miss = []; sh = []; pose0 = None; tips = []; sp = []; neck = []
    BT, HD = follow.skinned('AR_Boots')[0], follow.skinned('SK_Head')[0]; rim = HD[:,2] < HD[:,2].min()+.012; TP = follow.skinned('SK_Torso')[0]
    d0 = None
    for f in range(end+1):
        boards.frame(f); V = follow.posed('AR_Boots'); sink.append(float(V[:,2].min()))
        if prev is not None:
            for s in 'LR':
                m = ((BT[:,0] > 0) == (s == 'L'))&(V[:,2] < .006)&(prev[:,2] < .006)
                if m.sum() > 12:
                    d = np.linalg.norm((V[m]-prev[m])[:,:2]-A(0, v, 0)[:2], axis=1); piv = s == 'L' and name in curves.SPIN and curves.SPIN[name][0] < f <= curves.SPIN[name][1]
                    slip[(s, f)] = float(np.percentile(d, 5) if piv else np.median(d))       # a pivoting foot turns around one still point
        prev = V; b, z = actions.measure(); blade += [(f, b)] if b else []; low.append(z)
        cross.append(len(bvh('AR_Skirt').overlap(bvh('CL_Pants')))); t = follow.tree(['CL_Pants']); w = max(max(0, follow.worst(follow.plate_pts(k), delta(k), t)-follow.REST[k]) for k in follow.REST); skirt.append(w*1000)
        k = len(bvh('AR_Pauldron').overlap(bvh('SK_Head'))); pau.append(k)
        nk = follow.posed('SK_Head')[rim]; tt = bvh('SK_Torso'); neck.append(max(tt.find_nearest(Vector(p))[3] for p in nk[::3])*1000)
        g = np.linalg.inv(delta('R_hand'))@np.r_[follow.posed('WP_Sabre')[0], 1]; grip.append(g[:3])
        for s in 'LR':
            miss.append(np.linalg.norm(now(f'{s}_foot')[:3,3]-now(f'CTRL_{s}_foot')[:3,3])*1000); m = A(1,1,1) if s == 'L' else M; C = delta(f'{s}_clavicle')[:3,:3].T@delta(f'{s}_arm_upper')[:3,:3]; sh.append((round(abs(twist_of(C, unit((EL-SH)*m)))), f, s))
        X = np.array([np.linalg.inv(delta('root'))@delta(b.name) for b in ob().data.bones if b.use_deform]); pose0 = X if pose0 is None else pose0; tips.append(actions.tip())
    g_ = np.linalg.norm((X-pose0)[:,:3,3], axis=1); r['os le plus ecarte'] = [b.name for b in ob().data.bones if b.use_deform][int(g_.argmax())]; r['ecart debut/fin mm'] = round(float(np.linalg.norm((X-pose0)[:,:3,3], axis=1).max())*1000, 2); r['glissement median mm/image'] = round(float(np.median(list(slip.values()) or [0]))*1000, 2); k = max(slip, key=slip.get) if slip else None; r['glissement max mm/image'] = (round(slip[k]*1000, 1), *k) if k else None
    r['pied sous le sol mm'] = round(min(0, min(sink))*1000, 1); r['lame dans le corps'] = blade; r['bas de lame mm'] = (min(low), int(np.argmin(low))); r['jupe dans la cuisse mm'] = (round(max(skirt)), int(np.argmax(skirt)), sum(x > 15 for x in skirt)); r['jupe/pantalon triangles (repos '+str(REST_X[0])+')'] = (max(cross), int(np.argmax(cross)), cross[0], [i for i, x in enumerate(cross) if x > 1.6*max(cross[0], REST_X[0])]); r['epauliere/tete triangles'] = (max(pau), int(np.argmax(pau)), pau[0])
    r['cou ouverture mm'] = (round(min(neck), 1), round(max(neck), 1)); r['sabre/main mm'] = round(float(np.ptp(np.array(grip), axis=0).max())*1000, 3); r['cheville hors IK mm'] = (round(max(miss), 1), int(np.argmax(miss))//2); r['rotation epaule max'] = max(sh); r['pointe m/image max'] = round(float(np.linalg.norm(np.diff(np.array(tips), axis=0), axis=1).max()), 2)
    return r
def sheet(name, out, frames, size=(300,300), samples=6, views=((0,'face'),(-90,'profil'))):
    from shoot import shot
    boards.use(name); tall = 'Heavy' in name or 'Combo' in name
    for f in frames:
        boards.frame(f); r = delta('root')[:3,3]
        for az, v in views: shot(f'{out}{actions.FILES[name]}_{f:02d}_{v}.png', az, (r[0], r[1], 1.72 if tall else 1.30), 4.5 if tall else 3.9, size, samples=samples)
