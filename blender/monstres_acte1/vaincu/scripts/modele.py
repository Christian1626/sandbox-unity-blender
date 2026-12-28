"""Vaincu: dead soldier of the battlefield, raised by the roots that grew inside his armour. Mock-up m3-vaincu.png. Rest pose: stooped, arms away from the body, one fist closed on the grip of the shield, the other on the spear."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'commun'))
from formes import *
import formes as F

NOM = 'Vaincu'; LUEUR = .16      # the chest is open: any stronger, the heart paints the whole body cyan in commun/scene.py
DETAIL = {'tete': 1.9, 'bouclier': .85, 'lance': .95, 'main': 1.0, 'toile': .8, 'patte': .85, 'orteil': .85}      # size in the atlas
BAS = V((0, 0, -1)); HAUT = V((0, 0, 1))
rad = math.radians
# ------------------------------------------------------------ body: a tube along the stooped spine, from the hips (0) to the nape (8)
#          y     z     half width, back, front
COUPES = [V(c) for c in ((.05, 1.12, .160, .13, .12), (.05, 1.25, .190, .14, .13), (.03, 1.39, .178, .135, .125), (.005, 1.51, .198, .150, .142), (-.03, 1.65, .235, .200, .175), (-.06, 1.79, .262, .232, .180), (-.10, 1.915, .225, .212, .155), (-.17, 1.985, .130, .125, .110), (-.25, 2.015, .080, .08, .08))]
def corps(t):
    """Centre, direction of the back, half width, depth of the back, depth of the front, metres for one unit of t."""
    t = min(max(t, 0), 8); c = cr(COUPES, t); d = cr(COUPES, min(t + .1, 8)) - cr(COUPES, max(t - .1, 0)); l = math.hypot(d[0], d[1]); return V((0, c[0], c[1])), V((0, d[1] / l, -d[0] / l)), c[2], c[3], c[4], l / (min(t + .1, 8) - max(t - .1, 0))
def surf(t, a, k=1.):
    """Point of the skin. a in degrees, 0 on the back, 90 on the left side, 180 on the belly."""
    a = rad(a); c, h, w, b, f, _ = corps(t); return c + V((w * math.sin(a) * k, 0, 0)) + h * ((b if math.cos(a) > 0 else f) * math.cos(a) * k)
def ceinture(a, k=1.):
    """Line of the belt, over the hips; same angles as surf()."""
    a = rad(a); return V((.232 * k * math.sin(a), .045 + .195 * k * math.cos(a), 1.325))
def dehors(t, a):
    u = surf(t, a + 2) - surf(t, a - 2); d = surf(t + .1, a) - surf(t - .1, a); n = d.cross(u).normalized(); return n if n.dot(surf(t, a) - corps(t)[0]) > 0 else -n
CENTRES = [('bassin', .9), ('dos1', 2.), ('dos2', 3.1), ('thorax', 4.6), ('cou', 7.4)]
def os_corps(t):
    if t <= CENTRES[0][1]: return {'bassin': 1.}
    for (a, p), (b, q) in zip(CENTRES, CENTRES[1:]):
        if t < q: u = (t - p) / (q - p); u = u * u * (3 - 2 * u); return {a: 1 - u, b: u}
    return {'cou': 1.}
J = {n: corps(t)[0] for n, t in dict(bassin=.9, dos1=1.6, dos2=2.6, thorax=3.7, cou=6.6).items()}
J['tete'] = V((0, -.235, 1.985)); J['coeur'] = V((-.045, -.060, 1.620))
# left side; the right arm hangs lower, see DROIT
COTES = dict(omoplate=(.09, -.07, 1.91), bras=(.305, -.075, 1.870), avant=(.450, .015, 1.500), main=(.395, -.315, 1.370), cuisse=(.145, .045, 1.150), jambe=(.225, -.125, .690), patte=(.250, .045, .150), orteil=(.262, -.125, .050))
DROIT = dict(avant=(.455, .040, 1.500), main=(.500, -.110, 1.140))
for k, (x, y, z) in COTES.items(): J[k + '_L'] = V((x, y, z)); x, y, z = DROIT.get(k, (x, y, z)); J[k + '_R'] = V((-x, y, z))
TETE = Matrix.Translation((0, -.365, 2.072)) @ Matrix.Rotation(rad(9), 4, 'X') @ Matrix.Scale(.91, 4)      # middle of the helmet, it looks along -Y
OEIL = V((.058, -.140, -.054)); REGARD = V((.30, -1, -.10)).normalized()

def cap(s, a): a = rad(a); return V((s * math.sin(a), -math.cos(a), 0))
def lie(a, b, t, t0, t1): k = min(max((t - t0) / (t1 - t0), 0), 1); k = k * k * (3 - 2 * k); return {a: 1 - k, b: k} if 0 < k < 1 else {b if k else a: 1.}

class Membre:
    """A limb seen as one line, from its root (0) to its end, with its thickness: roots and plates are laid on it, nothing starts or stops at a joint. a: 0 in front, 90 outwards."""
    def __init__(s, L, r, cote, os_, ref=(0, -1, 0)): s.L, s.r, s.s, s.os, s.ref, s.n = [V(p) for p in L], r, cote, os_, V(ref), len(L) - 1
    def p(s, u): return cr(s.L, u)
    def d(s, u): return (cr(s.L, min(u + .15, s.n)) - cr(s.L, max(u - .15, 0))).normalized()
    def cote(s, u, a):
        t = s.d(u); h = (s.ref - t * s.ref.dot(t)).normalized(); x = t.cross(h); x = x if x.x * s.s > 0 else -x; a = rad(a); return h * math.cos(a) + x * math.sin(a)
    def ray(s, u): return cr(s.r, min(max(u, 0), s.n))
    def peau(s, u, a, k=1.): return s.p(u) + s.cote(u, a) * s.ray(u) * k
    def tresse(s, n, r, tours, mats=('RACINE',), u=(0., None), pas=7, seg=5, k=(.72, .98), eperons=.3, court=.45, noeud=0.):
        """n twisted roots laid around the limb. tours: turns over its whole length; court: share of them that stop on the way; eperons: share of them that end as a broken stub standing out; noeud: how much they swell in knots, wander and leave the limb."""
        fin = s.n if u[1] is None else u[1]
        for i in range(n):
            a0 = i * 360 / n + R(-14, 14); u0 = u[0] + R(0, .12) * (fin - u[0]); u1 = fin; libre = R(0, 1) < court
            if libre: f = R(.45, .8) * (fin - u[0]); u0 = u[0] + R(0, 1) * (fin - u[0] - f); u1 = u0 + f
            q = R(*r) * (.85 if libre else 1); sens = 360 * tours * R(.75, 1.25); vague = R(0, tau); P, r_, us = [], [], []; dresse = libre and R(0, 1) < eperons * 2
            for j in range(pas):
                f = j / (pas - 1); v = u0 + (u1 - u0) * f; b = a0 + sens * (v - u[0]) / s.n + (10 + 20 * noeud) * math.sin(vague + 6 * f); h = (k[0] + (k[1] - k[0]) * min(f * 4, 1, (1 - f) * 4 + (.6 if libre else 0))) * R(.95 - .10 * noeud, 1.05 + .22 * noeud) + (.35 * max(f - .7, 0) / .3 if dresse else 0); P.append(s.p(v) + s.cote(v, b) * s.ray(v) * h); us.append(v); r_.append(q * R(.82, 1.22) * (1 + noeud * R(.5, 1.1) * (R(0, 1) < .3)) * (min(1, .45 + 2.2 * f) if libre else 1) * (max(.12, min(1, (1 - f) * 2.6)) if libre else 1))
            tube(P, r_, lambda t, us=us: s.os(le_long(us, t)), alea.choice(mats), seg=seg, sub=1, bouts=('rond', 'pointe' if libre else 'rond'), cretes=.10 if seg % 2 == 0 else 0, bosses=.16, tors=.3, sale=(.3, .3))
    def herisse(s, u0, u1, epines, echardes, radicelles, a=(0, 360)):
        """What breaks the outline: stubs of broken roots, splinters of bark half torn off, thin rootlets that hang."""
        for i in range(epines + echardes + radicelles):
            u = u0 + (u1 - u0) * ((i * .618 + R(0, .12)) % 1); b = R(*a); p, n, t, o = s.peau(u, b, .88), s.cote(u, b), s.d(u), s.os(u)
            if i < epines: d = (n + t * R(-1., .5) + V((R(-.3, .3), R(-.3, .3), R(-.3, .3)))).normalized(); l = R(.06, .125); r = R(.010, .018); tube([p, p + d * l * .5 + t * R(-.012, .012), p + d * l], [r, r * .70, .001], o, 'RACINE', seg=5, sub=1, bouts=('plat', 'pointe'), bosses=.25, sale=(.3, .0))
            elif i < epines + echardes: d = (t * signe() + n * R(.20, .55)).normalized(); l = R(.10, .20); lame([p + n * .010, p + n * .022 + d * l * .5, p + n * .022 + d * l], n, R(.028, .050), o, 'RACINE', e=.013, n=1, talon=.85)
            else: racine(p + n * .012, n * .8 + BAS, R(.08, .20), R(.005, .009), o, 'RACINE', n=3, seg=3)
    def coeur(s, mat='RACINE', k=.70, seg=7):
        n = s.n * 2; tube([s.p(i / 2) for i in range(n + 1)], [s.ray(i / 2) * k for i in range(n + 1)], lambda t: s.os(t * s.n), mat, seg=seg, sub=1, bouts=('rond', 'rond'), cretes=0, bosses=.12, sale=(1., 1.))
    def lamelle(s, u0, u1, a0, a1, k0, k1, os_, nu=8, nv=3, e=.008, crete=0., bombe=.0, mat='ACIER', **q):
        """Curved plate around the limb, from u0 to u1 along it, a0 to a1 around it, k0 to k1 metres away from its middle. crete: ridge in the middle, bombe: swelling half way down."""
        f = lambda u, v: s.p(u0 + (u1 - u0) * v) + s.cote(u0 + (u1 - u0) * v, a0 + (a1 - a0) * u) * (k0 + (k1 - k0) * v + crete * (1 - abs(2 * u - 1)) + bombe * math.sin(math.pi * min(max(v, 0), 1))); m = s.p((u0 + u1) / 2)
        return tole(f, nu, nv, e, os_, lambda p: p - m, mat, **q)

def clous(s, pts, os_, r=.0075):
    for u, v in pts: p, n = s(u, v); rivet(p, n, r * R(.85, 1.15), os_)
def fissure(s, u, v, du, dv, w, os_, n=7):
    """A crack that wanders from (u, v) by (du, dv)."""
    fente(s, [(u + du * k / (n - 1) + (R(-.07, .07) * dv if 0 < k < n - 1 else 0), v + dv * k / (n - 1) + (R(-.07, .07) * du if 0 < k < n - 1 else 0)) for k in range(n)], w * .72, os_)
def touffe(p, n, le, r, os_, k=2):
    """Moss that spreads along le: low tufts in a row, and the stain that commun/matieres.py grows around them."""
    x = n.cross(le).normalized()
    for i in range(k): q = p + le.normalized() * (i - (k - 1) / 2) * r * 1.5 + x * r * R(-.5, .5); motte(q - n * r * .06, n, r * R(.36, .52), os_, 'RACINE', .26, 2); TOUFFES.append((q, r * R(1.0, 1.35)))
def rameau(P, r, os_, mat='RACINE', seg=6, sub=2):
    """Dead branch: thick at the root, pointed, a little crooked."""
    P = [V(p) for p in P]; n = len(P) - 1; tube(P, [r * (1 - (k / n)) ** .7 + .002 for k in range(n)] + [.0008], os_, mat, seg=seg, sub=sub, bouts=('rond', 'pointe'), cretes=.10, bosses=.12, sale=(.5, .0))

# ------------------------------------------------------------ helmet
P_, W_, F_, B__, H_ = 2.35, .140, .168, .165, .212      # squareness, half width, front, back, height of the dome
def dome(phi, a, k=1.):
    """Point of the dome: phi 0 at the brow, 90 at the top; a 0 in front, 90 on its left. A sharp keel in front."""
    e = 2 / P_; g = lambda x: math.copysign(abs(x) ** e, x); c, z = g(math.cos(rad(phi))), g(math.sin(rad(phi))); a = rad((a + 180) % 360 - 180); x = W_ * c * g(math.sin(a)); y = -g(math.cos(a)) * c * (F_ if abs(a) < math.pi / 2 else B__); return quille(V((x, y, z * H_)) * k)
def quille(p): return p + V((0, -.024 * max(1 - abs(p.x) / .105, 0) * min(max(-p.y / .10, 0), 1), .010 * max(1 - abs(p.x) / .07, 0) * min(max(p.z / .12, 0), 1)))
TOUFFES = []
def heaume():
    t = 'tete'; q = lambda p: TETE @ V(p); o3 = TETE.to_3x3(); hors = lambda p: p - q((0, 0, -.02)); T3 = lambda f: (lambda u, v: q(f(u, v)))
    # black inside, and two live eyes behind the slit
    coque([[q((V((dome(0, a).x * .84 * w, dome(0, a).y * .80 * w, z)))) for a in range(0, 360, 30)] for z, w in ((-.200, .55), (-.110, .88), (-.02, .96), (.06, .93), (.13, .72), (.165, .35))], t, 'TROU')
    for s in (-1, 1): amande(q((s * OEIL.x, OEIL.y, OEIL.z)), o3 @ V((s * REGARD.x, REGARD.y, REGARD.z)), o3 @ V((s * -.30, 0, 1)), .046, .0200, t)
    # dome, keel over it, brow band
    d = tole(T3(lambda u, v: dome(2 + 86 * v, -138 + 276 * u)), 17, 6, .009, t, hors, dents=(0, 0, .03, .03), bosse=.0035, sale=(.5, .15))
    def ruban(u, v):      # band over the middle, from the brow to the nape
        x = .047 * (2 * u - 1) * (1 + .25 * v); c = (1 - abs(x / W_) ** P_) ** (1 / P_); ph = -4 + 128 * v; e = 2 / P_; g = lambda x: math.copysign(abs(x) ** e, x); C, S = g(math.cos(rad(ph))), g(math.sin(rad(ph))); return quille(V((x, -C * c * (F_ if C > 0 else B__), S * c * H_)) * 1.045)
    b = tole(T3(ruban), 5, 9, .010, t, hors, dents=(0, .06, .10, .10), bosse=.0025, sale=(.35, .2)); clous(b, [(u, v) for u in (.20, .80) for v in (.16, .34, .54, .74)], t, .0062)
    haut_ = lambda a: .042 - .006 * math.cos(rad(a)); bas_ = lambda a: -.004 - .030 * max(math.cos(rad(a)), 0) - .040 * max(1 - abs(a) / 15, 0)
    f = lambda u, v: (lambda a: (lambda p, z: V((p.x, p.y, 0)) * 1.075 + V((0, 0, z)))(dome(0, a), haut_(a) + (bas_(a) - haut_(a)) * v))(-130 + 260 * u)
    b = tole(T3(f), 21, 3, .012, t, hors, dents=(.05, .05, .02, .02), bosse=.0018, sale=(.25, .15)); clous(b, [(u, .36) for u in (.06, .16, .25, .34, .43, .57, .66, .75, .84, .94)], t, .0064)
    for s in (-1, 1):
        # cheek plate: a flat plane from the slit to the ear, pointed under the chin
        def joue(u, v, s=s):
            A = V((.0135, -.206 + .022 * v, -.086 + (-.290 + .086) * v)); C = V((.152 - .022 * v, .010 + .03 * v, -.036 + (-.146 + .036) * v)); p = A.lerp(C, u); m = math.sin(math.pi * min(max(u, 0), 1)); p += V((.42, -.90, 0)) * .034 * m; p.z += -.012 * m * v + .012 * m * (1 - v); return V((s * p.x, p.y, p.z))
        j = tole(T3(joue), 8, 5, .011, t, lambda p, s=s: o3 @ V((s * .6, -.8, 0)), dents=(.0, .07, .012, .05), bosse=.0030, sale=(.2, .45)); clous(j, [(.07, .22), (.07, .52), (.07, .80), (.90, .3), (.90, .7)], t, .0052)
        fissure(j, .24, .14, .12, .52, .014, t, 6); fissure(j, .55, .98, .06, -.30, .012, t, 3); fissure(j, .22, .98, .05, -.24, .010, t, 3); fissure(j, .80, .98, -.04, -.22, .010, t, 3); etoile(j, .64, .42, .007, t, 4)
        etoile(d, .5 + s * .165, .40, .0135, t, 5); fissure(d, .5 + s * .165, .40, s * .085, .14, .009, t); fissure(d, .5 + s * .165, .40, -s * .055, .20, .008, t); fissure(d, .5 + s * .165, .40, s * .03, -.32, .009, t); fissure(d, .5 + s * .235, .10, s * .02, .28, .007, t)
        etoile(b, .5 + s * .13, .70, .008, t, 5); fissure(b, .5 + s * .20, 1.0, s * .012, -.55, .007, t, 3)
        # ear: a boss on a strap of steel
        c = q(quille(dome(0, s * 104) * 1.10)); n = o3 @ V((s, .22, .05)).normalized(); h, x = base(n, o3 @ HAUT)
        for r0, r1, z0, z1 in ((.030, .027, .000, .012), (.016, .008, .010, .022)): tube([c + n * z0, c + n * z1], [r0, r1], t, 'ACIER', seg=9, sub=1, bouts=('plat', 'rond'), bosses=.03, haut=tuple(h), sale=(.8, .1))
        g = tole(T3(lambda u, v, s=s: V((s * (.147 + .004 * v), .010 + .075 * u + .012 * v, -.030 - .165 * v)) + V((0, .03 * v * u, 0))), 4, 5, .008, t, o3 @ V((s, 0, 0)), dents=(.04, .10, .12, .20), bosse=.003, sale=(.5, .9)); clous(g, [(.4, .18), (.45, .75)], t, .006)
    # roots: out of the nape, up the back of the skull, over the steel, and down to the collar
    def racines_(L, r, mat='RACINE', os_=t, seg=6): L = [q(p) for p in L]; n = len(L) - 1; tube(L, [r * x for x in ([.55, .95, 1.08, .95, 1.05, .9, .7, .45] if n > 3 else [.8, 1., .8, .5])[:n]] + [r * .10], os_, mat, seg=seg, sub=2, bouts=('rond', 'pointe'), cretes=.10, bosses=.23, tors=.3, sale=(.4, .1))
    for i in range(15):
        a = 104 + 152 * i / 14 + R(-4, 4); w = R(-14, 14); hz = R(38, 88) if i % 3 else R(18, 40); P = [V((dome(0, a).x * .70, dome(0, a).y * .55 + .03, -.27)), V((dome(0, a).x * .98, dome(0, a).y * 1.0, -.15))] + [dome(max(hz * f, 0), a + w * f, 1.08 + .05 * math.sin(3 * f + i)) for f in (.0, .35, .70, 1.)]; racines_(P, R(.017, .027))
    racines_([dome(12, -172, 1.12), dome(24, -140, 1.17), dome(30, -112, 1.18), dome(22, -84, 1.15), dome(8, -62, 1.12), dome(1, -50, 1.10)], .024); racines_([dome(48, -160, 1.10), dome(58, -120, 1.12), dome(44, -76, 1.10), dome(30, -58, 1.06)], .013, seg=5); racines_([dome(34, 175, 1.10), dome(40, 130, 1.13), dome(26, 98, 1.13), dome(6, 80, 1.10)], .018)
    for s, L in ((-1, ((-.150, .030, .02, .020), (-.140, .075, -.02, .017), (-.128, -.030, -.10, .015), (-.100, .11, -.05, .018))), (1, ((.150, .045, .00, .018), (.135, .095, -.03, .016), (.126, -.020, -.11, .013)))):
        for x, y, z, r in L:      # they hang under the helmet and enter the collar
            w = R(-.02, .02); P = [q((x, y, z)), q((x * 1.10, y - .015 + w, z - .08)), q((x * 1.02, y - .045, z - .17)), q((x * .92 + w, y - .040, z - .25)), q((x * .98, y - .07 - w, z - .33))]; tube(P, [r * .8, r, r * .86, r * .92, r * .15], melange('tete', 'cou', .45, .95), 'RACINE', seg=6, sub=2, bouts=('rond', 'pointe'), cretes=.08, bosses=.24, sale=(.2, .3))
    # branches: a great fork behind the right ear, a small one on the left, a thorn above the ear
    b0 = V((-.082, .100, .085)); b1 = V((-.105, .118, .200)); rameau([q(p) for p in ((-.050, .110, -.02), b0, b1, (-.165, .110, .290), (-.235, .085, .340), (-.300, .060, .385), (-.360, .050, .378))], .042, t); rameau([q(p) for p in (b1 + V((.004, 0, -.02)), (-.088, .125, .285), (-.098, .120, .360), (-.078, .112, .455))], .027, t)
    for p, d_, l, r in (((-.235, .085, .340), (-.35, 0, 1), .10, .011), ((-.094, .122, .335), (.85, -.1, .75), .085, .010), ((-.300, .060, .385), (-.25, -.2, 1), .065, .007), ((-.150, .112, .275), (.1, .8, .6), .07, .009), ((-.100, .115, .12), (-1, .1, .35), .085, .013)): p, d_ = V(p), V(d_).normalized(); rameau([q(p), q(p + d_ * l * .5 + V((.006, 0, 0))), q(p + d_ * l)], r, t, seg=5, sub=1)
    rameau([q(p) for p in ((.030, .075, .165), (.052, .085, .235), (.090, .085, .300), (.108, .080, .385))], .023, t); rameau([q(p) for p in ((.080, .086, .280), (.120, .080, .318), (.135, .075, .362))], .011, t, seg=5, sub=1); rameau([q(p) for p in ((.118, .055, .06), (.165, .060, .125), (.205, .055, .215))], .022, t); rameau([q(p) for p in ((.150, .058, .105), (.185, .040, .125))], .010, t, seg=4, sub=1)
    for p, r in (((-.045, .030, .205), .036), ((.012, .045, .208), .040), ((.050, .015, .192), .026), ((-.085, .055, .165), .030), ((-.118, .085, -.03), .034), ((-.062, -.025, .200), .030), ((-.108, .010, .150), .026)): p = V(p); motte(q(p), o3 @ (p + V((0, 0, .02))), r, t, 'RACINE', .30, 2); TOUFFES.append((q(p), r * 2.3))
    TOUFFES.append((q((-.13, .08, .04)), .06))
def amande(c, n, haut, a, b, os_):
    """Eye: an almond of light behind the slit; its uv are its own plane, -1 to 1."""
    c, n = V(c), V(n).normalized(); h, x = base(n, haut); m = 14; f = lambda t: (math.cos(t), math.copysign(abs(math.sin(t)) ** 1.35, math.sin(t))); C = [f(k * tau / m) for k in range(m)]; vs = [c + x * a * u * q + h * b * v * q + n * z for q, z in ((1., 0.), (.6, .007)) for u, v in C] + [c + n * .010, c - n * .008]; pl = [(u * q, v * q) for q in (1., .6) for u, v in C] + [(0, 0), (2, 2)]
    fs = [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)] + [(m + k, m + (k + 1) % m, 2 * m) for k in range(m)] + [((k + 1) % m, k, 2 * m + 1) for k in range(m)]; ajoute(vs, fs, 'OEIL', [[pl[i] for i in g] for g in fs], [(0, 0, 1)] * len(vs), os_)

# ------------------------------------------------------------ trunk
def torse():
    for ts in ((.0, .6, 1.2, 1.8, 2.4, 2.8), (5.3, 5.8, 6.4, 7., 7.6, 8.)): coque([[surf(t, a, {.6: .88, 1.2: .90, 1.8: .88, 2.4: .72, 2.8: .40, 5.3: .6}.get(t, .80)) for a in range(0, 360, 40)] for t in ts], lambda p: os_corps(min(range(81), key=lambda k: (corps(k / 10)[0] - V((0, p.y, p.z))).length) / 10), 'SOMBRE', sale=.6)
    coque([[surf(t, a, .84) for a in (-60, -40, -20, 0, 20, 45, 75, 105, 135)] + [surf(t, a, .62) for a in (125, 90, 50, 15, -20, -50)] for t in (1.9, 2.6, 3.3, 4., 4.7, 5.5)], lambda p: os_corps(min(range(18, 58), key=lambda k: (surf(k / 10, 0, .7) - V((0, p.y, p.z))).length) / 10), 'SOMBRE')      # back and left side, behind the heart
    # heart: a lump of light behind dark roots, and veins that carry it to the ribs
    c = J['coeur']; coque([[c + V((math.sin(i * tau / 8) * r * R(.84, 1.12), math.cos(i * tau / 8) * r * .8 * R(.84, 1.12), z)) for i in range(8)] for z, r in ((-.115, .012), (-.085, .044), (-.045, .066), (.000, .076), (.045, .070), (.085, .046), (.115, .012))], 'coeur', 'COEUR', lueur=lambda p: R(.05, .25))
    for i in range(13):
        t = 2.7 + 2.5 * ((i * .618) % 1); a = -R(35, 172); fin = surf(t, a, .86); d = V((R(-.6, .4), -R(.2, .9), R(-.8, .8))).normalized() * .055; m = (c + d).lerp(fin, .55) + V((R(-.03, .03), R(-.03, .03), R(-.045, .045))); tube([c + d * .7, (c + d).lerp(m, .6) + V((0, 0, R(-.02, .02))), m, fin], [R(.012, .017), .009, .0065, .002], os_corps(t), 'COEUR', seg=5, sub=2, bosses=.35, lueur=lambda u: .30 * (1 - u) + .02)
    for i in range(9): z = -.11 + .028 * i; p = c + V((R(.07, .12) * signe(), R(-.02, .07), z)); tube([p, p.lerp(c, .5) + V((0, -.055, z * .3)), c + V((R(-.05, .02), -.074, z * .7))], [.013, .011, .005], 'coeur', 'RACINE', seg=4, sub=2, bosses=.25)
    # ribs: open on his right, sloping down to the front; the left ones only show between the rags
    for s in (-1, 1):
        for i, t in enumerate((5.15, 4.74, 4.34, 3.95, 3.58, 3.22)):
            if s > 0 and i % 2 == 0: continue
            fin = (152, 160, 162, 158, 146, 122)[i] if s < 0 else (120, 128, 128, 120, 108, 96)[i]; P = []; bas = (.9, 1.05, 1.12, 1.10, 1.0, .85)[i]
            for k in range(9): f = k / 8; a = 18 + (fin - 18) * f; P.append(surf(t + .25 - bas * math.sin(min(f / .72, 1) * math.pi / 2) ** 1.2 + (.50 if i < 4 else .25) * (max(f - .55, 0) / .45) ** 1.8, s * a, 1.02 if k else .85) + V((0, 0, .003 * math.sin(k * 2 + i))))
            tube(P, [.0105, .0128, .0138, .0142, .0145, .0142, .0136, .0128, .0100], lambda u, t=t, bas=bas: os_corps(t + .25 - bas * min(u * 1.4, 1) * .9), 'OSC', seg=6 if s < 0 else 5, sub=1, aplati=1.12, haut=(0, 0, 1), bouts=('plat', 'rond'), sale=(.75, .35), bosses=.07, lueur=(lambda u: .004 + .045 * u * u) if s < 0 else 0)
    # breastbone of root, vertebrae in the open belly
    tube([surf(5.2, 180, .97), surf(4.4, 178, 1.0), surf(3.5, 176, 1.02), surf(2.7, 175, .98)], [.024, .021, .018, .010], os_corps(4.), 'RACINE', seg=6, sub=2, cretes=.1, bosses=.2)
    for i in range(3, 6): t = 1.55 + i * .24; k = corps(t); p = k[0] - k[1] * .030; os_long([p - V((0, 0, .016)), p + V((0, 0, .016))], .034 - .001 * i, os_corps(t), 'OSC', noeuds=1.12, seg=7, sale=(.6, .4))
    # belly: thick roots twisted around each other from the hips to the lowest ribs, one layer each way; none of them stops at the same height
    for i in range(18):
        s = 1 if i % 2 else -1; a = i * 20 + R(-8, 8); ouvert = -175 < (a + s * 30 + 180) % 360 - 180 < -40; t1 = R(2.45, 2.85) if ouvert else R(2.7, 3.6); tour = s * R(28, 58); v = R(0, tau); r = R(.026, .036)
        P = [surf(.75 + (t1 - .75) * f, a + tour * f + 9 * math.sin(v + 5 * f), (1.13 if s > 0 else 1.02) + .10 * math.sin(math.pi * f) + R(-.04, .04)) for f in (0, .22, .45, .70, 1.)]; tube(P, [r * .9, r * 1.1, r * R(.8, 1.3), r * .8, .002], lambda f, t1=t1: os_corps(.75 + (t1 - .75) * f), 'RACINE', seg=6 if s > 0 else 5, sub=2, bouts=('rond', 'pointe'), cretes=.09 if s > 0 else 0, bosses=.18, tors=.4, sale=(.2, .2))
    # mantle of roots: from the nape over the shoulders and down the back, thick, crossing each other; his right flank stays open
    for i in range(30):
        s = 1 if i % 2 else -1; a0 = s * (4 + 150 * ((i * .618) % 1)); t0 = R(6.7, 7.8); av = abs(a0); t1 = (R(1.4, 2.2) if i % 3 == 0 else R(2.8, 4.4)) if av < 48 else (R(5.0, 5.6) if s < 0 else R(4.2, 5.0)) if av < 125 else R(5.0, 5.6); derive = (s if i % 5 else -s) * (R(25, 75) if av < 48 else R(5, 22)); r = R(.025, .043) * (1 if av < 60 else .85); P, r_ = [], []; n = 7 if t1 < 2.5 else 5; vague = R(0, tau)
        for k in range(n): f = k / (n - 1); t = t0 + (t1 - t0) * f; P.append(surf(t, a0 + derive * f + 11 * math.sin(vague + 6 * f), 1.0 + (.20 if av < 60 else .10) * math.sin(f * math.pi) + .05 * R(-1, 1)) + (dehors(t, a0) * R(.02, .06) if k == n - 1 else V())); r_.append(r * (.7, 1., 1.15, .85, 1., .8, .3)[k] * R(.85, 1.15) if k < n - 1 else r * .1)
        tube(P, r_, lambda t, t0=t0, t1=t1: os_corps(t0 + (t1 - t0) * t), 'RACINE', seg=5, sub=2, bouts=('rond', 'pointe'), cretes=.10 if i % 3 else 0, bosses=.17, tors=.25, sale=(.3, .2))
    for i in range(6): a = 112 + 9 * i; u = R(-10, 10); tube([surf(6.3, a - u, 1.0), surf(5.0, a, 1.05), surf(3.9, a + u, 1.09), surf(2.9, a + u * 1.6, 1.05), surf(2.0 + .4 * (i % 2), a + u * .5, 1.10)], [.024, .030, .027, .022, .003], lambda t: os_corps(6.3 - 4 * t), 'RACINE', seg=5, sub=2, bouts=('rond', 'pointe'), cretes=.10 if i % 2 else 0, bosses=.2, tors=.4)      # the left half of the breast is closed
    for i in range(13): a = -170 + 340 * i / 12; p = surf(6.9, a, 1.12); n = dehors(6.9, a); q = surf(6.2 - .5 * (i % 2), a + R(-20, 20), 1.12) + n * .012; tube([surf(7.6, a, .9), p, q, q + BAS * .05 + n * R(.0, .05)], [.020, .024, .019, .003], os_corps(6.8), 'RACINE', seg=5, sub=2, bouts=('rond', 'pointe'), cretes=.1, bosses=.18)      # collar of roots around the neck
    # what is left of the cuirass: torn pieces on the breast, the collar and the back
    for t0, t1, a0, a1, k, nu, nv in ((6.5, 5.25, -178, -120, 1.13, 6, 3), (6.9, 6.0, -128, -70, 1.18, 5, 3), (6.6, 4.4, 172, 118, 1.12, 6, 4), (6.9, 5.9, 128, 72, 1.18, 5, 3), (5.4, 4.2, 122, 78, 1.10, 5, 3), (5.9, 4.4, 34, -22, 1.17, 6, 4), (3.3, 2.2, 60, 6, 1.16, 6, 3)):
        s_ = tole(lambda u, v, t0=t0, t1=t1, a0=a0, a1=a1, k=k: surf(t0 + (t1 - t0) * v, a0 + (a1 - a0) * u, k), nu, nv, .008, os_corps((t0 + t1) / 2), lambda p: p - corps(5.)[0], dents=(.10, .24, .14, .14), bosse=.006); clous(s_, [(.16, .2), (.82, .22)], os_corps((t0 + t1) / 2)); etoile(s_, R(.35, .65), R(.4, .6), R(.010, .018), os_corps((t0 + t1) / 2))
    # belt: three roots braided over the top of the loincloth and of the blades, rags folded over them
    for k in range(3): ph = k * tau / 3; tube([ceinture(i * 24, 1.07 + .075 * math.cos(ph + 4.2 * i * tau / 15)) + V((0, 0, .032 * math.sin(ph + 4.2 * i * tau / 15) + R(-.006, .006))) for i in range(16)], [R(.020, .030) for _ in range(16)], 'bassin', 'RACINE', seg=6, sub=1, bouts=('plat', 'plat'), cretes=.10, bosses=.17)
    for i, (a, l) in enumerate(((158, .26), (-172, .20), (-128, .24), (112, .22), (30, .24), (-48, .22))): toile(f'pli{i}', 'bassin', ceinture(a - 13, 1.24) + V((0, 0, .022)), ceinture(a + 13, 1.24) + V((0, 0, .030)), l, 0, 5, 4, None, 1.3, .010, dents=.35, dehors_=tuple(ceinture(a, 2.) - ceinture(a, 1.)), sale=(.4, .8))
    for a, l in ((-104, .12), (-128, .15), (-150, .12), (96, .14), (148, .10)): p = ceinture(a, 1.10); n = dehors(1.35, a); ronce(p, n + V((0, 0, .35)), l, .010, 'bassin', 'RACINE', courbe=(0, 0, .3), rameaux=3)
    for t, a, r in ((1.75, -78, .055), (1.7, 150, .035), (6.9, -52, .060), (7.2, -104, .045), (6.7, 66, .055), (7.0, 14, .045)): touffe(surf(t, a, 1.17), dehors(t, a), surf(t - .2, a + 8) - surf(t, a), r, os_corps(t))
    # a dead branch on the right shoulder, thorns on the left one
    for P, r in ((((-.13, -.02, 1.96), (-.20, .03, 2.04), (-.29, .04, 2.075), (-.37, .03, 2.13), (-.40, .02, 2.20)), .030), (((-.27, .04, 2.07), (-.34, .07, 2.075), (-.43, .08, 2.095)), .015), (((-.33, .035, 2.10), (-.31, .03, 2.17), (-.33, .02, 2.22)), .012), (((.16, .02, 1.97), (.24, .05, 2.04), (.30, .06, 2.14)), .026), (((.20, .03, 2.0), (.29, .02, 2.05)), .013), (((.05, .10, 1.98), (.06, .17, 2.06), (.04, .20, 2.15)), .018), (((-.08, .10, 1.95), (-.11, .18, 2.0), (-.12, .22, 2.08)), .014)): rameau(P, r, 'thorax')

# ------------------------------------------------------------ arms
MEMBRES = {}
def bras(s):
    c = 'L' if s > 0 else 'R'; S, E, W = (J[n + '_' + c] for n in ('bras', 'avant', 'main')); om, br, av, ma = (n + c for n in ('omoplate_', 'bras_', 'avant_', 'main_')); f = (W - E).normalized()
    def w(u):
        if u < 1: return lie(om, br, u, -.1, .5)
        return lie(br, av, u, 1.55, 2.45) if u < 3.6 else {av: 1.}
    M = MEMBRES['bras_' + c] = Membre([S + V((-s * .03, 0, .03)), S.lerp(E, .5) + V((s * .012, 0, 0)), E, E.lerp(W, .5), W - f * .015], [.104, .096, .080, .082, .062], s, w)
    tube([surf(5.9, s * 60, .6), S + V((-s * .08, 0, .02)), S], [.10, .10, .085], om, 'SOMBRE', seg=8, sub=1, bouts=('rond', 'rond')); M.coeur(); M.tresse(9, (.024, .035), .80, u=(.1, None), pas=8, eperons=.35, court=.4, noeud=.6); M.tresse(6, (.013, .021), -.5, u=(.3, None), pas=6, k=(.98, 1.16), eperons=.7, court=.8, noeud=.6); M.herisse(1.0, 3.1, *((12, 9, 8) if s < 0 else (4, 3, 3)))
    # shoulder: one big torn plate, three smaller ones under it, along the arm
    sh = Membre([S + V((-s * .10, 0, .055)), S + V((s * .015, 0, .045)), S.lerp(E, .30) + V((s * .02, 0, 0)), S.lerp(E, .62)], [.1] * 4, s, None); P = lambda k: {om: 1 - k, br: k}
    for u0, u1, a0, a1, k0, k1, k, nu, nv in ((2.35, 2.95, -28, 192, .118, .142, 1., 8, 3), (1.85, 2.55, -36, 200, .126, .154, .9, 9, 3), (1.35, 2.10, -42, 206, .130, .164, .6, 10, 3)): p = sh.lamelle(u0, u1, a0, a1, k0, k1, P(k), nu, nv, dents=(.05, .34, .06, .06), bosse=.006, sale=(.6, .25)); clous(p, [(.14, .25), (.86, .25)], P(k))
    p = sh.lamelle(.42, 1.80, -40, 176, .092, .176, P(.35), 11, 5, e=.010, bombe=.016, crete=.018, dents=(.10, .42, .07, .07), bosse=.009, sale=(.3, .2)); clous(p, [(.10, .55), (.28, .74), (.72, .72), (.9, .5)], P(.35), .009); etoile(p, .30, .45, .020, P(.35), 7); fissure(p, .30, .45, .10, .38, .010, P(.35)); etoile(p, .60, .62, .014, P(.35)); fissure(p, .16, .95, .04, -.35, .012, P(.35), 3)
    p = sh.lamelle(.0, .75, -10, 150, .050, .105, P(.1), 7, 3, dents=(.1, .30, .1, .1), bosse=.006)
    for i in range(12):      # shards that stand between the plates, and roots thrown over the shoulder from the neck
        a = -60 + 270 * ((i * .618) % 1); u = R(.2, 1.9); v = sh.cote(u, a); d_ = sh.d(u); q_ = sh.p(u) + v * R(.10, .135); l = R(.11, .20); lame([q_, q_ + d_ * l * .55 + v * .030, q_ + d_ * l + v * R(.045, .085)], v, R(.034, .058), P(.4), 'RACINE', e=.016, n=2, plis=2, talon=.8)
    for i in range(7): a = 40 + 25 * i + R(-8, 8); p0 = surf(7.0, s * (108 - 15 * i), 1.02); tube([p0, sh.p(.15) + sh.cote(.15, a) * .125, sh.p(.75) + sh.cote(.75, a + 8) * .172, sh.p(1.25) + sh.cote(1.25, a + 20) * .185, sh.p(1.6) + sh.cote(1.6, a + 26) * .205], [.022, .034, .030, .021, .002], lambda t: {'cou': .3, om: .7} if t < .2 else lie(om, br, t, .3, 1.), 'RACINE', seg=5, sub=2, bouts=('rond', 'pointe'), bosses=.18, tors=.3)
    # elbow, forearm, cuff
    p = M.lamelle(1.55, 2.45, 95, 265, .088, .092, {br: .5, av: .5}, 6, 3, bombe=.022, crete=.010, dents=(.14, .20, .06, .06)); clous(p, [(.2, .3), (.8, .3)], {br: .5, av: .5}); a = M.cote(2., 180); q = M.p(2.); lame([q + a * .07, q + a * .12 + V((0, 0, .06)), q + a * .135 + V((0, 0, .15))], a, .055, {br: .4, av: .6}, 'ACIER', e=.012, n=2, talon=1.)      # spike of the elbow
    for u0, u1, a0, a1, k0, k1, nu in ((2.55, 3.15, 20, 235, .096, .094, 8), (3.00, 3.62, 5, 215, .098, .088, 8)): p = M.lamelle(u0, u1, a0, a1, k0, k1, av, nu, 3, dents=(.08, .22, .08, .08), crete=.006); clous(p, [(.12, .3), (.88, .3), (.5, .2)], av); etoile(p, R(.3, .7), .55, .012, av)
    p = M.lamelle(3.50, 4.0, -20, 230, .080, .104, av, 9, 3, dents=(.04, .30, .06, .06)); clous(p, [(.2, .3), (.5, .3), (.8, .3)], av)
    for i in range(5): a = R(0, 360); u = R(1.4, 3.4); p = M.peau(u, a, 1.05); racine(p, M.cote(u, a) + BAS, R(.08, .20), R(.005, .008), M.os(u), 'RACINE', n=3, seg=3)
    for u, a, r in ((2.1, 20, .045), (1.1, 40, .040)): touffe(M.peau(u, a, 1.10), M.cote(u, a), M.d(u), r, M.os(u))

# a fist closed on a bar: A along the bar on the side of the thumb, forearm F. The bar lies aslant in the palm, as in a real grip
BIAIS = 25
def poing(G, A, F, s):
    """Frame of the hand whose fist holds at G a bar of direction A when the forearm comes along F. Returns (matrix with columns a: across the knuckles, k: from the wrist to the knuckles, p: out of the palm)."""
    A = A.normalized(); k = F - A * F.dot(A); k = k.normalized(); p = (k.cross(A) if s > 0 else A.cross(k)).normalized(); b = rad(BIAIS); a, k = A * math.cos(b) - k * math.sin(b), k * math.cos(b) + A * math.sin(b); return Matrix((a, k, p)).transposed()
POIGNET = V((0, -.098, -.030))                                                  # the wrist in this frame, the middle of the fist is at 0
def poignee(s, G, A, F, r):
    """Models the fist: r radius of the bar."""
    c = 'L' if s > 0 else 'R'; ma = 'main_' + c; H = poing(G, A, F, s); q = lambda a, k, p: G + H @ V((a, k, p)); b = math.tan(rad(BIAIS)); W = q(*POIGNET); J['main_' + c] = W; J['paume_' + c] = q(0, .02, -.03); rg = r + .019
    tube([q(0, -.115, -.030), q(0, -.070, -.040), q(.004, -.020, -.046), q(0, .018, -.040)], [.040, .046, .047, .032], ma, 'RACINE', seg=8, sub=1, bouts=('rond', 'rond'), aplati=1.10, haut=tuple(H @ V((1, 0, 0))), bosses=.10, cretes=.05)
    for i in range(4):
        x = .039 - .0265 * i; d = x * b * .9; rf = .0140 - .0008 * i; at = lambda an, k=1.: q(x + .003 * math.sin(an), d + math.sin(rad(an)) * rg * k, -math.cos(rad(an)) * rg * k)
        tube([q(x * .6, -.085, -.044), q(x * .85, -.045, -.053), at(18, 1.10)], [rf * .7, rf * .85, rf * .95], ma, 'RACINE', seg=5, sub=1, bouts=('rond', 'rond'), bosses=.12)      # bones of the back of the hand
        tube([at(18, 1.08), at(52, 1.05), at(88, 1.06), at(128, 1.02), at(165, 1.03), at(205, 1.0), at(238, .98)], [rf * 1.20, rf * .92, rf * 1.16, rf * .90, rf * 1.05, rf * .80, rf * .25], ma, 'RACINE', seg=6, sub=1, bouts=('rond', 'pointe'), bosses=.08, cretes=.05, sale=(.2, .4))
    tube([q(.020, -.088, -.026), q(.052, -.062, -.012), q(.056, -.040, rg * .75), q(.046, -.006, rg * 1.18), q(.036, .024, rg * 1.02)], [.019, .0185, .0165, .0150, .004], ma, 'RACINE', seg=6, sub=2, bouts=('rond', 'pointe'), bosses=.10, cretes=.05)
    f = lambda u, v: q((u - .5) * .098, -.108 + .115 * v, -.062 - .010 * math.sin(math.pi * u) - .008 * math.sin(math.pi * v)); p = tole(f, 5, 3, .007, ma, H @ V((0, 0, -1)), dents=(.05, .25, .06, .06), bosse=.003); clous(p, [(.2, .3), (.8, .3)], ma, .006)      # plate on the back of the hand
    for i in range(4): x = .039 - .0265 * i; p = q(x, x * b * .9 + .030, -rg * 1.05); n = H @ V((0, .75, -.66)); plaque([p + H @ V((dx, dy * .66, dy * .75)) for dx, dy in ((-.012, -.014), (.012, -.014), (.013, .010), (0, .020), (-.013, .010))], .006, ma, 'ACIER', dehors=n, dents=.12, coupe=1)

# ------------------------------------------------------------ legs
def os_jambe(c):
    def w(u):
        if u < 1: return lie('bassin', 'cuisse_' + c, u, -.3, .5)
        if u < 3.2: return lie('cuisse_' + c, 'jambe_' + c, u, 1.55, 2.45)
        return lie('jambe_' + c, 'patte_' + c, u, 3.55, 4.35)
    return w
ORTEILS = ((-42, .235, .030), (-17, .300, .036), (9, .325, .038), (34, .300, .034), (62, .225, .029))      # angle from the front, > 0 outwards; reach; thickness
def jambe(s):
    c = 'L' if s > 0 else 'R'; H, G, P = (J[n + '_' + c] for n in ('cuisse', 'jambe', 'patte')); cu, ja, pa, ob = (n + c for n in ('cuisse_', 'jambe_', 'patte_', 'orteil_')); sol = V((P.x + s * .004, P.y - .01, .0))
    M = MEMBRES['jambe_' + c] = Membre([H + V((0, 0, .03)), H.lerp(G, .52) + V((0, -.012, 0)), G, G.lerp(P, .48) + V((0, .018, 0)), P, sol + V((0, 0, .03))], [.138, .130, .106, .108, .090, .108], s, os_jambe(c))
    M.coeur(); M.tresse(9, (.030, .046), .85, u=(.0, None), pas=8, k=(.74, .96), eperons=.3, court=.35, noeud=.7); M.tresse(8, (.016, .028), -.55, u=(.9, 4.9), pas=6, k=(1.0, 1.16), eperons=.8, court=.8, noeud=.7); M.herisse(1.5, 4.6, 12, 9, 8)
    # foot: toes of root that spread from under the ankle, claws of bare wood, a heel
    for i, (a, l, r) in enumerate(ORTEILS):
        d = cap(s, a); p = P + V((0, 0, -.02)); B_ = sol + V((0, 0, 0)); L = [p + d * .015 + V((0, 0, .05)), B_ + d * .060 + V((0, 0, .098)), B_ + d * l * .45 + V((0, 0, .062)), B_ + d * l * .72 + V((0, 0, r * .95)), B_ + d * l * .90 + V((0, 0, r * .70)), B_ + d * l * 1.12 + V((0, 0, .004))]
        x = lambda t: lie(pa, ob, t, .42, .66); tube(L, [r * .9, r * 1.05, r, r * .98, r * .74, .001], x, 'RACINE', seg=5, sub=2, bouts=('rond', 'pointe'), cretes=.07, bosses=.12, sale=(.3, .1), haut=(0, 0, 1))
        q = L[4]; e = L[5]; tube([q - d * .035 + V((0, 0, .004)), q + d * .01 + V((0, 0, .008)), e + d * .012 + V((0, 0, .001))], [r * .84, r * .70, .0008], ob, 'RACINE', seg=5, sub=1, bouts=('rond', 'pointe'), bosses=.08, sale=(.6, .0))      # claw
    for a, l, r in ((158, .150, .032), (205, .130, .028), (110, .135, .026), (250, .12, .024)): d = cap(s, a); tube([P + V((0, 0, .03)), sol + d * .06 + V((0, 0, .085)), sol + d * l * .8 + V((0, 0, r * .8)), sol + d * l * 1.25 + V((0, 0, .004))], [r, r * 1.05, r * .9, .001], pa, 'RACINE', seg=5, sub=2, bouts=('rond', 'pointe'), cretes=.07, bosses=.14)
    coque([[sol + cap(s, a) * r * q + V((0, -.015, z)) for a in range(0, 360, 45)] for z, r in ((.012, .085), (.05, .095), (.11, .070)) for q in (1,)], pa, 'SOMBRE')
    # sabaton: four blades, each one lifted over the next, from the shin to the toes, a cuff around the ankle
    for y0, z0, y1, z1, w0, w1, os_ in ((-.200, .092, -.300, .052, .104, .124, {ob: 1.}), (-.145, .128, -.243, .088, .102, .130, {pa: .5, ob: .5}), (-.088, .168, -.186, .122, .092, .126, {pa: .85, ob: .15}), (-.028, .222, -.128, .158, .080, .114, {pa: 1.})):
        f = lambda u, v: sol + V((s * (2 * u - 1) * (w0 + (w1 - w0) * v), y0 + (y1 - y0) * v + .085 * abs(2 * u - 1) ** 1.8, z0 + (z1 - z0) * v - (z0 + (z1 - z0) * v) * .62 * abs(2 * u - 1) ** 2.2 + .016 * (1 - abs(2 * u - 1)))); p = tole(f, 7, 3, .009, os_, (0, -.5, 1), dents=(.05, .46, .10, .10), bosse=.006, sale=(.9, .3)); clous(p, [(.2, .3), (.8, .3)], os_)
    p = M.lamelle(3.72, 4.25, -105, 105, .108, .122, {ja: .5, pa: .5}, 8, 3, crete=.016, dents=(.10, .24, .06, .06), sale=(.6, .3)); clous(p, [(.2, .35), (.5, .3), (.8, .35)], {ja: .5, pa: .5})
    # knee: a shield of five sides with a sharp ridge, standing out
    d = V((s * .10, -1, .10)).normalized(); h, x = base(d, HAUT); k = G + d * .126; w = lambda v: cr((.040, .122, .130, .100, .022), v * 4)
    f = lambda u, v: k + h * (.128 - .262 * v) + x * (2 * u - 1) * w(v) + d * (.050 * (1 - abs(2 * u - 1)) + .034 * (1 - min(abs(v - .47) / .5, 1)) - .012 - .060 * abs(2 * u - 1) ** 2 - .10 * (v - .45) ** 2); p = tole(f, 7, 5, .010, {cu: .45, ja: .55}, d, dents=(.02, .04, .03, .03), bosse=.0045, sale=(.3, .2)); clous(p, [(.10, .28), (.90, .28), (.08, .62), (.92, .62)], {cu: .45, ja: .55}, .008)
    if s < 0: etoile(p, .52, .45, .024, {cu: .45, ja: .55}, 7); fissure(p, .52, .45, .20, .30, .010, {cu: .45, ja: .55}); fissure(p, .52, .45, -.25, -.22, .008, {cu: .45, ja: .55})
    else: etoile(p, .3, .6, .014, {cu: .45, ja: .55}); fissure(p, .3, .6, .3, -.3, .007, {cu: .45, ja: .55})
    # greaves: one plate and a half on the left shin, a remnant on the right one
    for u0, u1, a0, a1, k0, k1, nv in (((2.40, 3.25, -70, 82, .122, .126, 4), (3.10, 3.70, -58, 74, .118, .120, 3)) if s > 0 else ((2.75, 3.45, 38, 140, .126, .122, 3),)): p = M.lamelle(u0, u1, a0, a1, k0, k1, ja, 7, nv, crete=.018, dents=(.08, .28, .10, .10), sale=(.4, .4)); clous(p, [(.15, .22), (.85, .22)], ja); etoile(p, .35, .5, .015, ja); fissure(p, .6, .95, .08, -.5, .010, ja)
    # tassets: blades of steel over the hip, the lower they are the more they follow the thigh
    T = Membre([surf(1.25, s * 78, .75) + V((0, 0, .03)), H + V((s * .030, -.012, -.02)), H.lerp(G, .42) + V((s * .045, -.012, 0)), H.lerp(G, .78) + V((s * .045, -.01, 0))], [.1] * 4, s, None)
    lien = lambda u: min(max(.10 + .36 * u, .12), .82)
    for u0, u1, a0, a1, k0, k1, k, nu in ((1.66, 2.50, -22, 150, .170, .232, .82, 9), (1.00, 1.88, -32, 166, .158, .222, .55, 10), (.05, 1.18, -46, 186, .078, .204, .25, 10)): o_ = {'bassin': 1 - k, cu: k}; p = T.lamelle(u0, u1, a0, a1, k0, k1, o_, nu, 3, e=.009, crete=.014, dents=(.12, .46, .10, .10), bosse=.010, sale=(.6, .3)); clous(p, [(.10, .32), (.36, .30), (.64, .30), (.90, .32)], o_, .008); etoile(p, R(.25, .4), .55, .016, o_); fissure(p, R(.55, .8), .97, .03, -.4, .012, o_, 3)
    # over the blades: roots that fall from the belt, rags stuck to the steel
    acier_ = lambda u: .095 + .135 * min(max(u, 0) / 1.15, 1); w_ = lambda u: {'bassin': 1 - lien(u), cu: lien(u)}
    for i in range(7): a = -24 + 31 * i + R(-7, 7); u1 = R(.75, 2.0); r = R(.013, .022); vr = R(-26, 26); us = [u1 * f for f in (0, .3, .65, 1.)]; tube([ceinture(180 - s * min(max(a, 8), 172), 1.02)] + [T.p(u) + T.cote(u, a + vr * u / u1) * (acier_(u) + r * .7 + R(0, .012)) for u in us[1:]], [r, r * 1.15, r * .9, .001], lambda t, u1=u1: w_(u1 * t), 'RACINE', seg=5, sub=2, bouts=('rond', 'pointe'), bosses=.2, tors=.3)
    for i, (a, l, n) in enumerate(((62, 1.75, 5), (118, 2.05, 7), (158, 1.5, 5))): toile(f'plaque{i}', None, V(), V((1, 0, 0)), 1., 0, n, 5, None, 1.3, .010, dents=.34, dehors_=(s, 0, 0), sale=(.4, .9), chute=lambda u, t, a=a, l=l, n=n: T.p(.05 + l * t) + T.cote(.05 + l * t, a + (u - .5) * n * 7.5) * (acier_(l * t) + .022), poids=lambda p, t, l=l: w_(l * t))
    for u, a, r in ((2.42, 38, .055), (2.62, -35, .050), (2.75, 85, .045), (4.15, 25, .040)): touffe(M.peau(u, a, 1.10), M.cote(u, a), M.d(u), r, M.os(u))

# ------------------------------------------------------------ cloth: strips that share chains of bones, worked out by the springs
TOILES = []
def toile(nom, par, a, b, l, os_, n, nv=6, pointe=None, plis=2., creux=.018, e=.0045, avance=(0, 0, 0), dents=.22, dehors_=None, larg=1.0, mat='TISSU', dans=.12, trous=(), chute=None, poids=None, sale=(.25, .6)):
    """Torn cloth hanging from a-b. l: length, os_: bones of its chain (0: it only follows par), n: points across, pointe(u): length of the strands, 0 to 1; plis: folds; avance: drift of its bottom; dans: share of the top that is stuck to par; dents: how far up it is torn between two long points; trous: cells (row, column) where it is torn.
    chute(u, t): its shape, instead of falling straight from a-b; poids(p, t): its weights, instead of its own chain."""
    a, b = V(a), V(b); A = a.lerp(b, .5); d = (b - a); hors = V(dehors_) if dehors_ is not None else V((A.x, A.y, 0)); hors = hors.normalized(); av = V(avance); noms = [f'toile_{nom}{k}' for k in range(os_)]
    if os_: TOILES.append((noms, [A + BAS * l * k / os_ + av * k / os_ for k in range(os_ + 1)], par))
    chute = chute or (lambda u, t: a + d * (.5 + (u - .5) * (1 - (1 - larg) * t)) + BAS * l * t + av * t); pointe = pointe or (lambda u: 1 - .4 * abs(2 * u - 1)); ph = R(0, tau); q_ = alea.randrange(2)
    env = [pointe(j / (n - 1)) for j in range(n)]; court = [max(x * (1 - dents * R(.8, 1.9)), .10) for x in env]; lon = [x * R(.90, 1.04) if (j + q_) % 2 or R(0, 1) < .12 else c + .02 for j, (x, c) in enumerate(zip(env, court))]
    w = lambda p, t: poids(p, t) if poids else os_toile(noms, par, t, dans); P, T_ = [], []
    for i in range(nv):
        P.append([]); T_.append([])
        for j in range(n):
            u = j / (n - 1); t = lon[j] if i == nv - 1 else court[j] * (i + (R(-.22, .22) if i else 0)) / (nv - 2); k = (.62 * math.sin(ph + (u + .10 * t) * plis * tau) + .38 * math.sin(2.3 * ph + (u - .22 * t) * plis * 2.17 * tau)) * (.45 + .85 * min(t * 1.8, 1)); bord = R(0, .45) if i and j in (0, n - 1) else 0
            u += ((bord if j == 0 else -bord if j == n - 1 else 0) + R(-.24, .24) * (i > 0)) / (n - 1); P[-1].append(chute(u, t) + hors * (creux * k + .006 * math.sin(9 * t + ph))); T_[-1].append(t)
    k0 = len(F.B.f); nappe(P, e, lambda u, v: (lambda i, j: w(P[i][j], T_[i][j]))(round(v * (nv - 1)), round(u * (n - 1))), mat, hors, sale=sale); percer(k0, n, trous)
    for j in range(0, n, 2): racine(P[-1][j] - (P[-1][j] - P[-2][j]).normalized() * .012, BAS + V((R(-.25, .25), R(-.25, .25), 0)), l * R(.04, .13), R(.0040, .0075), w(P[-1][j], T_[-1][j]), mat, n=2, seg=3)
def os_toile(noms, par, t, dans=.12):
    """Weights along a chain, from its parent (t 0) to its end (t 1)."""
    p0 = par if isinstance(par, dict) else {par: 1.}; n = len(noms)
    if not n or t < dans * .4: return p0
    if t < dans: z = (t / dans - .4) / .6; return {**{q: (1 - z) * y for q, y in p0.items()}, noms[0]: z}
    x = t * n; k = round(x)
    if 0 < k < n and abs(x - k) < .35: z = (x - k + .35) / .7; return {noms[k - 1]: 1 - z, noms[k]: z}
    return {noms[min(int(x), n - 1)]: 1.}
def percer(k0, m, trous):
    """Three-cornered tears in the sheet that nappe() has just laid from face k0 on, m points across: half of a cell goes, front and back, and its three sides are closed."""
    B = F.B
    for i, j in trous:
        k = k0 + 2 * (i * (m - 1) + j); f, g = B.f[k], B.f[k + 1]; T = min(g) - min(f); u, u_ = dict(zip(f, B.uv[k])), dict(zip(g, B.uv[k + 1])); h = (i + j) % 2; r = f[h:] + f[:h]; garde, perd = r[:3], (r[2], r[3], r[0])
        B.f[k] = garde; B.uv[k] = [u[x] for x in garde]; B.f[k + 1] = tuple(x + T for x in garde[::-1]); B.uv[k + 1] = [u_[x + T] for x in garde[::-1]]
        for p, q in zip(perd, perd[1:] + perd[:1]): B.f.append((p, q, q + T, p + T)); B.m.append(B.m[k]); B.uv.append([u[p], u[q], (u[q][0] + .01, u[q][1] + .01), (u[p][0] + .01, u[p][1] + .01)]); B.dessous.append(False)
# loincloth: every layer in front follows the same three chains, one over each thigh and one between them, so that a thigh lifts its own side and no layer goes through another
PAN = .165; LONG = .94
def V_(c, p=.55): return lambda u: 1 - p * abs(2 * (u - c)) ** 1.15
def pagne():
    lignes = {}; lisse = lambda x: x * x * (3 - 2 * x)
    for n, x, y in (('R', -PAN, (-.112, -.246, -.360, -.352)), ('C', 0., (-.150, -.205, -.262, -.270)), ('L', PAN, (-.112, -.246, -.360, -.352))): lignes[n] = P = [V((x * (1 + .14 * k), y[k], 1.325 - LONG * k / 3)) for k in range(4)]; TOILES.append(([f'toile_pagne_{n}{k}' for k in range(3)], P, 'bassin'))
    def melange_(x): h = lisse(min(abs(x) / PAN, 1)); return h, 'L' if x > 0 else 'R'
    def tombe(p, s):
        if abs(p.x) > PAN * .8: p.y -= (p.y + .088) * min(s / .12, 1) * .90      # its outer edge comes round the front of the thigh instead of following the belt backwards
        h, c = melange_(p.x); f = lambda n: (lambda L, q: cr(L, min(q, 3)) + BAS * max(q - 3, 0) * LONG / 3 - L[0])(lignes[n], s / LONG * 3); return p + f('C').lerp(f(c), h)
    def poids(p, s):
        h, c = melange_(p.x); o = {}
        for n, k in (('C', 1 - h), (c, h)):
            for q, y in os_toile([f'toile_pagne_{n}{i}' for i in range(3)], 'bassin', min(s / LONG, 1)).items():
                if k * y > 0: o[q] = o.get(q, 0) + k * y
        return o
    def pan(nom, a0, a1, k, l, n, nv, pointe, trous, larg=1., **q): toile(nom, 'bassin', V(), V((1, 0, 0)), l, 0, n, nv, pointe, dehors_=(0, -1, 0), trous=trous, chute=lambda u, t: (lambda p: tombe(V((p.x * (1 + (larg - 1) * t), p.y, p.z)), l * t))(ceinture(a0 + (a1 - a0) * u, k)), poids=lambda p, t: poids(p, l * t), **q)
    pan('langue', 180 - 54, 180 + 50, 1.00, .99, 13, 8, V_(.46, .66), ((2, 3), (3, 5), (4, 4), (4, 8), (2, 9), (5, 6), (5, 9), (2, 6)), 1.30, plis=1.9, creux=.036, dents=.20, sale=(.0, .35))
    for s in (-1, 1): pan('pan_' + 'RL'[s > 0], 180 - s * 4, 180 - s * 92, .88, .90 if s < 0 else .84, 10, 7, lambda u: (1.0, .93, .80)[0 if u < .5 else 1 if u < .8 else 2], ((3, 5), (2, 7), (4, 2), (4, 6), (1, 4)) if s < 0 else ((3, 3), (4, 6), (2, 6), (4, 1)), 1.12, plis=2.2, creux=.020, dents=.26, sale=(.75, 1.))
def tissus():
    pagne()      # a long pale tongue over two darker, wider pieces
    toile('dos', 'bassin', ceinture(-46, .95), ceinture(46, .95), .90, 3, 11, 7, lambda u: 1 - .35 * abs(2 * u - 1), 2.0, .040, avance=(0, .06, 0), dehors_=(0, 1, 0), larg=1.15, dents=.28, trous=((3, 3), (2, 7)), sale=(.6, 1.))
    for s, c in ((1, 'L'), (-1, 'R')):      # rags under the blades of the hips and behind the thighs
        H, G = J['cuisse_' + c], J['jambe_' + c]; k = {'bassin': .45, 'cuisse_' + c: .55}; m = H.lerp(G, .46)
        toile('hanche_' + c, k, m + V((s * .175, -.11, .02)), m + V((s * .185, .10, .03)), .54, 2, 8, 6, None, 1.6, .016, dents=.36, dehors_=(s, 0, 0), sale=(.5, .9)); toile('fesse_' + c, k, m + V((s * .17, .13, .05)), m + V((s * -.04, .19, .05)), .62, 2, 8, 7, None, 1.5, .018, dents=.34, dehors_=(s * .5, 1, 0), trous=((3, 3),), sale=(.5, .9))
    # scarf: twisted around the neck, its ends torn over the left breast
    for t, l, h in ((6.75, 1.0, .0), (6.25, 1.1, 2.1)):
        n = 17; P = [[surf(t - l * (i / 5 - .5) + .20 * math.sin(h + j * tau / 8), j * 360 / 16, 1.16 + .10 * math.sin(math.pi * i / 5) + (.055 if i % 2 else -.02) * (1 + .5 * math.sin(h + j * 2.3)) + (.02 * math.sin(3 * j + i))) - V((0, 0, .040 * (1 - math.cos(j * tau / 16)) * .5)) for j in range(16)] for i in range(6)]; P = [l_ + l_[:1] for l_ in P]; nappe(P, .006, os_corps(6.3), 'TISSU', lambda p: p - corps(6.3)[0], sale=(.4, .3))
    p = lambda t, a, k=1.20: surf(t, a, k)
    toile('echarpe', 'thorax', p(6.0, -176), p(6.0, 122), .60, 3, 11, 6, V_(.40, .55), 2.2, .040, dehors_=(.2, -1, 0), avance=(.0, -.01, 0), larg=.85, trous=((3, 4), (2, 7))); toile('echarpe2', 'thorax', p(5.9, -166, 1.26), p(5.9, 150, 1.26), .36, 2, 7, 5, V_(.4, .5), 1.8, .026, dehors_=(0, -1, 0), dents=.3); toile('echarpe3', 'thorax', p(5.8, 128, 1.22), p(5.8, 84, 1.24), .50, 2, 7, 6, None, 1.6, .018, dehors_=(.8, -.6, 0), dents=.3)
    toile('dos2', 'thorax', p(6.0, 30, 1.26), p(6.0, 75, 1.24), .40, 2, 6, 5, None, 1.4, .016, dents=.35); toile('dos3', 'thorax', p(6.0, -26, 1.26), p(6.0, -70, 1.24), .36, 2, 6, 5, None, 1.4, .016, dents=.35)
    for s, c in ((1, 'L'), (-1, 'R')):
        M = MEMBRES['bras_' + c]; a, b = M.peau(1.15, 60, 1.2), M.peau(1.75, 120, 1.2); toile('manche_' + c, 'bras_' + c, a, b, .22, 1, 5, 4, None, 1.2, .010, dents=.4, dehors_=(s, 0, 0))
        a, b = M.peau(2.9, 60, 1.1), M.peau(3.5, 100, 1.1); toile('poignet_' + c, 'avant_' + c, a, b, .20, 1, 5, 4, None, 1.2, .010, dents=.4, dehors_=(s, 0, 0))

# ------------------------------------------------------------ shield. Its own frame: x to his left, z up, y 0 in the plane of the rim, the front towards -y
RB = .69; PRISE_B = V((0, .055, 0)); BARRE = V((-.38, 0, .92)).normalized()      # where the fist holds it, and the grip, thumb up
def galbe(x, z): return -.135 * max(1 - (x * x + z * z) / (RB * RB), 0)          # a shallow dome
FLECHES = (((-.17, .43), (.0, -.55, .83), .70), ((.10, .40), (.05, -.75, .66), .48), ((-.04, .17), (.05, -.90, .42), .56), ((.25, .05), (.05, -.97, .18), .50), ((.20, -.22), (.10, -.90, -.36), .42), ((.06, -.36), (.05, -.62, -.78), .53), ((.40, .24), (.30, -.85, .40), .38))
def bouclier(T):
    """T: place of the shield at rest."""
    b = 'bouclier'; o3 = T.to_3x3(); q = lambda x, y, z: T @ V((x, y, z)); av = o3 @ V((0, -1, 0)); D = V((0, -1, 0)); pose = lambda x, z, h=0.: q(x, galbe(x, z) - h, z)
    # planks side by side, split, broken at both ends, none at the same depth
    x = -RB + .02; i = 0
    while x < RB - .03:
        l = R(.085, .135); x1 = min(x + l, RB - .015); m = (x + x1) / 2; z1 = math.sqrt(max((RB - .03) ** 2 - m * m, .001)); morceaux = [(z1, -z1)]
        if i in (2, 4, 7, 9): c = (.33, 0, -.36, -.02, .33)[i // 2] + R(-.03, .03); morceaux = [(z1, c + R(.01, .03)), (c - R(.01, .03), -z1)]
        for zh, zb in morceaux: h = R(-.008, .010); tl = R(-.03, .03); tole(lambda u, v, x=x, x1=x1, zh=zh, zb=zb, h=h, tl=tl: pose(x + .004 + (x1 - x - .008) * u + tl * (v - .5), zh + (zb - zh) * v, h), 4, 6 if zh - zb > .6 else 4, .024, b, av, 'PLANCHE', dents=(.07, .07, .03, .03), bosse=.004, sale=(.4, .5))
        x = x1; i += 1
    for z in (.33, -.02, -.36): w = math.sqrt(RB * RB - z * z) - .12; tole(lambda u, v, z=z, w=w: q((2 * v - 1) * w, -.088 + .080 * (2 * v - 1) ** 2, z + (u - .5) * .095), 3, 5, .014, b, o3 @ V((0, 1, 0)), 'ACIER', dents=(.02, .02, .10, .10), bosse=.003, sale=(1., 1.))      # iron straps at the back, behind the breaks of the planks
    # patched on the front: broad beams nailed across, thick, broken
    def poutre(p0, p1, w, e, h, mat='POUTRE', clou=2):
        p0, p1 = V((p0[0], 0, p0[1])), V((p1[0], 0, p1[1])); d = p1 - p0; L = d.length; n = V((-d.z, 0, d.x)).normalized(); f = lambda u, v: (lambda p: pose(p.x, p.z, h + e * .5))(p0 + d * v + n * (u - .5) * w); s = tole(f, 3, max(3, int(L / .13) + 1), e, b, av, mat, dents=(.09, .11, .05, .05), bosse=.004, sale=(.15, .3))
        for k in range(clou): rivet(*(lambda p, n: (p, n))(*s(.5 + R(-.2, .2), (.08, .92, .5)[k])), .0085, b)
    for a in (((-.66, .30), (-.13, .10), .098, .034, .018), ((-.30, .42), (-.13, -.30), .085, .032, .026), ((.00, -.17), (-.27, -.64), .092, .038, .022), ((.12, -.34), (.02, -.68), .080, .036, .018), ((-.02, .60), (-.06, .22), .075, .028, .014), ((.12, .55), (.22, .20), .070, .028, .016), ((.40, .42), (.30, .10), .070, .026, .014), ((.18, -.16), (.42, -.50), .070, .030, .016), ((-.60, -.12), (-.27, .05), .066, .024, .018)): poutre(*a)
    for i in range(18):      # splinters torn out of the planks
        a = R(0, tau); r = RB * math.sqrt(R(.05, .80)); x, z = r * math.cos(a), r * math.sin(a); l = R(.09, .22); an = R(-.5, .5) + (math.pi if i % 2 else 0); dx, dz = math.sin(an) * l, math.cos(an) * l; lame([pose(x, z, .012), pose(x + dx * .5, z + dz * .5, .024), pose(x + dx, z + dz, R(.020, .055))], av, R(.028, .055), b, 'PLANCHE' if i % 3 else 'POUTRE', e=.014, n=2, plis=2 if i % 2 else 1, talon=.7)
    # rim: one ring of bent wood, worn, chipped, broken at two places only; a strip of iron nailed on its inner edge and one on its outer edge, both torn here and there
    def arc(a0, a1, r0, r1, y0, y1, mat, use=0.):
        """Bent bar of square section, a0 to a1 in degrees; use: metres that wear and blows have taken off its outer edge."""
        n = max(2, round(abs(a1 - a0) / 8)); P = []
        for k in range(n + 1): m_ = use * (R(.5, 1.6) if R(0, 1) < .22 else R(0, .3)); P.append([q(r * math.cos(a), y, r * math.sin(a)) for a in (rad(a0 + (a1 - a0) * k / n + (R(-3., 3.) if k in (0, n) else 0)),) for r, y in ((r0 * R(.994, 1.006), y0 + R(-.002, .002)), (r1 - m_, y0 + m_ * .5 + R(-.002, .002)), (r1 - m_ * .4, y1), (r0, y1))])
        coque(P, b, mat, sale=.55 if mat == 'POUTRE' else .4)
    for a0, a1 in ((38, 208), (212, 395)): arc(a0, a1, RB - .062, RB + .030, -.044, .036, 'POUTRE', .016)
    for a0, a1 in ((44, 96), (99, 158), (166, 204), (215, 262), (266, 331), (335, 392)):
        arc(a0, a1, RB - .070, RB - .036, -.058, -.042, 'ACIER', .004)
        for k in range(round((a1 - a0) / 11) + 1): a = rad(a0 + 2 + (a1 - a0 - 4) * k / round((a1 - a0) / 11)); rivet(q((RB - .053) * math.cos(a), -.058, (RB - .053) * math.sin(a)), av, .0085, b)
    for k in range(18): a = rad(8 + 20 * k); rivet(q((RB - .012) * math.cos(a), -.045, (RB - .012) * math.sin(a)), av, .0095, b)
    for a0, a1 in ((52, 98), (118, 163), (222, 262), (289, 341), (3, 26)): arc(a0, a1, RB + .010, RB + .035, -.051, -.022, 'ACIER', .006)
    # boss: a riveted collar and a dented dome of iron
    c = V((.02, 0, -.01)); g = galbe(0, 0) - .062; coque([[q(c.x + r * math.cos(k * tau / 16) * R(.985, 1.015), g + y, c.z + r * math.sin(k * tau / 16) * R(.985, 1.015)) for k in range(16)] for r, y in ((.166, .062), (.178, .002), (.172, -.010), (.128, -.014))], b, 'ACIER', sale=.2)
    f = lambda u, v: q(*(lambda a, ph: (c.x + .130 * math.cos(ph) * math.cos(a), g - .012 - .128 * math.sin(ph) ** .9, c.z + .130 * math.cos(ph) * math.sin(a)))(-tau * u, rad(1 + 84 * min(max(v, 0), 1.05)))); m = q(c.x, g + .03, c.z); s = tole(f, 15, 5, .008, b, lambda p: p - m, dents=(0, 0, 0, 0), bosse=.006, sale=(.6, .1)); etoile(s, .80, .55, .022, b, 7); fissure(s, .80, .55, .12, .25, .009, b); fissure(s, .80, .55, -.10, -.35, .007, b)
    for k in range(9): a = k * tau / 9 + .2; rivet(q(c.x + .152 * math.cos(a), g - .012, c.z + .152 * math.sin(a)), av, .0105, b)
    # back: the grip that the fist holds, two straps
    d = o3 @ BARRE; p = T @ PRISE_B; tube([p - d * .17 + av * .045, p - d * .13, p, p + d * .13, p + d * .17 + av * .045], [.020, .019, .018, .019, .020], b, 'POUTRE', seg=7, sub=1, bouts=('rond', 'rond'))
    # arrows: this is what one remembers of him
    for (x, z), d, l in FLECHES: fleche(pose(x, z), (o3 @ V(d)).normalized(), l * R(.95, 1.05), b)
    for (x, z), d, l in (((.42, .22), (.55, -.80, .20), .22), ((.36, -.30), (.6, -.75, -.35), .20), ((-.42, -.34), (-.3, -.9, -.2), .13)): p = pose(x, z); d = (o3 @ V(d)).normalized(); tube([p - d * .04, p + d * l * .5, p + d * l], [.0095, .0090, .0060], b, 'POUTRE', seg=5, sub=1, bouts=('plat', 'pointe')); [rameau([p + d * l * f, p + d * (l * f + .05) + V((R(-1, 1), R(-1, 1), R(-.3, 1))) * .035], .006, b, seg=3, sub=2) for f in (.55, .8, .97)]
    # moss and roots that took hold of it
    for a, r in ((160, .060), (211, .070), (95, .045), (35, .050)): p = q(RB * .97 * math.cos(rad(a)), -.050, RB * .97 * math.sin(rad(a))); touffe(p, av, o3 @ V((-math.sin(rad(a)), 0, math.cos(rad(a)))), r, b)
    for a, l in ((108, .30), (84, .24), (37, .26), (153, .24), (209, .28), (214, .20), (300, .22)): r = rad(a); k = 1 if a < 180 else -1; e = lambda rr, y, da=0.: q(rr * math.cos(r + da), y, rr * math.sin(r + da)); tube([e(RB - .02, .055), e(RB + .034, .010, .03), e(RB + .010, -.055, .05), e(RB - l * .5, galbe(0, RB - l * .5) - .055, .02), e(RB - l, galbe(0, RB - l) - .045, .12)], [.012, .020, .021, .015, .003], b, 'RACINE', seg=6, sub=2, bouts=('rond', 'pointe'), cretes=.1, bosses=.18)
    p = q(-.02, -.02, RB + .01); rameau([p, p + V((.02, .01, .08)), p + V((.05, .02, .15)), p + V((.055, .015, .23))], .018, b); rameau([p + V((.035, .015, .11)), p + V((.0, .01, .17)), p + V((-.005, .0, .215))], .009, b, seg=5, sub=1); p = q(.30, -.02, RB * .92); rameau([p, p + V((.03, -.02, .07)), p + V((.09, -.02, .11))], .012, b, seg=5, sub=1)
    for i in range(9): a = rad(R(195, 345)); p = q((RB - .01) * math.cos(a), -.02, (RB - .01) * math.sin(a)); racine(p, BAS + av * .1, R(.07, .20), R(.004, .008), b, 'RACINE', n=3, seg=3)
def fleche(p, d, l, os_):
    """Arrow planted at p, its tail towards d: shaft, three broad vanes with notched edges, nock."""
    h, x = base(d, (.2, .1, 1)); e = p + d * l; m = V((R(-1, 1), R(-1, 1), R(-1, 1))) * .006; tube([p - d * .035, p.lerp(e, .5) + m, e], [.0092, .0088, .0080], os_, 'POUTRE', seg=5, sub=1, bouts=('plat', 'plat'), bosses=.05, sale=(.4, .3)); a0 = R(0, tau); tube([e - d * .012, e + d * .018], [.0112, .0100], os_, 'PLUME', seg=5, sub=1, bouts=('plat', 'plat')); tube([e - d * .188, e - d * .170], [.0105, .0105], os_, 'TISSU', seg=5, sub=1, bouts=('plat', 'plat'))
    for k in range(3):
        a = a0 + k * tau / 3; u = h * math.cos(a) + x * math.sin(a); n = d.cross(u); P = [[], []]; w = R(.036, .044)
        for i, (f, g) in enumerate(((.176, .10), (.148, .76), (.142, .56), (.106, 1.0), (.100, .74), (.056, 1.06), (.050, .76), (-.012, .94))): P[0].append(e - d * f + u * .006); P[1].append(e - d * (f - .024 * g) + u * (.006 + w * g * R(.92, 1.08)) + n * .003 * math.sin(i * 1.7))
        nappe(P, .0030, os_, 'PLUME', tuple(n), sale=(.5, .1))

# ------------------------------------------------------------ spear. Its own frame: the point towards -y, the flat of the blade up, the fist at 0
TALON, POINTE, FER = .60, 1.50, .47
def lance(T):
    b = 'lance'; o3 = T.to_3x3(); q = lambda x, y, z: T @ V((x, y, z)); y0, y1 = TALON, -(POINTE - FER * .80); n = 9
    tube([q(R(-.006, .006) * (0 < i < n) * (abs(y0 + (y1 - y0) * i / n) > .12), y0 + (y1 - y0) * i / n, R(-.006, .006) * (0 < i < n) * (abs(y0 + (y1 - y0) * i / n) > .12)) for i in range(n + 1)], [.0215, .0245, .0235, .0225, .0240, .0250, .0235, .0245, .0235, .0225], b, 'POUTRE', seg=8, sub=1, bouts=('plat', 'plat'), bosses=.07, cretes=.03, sale=(.3, .3), haut=tuple(o3 @ HAUT))
    for i in range(5): a = i * tau / 5; u = V((math.cos(a), 0, math.sin(a))); lame([q(*(u * .012 + V((0, y0 - .07, 0)))), q(*(u * .020 + V((0, y0 + .02, 0)))), q(*(u * R(.016, .034) + V((0, y0 + R(.05, .12), 0))))], o3 @ u, .030, b, 'POUTRE', e=.014, n=1, talon=.9)      # broken butt
    for y, l, t in ((-.24, .10, 3), (-.86, .17, 4), (.36, .08, 2)):      # rags wound around it
        n = 2 * t + 1; a = R(0, tau); coque([[q(math.cos(j * tau / 8) * r_, y + l * (k / (n - 1) - .5) + .016 * math.sin(j * tau / 8 + a), math.sin(j * tau / 8) * r_) for j in range(8)] for k in range(n) for r_ in ((.0355 if k % 2 else .0275) * R(.93, 1.07),)], b, 'TISSU', sale=.3)
    tube([q(.026, -.36, .0), q(.0, -.42, .030), q(-.028, -.50, .0), q(.0, -.57, -.030), q(.026, -.64, .0), q(.0, -.70, .029)], [.004, .012, .013, .012, .011, .003], b, 'RACINE', seg=5, sub=2, bouts=('plat', 'pointe'))      # a root winds around it
    # blade: a broad leaf with a ridge on both faces, edges full of notches. Its flat is turned 40 degrees towards his right: the camera of the game sees it from above and from that side during the warning
    ya = -(POINTE - FER * 1.18); L = FER * 1.18; cr_, sr_ = math.cos(rad(-40)), math.sin(rad(-40)); qb = lambda x, y, z: q(x * cr_ + z * sr_, y, z * cr_ - x * sr_)
    D_ = ((.00, .030, .030), (.05, .070, .052), (.12, .098, .088), (.19, .097, .092), (.205, .074, .090), (.25, .092, .087), (.36, .080, .077), (.40, .075, .054), (.43, .071, .068), (.55, .056, .054), (.60, .038, .048), (.64, .045, .042), (.78, .027, .026), (.90, .013, .012)); vs, uvs, fs, cs, pl = [], [], [], [], []; t = TUILE['ACIER']
    for f, a, c in D_:
        y = ya - f * L; e = .040 * (1 - f) ** .8 + .002; back = .040 if f == .05 else 0.; a, c = (x * R(.96, 1.03) for x in (a, c))
        for x, y_, z in ((-a, y + back, 0), (0, y, e), (c, y + back * .5, 0), (0, y, -e)): vs.append(qb(x, y_, z)); pl.append((x / t, y_ / t)); cs.append((.0, .2, 0))
    vs.append(q(0, -POINTE, 0)); pl.append((0, -POINTE / t)); cs.append((0, .2, 0)); n = len(D_)
    def face(*g, d=0.): fs.append(g); uvs.append([(pl[i][0] + d, pl[i][1]) for i in g])
    for k in range(n - 1):
        for j in range(4): face(k * 4 + j, k * 4 + (j + 1) % 4, k * 4 + 4 + (j + 1) % 4, k * 4 + 4 + j, d=.4 * (j > 1))
    for j in range(4): face((n - 1) * 4 + j, (n - 1) * 4 + (j + 1) % 4, n * 4, d=.4 * (j > 1))
    face(3, 2, 1, 0); ajoute(vs, fs, 'ACIER', uvs, cs, b); F.B.c[-len(vs):] = [(*c[:3], 1.) for c in F.B.c[-len(vs):]]      # the palest steel of all: it must stand out on the loincloth
    tube([q(0, ya + .10, 0), q(0, ya - .02, 0), q(0, ya - .20, 0)], [.029, .027, .010], b, 'ACIER', seg=8, sub=1, bouts=('plat', 'pointe'), sale=(.9, .3), haut=tuple(o3 @ HAUT)); rivet(q(0, ya + .055, .028), o3 @ HAUT, .009, b); rivet(q(0, ya + .055, -.028), o3 @ BAS, .009, b)
    for y, l in ((-.24, .26), (-.86, .38)): p = q(.0, y, -.030); toile('lance' + ('a' if y > -.5 else 'b'), 'lance', p + o3 @ V((0, .035, 0)), p - o3 @ V((0, .035, 0)), l, 2, 5, 6, lambda u: 1 - .5 * u, .8, .010, dents=.3, dehors_=tuple(o3 @ V((1, 0, 0))), dans=.06)

def enterrees(libre=.16, garde=('OEIL', 'COEUR', 'TISSU', 'SOMBRE')):
    """Takes off the faces that lie against another piece: from their middle and from their corners, no ray goes further than `libre` metres. This is where the triangles of the torn cloth and of the roots come from: undersides of roots, backs of plates. The cloth, the shield and the spear never count as a cover for the body: they move away from it."""
    from mathutils.bvhtree import BVHTree
    B = F.B; D = [V((x, y, z)).normalized() for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z]; reste = []; groupe = [next((n for n in ('bouclier', 'lance') if n in B.w[f[0]]), 'corps') for f in B.f]; T = {g: BVHTree.FromPolygons(B.v, [f for f, m, x in zip(B.f, B.m, groupe) if x == g and MATS[m] != 'TISSU']) for g in set(groupe)}
    for i, f in enumerate(B.f):
        p = [V(B.v[k]) for k in f]; n = (p[1] - p[0]).cross(p[2] - p[0]).normalized(); c = sum(p, V()) / len(p); t = T[groupe[i]]
        if MATS[B.m[i]] in garde or any(d.dot(n) > .12 and t.ray_cast(q + n * .0015, d, libre)[0] is None for q in [c] + [c.lerp(x, .85) for x in p] for d in D): reste.append(i)
    print('ENTERREES', sum(len(f) - 2 for f in B.f) - sum(len(B.f[i]) - 2 for i in reste), 'triangles'); ou = {k: j for j, k in enumerate(sorted({k for i in reste for k in B.f[i]}))}
    B.f, B.m, B.uv, B.dessous = [tuple(ou[k] for k in B.f[i]) for i in reste], *([l[i] for i in reste] for l in (B.m, B.uv, B.dessous)); B.v, B.c, B.w, B.piece = ([l[i] for i in ou] for l in (B.v, B.c, B.w, B.piece))
def fermees():
    """Every piece is closed and turned outwards before enterrees() opens some of them."""
    import collections; B = F.B; e = collections.Counter(); vol = collections.Counter()
    for f in B.f:
        for i in range(len(f)): e[frozenset((f[i], f[(i + 1) % len(f)]))] += 1
        for i in range(1, len(f) - 1): vol[B.piece[f[0]]] += V(B.v[f[0]]).dot(V(B.v[f[i]]).cross(V(B.v[f[i + 1]])))
    print('PIECES', len(vol), 'retournees', sum(x < 0 for x in vol.values()), 'aretes ouvertes', sum(x != 2 for x in e.values()), '(avant enterrees)')
# where the shield and the spear are at rest: each one in its fist
def repos_armes():
    f = (J['main_L'] - J['avant_L']).normalized(); T = Matrix.Translation(V((.360, -.470, 1.305))) @ Matrix.Rotation(rad(8), 4, 'Z') @ Matrix.Translation(-PRISE_B); G = T @ PRISE_B; g = (J['main_R'] - J['avant_R']).normalized(); A = V((-.10, -.86, -.50)).normalized(); G2 = J['main_R'] + g * .100
    y = -A; z = V((0, 0, 1)); z = (z - y * z.dot(y)).normalized(); x = y.cross(z); L = Matrix((x, y, z)).transposed().to_4x4(); L.translation = G2; return T, G, f, L, G2, A, g
def construire():
    import matieres; vider(); [d.clear() for d in (TOILES, TOUFFES, MEMBRES)]
    for k, (x, y, z) in COTES.items(): J[k + '_L'] = V((x, y, z)); x, y, z = DROIT.get(k, (x, y, z)); J[k + '_R'] = V((-x, y, z))
    T, G, f, L, G2, A, g = repos_armes(); construire.armes = (T, L); bar = T.to_3x3() @ BARRE
    for i, (h, *a) in enumerate(((poignee, 1, G, bar, f, .018), (poignee, -1, G2, A, g, .0235), (torse,), (heaume,), (bras, 1), (bras, -1), (jambe, 1), (jambe, -1), (bouclier, T), (lance, L), (tissus,))): alea.seed(7 + i); h(*a)      # each part has its own chance: changing one leaves the others as they were
    F.B.v = [(x, y, max(z, .0015)) for x, y, z in F.B.v]      # soles flat on the ground
    elaguer(.030, ('OEIL', 'COEUR', 'TISSU', 'SOMBRE', 'OSC'), .006); fermees(); enterrees(); y = [TETE @ V((s * OEIL.x, OEIL.y - .012, OEIL.z)) for s in (-1, 1)]; o = maillage(NOM, matieres.materiaux(MATS, yeux=y, coeur=J['coeur'] + V((-.028, -.048, .012)), foyer_=.72, large=.9, oeil='amande', mousse=[(p, l * 1.2) for p, l in TOUFFES]))
    o.data.materials['TROU'].name = 'FISSURE'; return o      # commun/jeu.py gives TROU a tenth of the room in the atlas: a crack 4 mm wide would vanish
