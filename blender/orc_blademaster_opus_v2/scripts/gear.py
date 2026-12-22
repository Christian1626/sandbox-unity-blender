"""Clothes, armour, beads."""
from lib import *
import body
from body import EL, WR

F_ = None
def fld():
    global F_
    if F_ is None: F_ = body.field()
    return F_
T_ = None
def trunk():
    """Torso without arms, used to lay straps."""
    global T_
    if T_ is None: T_ = body.torso(False)
    return T_
MIR = A(-1,1,1)
def mirror(V, F): return V*MIR, [f[::-1] for f in F]
def I(x, xs, ys): return np.interp(x, xs, ys)

ZZ, RX, RY = [.74,.78,.90,1.06,1.16,1.25], [.512,.495,.438,.352,.296,.262], [.345,.335,.308,.272,.248,.232]      # skirt cone: height, half axes
def within(V, cx, cy, rx, ry, k):
    """Pulls the points that stick out of an ellipse back onto it."""
    e = np.hypot((V[:,0]-cx)/rx, (V[:,1]-cy)/ry); f = 1+(1/np.maximum(e, 1)-1)*k; V[:,0] = cx+(V[:,0]-cx)*f; V[:,1] = cy+(V[:,1]-cy)*f; return V
# --------------------------------------------------------------- trousers
def build_pants():
    wipe('CL_Pants'); s = Sdf()
    s.ell((0,-.01,1.12), (.285,.235,.22), k=.05).cap((0,0,1.00), (0,0,.88), .17, .13, k=.06)
    s.cap((.15,-.005,1.05), (.325,-.02,.72), .185, .175, k=.06, sym=True)
    s.ell((.328,-.030,.665), (.196,.262,.135), rot(0,8,0), k=.05, sym=True)
    s.ell((.420,-.03,.650), (.108,.215,.098), k=.04, sym=True)
    s.cap((.350,-.01,.60), (.375,0,.50), .150, .135, k=.04, sym=True)
    G = [((.10,-.25,1.0),(.24,-.25,.86),(.42,-.22,.76),(.52,-.10,.70)), ((.14,-.25,.90),(.26,-.28,.76),(.40,-.25,.68),(.51,-.08,.64)),
         ((.20,-.26,.70),(.32,-.27,.63),(.45,-.18,.60),(.50,-.03,.60)), ((.16,-.22,.82),(.18,-.24,.70),(.24,-.22,.58)), ((.30,-.26,.74),(.29,-.25,.64),(.31,-.18,.555)),
         ((.40,-.22,.72),(.43,-.21,.64),(.42,-.15,.56)), ((.50,-.09,.90),(.52,.0,.74),(.52,.05,.62)), ((.45,.10,.92),(.50,.10,.74),(.46,.13,.60)),
         ((.14,.23,.98),(.26,.23,.82),(.44,.18,.72)), ((.16,.23,.84),(.28,.24,.70),(.42,.18,.62)), ((.30,.24,.74),(.32,.23,.64),(.34,.17,.555))]
    for i, g in enumerate(G): s.groove(g, .019, .034, sym=True)
    for g in (((.13,-.24,.97),(.27,-.27,.80),(.46,-.20,.73)), ((.17,-.27,.80),(.30,-.29,.70),(.47,-.20,.655)), ((.17,-.24,.71),(.27,-.27,.60),(.38,-.22,.56)),
              ((.40,-.24,.76),(.49,-.13,.68),(.52,.0,.655)), ((.33,-.27,.68),(.37,-.25,.60),(.40,-.19,.555)), ((.15,.23,.90),(.29,.25,.78),(.47,.16,.70)), ((.18,.24,.76),(.32,.25,.66),(.46,.16,.61))):
        c = catmull(g, 14)
        for _ in range(12): c = c-s.grad(c, .004)*np.clip(s.at(c)+.012, -.02, .02)[:,None]
        s.tube(c, [.010,.026,.010], k=.018, sym=True, n=14)
    V, F = s.mesh((-.62,-.36,.50), (.62,.34,1.30), .0075)
    z = V[:,2]; V = within(V, 0, -.022, I(z, ZZ, RX)-.016, I(z, ZZ, RY)-.016, smooth(.735, .80, z)); zk = [.50,.572,.590,.625,.70]; c = LEG(z)
    V = within(V, np.sign(V[:,0])*c[:,0], c[:,1], I(z, zk, [.146,.150,.168,.226,.45]), I(z, zk, [.160,.165,.192,.264,.45]), 1.)
    facet(planar(obj('CL_Pants', V, F, 'M_Pants', 'Orc_Clothes', decimate=26000), 460, .85), 460, .80, 1)

# --------------------------------------------------------------- legs and boots
LEG = lambda z: np.stack([I(z, [.05,.20,.45,.62], [.432,.430,.385,.352]), I(z, [.05,.20,.45,.62], [.03,.022,.004,-.010])], -1)
def S_leg(rx, ry, R0=.15, side=1):
    """s: arc length around the leg from the front towards the outside; t: height."""
    def S(s, z):
        a = s/R0; c = LEG(z); return np.stack([side*(c[:,0]+rx(z)*np.sin(a)), c[:,1]-ry(z)*np.cos(a), z], 1)
    return S
def ring(S, tf, w, h, n=72, R0=.15, off=0., mat=0, q=None, width_fn=None, turns=1.):
    """Flat strap around a wrap surface; tf(angle) gives its height."""
    a = np.linspace(0, 2*np.pi*turns, n, endpoint=turns != 1); W = bend(S); s = a*R0
    P = W(np.c_[s, tf(a), np.full(n, off+h*.6)]); C = np.stack([np.interp(tf(a), [0,3], [0,0])]*3, 1)
    up = unit(P-W(np.c_[s, tf(a), np.full(n, -.05)]))
    q.add(*sweep(P, w, h, up, closed=turns == 1, shape=STRAP), mat)

def build_legs():
    for p in ('CL_Shin','AR_Knee','CL_Wrap_Leg','AR_Boot','AR_Toes','AR_Ankle'): wipe(p)
    shin, wrap, knee, ank = Parts(), Parts(), Parts(), Parts()
    for sd in (1, -1):
        Sg = -sd if False else sd; sign = 1 if sd == 1 else -1
        rx = lambda z: I(z, [.15,.24,.45,.60], [.088,.092,.118,.135]); ry = lambda z: I(z, [.15,.24,.45,.60], [.092,.100,.128,.145])
        zs = np.linspace(.60,.12,34); c = LEG(zs)
        P = np.c_[sd*c[:,0], c[:,1], zs]; n = 40; a = np.arange(n)*2*np.pi/n
        V = np.concatenate([np.c_[P[i,0]+(rx(z)+.0035*np.sin(9*z*20+3*a))*np.sin(a), P[i,1]-(ry(z)+.0035*np.sin(7*z*20-2*a))*np.cos(a), np.full(n, z)] for i, z in enumerate(zs)])
        F = [(i*n+j, i*n+(j+1)%n, (i+1)*n+(j+1)%n, (i+1)*n+j) for i in range(33) for j in range(n)]; shin.add(V, F)
        S = S_leg(rx, ry, side=sd); B = lambda: None
        def strap(tf, w, h=.0065, off=0.):
            a = np.linspace(0, 2*np.pi, 72, endpoint=False); z = tf(a); c = LEG(z)
            r = np.stack([(rx(z)+off+h)*np.sin(a), -(ry(z)+off+h)*np.cos(a)], 1)
            P = np.c_[sd*(c[:,0]+r[:,0]), c[:,1]+r[:,1], z]; up = np.c_[sd*np.sin(a), -np.cos(a), 0*a]
            wrap.add(*sweep(P, w, h, up, closed=True, shape=STRAP))
        strap(lambda a: .352+.088*np.sin(a), .0165, off=.004); strap(lambda a: .352-.088*np.sin(a), .0165)
        strap(lambda a: .455+.010*np.sin(a+1), .019, off=.001); strap(lambda a: .252+.006*np.sin(a+2), .018, off=.003); strap(lambda a: .272-.010*np.sin(a), .013)
        a = np.linspace(0, 2*np.pi, 72, endpoint=False)
        for z0, r, w in ((.590,.006,.021),(.603,.0185,.012)):
            z = z0+.006*np.sin(2*a+.5); c = LEG(z); P = np.c_[sd*(c[:,0]+(.168+r)*np.sin(a)), c[:,1]-(.191+r)*np.cos(a), z]; wrap.add(*sweep(P, w, .0065, np.c_[sd*np.sin(a), -np.cos(a), 0*a], closed=True, shape=STRAP))
        # flared knee plates
        kx = lambda z: I(z, [.36,.42,.60,.64], [.188,.178,.155,.148]); ky = lambda z: I(z, [.36,.42,.60,.64], [.200,.190,.170,.160])
        W = bend(S_leg(kx, ky, side=sd), sign); R0 = .15; D = lambda *q: [(math.radians(a)*R0, z) for a, z in q]
        pl = [(D((-128,.572),(-60,.576),(-22,.584),(22,.574),(34,.572),(30,.500),(37,.436),(5,.424),(-24,.398),(-52,.408),(-80,.420),(-118,.428),(-126,.50)), .002, .030),
              (D((27,.560),(70,.584),(118,.588),(146,.580),(152,.52),(146,.428),(112,.420),(96,.432),(88,.414),(60,.422),(36,.456),(40,.52)), -.010, .016),
              (D((138,.574),(185,.580),(225,.576),(240,.572),(238,.50),(236,.424),(205,.410),(188,.426),(176,.412),(140,.420),(145,.5)), .002, .027)]
        for p, h0, h1 in pl:
            V, F = plate(p, h0, h1, .0075, (.025,.05)); knee.add(W(V), F)
            for (u, v) in inset(p, .022)[1][1::3]:
                q = W(np.array([(u, v, h1), (u, v, h1+.02)])); knee.add(*rivet(q[0], q[1]-q[0], .0090), 1)
        # ankle collars
        for z0, z1, r, h in ((.178,.224,.010,.012),):
            ax = lambda z: rx(z)+r; ay = lambda z: ry(z)+r; W = bend(S_leg(ax, ay, side=sd), sign)
            V, F = plate(D((-179,z0),(-90,z0-.004),(0,z0-.010),(90,z0),(179,z0),(179,z1),(60,z1+.006),(0,z1-.004),(-70,z1+.004),(-179,z1)), 0, h, .003, (.02,.05)); ank.add(W(V), F)
            for t in (-40, 35, 130):
                q = W(np.array([(math.radians(t)*R0, .200, h), (math.radians(t)*R0, .200, h+.02)])); ank.add(*rivet(q[0], q[1]-q[0], .007), 1)
    shin.make('CL_Shins', ['M_Boot'], col='Orc_Clothes'); wrap.make('CL_Wrap_Legs', ['M_Red'], col='Orc_Clothes')
    knee.make('AR_Knee', ['M_Tan','M_SteelDark'], col='Orc_Armor')
    # boots
    boot, toes, strapq = Sdf(), Sdf(), Parts(); yaw = 20
    R = rot(0,0,yaw); C = A(.428,.012,0); L = lambda x, y, z: C+R@A(x,y,z)     # x outwards, -y towards the toes
    flat = lambda x, y, z: -z
    for sd in (1, -1):
        m = A(sd,1,1); RR = R if sd == 1 else np.diag([-1,1,1])@R@np.diag([-1,1,1])
        boot.cap(L(0,0,.26)*m, L(0,.005,.09)*m, .084, .088, k=.03).ell(L(0,.055,.055)*m, (.086,.090,.085), RR, k=.03)
        boot.box(L(.004,-.11,.050)*m, (.094,.135,.050), RR, r=.045, k=.05).cap(L(0,-.02,.135)*m, L(.004,-.16,.075)*m, .072, .062, k=.04)
        for x, w, ln, h in ((-.066,.039,.105,.064),(.006,.034,.110,.061),(.064,.029,.095,.055),(.110,.022,.075,.046)):
            r2 = rot(0,0,yaw+x*90); r2 = r2 if sd == 1 else np.diag([-1,1,1])@r2@np.diag([-1,1,1])
            toes.box(L(x,-.262+.9*abs(x+.01)*.55,h*.88)*m, (w*.94,ln*.62,h), r2, r=.018, k=.0015)
            y = -.262+.9*abs(x+.01)*.55
            toes.ell(L(x,y+ln*.10,h*1.55)*m, (w*.88,ln*.30,h*.50), r2, k=.012).ell(L(x,y-ln*.52,h*.95)*m, (w*.80,ln*.26,h*.72), r2, k=.010)             # knuckle, tip
            toes.box(L(x,y-ln*.24,h*2.02)*m, (w*1.25,ln*.16,h*.38), r2@rot(10,0,0), r=.010, k=.016, mode='sub')                                         # hollow between them
        toes.box(L(0,.085,.055)*m, (.092,.070,.062), RR, r=.04, k=.01)
    for s in (boot, toes): s.fn(flat, (-1,-1,-1), (1,1,1), .012, 'and')
    b = dict(lo=(-.68,-.40,-.02), hi=(.68,.24,.30))
    V, F = boot.mesh(b['lo'], b['hi'], .006); facet(obj('AR_Boots', V, F, 'M_Boot', 'Orc_Armor', decimate=12000), 300, .8)
    V, F = toes.mesh(b['lo'], b['hi'], .005); facet(obj('AR_Toes', V, F, 'M_Toe', 'Orc_Armor', decimate=14000), 420, .8)
    for sd in (1, -1):
        for pts, w in (([(-.112,-.05,.010),(-.085,-.075,.110),(0,-.075,.165),(.080,-.055,.120),(.112,-.02,.010)], .023),
                       ([(-.108,.03,.030),(-.085,-.02,.120),(0,-.045,.190),(.070,.00,.165),(.098,.06,.120)], .021)):
            c = catmull([L(*p)*A(sd,1,1) for p in pts], 40)
            for _ in range(12): c = c-boot.grad(c)*np.clip(np.minimum(boot.at(c), toes.at(c))-.004, -.02, .02)[:,None]
            c[:,2] = np.maximum(c[:,2], .012+w*.35); ank.add(*sweep(c, w, .010, boot.grad(c), shape=STRAP), 0)
    ank.make('AR_Ankles', ['M_Tan','M_Gold'], col='Orc_Armor')

# --------------------------------------------------------------- waist: belt, sash, skirt
def S_oval(rx, ry, cy, R0):
    def S(s, z):
        a = s/R0; return np.stack([rx(z)*np.sin(a), cy-ry(z)*np.cos(a), z], 1)
    return S
def deg(R0, *q): return [(math.radians(a)*R0, z) for a, z in q]

def build_waist():
    for p in ('AR_Belt','CL_Sash','AR_Skirt','CL_Knot'): wipe(p)
    R0 = .26; q = Parts()
    W = bend(S_oval(lambda z: I(z, [1.32,1.38,1.47,1.52], [.243,.246,.279,.300]), lambda z: I(z, [1.32,1.38,1.47,1.52], [.246,.250,.282,.300]), -.014, R0))
    ga, gz = np.radians(np.arange(-200, 201, 5.)), np.linspace(1.30, 1.53, 13); dr = np.c_[np.sin(ga), -np.cos(ga), 0*ga]; T0 = []
    for z in gz:
        o = A(0,-.014,z); r = np.linalg.norm(trunk().ray(o, dr, .55, .009)-o, axis=1); m = r.copy()
        for _ in range(6): m = np.convolve(np.pad(m, 1, 'edge'), [.25,.5,.25], 'valid')
        f = np.hypot(I(z, [1.32,1.38,1.47,1.52], [.243,.246,.279,.300])*np.sin(ga), I(z, [1.32,1.38,1.47,1.52], [.246,.250,.282,.300])*np.cos(ga)); T0.append(np.minimum(np.maximum(m, r), f))
    T0 = np.array(T0)
    def tight(s, z):
        a = s/R0; i = np.clip((a-ga[0])/(ga[1]-ga[0]), 0, len(ga)-1.001); j = np.clip((z-gz[0])/(gz[1]-gz[0]), 0, len(gz)-1.001); i0, j0 = i.astype(int), j.astype(int); u, v = i-i0, j-j0
        r = (T0[j0,i0]*(1-u)+T0[j0,i0+1]*u)*(1-v)+(T0[j0+1,i0]*(1-u)+T0[j0+1,i0+1]*u)*v; return np.stack([r*np.sin(a), -.014-r*np.cos(a), z], 1)
    W = bend(tight, 1, 4e-3)
    top = lambda a: 1.462+.040*math.exp(-(a/26)**2)+.010*math.cos(math.radians(a)*2)
    an = np.linspace(-182, 182, 49)
    V, F = plate(deg(R0, *[(a, 1.33) for a in an], *[(a, top(a)) for a in an[::-1]]), -.010, .004, 0, (.03,.05)); q.add(W(V), F)
    V, F = plate(deg(R0, *[(a, top(a)-.034) for a in an], *[(a, top(a)+.004) for a in an[::-1]]), -.014, .015, .004, (.03,.05)); q.add(W(V), F, 1)
    for a, w in ((-4,3.2),(-42,2.6),(38,2.6),(-88,2.6),(88,2.6),(-135,2.6),(135,2.6),(180,3.0)):
        V, F = plate(deg(R0, (a-w,1.33),(a+w,1.33),(a+w*1.25,top(a)-.022),(a-w*1.25,top(a)-.022)), -.004, .013, .003, (.03,.05)); q.add(W(V), F, 1)
    for a in (-28,-16,12,24,-60,60,-110,110,165,-165):
        p = W(np.array([(math.radians(a)*R0, top(a)-.052, .004),(math.radians(a)*R0, top(a)-.052, .03)])); q.add(*rivet(p[0], p[1]-p[0], .007), 2)
    q.make('AR_Belt', ['M_Leather','M_Tan','M_Gold'], col='Orc_Armor')
    # sash: overlapping folded wraps
    q = Parts(); n = 110; a = np.linspace(0, 2*np.pi, n, endpoint=False)
    k = np.linspace(-1, 1, 11); sec = np.vstack([np.c_[k, .72+.28*np.cos(k*4.6+.5)], [(1,-4),(-1,-4)]])[::-1]
    for z0, amp, ph, w, off, roll in ((1.348,.010,.4,.036,.004,-.22),(1.300,.014,2.2,.040,.014,.02),(1.256,.010,4.0,.034,.006,.24)):
        z = z0+amp*np.sin(a+ph)+.005*np.sin(3*a+ph*2); r = off+.004*np.sin(5*a+ph)
        rx, ry = I(z, [1.22,1.30,1.38], [.293,.280,.268])+r, I(z, [1.22,1.30,1.38], [.272,.264,.256])+r
        t = tight(np.where(a > np.pi, a-2*np.pi, a)*R0, z); t = np.hypot(t[:,0], t[:,1]+.014)+.017+off; k_ = np.minimum(1, t/np.hypot(rx*np.sin(a), ry*np.cos(a))); k_ = 1+(k_-1)*smooth(1.262, 1.325, z); rx, ry = rx*k_, ry*k_        # stays on the belt
        P = np.c_[rx*np.sin(a), -.010-ry*np.cos(a), z]; q.add(*sweep(P, w, .017, np.c_[np.sin(a), -np.cos(a), 0*a], closed=True, roll=roll, shape=sec))
    q.make('CL_Sash', ['M_Red'], col='Orc_Clothes', angle=60)
    # knot
    s = Sdf(); s.ell((.012,-.318,1.322), (.066,.056,.062), rot(0,18,0), k=.012)
    s.tube([(.075,-.285,1.372),(.040,-.350,1.350),(-.020,-.362,1.300),(-.060,-.310,1.262)], [.024,.034,.034,.026], k=.008, flat=.7, nrm=(0,-1,.2))
    s.tube([(-.02,-.31,1.315),(-.090,-.335,1.290),(-.142,-.318,1.225),(-.110,-.305,1.215),(-.03,-.31,1.29)], [.026,.036,.028,.022,.020], k=.008, flat=.62, nrm=(0,-1,0))
    s.tube([(.03,-.31,1.315),(.105,-.335,1.292),(.160,-.318,1.222),(.125,-.305,1.212),(.05,-.31,1.29)], [.026,.036,.028,.022,.020], k=.008, flat=.62, nrm=(0,-1,0))
    for g in (((.060,-.36,1.375),(.020,-.38,1.335),(-.035,-.37,1.285)), ((.040,-.36,1.385),(-.005,-.38,1.345),(-.055,-.36,1.30)), ((.075,-.35,1.355),(.045,-.37,1.31),(.0,-.37,1.265)),
              ((-.05,-.36,1.315),(-.10,-.36,1.285),(-.135,-.34,1.235)), ((-.05,-.36,1.29),(-.085,-.36,1.262),(-.115,-.34,1.225)), ((.07,-.36,1.315),(.115,-.36,1.285),(.150,-.34,1.235)), ((.065,-.36,1.29),(.10,-.36,1.262),(.13,-.34,1.225))):
        s.groove(g, .0035, .012)
    V, F = s.mesh((-.20,-.42,1.17), (.22,-.22,1.42), .0035); facet(obj('CL_Knot', V, F, 'M_Red', 'Orc_Clothes', decimate=12000), 900, .5)
    # skirt plates
    q = Parts(); R0 = .40
    def S(dr, zt=9., fl=0.): e = lambda z: dr+fl*np.maximum(zt-z, 0); return bend(S_oval(lambda z: I(z, ZZ, RX)+e(z), lambda z: I(z, ZZ, RY)+e(z), -.022, R0))      # fl: the hem stands off the row below
    mi = []
    def put(W, p, h0, h1, body_, tr, tw, sd, skip=(), rv=()):
        for (V, F), m in ((plate(p, h0, h1, .003, (.035,.04)), body_), (trim(p, tw, h0-.003, h1+.007, .004, (.035,.04), skip), tr)):
            V = W(V); V, F = (V, F) if sd == 1 else mirror(V, F); q.add(V, F, m)
        ins = inset(p, tw*.5)[1]
        for i in rv:
            u, v = ins[i]; g = W(np.array([(u, v, h1+.006),(u, v, h1+.03)])); V, F = rivet(g[0], g[1]-g[0], .0085); q.add(*((V, F) if sd == 1 else mirror(V, F)), 4)
    D = lambda *p: ccw(deg(R0, *p))
    for sd in (1, -1):
        j = .004*sd
        put(S(.000), D((92,1.06),(153,1.06),(151,.86),(149,.800),(145,.793),(144,.765),(128,.770),(126,.790),(112,.784),(108,.800),(104,.783),(90,.780)), -.004, .008, 0, 1, .032, sd, (), (2,5,11))
        put(S(.010), D((33,1.06),(97,1.06),(97,.790),(93,.768),(74,.766),(70,.784),(65,.765),(46,.762),(37.5,.755),(38,.800),(34.5,.812),(33,.95)), -.004, .008, 0, 1, .034, sd, (), (2,4,7,11))
        n0 = q.n; put(S(.021, 1.14, .09), D((90,1.14),(152,1.14),(150,.930),(146,.900),(129,.905),(126,.925),(91,.912)), -.004, .008, 0, 1, .030, sd, (), (2,3,6))
        put(S(.031, 1.14, .09), D((34,1.14),(95,1.14),(96,.915),(73,.905),(70,.926),(66,.908),(49,.898),(42,.903),(41,.932),(35.5,.944)), -.004, .008, 0, 1, .032, sd, (), (2,3,6,9))
        mi.append((n0, q.n)); put(S(.047, 1.18, .20), D((88,1.20),(149,1.20),(147,1.085),(143,1.045),(118,1.055),(86,1.048)), -.004, .008, 2, 3, .024, sd, (), (2,3,5))
        put(S(.056, 1.18, .20), D((34,1.20),(94,1.20),(95,1.050),(70,1.040),(52,1.052),(43,1.030),(37,1.068)), -.004, .008, 2, 3, .026, sd, (), (2,4,6))
        put(S(.073), D((27,1.255),(150,1.255),(148,1.165),(90,1.150),(34,1.160)), -.070, .008, 0, 5, .020, sd, (), (2,3,4))
    # back strip under the sash
    V, F = plate(D((146,1.25),(214,1.25),(214,1.165),(146,1.165)), 0, .012, .003, (.035,.04)); q.add(S(.03)(V), F, 0)
    V, F = plate(D((146,1.185),(214,1.185),(214,1.155),(146,1.155)), 0, .022, .003, (.035,.04)); q.add(S(.03)(V), F, 1)
    ob = q.make('AR_Skirt', ['M_Plate','M_Bronze','M_SteelDark','M_Steel','M_Gold','M_Tan'], col='Orc_Armor'); f = np.zeros(len(ob.data.vertices), np.float32)
    for a, b in mi: f[a:b] = 1
    ob.data.attributes.new('milieu', 'FLOAT', 'POINT').data.foreach_set('value', f)          # middle row: follows half of each bone (modele.py)

# --------------------------------------------------------------- hanging cloth
def cloth(name, poly, y0, folds, mat, thick=.004, front=True, col='Orc_Clothes', q=None, m=0, curl=3.2):
    """Hanging panel. folds: (frequency, amplitude, phase, slant) list growing towards the hem."""
    ztop = max(p[1] for p in poly); zb = min(p[1] for p in poly)
    xm = .5*(min(p[0] for p in poly)+max(p[0] for p in poly))
    def S(x, z):
        t = np.clip((ztop-z)/(ztop-zb), 0, 1.1); y = y0(z)+curl*(x-xm)**2*(1 if front else -1) if curl else y0(x, z)
        for f, a, ph, sl in folds: y = y+a*(.25+.75*t)*np.sin(f*x+ph+sl*z)
        return np.stack([x, y, z], 1)
    V, F = plate(poly, 0, thick, .0008, (.0125,.025), 1); P = bend(S, 1 if not front else 1)(V)
    if q is not None: q.add(P, F, m); return
    return obj(name, P, F, mat, col, angle=50), V

def build_cloth():
    for p in ('CL_Tail','CL_Banner','CL_Back','CL_Under'): wipe(p)
    r = np.random.default_rng(11)
    yf = lambda z: I(z, [.33,.60,.85,1.05,1.20,1.32], [-.330,-.352,-.368,-.362,-.338,-.300])
    # torn sash ends over the banner
    p = [(-.052,1.27),(-.075,1.12),(-.105,1.00),(-.138,.90),(-.152,.845),(-.122,.858),(-.108,.822),(-.080,.848),(-.062,.815),(-.030,.862),(-.010,.835),(.020,.872),(.050,.850),(.085,.862),(.118,.835),(.158,.838),(.150,.92),(.120,1.05),(.092,1.16),(.078,1.27)]
    cloth('CL_Tails', p, lambda z: yf(z)-.028, [(44,.017,.6,6),(90,.005,1,-9)], 'M_Red')
    p2 = [(-.02,1.27),(-.045,1.10),(-.060,.985),(-.030,1.002),(.0,.965),(.030,.990),(.062,.950),(.090,.975),(.085,1.12),(.070,1.27)]
    cloth('CL_Tails2', p2, lambda z: yf(z)-.046, [(52,.013,2.2,5)], 'M_Red')
    # cream backing, red banner, dark cloth
    pc = [(-.108,1.20),(-.114,.90),(-.120,.60),(-.128,.492),(-.108,.480),(-.092,.522),(-.070,.545),(-.030,.548),(.010,.538),(.060,.552),(.100,.545),(.138,.560),(.172,.505),(.186,.600),(.180,.90),(.150,1.20)]
    cloth('CL_Banner_Lining', pc, yf, [(26,.016,.4,3)], 'M_Cream')
    pr = [(-.080,1.19),(-.084,.90),(-.088,.625),(-.080,.572),(-.052,.590),(-.030,.572),(.004,.588),(.040,.570),(.080,.592),(.104,.576),(.150,.598),(.152,.90),(.128,1.19)]
    ob, V = cloth('CL_Banner', pr, lambda z: yf(z)-.007, [(26,.016,.4,3)], 'M_Banner')
    uv = ob.data.uv_layers.new(name='UV'); li = np.empty(len(ob.data.loops), np.int32); ob.data.loops.foreach_get('vertex_index', li)
    u = np.c_[(V[li,0]+.10)/.27, (V[li,1]-.55)/.70]; uv.data.foreach_set('uv', u.astype(np.float32).ravel())
    pd = [(-.095,1.10),(-.095,.60),(-.080,.485),(-.062,.505),(-.048,.468),(-.020,.480),(-.004,.455),(.012,.470),(.026,.405),(.058,.350),(.070,.420),(.092,.440),(.104,.482),(.128,.462),(.142,.505),(.172,.488),(.182,.60),(.182,1.10)]
    cloth('CL_Under', pd, lambda z: yf(z)+.030, [(38,.017,2,4)], 'M_RedDark')
    # back panel
    def yb(d):                                                                    # hangs on the skirt cone, between the two halves of the plates
        return lambda x, z: (lambda e: -.022+(I(z, ZZ, RY)+e)*np.sqrt(np.clip(1-(x/(I(z, ZZ, RX)+e))**2, .05, 1)))(I(z, [.60,1.00,1.10,1.20], [.022,.026,.052,.072])+d)
    h = jag((.200,.650), (-.200,.640), 11, .022, r); h[6:8,1] -= .085; h[8,1] -= .10
    p = [(.128,1.200),(.158,.95),(.186,.80)]+[tuple(x) for x in h]+[(-.186,.80),(-.158,.95),(-.128,1.200)]
    cloth('CL_Back', p, yb(0), [(40,.016,.3,3),(75,.005,1.4,-6)], 'M_Red', front=False, curl=0)
    p = [(.10,1.10),(.12,.70),(.13,.56),(.09,.535),(.06,.505),(.02,.53),(-.01,.47),(-.05,.36),(-.07,.44),(-.11,.42),(-.13,.52),(-.14,.75),(-.12,1.10)]
    cloth('CL_Back_Under', p, yb(-.034), [(40,.012,1,3)], 'M_RedDark', front=False, curl=0)

# --------------------------------------------------------------- chest leather
def on_body(P, O, off):
    D = unit(P-O); return trunk().ray(O, D, .55, off)
def band(q, pts, wid, mats, tw, O, off=.004, th=.012, n=60, rv=0, trims=True, taper=None):
    """Strap laid over the body along 3D way-points."""
    O = A(*O); c = on_body(catmull(pts, n), O, off)
    for _ in range(3): c[1:-1] = (c[:-2]+2*c[1:-1]+c[2:])/4
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; T = unit(np.gradient(c, axis=0)); N = trunk().grad(c, .02)
    for _ in range(4): N[1:-1] = unit(N[:-2]+2*N[1:-1]+N[2:])
    B = unit(np.cross(T, N))
    K = 13; ws = np.linspace(-wid*1.05, wid*1.05, K)
    G = np.stack([on_body(c+B*w, O, off) for w in ws], 1)                    # n x K x 3
    for _ in range(3): G[1:-1] = (G[:-2]+2*G[1:-1]+G[2:])/4; G[:,1:-1] = (G[:,:-2]+2*G[:,1:-1]+G[:,2:])/4
    nr = unit(np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)))
    if (nr[n//2,K//2]@N[n//2]) < 0: nr = -nr
    def W(v):
        i = np.interp(v[:,0], L, np.arange(n)); j = np.clip((v[:,1]-ws[0])/(ws[1]-ws[0]), 0, K-1.001)
        i0, j0 = np.minimum(i.astype(int), n-2), j.astype(int); a, b = (i-i0)[:,None], (j-j0)[:,None]
        f = lambda X: (X[i0,j0]*(1-a)+X[i0+1,j0]*a)*(1-b)+(X[i0,j0+1]*(1-a)+X[i0+1,j0+1]*a)*b
        return f(G)+f(nr)*v[:,2:3]
    p = [(0,-wid),(L[-1],-wid),(L[-1],wid),(0,wid)]
    V, F = plate(p, -.004, th, .002, (.02,.02)); q.add(W(V), F, mats[0])
    if trims:
        for a, b in ((-wid,-wid+tw),(wid-tw,wid)):
            V, F = plate([(0,a),(L[-1],a),(L[-1],b),(0,b)], -.004, th+.008, .004, (.02,.02)); q.add(W(V), F, mats[1])
    for k in range(rv):
        s = L[-1]*(k+.5)/rv
        for w in ((-wid+tw*1.6, wid-tw*1.6) if trims else (0,)):
            g = W(np.array([(s,w,th),(s,w,th+.03)])); q.add(*rivet(g[0], g[1]-g[0], .0075), mats[2])
    return W, L[-1]

def build_chest():
    wipe('AR_Chest'); q = Parts()
    pts = [(.075,-.20,1.385),(-.015,-.24,1.53),(-.135,-.25,1.68),(-.255,-.17,1.80),(-.292,-.01,1.89),(-.240,.17,1.80),(-.115,.25,1.66),(.035,.24,1.53),(.165,.17,1.40)]
    W, L = band(q, pts, .112, (0,1,2), .030, (-.06,.03,1.52), rv=11)
    # stitched seams and a buckled cross strap
    for s in (.20,.345,.60,.78):
        V, F = plate([(s*L-.004,-.08),(s*L+.004,-.08),(s*L+.004,.08),(s*L-.004,.08)], .010, .017, .002, (.02,.02)); q.add(W(V), F, 3)
    s = .235*L; V, F = plate([(s-.019,-.105),(s+.019,-.105),(s+.019,.100),(s-.019,.100)], .012, .024, .003, (.02,.02)); q.add(W(V), F, 3)
    V, F = trim([(s-.028,-.030),(s+.028,-.030),(s+.028,.024),(s-.028,.024)], .010, .020, .034, .003, (.02,.02)); q.add(W(V), F, 2)
    band(q, [(.155,.16,1.86),(.075,.24,1.75),(-.06,.26,1.63),(-.17,.20,1.51),(-.22,.13,1.40)], .040, (3,3,2), .01, (0,.03,1.55), off=.022, th=.010, rv=5, trims=False)
    band(q, [(.08,.17,1.535),(.0,.24,1.535),(-.20,.19,1.535)], .050, (0,1,2), .01, (0,.03,1.48), off=-.002, th=.006, trims=False)
    q.make('AR_Chest', ['M_Leather','M_Tan','M_Gold','M_LeatherWarm'], col='Orc_Armor')

# --------------------------------------------------------------- shoulder guard (character's right)
def build_pauldron():
    wipe('AR_Pauldron'); q = Parts()
    P0, P1 = A(-.232,.045,1.805), A(-.610,.045,1.610); d = unit(P1-P0); LN = np.linalg.norm(P1-P0); up = unit(A(-.16,0,1))
    def shell(dr):
        def S(s, t):                                                          # s: arc from the crest towards the front, t: outwards
            u = t/LN; a = s/.20; kn = np.radians([-184,-138,-92,-34,34,92,138,184]); R = 1.055*(.196-.018*u-.050*np.clip(u-.45,0,2)**2+dr)
            return P0+d*t[:,None]-A(-.15,0,1)*(1.7*np.maximum(t-.24,0)**2)[:,None]+up*(R*np.interp(a, kn, np.cos(kn)))[:,None]+A(0,-1,0)*(R*1.02*np.interp(a, kn, np.sin(kn)))[:,None]
        S0 = S(np.zeros(1), np.full(1,.1)); W = bend(S, 1)
        return W if (W(np.array([[0,.1,.05]]))-S0)[0]@up > 0 else bend(S, -1)
    D = lambda *p: ccw([(math.radians(a)*.20, t) for a, t in p]); W = shell(0)
    out = D((-88,.015),(-40,-.004),(0,-.012),(40,-.004),(88,.015),(112,.200),(92,.375),(46,.462),(0,.482),(-46,.462),(-92,.375),(-112,.200))
    V, F = plate(out, -.004, .010, .002, (.02,.03)); q.add(W(V), F, 0)
    # three lacquered boards with worn joints
    for a, b in ((.052,.172),(.179,.300),(.307,.430)):
        lim = lambda t: min(100, 78+t*110) if t < .200 else 100-(t-.200)*170
        n = 17; ch = lambda i, s: (.0035*math.sin(i*2.1+s)+(.013 if (i*7+s) % 11 == 3 else 0))*(0 < i < n-1)                         # splintered joints
        A_ = [(lim(a)*(1-2*i/(n-1)), a+ch(i, int(a*90))) for i in range(n)]; B_ = [(lim(b)*(1-2*i/(n-1)), b-ch(i, int(b*70))) for i in range(n)]
        V, F = plate(D(*A_, *B_[::-1]), .006, .021, .005, (.02,.03)); q.add(W(V), F, 0)
    V, F = trim(out, .058, -.014, .044, .012, (.02,.03)); q.add(W(V), F, 1)
    # raised collar on the neck side
    V, F = plate(D(*[(a, -.022+.010*abs(a)/88) for a in np.linspace(-92,92,15)], *[(a, .026+.012*abs(a)/88) for a in np.linspace(92,-92,15)]), -.010, .066, .010, (.02,.03)); q.add(W(V), F, 1)
    for a, t, r, h, sp in ((8,.170,.062,.066,.4),(50,.120,.044,.052,.2),(60,.290,.040,.046,.5),(10,.365,.046,.052,.3),(-48,.125,.046,.054,.2),(-58,.290,.040,.046,.6)):
        g = W(np.array([(math.radians(a)*.20, t, .016),(math.radians(a)*.20, t, .05)])); q.add(*stud(g[0], g[1]-g[0], r, h, (0,-1,.2), sp), 2)
    for a, t in ((102,.200),(-102,.200),(88,.345),(-88,.345),(44,.438),(0,.458),(-44,.438),(88,.06),(-88,.06)):
        g = W(np.array([(math.radians(a)*.20, t, .038),(math.radians(a)*.20, t, .07)])); q.add(*rivet(g[0], g[1]-g[0], .008), 3)
    # leather flaps under the guard
    W2 = shell(-.030)
    for p in (D((52,.09),(122,.09),(150,.16),(132,.225),(152,.290),(120,.345),(52,.345)), D((-52,.09),(-122,.09),(-150,.16),(-132,.225),(-152,.290),(-120,.345),(-52,.345))):
        V, F = plate(p, -.006, .006, .002, (.02,.03)); q.add(W2(V), F, 4)
        V, F = trim(p, .026, -.009, .012, .004, (.02,.03)); q.add(W2(V), F, 5)
    q.make('AR_Pauldron', ['M_Lacquer','M_Steel','M_Steel','M_SteelDark','M_Leather','M_Bronze'], col='Orc_Armor')

# --------------------------------------------------------------- bracers
def build_bracers():
    wipe('AR_Bracer'); wipe('CL_Wrap_Arm'); q, wq = Parts(), Parts()
    ax = unit(WR-EL); o = A(1,0,0); o = unit(o-(o@ax)*ax); v = np.cross(ax, o); v = v if v[1] < 0 else -v    # o outwards, v forwards
    R0 = .12
    def S(rf, out=0., pli=0.):
        def f(s, t):
            a = s/R0; r = rf(t)+pli*(np.sin(9*a+22*t)+.6*np.sin(17*a-31*t+1)); return EL+ax*t[:,None]+o*(r*np.cos(a)+out)[:,None]+v*(r*np.sin(a))[:,None]
        W = bend(f, 1, 2e-3); e = (W(np.array([[0,.1,.05]]))-f(np.zeros(1), np.full(1,.1)))[0]@o
        return W if e > 0 else bend(f, -1)
    def add(Q, V, F, m, sd): V, F = (V, F) if sd == 1 else mirror(V, F); Q.add(V, F, m)
    D = lambda *p: ccw([(math.radians(a)*R0, t) for a, t in p])
    sl = lambda t: I(t, [-.02,.08,.20,.34,.40], [.106,.108,.098,.080,.070])
    for sd in (1, -1):
        W = S(sl, .012)
        V, F = plate(D(*[(a,.01) for a in np.linspace(-179.9,179.9,25)], *[(a,.375) for a in np.linspace(179.9,-179.9,25)]), -.012, 0, 0, (.02,.03)); add(q, W(V), F, 0, sd)
        # red bindings
        a = np.linspace(0, 2*np.pi, 60, endpoint=False)
        for tf, w, h in ((lambda a: .150+.030*np.sin(a),.014,.006),(lambda a: .165-.034*np.sin(a),.014,.0145),(lambda a: .235+.022*np.sin(a+1),.015,.007),(lambda a: .305+.010*np.sin(a),.018,.006),(lambda a: .285-.020*np.sin(a+.6),.014,.0145),(lambda a: .362+.006*np.sin(a+2),.017,.012),(lambda a: .382-.005*np.sin(a+1),.015,.017)):
            P = W(np.c_[a*R0, tf(a), np.full(60,h)]); U = unit(P-W(np.c_[a*R0, tf(a), np.full(60,-.03)])); add(wq, *sweep(P, w, .0065, U, closed=True, shape=STRAP), 0, sd)
        # folded hide cuff
        C = S(lambda t: I(t, [-.05,0,.06,.12], [.146,.138,.121,.111]), .010, .0032); an = np.linspace(-179.9,179.9,33); hem = .085+.012*np.sin(np.radians(an)*3+1)
        V, F = plate(D(*[(x, -.030+.012*math.sin(math.radians(x)*2)) for x in an], *[(x, h) for x, h in zip(an[::-1], hem[::-1])]), -.012, .006, .004, (.02,.03)); add(q, C(V), F, 1, sd)
        # armour shell: red panels in a steel frame
        P_ = S(lambda t: I(t, [-.10,.0,.05,.10,.28,.36,.44], [.166,.156,.148,.134,.109,.101,.090]), .010)
        for (p, m, h0, h1, tw, tm, th, sk) in (
            (D((-72,.075),(72,.075),(66,.270),(-66,.270)), 2, 0, .010, .022, 3, .022, ()),
            (D((-60,.312),(60,.312),(52,.385),(26,.432),(-26,.432),(-52,.385)), 2, 0, .010, .016, 3, .018, ())):
            V, F = plate(p, h0, h1, .003, (.02,.03)); add(q, P_(V), F, m, sd); V, F = trim(p, tw, -.026, th, .004, (.02,.03), sk); add(q, P_(V), F, tm, sd)
        for x in (-22, 22):
            V, F = plate(D((x-5,.07),(x+5,.07),(x+5,.275),(x-5,.275)), .004, .022, .004, (.02,.03)); add(q, P_(V), F, 3, sd)
        V, F = plate(D((-74,.165),(74,.165),(74,.188),(-74,.188)), .004, .026, .004, (.02,.03)); add(q, P_(V), F, 5, sd)
        V, F = plate(D((-84,.266),(84,.266),(84,.314),(40,.322),(0,.330),(-40,.322),(-84,.314)), -.026, .032, .008, (.02,.03)); add(q, P_(V), F, 3, sd)
        V, F = plate(D((-88,.030),(-40,.034),(40,.034),(88,.030),(86,.090),(-86,.090)), -.016, .034, .008, (.02,.03)); add(q, P_(V), F, 3, sd)
        # horned crest above the elbow
        p = D((-46,.045),(46,.045),(44,.0),(30,-.018),(17,-.075),(-17,-.075),(-30,-.018),(-44,.0))
        V, F = plate(p, -.006, .008, .003, (.02,.03)); add(q, P_(V), F, 4, sd); V, F = trim(p, .016, -.010, .018, .004, (.02,.03)); add(q, P_(V), F, 3, sd)
        for x, t, h in ((-76,.060,.032),(76,.060,.032),(0,.060,.034),(-74,.290,.03),(74,.290,.03),(0,.296,.032),(-44,.110,.01),(44,.110,.01),(-42,.235,.01),(42,.235,.01),(0,.12,.01),(0,.235,.01)):
            g = P_(np.array([(math.radians(x)*R0, t, h),(math.radians(x)*R0, t, h+.02)])); V, F = rivet(g[0], g[1]-g[0], .008); add(q, V, F, 5 if h < .02 else 4, sd)
    q.make('AR_Bracers', ['M_Leather','M_Hide','M_Lacquer','M_Steel','M_SteelDark','M_Bronze'], col='Orc_Armor'); wq.make('CL_Wrap_Arms', ['M_Red'], col='Orc_Clothes')

# --------------------------------------------------------------- beads
def build_beads():
    wipe('AC_Beads'); wipe('AC_Earrings'); q = Parts(); r = .056
    loop = [(-.010,-.30,1.640),(.062,-.30,1.690),(.125,-.27,1.765),(.172,-.19,1.835),(.200,-.085,1.880),(.200,.030,1.895),(.165,.130,1.905),(.088,.180,1.920),(-.010,.190,1.925),(-.105,.170,1.920),
            (-.175,.105,1.905),(-.205,.0,1.890),(-.205,-.105,1.848),(-.165,-.20,1.790),(-.097,-.27,1.710)]
    c = catmull(loop+loop[:1], 400); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; f = fld()
    from mathutils.bvhtree import BVHTree
    me = bpy.data.objects['AR_Chest'].data; me.calc_loop_triangles(); bv = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [t.vertices[:] for t in me.loop_triangles])
    def loin(P): return np.minimum(f.at(P), [bv.find_nearest(p)[3] for p in P])                   # clearance to the skin and to the chest leather
    def pousser(P, k=np.array([1,1,.35])): return P-f.grad(P, .01)*np.clip(loin(P)-(r+.004), -.02, .008)[:,None]*k
    for i in range(30):
        c = pousser(c)
        if i < 26: c = c*.6+.2*(np.roll(c, 1, 0)+np.roll(c, -1, 0))
    c = np.stack([np.interp(np.linspace(0, len(c), 4000, endpoint=False), np.arange(len(c)+1), np.r_[c[:,k], c[0,k]]) for k in range(3)], 1); n = int(np.linalg.norm(np.diff(c, axis=0), axis=1).sum()/(2*r*1.12))
    def poser(l):                                                                                 # equal gaps between centres, in straight line: no more heap on the shoulder
        i, L = 0, [0]
        for _ in range(n):
            m = np.where(np.linalg.norm(c[(i+np.arange(1, 900)) % 4000]-c[i % 4000], axis=1) >= l)[0]; i += int(m[0])+1 if len(m) else 900; L.append(i)
        return L
    lo, hi = r*1.4, r*3.4
    for _ in range(24): m = (lo+hi)/2; lo, hi = (lo, m) if poser(m)[-1] > 4000 else (m, hi)
    idx = poser(lo); Q = np.array([c[i % 4000] for i in idx[:-1]]); d = np.linalg.norm(Q[:,None]-Q[None], axis=2)+np.eye(n); assert d.min() > 2*r*1.02, d.min(); print('beads', n, 'gap mm %.1f' % ((lo-2*r)*1000)); at = lambda i: c[int(i) % 4000]
    ex = np.array([A(.140,.225,1.850), A(.085,.255,1.755)])
    for _ in range(20): ex = pousser(ex, 1.); ex[1] = ex[0]+unit(ex[1]-ex[0])*lo              # same gap as the loop
    assert abs(np.linalg.norm(ex[1]-ex[0])-lo) < 1e-6 and loin(ex).min() > r*.8, loin(ex)
    for i in range(n):
        p = at(idx[i]); e = at(idx[i+1] % 4000 if i < n-1 else 0); g = (p+e)/2; t = e-p
        q.add(*sphere(p, r*(1+.02*math.sin(i*2.3)), 28, 18, R=frame(unit(A(math.sin(i),math.cos(i*1.7),.6)))), 0)
        q.add(*lathe([(.007,-.014),(.017,-.012),(.020,0),(.017,.012),(.007,.014)], 18, frame(t), g), 1)
    for p in ex: q.add(*sphere(p, r*.98, 28, 18), 0)
    q.add(*lathe([(.007,-.012),(.017,-.010),(.019,0),(.017,.010),(.007,.012)], 18, frame(ex[1]-ex[0]), (ex[0]+ex[1])/2), 1)
    q.make('AC_Beads', ['M_Bead','M_Gold'], col='Orc_Accessories')
    q = Parts()
    for s in (1, -1):
        a = np.linspace(0, 2*np.pi, 32, endpoint=False); R = rot(0,0,s*28); C = A(s*.094,-.084,2.000)
        P = np.c_[0*a, np.cos(a)*.0175, np.sin(a)*.0190]@R.T+C
        q.add(*sweep(P, .0075, .0036, unit(P-C), closed=True, shape=STRAP), 0)
    q.make('AC_Earrings', ['M_Gold'], col='Orc_Accessories')
