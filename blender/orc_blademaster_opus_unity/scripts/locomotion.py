"""Unity export, step 1b. Walk and run rebuilt on recorded strides: foulees_ref.json is the average of 20 strides of the CMU motion capture database
(runs 09_01 09_05 09_07 16_45 16_46 35_22, brisk walks 07_11 07_12 08_09 08_10), in leg lengths, phase 0 = left foot contact.
The right arm is stretched behind and drags the blade: solved on every frame so that the blade never leaves the floor.
Reads the VFX file, writes travail/locomotion.blend. The source is never saved."""
import bpy, sys, os, json, math, numpy as np
R = '/Users/christian/Documents/repo/blender/'
for p in ('orc_blademaster_opus/scripts', 'orc_blademaster_opus_anim/scripts', 'orc_blademaster_opus_unity/scripts'): sys.path.append(R+p)
import pose, actions, curves, follow, tryndamere as T
from pose import *
from actions import body, clav, sword, wind, upd

LEG = .950; REF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'foulees_ref.json')))
# frames per stride, frames on the ground, metres per frame, contact point ahead of the hips, half width of the track, ankle height of the reference when flat, foot angle when flat, height kept in the swing, how much lower the orc runs, right arm: angle from the vertical and its swing, spread, blade heading and roll (found by scanning: grip and blade cross nothing)
C = {'AN_Orc_Run': dict(ref='course', N=18, st=5, v=.163, y0=-.235, x=.155, plat=.075, pied=-20, haut=.88, bas=.050, yaw=6, bras=(56, 5), ecart=.36, cap=.12, fil=180, lacet=.05), 'AN_Orc_Walk': dict(ref='marche', N=28, st=18, v=.0702, y0=-.475, x=.185, plat=.100, pied=-14, haut=.95, bas=.030, yaw=9, bras=(34, 5), ecart=.36, cap=.12, fil=180, lacet=.03)}

def lisse(x, h=7):
    """Loop as a few harmonics: smooth, and exactly periodic."""
    f = np.fft.rfft(np.asarray(x)[:-1], axis=0); f[h+1:] = 0; n = len(x)-1
    return lambda p: float(np.real(f[0]/n+sum(2*f[k]/n*np.exp(2j*math.pi*k*p) for k in range(1, h+1))))
for c in C.values():
    r = REF[c['ref']]; a, o = np.array(r['Achev']), np.array(r['Aorteil']); d = o-a; c['av'], c['ht'], c['H'] = lisse(a[:, 0]), lisse(a[:, 2]), lisse(r['H'])
    q = np.degrees(np.unwrap(np.arctan2(d[:, 2], d[:, 0])))-c['pied']; c['pi'] = lisse(q)
def pivot(p):
    """Where the ankle goes (forwards, up) when the foot tips around its heel (p > 0) or its ball (p < 0)."""
    q = rad(abs(p)); s, k = math.sin(q), math.cos(q); return (-.1765*k+.085*s+.1765, .1765*s+.085*k-.085) if p < 0 else (.1385*k-.130*s-.1385, .1385*s+.130*k-.130)
def pied(c, f):
    """Foot parameters at frame f of its own stride: rolls on the moving ground, then follows the recorded ankle."""
    f = f % c['N']; p = f/c['N']; to = c['st']/c['N']; ang = lambda q: float(np.clip(c['pi'](q), -112, 24))
    if f <= c['st']: return c['y0']+c['v']*f, 0., ang(p)
    def cible(q): g = pivot(ang(q)); return -c['av'](q)*LEG+g[0], (c['ht'](q)-c['plat'])*LEG*c['haut']-g[1]
    (y, z), (ya, za), (yb, zb) = cible(p), cible(to), cible(1.); s = (p-to)/(1-to); s = s*s*(3-2*s)
    return y+(c['y0']+c['v']*c['st']-ya)*(1-s)+(c['y0']-yb)*s, max(0., z-za*(1-s)-zb*s), ang(p)
_foot = pose.foot
def foot(s, x, y, yaw, pitch=0, z=0, knee=0., bank=0.):
    """In the air the claws follow the foot instead of staying flat."""
    _foot(s, x, y, yaw, pitch=pitch, z=z, knee=knee)
    if pitch < 0 and z > 0:
        t = min(1, z/.09); t = t*t*(3-2*t); b = ob().pose.bones[f'{s}_toe']; b.matrix_basis = Matrix().lerp(b.matrix_basis, 1-t*max(0, 1-18/abs(pitch))) if t < 1 else Matrix().lerp(b.matrix_basis, min(1, 18/abs(pitch))); b.matrix_basis = b.matrix_basis.to_quaternion().to_matrix().to_4x4()
curves.foot = actions.foot = foot
def pieds(nom, _=None):
    c = C[nom]; N = c['N']; out = {}
    for s, d in (('L', 0), ('R', N/2)): L = [pied(c, f-d) for f in range(N+1)]; m = 1 if s == 'L' else -1; out[s] = np.array([(c['x']*m, y, c['yaw']*m, q, z, 0) for y, z, q in L])
    return out
_feet = curves.feet; curves.feet = lambda nom, R_: pieds(nom) if nom in C else _feet(nom, R_)

def base(nom, f):
    c = C[nom]; p = f/c['N']; F = pieds(nom); actions.begin(); return c, (lambda d, k=1: math.cos(2*math.pi*k*(p-d))), (.130+(c['H'](p)-c['plat'])*LEG)-1.030-c['bas'], lambda: [foot(s, *F[s][f][:3], pitch=F[s][f][3], z=F[s][f][4]) for s in 'LR']
def vers(a, b):
    a, b = unit(a), unit(b); v = np.cross(a, b); s = np.linalg.norm(v); return np.eye(3) if s < 1e-7 else axang(v/s, math.degrees(math.atan2(s, a@b)))
X = []; MESURE = {}
def trainer(nom, f):
    """Right arm pulled back by the weight, 7 degrees from straight, blade lying on its edge on the floor behind the orc."""
    if not X: X.append(T.points())
    c = C[nom]; w = lambda d, k=1: math.cos(2*math.pi*k*(f/c['N']-d)); upd(); D = delta('R_clavicle'); K, sh, el, wr = D[:3,:3], SH*M, EL*M, WR*M; S = (D@np.r_[sh, 1])[:3]; a, b = np.linalg.norm(el-sh), np.linalg.norm(wr-el)
    th = rad(c['bras'][0]-c['bras'][1]*w(-.04)); u = unit(A(-c['ecart'], math.sin(th), -math.cos(th))); d = .9981*(a+b); n = A(0, 1, .6); n = unit(n-(n@u)*u); k = (a*a+d*d-b*b)/(2*a*d); E = S+a*(k*u+math.sqrt(1-k*k)*n); H = S+d*u
    Rh = frame(A(c['cap']+c['lacet']*w(.10), .97, -.35), A(math.cos(rad(c['fil'])), .1, -math.sin(rad(c['fil']))-.05*w(.2, 2)))@frame(B0, E0).T; h = m4(Rh, H-Rh@wr); g, axe = T.lever(h, wr, X[0], -.004); h = T.tourner(h, wr, axe, g); Rh = h[:3,:3]
    Ru = vers(K@(el-sh), E-S)@K; Rl = vers(Ru@(wr-el), H-E)@Ru; ax = unit(H-E); t = twist_of(Rh@Rl.T, ax); Ru = axang(unit(E-S), .42*t)@Ru; Rl = axang(ax, .75*t)@Rl      # half turn shared by shoulder, forearm and wrist, as in a real arm
    MESURE[nom, f] = dict(coude=math.degrees(math.acos(np.clip(unit(E-S)@unit(H-E), -1, 1))), torsion=t, poignet=math.degrees(math.acos(np.clip(unit(Rh@(wr-el))@ax, -1, 1))), main=H[2], bas=T.bas(h, X[0]))
    put('R_arm_upper', m4(Ru, S-Ru@sh)); put('R_arm_lower', m4(Rl, E-Rl@el)); put('R_hand', h)
_corps = curves.body_curves
def body_curves(nom):
    """After the smoothing of the body: the right arm gets one key per frame."""
    _corps(nom)
    if nom not in C: return
    N = C[nom]['N']; B = ('R_arm_upper', 'R_arm_lower', 'R_hand'); L = {b: [] for b in B}; sc = bpy.context.scene; import boards; boards.use(nom)
    for f in range(N+1):
        sc.frame_set(f); trainer(nom, f)
        for b in B: q = np.array(ob().pose.bones[b].matrix_basis.to_quaternion()); L[b].append(-q if L[b] and L[b][-1]@q < 0 else q)
    for c in actions.curves(bpy.data.actions[nom]):
        b = c.data_path.split('"')[1]
        if b not in B or not c.data_path.endswith('quaternion'): continue
        L[b][-1] = L[b][0]*np.sign(L[b][0]@L[b][-1]); c.keyframe_points.clear(); c.keyframe_points.add(N+1); c.keyframe_points.foreach_set('co', np.array([(f, q[c.array_index]) for f, q in enumerate(L[b])], np.float32).ravel())
        for k in c.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO'
        c.update()
    print('BRAS', nom, {k: '%.2f..%.2f' % (min(m[k] for (a, _), m in MESURE.items() if a == nom), max(m[k] for (a, _), m in MESURE.items() if a == nom)) for k in ('coude', 'torsion', 'poignet', 'main', 'bas')}, flush=True)
curves.body_curves = body_curves

def course(f):
    """The trunk works: it dives over the leg that lands, the shoulders turn against the hips and roll towards the standing leg. The head cancels most of it."""
    c, w, z, poser = base('AN_Orc_Run', f); t = w(-.03)
    body((.045*w(.14), 0, z), rx=13, ry=-5.5*w(.12), rz=-13*t, sp=(25+6*w(.17, 2), 13.5*w(.14), -10+36*t), head=(-32-5*w(.20, 2), -5.5*w(.14), 10-21*t)); clav(l=(0,0,7*t), r=(0,0,-12+4*t)); poser()      # right shoulder held back by the weight
    s = w(-.04); rot('L_arm_upper', rx=12+42*s, ry=8, rz=-8+10*s); rot('L_arm_lower', rx=-86+22*w(.0), rz=10); rot('L_hand', rx=0); curl(72); upd()
    trainer('AN_Orc_Run', f); wind(0, .62, .05)
def marche(f):
    c, w, z, poser = base('AN_Orc_Walk', f); t = w(-.02)
    body((.040*w(.30), 0, z), rx=6, ry=-3.5*w(.18), rz=-10*t, sp=(7+1.2*w(.10, 2), 4.5*w(.20), -6+16*t), head=(-11-1*w(.14, 2), 0, 6-8*t)); clav(l=(0,0,-5*t), r=(0,0,-9-3*t)); poser()
    s = w(-.01); rot('L_arm_upper', rx=-2+27*s, ry=2); rot('L_arm_lower', rx=-30+13*w(.05), rz=6); rot('L_hand', rx=-6*s); curl(42)
    trainer('AN_Orc_Walk', f); wind(0, .05, 0)

P = lambda g, f: (lambda: g(f))
def faire():
    for n, g, cles in (('AN_Orc_Run', course, (0, 2, 4, 7, 9, 11, 13, 16, 18)), ('AN_Orc_Walk', marche, (0, 3, 7, 10, 14, 17, 21, 24, 28))):
        c = C[n]; actions.ACT[n] = (c['N'], [(f, str(f), P(g, f)) for f in cles]); curves.LOOP[n] = c['v']; curves.STANCE[n] = c['st']
    for t in ob().animation_data.nla_tracks: t.mute = True
    T.forger(); pose.reset(); follow.calibrate(); curves.room()
    for n in C: curves.make(n); print('FAIT', n, 'vitesse %.2f m/s' % (C[n]['v']*30), flush=True)
    bpy.data.libraries.write(R+'orc_blademaster_opus_unity/travail/locomotion.blend', {bpy.data.actions[n] for n in C}, fake_user=True)
if __name__ == '__main__': faire()
