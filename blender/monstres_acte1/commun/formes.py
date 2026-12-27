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
TUILE = dict(BOIS=.55, CHARBON=.55, OS=.30, GRIFFE=.20, MOUSSE=.15, SOMBRE=.55, OEIL=1, COEUR=.30)
MATS = list(TUILE)

class Boite:
    def __init__(s): s.v, s.f, s.m, s.uv, s.c, s.w, s.piece = [], [], [], [], [], [], []
B = Boite()
def vider(): B.__init__()

def ajoute(vs, fs, mat, uvs, cs, os_):
    """vs points, fs faces, uvs one list per face, cs (dirt, along, glow) per point, os_ bone name, dict, or one of these per point."""
    c0 = sum(vs, V()) / len(vs); vol = sum((vs[f[0]] - c0).dot((vs[f[i]] - c0).cross(vs[f[i + 1]] - c0)) for f in fs for i in range(1, len(f) - 1))
    if vol < 0: fs = [f[::-1] for f in fs]; uvs = [u[::-1] for u in uvs]
    n, ton = len(B.v), R(0, 1); un = lambda w: {w: 1.} if isinstance(w, str) else w
    B.v += [tuple(p) for p in vs]; B.f += [tuple(i + n for i in f) for f in fs]; B.m += [MATS.index(mat)] * len(fs); B.uv += uvs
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
    """Splinter of wood or bone: triangular section with a sharp ridge, torn edges, pointed. P way of the heart line, N outwards (one vector or one per point), w full width, e thickness.
    n: how many teeth along the edges (6 n + 4 rings of triangles); talon: width at the base; large: where it is widest; plis 2: flat top between two ridges, for the big ones; tourne: degrees around its own length, 90 to stand on its edge."""
    P = [V(p) for p in P]; N = [V(q) for q in N] if isinstance(N, (list, tuple)) and hasattr(N[0], '__len__') else [V(N)] * len(P); e = e or w * .34; mat_t = TUILE[mat]; u0, v0 = R(0, 9), R(0, 9); to = math.radians(tourne)
    L = sum((P[i + 1] - P[i]).length for i in range(len(P) - 1)); vs, cs, ws, us = [], [], [], []; cote = 2 + plis; crete = R(-.35, .35); cran = alea.choice((0, 1)); biais = [(R(-.03, .03), R(.03, .10) * alea.choice((-1, 1)), R(-.10, .10), R(-.03, .03)) for _ in range(n)]      # biais: a break runs askew, never straight across like the end of a plank
    ts = [(0, 0)]                                                               # each tooth is a pair of rings close to each other: the edge comes out, then steps back in behind it
    for i in range(n): t = large + (.86 - large) * (i + R(-.12, .12)) / n if n > 1 else R(.40, .58); ts += [(t, 1), (t + R(.02, .05), -1)]
    env = lambda t: talon + (1 - talon) * math.sin(min(t / large, 1) * math.pi / 2) if t < large else max(1 - ((t - large) / (1 - large)) ** 1.85, .04)
    for k, (t, g) in enumerate(ts):
        c = le_long(P, t); d = (le_long(P, min(t + .04, 1)) - le_long(P, max(t - .04, 0))).normalized(); q = le_long(N, t) if len(N) > 1 else N[0]; h, x = base(d, q)
        if to: h, x = h * math.cos(to) + x * math.sin(to), x * math.cos(to) - h * math.sin(to)
        f = env(t); ep = e * (.50 + .50 * math.sin(min(t * 1.2 + .25, 1) * math.pi)); bords = []
        for j in (0, 1):
            mord = g and ((k - 1) // 2 + cran + j) % 2 == 0; bords.append((f * (1 + dents * R(.3, .8) * g if mord else R(.88, 1.06)), d * L * (R(.025, .065) * g if mord else R(-.02, .02))))
        pts = [c - x * w * .5 * bords[0][0] + bords[0][1]] + ([c + x * w * crete * .5 * f + h * ep] if plis == 1 else [c - x * w * .22 * f + h * ep * R(.8, 1.1), c + x * w * .2 * f + h * ep * R(.8, 1.1)]) + [c + x * w * .5 * bords[1][0] + bords[1][1]]
        if g: pts = [q + d * L * z for q, z in zip(pts, biais[(k - 1) // 2])]
        vs += pts; u = 0; ligne = [0]
        for a, b in zip(pts, pts[1:]): u += (b - a).length / mat_t; ligne.append(u)
        us += [(u0 + z, v0 + t * L / mat_t) for z in ligne]; g_ = lueur(t) if callable(lueur) else lueur; cs += [(sale[0] + (sale[1] - sale[0]) * t, t, g_)] * cote; ws += [poids_t(os_, t)] * cote
    m = len(ts); fs, uvs = [], []
    def face(*i): fs.append(i); uvs.append([us[k] for k in i])
    for k in range(m - 1):
        a, b = k * cote, (k + 1) * cote
        for j in range(cote - 1): face(a + j, a + j + 1, b + j + 1, b + j)
        fs.append((a + cote - 1, a, b, b + cote - 1)); u = us[a]; l = w / mat_t; uvs.append([(u[0] + .37 + l, u[1]), (u[0] + .37, u[1]), (u[0] + .37, us[b][1]), (u[0] + .37 + l, us[b][1])])
    z = (m - 1) * cote; j = len(vs); vs.append(P[-1]); us.append((u0 + w * .4 / mat_t, v0 + L / mat_t)); cs.append((sale[1], 1, 0)); ws.append(poids_t(os_, 1))
    for i in range(cote): face(z + i, z + (i + 1) % cote, j)
    face(*range(cote - 1, -1, -1)); ajoute(vs, fs, mat, uvs, cs, ws)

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
def plaque(C, e, os_, mat='OS', dehors=None, dents=.12, coupe=2, biseau=.26, bosse=1.25, creux=.5, sale=(.6, .12), lueur=0):
    """Plate with chiselled edges. C outline in space, e thickness, dehors a direction or nothing: away from the body axis. The rim is the darkest, the top is worn. 4 triangles per point of the torn outline."""
    C = dechirer([V(p) for p in C], dents, coupe); n = len(C); m = sum(C, V()) / n; N = V()
    for i in range(n): N += (C[i] - m).cross(C[(i + 1) % n] - m)
    N.normalize(); ref = V(dehors) if dehors is not None else V((m.x, 0, .3)); N = -N if N.dot(ref) < 0 else N; h, x = base(N, (0, 0, 1)); mat_t = TUILE[mat]; u0, v0 = R(0, 9), R(0, 9)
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

def faisceau(p0, p1, r0, r1, os_, haut, n=9, longs=(.55, .95), vrille=.35, noir=.42, gonfle=1.18, larg=(.75, 1.15), couches=1, coeur=None, t0=(-.06, .42), plis=1):
    """Limb of twisted wood: dark core, long splinters lying on it like muscles, the tips towards p1."""
    p0, p1 = V(p0), V(p1); d = p1 - p0; L = d.length; h, x = base(d, haut); ray = lambda t: (r0 + (r1 - r0) * t) * (1 + (gonfle - 1) * math.sin(min(max(t, 0), 1) * math.pi)); tube([p0, p0.lerp(p1, .5), p1], [ray(0) * .74, ray(.5) * .74, ray(1) * .74], coeur or os_, 'CHARBON', seg=8, sub=1, bouts=('rond', 'rond'), cretes=.13, tors=vrille * .4)
    for c in range(couches):
        for i in range(n):
            a = (i + .5 * c + R(-.18, .18)) * tau / n; f = R(*longs); s = R(*t0) if i % 2 else R(t0[0], t0[0] + .12); s1 = min(s + f, 1.06); v = vrille * R(.6, 1.4); P, N = [], []
            for k in range(4): t = s + (s1 - s) * k / 3; b = a + v * (t - s); u = h * math.cos(b) + x * math.sin(b); P.append(p0 + d * t + u * ray(t) * (.72 + .10 * c + .26 * (k / 3) ** 2 + .04 * R(-1, 1)) + u * L * .035 * (k / 3) ** 3 * R(0, 1.6)); N.append(u)
            w = ray((s + s1) / 2) * tau / n * 1.65 * R(*larg); lame(P, N, w, os_, 'CHARBON' if R(0, 1) < noir else 'BOIS', e=w * R(.30, .42), plis=plis if w > .04 else 1)

def maillage(nom, matieres):
    me = bpy.data.meshes.new(nom); me.from_pydata(B.v, [], B.f); me.polygons.foreach_set('material_index', B.m); u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', [k for f in B.uv for p in f for k in p]); a = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [k for c in B.c for k in c]); q = me.attributes.new('piece', 'INT', 'POINT'); q.data.foreach_set('value', B.piece)
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(24)); me.update(); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); [me.materials.append(matieres[n]) for n in MATS]; G = {}
    for i, w in enumerate(B.w):
        s = sum(w.values())
        for k, x in w.items():
            if x > .001: G.setdefault(k, {}).setdefault(round(x / s, 3), []).append(i)
    for k, d in G.items(): g = o.vertex_groups.new(name=k); [g.add(ix, x, 'REPLACE') for x, ix in d.items()]
    n = {}; [n.__setitem__(MATS[m], n.get(MATS[m], 0) + len(f) - 2) for m, f in zip(B.m, B.f)]
    print('MAILLAGE', nom, len(me.vertices), 'sommets', sum(n.values()), 'triangles', len(set(B.piece)), 'pieces', len(G), 'os', n); return o
