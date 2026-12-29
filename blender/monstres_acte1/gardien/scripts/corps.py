"""Skin of the Gardien, carved in distance fields: dry skin stretched over bone, tendons like ropes, melted muscles, knobs at the joints. One continuous surface from the hips to the wrists and the ankles; hands, feet and head are carved finer, their seams are hidden under the irons.
corps.py -- <parts, comma separated: tronc,mains,pieds,crane> [side of a cube of the trunk, .013] : travail/<part>.npz (P, Q quads, C colour, F place along the fibre, N normals). C: r dirt and torn skin, g kind (0 skin, .5 dark skin, 1 bare rib), b light of the heart, a shade."""
import sys, os, math, time, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, '..', '..', '..', 'acte1_pierre', 'scripts')]
from champ import *; import modele as M
from mathutils import Vector as V
_V = np.random.default_rng(3).random((64, 64, 64)) * 2 - 1; t0 = time.time()
def bruit(p, e=1., g=0.):
    """Smooth noise -1..1 at points; e: lumps per metre, one number or one per axis."""
    p = np.asarray(p, float) * e + g * 17.3; i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for k in range(8): b = np.array([k & 1, k >> 1 & 1, k >> 2]); j = (i + b) & 63; r = r + _V[j[:, 0], j[:, 1], j[:, 2]] * np.prod(np.where(b, f, 1 - f), 1)
    return r
def bruits(p, e, g=0., oct=3): e = np.asarray(e, float); return sum(bruit(p, e * 2 ** o, g + o * 1.7) * .5 ** o for o in range(oct)) / (2 - .5 ** (oct - 1))
class Champ:
    """A field that grows piece by piece; every piece only touches the cubes around it."""
    def __init__(s, lo, hi, h, seed=1): s.g = Grille(lo, hi, h); s.d = np.full(s.g.n, 9., np.float32); s.h = np.random.default_rng(seed)
    def R(s, a, b): return s.h.uniform(a, b)
    def pose(s, f, lo, hi, k, creux=False):
        g, c = s.g.coupe(np.array(lo) - k - s.g.h * 3, np.array(hi) + k + s.g.h * 3); e = f(g); s.d[c] = -doux(-s.d[c], e, k) if creux else doux(s.d[c], e, k)
    def corde(s, P, r, k=.02, plat=1., N=None, n=None):
        """Rope of varying thickness along a smooth curve. plat < 1: flattened along N (one direction per control point)."""
        P = np.array([tuple(p) for p in P], float); r = np.array([r] * len(P) if np.isscalar(r) else r, float); m = n or max(3, (len(P) - 1) * 4); s_ = np.linspace(0, len(P) - 1, m + 1); X = np.array([_cr(P, u) for u in s_]); q = np.interp(s_, np.arange(len(P)), r) if len(r) == len(P) else np.interp(s_ / s_[-1], np.linspace(0, 1, len(r)), r); q = np.maximum(q, .004)
        if N is not None: N = unit(np.array([tuple(x) for x in N], float)); N = np.array([_cr(N, u) for u in s_])
        def f(g):
            e = np.full(g.n, 9., np.float32)
            for i in range(m):
                a, b = X[i], X[i + 1]; w = max(q[i], q[i + 1]); lo, hi = np.minimum(a, b) - w - k - .03, np.maximum(a, b) + w + k + .03; g2, c = g.coupe(lo, hi); u = b - a; L = max(u @ u, 1e-9); x, y, z = g2.X - a[0], g2.Y - a[1], g2.Z - a[2]; t = np.clip((x * u[0] + y * u[1] + z * u[2]) / L, 0, 1); x, y, z = x - t * u[0], y - t * u[1], z - t * u[2]; rr = q[i] + (q[i + 1] - q[i]) * t
                if N is not None and plat != 1.: n_ = unit((N[i] + N[i + 1]) / 2); h = x * n_[0] + y * n_[1] + z * n_[2]; j = (1 / plat - 1); x, y, z = x + h * j * n_[0], y + h * j * n_[1], z + h * j * n_[2]; v = np.sqrt(x * x + y * y + z * z); v = (v - rr) * (plat + (1 - plat) * .5)
                else: v = np.sqrt(x * x + y * y + z * z) - rr
                e[c] = np.minimum(e[c], v)
            return e
        w = q.max(); s.pose(f, X.min(0) - w, X.max(0) + w, k)
    def boule(s, c, r, k=.03, R=None, creux=False): c = np.array(tuple(c), float); r = np.array([r] * 3 if np.isscalar(r) else r, float); w = r.max(); s.pose(lambda g: g.ellipse(c, r, R), c - w, c + w, k, creux)
def _cr(P, t):
    n = len(P) - 1; i = min(max(int(t), 0), n - 1); u = t - i; a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n)]; return ((b * 2) + (c - a) * u + (a * 2 - b * 5 + c * 4 - d) * u * u + (b * 3 - a - c * 3 + d) * u ** 3) * .5
def base(n, haut):
    """Rotation whose third column is n."""
    n = unit(np.array(tuple(n), float)); h = np.array(haut, float); h = unit(h - n * (h @ n)); return np.stack([np.cross(h, n), h, n], 1)

# ------------------------------------------------------------ limbs
def brins(C, L, n, u0, u1, r, k0=.90, tours=14, vrille=0., k=.018, plat=.62, moitie=.5, pas=6, ou=None, forme=(.35, .75, 1., .9, .6, .32)):
    """n ropes laid along a limb: each starts and ends where it likes, drifts sideways, swells in its middle like a dry muscle and thins into a tendon. ou(i): angle of rope i."""
    for i in range(n):
        a0 = ou(i) if ou else i * 360 / n + C.R(-16, 16); s0 = u0 + C.R(0, .30) * (u1 - u0) * (i % 2); s1 = u1 - C.R(0, .30) * (u1 - u0) * ((i + 1) % 2) * (C.R(0, 1) < moitie); d = C.R(-tours, tours) + vrille; v = r * C.R(.50, 1.45); ph = C.R(0, 6)
        U = [s0 + (s1 - s0) * j / pas for j in range(pas + 1)]; A_ = [a0 + d * j / pas + 4 * math.sin(ph + j * 1.7) for j in range(pas + 1)]
        C.corde([L.peau(u, a, k0 + .06 * math.sin(j * 1.1 + ph)) for j, (u, a) in enumerate(zip(U, A_))], [v * x * C.R(.9, 1.1) for x in np.interp(np.linspace(0, 1, pas + 1), np.linspace(0, 1, len(forme)), forme)], k, plat, [L.vers(u, a) for u, a in zip(U, A_)])
def bras(C, c):
    L = M.LB[c]; s = M.cote(c); C.corde([L.p(u) for u in np.linspace(.3, 7, 24)], [L.ray(u) * .91 for u in np.linspace(.3, 7, 24)], .03)
    brins(C, L, 8, .9, 3.9, .120, tours=30, vrille=s * 62, k=.032); brins(C, L, 8, 3.1, 7., .108, tours=26, vrille=-s * 66, forme=(.45, 1., 1.1, .75, .42, .28), k=.030); brins(C, L, 6, 1.2, 6.4, .046, k0=1.0, tours=30, vrille=s * 90, k=.018)
    # the two heads that make the arm: one in front that runs into the forearm, one behind that ends on the elbow
    for a, r in ((12, .185), (172, .190), (100, .10)): C.corde([L.peau(u, a + (u - 2) * 24 * s, .84) for u in (.8, 1.4, 2.1, 2.8, 3.4, 3.8)], [r * x for x in (.45, .95, 1.15, .75, .34, .22)], .06, .8, [L.vers(u, a) for u in (.8, 1.4, 2.1, 2.8, 3.4, 3.8)])
    E = L.p(3.5); W = L.p(6.9)                                                  # elbow: a hook of bone behind, a knob on each side; wrist: two knobs above the iron
    C.boule(L.peau(3.36, 180, 1.10), (.13, .15, .22), .10); C.boule(L.peau(3.5, 92, .98), (.13, .14, .17), .12); C.boule(L.peau(3.55, -88, .96), (.14, .15, .18), .12); C.boule(L.peau(5.90, 60, 1.0), (.10, .10, .19), .09); C.boule(L.peau(5.80, -110, 1.0), (.10, .10, .18), .09)
    for a in (150, 200, 35, -35, 75, 250): C.corde([L.peau(u, a + (u - 5) * 6, 1.0 + .05 * math.sin(u * 2)) for u in (3.3, 4.2, 5.2, 6.2, 7.)], [.020, .036, .034, .032, .028], .024)      # tendons that stand clear, like ropes
    for a, u in ((10, 1.9), (190, 2.4), (-60, 1.6), (120, 2.8)): C.corde([L.peau(u + x, a + x * 22, 1.02) for x in (-.8, -.3, .3, .9)], [.016, .030, .028, .014], .022)
def jambe(C, c):
    L = M.LJ[c]; s = M.cote(c); C.corde([L.p(u) for u in np.linspace(.4, 7, 26)], [L.ray(u) * .92 for u in np.linspace(.4, 7, 26)], .03)
    brins(C, L, 9, .5, 3.2, .115, tours=24, vrille=-s * 74, k=.032); brins(C, L, 8, 3.1, 7., .092, tours=20, vrille=s * 58, forme=(.45, 1., 1.1, .7, .36, .26), k=.030); brins(C, L, 7, .9, 6.6, .046, k0=1.0, tours=34, vrille=-s * 120, k=.018)
    for a, r in ((8, .225), (62, .205), (-52, .185), (172, .200), (228, .160)): C.corde([L.peau(u, a - (u - 1.8) * 30 * s, .84) for u in (.5, 1.1, 1.7, 2.3, 2.8, 3.3)], [r * x for x in (.55, 1.0, 1.15, .88, .36, .18)], .040, .78, [L.vers(u, a) for u in (.5, 1.1, 1.7, 2.3, 2.8, 3.3)])
    for a in (150, 208): C.corde([L.peau(u, a, .92) for u in (3.1, 3.7, 4.4, 5.1, 5.9, 6.9)], [.05, .18, .24, .145, .052, .036], .036, .85, [L.vers(u, a) for u in (3.1, 3.7, 4.4, 5.1, 5.9, 6.9)])      # calf, then the big tendon
    C.corde([L.peau(u, 4, 1.0) for u in (3.35, 3.9, 4.8, 5.8, 6.9)], [.090, .072, .060, .052, .046], .035)      # edge of the shin bone
    Kn = L.p(3.40); d = L.f(3.40)[1]; pt = lambda a, r, z: Kn + L.vers(3.4, a) * r - d * z                      # knee: end of the thigh bone in two corners, a flat cap in front, the head of the shin under it
    for a, k in ((82, 1.), (-84, .95)): C.corde([pt(a, .19, .40), pt(a, .275 * k, .16), pt(a - 4, .262 * k, -.14), pt(a - 10, .17, -.52)], [.11, .165 * k, .150 * k, .08], .09, .8, [L.vers(3.4, a)] * 4)
    C.boule(pt(2, .315, .02), (.200, .125, .235), .07, base(L.vers(3.4, 2), (0, 0, 1))[:, [0, 2, 1]]); C.corde([pt(0, .32, .20), pt(4, .285, .50), pt(8, .25, .86)], [.090, .065, .030], .045); C.corde([L.peau(3.68, 3, 1.05), L.peau(3.86, 4, 1.08), L.peau(4.2, 4, 1.02)], [.060, .085, .040], .045)
    C.boule(pt(178, .20, -.02), (.12, .10, .24), .05, None, True)                 # hollow behind the knee
    for x in (-1, 1): C.corde([L.peau(2.74 + .10 * x + .0022 * a * x + .05 * abs(a) / 50, a, 1.05) for a in (-75, -35, 0, 35, 75)], [.008, .028, .040, .030, .008], .030)      # folds above the knee
    for a in (150, 205, 100, -70, 40, -25): C.corde([L.peau(u, a + (u - 4) * 5, 1.02 + .04 * math.sin(u * 2.3)) for u in (2.7, 3.7, 4.8, 5.9, 6.9)], [.018, .036, .036, .034, .028], .024)
    for a, u in ((25, 1.6), (-30, 2.), (90, 1.5), (160, 2.1), (240, 1.7)): C.corde([L.peau(u + x, a - x * 20 * s, 1.02) for x in (-.9, -.3, .4, 1.)], [.016, .034, .032, .014], .024)
def tronc(C):
    S = M.surf; N = M.dehors; R = C.R; nd = lambda T: [N(t, a) for t, a in T]; pt = lambda T, k: [S(t, a, k) for t, a in T]
    # full belly, wall of the back, breast: the flanks stay open between them
    C.corde([M.corps(t)[0] for t in (.1, .8, 1.6, 2.4, 3.1)], [.40, .46, .40, .42, .44], .05); C.boule(M.corps(3.2)[0] + V((0, -.12, -.10)), (.50, .50, .30), .08)
    C.corde([S(t, 0, .40) for t in (2.6, 3.4, 4.2, 5., 5.8, 6.5)], [.44, .47, .50, .50, .50, .50], .06); C.corde([M.corps(t)[0] for t in (6.3, 6.9, 7.5, 8.2, 9.2)], [.62, .54, .40, .28, .25], .08)
    for x in (-.36, .36): C.boule(M.corps(6.45)[0] + V((x, 0, .05)), (.52, .50, .50), .10)
    # spine: one knob per bone, a rope on each side of it
    for i in range(17): t = 1.2 + i * .46; b = base(N(t, 0), (0, -1, 0)); f = 1 if t < 7 else .75; C.boule(S(t, 0, .99 if t < 7 else 1.02), (.105 * f, .125 * f, .13 * f), .035, b)
    for x in (-1, 1):
        T = [(t, x * a) for t, a in ((.8, 20), (2., 17), (3.2, 15), (4.4, 14), (5.6, 15), (6.8, 20), (7.8, 26), (8.8, 30))]; C.corde(pt(T, .95), [.07, .12, .13, .12, .11, .11, .08, .06], .02, .7, nd(T))
        # shoulder blade under the skin: a flat triangle and its ridge, up to the shoulder
        c = S(5.85, x * 40, .97); C.boule(c, (.34, .46, .10), .05, base(N(5.85, x * 40), (0, -.6, .8))); SH = M.J['bras_' + ('L' if x > 0 else 'R')]; C.corde([S(5.3, x * 18, 1.03), S(5.8, x * 34, 1.06), S(6.3, x * 50, 1.07), SH + V((x * .02, .12, .33))], [.05, .075, .085, .11], .035); C.boule(SH + V((x * .03, .06, .20)), (.27, .25, .22), .08)
        # sheets from the hips and the back that gather under the arm
        for i in range(8): T = [(1.5 + .32 * i, x * (30 + 5 * i)), (3. + .24 * i, x * (44 + 4 * i)), (4.6 + .12 * i, x * (58 + 3.5 * i)), (6. + .02 * i, x * (76 + 2 * i))]; C.corde(pt(T, .96) + [SH + V((x * .34, .10 - .05 * i, -.34 + .03 * i))], [.055, .10 * R(.8, 1.2), .105, .09, .06], .036, .6, nd(T) + [V((x, 0, 0))])
        # neck and top of the back to the shoulder
        for i in range(5): T = [(8.4 - .85 * i, x * (32 - 5 * i)), (7.3 - .55 * i, x * (44 - 3 * i))]; C.corde(pt(T, .97) + [SH + V((-x * .22, .16 * (i - 2) * .6, .30)), SH + V((x * .16, .10 * (i - 2), .20))], [.05, .095, .11, .06], .038, .62, nd(T) + [V((0, 0, 1))] * 2)
        # round of the shoulder, melted, down to the middle of the arm
        L = M.LB['L' if x > 0 else 'R']
        for i in range(8): a = -96 + 28 * i; C.corde([SH + L.vers(1, a) * .16 + V((-x * .10, 0, .27)), L.peau(1.05, a, .98), L.peau(1.6, a * .9 + 6, 1.05), L.peau(2.3, a * .55 + 30, .98)], [.06, .14, .13, .035], .050, .7, [V((0, 0, 1))] + [L.vers(u, a) for u in (1.05, 1.6, 2.3)])
        # breast: skin stretched from the breast bone to the arm, torn at its lower edge
        for i in range(6): t = 7.35 - .20 * i; T = [(t, x * 174), (t - .05 * i, x * 150), (t - .06 * i - .1, x * 122)]; C.corde(pt(T, .97) + [SH + L.vers(1, -20 - 12 * i) * .33 + V((x * .12, 0, -.12 - .02 * i))], [.05, .085, .095, .065], .032, .5, nd(T) + [V((0, -1, 0))])
        C.corde([S(7.6, x * 178, .98), S(7.35, x * 140, 1.0), SH + V((-x * .10, -.24, .22))], [.055, .07, .085], .03)      # collar bone
        # ribs: from the spine, down and around the flank, to the breast bone
        for i, (t, fin) in enumerate(((2.95, 128), (3.32, 140), (3.70, 152), (4.08, 160), (4.46, 166), (4.84, 168), (5.22, 169), (5.60, 169), (6.0, 169))):
            fin -= 9 * ((i + (x > 0)) % 3 == 1); q = [18 + (fin - 18) * j / 7 for j in range(8)]; T = [(t + .16 * math.sin(math.radians(a)) - .62 * (1 - math.cos(math.radians(a))) * .5 + .02 * math.sin(a * .1 + i), x * a) for a in q]; C.corde(pt(T, .945), [.060, .074, .080, .082, .080, .076, .070, .058], .012, .58, nd(T), 24)
        # skin that still hangs on the ribs, near the back and near the belly
        for i in range(5): T = [(2.6 + .75 * i, x * (52 + R(-6, 8))), (2.9 + .72 * i, x * (66 + R(-6, 10))), (3.1 + .7 * i, x * (80 + R(-8, 12)))]; C.corde(pt(T, .965), [.09, .06, .02], .015, .45, nd(T))
        for i in range(5): a = 128 + 11 * i; T = [(.7, x * a), (1.7, x * (a + 1)), (2.6, x * (a + 2)), (3.35 + .10 * i, x * (a + 4))]; C.corde(pt(T, .93), [.05, .085, .08, .03], .015, .6, nd(T))
        C.corde([S(1.1, x * 22, 1.0), S(1.25, x * 55, 1.05), S(1.1, x * 88, 1.08), S(.8, x * 122, 1.05)], [.07, .10, .11, .08], .04)      # wing of the hip
    # breast bone, the strips that cross it, folds of the belly
    T = [(7.4, 180), (6.6, 180), (5.8, 180), (5., 180), (4.4, 180)]; C.corde(pt(T, .95), [.10, .13, .12, .10, .05], .03, .6, nd(T))
    for i in range(7): t = .9 + .33 * i; q = (-88, -50, -18, 18, 50, 88); C.corde([S(t + R(-.06, .06), 180 + a, .985 + .02 * math.cos(math.radians(a))) for a in q], [.02, .05, .062, .060, .05, .02], .028)
    for i in range(12): a = R(0, 360); T = [(7.3, a), (8., a + R(-12, 12)), (8.7, a + R(-20, 20)), (9.2, a + R(-22, 22))]; C.corde(pt(T, .97), [.05, .055, .045, .04], .012, .8, nd(T))

# ------------------------------------------------------------ hands, feet, head
def main(c):
    s = M.cote(c); K = M.main_repere(c); W = M.J['main_' + c]; pts = [K @ V(p) for p in ((-.45, -1.0, -.4), (.75, -1.0, -.4), (-.45, 1.75, -.95), (.85, 1.75, .3), (0, .8, -1.1), (.8, 1., -.9))]; P = np.array([tuple(p) for p in pts]); C = Champ(P.min(0) - .15, P.max(0) + .15, .0085, 21 + (s > 0)); k = lambda x, y, z: K @ V((x, y, z)); dos = K.to_3x3() @ V((0, 0, 1))
    C.corde([k(0, -.55, 0), k(0, -.2, 0), k(0, .0, 0), k(0, .18, -.01)], [.225, .215, .185, .19], .02); C.boule(k(0, .36, -.03), (.23, .30, .095), .05, np.array(K.to_3x3()) @ np.diag([1, 1, 1.])); C.boule(k(.13, .30, -.10), (.10, .22, .09), .05, np.array(K.to_3x3())); C.boule(k(-.15, .30, -.09), (.08, .24, .08), .05, np.array(K.to_3x3()))
    for i in range(5):
        J, axe, r = M.doigt(c, i); x = M.DOIGTS[i][0]
        if i < 4: C.corde([k(x * .45, -.12, .10), k(x * .72, .22, .085), J[0]], [r * .55, r * .80, r * 1.05], .018); C.corde([k(x * .35, -.45, .17), k(x * .5, .0, .155), k(x * .85, .38, .115), J[0] + dos * r * .95, J[0].lerp(J[1], .6) + dos * r * .55], [.02, .030, .028, .024, .012], .008)      # bone of the palm, and its tendon that stands out
        else: C.corde([k(.06, .0, -.05), J[0].lerp(k(.06, .0, -.05), .4), J[0]], [.10, .105, r * 1.1], .03)
        for j in range(3):
            q = r * (1 - .13 * j); a, b = J[j], J[j + 1]; C.corde([a, a.lerp(b, .22), a.lerp(b, .55), a.lerp(b, .85), b if j < 2 else b.lerp(a, .15)], [q * 1.05, q * .80, q * .68, q * .82, q * (.98 if j < 2 else .62)], .014); C.boule(a + dos * q * .18, q * 1.16, .018)
            for w in (-1, 1): C.corde([a + axe * q * .75 * w, a.lerp(b, .5) + axe * q * .72 * w, b + axe * q * .6 * w], [q * .28, q * .24, q * .22], .008)
            if j < 2: C.corde([a.lerp(b, .72) + dos * q * .7 + axe * q * .5 * w for w in (-1, 0, 1)], [.006, .011, .006], .006)
        b, a = J[3], J[2]; d = (b - a).normalized(); q = r * .74; n = (axe.cross(d)).normalized(); n = n if n.dot(dos) > 0 or i == 4 else -n; C.corde([a.lerp(b, .62) + n * q * .42, b + n * q * .30, b + d * .07 - n * q * .15], [q * .42, q * .40, .006], .004, .55, [n, n, n])      # nail, long and worn
    return C
def pied(c):
    s = M.cote(c); A_ = M.J['patte_' + c]; C = Champ((A_.x - 1.55, A_.y - 2.35, -.08), (A_.x + 1.55, A_.y + 1.35, 1.35), .0115, 31 + (s > 0)); cap = lambda a: V((s * math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)); Z = lambda z: V((0, 0, z)); sol = V((A_.x, A_.y, 0))
    C.corde([A_ + Z(.42), A_ + Z(.10), A_ + Z(-.15) + cap(0) * .04, A_ + Z(-.42) + cap(5) * .12], [.225, .245, .29, .33], .04)
    for x in (62, -70): C.boule(A_ + cap(x) * .24 + Z(.02), (.12, .13, .14), .05)
    for i, (a, l, r, _) in enumerate(M.RACINES):
        d = cap(a); lat = V((-d.y, d.x, 0)); w = C.R(-.05, .05); avant = abs(a) < 60; H = (.70, .50, .33, .235, .17, .085) if avant else (.62, .40, .23, .14, .10, .05); F_ = (.10, .30, .50, .68, .85, 1.) if avant else (.10, .32, .52, .70, .86, 1.); w2 = (0, .2, -.4, .5, -.3, .2)
        P = [sol + d * l * f + lat * (w * x * 1.2) + Z(z) for f, z, x in zip(F_, H, w2)]; b = r * np.array((1.35, 1.12, .95, 1.22, .90, .42) if avant else (1.3, 1.05, .9, .85, .6, .22)); C.corde(P, b, .035)
        if avant:
            C.boule(P[3] + Z(.035), (r * 1.22, r * 1.22, r * 1.05), .03); C.boule(P[4] + Z(.02), r * .98, .02); n = (d + Z(-.35)).normalized(); C.corde([P[4] + d * .10 + Z(.045), P[5] + d * .02 + Z(.035), P[5] + n * .17], [r * .50, r * .46, .008], .006, .6, [Z(1)] * 3)      # knuckle, then the nail
            for t, z in ((.55, .06), (.72, .05), (.30, .05)): q = _cr(np.array([tuple(p) for p in P]), t * 5); C.corde([V(q) + lat * r * x + Z(r * (1.12 - .5 * abs(x))) for x in (-.8, -.3, .3, .8)], [.006, .016, .016, .006], .008)      # wrinkles across
        for x in (-.55, .1, .6): C.corde([A_ + d * .20 + lat * x * .16 + Z(.10), P[0] + lat * x * r * 1.3 + Z(r * 1.0), P[1] + lat * x * r * 1.2 + Z(r * .98), P[2] + lat * x * r * 1.0 + Z(r * .95), P[3] + lat * x * r * .7 + Z(r * 1.2)], [.035, .040, .034, .026, .012], .012)      # tendons fanning over the instep
        if avant: C.corde([P[1] + lat * r * .9 - Z(.05), P[2] + lat * r * 1.1 - Z(.05), P[2].lerp(P[3], .8) + lat * r * 1.2 - Z(.06)], [r * .8, r * .6, r * .2], .05)      # skin between two roots
        for j in range(3): t = C.R(.45, .95); q = V(_cr(np.array([tuple(p) for p in P]), t * 5)); e = (lat * (1 if j % 2 else -1) + d * C.R(.2, .9)).normalized(); C.corde([q - Z(r * .3), q + e * .16 - Z(q.z * .75), V((q.x, q.y, .015)) + e * C.R(.26, .42)], [.045, .030, .008], .015)      # radicles
    C.boule(sol + Z(.17), (.50, .52, .24), .10); return C
def crane():
    """Carved around the origin, then put in the cage by finir_crane."""
    C = Champ((-.62, -.80, -.85), (.62, .80, .80), .0075, 41); R3 = np.eye(3); p = lambda x, y, z: V((x, y, z))
    C.boule(p(0, .02, .17), (.345, .40, .37), .03, R3); C.boule(p(0, -.06, -.12), (.255, .27, .32), .08, R3); C.boule(p(0, -.17, -.40), (.165, .17, .13), .06, R3); q = (M.TETE @ M.CRANE).inverted(); a, b = q @ V(M.J['tete']), q @ V(M.J['cou2']); C.corde([p(0, .12, -.06), a.lerp(p(0, .12, -.06), .4), a.lerp(b, .55)], [.25, .24, .23], .05)      # stump that goes into the neck
    for s in (-1, 1):
        C.corde([p(s * .30, -.02, .00), p(s * .255, -.21, -.045), p(s * .13, -.30, -.10)], [.045, .062, .045], .025); C.corde([p(s * .04, -.375, .185), p(s * .17, -.375, .205), p(s * .285, -.22, .16)], [.045, .055, .04], .03)      # cheek bone, brow
        C.corde([p(s * .25, .05, -.12), p(s * .22, -.06, -.42), p(s * .08, -.24, -.50)], [.055, .06, .055], .03)      # jaw
        C.boule(p(s * .150, -.345, .070), (.132, .13, .064), .02, np.array(M.Matrix.Rotation(-s * .23, 3, 'Y')), True); C.boule(p(s * .235, -.20, -.20), (.09, .16, .13), .05, R3, True)      # socket, hollow cheek
        for i in range(5): C.corde([p(s * (.27 - .02 * i), -.10 - .03 * i, .02), p(s * (.24 - .03 * i), -.17 - .025 * i, -.18), p(s * (.19 - .025 * i), -.18 - .02 * i, -.42)], [.012, .018, .012], .008)      # dry fibres of the cheek
    C.corde([p(0, -.385, .15), p(0, -.42, .05), p(0, -.40, -.02)], [.035, .038, .02], .02); C.boule(p(0, -.40, -.055), (.050, .10, .062), .012, R3, True)
    C.boule(p(0, -.36, -.265), (.155, .13, .075), .015, R3, True)                 # mouth pulled open by the drying
    for z, y, n, l in ((-.215, -.335, 9, -.085), (-.335, -.315, 8, .075)):
        for i in range(n): a = (i - (n - 1) / 2) * .235; x = .150 * math.sin(a * 1.05); q = -.17 + (y + .17) * math.cos(a); C.corde([p(x, q, z), p(x * 1.02, q - .012, z + l * (.8 + .25 * math.sin(i * 2.3)))], [.021, .010], .004)
    for i in range(26):                                                          # dry strands and folds that run over the dome, from the brow to the nape
        x = -.30 + .60 * i / 25 + C.R(-.012, .012); q = [p(x * (.80 + .20 * math.sin(math.radians(b))) + .02 * math.sin(i * 2.1 + b * .05), .02 - .41 * math.cos(math.radians(b)) * math.sqrt(max(1 - (x / .36) ** 2, .05)), .17 + .375 * math.sin(math.radians(b)) * math.sqrt(max(1 - (x / .37) ** 2, .05))) for b in (8, 40, 75, 110, 145, 176)]; C.corde(q, [.006, .014 * C.R(.7, 1.5), .019 * C.R(.7, 1.4), .019, .016, .010], .006)
    for i in range(16): a = -100 + i * 13.3; C.corde([p(.30 * math.sin(math.radians(a)), .05 - .30 * math.cos(math.radians(a)) * .8, .44), p(.36 * math.sin(math.radians(a)), .02 - .42 * math.cos(math.radians(a)), .24), p(.34 * math.sin(math.radians(a)), .02 - .39 * math.cos(math.radians(a)), .06 + .05 * (i % 2))], [.010, .018, .010], .008)
    return C

# ------------------------------------------------------------ surface: fibres, torn skin, colour
def lignes_fibre(P):
    """For every point: nearest limb, place along it (metres), sideways place (2 numbers), distance to its line."""
    n = len(P); best = np.full(n, 9.); F = np.zeros((n, 3)); G = np.zeros(n, int); axes = [[(M.corps(t)[0], None) for t in np.linspace(0, 9, 60)]]
    LT = [(1, M.LB['L'], .75), (2, M.LB['R'], .75), (3, M.LJ['L'], .8), (4, M.LJ['R'], .8)]
    X = np.array([tuple(M.corps(t)[0]) for t in np.linspace(0, 9, 90)]); D = unit(np.gradient(X, axis=0)); H = np.array([tuple(M.corps(t)[1]) for t in np.linspace(0, 9, 90)]); r = np.array([max(M.corps(t)[2:5]) for t in np.linspace(0, 9, 90)]); K = [(0, X, D, H, r, 1.)]
    for g, L, k in LT: X = np.array([tuple(q[0]) for q in L.T]); K.append((g, X, np.array([tuple(q[1]) for q in L.T]), np.array([tuple(q[2]) for q in L.T]), np.array([L.ray(i / L.m * L.n) for i in range(L.m + 1)]), k))
    for g, X, D, H, r, k in K:
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]); i = np.empty(n, int)
        Y = np.cross(D, H); f_ = np.empty((n, 3)); m_ = np.empty(n)
        for a in range(0, n, 20000):                                              # a soft mean over the near points of the line, never the nearest one alone: it jumps, and the folds would climb like stairs
            v = P[a:a + 20000, None] - X[None]; e = (v ** 2).sum(2); i[a:a + 20000] = e.argmin(1); m_[a:a + 20000] = np.sqrt(e.min(1)); w = np.exp(-(e - e.min(1, keepdims=True)) / .09); w /= w.sum(1, keepdims=True); f_[a:a + 20000] = np.stack([((v * H).sum(2) * w).sum(1), ((v * Y).sum(2) * w).sum(1), (((v * D).sum(2) + s) * w).sum(1)], 1)
        d = m_ / r[i] / k + .35 * ((i == 0) | (i == len(X) - 1)); b = d < best; best[b] = d[b]; G[b] = g; F[b] = f_[b]
    return G, F, best
def voisins(Q, n): e = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]); a = np.concatenate([e[:, 0], e[:, 1]]); b = np.concatenate([e[:, 1], e[:, 0]]); return a, b, np.bincount(a, minlength=n).astype(float)
def moyenne(x, v, k=1):
    a, b, c = v
    for _ in range(k): x = np.stack([np.bincount(a, x[b, j], len(c)) for j in range(x.shape[1])], 1) / c[:, None] if x.ndim == 2 else np.bincount(a, x[b], len(c)) / c
    return x
def normales(P, Q): P = np.nan_to_num(P); a = np.cross(P[Q[:, 2]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 1]]); N = np.zeros_like(P); [np.add.at(N, Q[:, i], a) for i in range(4)]; return unit(N)
def garde(P, Q):
    """Only the biggest piece: no crumb left inside."""
    n = len(P); e = np.arange(n); a = np.concatenate([Q[:, 0], Q[:, 1], Q[:, 2], Q[:, 3]]); b = np.concatenate([Q[:, 1], Q[:, 2], Q[:, 3], Q[:, 0]])
    while True:
        m = np.minimum(e[a], e[b]); f = e.copy(); np.minimum.at(f, a, m); np.minimum.at(f, b, m); f = f[f]; 
        if (f == e).all(): break
        e = f
    k = np.bincount(e).argmax(); g = e == k; ou = np.cumsum(g) - 1; q = Q[g[Q[:, 0]]]; return P[g], ou[q]
def finir(C, nom, fibre, relief=1., genre=None, place=None, lisses=()):
    g = C.g; P, Q = g.maille(C.d); P, Q = garde(P, Q); v = voisins(Q, len(P)); P = moyenne(P, v, 1)
    for c, r_, k in lisses: w = pas(r_, r_ * .55, np.linalg.norm(P - np.array(tuple(c)), axis=1))[:, None]; P = P + (moyenne(P, v, k) - P) * w      # where many sheets cross, melted: a knot of ropes bunches up when the arm moves
    N = normales(P, Q); print(nom, len(P), 'points', '%.0f s' % (time.time() - t0), flush=True)
    F = moyenne(fibre(P), v, 30); f = F; r = relief      # smoothed: the nearest point of a bent line jumps, and the folds would climb like stairs
    # fibres along the limb, folds across it, dents, torn places
    w_ = f + .16 * np.stack([bruit(P, 1.6, 50 + i) for i in range(3)], 1); st = bruits(w_, (6.5, 6.5, 1.5), 1, 3); st2 = bruits(w_, (17, 17, 4.5), 2, 2); pli = bruits(f + .10 * bruit(f, 3, 9)[:, None], (2.2, 2.2, 13), 3, 2); ou = pas(.05, .45, bruit(f, (.9, .9, 1.3), 4)); gros = bruits(P, 3.2, 5, 3)
    creuse = lambda x: -np.abs(x) ** .7                                          # ridges between narrow valleys
    d = .0105 * creuse(st) + .005 * st2 + .012 * creuse(pli) * (.35 + .65 * ou) + .016 * gros
    tr = bruits(f + .06 * np.stack([bruit(P, 7, 20 + i) for i in range(3)], 1), (4.2, 4.2, 1.7), 6, 3); trou = pas(.60, .64, tr); bord = np.exp(-((tr - .595) / .022) ** 2); d = d - .020 * trou + .009 * bord
    P = P + N * (d * r)[:, None]; N = normales(P, Q); lap = ((moyenne(P, v, 2) - P) * N).sum(1) / g.h; creux = np.clip(moyenne(lap, v, 2) * 2.6 + .35, 0, 1)      # hollow: the neighbours stand higher
    lu = np.zeros(len(P))
    if place is not None:                                                        # light of the eyes on the bottom of the sockets
        for s in (-1, 1): lu = np.maximum(lu, np.exp(-(np.linalg.norm((P - (s * .150, -.335, .070)) * (.75, 1, 1.15), axis=1) / .060) ** 2))
        m = np.array(place); P = P @ m[:3, :3].T + m[:3, 3]; N = normales(P, Q)
    ton = np.clip(.5 + .5 * bruits(P, (1.3, 1.3, .8), 7, 3) + .25 * bruit(f, (6, 6, .5), 8), 0, 1); c = np.stack([np.clip(creux * .48 + trou * .60, 0, 1), np.zeros(len(P)) if genre is None else genre(P, N), lu, ton], 1); np.savez(os.path.join(M.TR, nom + '.npz'), P=P.astype(np.float32), Q=Q.astype(np.int32), C=c.astype(np.float32), F=F.astype(np.float32), N=N.astype(np.float32)); print('ECRIT', nom, P.min(0).round(2), P.max(0).round(2), '%.0f s' % (time.time() - t0), flush=True)
def genre_tronc(P, N):
    """0 skin, .5 dark skin of the neck and of the belly under the ribs, 1 rib laid bare."""
    X = np.array([tuple(M.corps(t)[0]) for t in np.linspace(0, 9, 91)]); H = np.array([tuple(M.corps(t)[1]) for t in np.linspace(0, 9, 91)]); i = np.empty(len(P), int)
    for a in range(0, len(P), 20000): i[a:a + 20000] = ((P[a:a + 20000, None] - X[None]) ** 2).sum(2).argmin(1)
    t = i / 10; v = P - X[i]; w = np.array([M.corps(x)[2:5] for x in np.linspace(0, 9, 91)])[i]; h = (v * H[i]).sum(1); x = v[:, 0] / w[:, 0]; y = h / np.where(h > 0, w[:, 1], w[:, 2]); a = np.abs(np.degrees(np.arctan2(x, y))); r = np.hypot(x, y); G, _, _ = lignes_fibre(P); n = bruits(P, 3, 11, 2) * 8
    cote_ = pas(62, 78, a + n) * pas(172, 160, a + n) * pas(2.55, 2.9, t + n * .02) * pas(6.35, 5.9, t + n * .02); dedans = pas(.93, .84, r) * pas(2.7, 3.0, t) * pas(6.9, 6.4, t); cou = pas(7.3, 8.2, t + n * .03) * .5; ventre = pas(105, 140, a) * pas(.6, 1.2, t) * pas(3.4, 2.9, t) * .30; return np.where(G == 0, np.maximum(np.maximum(cote_, dedans), np.maximum(cou, ventre)), 0)
def fibre_repere(T): R3 = np.array(T.to_3x3()); o = np.array(tuple(T.translation)); return lambda P: ((P - o) @ R3)[:, [0, 2, 1]]
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; h = float(a[1]) if len(a) > 1 else .013
    for x in a[0].split(','):
        if x == 'tronc': C = Champ((-3.95, -3.65, .55), (3.95, 1.25, 10.35), h, 7); tronc(C); [f(C, c) for c in 'LR' for f in (bras, jambe)]; print('champ', C.g.n, '%.0f s' % (time.time() - t0), flush=True); finir(C, 'tronc', lambda P: lignes_fibre(P)[1], 1., genre_tronc, lisses=[(M.J['bras_' + c] + V((M.cote(c) * -.05, -.05, .0)), .95, 26) for c in 'LR'])
        if x == 'mains': [finir(main(c), 'main_' + c, fibre_repere(M.main_repere(c)), .45) for c in 'LR']
        if x == 'pieds':
            for c in 'LR':
                o = np.array(tuple(M.J['patte_' + c])); 
                def rayonne(P, o=o): v = P - o; r = np.hypot(v[:, 0], v[:, 1]); an = np.arctan2(v[:, 0], v[:, 1]); return np.stack([an * .8, v[:, 2] * .35, r - v[:, 2] * .5], 1)      # the fibres run away from the ankle
                finir(pied(c), 'pied_' + c, rayonne, .8)
        if x == 'crane': finir(crane(), 'crane', lambda P: P[:, [0, 2, 1]], .28, lambda P, N: np.full(len(P), .42), M.TETE @ M.CRANE)
