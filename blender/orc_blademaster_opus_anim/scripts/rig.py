"""Step 2: ARM_Orc skeleton, IK/FK controls, weights. Character faces -Y, its left is +X. Rest pose = modelled pose."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
import body, hair
from lib import catmull, unit

A = lambda *v: np.array(v, float)
M = A(-1, 1, 1)
ARM = 'ARM_Orc'
SH, EL, WR = body.SH, body.EL, body.WR
HIP, KNEE, ANK = A(.160,0,1.030), A(.345,-.035,.600), A(.430,.025,.130)
YAW = math.radians(20); FW = A(math.sin(YAW), -math.cos(YAW), 0)                    # left foot direction
BALL, TIP = A(.428,.012,.045)+FW*.165, A(.428,.012,.040)+FW*.330

def ss(a, b, x): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def verts(o): P = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', P); return P.reshape(-1, 3).astype(float)
def islands(me):
    n = len(me.vertices); p = np.arange(n); e = np.empty(len(me.edges)*2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
    while True:
        q = p.copy(); m = np.minimum(p[e[:,0]], p[e[:,1]]); np.minimum.at(q, e[:,0], m); np.minimum.at(q, e[:,1], m); q = q[q]
        if (q == p).all(): break
        p = q
    u, i = np.unique(p, return_inverse=True); return i, len(u)

# ------------------------------------------------------------------ guides
def fingers():
    W, d, f, side, _ = body.L_FRAME; f = unit(f); d = unit(d-(d@f)*f); o = unit(np.cross(d, f))*side
    p = lambda a, b, c: W+(o*a+f*b+d*c)*1.30
    r = {}
    for i, (n, b, L) in enumerate(zip(('index','middle','ring','little'), (.044,.0155,-.013,-.040), (1.0,1.08,1.02,.86))):
        sp = b*(1.15+.25*(i == 0)); a = -.012*i
        r[n] = (p(-.002,b,.125), p(-.012,sp,.125+.046*L), p(-.086+a,sp,.125+.076*L))
    r['thumb'] = (p(-.016,.044,.030), p(-.050,.076,.062), p(-.118,.066,.128))
    return r, p(0,0,.120), o, f, d

def at_z(name, zs):
    P = verts(bpy.data.objects[name]); r = []
    for z in zs:
        k = np.argsort(np.abs(P[:,2]-z))[:60]; r.append(A(P[k,0].mean(), P[k,1].mean(), z))
    return r

def chains():
    g = catmull(hair.GUIDE, 41); C = {}
    C['hair_tail'] = ('head', [g[i] for i in (2,8,14,20,26,32,37,40)])
    C['ribbon_a'] = ('head', list(catmull([(-.02,.040,2.205),(-.085,.150,2.195),(-.190,.290,2.165),(-.310,.450,2.115),(-.430,.610,2.070),(-.560,.800,1.945)], 6)))
    C['ribbon_b'] = ('head', list(catmull([(-.02,.045,2.195),(-.050,.160,2.090),(-.095,.290,1.950),(-.140,.400,1.800),(-.180,.480,1.650),(-.205,.560,1.480)], 6)))
    C['banner'] = ('pelvis', at_z('CL_Banner_Lining', (1.200,1.030,.860,.690,.520))+[A(.030,-.310,.350)])
    C['tails'] = ('pelvis', [A(.020,-.335,1.270)]+at_z('CL_Tails', (1.120,.970,.820)))
    C['back'] = ('pelvis', at_z('CL_Back', (1.180,.970,.760))+at_z('CL_Back_Under', (.550,.360)))
    C['beads'] = ('spine_03', [A(0,-.080,1.930), A(0,-.250,1.640)])
    C['beard'] = ('jaw', [A(0,-.195,1.930), A(0,-.215,1.845), A(0,-.222,1.720)])
    C['tassel'] = ('R_hand', [A(-.690,.085,.930), A(-.700,.095,.780), A(-.725,.110,.600)])
    return C

def plates():
    """Skirt plates: islands of AR_Skirt grouped as belt, front/back, upper/lower tier."""
    o = bpy.data.objects['AR_Skirt']; P = verts(o); I, n = islands(o.data); lab = np.empty(len(P), object); big = []
    for k in range(n):
        q = P[I == k]; c = q.mean(0); s = 'L' if c[0] > 0 else 'R'; h = q[:,2]
        if len(q) < 200: continue
        if h.min() > 1.14: b = 'pelvis'
        else: b = f"{s}_skirt_{'front' if c[1] < 0 else 'back'}_{'01' if h.max() > 1.15 else '02'}"
        lab[I == k] = b; big.append(k)
    done = np.isin(I, big); kd = KDTree(int(done.sum())); src = np.where(done)[0]
    for j, i in enumerate(src): kd.insert(P[i], j)
    kd.balance()
    for k in set(range(n))-set(big):
        c = P[I == k].mean(0); lab[I == k] = lab[src[kd.find(c)[1]]]
    fr = {}
    for b in sorted(set(lab)-{'pelvis'}):
        q = P[lab == b]; z = q[:,2]; H = np.ptp(z); top = q[z > z.max()-.16*H].mean(0); bot = q[z < z.min()+.16*H].mean(0)
        e = q[z > z.max()-.25*H]; e = e-e.mean(0); t = np.linalg.svd(e*[1,1,.2], full_matrices=False)[2][0]; n_ = np.cross(t, bot-top); n_ = unit(n_)*np.sign(n_@(q.mean(0)*[1,1,0])); fr[b] = (top, bot, n_)
    return lab, fr

# ------------------------------------------------------------------ armature
def build_armature():
    old = bpy.data.objects.get(ARM)
    if old: d = old.data; bpy.data.objects.remove(old); bpy.data.armatures.remove(d)
    ad = bpy.data.armatures.new(ARM); ob = bpy.data.objects.new(ARM, ad); col = bpy.data.collections.get('Orc_Rig') or bpy.data.collections.new('Orc_Rig')
    if col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)
    col.objects.link(ob); bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT'); E = ad.edit_bones
    grp = {}
    def bone(n, h, t, parent=None, z=(0,-1,0), deform=True, g='Deform', connect=False):
        b = E.new(n); b.head, b.tail = Vector(h), Vector(t); b.align_roll(Vector(z)); b.use_deform = deform
        if parent: b.parent = E[parent]; b.use_connect = connect
        grp[n] = g; return b
    fw, bk = (0,-1,0), (0,1,0)
    bone('root', (0,0,0), (0,-.30,0), None, (0,0,1), False, 'Controls')
    bone('pelvis', (0,0,1.060), (0,0,1.220), 'root', fw, g='Body')
    for n, h, t, p in (('spine_01',(0,.010,1.220),(0,.015,1.410),'pelvis'),('spine_02',(0,.015,1.410),(0,.030,1.600),'spine_01'),('spine_03',(0,.030,1.600),(0,.030,1.840),'spine_02'),
                       ('neck',(0,.020,1.845),(0,-.030,1.985),'spine_03'),('head',(0,-.030,1.985),(0,-.050,2.240),'neck')): bone(n, h, t, p, fw, g='Body')
    bone('jaw', (0,-.050,2.015), (0,-.215,1.945), 'head', (0,0,1), g='Body')
    fg, palm, o_, f_, d_ = fingers()
    for s, m in (('L', A(1,1,1)), ('R', M)):
        v = lambda p: tuple(np.asarray(p)*m)
        bone(f'{s}_clavicle', v((.045,-.010,1.825)), v((.300,.045,1.790)), 'spine_03', fw, g='Body')
        bone(f'{s}_arm_twist', v(SH), v(SH+(EL-SH)*.5), f'{s}_clavicle', fw, g='Mechanism')
        bone(f'{s}_arm_upper', v(SH), v(EL), f'{s}_clavicle', fw, g='Body')
        bone(f'{s}_arm_lower', v(EL), v(WR), f'{s}_arm_upper', fw, g='Body')
        H = WR+(palm-WR) if s == 'L' else WR+unit(A(.30,0,-1))*.15
        bone(f'{s}_hand', v(WR), v(H), f'{s}_arm_lower', fw, g='Body')
        bone(f'CTRL_{s}_hand', v(WR), v(H), 'spine_03', fw, False, 'Controls'); bone(f'CTRL_{s}_elbow', v(EL+A(.12,.55,0)), v(EL+A(.12,.67,0)), 'spine_03', (0,0,1), False, 'Controls')
        bone(f'{s}_leg_twist', v(HIP), v(HIP+(KNEE-HIP)*.5), 'pelvis', bk, g='Mechanism')
        bone(f'{s}_leg_upper', v(HIP), v(KNEE), 'pelvis', bk, g='Mechanism'); bone(f'{s}_leg_lower', v(KNEE), v(ANK), f'{s}_leg_upper', bk, g='Mechanism')
        bone(f'{s}_foot', v(ANK), v(BALL), f'{s}_leg_lower', (0,0,1), g='Mechanism'); bone(f'{s}_toe', v(BALL), v(TIP), f'{s}_foot', (0,0,1), g='Body')
        bone(f'CTRL_{s}_foot', v(ANK), v(BALL), None, (0,0,1), False, 'Controls'); K = KNEE+FW*.70; bone(f'CTRL_{s}_knee', v(K), v(K+FW*.12), None, (0,0,1), False, 'Controls')
    for n, (a, b, c) in fg.items(): bone(f'L_{n}_01', a, b, 'L_hand', o_, g='Fingers'); bone(f'L_{n}_02', b, c, f'L_{n}_01', o_, g='Fingers')
    bone('R_pauldron', (-.232,.045,1.805), (-.610,.045,1.610), 'R_clavicle', fw, g='Armor')
    lab, fr = plates()
    for n, (a, b, c) in sorted(fr.items()): bone(n, a, b, 'pelvis' if n.endswith('01') else n[:-1]+'1', c, g='Armor')
    CH = chains()
    for n, (p, J) in CH.items():
        for i in range(len(J)-1):
            up = (0,-1,0) if n in ('banner','tails','back','beads','beard','tassel') else (0,0,1)
            bone(f'{n}_{i+1:02d}' , J[i], J[i+1], f'{n}_{i:02d}' if i else p, up, g='Secondary')
    bpy.ops.object.mode_set(mode='OBJECT')
    pal = {'Controls':'THEME09','Body':'THEME04','Fingers':'THEME04','Armor':'THEME03','Secondary':'THEME01','Mechanism':'THEME13'}
    for g in ('Controls','Body','Fingers','Armor','Secondary','Mechanism'):
        c = ad.collections.new(g)
        for n in [n for n, x in grp.items() if x == g]: c.assign(ad.bones[n]); ad.bones[n].color.palette = pal[g]
        c.is_visible = g != 'Mechanism'
    ad.display_type = 'STICK'; ob.show_in_front = True
    return ob, lab, CH

def calibrate(ob):
    """Pole angles measured so that the solved limbs fall back exactly on the rest pose."""
    pb = ob.pose.bones; r = {}
    for s in 'LR':
        pb['root'][f'{s}_arm_IK'] = 1.0
        for up, low, name in ((f'{s}_leg_upper', f'{s}_leg_lower', 'IK jambe'), (f'{s}_arm_upper', f'{s}_arm_lower', 'IK bras')):
            c = pb[low].constraints[name]; R = ob.data.bones[up].matrix_local.to_3x3()
            def err(a):
                c.pole_angle = a; ob.update_tag(); bpy.context.view_layer.update(); return sum((pb[up].matrix.to_3x3().col[k]-R.col[k]).length for k in range(3))
            best = min(np.radians(np.arange(-180, 180, 15)), key=err); step = math.radians(7.5)
            while step > 1e-6: best = min((best-step, best, best+step), key=err); step *= .5
            r[low] = (round(math.degrees(best), 2), round(err(best), 6))
        pb['root'][f'{s}_arm_IK'] = 0.0
    ob.update_tag(); bpy.context.view_layer.update(); return r

def constraints(ob):
    pb = ob.pose.bones
    for b in pb: b.rotation_mode = 'QUATERNION'
    r = pb['root']; r.rotation_mode = 'XYZ'
    for s in 'LR':
        pb[f'CTRL_{s}_foot'].rotation_mode = 'QUATERNION'
        r[f'{s}_arm_IK'] = 0.0; r.id_properties_ui(f'{s}_arm_IK').update(min=0, max=1, description='0 = FK, 1 = IK')
        def add(b, t, tgt=None, sub=None, name=None, **k):
            c = pb[b].constraints.new(t); c.name = name or t.title()
            if sub: c.target = ob; c.subtarget = sub
            for a, v in k.items(): setattr(c, a, v)
            return c
        def ikdrive(c):
            d = c.driver_add('influence').driver; d.type = 'AVERAGE'; v = d.variables.new(); v.targets[0].id = ob; v.targets[0].data_path = f'pose.bones["root"]["{s}_arm_IK"]'
        add(f'{s}_leg_lower', 'IK', sub=f'CTRL_{s}_foot', name='IK jambe', chain_count=2, pole_target=ob, pole_subtarget=f'CTRL_{s}_knee', use_stretch=False)
        add(f'{s}_foot', 'COPY_ROTATION', sub=f'CTRL_{s}_foot', name='Pied')
        ikdrive(add(f'{s}_arm_lower', 'IK', sub=f'CTRL_{s}_hand', name='IK bras', chain_count=2, pole_target=ob, pole_subtarget=f'CTRL_{s}_elbow', use_stretch=False))
        ikdrive(add(f'{s}_hand', 'COPY_ROTATION', sub=f'CTRL_{s}_hand', name='Main'))
        add(f'{s}_arm_twist', 'DAMPED_TRACK', sub=f'{s}_arm_upper', name='Torsion bras', head_tail=1.0, track_axis='TRACK_Y')
        add(f'{s}_leg_twist', 'DAMPED_TRACK', sub=f'{s}_leg_upper', name='Torsion cuisse', head_tail=1.0, track_axis='TRACK_Y')
        # skirt plates pushed by the thigh, outwards only
        for part, sg in (('front', -1), ('back', 1)):
            for tier, k, ka in (('01', .32, .36), ('02', .38, .44)):
                lim = math.radians(100); ab = -1 if s == 'L' else 1
                for name, axis, sign, gain in (('Cuisse avant-arriere', 'X', sg, k), ('Cuisse ecartee', 'Z', ab, ka)):
                    c = add(f'{s}_skirt_{part}_{tier}', 'TRANSFORM', sub=f'{s}_leg_twist', name=name, target_space='LOCAL', owner_space='LOCAL', map_from='ROTATION', map_to='ROTATION', from_rotation_mode='SWING_TWIST_Y', mix_mode_rot='ADD')
                    c.map_to_x_from = c.map_to_y_from = c.map_to_z_from = axis; lo, hi = (-lim, 0) if sign < 0 else (0, lim)
                    setattr(c, f'from_min_{axis.lower()}_rot', lo); setattr(c, f'from_max_{axis.lower()}_rot', hi); c.to_min_x_rot, c.to_max_x_rot = (lim*gain, 0) if sign < 0 else (0, lim*gain)
    c = pb['R_pauldron'].constraints.new('COPY_ROTATION'); c.name = 'Suit le bras'; c.target = ob; c.subtarget = 'R_arm_twist'; c.target_space = 'LOCAL_OWNER_ORIENT'; c.owner_space = 'LOCAL'; c.mix_mode = 'BEFORE'; c.influence = .45

# ------------------------------------------------------------------ weights
class W:
    """Dense weight table, one column per bone."""
    def __init__(s, n): s.n = n; s.d = {}
    def add(s, b, w): s.d[b] = s.d.get(b, np.zeros(s.n))+w; return s
    def write(s, o, ob):
        names = list(s.d); X = np.stack([s.d[b] for b in names], 1); X = np.maximum(X, 0)
        if X.shape[1] > 4: kth = np.partition(X, -4, axis=1)[:,-4][:,None]; X = np.where(X >= kth, X, 0)
        X[X < .004] = 0; X /= X.sum(1)[:,None]; o.vertex_groups.clear()
        for j, b in enumerate(names):
            i = np.where(X[:,j] > 0)[0]
            if not len(i): continue
            g = o.vertex_groups.new(name=b); w = np.round(X[i,j], 4)
            for v in np.unique(w): g.add(i[w == v].tolist(), float(v), 'REPLACE')
        for m in [m for m in o.modifiers if m.type == 'ARMATURE']: o.modifiers.remove(m)
        o.parent = ob; m = o.modifiers.new('Armature', 'ARMATURE'); m.object = ob

def column(z):
    """Shared trunk weights: every layer at the same height bends alike."""
    a, b, c = ss(1.150,1.290,z), ss(1.330,1.490,z), ss(1.520,1.680,z); return {'pelvis': 1-a, 'spine_01': a*(1-b), 'spine_02': b*(1-c), 'spine_03': c}

def heat(o, ob, bones):
    """Blender automatic weights restricted to some bones, as a starting point."""
    keep = {b.name: b.use_deform for b in ob.data.bones}
    for b in ob.data.bones: b.use_deform = b.name in bones
    t = o.copy(); t.data = o.data.copy(); t.vertex_groups.clear(); t.modifiers.clear(); bpy.context.scene.collection.objects.link(t)
    for x in bpy.context.selected_objects: x.select_set(False)
    t.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    X = np.zeros((len(t.data.vertices), len(bones))); ix = {g.index: bones.index(g.name) for g in t.vertex_groups if g.name in bones}
    for v in t.data.vertices:
        for g in v.groups:
            if g.group in ix: X[v.index, ix[g.group]] = g.weight
    d = t.data; bpy.data.objects.remove(t); bpy.data.meshes.remove(d)
    for b in ob.data.bones: b.use_deform = keep[b.name]
    P = verts(o); bad = X.sum(1) < 1e-4
    if bad.any(): X[bad] = near(P[~bad], X[~bad], P[bad], 4)
    return X/X.sum(1)[:,None], int(bad.sum())

def near(P, X, Q, k=8):
    kd = KDTree(len(P)); [kd.insert(p, i) for i, p in enumerate(P)]; kd.balance(); R = np.zeros((len(Q), X.shape[1]))
    for j, q in enumerate(Q):
        r = kd.find_n(q, k); w = np.array([1/(d+1e-4) for _, _, d in r]); R[j] = (X[[i for _, i, _ in r]]*w[:,None]).sum(0)/w.sum()
    return R

def smooth(me, X, n, mask=None):
    e = np.empty(len(me.edges)*2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); dg = np.bincount(e.ravel(), minlength=len(X)).astype(float)[:,None]
    for _ in range(n):
        Y = np.zeros_like(X); np.add.at(Y, e[:,0], X[e[:,1]]); np.add.at(Y, e[:,1], X[e[:,0]]); Y = .5*X+.5*Y/np.maximum(dg, 1); X = Y if mask is None else X+(Y-X)*mask[:,None]
    return X

def along(P, J, byz=False):
    """Position along a chain, in bones."""
    J = np.array(J); n = len(J)-1
    if byz: return np.interp(-P[:,2], -J[:,2], np.arange(n+1))
    best = np.full(len(P), 1e9); s = np.zeros(len(P))
    for i in range(n):
        d = J[i+1]-J[i]; t = np.clip(((P-J[i])@d)/(d@d), 0, 1); r = np.linalg.norm(P-J[i]-t[:,None]*d, axis=1); k = r < best; best[k] = r[k]; s[k] = i+t[k]
    return s
def chain_w(w, name, n, s, f=1., half=.45):
    up = [np.ones(len(s))]+[ss(i-half, i+half, s) for i in range(1, n)]+[np.zeros(len(s))]
    for i in range(n): w.add(f'{name}_{i+1:02d}', f*(up[i]-up[i+1]))

def weights(ob, lab, CH):
    O = bpy.data.objects; log = {}
    rigid = lambda n, b: W(len(O[n].data.vertices)).add(b, np.ones(len(O[n].data.vertices))).write(O[n], ob)
    def side(n, b):
        P = verts(O[n]); I, k = islands(O[n].data); cx = np.bincount(I, P[:,0])/np.bincount(I); l = (cx[I] > 0).astype(float); W(len(P)).add('L_'+b, l).add('R_'+b, 1-l).write(O[n], ob)
    for n in ('SK_Ears','SK_Eyes','HR_Cap','HR_Strands','AC_Earrings','AC_Hairband'): rigid(n, 'head')
    for n, b in (('AR_Bracers','arm_lower'),('CL_Wrap_Arms','arm_lower'),('AR_Knee','leg_lower'),('CL_Shins','leg_lower'),('CL_Wrap_Legs','leg_lower')): side(n, b)
    rigid('WP_Sabre', 'R_hand'); rigid('AR_Pauldron', 'R_pauldron')
    # trunk, shoulders and arms
    o = O['SK_Torso']; P = verts(o); bn = ['spine_01','spine_02','spine_03']+[f'{s}_{b}' for s in 'LR' for b in ('clavicle','arm_upper','arm_lower')]
    side_ = lambda P: 1-ss(.21,.31,np.abs(P[:,0]))                                                  # the deltoids rise as high as the neck: height alone would tie them to it
    X, bad = heat(o, ob, bn); log['heat torso unresolved'] = bad; X[:,3:] *= (1-ss(1.835,1.885,P[:,2])*side_(P))[:,None]; X = smooth(o.data, X/np.maximum(X.sum(1), 1e-6)[:,None], 14)
    X[:,3:] *= (1-ss(1.850,1.890,P[:,2])*side_(P))[:,None]; arm = X[:,3:].copy(); TP, TA = P, arm
    def trunk(P, arm, w):
        nk = ss(1.800,1.888,P[:,2])*side_(P); a = arm.sum(1); f = (1-nk)*(1-a); w.add('neck', nk)
        for b, c in column(P[:,2]).items(): w.add(b, c*f)
        for j, s in enumerate('LR'):
            sh, el = SH*(A(1,1,1) if s == 'L' else M), EL*(A(1,1,1) if s == 'L' else M); ax = el-sh; t = (P-sh)@ax/(ax@ax); u = arm[:,3*j+1]*(1-nk); k = ss(.10,.80,t)
            w.add(f'{s}_clavicle', arm[:,3*j]*(1-nk)).add(f'{s}_arm_twist', u*(1-k)).add(f'{s}_arm_upper', u*k).add(f'{s}_arm_lower', arm[:,3*j+2]*(1-nk))
        return w
    trunk(P, arm, W(len(P))).write(o, ob)
    # leather, belt, sash: same bending field as the skin underneath, hardware kept rigid
    for n in ('AR_Chest','AR_Belt','CL_Sash','CL_Knot'):
        P = verts(O[n]); a = near(TP, TA, P, 10); a *= (1-ss(-1.36, -1.34, -P[:,2]))[:,None] if n != 'AR_Chest' else 1
        w = trunk(P, a, W(len(P))); I, k = islands(O[n].data)
        for j in range(k):
            m = I == j
            if m.sum() < 100:
                for b in w.d: w.d[b][m] = w.d[b][m].mean()
        w.write(O[n], ob)
    P = verts(O['AC_Beads']); I, k = islands(O['AC_Beads'].data); c = np.stack([np.bincount(I, P[:,j])/np.bincount(I) for j in range(3)], 1); f = (ss(.02, .20, -c[:,1])*ss(1.93, 1.80, c[:,2]) if False else ss(.05,.24,-c[:,1])*(1-ss(1.80,1.93,c[:,2])))[I]
    W(len(P)).add('beads_01', f).add('spine_03', 1-f).write(O['AC_Beads'], ob)
    # trousers
    o = O['CL_Pants']; P = verts(o); bn = ['pelvis']+[f'{s}_{b}' for s in 'LR' for b in ('leg_upper','leg_lower')]; X, bad = heat(o, ob, bn); log['heat pants unresolved'] = bad
    X = smooth(o.data, X, 10); w = W(len(P)); top = ss(1.08,1.20,P[:,2]); X[:,1:] *= (1-top)[:,None]; X[:,0] = 1-X[:,1:].sum(1)
    for b, c in column(P[:,2]).items(): w.add(b, c*X[:,0])
    for j, s in enumerate('LR'):
        h, kn = HIP*(A(1,1,1) if s == 'L' else M), KNEE*(A(1,1,1) if s == 'L' else M); ax = kn-h; t = (P-h)@ax/(ax@ax); k = ss(.15,.85,t); u = X[:,1+2*j]
        w.add(f'{s}_leg_twist', u*(1-k)).add(f'{s}_leg_upper', u*k).add(f'{s}_leg_lower', X[:,2+2*j])
    w.write(o, ob)
    # boots, claws, ankle straps
    def foot(P, toe):
        l = P[:,0] > 0; w = W(len(P))
        for s, m in (('L', l), ('R', ~l)):
            Q = P*(A(1,1,1) if s == 'L' else M); up = ss(.130,.200,Q[:,2]); t = ss(-.035,.035,(Q-BALL)@FW) if toe else np.zeros(len(P)); w.add(f'{s}_leg_lower', m*up).add(f'{s}_toe', m*(1-up)*t).add(f'{s}_foot', m*(1-up)*(1-t))
        return w
    foot(verts(O['AR_Boots']), True).write(O['AR_Boots'], ob)
    P = verts(O['AR_Toes']); l = (P[:,0] > 0)*1.; I, k = islands(O['AR_Toes'].data); fr = ((np.bincount(I, P[:,1])/np.bincount(I))[I] < -.05)*1.
    W(len(P)).add('L_toe', l*fr).add('R_toe', (1-l)*fr).add('L_foot', l*(1-fr)).add('R_foot', (1-l)*(1-fr)).write(O['AR_Toes'], ob)
    P = verts(O['AR_Ankles']); I, k = islands(O['AR_Ankles'].data); zc = (np.bincount(I, P[:,2])/np.bincount(I))[I]; l = (P[:,0] > 0)*1.; c = (zc > .180)*1.; w = foot(P, False)
    for s, m in (('L', l), ('R', 1-l)): w.d[f'{s}_leg_lower'] = w.d[f'{s}_leg_lower']*(1-c)+m*c; w.d[f'{s}_foot'] *= 1-c
    w.write(O['AR_Ankles'], ob)
    # skirt
    w = W(len(lab)); [w.add(b, (lab == b)*1.) for b in sorted(set(lab))]; w.write(O['AR_Skirt'], ob)
    # neck, head, jaw. The rim at ZCUT follows the neck alone on both meshes
    P = verts(O['SK_Head']); front = ss(.09,.16,-P[:,1]); hd = ss(0, 1, (P[:,2]-1.909)/(.095-.075*front)); mx = np.array(body.MOUTH); zm = np.interp(P[:,0], mx[:,0], mx[:,2])
    j = hd*(1-ss(-.004,.006,P[:,2]-zm))*ss(.045,.125,-P[:,1]); j = smooth(O['SK_Head'].data, j[:,None], 2)[:,0]; j[P[:,2] < 1.909] = 0
    W(len(P)).add('neck', 1-hd).add('jaw', j).add('head', np.maximum(hd-j, 0)).write(O['SK_Head'], ob)
    P = verts(O['SK_Teeth']); I, k = islands(O['SK_Teeth'].data); cnt = np.bincount(I)[I]; up = (cnt < 65)*1.; W(len(P)).add('head', up).add('jaw', 1-up).write(O['SK_Teeth'], ob)
    P = verts(O['HF_Hair']); I, k = islands(O['HF_Hair'].data); br = ((np.bincount(I, P[:,2])/np.bincount(I))[I] > 2.04)*1.; J = CH['beard'][1]; s = along(P, J, True); w = W(len(P)).add('head', br); g = ss(1.965,1.905,P[:,2]) if False else 1-ss(1.900,1.955,P[:,2]); w.add('jaw', (1-br)*(1-g)); chain_w(w, 'beard', 2, s, (1-br)*g); w.write(O['HF_Hair'], ob)
    P = verts(O['AC_BeardTie']); w = W(len(P)); chain_w(w, 'beard', 2, np.full(len(P), along(P.mean(0)[None], J, True)[0])); w.write(O['AC_BeardTie'], ob)
    # hands
    P = verts(O['SK_Hand_R']); g = ss(-.02,.05,P[:,2]-WR[2]); W(len(P)).add('R_hand', 1-g*.6).add('R_arm_lower', g*.6).write(O['SK_Hand_R'], ob)
    fb = [f'L_{n}_{k}' for n in ('index','middle','ring','little','thumb') for k in ('01','02')]; o = O['SK_Hand_L']; P = verts(o); X, bad = heat(o, ob, ['L_hand']+fb); log['heat hand unresolved'] = bad; X = smooth(o.data, X, 3); g = ss(-.02,.05,P[:,2]-WR[2])*.6
    w = W(len(P)).add('L_hand', X[:,0]*(1-g)).add('L_arm_lower', g); [w.add(b, X[:,j+1]*(1-g)) for j, b in enumerate(fb)]; w.write(o, ob); HP, HX = P, X
    P = verts(O['SK_Nails']); I, k = islands(O['SK_Nails'].data); w = W(len(P)); w.add('R_hand', (P[:,0] < 0)*1.)
    for j in range(k):
        m = I == j
        if P[m,0].mean() > 0: b = (['L_hand']+fb)[int(near(HP, HX, P[m].mean(0)[None], 12)[0].argmax())]; w.add(b, m*1.)
    w.write(O['SK_Nails'], ob)
    # secondary chains
    for objs, ch, byz in ((('HR_Ponytail',),'hair_tail',False),(('CL_Banner','CL_Banner_Lining','CL_Under'),'banner',True),(('CL_Tails','CL_Tails2'),'tails',True),(('CL_Back','CL_Back_Under'),'back',True),(('WP_Tassel',),'tassel',True)):
        for n in objs: P = verts(O[n]); w = W(len(P)); J = CH[ch][1]; chain_w(w, ch, len(J)-1, along(P, J, byz)); w.write(O[n], ob)
    P = verts(O['CL_Ribbons']); I, k = islands(O['CL_Ribbons'].data); w = W(len(P)); z0 = np.array([P[I == j,2].min() for j in range(k)])
    for j in range(k): c = 'ribbon_a' if z0[j] > 1.7 else 'ribbon_b'; J = CH[c][1]; chain_w(w, c, len(J)-1, along(P, J), (I == j)*1.)
    w.write(O['CL_Ribbons'], ob)
    return log

def mouth():
    """Dark lining on the lip line, only seen when the jaw opens."""
    me = bpy.data.objects['SK_Head'].data; P = verts(bpy.data.objects['SK_Head']); mx = np.array(body.MOUTH); zm = np.interp(P[:,0], mx[:,0], mx[:,2]); k = (np.abs(P[:,2]-zm-.001) < .0045)&(P[:,1] < -.135)&(np.abs(P[:,0]) < .062)
    c = me.attributes['Col']; assert c.domain == 'POINT', c.domain
    for i in np.where(k)[0]: c.data[i].color = (.035,.010,.008,1)
    return int(k.sum())

def build():
    ob, lab, CH = build_armature(); constraints(ob); log = weights(ob, lab, CH); log['pole'] = calibrate(ob); log['mouth'] = mouth(); bpy.context.view_layer.update(); return log

# ------------------------------------------------------------------ checks
def audit():
    ob = bpy.data.objects[ARM]; bones = {b.name for b in ob.data.bones}; dg = bpy.context.evaluated_depsgraph_get(); mx = 0; bad = 0; un = 0; worst = (0, '')
    for o in bpy.data.objects:
        if o.type != 'MESH' or not o.vertex_groups: continue
        assert all(g.name in bones for g in o.vertex_groups), o.name
        for v in o.data.vertices: n = len(v.groups); mx = max(mx, n); s = sum(g.weight for g in v.groups); bad += abs(s-1) > .002; un += n == 0
        e = o.evaluated_get(dg); m = e.to_mesh(); P = np.empty(len(m.vertices)*3, np.float32); m.vertices.foreach_get('co', P); d = np.linalg.norm(P.reshape(-1,3)-verts(o), axis=1).max(); e.to_mesh_clear(); worst = max(worst, (float(d), o.name))
    miss = [o.name for o in bpy.data.objects if o.type == 'MESH' and not o.vertex_groups]
    print('max influences', mx, '| not normalised', bad, '| unweighted', un, '| meshes without rig', miss, '| rest pose drift mm', round(worst[0]*1000, 3), worst[1], '| bones', len(bones), 'deform', sum(b.use_deform for b in ob.data.bones))
