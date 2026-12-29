"""Ossuaire : le squelette a demi enterre d'un cerf colossal. Blender 5.2, sans fenetre :
  Blender -b --python ossuaire.py -- modele [cuire] [fbx]        then voir.py. Everything is calculated, no image. Frame and vertex data: see outils.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
from riviere_formes import bois_tombe
CAP = -14; RAYON, LONG = 11., 11.                                                      # yaw of the place in the act; free capsule: radius, half length of its axis
MATS = ('Os', 'Terre', 'Peau', 'Bloc', 'Bois')                                                    # Bloc: bone without a place on the texture, wrapped by the shader
OBST, HAUTS = [], []; COTE = -1                                                           # COTE 1: skull on the left of the way out, -1: on the right. Everything is built with it on the left, then flipped by modele()
VOIE = -1.4*COTE                                                                          # x of the road at both ends, in the building frame
DX, DZ = (-3., -4.4) if COTE > 0 else (0., 0.)                                             # on the left the road is nearer: the skull and all that holds to it stand further out
def dehors(x, z): return np.hypot(x, np.maximum(np.abs(z)-LONG, 0))-RAYON                 # metres outside of the fighting ground
FLANC = 20., 4.                                                                         # flat ground of the playable place, past the ribs on both sides: radius, half length
RACINES = []                                                                             # places where the earth swells around a bone: x, z, radius, height
def terrain(x, z):
    """Height of the banks; under zero, the floor of the game shows instead."""
    x, z = np.asarray(x, float), np.asarray(z, float); p = np.stack([x, z, 0*x], -1).reshape(-1, 3); a, b = fbm(p, .17, 1).reshape(x.shape), fbm(p, .75, 4).reshape(x.shape); d = np.hypot(x, np.maximum(np.abs(z)-FLANC[1], 0))-FLANC[0]+a*2.2
    porte = lis(np.hypot(x-VOIE, (np.abs(z)-27)*.55), 4.2, 8.5)*lis(np.hypot(x+3, z-24), 10, 14)      # both ways in and out stay flat, and the ground in front of the mouth
    c_ = fbm(p, 1.9, 9).reshape(x.shape); h = -.22+(lis(d, .2, 5.)*(1.05+.9*a)+(.24*b+.11*c_)*lis(d, 0, 2))*porte
    for cx, cz, r, s in RACINES: h = h+s*np.exp(-((x-cx)**2+(z-cz)**2)/(r*r))*(1+b*np.minimum(.7, 1.2/s))
    return h*1.-lis(np.abs(x), 25, 31.5)*2.2-lis(np.abs(z), 24.5, 33)*1.6
def cote(nom, z, c, H, h, casse=None, penche=0., vrille=0., gros=1., couche=None, x0=12.4, age=.0, peaux=0, bas=0):
    """One rib. c: side. H: height if whole. casse: share that still stands. penche: metres of lean along the way at the top. couche: lies on the ground, (x, z, turn)."""
    e = H/10.4; j = lambda s: h.normal()*s
    P = np.array([(x0-.35, 0, -1.6), (x0+.15+j(.15), penche*.05, 1.2*e), (x0+.42+j(.2), penche*.25+j(.2), 3.7*e), (x0-.15+j(.2), penche*.55+j(.25), 6.3*e), (x0-1.75+j(.3), penche*.85+j(.3), 8.6*e), (x0-3.9-j(.3), penche+j(.3), 10.0*e), (x0-6.0-abs(j(.5)), penche*1.05+j(.4), (10.35+j(.25))*e)]); f = 1. if casse is None else casse
    r = np.array([.62, .68, .65, .56, .45, .29, .05])*gros*(.62+.38*e); n = int(26+58*f*e); Q = courbe(np.c_[P, r], np.linspace(0, f, 9)); gr = h.uniform(0, 9); idp = h.random()
    T = Tas(); th = h.uniform(0, 6)
    def forme(V, C, X, N, R, s, a):
        p = V.reshape(-1, 3); nn = unit(N).reshape(-1, 3); creux = np.exp(-(((a-np.pi*.5+np.pi) % (2*np.pi)-np.pi)/.55)**2)*lis(s[:, None], .05, .3)*(1-lis(s[:, None], .7, 1))          # the groove that runs under a rib
        k = .11*fbm(p, .45, gr)+.028*fbm(p, 1.7, gr+3)+.008*fbm(p, 5.2, gr+6); V = V+(nn*k[:, None]).reshape(V.shape)*np.clip(R/.45, .3, 1)[..., None]-unit(N)*(creux*R*.20)[..., None]
        for _ in range(h.integers(1, 3)):                                                # deep splits along the bone
            a0, s0, l = h.uniform(0, 2*np.pi), h.uniform(.08, .6), h.uniform(.18, .36); da = (a-a0-.6*np.sin(s*7+a0)[:, None]*.4+np.pi) % (2*np.pi)-np.pi; q = np.exp(-(da/.12)**2)*np.sin(np.pi*np.clip((s[:, None]-s0)/l, 0, 1))**.7; V = V-unit(N)*(q*R*.30)[..., None]; C[..., 0] -= q*.35; C[..., 1] *= 1-.55*q
        V, t = tailler(V, h, int(3*f*e)+2, (.35, .8), (.02, .09)); V[:, -1] = V[:, 0]; C[..., 0] = np.clip(C[..., 0]+.10*lis(t, 0, .05), 0, 1); return V, C
    tube(T, Q[:, :3], Q[:, 3], 14 if bas else 26, n//2 if bas else n, 0, g=gr, bouts=(None, 'casse' if casse else 'pointe'), plat=1.28, haut=(0, 1, 0) if abs(penche) < 9 else (1, 0, 0), ku=2, kv=.36, id=idp, age=(1., .75, .42, .30, .24+age, .2+age), forme=forme, cretes=.02, tour=vrille)
    X = courbe(Q[:, :3], 40); M = np.diag([c, 1, 1.])
    if couche: xx, zz, tt, haut_ = couche; Y = T.tout(); R = rot(2, tt)@rot(1, np.pi/2*.97)@rot(0, .08); T.P = [(p-Y.mean(0))@R.T+[xx, zz, haut_] for p in T.P]
    else: T.P = [p*[c, 1, 1]+[0, z, 0] for p in T.P]; T.F = [f_[:, ::-1] if c < 0 else f_ for f_ in T.F]; RACINES.append((c*(x0+.25), z, 1.1, .16)); OBST.append((c*x0, z, 1.05*gros)); X = X*[c, 1, 1]+[0, z, 0]
    if peaux and not couche:
        for i in range(peaux): a = h.uniform(.30, .80); voile(T, X[int(a*40):min(41, int(a*40)+h.integers(4, 8))], np.interp(a, np.linspace(0, 1, 9), Q[:, 3]), h, h.uniform(1.3, 3.3)*(1 if a > .45 else .6))
    HAUTS.append(nom); return T, X
def voile(T, X, r, h, l):
    """Dry torn skin that hangs from this stretch of bone: folds, tatters of uneven length, holes eaten into its edge."""
    n = 14; Y = courbe(X, n); m = 13; d = unit(Y[-1]-Y[0]); cote_ = unit(np.cross(d, (0, 0, 1))); s = h.choice([-1, 1]); u = np.linspace(0, 1, n+1); L = l*(.35+.65*np.abs(np.sin(u*np.pi*h.uniform(1.6, 3.4)+h.uniform(0, 3)))**.7)*(.75+.25*h.random(n+1)); V = np.empty((n+1, m+1, 3)); g = h.uniform(0, 9)
    for j in range(m+1):
        v = j/m; enr = np.clip(1-v*4.5, 0, 1); b = Y+[0, 0, -r*.2]; a = np.pi*.62*enr; V[:, j] = Y+cote_*s*(np.cos(np.pi/2-a)*0+r*1.10*np.cos(np.pi/2*enr))+np.array([0, 0, 1])*(r*1.14*np.sin(np.pi/2*enr))-np.array([0, 0, 1.])*((1-enr)*L*max(0, (v-.22)/.78))[:, None]
        w = max(0, v-.2); q = np.c_[u*3, np.full(n+1, v*1.4), np.full(n+1, g)]; V[:, j] += cote_*(w*.55*fbm(q, 1.6, 2))[:, None]+d*(w*.30*fbm(q, 1.3, 5)+(np.round(u*3)/3-u)*w*.9*(X[-1]-X[0]).__abs__().max())[:, None]
    C = np.tile([.5, 1, h.random(), 1.], ((n+1)*(m+1), 1)); uu, vv = np.meshgrid(u, np.linspace(0, 1, m+1), indexing='ij'); C[:, 0] = np.clip(.5+.35*lis(vv, .75, 1)+.2*fbm(np.c_[uu.ravel()*6, vv.ravel()*3, 0*uu.ravel()], 1).reshape(uu.shape), 0, 1).ravel()
    c = m+1; T.plus(V.reshape(-1, 3), [[i*c+j, i*c+j+1, (i+1)*c+j+1, (i+1)*c+j] for i in range(n) for j in range(m)], C, 2, np.stack([uu*1.1+g, vv*l*.5], -1).reshape(-1, 2), np.stack([0*uu, vv], -1).reshape(-1, 2))

# ------------------------------------------------------------------ skull, spine
E_ = 20.                                                                                # from the skull of the husks (0.5 m) to this one (10 m)
def crane(h):
    """Same skull as the husks' (ecorce_concept/v2, modele.py), carved again sixteen times bigger, with the teeth of a deer. Nose towards -y."""
    e = E_; S = Champ(np.array([-.119, -.425, -.116])*e, np.array([.119, .16, .168])*e, .052); A = lambda P: np.array(P, float)*e; p = lambda P, r, r2=None, k=.18, **q: S.plus(A(P), np.array(r)*e, None if r2 is None else np.array(r2)*e, k, **q); m = lambda P, r, k=.07, **q: S.moins(A(P), np.array(r)*e, None, k, **q)
    p([(0, .115, .005), (0, .075, .035), (0, .0, .055), (0, -.075, .040), (0, -.15, .014), (0, -.235, -.012), (0, -.32, -.036), (0, -.385, -.056)], [.040, .070, .080, .068, .043, .033, .029, .022], [.040, .066, .074, .062, .046, .035, .026, .013])
    for s in (-1, 1):
        q = lambda P: [(x*s, y, z) for x, y, z in P]
        if s < 0: p(q([(.030, -.155, .042), (.062, -.120, .066), (.090, -.070, .072), (.088, -.015, .052), (.070, .04, .045)]), [.010, .016, .0185, .014, .010]); p(q([(.088, -.030, .058), (.098, -.022, .025), (.094, -.028, -.006)]), [.010, .008, .010], k=.1)
        p(q([(.040, -.20, -.026), (.066, -.135, -.024), (.094, -.065, -.012), (.099, .0, -.004), (.074, .060, .002)]), [.012, .014, .0125, .0105, .013], k=.1)
        p(q([(.038, -.09, -.045), (.036, -.19, -.052), (.026, -.29, -.066), (.014, -.375, -.068)]), [.018, .017, .012, .008]); p(q([(.040, .03, .10), (.056, .045, .138)]), [.026, .024]); p(q([(.011, -.10, .076), (.014, -.21, .032), (.012, -.315, -.004)]), [.010, .009, .006], k=.08); p(q([(.016, -.33, -.030), (.017, -.38, -.050), (.010, -.415, -.066)]), [.008, .0075, .006], k=.08); p(q([(.055, .085, -.01), (.050, .075, -.045)]), [.012, .008], k=.1)
    p([(0, .11, .075), (0, .06, .118), (0, -.02, .126), (0, -.08, .100)], [.012, .014, .012, .008]); p([(-.06, .10, .035), (0, .125, .055), (.06, .10, .035)], [.014, .018, .014])
    for s in (-1, 1):
        q = lambda P: [(x*s, y, z) for x, y, z in P]
        m(q([(.036, -.066, .022), (.075, -.082, .024), (.14, -.100, .026)]), [.026, .039, .046]); m(q([(.009, -.292, -.010), (.0105, -.345, -.026), (.010, -.43, -.048)]), [.006, .0125, .014]); m(q([(.072, .000, .030), (.085, .035, .024), (.135, .05, .02)]), [.012, .024, .032]); m(q([(.040, -.142, .010), (.062, -.165, .004), (.082, -.185, -.004)]), [.006, .012, .013]); m(q([(.02, -.225, -.012), (.06, -.235, -.016)]), [.0045, .0045], .03)
    m([(.034, .05, .135), (.050, -.01, .134), (.044, -.05, .118), (.060, -.10, .094)], [.0022, .0032, .0024, .0012], .02); m([(-.02, -.12, .09), (-.034, -.06, .118), (-.030, .0, .137)], [.0012, .0028, .0018], .02); m([(0, .02, -.09), (0, -.12, -.105), (0, -.33, -.113)], [.040, .036, .022]); m([(0, .16, .0), (0, .10, -.004)], [.020, .016], .05); m([(-.06, .10, .10), (-.032, .075, .075)], [.026, .014], .02); m([(.030, -.27, .03), (.012, -.262, .0), (.004, -.285, .004)], [.010, .007, .004], .02)
    for a, b in (((.0, -.095, .10), (.0, -.30, .012)), ((-.045, -.09, .10), (.045, -.105, .10)), ((.0, .09, .125), (.0, -.09, .125))): z = np.linspace(0, 1, 13)[:, None]; L = np.array(a)*(1-z)+np.array(b)*z+np.c_[.0035*np.sin(z*55), .002*np.sin(z*47+1), 0*z]; m(L, [.0016]*13, .02, sub=2)            # sutures
    def relief(P, n): return .030*fbm(P, .9, 2)+.026*fbm(P, 2.6, 5)+.012*fbm(P*[1, .45, 1], 7, 8)-.050*lis(fbm(P*[1, .30, 1], 3.1, 11), .28, .50)
    P, F = S.peau(relief, 38000); T = Tas(); plusSDF(T, P, F, 3, .55, .25)
    for s in (-1, 1):                                                                   # six grinding teeth a side, each with two worn crests
        for i in range(6):
            if (s, i) in ((1, 4), (-1, 1)): continue
            y = -.105-i*.026; x = s*(.041-i*.0022); c = np.array([x, y, -.062-i*.0018])*e; l = (.022+.005*np.sin(i))*e; tube(T, [c+[0, 0, .16], c+[s*.02, 0, -l*.5], c+[s*.03, .02, -l]], [.26, .255, .16], 9, 5, 3, g=i+s, plat=1.05, haut=(0, 1, 0), cretes=.10, id=.72, age=(.6, .2), usure=(.35, .6))
    return T
def machoire(h):
    """Half of the lower jaw, lying apart."""
    e = E_; S = Champ(np.array([-.06, -.385, -.05])*e, np.array([.06, .095, .185])*e, .06); p = lambda P, r, r2=None, k=.16: S.plus(np.array(P, float)*e, np.array(r)*e, None if r2 is None else np.array(r2)*e, k)
    p([(0, .06, .15), (0, .05, .10), (0, .035, .045), (0, -.01, .012), (0, -.10, .002), (0, -.20, .0), (0, -.30, .006), (0, -.365, .016)], [.009, .011, .014, .013, .012, .010, .008, .007], [.014, .030, .036, .028, .022, .017, .012, .010]); p([(0, .02, .10), (0, .0, .165)], [.007, .005], [.018, .007]); p([(-.012, .062, .155), (.012, .062, .155)], [.009, .009]); P, F = S.peau(lambda P, n: .06*fbm(P, 1.1, 21)+.028*fbm(P, 3.3, 24)-.04*lis(fbm(P*[1, .3, 1], 3.2, 27), .3, .55), 6500); T = Tas(); plusSDF(T, P, F, 3, .42, .45)
    for i in range(6): y = -.055-i*.027; c = np.array([0, y, .018-i*.001])*e; tube(T, [c+[0, 0, -.1], c+[.02, 0, .22], c+[.03, 0, .40]], [.17, .17, .11], 8, 4, 3, g=i, haut=(0, 1, 0), cretes=.1, id=.6, age=(.5, .2))
    return T
def vertebre(h, col=False):
    """One bone of the spine: body, arch, tall blade above, two wings, joints. y along the spine."""
    S = Champ((-1.9, -1.25, -1.1), (1.9, 1.7, 4.0), .058); k = h.uniform(.85, 1.15); H = 1.5 if col else h.uniform(2.5, 3.3)
    S.plus([(0, -.95, 0), (0, -.45, .02), (0, .45, .02), (0, .95, 0)], [.80, .60, .60, .84], [.72, .54, .54, .74], .10); S.plus([(-.42, .0, .5), (-.36, .05, 1.0), (0, .12, 1.28), (.36, .05, 1.0), (.42, .0, .5)], [.17, .16, .22, .16, .17]); S.plus([(0, .10, 1.2), (0, .35, 1.2+H*.45), (0, .75, 1.2+H*.95)], [.24, .15, .12], [.52, .46, .22], .2, haut=(0, 1, 0))
    for s in (-1, 1): S.plus([(s*.4, .05, .85), (s*1.0, .12, .95*k), (s*1.55, .30, .80*k)], [.24, .17, .20], [.18, .13, .12]); S.plus([(s*.38, -.75, 1.05), (s*.40, .0, 1.0), (s*.36, .85, 1.12)], [.15, .15, .15], k=.12)
    S.moins([(0, -1.4, .62), (0, 1.4, .62)], [.24, .24], .24 and None, k=.08) if False else S.moins([(0, -1.4, .66), (0, 1.4, .66)], [.27, .27], None, .06); S.moins([(0, 1.3, 0), (0, .98, 0)], [.42, .30]); S.moins([(0, -1.3, 0), (0, -.98, 0)], [.42, .30]); g = h.uniform(0, 30)
    if h.random() < .4: S.moins([(-.5, .9, 1.2+H*h.uniform(.5, .9)), (.5, .5, 1.2+H)], [.5, .7], None, .05)
    return S.peau(lambda P, n: .07*fbm(P, 1.2, g)+.035*fbm(P, 3.4, g+3)+.012*fbm(P, 8, g+6)-.05*lis(fbm(P*[1, 1, .35], 3.3, g+9), .25, .5), 2700)
def epine(T, h):
    """The spine comes out of the skull, passes behind the left ribs and goes down into the earth."""
    P = courbe([(-20.8+DX*.8, 41.2+DZ, 6.6), (-22.3+DX*.6, 39.5+DZ, 4.2), (-21.6, 34.5+DZ, 1.6), (-19.4, 28.5, .85), (-17.6, 19.5, 1.25), (-16.3, 10, 1.25), (-15.9, 2, .95), (-15.8, -6, .40), (-15.5, -13, -.50), (-15.2, -18, -1.6)], 400); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; i = 0; s = .6; out = []
    while s < L[-1]-1:
        o = np.array([np.interp(s, L, P[:, k]) for k in range(3)]); q = np.array([np.interp(s+.5, L, P[:, k]) for k in range(3)]); d = unit(o-q); a = np.arctan2(-d[0], d[1]); col = i < 4; V, F = vertebre(h, col); e = (.78 if col else 1.)*h.uniform(.92, 1.06); R = rot(2, a+h.normal()*.10)@rot(1, (.38 if i > 3 else .1)+h.normal()*.16)@rot(0, h.normal()*.07); S = Tas(); plusSDF(S, V, F, 3, h.random(), .35); out.append((S, R, o+h.normal(size=3)*[.12, 0, .05], e)); RACINES.append((o[0], o[1], 2.0, .30)); o[2] > -.8 and o[1] < 30 and OBST.append((o[0], o[1], 1.05)); s += 2.42*e; i += 1
    print('vertebres', len(out)); return out
def ramure(h, X, r, pointes, g):
    """Giant antler: beam through X, points (place on the beam, direction, length, radius, bend)."""
    T = Tas(); id = .55
    def f(V, C, Xc, N, R, s, a):
        q = V.reshape(-1, 3); k = .22*fbm(q, .9, g)+.10*fbm(q, 2.7, g+3); V = V+(unit(N).reshape(-1, 3)*k[:, None]).reshape(V.shape)*np.clip(R, 0, .5)[..., None]; si = np.abs(np.sin(a*4.5+1.3*np.sin(s*6)[:, None]+g)); V = V-unit(N)*(R*.075*(1-lis(si, .0, .35)))[..., None]; C[..., 0] += .10*lis(s, .75, 1)[:, None]-.13*(1-lis(si, 0, .35)); V[:, -1] = V[:, 0]; C[:, -1] = C[:, 0]; return V, C
    X, r = np.array(X, float), np.array(r); tube(T, X, r, 20, 64, 0, g=g, bouts=('ferme', 'pointe'), ku=2, kv=.42, id=id, age=(.55, .4, .3, .2, .1), forme=f, usure=(.45, .5, .66), cretes=.03); Y = courbe(np.c_[X, r], 200)
    def pointe(o, t0, d, l, rr, b, casse=0, enfants=(), n=0, k=0):
        """A point that leaves its beam along d and bends towards b; it can carry others."""
        d = unit(d); b = unit(np.array(b, float)); s_ = np.linspace(0, 1, 6); L = o[None]-t0*rr*.6+d*(l*s_*(1-.22*s_))[:, None]+b*(l*.62*s_**2.1)[:, None]+h.normal(size=(6, 3))*[[0], [.02], [.03], [.03], [.02], [0]]*l; R_ = rr*np.array([1.32, 1.05, .92, .74, .50, .30 if casse else .05]); tube(T, L, R_, 14 if n == 0 else 11, 24 if n == 0 else 14, 0, g=g+k*1.7+n*.6, bouts=(None, 'casse' if casse else 'pointe'), ku=2, kv=.42, id=id, age=(.35, .1), forme=f, usure=(.5, .72), cretes=.03); Z = courbe(np.c_[L, R_], 100)
        for j, (t, *q) in enumerate(enfants): i_ = int(t*100); pointe(Z[i_, :3], unit(Z[i_+2, :3]-Z[i_, :3])*0, q[0], q[1], Z[i_, 3]*.92, *q[2:], n=n+1, k=k*3+j)
    for i, (t, *q) in enumerate(pointes): pointe(Y[int(t*200), :3], np.zeros(3), *q, k=i)
    q = Y[3]; t_ = unit(Y[8, :3]-Y[0, :3]); a_ = unit(np.cross(t_, (0, 1, .2))); b_ = np.cross(t_, a_); w, v = np.meshgrid(np.linspace(0, 2*np.pi, 57), np.linspace(-1, 1, 8), indexing='ij'); o = np.stack([np.cos(w)*3, np.sin(w)*3, v*1.2], -1).reshape(-1, 3); k = np.abs(fbm(o, 1.1, g+2)).reshape(w.shape); k2 = fbm(o, 3.4, g+5).reshape(w.shape)          # the burr, one rough crown where it grows out of the skull
    R_ = r[0]*(1.02+(1-v**2)**.7*(.16+.42*k+.16*k2)); V = q[:3]+(np.cos(w)[..., None]*a_+np.sin(w)[..., None]*b_)*R_[..., None]+t_*(v*r[0]*.36+r[0]*.20*k2)[..., None]; V[-1] = V[0]; c = v.shape[1]; C = np.stack([np.clip(.35+.9*k, 0, 1), 1+0*k, id+0*k, 1+0*k], -1); C[-1] = C[0]
    T.plus(V.reshape(-1, 3), [[i*c+j, (i+1)*c+j, (i+1)*c+j+1, i*c+j+1] for i in range(56) for j in range(c-1)], C.reshape(-1, 4), 0, np.stack([w/6.283*2, v*.12], -1).reshape(-1, 2), np.tile([0, .5], (w.size, 1)))
    return T

# ------------------------------------------------------------------ ground and small bones
def sol_mesh(T, h, zone, pas=.44, m=1):
    x0, x1, z0, z1 = zone; x, z = np.arange(x0, x1+.01, pas), np.arange(z0, z1+.01, pas); X, Z = np.meshgrid(x, z, indexing='ij'); X = X+h.uniform(-.13, .13, X.shape); Z = Z+h.uniform(-.13, .13, Z.shape); Y = terrain(X, Z); n = len(z); k = (np.arange(len(x)-1)[:, None]*n+np.arange(n-1)).ravel(); F = np.stack([k, k+n, k+n+1, k+1], 1); garde = (Y.ravel()[F] > -.10).any(1); F = F[garde]; u, inv = np.unique(F, return_inverse=True)
    P = np.stack([X.ravel(), Z.ravel(), Y.ravel()], 1)[u]; F = inv.reshape(-1, 4); T.plus(P, F, np.stack([np.clip(.5+.4*fbm(P, .9, 3), 0, 1), np.ones(len(P)), np.clip(.5+.5*fbm(P, .25, 8), 0, 1), np.ones(len(P))], 1), m, P[:, :2]*.2, np.zeros((len(P), 2)))
def roc(h, t, n=2, coupes=16, bloc=0.):
    """A stone: a ball cut by planes, then roughened. bloc: cut square, as ledges are."""
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=n+1, radius=1); P = np.array([v.co for v in b.verts]); F = np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); N = unit(h.normal(size=(coupes, 3))); D = h.uniform(.50, .82, coupes); 
    if bloc: N = np.r_[N, unit(np.r_[np.eye(3), -np.eye(3)]+h.normal(size=(6, 3))*.13)]; D = np.r_[D+.18, np.full(6, bloc*.8)*h.uniform(.85, 1.1, 6)]
    k = (P@N.T)/D; P = P/np.maximum(k.max(1), 1.02)[:, None]*1.25; g = h.uniform(0, 30); P = P*(1+.10*fbm(P, 1.6, g)+.04*fbm(P, 4.5, g+3))[:, None]; return P*np.asarray(t), F
def poser_roc(T, h, x, z, t, y=None, m=1): t = np.array(t); P, F = roc(h, t, 1 if t.max() < .6 else 2); R = rot(2, h.uniform(0, 6.3))@rot(0, h.normal()*.25); P = P@R.T; T.plus(P+[x, z, (max(terrain(x, z), 0) if y is None else y)+t[2]*.25], F, np.stack([np.clip(.5+.25*fbm(P, 2, 4), 0, 1), np.ones(len(P)), np.full(len(P), h.random()), np.ones(len(P))], 1), m, None, np.tile([0, 1.], (len(P), 1)))
def os_long(h, l=2., r=.17, age=.5):
    T = Tas(); a = h.normal()*.12
    def f(V, C, X, N, R, s, a_): q = V.reshape(-1, 3); k = .30*fbm(q/r*.3, 1., l*7)+.12*fbm(q/r*.3, 3., l*7+3); return V+(unit(N).reshape(-1, 3)*k[:, None]).reshape(V.shape)*r*.8, C
    b = h.random(); tube(T, [(0, -l/2, 0), (a, -l*.38, 0), (a*1.6, 0, .06), (a, l*.38, 0), (0, l/2, 0)], [r*1.75, r*1.15, r*.85, r*1.1, r*1.6], 10, 16, 0, g=h.uniform(0, 9), bouts=('ferme', 'casse' if b < .5 else 'ferme'), plat=.85, ku=1, kv=.7, id=h.random(), age=(age, age), forme=f); return T
def eclat(h, l=.7, r=.12):
    """A piece of the wall of a long bone: bent across, thin, both ends torn to a point."""
    T = Tas(); n = 9; a0, a1 = h.uniform(-.95, -.55), h.uniform(.55, .95); t = np.linspace(0, 1, n+1); g = h.normal(size=(2, n+1))*.16; pt = np.sin(np.pi*np.clip(t*.96+.02, 0, 1))**.55; Rg = r*2.1; V = []
    for j in range(n+1):
        a = np.linspace(a0*np.clip(pt[j]+g[0, j], .05, 1.1), a1*np.clip(pt[j]+g[1, j], .05, 1.1), 5); e = np.r_[1, 1, 1, 1, 1]; o = np.c_[np.sin(a)*Rg, np.full(5, (t[j]-.5)*l), np.cos(a)*Rg-Rg*.8]; i = np.c_[np.sin(a[::-1])*Rg*.80, np.full(5, (t[j]-.5)*l), np.cos(a[::-1])*Rg*.76-Rg*.8]; V.append(np.r_[o, i, o[:1]])
    V = np.array(V); V[..., 2] += (t-.5)[:, None]**2*l*.12; c = 11; use = np.tile(np.r_[.75, .6, .55, .6, .75, .3, .2, .2, .2, .3, .75], n+1); u = np.tile(np.linspace(0, .7, c), n+1); T.plus(V.reshape(-1, 3), [[j*c+k, j*c+k+1, (j+1)*c+k+1, (j+1)*c+k] for j in range(n) for k in range(10)], np.stack([use, np.ones(len(use)), np.full(len(use), h.random()), np.ones(len(use))], 1), 0, np.c_[u, np.repeat(t*l*.8, c)], np.tile([0, .3], (len(use), 1))); return T
def petite_cote(h, l=2.6, r=.13): T = Tas(); tube(T, np.array([(0, 0, 0), (.42, 0, .30), (.72, .02, .52), (1.0, 0, .55)])*l, [r*1.3, r, r*.85, r*.5], 9, 18, 0, g=h.uniform(0, 9), bouts=('casse', 'ferme'), plat=1.5, ku=1, kv=.7, id=h.random(), age=(.7, .3), cretes=.08); return T
def menus(h):
    """Small bones, dense along the banks, rare on the ground where one fights."""
    T = Tas(); n = 0; petites = [vertebre(h, True) for _ in range(3)]
    def poser(S, x, z, inc=.12, enf=.05, e=1.): y = max(float(terrain(x, z)), 0); R = rot(2, h.uniform(0, 6.3))@rot(0, h.normal()*inc)@rot(1, h.normal()*inc); b = (S.tout()*e@R.T)[:, 2]; T.poser(S, R, (x, z, y-np.quantile(b, .15)-enf), e, id=h.random())
    while n < 190:
        x, z = h.uniform(-17, 17), h.uniform(-30, 30); d = float(dehors(x, z)); libre = d < -.8
        if h.random() > np.exp(-(d/2.4)**2)*1.1+(.030 if libre else 0) or min((x-a)**2+(z-b)**2 for a, b, _ in OBST) < 1.6: continue
        q = h.random(); n += 1; passe = abs(x-VOIE) < 5.5 and abs(z) > 17; q = q*.33 if passe else q
        if libre: poser(eclat(h, h.uniform(.3, .8), h.uniform(.05, .10)), x, z, .1, .03); continue
        if q < .34: poser(eclat(h, h.uniform(.5, 1.3), h.uniform(.09, .18)), x, z, .3)
        elif q < .56: r = h.uniform(.10, .17); poser(os_long(h, h.uniform(1.1, 2.3), r), x, z, .06, .05+r*.7)
        elif q < .70 and d > 1.4: poser(petite_cote(h, h.uniform(1.4, 2.8), h.uniform(.08, .14)), x, z, .3, .15)
        elif q < .80: S = Tas(); P, F = petites[h.integers(3)]; F = F; plusSDF(S, P*.30, F, 3, h.random(), .5); poser(S, x, z, 1.2, .08) if n % 3 == 0 else None
        else: poser_roc(T, h, x, z, h.uniform(.16, .55)*np.array([1, .8, .65]))
    # shed antlers already lie among the last ribs: the river of wood is near
    k = 0
    while k < 46:
        x, z = h.uniform(-12, 12), 8+22*h.random()**.55; d = float(dehors(x, z))
        if (d < -.6 and h.random() > .16) or (abs(x-VOIE) < 3.2 and h.random() > .25) or np.hypot(x+9-DX, z-35-DZ) < 5.5: continue
        e = h.uniform(.7, 1.35)*(.6 if d < -.6 else 1); S = bois_tombe(h, k % 6, fin=0); poser(S, x, z, .10 if d < 0 else .3, .05, e); k += 1
    return T

def modele():
    purger(); h = np.random.default_rng(12); objs = []
    S_ = Matrix.Diagonal((COTE, 1, 1, 1)); L = {}; autre = {'G': 'D', 'D': 'G'} if COTE < 0 else {}
    def nommer(n): return n[:5]+autre.get(n[5], n[5])+n[6:] if n.startswith('Cote_') and n[6:].isdigit() else n
    def A(nom, T, M=None):
        if COTE < 0: T.P = [p*[-1, 1, 1] for p in T.P]; T.F = [np.where((f[:, 2] == f[:, 3])[:, None], f[:, [1, 0, 2, 2]], f[:, ::-1]) for f in T.F]
        objs.append(objet(nommer(nom), T, MATS, M and S_@M@S_))
    # left, then right: z, height, what happened to it
    G = ((-24.6, 6.6, {}), (-21.2, 7.9, dict(casse=.30, gros=.85)), (-17.8, 9.0, dict(penche=-.5)), (-14.4, 9.8, dict(peaux=1)), (-11.0, 10.4, dict(penche=.4, age=.1)), (-7.6, 10.8, dict(peaux=2)), (-4.2, 11.0, {}), (-.8, 11.0, dict(penche=2.7, vrille=.3, peaux=1)), (2.6, 10.9, {}), (6.0, 10.6, dict(casse=.46)), (9.4, 10.2, dict(peaux=2)), (12.8, 9.6, dict(casse=.36)), (16.0, 8.8, dict(casse=.16, gros=.9)))
    D = ((-25.8, 6.2, dict(gros=.75)), (-22.4, 7.6, dict(penche=.7, gros=.85)), (-19.0, 8.8, dict(peaux=1)), (-15.7, 9.5, {}), (-12.3, 10.1, dict(peaux=1)), (-8.9, 10.6, dict(penche=-1.0)), (-5.5, 10.9, dict(peaux=2)), (-2.1, 11.0, dict(age=.1)), (1.3, 10.9, dict(penche=.9, peaux=1)), (4.7, 10.8, dict(casse=.68)), (8.1, 10.4, dict(peaux=2)), (11.5, 10.0, {}), (14.9, 9.4, dict(penche=-1.2, vrille=-.3)), (18.3, 8.5, dict(peaux=1, gros=.92)), (21.6, 7.2, dict(gros=.8)))
    for i, (z, H, k) in enumerate(G): L[f'Cote_G{i:02d}'] = cote(f'Cote_G{i:02d}', z, -1, H, h, x0=12.4+.35*abs(np.sin(i*2.1)), **k)
    for i, (z, H, k) in enumerate(D): L[f'Cote_D{i:02d}'] = cote(f'Cote_D{i:02d}', z, 1, H, h, x0=12.4+.35*abs(np.sin(i*1.7+1)), **k)
    ep = epine(None, h); RACINES.extend([(-19.4+DX, 41.2+DZ, 4.0, 5.2), (17.2, -9, 2.6, .3)])      # the mound only carries the back of the skull: its mouth opens, see Gueule.cs
    for n, (T, X) in L.items(): A(n, T)
    T, _ = cote('Couchee', 0, 1, 9.6, h, couche=(16.4, -9.6, 1.25, float(terrain(16.4, -9.6))+.42), casse=.93); HAUTS.remove('Couchee'); None      # the rib that lay on the left flank is gone: one walks there
    # skull: nose towards us and the right, forehead raised, its lower quarter in a mound, on the left of the way out
    GR = 1.6; Rk = rot(2, np.radians(52))@rot(0, np.radians(17))@rot(1, np.radians(3)); ok = np.array([-15.2+DX, 37.2+DZ, 6.0]); M = Matrix(np.r_[np.c_[Rk, ok], [[0, 0, 0, 1]]].tolist()); T = crane(h); T.P = [p*GR for p in T.P]; A('Crane', T, M); mo = lambda P: np.array(P, float)*E_*GR@Rk.T+ok
    d, g = mo([(.052, .045, .13)])[0], mo([(-.052, .045, .13)])[0]; print('meules', d.round(1), g.round(1))
    # antler over the way out: it must climb above 6.5 m before x = -6
    A('Ramure_D', ramure(h, [d, d+[1.8, -.5, 1.5], *[(x+DX, z+DZ, y) for x, z, y in ((-11.0, 38.2, 12.6), (-8.0, 37.0, 13.0), (-5.2, 35.6, 13.2), (-2.8, 34.2, 14.0), (-1.2, 33.2, 15.6), (-.8, 32.6, 18.0))]], [.82, .77, .70, .64, .56, .45, .30, .05], [
        (.05, (.45, -1, .05), 4.8, .45, (.1, -.1, 1)), (.25, (.25, -.9, .55), 4.2, .39, (.3, .1, 1)), (.44, (.05, .35, 1), 6.2, .46, (1, -.2, .5), 0, ((.42, (-.6, -.5, .7), 2.4, (.1, 0, 1)), (.68, (.9, -.2, .4), 1.9, (0, 0, 1)))), (.60, (.35, -.8, .5), 3.0, .34, (.2, .2, 1), 1), (.74, (-.6, .4, .8), 3.8, .31, (-.2, -.3, 1), 0, ((.5, (-.7, -.3, .8), 1.6, (.2, 0, 1)),))], 3.3)); HAUTS.append('Ramure_D')
    A('Ramure_G', ramure(h, [g, g+[-1.6, .5, 2.0], g+[-4.4, .4, 5.0], g+[-7.2, -.4, 7.6], g+[-8.8, -2.2, 10.6], g+[-8.4, -4.4, 13.8]], [.82, .77, .68, .56, .40, .05], [
        (.07, (-.7, -1, .1), 4.6, .43, (.1, -.2, 1)), (.36, (-.9, -.5, .3), 4.7, .41, (.2, 0, 1), 0, ((.5, (-.9, .3, .5), 2.1, (.3, 0, 1)),)), (.58, (.8, -.3, .7), 2.5, .38, (0, 0, 1), 1), (.76, (.9, -.2, .7), 3.7, .30, (-.4, -.2, 1))], 6.1)); HAUTS.append('Ramure_G')
    for s in (1, -1):                                                                    # the lower jaw, two halves that meet at the front, in the frame of the skull: the game opens it around its hinge
        T = machoire(h); T.P = [((p*[s, 1, 1]-np.array([0, .062, .155])*E_)@rot(2, -s*np.arctan(.056/.42)).T+np.array([s*.070, .045, -.012])*E_)*GR for p in T.P]; T.F = [f_[:, ::-1] if s < 0 else f_ for f_ in T.F]; A('Machoire_'+'GD'[s > 0], T, M)
    for c, x, z, lx, lz in (('G', -4.0, 31.4, -2.2, .5), ('D', -8.1, 27.3, .2, 2.6)):      # the two roots that hold the mouth open, five strands each that break one by one: foot, and where the top leans to. See Gueule.cs
        for i in range(5):
            u = np.linspace(0, 1, 8); a = i*2*np.pi/5+u*3.6; e = (.50-.26*np.sin(np.pi*np.minimum(u*1.15, 1)))*np.r_[2.3, 1.2, np.ones(6)]; T = Tas(); tube(T, np.c_[np.cos(a)*e+lx*u**1.6, np.sin(a)*e+lz*u**1.6, -.35+4.9*u], [.30, .25, .21, .19, .18, .17, .15, .08], 14, 34, 4, g=i+1, id=h.random(), cretes=.18, bouts=('ferme', 'pointe'), ku=1, kv=.5, forme=lambda V, C, X, N, R, s, a: (V+(unit(N).reshape(-1, 3)*(.30*fbm(V.reshape(-1, 3), 2.2, i))[:, None]).reshape(V.shape)*R[..., None], C)); A(f'Racine_{c}{i}', T, Matrix.Translation((x, z, 0)))
    for n in range(0, len(ep), 4):
        T = Tas(); [T.poser(S, R, o, e) for S, R, o, e in ep[n:n+4]]; A(f'Epine_{n//4}', T)
    OBST.extend([*[(*mo([0, y, 0])[:2], r) for y, r in ((.10, 5.), (-.06, 4.2), (-.17, 3.2), (-.27, 2.4))], (13.2, -11.6, 1.2)])
    for n, z in (('Sol_G', (-33, -4.5, -32, 48)), ('Sol_D', (4.5, 31, -32, 34))): T = Tas(); sol_mesh(T, h, z); A(n, T)
    T = menus(h); a_, b_ = mo([0, .10, 0]), mo([0, -.36, 0])
    for i in range(0):                                                                    # roots that crawl over it and hold it down
        u = h.uniform(.02, .95); c = a_*(1-u)+b_*u; n_ = unit(np.cross(b_-a_, (0, 0, 1)))*(1 if i % 3 else -1); l_ = (b_-a_)/np.linalg.norm(b_-a_); w = 3.1*(1-u)+.75*u; q = [c+n_*(w+k)+l_*h.normal()*s_ for k, s_ in ((h.uniform(2.2, 4.2), 1.4), (1.5, .8), (.35, .5), (-.35*w, .5), (-.8*w, .5))]; e = h.uniform(.35, 1.1)*(1.2-.6*u)
        P = [(*q[0][:2], float(terrain(*q[0][:2]))-.25), (*q[1][:2], max(float(terrain(*q[1][:2])), 0)+.12), (*q[2][:2], max(float(terrain(*q[2][:2])), 0)+e*.8), (*q[3][:2], c[2]+(e*.35 if u > .72 else e*.5-.9)), (*q[4][:2], c[2]-(.4 if u > .72 else 1.8))]; r_ = h.uniform(.10, .24); tube(T, P, [r_*1.25, r_, r_*.8, r_*.55, r_*.3], 7, 20, 1, g=i, id=h.random(), cretes=.16, forme=lambda V, C, X, N, R, s, a: (V+(unit(N).reshape(-1, 3)*(.42*fbm(V.reshape(-1, 3), 2.2, i))[:, None]).reshape(V.shape)*R[..., None], C))
    for i in range(34): c = h.choice([-1, 1]); poser_roc(T, h, c*h.uniform(12.6, 19), h.uniform(-27, 27), h.uniform(.15, .45)*np.array([1.2, .9, .7]))
    n = 0
    while n < 430:
        x, z = h.uniform(-21, 21), h.uniform(-32, 34); d = float(dehors(x, z)); b = fbm(np.array([[x, z, 5.]]), .3, 7)[0]
        if d < -2.5 or h.random() > np.exp(-((d-1.5)/3.)**2)*(.35+1.6*b) or (abs(x-VOIE) < 4 and abs(z) > 17 and h.random() < .8): continue
        touffe(T, h, x, z, max(float(terrain(x, z)), 0), h.uniform(.45, .95), 1); n += 1
    for i in range(42):                                                                   # stones and grass on the mound that carries the skull
        u = h.uniform(-.25, .95); c = a_*(1-u)+b_*u+unit(np.cross(b_-a_, (0, 0, 1)))*h.choice([-1, 1])*(3.1*(1-u)+.75*u+h.uniform(.3, 3.4)); poser_roc(T, h, *c[:2], h.uniform(.3, 1.)*np.array([1.2, .9, .75])) if i % 3 == 0 else touffe(T, h, *c[:2], max(float(terrain(*c[:2])), 0), h.uniform(.45, .95), 1)
    # cut into four, so that what is behind the camera is not drawn
    P, F, C, MI, U, W = T.tout(), np.concatenate(T.F), np.concatenate(T.C), np.concatenate(T.M), np.concatenate(T.U), np.concatenate(T.W); zc = P[F].mean(1)[:, 1]
    for i, (a, b) in enumerate(((-99, -12), (-12, 4), (4, 17), (17, 99))): k = (zc >= a) & (zc < b); u, inv = np.unique(F[k], return_inverse=True); S = Tas(); S.P, S.F, S.C, S.M, S.U, S.W, S.n = [P[u]], [inv.reshape(-1, 4)], [C[u]], [MI[k]], [U[u]], [W[u]], len(u); A(f'Menus_{i}', S)
    print('TOTAL', sum(len(o.data.loop_triangles) for o in objs)); donnees('Ossuaire', obstacles=[round(float(v), 2) for x, z, r in OBST for v in (x*COTE, z, r)], hauts=[nommer(n) for n in HAUTS]); bpy.ops.wm.save_as_mainfile(filepath=TR+'/ossuaire.blend')
def objets(): return [o for o in bpy.data.objects if o.type == 'MESH' and o.get('coins')]
if __name__ == '__main__':
    quoi = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['modele']
    if 'modele' in quoi: modele()
    if 'cuire' in quoi: bpy.ops.wm.open_mainfile(filepath=TR+'/ossuaire.blend'); cuire(objets(), portee=4., **lumieres(CAP)); bpy.ops.wm.save_as_mainfile(filepath=TR+'/ossuaire.blend')
    if 'fbx' in quoi: bpy.ops.wm.open_mainfile(filepath=TR+'/ossuaire.blend'); fbx('Ossuaire', objets())
