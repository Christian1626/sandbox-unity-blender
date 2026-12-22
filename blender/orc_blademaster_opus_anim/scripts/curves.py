"""From stepped key poses to motion. Trunk, head and arms: sparse Bezier keys, editable. Root of the attacks, feet, skirt and
hanging chains: one key per frame, because contacts, pivots and collisions have to hold on every frame."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
import pose, follow, actions
from pose import *
from follow import bones_of, lengths
from rig import A, M

G = 9.81/900                                                                                # gravity in metres per frame squared
LOOP = {'AN_Orc_Walk': actions.STEP/16, 'AN_Orc_Run': actions.SPEED}                          # treadmill speed, metres per frame
STANCE = {'AN_Orc_Walk': 16, 'AN_Orc_Run': 5}
SPIN = {'AN_Orc_Attack_Light_02': (0, 22, 0.), 'AN_Orc_Attack_Combo': (14, 33, actions.Y1)}   # frames where the body turns around the front foot
CH = {'hair_tail': ('head', .80, .38, .55), 'ribbon_a': ('head', .62, .30, .50), 'ribbon_b': ('head', .62, .30, .50), 'beard': (None, .85, .60, .6), 'tassel': ('R_hand', .60, .42, .45)}
FLUTTER = {'ribbon_a': .55, 'ribbon_b': .55, 'hair_tail': .12}
CLOTH = {'banner': (1, .46, .30), 'tails': (1, .52, .36), 'back': (-1, .42, .27)}

# ------------------------------------------------------------------ interpolation
def slopes(x, y, cyc):
    """Monotone (PCHIP) tangents."""
    if cyc: x = np.r_[x[-2]-x[-1]+x[0], x, x[-1]+x[1]-x[0]]; y = np.r_[y[-2]-y[-1]+y[0], y, y[-1]+y[1]-y[0]]
    h = np.diff(x); d = np.diff(y)/h; m = np.zeros(len(x))
    for i in range(1, len(x)-1):
        if d[i-1]*d[i] > 0: a, b = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (a+b)/(a/d[i-1]+b/d[i])
    return m[1:-1] if cyc else m
def hermite(x, y, m, f):
    i = int(np.clip(np.searchsorted(x, f, 'right')-1, 0, len(x)-2)); h = x[i+1]-x[i]; t = (f-x[i])/h
    return (2*t**3-3*t**2+1)*y[i]+(t**3-2*t**2+t)*h*m[i]+(3*t**2-2*t**3)*y[i+1]+(t**3-t**2)*h*m[i+1]
def track(x, y, cyc=False): x, y = np.asarray(x, float), np.asarray(y, float); m = slopes(x, y, cyc); return lambda f: hermite(x, y, m, f)
wrap = lambda a: (a+180) % 360-180

def roots(name):
    """Root parameters for each frame; around the front foot during a spin."""
    rec = actions.REC[name]; x = [r[0] for r in rec]; T = [track(x, [r[1]['root'][i] for r in rec], name in LOOP) for i in range(4)]; a, b, y0 = SPIN.get(name, (1, 0, 0)); out = []
    for f in range(int(x[-1])+1):
        px, py, pz, yaw = [float(t(f)) for t in T]
        if a <= f <= b: P = A(actions.FL[0], actions.FL[1], 0); q = R3('Z', yaw)@(-P)+P; px, py = q[0], q[1]+y0
        out.append((px, py, pz, yaw))
    return out
def feet(name, R):
    """Foot parameters for each frame: constant speed on the ground, monotone in the air, carried by the body during a spin."""
    rec = actions.REC[name]; x = np.array([r[0] for r in rec], float); end = int(x[-1]); out = {}
    for s in 'LR':
        K = np.array([r[1][s] for r in rec], float); K[:,2] = np.degrees(np.unwrap(np.radians(K[:,2]))); F = np.zeros((end+1, 6))
        if name in LOOP:
            half = end/2; on = 0. if s == 'L' else half; st = STANCE[name]; v = LOOP[name]
            for c in range(6):
                m = slopes(x, K[:,c], True)
                if c == 1:                                                                    # belt speed imposed while the foot is down
                    for i, k in enumerate(x):
                        if (k-on) % end <= st: m[i] = v
                F[:,c] = [hermite(x, K[:,c], m, f) for f in range(end+1)]
            F[:,4] = np.maximum(F[:,4], 0)
        else:
            T = [track(x, K[:,c]) for c in range(6)]; ry = np.array([r[1]['root'][3] for r in rec])
            loc = lambda p, r: (R3('Z', -r[3])@A(p[0]-r[0], p[1]-r[1], 0))[:2]
            for f in range(end+1):
                i = int(np.clip(np.searchsorted(x, f, 'right')-1, 0, len(x)-2)); a, b = K[i], K[i+1]; t = (f-x[i])/(x[i+1]-x[i]); e = t*t*(3-2*t); F[f] = [q(f) for q in T]; far = np.linalg.norm(b[:2]-a[:2])
                if s == 'R' and abs(ry[i+1]-ry[i]) > 30:                                       # swinging leg of the turn: interpolated in the frame of the body
                    r0, r1, r = R[int(x[i])], R[int(x[i+1])], R[f]; p = loc(a, r0)*(1-e)+loc(b, r1)*e; w = R3('Z', r[3])@A(p[0], p[1], 0)+A(r[0], r[1], 0); y0 = wrap(a[2]-r0[3]); y1 = y0+wrap(b[2]-r1[3]-y0)
                    F[f,:3] = w[0], w[1], y0*(1-e)+y1*e+r[3]
                elif far < .02: F[f,:2] = a[:2]*(1-e)+b[:2]*e
                else:
                    F[f,:2] = a[:2]*(1-e)+b[:2]*e
                    if a[4] < .01 and b[4] < .01 and far > .08: F[f,4] = max(F[f,4], .055*math.sin(math.pi*t))   # a step, not a slide
            F[:,4] = np.maximum(F[:,4], 0)
            if s == 'L' and name in SPIN:                                                     # the turn pivots on the ball of the foot, not on the ankle
                i0, i1, _ = SPIN[name]; B0_ = (R3('Z', -20)@(BALL-ANK))[:2]; at = lambda q: q[:2]+(R3('Z', q[2])[:2,:2]@B0_); c0, c1 = at(F[i0]), at(F[i1])
                for f in range(i0, i1+1): e = (f-i0)/(i1-i0); F[f,:2] += c0*(1-e)+c1*e-at(F[f])
        out[s] = F
    return out

# ------------------------------------------------------------------ simulation helpers
def cycle(N, loop, settle=40):
    """Frame order of a simulation: loops run three times, attacks start at rest."""
    return list(range(N-1))*3+[0] if loop else [0]*settle+list(range(N))
def motion(P, loop):
    """Velocity and acceleration of a point, per frame."""
    if loop: Q = np.r_[P[-3:-1], P, P[1:3]]
    else: Q = np.r_[P[:1], P[:1], P, P[-1:], P[-1:]]
    v = (Q[2:]-Q[:-2])/2; a = Q[2:]-2*Q[1:-1]+Q[:-2]; return v[1:-1], a[1:-1]
def clip(v, m): n = np.linalg.norm(v); return v*(m/n) if n > m else v
def basis(n, D, dirs):
    """Local rotations that point the bones of a chain along world directions, parent motion D given."""
    out = []
    for b, d in zip(bones_of(n), dirs):
        r = rest(b)[:3,:3]; cur = D@r[:,1]; d = unit(d); ax = np.cross(cur, d); s = np.linalg.norm(ax); R = axang(ax/s, math.degrees(math.atan2(s, cur@d))) if s > 1e-7 else np.eye(3); out.append(r.T@D.T@R@D@r); D = R@D
    return out
def quat(R): q = Matrix(np.asarray(R).tolist()).to_quaternion(); return np.array((q.w, q.x, q.y, q.z))
def smooth(a, loop, k=(.25,.5,.25)):
    p = np.r_[a[-2:-1], a, a[1:2]] if loop else np.r_[a[:1], a, a[-1:]]; return k[0]*p[:-2]+k[1]*p[1:-1]+k[2]*p[2:]

# ------------------------------------------------------------------ main
def body_curves(name):
    """Constant keys become Bezier; loops get cyclic handles; loose parts are dragged a little behind."""
    act = bpy.data.actions[name]; loop = name in LOOP; end = actions.ACT[name][0]
    late = {'head':1,'neck':.5,'L_hand':1.5,'L_arm_lower':.7} if loop else {'L_hand':1,'L_arm_lower':.5}
    for c in actions.curves(act):
        b = c.data_path.split('"')[1]; d = late.get(b, 2 if b.startswith('L_') and b[-3:] in ('_01','_02') and 'skirt' not in b else 0)
        if loop and not any(m.type == 'CYCLES' for m in c.modifiers): c.modifiers.new('CYCLES')
        for k in c.keyframe_points:
            k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO' if loop else 'AUTO_CLAMPED'
            if d and (loop or 0 < k.co.x < end): k.co.x += d
        c.update()

def sample(name):
    """First pass: body, root and feet on every frame, with the room left to the skirt and the cloths."""
    import boards
    o = ob(); boards.use(name); end = actions.ACT[name][0]; R = roots(name); F = feet(name, R); S = []; sc = bpy.context.scene; pb = o.pose.bones
    for f in range(end+1):
        sc.frame_set(f); root(*R[f]); upd()
        for s in 'LR': foot(s, *F[s][f][:3], pitch=F[s][f][3], z=F[s][f][4], knee=F[s][f][5])
        for s in 'LR':
            put(f'CTRL_{s}_hand', delta(f'{s}_hand')); m = A(1,1,1) if s == 'L' else M; S_, E_, H_ = [(delta(b)@np.r_[p*m,1])[:3] for b, p in ((f'{s}_arm_upper', SH), (f'{s}_arm_upper', EL), (f'{s}_arm_lower', WR))]
            X = np.eye(4); X[:3,3] = E_+unit(E_-(S_+H_)/2)*.55-rest(f'CTRL_{s}_elbow')[:3,3]; put(f'CTRL_{s}_elbow', X)
        upd(); follow.skirt(step=3); upd(); t = follow.tree(['CL_Pants','AR_Knee','CL_Shins'])
        nb = follow.hang('banner', 1, t, (-.15,-.05,.06,.16), .030, step=2); follow.hang('tails', 1, t, (-.12,.0,.12), .055, over=nb, step=2); follow.hang('back', -1, t, (-.20,-.06,.09), .030, step=2)
        S.append(dict(D={b: delta(b) for b in ('head','jaw','pelvis','spine_03','R_hand')}, par={n: o.data.bones[bones_of(n)[0]].parent.name for n in (*CH, *CLOTH)}, skirt=dict(follow.SK), ang={k: list(v) for k, v in follow.ANG.items()}, head={n: follow.head_of(n) for n in (*CH, *CLOTH)},
                      f=follow.heading(), hh=follow.heading('head'), lean=(delta('spine_03')[:3,:3]@A(0,0,1)), tree=follow.tree(['SK_Torso','AR_Pauldron','AR_Chest']),
                      free={b.name: (tuple(b.location), tuple(b.rotation_quaternion) if b.rotation_mode == 'QUATERNION' else tuple(b.rotation_euler)) for b in pb if b.name == 'root' or b.name.startswith('CTRL_') or b.name.endswith('_toe')}))
        for n in (*CH, *CLOTH): S[-1]['D'].setdefault(S[-1]['par'][n], delta(S[-1]['par'][n]))
    return S

ROOM = {}
def room():
    """Clearance of hair and ribbons from the shoulders in the modelled pose."""
    pose.reset(); t = follow.tree(['SK_Torso','AR_Pauldron','AR_Chest'])
    for n, mg in (('hair_tail', .055), ('ribbon_a', .02), ('ribbon_b', .02)):
        ROOM[n] = []
        for b in bones_of(n): q = Vector(np.array(ob().data.bones[b].tail_local)); h = t.find_nearest(q); e = float((q-h[0])@h[1]); ROOM[n].append(min(mg, h[3]) if e > 0 or h[3] > .09 else e)   # open meshes: the sign is only trusted near the surface

def simulate(name, S):
    """Second pass: springs with inertia, air and collisions. Returns rotations (and slides) for each chain bone and frame."""
    loop = name in LOOP; N = len(S); order = cycle(N, loop); air = A(0, LOOP.get(name, 0.), 0); base = {'AN_Orc_Run': A(0,.50,0), 'AN_Orc_Walk': A(0,.05,0)}.get(name, A(0,0,0)); Q = {}
    # cloths of the belt: angle from the vertical and sideways swing, in the frame of the pelvis
    TH = {}
    for n, (side, w0, w1) in CLOTH.items():
        P = np.array([s['head'][n] for s in S]); v, a = motion(P, loop); yaw = np.unwrap([math.atan2(s['f'][0], -s['f'][1]) for s in S]); yr = np.gradient(yaw); k = len(lengths(n)); W0 = np.linspace(w0, w1, k)
        th = np.array([math.radians(S[0]['ang'][n][i][1]) for i in range(k)]); vt = np.zeros(k); la = np.zeros(k); vl = np.zeros(k); out = np.zeros((N, k, 2)); r0 = th.copy()
        for f in order:
            s = S[f]; fw = s['f']*side; lt = np.cross(s['f'], A(0,0,1)); fo = clip((air-v[f])*.073-a[f]*.8, 1.6*G); g = max(.35*G, G+a[f][2]*.6); need = np.array([math.radians(s['ang'][n][i][0]) for i in range(k)])
            tgt = r0+math.atan2(fo@fw, g); tl = .5*math.atan2(fo@lt, g)-np.linspace(.4, 1.6, k)*yr[f]*(.35 if loop else .7)
            for _ in range(2):
                vt += (W0**2*(tgt-th)-2*.45*W0*vt)/2; th = th+vt/2; vl += (W0**2*(tl-la)-2*.45*W0*vl)/2; la = np.clip(la+vl/2, -.6, .6)
            hit = th < need; vt[hit] = np.maximum(vt[hit], 0); th = np.where(hit, need, th); th = np.minimum(th, 2.1)
            if n == 'tails': bt = TH['banner'][f][:,0]; c = np.interp(np.linspace(.15,.85,k), np.linspace(.1,.9,len(bt)), bt); th = np.maximum(th, c)
            out[f] = np.stack([th, la], 1)
        if loop: out[-1] = out[0]
        out[:,:,0] = np.maximum(smooth(out[:,:,0], loop), np.array([[math.radians(x[0])-.02 for x in s['ang'][n]] for s in S])); TH[n] = out
    # hair, ribbons, beard, tassel: directions on springs
    for n, (_, w0, w1, z) in CH.items():
        par = S[0]['par'][n]; P = np.array([s['head'][n] for s in S]); v, a = motion(P, loop); bs = bones_of(n); L = lengths(n); k = len(bs); W0 = np.linspace(w0, w1, k); RB = [rest(b)[:3,1] for b in bs]; x = None; out = np.zeros((N, k, 3))
        for f in order:
            s = S[f]; D = s['D'][par][:3,:3]; hd = s['hh']; T = []
            for i, r in enumerate(RB):
                u = (i+1)/k; b = D@r
                if n == 'tassel': T.append(unit(A(0,0,-1)+clip(-a[f]/G*.30, 2.)+clip((air-v[f])*7, 1.5))); continue
                gr = {'beard': .5}.get(n, .35); d = unit(b*(1-gr*u)+unit(hd*-r[1]+A(0,0,r[2])+np.cross(hd, A(0,0,1))*-r[0])*gr*u); wd = clip(base-v[f]*(3.2 if n != 'beard' else 1.5), .95); m = np.linalg.norm(wd); q = min(.92, m*(.1+.8*u if n == 'hair_tail' else .25+.75*u)) if n != 'beard' else m*.3; T.append(unit(d*(1-q)+unit(wd)*q) if m > 1e-6 else d)
            T = np.array(T)
            if n in FLUTTER and loop:                                                         # waves running down the cloth, a whole number per loop
                sd = np.cross(hd, A(0,0,1)); am = FLUTTER[n]*(1. if 'Run' in name else .45)
                for i in range(k): ph = 2*math.pi*2*f/(N-1)-1.1*i+(1.3 if n == 'ribbon_b' else 0); T[i] = unit(T[i]+(sd*math.sin(ph)+A(0,0,1)*.6*math.sin(ph+.9))*am*(i+1)/k)
            if x is None: x = T.copy(); vx = np.zeros_like(x)
            for _ in range(2): vx += ((W0**2)[:,None]*(T-x)-2*z*W0[:,None]*vx)/2; x = x+vx/2; x /= np.linalg.norm(x, axis=1)[:,None]
            if n in ROOM:
                p = s['head'][n]
                for i in range(k):
                    q = p+x[i]*L[i]; h = s['tree'].find_nearest(Vector(q))
                    if h[0] is not None:
                        e = (q-np.array(h[0]))@np.array(h[1]); mg = ROOM[n][i]
                        if e < mg and h[3] < .09: q = q+np.array(h[1])*(mg-e); x[i] = unit(q-p); vx[i] *= .5
                    p = p+x[i]*L[i]
            out[f] = x
        if loop: out[-1] = out[0]
        TH[n] = out
    # back to the exact guard at the end of an attack
    if not loop:
        for n, o_ in TH.items():
            for j in range(5): w = (j+1)/5; w = w*w*(3-2*w); f = N-5+j; g = o_[0]; o_[f] = o_[f]*(1-w)+(g if n in CLOTH else np.array([R3('Z', S[f]['rot'])@x for x in g]))*w
    for n, o_ in TH.items():
        for f, s in enumerate(S):
            if n in CLOTH: side = CLOTH[n][0]; lt = np.cross(s['f'], A(0,0,1)); dirs = [s['f']*side*math.sin(t)*math.cos(l)-A(0,0,1)*math.cos(t)*math.cos(l)+lt*math.sin(l) for t, l in o_[f]]
            else: dirs = o_[f]
            for b, R in zip(bones_of(n), basis(n, s['D'][s['par'][n]][:3,:3], dirs)): Q.setdefault(b, []).append((None, quat(R)))
    # skirt: pushed up at once, falls back at a limited speed
    for b in S[0]['skirt']:
        a = np.array([s['skirt'][b][0] for s in S], float); sl = np.array([s['skirt'][b][2] for s in S]); y = a[0]; o_ = np.zeros(N)
        for f in order: y = max(a[f], y-13); o_[f] = y
        if loop: o_[-1] = o_[0]
        else: o_[-4:] = np.maximum(a[-4:], o_[-4:]*np.array([.75,.5,.25,0])+a[0]*np.array([.25,.5,.75,1]))
        o_ = np.maximum(smooth(o_, loop), np.where(a > 15, a+3, a-1.5)); sl = smooth(sl, loop)
        if not loop: o_[-1], sl[-1] = o_[0], sl[0]
        for f, s in enumerate(S): th = math.radians(o_[f]-s['skirt'][b][1]); X = Matrix.Rotation(th, 3, 'X'); Q.setdefault(b, []).append((np.array(X@Vector((0,0,sl[f]))), quat(X)))
    c = smooth(np.array([max(0, math.degrees(math.asin(np.clip(s['lean']@s['f'], -1, 1)))) for s in S]), loop); r = rest('beads_01')[:3,:3]; c[-1] = c[0]
    Q['beads_01'] = [(None, quat(r.T@eul(rx=-x*.55)@r)) for x in c]
    return Q

def dense(name, S, Q):
    """Third pass: one key per frame for the computed bones."""
    act = bpy.data.actions[name]; N = len(S); C = actions.curves(act); loop = name in LOOP; pb = ob().pose.bones; T = {}
    for b in S[0]['free']:
        if b == 'root' and loop: continue
        T[b] = [(np.array(s['free'][b][0]) if b.startswith('CTRL_') or b == 'root' else None, np.array(s['free'][b][1])) for s in S]
    T.update(Q); names = set(T)
    for c in [c for c in C if c.data_path.split('"')[1] in names]: C.remove(c)
    for b, rows in T.items():
        q = np.array([r[1] for r in rows]); path = 'rotation_quaternion' if q.shape[1] == 4 else 'rotation_euler'
        if q.shape[1] == 4:
            for i in range(1, N):
                if q[i]@q[i-1] < 0: q[i] = -q[i]
        ch = [(path, q)]+([('location', np.array([r[0] for r in rows]))] if rows[0][0] is not None else [])
        for p, V in ch:
            for i in range(V.shape[1]):
                c = C.new(f'pose.bones["{b}"].{p}', index=i, group_name=b); c.keyframe_points.add(N); co = np.empty(2*N); co[::2] = np.arange(N); co[1::2] = V[:,i]; c.keyframe_points.foreach_set('co', co)
                for k in c.keyframe_points: k.interpolation = 'LINEAR'
                c.update()
def make(name):
    keys = actions.write(name); body_curves(name); S = sample(name); y0 = math.degrees(math.atan2(S[0]['hh'][0], -S[0]['hh'][1]))
    for s in S: s['rot'] = math.degrees(math.atan2(s['hh'][0], -s['hh'][1]))-y0
    dense(name, S, simulate(name, S)); return keys

def nla():
    """One track per action. Only the walk is heard when the file opens; loops repeat four times."""
    o = ob(); ad = o.animation_data; ad.action = None
    for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
    for i, (n, (end, _)) in enumerate(actions.ACT.items()):
        a = bpy.data.actions[n]; t = ad.nla_tracks.new(); t.name = n; s = t.strips.new(n, 0, a); s.action_slot = a.slots[0]; s.action_frame_start, s.action_frame_end = 0, end; s.scale = 1.; s.repeat = 4. if n in LOOP else 1.; s.extrapolation = 'NOTHING'; t.mute = i > 0
    pose.reset(); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 0, 127; sc.render.fps = 30; sc.frame_set(0)
