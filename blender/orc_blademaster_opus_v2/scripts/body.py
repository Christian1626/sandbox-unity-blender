"""Skin: torso, arms, hands, head, ears, eyes, teeth."""
from lib import *

SH, EL, WR = A(.330,.055,1.755), A(.512,.095,1.450), A(.680,.070,1.118)   # left arm joints
BLADE = unit(A(.17,-.80,-.58))                                            # sword direction, right hand
ZCUT = 1.905                                                              # head / body mesh split

# ------------------------------------------------------------- torso + arms
def limb(s):
    # upper arm
    s.cap(SH, EL, .098, .074, k=.05, sym=True)
    s.ell((.405,.015,1.600), (.082,.082,.135), rot(-4,26,0), k=.026, sym=True)              # biceps
    s.ell((.415,.140,1.605), (.084,.076,.145), rot(6,25,0), k=.040, sym=True)               # triceps
    # forearm
    s.cap(EL, WR, .072, .050, k=.045, sym=True)
    s.ell((.540,.070,1.405), (.060,.062,.115), rot(-3,26,0), k=.04, sym=True)
    s.ell((.535,.115,1.400), (.050,.052,.110), rot(-3,26,0), k=.04, sym=True)

def torso(arms=True):
    s = Sdf()
    s.ell((0,.03,1.63), (.235,.190,.27), k=.05).ell((0,-.01,1.42), (.215,.175,.20), k=.08)
    s.ell((.20,.10,1.56), (.105,.125,.22), rot(0,12,0), k=.05, sym=True)                    # lats
    s.ell((.155,.165,1.74), (.115,.075,.125), rot(0,-15,0), k=.04, sym=True)                # scapula
    s.ell((.07,.150,1.50), (.055,.05,.20), k=.05, sym=True)                                 # erectors
    s.cap((.045,.070,1.875), (.275,.070,1.792), .062, .060, k=.06, sym=True)                 # trapezius
    s.cap((0,.085,1.88), (0,.17,1.62), .06, .05, k=.05)
    s.cap((0,.02,1.84), (0,-.050,2.03), .096, .080, k=.05)                                  # neck
    s.ell((0,-.085,1.850), (.060,.055,.060), k=.05)
    # chest
    s.ell((.128,-.125,1.715), (.150,.100,.108), rot(8,14,-14), k=.026, sym=True)
    s.ell((.245,-.070,1.755), (.115,.085,.085), rot(0,-25,20), k=.05, sym=True)
    s.cap((.03,-.150,1.822), (.29,-.02,1.838), .018, .020, k=.035, sym=True)                # clavicles
    s.tube([(.064,-.02,2.02),(.050,-.085,1.93),(.020,-.140,1.840)], [.022,.026,.016], k=.030, sym=True)
        # abdomen
    for z, y, w, h in ((1.578,-.168,.056,.040),(1.500,-.172,.056,.044),(1.415,-.170,.054,.048)):
        s.ell((.052,y,z), (w,.034,h), rot(0,0,-8), k=.030, sym=True)
    for i, z in enumerate((1.605,1.555,1.505)):
        s.cap((.150,-.158,z-.005), (.225,-.055,z+.045), .022, .017, k=.030, sym=True)       # serratus
    s.ell((.158,-.070,1.43), (.066,.095,.12), rot(0,8,0), k=.03, sym=True)
    # shoulder, three heads
    s.ell((.334,.045,1.755), (.102,.110,.130), rot(0,20,0), k=.045, sym=True)
    s.ell((.315,-.035,1.750), (.080,.074,.120), rot(-8,18,0), k=.028, sym=True)
    s.ell((.320,.125,1.748), (.084,.074,.118), rot(10,18,0), k=.028, sym=True)
    if arms: limb(s)
    # carved separations
    s.groove([(0,-.235,1.80),(0,-.26,1.70),(0,-.235,1.61)], .008, .030)
    s.groove([(0,-.215,1.60),(0,-.222,1.50),(0,-.205,1.36)], .007, .022)
    s.groove([(.02,-.225,1.622),(.12,-.232,1.603),(.225,-.165,1.655)], .008, .026, sym=True)
    s.groove([(.262,-.110,1.86),(.285,-.126,1.78),(.272,-.140,1.68)], .004, .026, sym=True)
    s.groove([(.33,-.10,1.655),(.40,-.075,1.67),(.46,-.01,1.675)], .002, .020, sym=True)
    s.groove([(.40,.085,1.62),(.47,.08,1.57),(.51,.085,1.50)], .002, .022, sym=True)
    s.groove([(0,.20,1.86),(0,.245,1.70),(0,.235,1.42)], .015, .045)
    s.groove([(.05,.25,1.79),(.13,.262,1.665),(.235,.21,1.63)], .011, .032, sym=True)
    s.groove([(.255,.17,1.84),(.262,.20,1.75),(.250,.20,1.64)], .009, .030, sym=True)
    s.groove([(.06,.22,1.60),(.12,.22,1.50),(.13,.19,1.40)], .008, .030, sym=True)
    s.groove([(.10,.22,1.86),(.17,.235,1.80),(.24,.21,1.785)], .006, .026, sym=True)
    return s

# scratches: (path, half width in metres). Drawn by the material from a signed distance, so they stay sharp at any texture size
SCARS = [
    ([(.268,-.150,1.872),(.318,-.118,1.838),(.362,-.090,1.778),(.392,-.082,1.715)], .0058), ([(.436,-.022,1.858),(.418,-.066,1.812),(.386,-.090,1.772),(.340,-.112,1.742)], .0052),
    ([(.300,-.130,1.800),(.340,-.105,1.812),(.384,-.082,1.836)], .0034), ([(.330,-.110,1.722),(.372,-.090,1.742),(.415,-.062,1.752)], .0030), ([(.402,-.078,1.800),(.446,-.030,1.768)], .0028),
    ([(.170,-.262,1.742),(.215,-.245,1.752),(.262,-.212,1.768)], .0046), ([(.196,-.255,1.722),(.238,-.232,1.738)], .0026), ([(.112,-.268,1.700),(.150,-.264,1.668)], .0036), ([(.128,-.268,1.706),(.160,-.262,1.684)], .0022),
    ([(.470,-.066,1.672),(.446,-.082,1.612),(.470,-.060,1.548)], .0042), ([(.492,-.040,1.640),(.462,-.074,1.606)], .0026), ([(.500,.070,1.800),(.488,.055,1.752),(.480,.040,1.700)], .0044), ([(.508,.130,1.790),(.492,.100,1.735)], .0032),
    ([(-.100,.225,1.700),(-.060,.245,1.660),(-.010,.250,1.640)], .0040), ([(.180,.235,1.700),(.215,.225,1.640),(.225,.215,1.590)], .0044), ([(.205,.232,1.690),(.170,.238,1.650)], .0028),
]

# ------------------------------------------------------------- head
MOUTH = [A(*p) for p in ((-.070,-.144,1.970),(-.055,-.176,1.990),(-.030,-.203,2.004),(0,-.213,2.008),(.030,-.203,2.004),(.055,-.176,1.990),(.070,-.144,1.970))]
def head():
    s = Sdf()
    s.ell((0,-.070,2.084), (.077,.102,.094), k=.02)
    s.ell((0,-.122,2.112), (.066,.062,.050), k=.03)
    s.box((0,-.115,2.045), (.070,.070,.050), r=.035, k=.03)
    # jaw: wide and square
    s.box((0,-.116,1.985), (.077,.070,.043), rot(-6,0,0), r=.020, k=.018)
    s.cap((.068,-.066,1.992), (.056,-.168,1.960), .022, .022, k=.018, sym=True)
    s.ell((.069,-.058,1.988), (.020,.022,.022), k=.010, sym=True)
    s.ell((0,-.186,1.950), (.048,.032,.026), k=.018)
    s.ell((.064,-.095,2.018), (.022,.040,.042), k=.02, sym=True)                             # masseter
    # muzzle, underbite, parted lips
    s.ell((0,-.160,2.016), (.066,.045,.036), k=.02)
    s.ell((0,-.170,1.990), (.060,.036,.022), k=.018)
    s.tube([p+A(0,-.005,-.0110) for p in MOUTH], [.0070,.0105,.0120,.0124,.0120,.0105,.0070], k=.007, n=20)
    s.tube([p+A(0,.004,.0140) for p in MOUTH], [.0050,.0070,.0080,.0082,.0080,.0070,.0050], k=.008, n=20)
    s.tube([p+A(0,.004,.0005) for p in MOUTH], [.006,.0125,.0135,.0135,.0135,.0125,.006], k=.003, mode='sub', n=20, flat=.50, nrm=(0,0,1))
    s.groove([(-.040,-.206,1.977),(0,-.224,1.979),(.040,-.206,1.977)], .0045, .014)
    # nose: broad and short
    s.cap((0,-.176,2.092), (0,-.208,2.058), .014, .018, k=.018)
    s.ell((0,-.220,2.050), (.0240,.021,.0155), k=.010)
    s.ell((.0275,-.203,2.046), (.0165,.0190,.0140), k=.007, sym=True)
    s.ell((.0170,-.217,2.0370), (.0095,.0120,.0062), rot(20,0,25), k=.004, mode='sub', sym=True)
    # cheeks, folds
    s.ell((.058,-.142,2.048), (.025,.038,.019), rot(0,-12,-28), k=.016, sym=True)
    s.tube([(.034,-.194,2.056),(.056,-.172,2.030),(.074,-.132,1.990)], [.008,.010,.007], k=.012, sym=True)
    # brow
    s.tube([(.006,-.196,2.080),(.034,-.196,2.095),(.066,-.156,2.110)], [.012,.0145,.010], k=.022, sym=True)
    s.ell((.038,-.194,2.068), (.025,.022,.0115), rot(0,-16,-22), k=.008, mode='sub', sym=True)
    # frown: two folds between the brows, wrinkles above, hard cheekbone, line from nose to jaw
    s.ell((0,-.196,2.092), (.012,.016,.014), k=.010)
    s.groove([(.0085,-.206,2.076),(.0095,-.208,2.092),(.0070,-.200,2.110)], .0028, .007, sym=True)
    s.groove([(.0,-.190,2.119),(.028,-.186,2.126),(.054,-.164,2.131)], .0026, .010, sym=True); s.groove([(.0,-.180,2.134),(.026,-.176,2.140),(.046,-.160,2.143)], .0020, .009, sym=True)
    s.tube([(.046,-.168,2.046),(.066,-.142,2.054),(.079,-.104,2.058)], [.008,.012,.008], k=.012, sym=True)
    s.groove([(.030,-.205,2.040),(.046,-.192,2.022),(.066,-.160,1.998)], .0030, .010, sym=True); s.groove([(.060,-.158,2.050),(.074,-.132,2.030),(.078,-.110,2.006)], .0026, .012, sym=True)
    s.groove([(.040,-.186,2.0495),(.058,-.166,2.0530),(.069,-.142,2.0600)], .0018, .006, sym=True)
    # eyelids around the eyeball
    s.tube([(.014,-.184,2.062),(.034,-.188,2.0725),(.060,-.160,2.079)], .0052, k=.004, sym=True)
    s.tube([(.014,-.181,2.0585),(.036,-.183,2.0560),(.060,-.158,2.069)], .0042, k=.005, sym=True)
    return s

def ears():
    s = Sdf()
    s.tube([(.070,-.082,2.030),(.098,-.045,2.066),(.136,.000,2.114)], [.027,.026,.0045], k=.01, sym=True, n=36, flat=.45, nrm=(.75,-.62,-.05))
    s.tube([(.080,-.100,2.030),(.104,-.066,2.064),(.130,-.012,2.104)], [.0140,.0125,.002], k=.008, mode='sub', sym=True, n=36)
    s.ell((.080,-.080,2.022), (.010,.013,.014), k=.008, sym=True)
    s.ell((.098,-.078,2.044), (.010,.010,.014), rot(0,30,0), k=.006, mode='sub', sym=True); s.ell((.086,-.094,2.036), (.0055,.0065,.0090), k=.005, sym=True)       # hollow and tragus
    s.tube([(.094,-.090,2.052),(.108,-.066,2.074),(.122,-.038,2.092)], [.0020,.0024,.0008], k=.007, sym=True, n=20)                                              # inner fold
    s.ell((.124,-.022,2.112), (.0045,.0060,.0050), k=.003, mode='sub')                                                                                           # old notch, left ear
    s.cap((.066,-.078,2.030), (.083,-.070,2.045), .015, .010, k=.012, sym=True)
    return s

# ------------------------------------------------------------- hands
class Hand(Sdf):
    """Scales every radius with the hand."""
    def __init__(self, g): super().__init__(); self.g = g
    def cap(self, a, b, ra, rb=None, **k): return super().cap(a, b, ra*self.g, None if rb is None else rb*self.g, **k)
    def ell(self, c, r, R=None, **k): return super().ell(c, tuple(x*self.g for x in r), R, **k)
    def box(self, c, h, R=None, r=.01, **k): return super().box(c, tuple(x*self.g for x in h), R, r=r*self.g, **k)

def hand(W, d, f, side, grip):
    """W wrist, d finger direction, f thumb side; o points out of the back of the hand."""
    f = unit(f); d = unit(d-(d@f)*f); o = unit(np.cross(d, f))*side
    g = 1.12 if grip else 1.30
    p = lambda a, b, c: tuple(W+(o*a+f*b+d*c)*g)
    s = Hand(g); nails = []; R = np.stack([o, f, d], 1)
    s.cap(p(0,0,-.05), p(0,0,.02), .044, .049, k=.03)
    s.box(p(-.004,.002,.075), (.034,.060,.064), R, r=.026, k=.03)
    s.ell(p(-.026,.040,.055), (.026,.030,.046), R, k=.02)
    s.ell(p(-.022,-.034,.060), (.022,.024,.048), R, k=.02)
    for i, (b, L) in enumerate(zip((.044,.0155,-.013,-.040), (1.0,1.08,1.02,.86))):
        r = (.0245,.025,.0235,.0215)[i]*(1 if grip else 1.12)
        if grip: q = [p(-.002,b,.125), p(-.014,b*.98,.168), p(-.058,b*.96,.176), p(-.084,b*.95,.140), p(-.074,b*.95,.106)]
        else:
            sp = b*(1.15+.25*(i == 0)); a = (-.012*i)
            q = [p(-.002,b,.125), p(-.012,sp,.125+.046*L), p(-.046+a,sp*1.05,.125+.082*L), p(-.086+a,sp*1.0,.125+.076*L)]
        for j in range(len(q)-1):
            r0, r1 = r*(1-.10*j), r*(1-.10*(j+1)-(.12 if j == len(q)-2 else 0))
            s.cap(q[j], q[j+1], r0*.93, r1*.93, k=.007 if j else .016)
            if j: s.ell(A(*q[j])+unit(A(*q[j])*2-A(*q[j-1])-A(*q[j+1]))*r0*.16*g, (r0*1.13,)*3, k=.006)          # bony joints
        s.ell(A(*q[0])+o*.007*g, (.0265,.0215,.0270), R, k=.009)                                                 # knuckle
        s.tube([p(.026,b*.35,-.010), p(.031,b*.70,.050), p(.026,b*.98,.112)], [.0036*g,.0034*g,.0060*g], k=.016, n=9)      # tendon
        if i: bb = b+.0145; s.groove([p(.040,bb,.140), p(.036,bb*.97,.122), p(.036,bb*.90,.102)], .0045, .014, n=9)
        u = unit(A(*q[-1])-A(*q[-2])); nails.append((A(*q[-1])+o*(.004 if not grip else 0), u, r*.74, o))
    if grip: q = [p(-.018,.046,.028), p(-.040,.074,.066), p(-.082,.070,.098), p(-.100,.044,.118)]
    else: q = [p(-.016,.044,.030), p(-.050,.076,.062), p(-.094,.078,.092), p(-.118,.066,.128)]
    for j in range(3): s.cap(q[j], q[j+1], (.030,.026,.022)[j], (.026,.022,.016)[j], k=.012)
    s.ell(A(*q[1])+unit(A(*q[1])*2-A(*q[0])-A(*q[2]))*.005*g, (.0285,.0285,.0285), k=.008); s.ell(q[2], (.0250,.0250,.0250), k=.007)
    u = unit(A(*q[-1])-A(*q[-2])); nails.append((A(*q[-1]), u, .0165, o))
    return s, nails

L_FRAME = (WR, unit(A(.10,-.10,-1)), A(0,-1,.10), -1, False)
R_FRAME = (WR*A(-1,1,1), unit(A(-.30,0,-1)), BLADE, 1, True)
def grip_center():
    W, d, f, side, _ = R_FRAME; f = unit(f); d = unit(d-(d@f)*f); o = unit(np.cross(d, f))*side
    return W+(-o*.046+d*.130)*1.12, f, d, o

# ------------------------------------------------------------- paint
SK_M, SK_L, SK_D, SK_R = srgb('#85792c'), srgb('#bba848'), srgb('#3f3815'), srgb('#944c32')
SK_O, SK_V = srgb('#a5762f'), srgb('#5f6a26')                              # ochre on bony places, greener in the hollows
JOINTS = [(EL, .075), (A(.40,.02,1.86), .085), (A(.128,-.235,1.715), .060), (A(0,.23,1.80), .10)]
def onto(f, c):
    for _ in range(12): c = c-f.grad(c)*np.clip(f.at(c), -.02, .02)[:,None]
    return c

def skin_paint(field, e=.012, face=False):
    def f(P, N):
        d0 = field.at(P)
        lap = sum(field.at(P+e*u)+field.at(P-e*u) for u in np.vstack([np.eye(3)]))-6*d0
        cv = lap/e                                             # >0 ridge, <0 crease
        c = np.repeat(SK_M[None], len(P), 0)
        up = smooth(-.3, .9, N[:,2]*.75-N[:,1]*.35)
        c = lerp(c, SK_L, (.60*up)[:,None])
        c = lerp(c, SK_D, (.65*smooth(.15, -.75, N[:,2]))[:,None])
        c = lerp(c, SK_L, (.55*smooth(.12, .70, cv))[:,None])
        c = lerp(c, SK_D, (.75*smooth(.02, -.40, cv))[:,None])
        Q = np.c_[np.abs(P[:,0]), P[:,1:]]
        c = lerp(c, SK_V, (.42*smooth(.10, -.60, N[:,2])*smooth(.35, -.2, cv))[:,None])
        for q, r in JOINTS: c = lerp(c, SK_O, (.38*np.exp(-((Q-q)**2).sum(1)/r**2))[:,None])
        if face:
            G = lambda c0, r: np.exp(-(((P*A(-1,1,1) if False else np.c_[np.abs(P[:,0]), P[:,1:]])-A(*c0))**2/(A(*r)**2)).sum(1))
            warm = srgb('#9a6a2c')
            c = lerp(c, warm, (.70*G((.0,-.212,2.046), (.030,.03,.016)))[:,None])            # nose
            c = lerp(c, warm, (.75*G((.0,-.205,1.997), (.056,.045,.008)))[:,None])            # lip
            q = catmull([p+A(0,.006,.0005) for p in MOUTH], 30); D = np.sqrt((((P[:,None]-q[None])/A(1,1,.55))**2).sum(2)).min(1)
            c = lerp(c, srgb('#2a100c'), (.95*smooth(.0125, .0085, D))[:,None])
            c = lerp(c, SK_D*.55, (.65*G((.036,-.185,2.066), (.026,.03,.010)))[:,None])      # sockets
            q = catmull([A(.084,-.104,2.030), A(.106,-.070,2.066), A(.140,-.014,2.110)], 24); D = np.sqrt(((np.c_[np.abs(P[:,0]), P[:,1:]][:,None]-q[None])**2).sum(2)).min(1)
            c = lerp(c, srgb('#7d4428'), (.70*smooth(.0165, .008, D))[:,None])              # inner ear
            hairy = srgb('#2f2a20')
            c = lerp(c, hairy, (.62*G((.0,-.190,1.935), (.055,.05,.030)))[:,None])           # under the beard
            c = lerp(c, hairy, (.55*G((.030,-.205,2.094), (.040,.03,.010)))[:,None])         # under the brows
            c = lerp(c, SK_O, (.35*G((.066,-.140,2.054), (.022,.03,.014)))[:,None])          # cheekbone
            c = lerp(c, SK_O, (.45*G((.118,-.045,2.085), (.030,.04,.035)))[:,None])          # ears
        return c
    return f
FACE_SCARS = [([(-.044,-.186,2.053),(-.056,-.166,2.047),(-.066,-.146,2.036),(-.073,-.124,2.020)], .0026), ([(-.077,-.126,2.054),(-.066,-.148,2.050),(-.054,-.170,2.041),(-.045,-.184,2.033)], .0022),
    ([(-.062,-.156,2.036),(-.060,-.156,2.018),(-.064,-.146,2.004)], .0016), ([(-.072,-.130,2.040),(-.078,-.112,2.034)], .0014), ([(.066,-.150,1.990),(.074,-.124,1.976)], .0016), ([(.052,-.080,1.948),(.060,-.062,1.925)], .0018),
    ([(.018,-.178,2.146),(.030,-.184,2.126),(.034,-.192,2.108)], .0018)]

def scars(ob, field, L, n=36):
    """One vector per vertex and per layer: signed distance to the scratch, position along it, half width (0 away from it). Scratches that come close to each other get different layers."""
    P = verts(ob); C = [onto(field, catmull(c, n)) for c, _ in L]; layer = []
    for i, c in enumerate(C):
        used = {layer[j] for j in range(i) if np.sqrt(((c[:,None]-C[j][None])**2).sum(2)).min() < .05}; layer.append(next(k for k in range(9) if k not in used))
    for k in range(max(layer)+1):
        X = np.zeros((len(P), 3)); X[:,0] = 1.; best = np.full(len(P), 1e9)
        for c, (_, w), l in zip(C, L, layer):
            if l != k: continue
            near = np.where(((P > c.min(0)-.03)&(P < c.max(0)+.03)).all(1))[0]
            if not len(near): continue
            q = P[near]; d2 = ((q[:,None]-c[None])**2).sum(2); i = d2.argmin(1); T = unit(np.gradient(c, axis=0)); B = unit(np.cross(T, field.grad(c))); v = q-c[i]; S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
            r = np.sqrt(d2.min(1)); u = (S[i]+(v*T[i]).sum(1))/S[-1]; m = r < best[near]; g = near[m]; best[g] = r[m]; X[g] = np.c_[(v*B[i]).sum(1), u, w*smooth(.020, .012, r)][m]
        a = ob.data.attributes.new('S%d' % k, 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', X.astype(np.float32).ravel())
    print(ob.name, 'scratch layers', max(layer)+1)

# ------------------------------------------------------------- build
def field():
    return torso().join(head())

def split(V, F, keep):
    F = F[keep[F].all(1)]; idx = -np.ones(len(V), int); u = np.unique(F); idx[u] = np.arange(len(u)); return V[u], idx[F]

def bare_forearm(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); ax = WR-EL; L = np.linalg.norm(ax); ax = ax/L; bad = []
    for v in bm.verts:
        q = A(abs(v.co.x), v.co.y, v.co.z)-EL; h = q@ax
        if h > .075 and np.linalg.norm(q-h*ax) < .13: bad.append(v)
    bmesh.ops.delete(bm, geom=bad, context='VERTS'); bm.to_mesh(ob.data); bm.free(); ob.data.update()

def build_body():
    wipe('SK_Torso'); wipe('SK_Head'); T = field()
    V, F = T.mesh((-.80,-.36,1.02), (.80,.36,2.02), .0055); V, F = split(V, F, V[:,2] < ZCUT+.03)
    body_ = obj('SK_Torso', V, F, 'M_Skin', 'Orc_Body', skin_paint(T), decimate=46000)
    V, F = T.mesh((-.25,-.25,1.855), (.25,.22,2.215), .0019); V, F = split(V, F, (V[:,2] > ZCUT-.03) & (V[:,2] < 2.213))
    head_ = obj('SK_Head', V, F, 'M_Skin', 'Orc_Body', skin_paint(T, .005, True), decimate=60000)
    bare_forearm(body_); cut(body_, ZCUT, False); cut(head_, ZCUT, True); stitch(head_, body_, ZCUT)
    facet(body_, 420, .60, seam=ZCUT, field=T); facet(head_, 520, .55, seam=ZCUT, field=T); scars(body_, T, SCARS); scars(head_, T, FACE_SCARS)

def build_face():
    for p in ('SK_Ears','SK_Eye','SK_Teeth','SK_Tusks'): wipe(p)
    E = ears(); V, F = E.mesh((-.16,-.12,1.98), (.16,.03,2.13), .0016)
    obj('SK_Ears', V, F, 'M_Skin', 'Orc_Body', skin_paint(E, .005, True), decimate=9000)
    # eyes
    q = Parts()
    for s in (-1, 1):
        c = A(s*.036,-.1655,2.066); n = unit(A(s*.10,-1,.02))
        q.add(*sphere(c, .0185, 28, 18, R=frame(n)), 0)
        for r, h, m in ((.0086,.0171,1),(.0036,.0183,2)):
            a = np.arange(20)*2*np.pi/20; R = frame(n)
            sx = .42 if m == 2 else 1.; sy = 1.75 if m == 2 else 1.; lv = [np.c_[np.cos(a)*r*k*sx, np.sin(a)*r*k*sy, np.zeros(20)+(np.sqrt(np.maximum(.0187**2-(r*k)**2*(np.cos(a)**2*sx*sx+np.sin(a)**2*sy*sy),0))+.0002*m)] for k in (1,.5)]
            V = np.vstack(lv+[A(0,0,.0187+.0002*m)[None]])
            F = [(j,(j+1)%20,20+(j+1)%20,20+j) for j in range(20)]+[(20+j,20+(j+1)%20,40) for j in range(20)]
            q.add(V@R.T+c, F, m)
    q.make('SK_Eyes', ['M_Eye','M_Iris','M_Pupil'], col='Orc_Body')
    # tusks and small lower teeth
    q = Parts()
    for s in (-1, 1):
        pth = catmull([(s*.0450,-.176,1.988),(s*.0500,-.199,1.999),(s*.0560,-.209,2.018),(s*.0580,-.204,2.047)], 16)
        q.add(*sweep(pth, [.0115,.0132,.0112,.0066,.0006], [.0110,.0120,.0102,.0060,.0006], (0,-1,0), 14))
        for x, h, r in ((.0055,.0100,.0050),(.0165,.0115,.0054),(.0275,.0105,.0050)):
            y, z = np.interp(x, [0,.028,.05], [-.2085,-.2000,-.177]), np.interp(x, [0,.028,.05], [2.002,1.9995,1.990])
            q.add(*sweep(catmull([(s*x,y,z),(s*x,y-.0015,z+h*.6),(s*x*1.02,y,z+h)], 7), [r,r*.92,r*.35], [r*.8,r*.7,r*.25], (0,-1,0), 10))
        for x, h, r in ((.011,.0065,.0042),(.022,.0070,.0044)):
            y, z = np.interp(x, [0,.028,.05], [-.2055,-.1970,-.174]), np.interp(x, [0,.028,.05], [2.0165,2.0135,2.002])
            q.add(*sweep(catmull([(s*x,y,z),(s*x,y,z-h*.6),(s*x,y,z-h)], 6), [r,r*.9,r*.3], [r*.8,r*.7,r*.2], (0,-1,0), 10))
    q.make('SK_Teeth', ['M_Ivory'], col='Orc_Body')

CLAW = np.array([(-1,-.35),(-.55,-.8),(.55,-.8),(1,-.35),(.86,.35),(.42,.90),(0,1.15),(-.42,.90),(-.86,.35)], float)
def build_hands():
    wipe('SK_Hand'); wipe('SK_Nails'); nq = Parts()
    for nm, fr in (('L', L_FRAME), ('R', R_FRAME)):
        s, nails = hand(*fr); W = fr[0]
        V, F = s.mesh(W-A(.24,.24,.32), W+A(.24,.24,.10), .0030)
        facet(obj('SK_Hand_'+nm, V, F, 'M_Skin', 'Orc_Body', skin_paint(s, .006), decimate=16000), 260, .75)
        for i, (c, u, r, o) in enumerate(nails):
            grip = fr[4] and i < 4; k = .42 if grip else 1.; v = unit(o-(o@u)*u); v = -v if grip else v                      # closed fingers: the back of the last bone looks at the palm side
            c = c+v*r*.42; pth = catmull([c-u*r*.7-v*r*.18, c+u*r*.45*k+v*r*.10, c+u*r*1.6*k, c+u*r*2.9*k-v*r*.75*k], 12)
            nq.add(*sweep(pth, [r*.60,r*.80,r*.58,r*.05], [r*.30,r*.46,r*.38,r*.05], v, 10, shape=CLAW))
    nq.make('SK_Nails', ['M_Nail'], col='Orc_Body')
