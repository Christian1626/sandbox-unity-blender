"""Key poses of the six actions, 30 fps. Hands and sabre are given in the root frame, feet in world space unless fr=True.
Walk and run: root still. Attacks: root carries the travel and the turn."""
import bpy, math, numpy as np
from mathutils import Matrix, Quaternion
import pose, follow
from pose import *
from rig import A, M

STATE = {}
TURN = [0]                                                                                  # full turns already made, keeps the yaw curve continuous in the combo
def begin(x=0, y=0, yaw=0): reset(); root(x, y, 0, yaw+TURN[0]); upd(); STATE['wind'] = (0,0,0); STATE['tassel'] = None
def W(p): return (delta('root')@np.r_[np.asarray(p, float),1])[:3]
def Wd(v): return delta('root')[:3,:3]@np.asarray(v, float)
def body(pel=(0,0,0), rx=0, ry=0, rz=0, sp=(0,0,0), head=(0,0,0), neck=(0,0,0)):
    """Pelvis offset and turn, trunk bend shared by the three spine bones, head."""
    rot('pelvis', rx, ry, rz, pel)
    for b, k in (('spine_01', .30), ('spine_02', .35), ('spine_03', .35)): rot(b, sp[0]*k, sp[1]*k, sp[2]*k)
    rot('neck', *[h*.4 for h in head]); rot('head', *[h*.6 for h in head]); upd()
def ft(s, x, y, yaw, fr=False, **k):
    if fr: p = W((x,y,0)); f = Wd((0,-1,0)); x, y = p[0], p[1]; yaw += math.degrees(math.atan2(f[0], -f[1]))
    foot(s, x, y, yaw, **k)
def sword(grip, blade, edge, elbow, tag='', slack=15): sabre(W(grip), Wd(blade), Wd(edge), Wd(elbow), tag, slack)
def left(wrist, elbow, hand=None, c=30, tag=''): arm('L', W(wrist), Wd(elbow), hand=hand, tag=tag); curl(c)
def clav(l=(0,0,0), r=(0,0,0)): rot('L_clavicle', *l); rot('R_clavicle', *r); upd()
def face(d): rot('jaw', rx=d)
def wind(*v): STATE['wind'] = v
def finish():
    """IK controls matched on the FK arms, then everything that hangs."""
    for s in 'LR':
        put(f'CTRL_{s}_hand', delta(f'{s}_hand')); m = A(1,1,1) if s == 'L' else M; S_, E_, H_ = [(delta(b)@np.r_[p*m,1])[:3] for b, p in ((f'{s}_arm_upper', SH), (f'{s}_arm_upper', EL), (f'{s}_arm_lower', WR))]
        n = E_-(S_+H_)/2; X = np.eye(4); X[:3,3] = E_+unit(n)*.55-rest(f'CTRL_{s}_elbow')[:3,3]; put(f'CTRL_{s}_elbow', X)
    return follow.settle(STATE['wind'], STATE['tassel'])

# ------------------------------------------------------------------ guard
FL, FR = (.17,-.34,8), (-.28,.32,-58)                                                       # left foot in front, right foot behind
def guard(y=0, yaw=0):
    begin(0, y, yaw); body((-.02,.02,-.14), rx=5, rz=-26, sp=(12,0,-10), head=(-10,0,34)); clav(r=(0,-4,0))
    ft('L', FL[0], FL[1]+y, FL[2]); ft('R', FR[0], FR[1]+y, FR[2])
    sword((-.60,.34,.92), (-.30,.88,-.34), (-.05,-.36,-.93), (-.9,.45,-.1), 'garde '); left((.34,-.50,1.30), (.8,.35,-.5), c=35, tag='garde ')

# ------------------------------------------------------------------ attack 1: rising diagonal cut
def l1_coil(y=0):
    begin(0, y); body((-.05,.12,-.24), rx=10, rz=-44, sp=(16,-4,-18), head=(-12,0,58)); clav(l=(0,0,-8), r=(0,-6,-8))
    ft('L', FL[0], FL[1]+y, FL[2]); ft('R', FR[0], FR[1]+y, FR[2])
    sword((-.44,.58,.84), (.10,.94,-.30), (-.10,-.30,-.95), (-.8,.5,.2), 'arme '); left((.10,-.66,1.40), (.8,-.1,-.6), c=25, tag='arme ')
def l1_step(y=0):
    begin(0, y-.14); body((-.02,-.02,-.20), rx=14, rz=-22, sp=(14,-2,-14), head=(-12,0,34)); clav(r=(0,-6,-4))
    ft('L', FL[0], FL[1]+y-.24, FL[2], pitch=14, z=.09); ft('R', FR[0], FR[1]+y, FR[2]+4, pitch=-6)
    sword((-.66,.30,.74), (-.42,.78,-.46), (-.30,-.60,-.74), (-.7,.6,.3), 'depart '); left((.34,-.52,1.32), (.8,.2,-.5), c=35); wind(0,.10,0)
def l1_cut(y=0):
    begin(0, y-.32); body((.02,-.10,-.27), rx=14, rz=4, sp=(12,2,8), head=(-14,0,-8)); clav(r=(0,0,12)); face(10)
    ft('L', FL[0], FL[1]+y-.40, FL[2]); ft('R', FR[0], FR[1]+y, FR[2]+6, pitch=-22)
    sword((-.36,-.56,.96), (-.34,-.86,-.38), (.86,-.42,.28), (-.7,.2,-.7), 'taille '); left((.56,-.10,1.16), (.7,.6,-.4), c=45); wind(-.10,.16,-.04); STATE['tassel'] = (-.5,.3,-.8)
def l1_end(y=0):
    begin(0, y-.40); body((.05,-.04,-.17), rx=2, rz=24, sp=(-8,-4,16), head=(-4,4,-34)); clav(r=(0,-6,16)); face(14)
    ft('L', FL[0], FL[1]+y-.40, FL[2]); ft('R', FR[0], FR[1]+y-.14, FR[2]+30, pitch=-37)
    sword((.14,-.70,1.60), (.50,-.48,.72), (.55,.80,.20), (-.4,-.3,-1), 'fin taille '); left((.62,.14,1.14), (.6,.7,-.3), c=55); wind(-.25,.16,-.10); STATE['tassel'] = (-.6,.1,-.7)
def l1_follow(y=0):
    begin(0, y-.40); body((.05,-.05,-.20), rx=0, rz=30, sp=(-6,-4,22), head=(-4,4,-36)); clav(r=(0,-11,14)); face(5)
    ft('L', FL[0], FL[1]+y-.40, FL[2]+4); ft('R', FR[0], FR[1]+y-.14, FR[2]+30, pitch=-40)
    sword((.42,-.54,1.44), (.80,.16,.58), (-.05,.86,-.50), (-.3,-.4,-1), 'prolonge '); left((.60,.26,1.12), (.6,.7,-.3), c=50); wind(-.15,.05,0)

# ------------------------------------------------------------------ attack 2: full turn on the front foot, flat cut
def spin(y, psi, pull=.55):
    """Root turned by psi around the front foot."""
    P = A(FL[0], FL[1], 0); q = R3('Z', psi)@(-P)+P; begin(q[0], q[1]+y, psi); return P*pull
def l2_lead(y=0, high=False):
    o = spin(y, 48); body((o[0],o[1]+.06,-.22), rx=10, rz=6, sp=(10,4,20), head=(-8,0,30)); clav(r=(0,-10,-10))
    ft('L', FL[0], FL[1]+y, FL[2]+36, pitch=-8); ft('R', -.30, .30, -40, fr=True, pitch=-34, z=.03)
    if high: sword((-.30,0,2.15), (-.34,.92,-.16), (-.10,.14,.98), (-.9,-.3,.2), 'relais ', 25)
    else: sword((-.66,.22,1.10), (-.62,.76,-.18), (-.6,-.5,-.1), (-.7,.6,-.3), 'elan ')
    left((.36,-.42,1.42), (.9,.1,-.3), c=45); wind(.10,.15,0)
def l2_back(y=0):
    o = spin(y, 195); body((o[0],o[1],-.16), rx=6, rz=8, sp=(8,2,24), head=(-6,0,44)); clav(r=(0,-2,-14))
    ft('L', FL[0], FL[1]+y, FL[2]+190, pitch=-20); ft('R', -.26, .24, -30, fr=True, pitch=-30, z=.20)
    sword((-.70,.12,1.30), (-.66,.74,.05), (-.74,-.66,0), (-.6,.6,-.4), 'dos '); left((.26,-.40,1.46), (.9,0,-.3), c=60); f = Wd((-.9,.3,0)); wind(*(f*.42)); STATE['tassel'] = tuple(Wd((-.6,.5,-.6)))
def l2_whip(y=0):
    o = spin(y, 300); body((o[0],o[1],-.20), rx=8, rz=6, sp=(8,0,6), head=(-6,0,40)); clav(r=(0,0,4)); face(8)
    ft('L', FL[0], FL[1]+y, FL[2]+300, pitch=-14); ft('R', -.34, .20, -40, fr=True, pitch=-16, z=.14)
    sword((-.64,-.42,1.36), (-.99,-.10,0), (.10,-.99,0), (-.6,.6,-.6), 'fouette ', 8); left((.60,-.20,1.36), (.7,.6,-.3), c=50); f = Wd((-.9,.35,0)); wind(*(f*.62)); STATE['tassel'] = tuple(Wd((-.5,.7,-.5)))
def l2_cut(y=0):
    o = spin(y, 372, .35); body((o[0],o[1]+.04,-.27), rx=12, rz=10, sp=(8,2,18), head=(-10,0,-19)); clav(r=(0,-7,10)); face(15)
    ft('L', FL[0], FL[1]+y, FL[2]+360); ft('R', FR[0]-.04, FR[1]+y, FR[2]+20, pitch=-6)
    sword((.02,-.74,1.32), (.42,-.90,0), (.90,.42,0), (-.7,0,-.7), 'impact plat ', 8); left((.62,.20,1.18), (.6,.7,-.3), c=55); f = Wd((-.9,.1,0)); wind(*(f*.50)); STATE['tassel'] = tuple(Wd((-.8,.2,-.4)))
def l2_follow(y=0):
    o = spin(y, 380, .30); body((o[0],o[1]+.04,-.25), rx=8, rz=20, sp=(6,4,30), head=(-6,0,-24)); clav(r=(0,-14,8)); face(6)
    ft('L', FL[0], FL[1]+y, FL[2]+364); ft('R', FR[0]-.04, FR[1]+y, FR[2]+20, pitch=-14)
    sword((.38,-.52,1.34), (.94,.30,.08), (-.30,.94,0), (-.5,-.6,-.6), 'prolonge plat '); left((.58,.32,1.14), (.6,.7,-.3), c=50); f = Wd((-.9,-.1,0)); wind(*(f*.22))

def c_return(y=0):
    """Combo only: the sabre comes back across the front, above the knees, on its way to the leap."""
    o = spin(y, 370, .15); body((o[0],o[1]+.03,-.31), rx=15, rz=2, sp=(13,2,10), head=(-18,0,-10)); clav(r=(0,-8,2)); face(4)
    ft('L', FL[0], FL[1]+y, FL[2]+362); ft('R', FR[0]-.02, FR[1]+y, FR[2]+16, pitch=-14)
    sword((-.46,-.62,1.18), (-.72,-.62,.24), (.62,-.64,.42), (-.7,.1,-.7), 'retour bas ', 25); left((.54,.30,1.06), (.6,.7,-.2), c=50)

# ------------------------------------------------------------------ attack 3: leaping vertical cut
def h_load(y=0):
    begin(0, y); body((0,.02,-.38), rx=22, rz=-16, sp=(20,0,-8), head=(-30,0,20)); clav(l=(0,0,-6), r=(0,-4,-8))
    ft('L', FL[0], FL[1]+y, FL[2], knee=8); ft('R', FR[0], FR[1]+y, FR[2]+10, pitch=-14)
    sword((-.62,.52,.74), (-.24,.95,.02), (0,-.10,-1), (-.7,.4,.5), 'appui '); left((.46,.26,.92), (.7,.7,.1), c=50)
def h_rise(y=0):
    begin(0, y-.18); body((0,-.06,.05), rx=0, rz=-10, sp=(-6,0,-6), head=(-6,0,14)); clav(l=(0,-10,0), r=(0,12,0)); face(8)
    ft('L', FL[0], FL[1]+y, FL[2], pitch=-48, z=.02); ft('R', FR[0], FR[1]+y, FR[2]+14, pitch=-50, z=.04)
    sword((-.52,-.18,1.96), (-.42,.44,.79), (-.2,-.85,.40), (-.9,.1,.2), 'envol '); left((.42,-.54,1.72), (.9,.1,-.2), c=35); wind(0,.10,-.45)
def h_apex(y=0):
    begin(0, y-.48); body((0,-.04,.50), rx=-10, rz=-8, sp=(-16,0,-10), head=(10,0,16)); clav(l=(0,-10,0), r=(0,20,0)); face(16)
    ft('L', .20, -.36, 6, fr=True, z=.66, pitch=-16); ft('R', -.24, .46, -16, fr=True, z=.60, pitch=-58)
    sword((-.24,.02,2.86), (.06,.92,.02), (0,.02,1), (-.9,-.35,.2), 'apex '); left((.42,-.60,2.10), (.9,.1,-.3), c=20); wind(0,.22,-.10); STATE['tassel'] = (0,.6,-.5)
def h_fall(y=0):
    begin(0, y-.76); body((0,-.04,.26), rx=6, rz=-4, sp=(10,0,-2), head=(-4,0,6)); clav(l=(0,-4,0), r=(0,18,4)); face(22)
    ft('L', .18, -.40, 6, fr=True, z=.20, pitch=16); ft('R', -.25, .26, -14, fr=True, z=.24, pitch=-40)
    sword((-.26,-.50,2.44), (.02,.34,.94), (0,-.94,.34), (-.8,-.5,-.2), 'frappe '); left((.54,-.26,1.70), (.8,.5,-.3), c=45); wind(0,.10,.55); STATE['tassel'] = (0,.5,.6)
def h_hit(y=0):
    begin(0, y-.88); body((0,-.04,-.16), rx=20, rz=0, sp=(22,0,4), head=(-24,0,-4)); clav(r=(0,4,8)); face(18)
    ft('L', FL[0], FL[1]+y-.90, FL[2]); ft('R', -.25, y-.46, -14, pitch=-34)
    sword((-.26,-1.02,1.24), (.06,-.93,.36), (0,-.36,-.93), (-.6,.2,-.8), 'contact '); left((.62,.06,1.20), (.7,.6,.2), c=55); wind(0,.06,.60); STATE['tassel'] = (0,.3,.9)
def h_impact(y=0):
    begin(0, y-.90); body((0,.06,-.43), rx=8, rz=2, sp=(44,0,6), head=(-34,0,-6)); clav(r=(0,-4,10)); face(12)
    ft('L', FL[0], FL[1]+y-.90, FL[2], knee=6); ft('R', -.25, y-.46, -14, pitch=-52)
    sword((-.24,-.78,.49), (.08,-.90,-.43), (0,.43,-.90), (-.6,.4,-.6), 'choc ', 0); left((.66,.16,.98), (.7,.6,.4), c=60); wind(0,-.05,.18)
def h_hold(y=0):
    begin(0, y-.90); body((0,.06,-.455), rx=9, rz=2, sp=(47,0,6), head=(-40,0,-6)); clav(r=(0,-4,10)); face(3)
    ft('L', FL[0], FL[1]+y-.90, FL[2], knee=6); ft('R', -.25, y-.46, -14, pitch=-52)
    sword((-.24,-.78,.475), (.08,-.90,-.44), (0,.44,-.90), (-.6,.4,-.6), 'fige ', 0); left((.64,.12,.92), (.7,.6,.4), c=60)
def h_up(y=0):
    begin(0, y-.90); body((-.02,.04,-.24), rx=14, rz=-12, sp=(18,0,-4), head=(-20,0,16)); clav(r=(0,-4,0))
    ft('L', FL[0], FL[1]+y-.90, FL[2]); ft('R', FR[0], FR[1]+y-.90-.06, FR[2]+16, pitch=-10, z=.05)
    left((.50,-.22,1.14), (.8,.5,-.3), c=45)

# ------------------------------------------------------------------ walk (in place)
STEP = .66
def walk(f):
    """One of the eight classical poses; second half is the mirrored step, the sabre arm keeps its own swing."""
    k = f % 16; m = 1 if f < 16 else -1; st, sw = ('L','R') if m == 1 else ('R','L'); begin()
    z, x, ry, rx, tw = {0:(-.060,.00,0,7,1.), 4:(-.115,.045,-4,9,.75), 8:(-.050,.055,-3,6,0.), 12:(-.030,.030,2,5,-.6)}[k]
    body((x*m,0,z), rx=rx, ry=ry*m, rz=-11*tw*m, sp=(2,-ry*1.3*m,21*tw*m), head=(-7,ry*.4*m,-10*tw*m)); clav(l=(0,0,-5*tw*m), r=(0,0,-5*tw*m))
    ys = -STEP/2+STEP/16*k; yb = {0:STEP/2, 4:.36, 8:.02, 12:-.27}[k]
    ft(st, .20*m, ys, 9*m, pitch={0:19,4:0,8:0,12:-7}[k]); ft(sw, -.20*m, yb, -9*m, pitch={0:-30,4:-46,8:-16,12:10}[k], z={0:0,4:.075,8:.150,12:.105}[k])
    s = {0:1.,4:.8,8:0.,12:-.65}[k]*m
    rot('L_arm_upper', rx=26*s-4, ry=0); rot('L_arm_lower', rx=-26+12*s, rz=6); rot('L_hand', rx=-6*s); curl(38)
    rot('R_arm_upper', rx=-12*s+3, ry=7); rot('R_arm_lower', rx=-20-6*s); rot('R_hand', rx=3*s-4); upd(); wind(0, .035, .02 if k == 4 else 0)

# ------------------------------------------------------------------ run (in place)
SPEED = .125
def run(f):
    k = f % 10; m = 1 if f < 10 else -1; st, sw = ('L','R') if m == 1 else ('R','L'); begin()
    z, rx, ry, tw = {0:(-.120,8,-2,1.), 2:(-.190,10,-5,.55), 5:(-.045,6,2,-.75), 8:(.045,6,2,-1.05)}[k]
    body(({0:.02,2:.05,5:.03,8:0}[k]*m,0,z), rx=rx, ry=ry*m, rz=-15*tw*m, sp=(20,-ry*1.2*m,31*tw*m), head=(-20,0,-16*tw*m)); clav(l=(0,0,-8*tw*m), r=(0,0,-4*tw*m))
    y0 = -.24; a = {0:(y0,0,7),2:(y0+2*SPEED,0,0),5:(y0+5*SPEED,.02,-46),8:(.60,.34,-62)}[k]; b = {0:(.52,.46,-74),2:(.26,.38,-50),5:(-.30,.30,-8),8:(-.48,.17,10)}[k]
    ft(st, .17*m, a[0], 6*m, z=a[1], pitch=a[2]); ft(sw, -.17*m, b[0], -6*m, z=b[1], pitch=b[2])
    s = tw*m; rot('L_arm_upper', rx=46*s-6, ry=8, rz=0); rot('L_arm_lower', rx=-78+18*s, rz=10); rot('L_hand', rx=0); curl(72)
    upd(); th = rad(39-19*s); a = (delta('R_clavicle')@np.r_[SH*M,1])[:3]+.74*unit(A(-.30,math.sin(th),-math.cos(th)))   # sabre trailing: the arm swings from the shoulder, against the right leg
    sword(a, (-.26,.95,-.12-.18*s), (0,-.15,-.98), (-.4,.6,.6), 'course '); wind(0,.62,{0:.05,2:.16,5:-.10,8:-.04}[k])

# ------------------------------------------------------------------ actions
P = lambda f, *a, **k: (lambda: f(*a, **k))
Y1, Y3 = -.40, -.90
ACT = {
    'AN_Orc_Walk': (32, [(f, n+(' G' if f < 16 else ' D'), P(walk, f)) for f, n in zip(range(0,32,4), ('contact','descente','passage','montée')*2)]+[(32, 'contact G', P(walk, 0))]),
    'AN_Orc_Run': (20, [(f, n+(' G' if f < 10 else ' D'), P(run, f)) for f, n in zip((0,2,5,8,10,12,15,18), ('contact','réception','poussée','suspension')*2)]+[(20, 'contact G', P(run, 0))]),
    'AN_Orc_Attack_Light_01': (24, [(0,'garde',P(guard)),(5,'armé',P(l1_coil)),(7,'pas',P(l1_step)),(8,'taille',P(l1_cut)),(10,'fin de taille',P(l1_end)),(13,'prolongement',P(l1_follow)),(24,'garde',P(guard, Y1))]),
    'AN_Orc_Attack_Light_02': (22, [(0,'garde',P(guard)),(3,'élan',P(l2_lead)),(6,'dos tourné',P(l2_back)),(8,'fouetté',P(l2_whip)),(10,'taille plate',P(l2_cut)),(14,'prolongement',P(l2_follow)),(22,'garde',P(guard, 0, 360))]),
    'AN_Orc_Attack_Heavy': (40, [(0,'garde',P(guard)),(8,'appui',P(h_load)),(12,'envol',P(h_rise)),(16,'sommet',P(h_apex)),(20,'frappe',P(h_fall)),(22,'réception',P(h_hit)),(24,'impact',P(h_impact)),(28,'figé',P(h_hold)),(34,'relevé',P(h_up)),(40,'garde',P(guard, Y3))]),
}
def _combo():
    """Recoveries of the first two hits are cut at 60 %, no return to guard before the end."""
    def t(f, y, turn):
        def g(): TURN[0] = turn; f(y) if y else f(); TURN[0] = 0
        return g
    a = [(0,'garde',t(guard,0,0)),(5,'armé',t(l1_coil,0,0)),(7,'pas',t(l1_step,0,0)),(8,'taille',t(l1_cut,0,0)),(10,'fin de taille',t(l1_end,0,0)),(14,'prolongement',t(l1_follow,0,0)),
         (17,'relais',lambda: l2_lead(Y1, True)),(20,'dos tourné',lambda: (pose.PREV.update(R=(139, 65)), t(l2_back,Y1,0)())),(22,'fouetté',t(l2_whip,Y1,0)),(24,'taille plate',t(l2_cut,Y1,0)),(27,'prolongement',t(l2_follow,Y1,0)),(30,'passage',lambda: c_return(Y1))]
    return a+[(f, n, t(g, Y1, 360)) for f, n, g in ((33,'appui',h_load),(37,'envol',h_rise),(41,'sommet',h_apex),(45,'frappe',h_fall),(47,'réception',h_hit),(49,'impact',h_impact),(53,'figé',h_hold),(59,'relevé',h_up))]+[(65,'garde',t(guard, Y1+Y3, 360))]
ACT['AN_Orc_Attack_Combo'] = (65, _combo())
FILES = {'AN_Orc_Walk':'walk','AN_Orc_Run':'run','AN_Orc_Attack_Light_01':'light_01','AN_Orc_Attack_Light_02':'light_02','AN_Orc_Attack_Heavy':'heavy','AN_Orc_Attack_Combo':'combo'}

# ------------------------------------------------------------------ keys
REC = {}
SKIP = ('_leg_upper','_leg_lower','_foot','_twist','_pauldron')
def keyed(): return [b for b in ob().pose.bones if b.name.startswith('CTRL_') or not b.name.endswith(SKIP)]
def moves(n): return n in ('root','pelvis') or n.startswith('CTRL_') or n.endswith(('front_01','back_01'))
def curves(act):
    for s in act.slots: return act.layers[0].strips[0].channelbag(s).fcurves
def tip(): return (delta('R_hand')@np.r_[-.471,-.898,.445,1])[:3]
BODY = ('SK_Torso','SK_Head','CL_Pants','AR_Knee','CL_Shins','AR_Boots','AR_Skirt','SK_Hand_L','AR_Bracers')
def measure():
    """Triangles of the blade crossing the body (the right bracer holds the sabre and is left out), lowest point of the sabre in mm."""
    P, X, names, F = follow.skinned('WP_Sabre'); Q = (P@delta('R_hand').T)[:,:3]; keep = P[:,1] < -.02; f = [q for q in F if all(keep[i] for i in q)]; blade = follow.BVHTree.FromPolygons(Q.tolist(), f); hit = {}
    for n in BODY:
        V = follow.posed(n); G = follow.skinned(n)[3]; G = [g for g in G if follow.skinned(n)[0][g[0],0] > 0] if n == 'AR_Bracers' else G
        k = len(blade.overlap(follow.BVHTree.FromPolygons(V.tolist(), G)))
        if k: hit[n] = k
    return hit, round(float(Q[:,2].min())*1000)
def write(name):
    """Create the action with stepped keys, one per pose."""
    end, keys = ACT[name]; REC[name] = rec = []; o = ob(); o.animation_data_create(); o.animation_data.action = None; old = bpy.data.actions.get(name)
    if old: bpy.data.actions.remove(old)
    pose.PREV.clear(); pose.PREV['R'] = (80, 50); act = bpy.data.actions.new(name); act.use_fake_user = True; prev = {}; log = []; data = []
    for f, lab, fn in keys:
        pose.LOG.clear(); fn(); info = finish(); rec.append((f, dict(pose.REC), STATE['wind'])); m = measure(); w = pose.LOG
        log.append((f, lab, 'lame/corps mm', m[0], 'bas de lame mm', m[1], {k.strip(): (float(v['short_cm']), v['wrist_bend'], v['roll']) for k, v in w.items() if k.strip().endswith('R')}, {k: v[1] for k, v in info.items() if v[1] > 12}))
        row = {}
        for b in keyed():
            q = b.rotation_quaternion.copy()
            if b.name in prev and prev[b.name].dot(q) < 0: q.negate()
            prev[b.name] = q; row[b.name] = (q, tuple(b.location), tuple(b.rotation_euler))
        if f == end:                                                                          # exact loop, exact return to guard: only root and feet differ
            for b, v in data[0][1].items():
                if name in ('AN_Orc_Walk','AN_Orc_Run') or not (b == 'root' or b.endswith(('_foot','_knee'))): row[b] = v
        if lab == 'relevé': row = {b: v for b, v in row.items() if b not in ('R_arm_upper','R_arm_lower','R_hand')}   # the sabre arm goes from impact to guard in one arc
        data.append((f, row))
    seen = {}
    for f, row in data:                                                                      # shortest way between two written keys
        for b, v in row.items():
            if b in seen and seen[b].dot(v[0]) < 0: v = row[b] = (-v[0], *v[1:])
            seen[b] = v[0]
    o.animation_data.action = act
    for f, row in data:
        for b in keyed():
            if b.name not in row: continue
            q, l, e = row[b.name]
            if b.rotation_mode == 'QUATERNION': b.rotation_quaternion = q; b.keyframe_insert('rotation_quaternion', frame=f, group=b.name)
            else: b.rotation_euler = e; b.keyframe_insert('rotation_euler', frame=f, group=b.name)
            if moves(b.name): b.location = l; b.keyframe_insert('location', frame=f, group=b.name)
    for c in curves(act):
        for k in c.keyframe_points: k.interpolation = 'CONSTANT'
    act.use_frame_range = True; act.frame_start, act.frame_end = 0, end; act.use_cyclic = name in ('AN_Orc_Walk','AN_Orc_Run')
    return log
