"""Volumes shared by the monsters of act 1. Everything goes into one mesh (boite()), piece by piece; every vertex carries its bone weights.
Creatures face -Y, z up, metres. A piece is always closed and turned outwards: ajoute() measures its volume and flips it if needed.
Vertex colour C: r dirt, g way along the piece, b glow, a shade of the piece."""
import bpy, bmesh, math, random
from mathutils import Vector as V, Matrix, noise

tau = math.tau
alea = random.Random(11)
def R(a, b): return alea.uniform(a, b)
def signe(): return alea.choice((-1, 1))

# material -> metres covered by one tile of its texture
TUILE = dict(BOIS=.55, CHARBON=.55, OS=.30, GRIFFE=.20, MOUSSE=.15, SOMBRE=.55, OEIL=1, COEUR=.30, TREMPE=.95, POURRI=.95, VASE=.45, ALGUE=.25, OSM=.30, EAU=.10, TROU=.5, VERDI=.95, OSC=.30,
             ACIER=.60, RACINE=.55, PLANCHE=.55, POUTRE=.55, TISSU=.30, PLUME=.20)      # from TREMPE on: soaked matter, for what comes out of the lake; from ACIER on: the dead of the battlefield
MATS = list(TUILE); PLI = dict(BOIS=50, CHARBON=50, OEIL=50, TREMPE=62, POURRI=62, VERDI=62, VASE=75, ALGUE=75, EAU=180, TROU=60, ACIER=40, RACINE=62, PLANCHE=40, POUTRE=40, TISSU=80, PLUME=40)      # degrees under which an edge is smooth, else 24

class Boite:
    def __init__(s): s.v, s.f, s.m, s.uv, s.c, s.w, s.piece, s.dessous = [], [], [], [], [], [], [], []
B = Boite()
def vider(): B.__init__()

def ajoute(vs, fs, mat, uvs, cs, os_, dessous=None):
    """vs points, fs faces, uvs one list per face, cs (dirt, along, glow) per point, os_ bone name, dict, or one of these per point, dessous one boolean per face: lies against the body."""
    c0 = sum(vs, V()) / len(vs); vol = sum((vs[f[0]] - c0).dot((vs[f[i]] - c0).cross(vs[f[i + 1]] - c0)) for f in fs for i in range(1, len(f) - 1))
    if vol < 0: fs = [f[::-1] for f in fs]; uvs = [u[::-1] for u in uvs]
    n, ton = len(B.v), R(0, 1); un = lambda w: {w: 1.} if isinstance(w, str) else w
    B.v += [tuple(p) for p in vs]; B.f += [tuple(i + n for i in f) for f in fs]; B.m += [MATS.index(mat)] * len(fs); B.uv += uvs; B.dessous += dessous or [False] * len(fs)
    B.c += [(min(max(c[0], 0), 1), c[1], c[2], ton) for c in cs]; B.w += [un(w) for w in os_] if isinstance(os_, list) else [un(os_)] * len(vs); B.piece += [B.piece[-1] + 1 if B.piece else 0] * len(vs)

def cr(P, t):
    """Catmull-Rom through the control points, t from 0 to len - 1; numbers too."""
    n = len(P) - 1; i = min(max(int(t), 0), n - 1); u = t - i; a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n)]
    return ((b * 2) + (c - a) * u + (a * 2 - b * 5 + c * 4 - d) * u * u + (b * 3 - a - c * 3 + d) * u * u * u) * .5
def le_long(P, t): return cr(P, t * (len(P) - 1))
def poids_t(os_, t): return os_(t) if callable(os_) else os_
def melange(a, b, s0=.2, s1=.8):
    """Weights sliding from bone a to bone b."""
    def f(t): k = min(max((t - s0) / (s1 - s0), 0), 1); return {a: 1 - k, b: k} if 0 < k < 1 else {b if k else a: 1.}
    return f
def base(d, haut):
    """Two axes across d, the first one as close as possible to haut."""
    d = d.normalized(); h = V(haut); h = h - d * h.dot(d); h = h.normalized() if h.length > 1e-4 else d.orthogonal().normalized(); return h, d.cross(h)

def lame(P, N, w, os_, mat='BOIS', e=None, n=2, dents=.24, talon=.38, large=.34, plis=1, sale=(.55, .0), lueur=0, tourne=0):
    """Strand of bark or splinter of bone: a thick rounded back, uneven edges, a frayed end that splits into two points of different lengths. P way of the heart line, N outwards (one vector or one per point), w full width, e thickness.
    n: rings after the base, 1 for the short ones, 3 for the big ones with chipped edges. plis 1: one ridge; 2: a broad back between two shoulders, for the big ones. talon: width at the base; large: where it is widest; dents: how uneven the edges are; tourne: degrees around its own length, 90 to stand on its edge."""
    P = [V(p) for p in P]; N = [V(q) for q in N] if isinstance(N, (list, tuple)) and hasattr(N[0], '__len__') else [V(N)] * len(P); e = e or w * .40; mat_t = TUILE[mat]; u0, v0 = R(0, 9), R(0, 9); to = math.radians(tourne)
    L = sum((P[i + 1] - P[i]).length for i in range(len(P) - 1)); vs, cs, ws, us = [], [], [], []; cote = 2 + plis; crete = R(-.35, .35); fourche = signe()
    def repere(t):
        c = le_long(P, t); d = (le_long(P, min(t + .04, 1)) - le_long(P, max(t - .04, 0))).normalized(); q = le_long(N, t) if len(N) > 1 else N[0]; h, x = base(d, q)
        return (c, d, h * math.cos(to) + x * math.sin(to), x * math.cos(to) - h * math.sin(to)) if to else (c, d, h, x)
    def point(t, u, z, k=0):
        """u across, -.5 to .5 of the width, z height, k slides along: an edge never breaks straight across."""
        c, d, h, x = repere(t); vs.append(c + x * w * u + h * z + d * L * k); us.append((u0 + u * w / mat_t, v0 + (t + k) * L / mat_t)); g_ = lueur(t) if callable(lueur) else lueur; cs.append((sale[0] + (sale[1] - sale[0]) * t, t, g_)); ws.append(poids_t(os_, t)); return len(vs) - 1
    ts = [0] + ([large + (.74 - large) * (k + R(-.12, .12) * (k > 0)) / (n - 1) for k in range(n)] if n > 1 else [R(.42, .58)])
    for k, t in enumerate(ts):
        f = talon if k == 0 else 1 if k == 1 else R(.76, 1.); ep = e * (.62 if k == 0 else 1 if k == 1 else .88); g, d_ = (.5 * f * (1 + dents * R(-.7, .5) * (k > 0)) for _ in (0, 1)); z = R(-.05, .05) * (k > 0)
        point(t, -g, 0, z + R(-.03, .03))
        if plis == 1: point(t, crete * f * .5, ep, z)
        else: point(t, -g * .52, ep * R(.85, 1.1), z); point(t, d_ * .52, ep * R(.8, 1.05), z)
        point(t, d_, 0, z + R(-.03, .03))
    fs, uvs, de = [], [], []
    def face(*i, bas=False): fs.append(i); uvs.append([us[k] if not bas else (us[k][0] + .37, us[k][1]) for k in i]); de.append(bas)
    for k in range(len(ts) - 1):
        a, b = k * cote, (k + 1) * cote
        for j in range(cote - 1): face(a + j, a + j + 1, b + j + 1, b + j)
        face(a + cote - 1, a, b, b + cote - 1, bas=True)
    # frayed end: long point A, notch M, short point B
    z = (len(ts) - 1) * cote; q = z + cote - 1; t = ts[-1]; court = t + (1 - t) * R(.42, .78); A = point(1, fourche * -.10, e * .10); M = point(t + (court - t) * R(.05, .45), fourche * R(.06, .20), e * .42); X = point(court, fourche * R(.24, .40), e * .12)
    if fourche < 0: A, X = X, A
    face(z, z + 1, A); face(A, z + 1, M); face(q - 1, q, X); face(q - 1, X, M); face(z, A, M, bas=True); face(q, M, X, bas=True); face(q, z, M, bas=True)
    if plis == 2: face(z + 1, z + 2, M)
    face(*range(cote - 1, -1, -1), bas=True); ajoute(vs, fs, mat, uvs, cs, ws, de)

def tube(P, r, os_, mat='BOIS', seg=6, sub=2, bouts=('plat', 'pointe'), aplati=1, haut=(0, 0, 1), bosses=.12, cretes=0, sale=(.4, .1), lueur=0, tors=0):
    """Branch, root, tooth, horn, core of a limb. r one number or one per control point; cretes: grooves along it; tors: turns of these grooves."""
    P = [V(p) for p in P]; r = [r] * len(P) if isinstance(r, (int, float)) else list(r); M = (len(P) - 1) * sub; mat_t = TUILE[mat]; u0, v0 = R(0, 9), R(0, 9); vs, cs, ws, us = [], [], [], []; l = 0; h = V(haut); avant = None
    pointe = bouts[1] == 'pointe'
    for k in range(M + 1):
        t = k / M; c = le_long(P, t); d = le_long(P, min(t + .5 / M, 1)) - le_long(P, max(t - .5 / M, 0)); h, x = base(d, h); l += (c - avant).length if avant else 0; avant = c; q = max(le_long(r, t), .0005); g_ = lueur(t) if callable(lueur) else lueur
        if pointe and k == M: break
        for i in range(seg):
            a = i * tau / seg; f = 1 + bosses * R(-1, 1) + (cretes * (1 if i % 2 else -1)); b = a + tors * tau * t; vs.append(c + (h * math.cos(b) * aplati + x * math.sin(b)) * q * f); us.append((u0 + i / seg * tau * max(r) / mat_t, v0 + l / mat_t))
        cs += [(sale[0] + (sale[1] - sale[0]) * t, t, g_)] * seg; ws += [poids_t(os_, t)] * seg
    m = len(vs) // seg; fs, uvs = [], []; du = tau * max(r) / seg / mat_t
    for k in range(m - 1):
        for i in range(seg): a, b = k * seg, (k + 1) * seg; j = (i + 1) % seg; fs.append((a + i, a + j, b + j, b + i)); uvs.append([us[a + i], (us[a + i][0] + du, us[a + i][1]), (us[b + i][0] + du, us[b + i][1]), us[b + i]])
    def bout(k, q, arrondi):
        a = k * seg; j = len(vs); vs.append(q); cs.append(cs[a]); ws.append(ws[a])
        for i in range(seg): s = (i, (i + 1) % seg); fs.append((a + s[0], a + s[1], j)); uvs.append([us[a + s[0]], (us[a + s[0]][0] + du, us[a + s[0]][1]), (us[a + s[0]][0] + du / 2, us[a][1] + (vs[a] - q).length / mat_t)])
        if k == 0: fs[-seg:] = [f[::-1] for f in fs[-seg:]]; uvs[-seg:] = [u[::-1] for u in uvs[-seg:]]
    d0 = (P[1] - P[0]).normalized(); d1 = (P[-1] - P[-2]).normalized(); bout(0, P[0] - d0 * r[0] * (.45 if bouts[0] == 'rond' else 0), 0); bout(m - 1, P[-1] + (d1 * r[-1] * .45 if bouts[1] == 'rond' else V()), 0); ajoute(vs, fs, mat, uvs, cs, ws)

def os_long(P, r, os_, mat='OS', noeuds=1.45, seg=6, **k):
    """Finger bone, spur: thin in the middle, swollen and cut at both ends."""
    P = [V(p) for p in P]; n = 5; tube([le_long(P, i / (n - 1)) for i in range(n)], [r * noeuds * .92, r * noeuds, r * .86, r * noeuds * .96, r * noeuds * .8], os_, mat, seg=seg, sub=1, bouts=('rond', 'rond'), **k)

def dechirer(C, amp, coupe=2):
    """Torn outline: every side of the contour is cut into pieces that no longer line up."""
    o = []
    for i, a in enumerate(C):
        b = C[(i + 1) % len(C)]; o.append(V(a)); d = V(b) - V(a); m = sum((V(q) for q in C), V()) / len(C)
        for k in range(1, coupe): p = V(a) + d * (k / coupe + R(-.12, .12)); o.append(p + (m - p).normalized() * d.length * amp * R(-.5, 1))
    return o
def plaque(C, e, os_, mat='OS', dehors=None, dents=.12, coupe=2, biseau=.26, bosse=1.25, creux=.5, sale=(.6, .12), lueur=0, fil=(0, 0, 1)):
    """Plate with chiselled edges. C outline in space, e thickness, dehors a direction or nothing: away from the body axis; fil: which way its grain runs. The rim is the darkest, the top is worn. 4 triangles per point of the torn outline."""
    C = dechirer([V(p) for p in C], dents, coupe); n = len(C); m = sum(C, V()) / n; N = V()
    for i in range(n): N += (C[i] - m).cross(C[(i + 1) % n] - m)
    N.normalize(); ref = V(dehors) if dehors is not None else V((m.x, 0, .3)); N = -N if N.dot(ref) < 0 else N; h, x = base(N, fil); mat_t = TUILE[mat]; u0, v0 = R(0, 9), R(0, 9)
    D = [p.lerp(m, biseau * R(.65, 1.35)) + N * e * R(.75, 1.2) for p in C]; som = m + (D[0] - m) * R(-.2, .3) + N * e * bosse; vs = C + D + [som, m - N * e * creux]
    uv = lambda p: (u0 + (p - m).dot(x) / mat_t, v0 + (p - m).dot(h) / mat_t); fs, uvs = [], []; cs = [(sale[0], 0, lueur)] * n + [(sale[1], .5, lueur)] * n + [(sale[1], 1, lueur), (1, 0, 0)]
    def face(*i): fs.append(i); uvs.append([uv(vs[k]) for k in i])
    for i in range(n): j = (i + 1) % n; face(i, j, n + j, n + i); face(n + i, n + j, 2 * n); face(j, i, 2 * n + 1)
    ajoute(vs, fs, mat, uvs, cs, os_ if isinstance(os_, (str, dict)) else [os_(p) for p in vs])

def coque(anneaux, os_, mat='OS', sale=.35, lueur=None, ferme=True):
    """Skin stretched over rings that have the same number of points, both ends closed. os_ and lueur may depend on the point."""
    n = len(anneaux[0]); vs = [V(p) for a in anneaux for p in a]; m = len(anneaux); mat_t = TUILE[mat]; u0 = R(0, 9); us = []; l = 0; mil = [sum((V(p) for p in a), V()) / n for a in anneaux]
    for k, a in enumerate(anneaux):
        l += (mil[k] - mil[k - 1]).length / mat_t if k else 0; u = 0
        for i in range(n): us.append((u0 + u, l)); u += (V(a[(i + 1) % n]) - V(a[i])).length / mat_t
    fs, uvs = [], []
    for k in range(m - 1):
        for i in range(n): a, b = k * n, (k + 1) * n; j = (i + 1) % n; fs.append((a + i, a + j, b + j, b + i)); d = (vs[a + j] - vs[a + i]).length / mat_t; uvs.append([us[a + i], (us[a + i][0] + d, us[a + i][1]), (us[b + i][0] + d, us[b + i][1]), us[b + i]])
    for k in (0, m - 1):
        j = len(vs); vs.append(mil[k])
        for i in range(n): a = k * n; f = (a + (i + 1) % n, a + i, j) if k == 0 else (a + i, a + (i + 1) % n, j); fs.append(f); uvs.append([(u0 + vs[q].x / mat_t, vs[q].z / mat_t) for q in f])
    ajoute(vs, fs, mat, uvs, [(sale, 0, lueur(p) if lueur else 0) for p in vs], os_ if isinstance(os_, (str, dict)) else [os_(p) for p in vs])

def racine(p, d, l, r, os_, mat='MOUSSE', n=4, tombe=.6, seg=4, **k):
    """Thin root or lichen, hanging."""
    p = V(p); d = V(d).normalized(); P = [p]
    for i in range(n): d = (d + V((R(-.3, .3), R(-.3, .3), -tombe))).normalized(); P.append(P[-1] + d * l / n)
    tube(P, [r * (1 - i / n * .8) for i in range(n + 1)], os_, mat, seg=seg, sub=1, bosses=.25, sale=(.3, .5), **k)
def ronce(p, d, l, r, os_, mat='CHARBON', courbe=(0, 0, 0), rameaux=2, seg=4):
    """Dead twig with thorns or smaller twigs on it."""
    p, d, c = V(p), V(d).normalized(), V(courbe); P = [p + d * l * t + c * l * t * t + V((R(-1, 1), R(-1, 1), R(-1, 1))) * l * .05 * (0 < t < 1) for t in (0, .35, .7, 1)]; tube(P, [r, r * .8, r * .5, r * .1], os_, mat, seg=seg, sub=1, bosses=.2)
    for i in range(rameaux): t = R(.25, .8); q = le_long(P, t); u = (d + c * t * 2 + V((R(-1, 1), R(-1, 1), R(-1, 1))) * .9).normalized(); k = l * R(.16, .34); tube([q, q + u * k * .5 + c * k * .1, q + u * k + c * k * .4], [r * .5, r * .35, r * .06], os_, mat, seg=3, sub=1)

def faisceau(p0, p1, r0, r1, os_, haut, n=9, longs=(.55, .95), vrille=.35, noir=.42, gonfle=1.18, larg=(.75, 1.15), eclats=0, coeur=None, t0=(-.06, .42), plis=2, mats=('CHARBON', 'BOIS')):
    """Limb of twisted wood: dark core, splinters lying on it like muscles, the tips towards p1. eclats: how many short splinters lie on top of them, spread along the limb, each one more slanted."""
    p0, p1 = V(p0), V(p1); d = p1 - p0; L = d.length; h, x = base(d, haut); ray = lambda t: (r0 + (r1 - r0) * t) * (1 + (gonfle - 1) * math.sin(min(max(t, 0), 1) * math.pi)); tube([p0, p0.lerp(p1, .5), p1], [ray(0) * .74, ray(.5) * .74, ray(1) * .74], coeur or os_, mats[0], seg=8, sub=1, bouts=('rond', 'rond'), cretes=.13, tors=vrille * .4)
    for c, m in enumerate((n, eclats)):
        for i in range(m):
            a = (i + R(-.18, .18)) * tau / m; f = R(*longs); s = R(*t0) if i % 2 else R(t0[0], t0[0] + .12)
            if c: f = R(.30, .46); s = .04 + .58 * ((i * .618 + .25) % 1)
            s1 = min(s + f, 1.06); v = vrille * R(.6, 1.4) * (1 + c); P, N = [], []; leve = R(0, 1.6) if i % 4 == 0 else 0
            for k in range(4): t = s + (s1 - s) * k / 3; b = a + v * (t - s); u = h * math.cos(b) + x * math.sin(b); P.append(p0 + d * t + u * ray(t) * (((.70, .88, .92, .90), (.80, .99, 1.01, .97))[c][k] + .05 * R(-1, 1)) + u * L * .02 * (k / 3) ** 3 * leve); N.append(u)
            w = ray((s + s1) / 2) * tau / n * (1.65, 1.15)[c] * R(*larg); lame(P, N, w, os_, mats[0] if R(0, 1) < noir else mats[1], e=w * R(.30, .42), plis=plis, talon=.6)

def coulure(p, l, r, os_, mat='VASE', d=(0, 0, -1), n=6, seg=5, goutte=0., aplati=.6, ecart=.05):
    """Strand of sludge or weed that hangs from p: beaded, never the same width twice, thinner and thinner. os_(t): t 0 at the top, 1 at the end. goutte: size of the drop of water under it."""
    p, d = V(p), V(d).normalized(); h, x = base(d, (R(-1, 1), R(-1, 1), .01)); P = [p + d * l * k / n + (h * R(-1, 1) + x * R(-1, 1)) * l * ecart * min(k, 1.5) / n * 2 for k in range(n + 1)]; tube(P, [r * (1 - .80 * (k / n) ** 1.2) * (R(.90, 1.45) if k % 2 else R(.50, .80)) if 0 < k < n else r * (1.1 if k == 0 else .12) for k in range(n + 1)], os_, mat, seg=seg, sub=1, bouts=('rond', 'pointe'), aplati=aplati, haut=tuple(h), bosses=.16, sale=(.5, .2))
    if goutte: b = P[-1]; g = goutte; tube([b + V((0, 0, g * .8)), b - V((0, 0, g * 1.4)), b - V((0, 0, g * 2.2))], [g * .10, g * .60, g * .36], poids_t(os_, 1.), 'EAU', seg=4, sub=1, bouts=('plat', 'rond'), bosses=0)

# ------------------------------------------------------------ plates, cloth, nails: what men made
def nappe(P, e, os_, mat, dehors, sale=(.5, .2), lueur=0):
    """Closed sheet of thickness e laid on a grid of points: P[i][j], i down, j across. dehors: a direction, or a function of the point, on the side that is seen. os_: bone, dict, or function of (u, v), 0 to 1 across and down."""
    n, m = len(P), len(P[0]); mat_t = TUILE[mat]; u0, v0 = R(0, 9), R(0, 9); N = [[(P[min(i + 1, n - 1)][j] - P[max(i - 1, 0)][j]).cross(P[i][min(j + 1, m - 1)] - P[i][max(j - 1, 0)]) for j in range(m)] for i in range(n)]
    N = [[q.normalized() if q.length > 1e-12 else V((0, 0, 1)) for q in l] for l in N]; k = sum(N[i][j].dot(dehors(P[i][j]) if callable(dehors) else V(dehors)) for i in range(n) for j in range(m)); k = 1 if k >= 0 else -1
    X, Y = [0.], [0.]
    for j in range(1, m): X.append(X[-1] + (P[n // 2][j] - P[n // 2][j - 1]).length / mat_t)
    for i in range(1, n): Y.append(Y[-1] + (P[i][m // 2] - P[i - 1][m // 2]).length / mat_t)
    vs = [P[i][j] + N[i][j] * k * e * c for c in (.5, -.5) for i in range(n) for j in range(m)]; T = n * m; a = lambda i, j, c=0: c * T + i * m + j; uv = lambda q, d=0.: (u0 + X[q % T % m] + .37 * (q >= T) + d, v0 + Y[q % T // m]); fs, uvs, de = [], [], []
    def face(f, u, bas=False): fs.append(f); uvs.append(u); de.append(bas)
    for i in range(n - 1):
        for j in range(m - 1): f = (a(i, j), a(i + 1, j), a(i + 1, j + 1), a(i, j + 1)); face(f, [uv(q) for q in f]); g = tuple(q + T for q in f[::-1]); face(g, [uv(q) for q in g], True)
    tour = [(0, j) for j in range(m)] + [(i, m - 1) for i in range(1, n)] + [(n - 1, j) for j in range(m - 2, -1, -1)] + [(i, 0) for i in range(n - 2, 0, -1)]
    for q, r in zip(tour, tour[1:] + tour[:1]): f = (a(*q), a(*r), a(*r, 1), a(*q, 1)); x = uv(f[0]), uv(f[1]); d = e / mat_t; face(f, [x[0], x[1], (x[1][0] + d, x[1][1] + d), (x[0][0] + d, x[0][1] + d)])
    if k < 0: fs = [f[::-1] for f in fs]; uvs = [u[::-1] for u in uvs]
    t = [(j / (m - 1), i / (n - 1)) for i in range(n) for j in range(m)] * 2; ajoute(vs, fs, mat, uvs, [(sale[0] + (sale[1] - sale[0]) * v, v, lueur) for u, v in t], [os_(u, v) for u, v in t] if callable(os_) else os_, de)
def surface(f, dehors):
    """s(u, v, h): point of the surface f(u, v), h metres above it, and its normal."""
    def s(u, v, h=0.):
        d = .01; p = f(u, v); n = (f(u, v + d) - f(u, v - d)).cross(f(u + d, v) - f(u - d, v)); n = n.normalized() if n.length > 1e-12 else V((0, 0, 1)); n = -n if n.dot(dehors(p) if callable(dehors) else V(dehors)) < 0 else n; return p + n * h, n
    return s
def tole(f, nu, nv, e, os_, dehors, mat='ACIER', dents=(.03, .14, .04, .04), bosse=.005, **k):
    """Battered plate: f(u, v) from 0 to 1 across and down, nu x nv points, dents: how deep the edges are torn (top, bottom, left, right; share of the plate), bosse: metres of bumps. Returns the surface really built, bumps and thickness included: s(u, v, h), to nail rivets and cracks on it."""
    s = surface(f, dehors); P = []; ph = alea.randrange(2); g = V((R(0, 99), R(0, 99), R(0, 99))); d = lambda x, i: x * (R(0, .3) + (R(.25, 1.) if (i + ph) % 2 else 0) * (1.6 if R(0, 1) < .2 else 1))
    for i in range(nv):
        P.append([])
        for j in range(nu):
            u, v = j / (nu - 1), i / (nv - 1); du, dv = 1 / (nu - 1), 1 / (nv - 1)
            if 0 < j < nu - 1: u += R(-.22, .22) * du
            if 0 < i < nv - 1: v += R(-.18, .18) * dv
            if i == 0: v += d(dents[0], j)
            if i == nv - 1: v -= d(dents[1], j)
            if j == 0: u += d(dents[2], i)
            if j == nu - 1: u -= d(dents[3], i)
            p, n = s(u, v); P[-1].append(p + n * noise.noise(p * 13 + g) * bosse * 2)
    def bati(u, v, h=0.): p, n = s(u, v); return p + n * (noise.noise(p * 13 + g) * bosse * 2 + e * .5 + h), n
    nappe(P, e, os_, mat, dehors, **k); return bati
def rivet(p, n, r, os_, mat='ACIER', seg=5):
    """Head of a nail."""
    h, x = base(n, (.31, .22, .9)); vs = [p + n * z + (h * math.cos(i * tau / seg) + x * math.sin(i * tau / seg)) * q for z, q in ((-.003, r), (r * .60, r * .62)) for i in range(seg)]; fs = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg, 2 * seg)), tuple(range(seg - 1, -1, -1))]; u0 = R(0, 9)
    ajoute(vs, fs, mat, [[(u0 + (vs[i] - p).dot(h) / TUILE[mat], (vs[i] - p).dot(x) / TUILE[mat]) for i in f] for f in fs], [(.7, 0, 0)] * seg + [(.0, 0, 0)] * seg, os_, [False] * (seg + 1) + [True])
def fente(s, pts, w, os_, haut=.0006):
    """Black crack along the points (u, v) of a surface s, w metres wide in the middle, pointed at both ends."""
    q = [s(u, v, haut) for u, v in pts]; n = len(q) - 1; tube([a for a, _ in q], [.0004] + [w * R(.30, 1.2) * .5 for _ in range(n - 1)] + [.0004], os_, 'TROU', seg=3, sub=1, bouts=('plat', 'plat'), aplati=.35, haut=tuple(sum((b for _, b in q), V())), bosses=.0)
def etoile(s, u, v, r, os_, n=6, haut=.0014):
    """Hole punched through a plate: a black star with uneven rays."""
    p, k = s(u, v, haut); h, x = base(k, (.2, .1, 1)); a0 = R(0, tau); c = [p + (h * math.cos(a) + x * math.sin(a)) * q for i in range(n) for a, q in ((a0 + i * tau / n + R(-.2, .2), r * R(.7, 1.5)), (a0 + (i + .5) * tau / n, r * R(.28, .5)))]; m = 2 * n; vs = c + [p, p - k * .006]; ajoute(vs, [(i, (i + 1) % m, m) for i in range(m)] + [((i + 1) % m, i, m + 1) for i in range(m)], 'TROU', [[(0, 0)] * 3] * (2 * m), [(0, 0, 0)] * (m + 2), os_)
def motte(p, n, r, os_, mat='MOUSSE', plat=.45, brins=3):
    """Tuft of moss: a low uneven lump and a few strands."""
    p, n = V(p), V(n).normalized(); h, x = base(n, (.3, .1, 1)); m = 7; t = R(0, tau); an = lambda q, z, v: [p + (h * math.cos(t + i * tau / m) + x * math.sin(t + i * tau / m)) * r * q * R(1 - v, 1 + v) + n * r * z * R(.8, 1.2) for i in range(m)]; coque([an(1., -.12, .25), an(.86, plat * .55, .22), an(.42, plat, .3)], os_, mat, sale=.3)
    for _ in range(brins): a = R(0, tau); u = h * math.cos(a) + x * math.sin(a); racine(p + u * r * .6, u + n * .5, r * R(.8, 1.6), r * R(.07, .13), os_, mat, n=2, seg=3)

def elaguer(seuil=.02, garde=('OEIL', 'COEUR'), ecart=4e-4):
    """Takes off the pieces that nobody can see: from every face, 26 rays towards the outside; a piece is kept when more than `seuil` of them reach the open air. Every piece keeps its own shade: nothing else changes. ecart: how far from the face the rays leave; the four corners of a face of a bumpy tube are not in one plane, 5 mm for the big roots, else they start under the skin and the whole root is thrown away."""
    from mathutils.bvhtree import BVHTree
    T = BVHTree.FromPolygons(B.v, B.f); D = [V((x, y, z)).normalized() for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z]; vus, tous = {}, {}
    for f, m in zip(B.f, B.m):
        k = B.piece[f[0]]; p = [V(B.v[i]) for i in f]; n = (p[1] - p[0]).cross(p[2] - p[0]).normalized(); c = sum(p, V()) / len(p) + n * ecart
        for d in D:
            if d.dot(n) > .15: tous[k] = tous.get(k, 0) + 1; vus[k] = vus.get(k, 0) + (T.ray_cast(c, d)[0] is None)
        if MATS[m] in garde: vus[k] = 9e9
    mort = {k for k in tous if vus[k] <= seuil * tous[k]}; ou = {}
    for i, k in enumerate(B.piece):
        if k not in mort: ou[i] = len(ou)
    g = [i for i, f in enumerate(B.f) if f[0] in ou]; avant = sum(len(f) - 2 for f in B.f); B.f, B.m, B.uv, B.dessous = [tuple(ou[j] for j in B.f[i]) for i in g], [B.m[i] for i in g], [B.uv[i] for i in g], [B.dessous[i] for i in g]
    B.v, B.c, B.w, B.piece = ([x[i] for i in ou] for x in (B.v, B.c, B.w, B.piece)); print('ELAGUE', len(mort), 'pieces cachees', avant - sum(len(f) - 2 for f in B.f), 'triangles')

def maillage(nom, matieres):
    me = bpy.data.meshes.new(nom); me.from_pydata(B.v, [], B.f); me.polygons.foreach_set('material_index', B.m); u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', [k for f in B.uv for p in f for k in p]); a = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [k for c in B.c for k in c]); q = me.attributes.new('piece', 'INT', 'POINT'); q.data.foreach_set('value', B.piece)
    me.shade_smooth(); q = me.attributes.new('dessous', 'BOOLEAN', 'FACE'); q.data.foreach_set('value', B.dessous); bm = bmesh.new(); bm.from_mesh(me)      # wood has rounded backs, bone keeps its chiselled facets
    for x in bm.edges: x.smooth = x.calc_face_angle(math.pi) < math.radians(PLI.get(MATS[x.link_faces[0].material_index], 24))
    bm.to_mesh(me); bm.free(); me.update(); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); [me.materials.append(matieres[n]) for n in MATS]; G = {}
    for i, w in enumerate(B.w):
        s = sum(w.values())
        for k, x in w.items():
            if x > .001: G.setdefault(k, {}).setdefault(round(x / s, 3), []).append(i)
    for k, d in G.items(): g = o.vertex_groups.new(name=k); [g.add(ix, x, 'REPLACE') for x, ix in d.items()]
    n = {}; [n.__setitem__(MATS[m], n.get(MATS[m], 0) + len(f) - 2) for m, f in zip(B.m, B.f)]
    print('MAILLAGE', nom, len(me.vertices), 'sommets', sum(n.values()), 'triangles', len(set(B.piece)), 'pieces', len(G), 'os', n); return o
