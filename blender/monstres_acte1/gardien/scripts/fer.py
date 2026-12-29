"""Iron, chains, cloth, heart and eyes of the Gardien, piece by piece in the Boite of commun/formes.py (each piece is closed and carries its bones). Everything is in the rest pose of modele.py."""
import modele as M; from modele import *
import formes as F; from formes import *; from squelette import lisse
for n, t, p in (('FER', 1.1, 62), ('LINGE', 1.3, 75), ('BOURRE', 1.0, 45)):
    if n not in F.MATS: F.MATS.append(n)
    F.TUILE[n] = t; F.PLI[n] = p
up = V((0, 0, 1))
def bande(P, N, w, e, os_, mat='FER', biseau=.012, sale=.35, use=.004, bouts=True, mince=None):
    """Flat bar of iron along P: N outwards (one per point), w wide, e thick, edges knocked off, a little uneven."""
    P = [V(p) for p in P]; N = [V(n) for n in N]; n = len(P); vs, us, l = [], [], 0; u0, v0 = R(0, 9), R(0, 9); mt = F.TUILE[mat]; q = [(-.5, 0), (-.5, 1), (.5, 1), (.5, 0)]
    for k in range(n):
        d = (P[min(k + 1, n - 1)] - P[max(k - 1, 0)]).normalized(); h = (N[k] - d * d.dot(N[k])).normalized(); x = d.cross(h); l += (P[k] - P[k - 1]).length if k else 0; ww = w * R(.965, 1.03) * (mince[k] if mince else 1.); o = V((R(-1, 1), R(-1, 1), R(-1, 1))) * use
        for a, b in q: vs.append(P[k] + o + x * (a * ww - math.copysign(biseau * b, a)) + h * e * b * R(.93, 1.05)); us.append((u0 + (a + b * .3) * w / mt, v0 + l / mt))
    fs, uvs = [], []; f = lambda *i: (fs.append(i), uvs.append([us[j] for j in i]))
    for k in range(n - 1):
        for j in range(4): a, b = k * 4, k * 4 + 4; m = (j + 1) % 4; f(a + j, a + m, b + m, b + j)
    f(3, 2, 1, 0); f(*(4 * n - 4 + j for j in range(4))); ajoute(vs, fs, mat, uvs, [(sale, .5, 0)] * len(vs), os_ if isinstance(os_, (str, dict)) else [os_(p) for p in vs])
def clou(p, n, r, os_, h=.9, haut=(.3, .2, 1), mat='FER'):
    """Stud: a small pyramid on a square foot."""
    n = V(n).normalized(); a, x = base(n, haut); c = [(1, 1), (-1, 1), (-1, -1), (1, -1)]; vs = [V(p) + (a * i + x * j) * r * k + n * z for k, z in ((.72, -.02), (.72, r * .28)) for i, j in c] + [V(p) + n * r * (h + .28)]; fs = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)] + [(3, 2, 1, 0)]; u = [((V(p) - q).dot(a) / 1.1 + r, (V(p) - q).dot(x) / 1.1) for q in vs]; ajoute(vs, fs, mat, [[u[i] for i in f] for f in fs], [(.6, 0, 0)] * 8 + [(0, 0, 0)], os_)
def pointe(p, d, l, w, os_, haut=(0, -1, 0), pied=.16, ventre=1.28, plat=1., mat='FER'):
    """Spike: square neck, a collar that widens, a long point with four faces."""
    p, d = V(p), V(d).normalized(); a, x = base(d, haut); c = [(1, 1), (-1, 1), (-1, -1), (1, -1)]; vs = [p + d * l * t + (a * i * plat + x * j) * w * .5 * k for t, k in ((-.06, .85), (pied, .90), (pied + .14, ventre)) for i, j in c] + [p + d * l]; fs = [(3, 2, 1, 0)] + [(4 * s + i, 4 * s + (i + 1) % 4, 4 * s + 4 + (i + 1) % 4, 4 * s + 4 + i) for s in (0, 1) for i in range(4)] + [(8 + i, 8 + (i + 1) % 4, 12) for i in range(4)]; g = R(0, 9); u = [(g + (q - p).dot(a) / 1.1 + (q - p).dot(x) / 1.7, g + (q - p).dot(d) / 1.1) for q in vs]; ajoute(vs, fs, mat, [[u[i] for i in f] for f in fs], [(.5, 0, 0)] * 8 + [(.15, 0, 0)] * 4 + [(0, 1, 0)], os_)
def maillon(p, d, n, os_, lon=LONG, larg=.39, fil=FIL, m=12, seg=6, use=.06, mat='FER'):
    """Forged link centred on p: d along the chain, n across its opening (normal of its plane). Straight sides, round ends, hammered."""
    p, d = V(p), V(d).normalized(); n = V(n); n = (n - d * n.dot(d)).normalized(); x = d.cross(n); r = larg / 2 - fil; b = lon / 2 - fil - r; vs, us = [], []; u0, v0 = R(0, 9), R(0, 9); mt = F.TUILE[mat]; C = []
    for i in range(m):
        t = i / m * 4; s = int(t); q = t - s                                      # two half circles of 4 points and a more, two straight sides
        a = -90 + 360 * i / m; C.append((x * math.cos(rad(a)) * r + d * (math.sin(rad(a)) * r + math.copysign(b, math.sin(rad(a))) * min(1, abs(math.sin(rad(a))) * 1.6))))
    l = 0
    for i, c in enumerate(C):
        t = (C[(i + 1) % m] - C[i - 1]).normalized(); o = t.cross(n); l += (C[i] - C[i - 1]).length if i else 0; f = fil * R(1 - use, 1 + use)
        for j in range(seg): w = tau * (j + .5) / seg; vs.append(p + c + (n * math.cos(w) * 1.04 + o * math.sin(w)) * f); us.append((u0 + j / seg * tau * fil / mt, v0 + l / mt))
    fs, uvs = [], []; du, dv = tau * fil / seg / mt, l / (m - 1) / mt
    for i in range(m):
        for j in range(seg): a, b_ = i * seg, ((i + 1) % m) * seg; k = (j + 1) % seg; fs.append((a + j, a + k, b_ + k, b_ + j)); u, v = us[a + j]; uvs.append([(u, v), (u + du, v), (u + du, v + dv), (u, v + dv)])
    ajoute(vs, fs, mat, uvs, [(.45, 0, 0)] * len(vs), os_)
def le_long_de(P, pas):
    """Points every `pas` metres along a polyline."""
    P = [V(p) for p in P]; o = [P[0]]; r = pas
    for a, b in zip(P, P[1:]):
        L = (b - a).length; s = r
        while s <= L: o.append(a.lerp(b, s / L)); s += pas
        r = s - L
    return o
def chaine_posee(P, N, os_, pas=PAS, k=1., m=10, seg=6, ferme=False, incline=42):
    """Chain lying on the body: links every pas metres, tilted one way then the other. P points, N outwards, both smooth; k: size of the links."""
    n = 14 * (len(P) - 1); Q = [cr(P, i * (len(P) - 1) / n) for i in range(n + 1)]; X = le_long_de(Q, pas); g = lambda p: cr(N, min(range(n + 1), key=lambda i: (Q[i] - p).length) * (len(P) - 1) / n)
    for i in range(len(X) - 1): a, b = X[i], X[i + 1]; c = (a + b) / 2; d = (b - a).normalized(); h = g(c); h = (h - d * d.dot(h)).normalized(); t = rad(incline + R(-7, 7)) * (1 if i % 2 else -1); maillon(c, d, h * math.cos(t) + d.cross(h) * math.sin(t), os_(c), LONG * k, .39 * k, FIL * k, m, seg)
def chaine_os(noms, P, n0, k=1., m=12, seg=6, larg=.39):
    """Moving chain: one bone per link, every other link a quarter turn."""
    for i, nom in enumerate(noms): a, b = P[i], P[i + 1]; d = (b - a).normalized(); h, x = base(d, n0); maillon((a + b) / 2, d, h if i % 2 else x, nom, LONG * k, larg * k, FIL * k, m, seg)

# ------------------------------------------------------------ cage
def crochet(q): return TETE @ V(q)
def cage():
    t = 'tete'; T3 = TETE.to_3x3(); rayonne = lambda i: V((math.sin(i * tau / N_BARRES), -math.cos(i * tau / N_BARRES), 0)); dehors_ = lambda q: T3 @ V((q.x, q.y / 1.12, .0)).normalized()
    for (h, w), e in zip(CERCLES, (.050, .042)):                                  # hoops: flat pieces from one bar to the next
        for i in range(0, N_BARRES, 2):
            q = [barre(i + j, h, 1.075) for j in (-.12, .5, 1, 1.5, 2.12)]; bande([crochet(p) for p in q], [dehors_(p) for p in q], w * R(.94, 1.06), e + .012 * (i % 4 == 0), t, use=.005)
        for i in range(N_BARRES): p = barre(i, h, 1.17); (clou(crochet(p), dehors_(p), .046 if h > 0 else .036, t, 1.1, haut=(0, 0, 1)) if i % 2 == 0 or h > 0 else None)
    for i in range(N_BARRES):
        j = i if i <= 8 else i - 16; av = j in AVANT; gros = j % 2 == 0; w = (.160 if gros else .128) * R(.93, 1.07); e = .040; hb = -1.10 - .10 * R(0, 1) * gros
        H = [hb, -.93, -.62, -.31, -.05, .15, .30, .44]; q = [barre(j, h, 1.0 if not (h in (-.93, .30)) else 1.01) for h in H]; q = [p + V((R(-.007, .007), R(-.007, .007), 0)) for p in q]
        if av:
            hz, ma, ba = (f'barreau{j + 3}_h', CAGE_H * -.31, None)
            def os_(p, j=j): z = (TETE.inverted() @ p).z / CAGE_H; b = f'barreau{j + 3}'; return {t: 1.} if z > .27 or z < -.90 else ({b + '_h': 1.} if z > -.20 else {b + '_b': 1.} if z < -.42 else {b + '_h': (z + .42) / .22, b + '_b': 1 - (z + .42) / .22})
        else: os_ = t
        n_ = [dehors_(p) for p in q]; bande([crochet(p) for p in q], n_, w, e, os_, use=.003, mince=[1, 1, 1, .92, .55, .50, .85, 1] if abs(j) == 1 else None)      # those in front of the eyes are eaten thin at that height
        d = T3 @ V((q[0].x * .10, q[0].y * .10, -1)); pointe(crochet(q[0]) + n_[0] * e * .5, d, R(.17, .26) if gros else R(.10, .17), w * .80, t, haut=tuple(n_[0]), plat=.42, pied=.02, ventre=1.1)      # points under the lower hoop
        if not av and abs(j) in (4, 6): p = barre(j, -.2, 1.10); pointe(crochet(p), dehors_(p), .20, .085, t, haut=(0, 0, 1), pied=.10)
        # above the upper hoop the big bars bend over the skull and meet on the crown; each one carries a short spike, none the same
        if gros:
            r1 = rayonne(j); E_ = (-6, 14, 34, 54, 76); nd = lambda e: T3 @ (r1 * math.cos(rad(e)) + V((0, 0, math.sin(rad(e))))).normalized(); bande([crochet(dome(j, e, 1.01)) for e in E_], [nd(e) for e in E_], w * 1.05, e, t); q0 = (46, 0, 34, 0, 26, 0, 30, 0, 38)[abs(j)] + R(-5, 5); long_ = {0: .36, 2: .27, -2: .32, 4: .17, -4: .22, 6: .13, -6: .18, 8: .15}[j]
            pointe(crochet(dome(j, q0, 1.04)), T3 @ (r1 * .22 + V((0, 0, 1))), long_, .094 if abs(j) < 5 else .070, t, haut=tuple(T3 @ r1), pied=.10, ventre=1.15)
    # arch from ear to ear, a row of small teeth on it; plate where everything meets
    n_ = lambda a: T3 @ V((math.sin(rad(a)), .25, math.cos(rad(a)))); arc = lambda a, k=1.035: crochet(V((barre(4, .36).x * k * math.sin(rad(a)), .10, CAGE_H * .36 + DOME * k * math.cos(rad(a))))); A_ = [-88 + 176 * i / 10 for i in range(11)]; bande([arc(a) for a in A_], [n_(a) for a in A_], .095, .034, t, use=.004)
    for a in (-66, -46, -27, -9, 10, 28, 45, 67): pointe(arc(a, 1.07), n_(a), R(.07, .14), .060, t, haut=tuple(T3 @ V((0, 1, 0))), pied=.05, ventre=1.05)
    for i in range(0, N_BARRES, 2): q = [dome(i + z, 50, 1.045) for z in (-.1, .5, 1, 1.5, 2.1)]; bande([crochet(p) for p in q], [T3 @ V((p.x, p.y / 1.1, .42)).normalized() for p in q], .075, .030, t, use=.004)      # small hoop half way up
    c = V((0, 0, CAGE_H * .36 + DOME * 1.03)); bande([crochet(c + V((0, y, -.02 * abs(y) / .16))) for y in (-.17, -.08, .08, .17)], [T3 @ V((0, 0, 1))] * 4, .30, .045, t); [clou(crochet(c + V((x, y, .04))), T3 @ V((0, 0, 1)), .036, t) for x in (-.09, .09) for y in (-.10, .10)]
def yeux():
    """Two hard almonds, their outer end higher, a flat upper lid."""
    a0, b0, inc = AMANDE
    for s, c in ((1, 'L'), (-1, 'R')):
        p = V((s * OEIL.x, OEIL.y, OEIL.z)); n = V((s * REGARD.x, REGARD.y, REGARD.z)).normalized(); x = V((1, 0, 0)); x = (x - n * x.dot(n)).normalized(); h = n.cross(x); h = h if h.z > 0 else -h; g = rad(inc) * s; x, h = x * math.cos(g) + h * math.sin(g), h * math.cos(g) - x * math.sin(g); m = 18; T3 = TETE; r = .060; vs = [T3 @ (p + n * r * .75)]; uv = [(0, 0)]
        def bord(w, k): u = math.cos(w); v = math.sin(w); return x * u * a0 * k + h * (math.copysign(abs(v) ** 1.25, v) * (b0 * (.62 if v > 0 else 1.)) * k)
        for a_, z in ((.45, .64), (.85, .28), (1., -.30)):
            for i in range(m): w = tau * i / m; vs.append(T3 @ (p + bord(w, a_) + n * r * (z - 1.3 * (math.cos(w) * a_) ** 2))); uv.append((math.cos(w) * a_, math.sin(w) * a_))
        vs.append(T3 @ (p - n * r * 1.8)); uv.append((0, 0)); f = [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)] + [(1 + k * m + i, 1 + (k + 1) * m + i, 1 + (k + 1) * m + (i + 1) % m, 1 + k * m + (i + 1) % m) for k in (0, 1) for i in range(m)] + [(1 + 2 * m + i, 1 + 3 * m, 1 + 2 * m + (i + 1) % m) for i in range(m)]
        ajoute(vs, f, 'OEIL', [[uv[i] for i in g_] for g_ in f], [(0, 0, 0)] * len(vs), 'oeil_' + c)

# ------------------------------------------------------------ irons of the wrists and of the ankles
def anneau(m, r0, r1, h, os_, n=8, tourne=.5, mat='FER', bosse=.012):
    """Thick ring with flat sides around y of the matrix m: inside round, outside cut in n faces, a groove under each rim."""
    prof = [(r0, -.5), (r1 * .97, -.5), (r1, -.44), (r1, .44), (r1 * .97, .5), (r0, .5)]; k = 2 * n; vs, us = [], []; u0 = R(0, 9); mt = F.TUILE[mat]
    for i in range(k):
        a = tau * (i / k + tourne / n); c = 1 / math.cos(math.pi / n) if i % 2 else 1.
        for j, (r, z) in enumerate(prof): q = r * (c if j in (1, 2, 3, 4) else 1) + R(-bosse, bosse) * (j in (2, 3)); vs.append(m @ V((q * math.sin(a), z * h + R(-bosse, bosse) * (j in (1, 4)), q * math.cos(a)))); us.append(j)
    s = [0, r1 - r0, r1 - r0 + .06 * h, r1 - r0 + .94 * h, r1 - r0 + h, 2 * (r1 - r0) + h, 2 * (r1 - r0) + 2 * h]; fs, uvs = [], []
    for i in range(k):
        for j in range(6): a, b = i * 6, ((i + 1) % k) * 6; t = (j + 1) % 6; fs.append((a + j, b + j, b + t, a + t)); x0, x1 = (u0 + tau * r1 * z / k / mt for z in (i, i + 1)); uvs.append([(x0, s[j] / mt), (x1, s[j] / mt), (x1, s[j + 1] / mt), (x0, s[j + 1] / mt)])
    ajoute(vs, fs, mat, uvs, [(.75 if j in (0, 5) else .30, 0, 0) for i in range(k) for j in range(6)], os_)
def entrave(m, r0, r1, h, os_, seme, poignet):
    """Iron of a wrist or of an ankle: the ring, two plates bolted over its joint, rivets, side spikes, a torn strip that hangs from its lower edge."""
    alea.seed(seme); anneau(m, r0, r1, h, os_); rm = m.to_3x3(); p = lambda a, z, r=1.: m @ V((r1 * r * math.sin(rad(a)), z * h, r1 * r * math.cos(rad(a)))); n = lambda a: rm @ V((math.sin(rad(a)), 0, math.cos(rad(a)))); y = rm @ V((0, 1, 0))
    for a in (22.5, 157.5, 247.5): bande([p(a, -.57, .93), p(a, -.525, 1.0), p(a, .0, 1.0), p(a, .525, 1.0), p(a, .57, .92)], [n(a) - y * .8, n(a), n(a), n(a), n(a) + y * .8], .19, .055, os_, use=.006); [clou(p(a, z, 1.0) + n(a) * .055, n(a), .046, os_) for z in (-.28, .28)]
    for a in range(0, 360, 45): (clou(p(a + R(-6, 6), R(-.22, .22), 1.0), n(a), R(.032, .044), os_) if R(0, 1) < .8 else None)
    for i in range(3 if poignet else 4): a = i * 117 + R(-20, 20) + 60; pointe(p(a, R(-.2, .2), 1.0), n(a) + y * R(-.3, .3), R(.20, .34), .075, os_, pied=.06, ventre=1.05)
    for s in (-1, 1): q = [m @ V((r1 * 1.02 + .05, h * (.30 * s + j * .13), .05)) for j in (-1, 1)]; tube([q[0], q[1]], .085, os_, 'FER', seg=8, sub=2, bouts=('plat', 'plat'), bosses=.05)      # hinge and its pin
    tube([m @ V((r1 * 1.02 + .05, -h * .62, .05)), m @ V((r1 * 1.02 + .05, h * .62, .05))], .040, os_, 'FER', seg=6, sub=2, bouts=('rond', 'rond'), bosses=.06)
    for a, l in ((105, .34), (290, .22)): b = p(a, .46 if poignet else -.46, 1.02); d = (BAS + n(a) * .15).normalized(); bande([b, b + d * l * .5 + n(a) * .02, b + d * l], [n(a)] * 3, .10, .022, os_, use=.012)
def entraves():
    for i, c in enumerate('LR'):
        m = fer_poignet(c); o = 'fer_' + c; entrave(m, .40, .56, .66, o, 100 + i, True)
        coque([[m @ V((r * math.sin(tau * k / 14) * R(.95, 1.04), z + R(-.02, .02), r * math.cos(tau * k / 14) * R(.95, 1.04))) for k in range(14)] for z, r in ((-.46, .30), (-.40, .40), (-.10, .425), (.18, .425), (.27, .40), (.30, .20))], o, 'BOURRE', sale=.6)      # old leather stuffed in the iron: it holds the wrist, and hides the spare chain
        for k in range(9): a = tau * k / 9 + R(-.1, .1); r = .405; b = m @ V((r * math.sin(a), -.32, r * math.cos(a))); d = m.to_3x3() @ V((math.sin(a) * .12, -1, math.cos(a) * .12)); x = m.to_3x3() @ V((math.sin(a), 0, math.cos(a))); lame([b, b + d * .12, b + d * R(.20, .36)], x, R(.16, .24), o, 'BOURRE', e=.05, n=1, dents=.3, talon=.9)      # its torn edge stands out of the ring, towards the elbow
        for z, r in ((-.27, .0), (.25, .0)): pass
        m = fer_cheville(c); o = 'ferp_' + c; up_ = m @ Matrix.Rotation(rad(90), 4, 'X'); entrave(up_, .43, .59, .48, o, 110 + i, False)

# ------------------------------------------------------------ moving chains: names, rest points
CHAINES = {}
def points_chaines():
    """Rest places. Every chain is a list of joints one PAS apart; the spare links of the wrists all wait at the same place inside the iron."""
    CHAINES.clear()
    for c in 'LR':
        s = cote(c); m = fer_poignet(c); y = (m.to_3x3() @ V((0, 1, 0))); r = m @ RESERVE; b = m @ BOUCHE; CHAINES['longue_' + c] = ([f'long{i:02d}_{c}' for i in range(N_LONG)], [r + y * PAS * (0 if i < N_LONG else 1) for i in range(N_LONG + 1)], 'fer_' + c)
        B = bloc_repos(c); a = [B @ V((q.x, q.y, q.z)) for q in ANCRES]; top = b + y * .10
        for j in (0, 1):
            L = N_BRIDE * PAS; d = a[j] - top; x = d.length; P = []; cr_ = max(L * L - x * x, 0) ** .5 * .60                       # it sags sideways when it is too long
            hors = V((a[j].x - B.translation.x, a[j].y - B.translation.y, 0)).normalized(); Q = [top + d * t + hors * math.sin(math.pi * t) * cr_ for t in [k / 60 for k in range(61)]]; l = [0]; [l.append(l[-1] + (Q[k + 1] - Q[k]).length) for k in range(60)]; P = [next((Q[k] for k in range(61) if l[k] >= l[-1] * i / N_BRIDE - 1e-9), Q[-1]) for i in range(N_BRIDE + 1)]; CHAINES[f'bride{j}_{c}'] = ([f'bride{j}{i}_{c}' for i in range(N_BRIDE)], P, 'fer_' + c)
        CHAINES['anneau_' + c] = ([f'anneau_{c}'], [b - y * .02, b + y * .16], 'fer_' + c)
        m = fer_cheville(c); p = m @ V((s * .72, .16, -.16)); CHAINES['cheville_' + c] = ([f'cheville{i}_{c}' for i in range(7)], [V((p.x + s * .30 * min(i * .5, 1.2), p.y + .05 * i, max(p.z - PAS * i, .09))) if i < 4 else V((p.x + s * (.30 + .30 * (i - 3)), p.y + .15 + .20 * (i - 3), .09)) for i in range(8)], 'ferp_' + c)
    m = fer_poignet('L'); p = m @ V((-.30, .30, .22)); CHAINES['cassee'] = ([f'cassee{i}' for i in range(7)], [p + BAS * PAS * i for i in range(8)], 'fer_L')
    a, b = surf(5.6, -62, 1.12), surf(1.5, -96, 1.22); CHAINES['flanc'] = ([f'flanc{i}' for i in range(10)], [a.lerp(b, i / 10) + V((-.75 * math.sin(math.pi * i / 10), .10 * math.sin(math.pi * i / 10), 0)) for i in range(11)], 'thorax')
def chaines_mobiles():
    points_chaines()
    for nom, (noms, P, par) in CHAINES.items():
        if nom.startswith('longue'):
            m = fer_poignet(nom[-1]); y = m.to_3x3() @ V((0, 1, 0)); x = m.to_3x3() @ V((1, 0, 0)); z = y.cross(x)
            for i, n in enumerate(noms): maillon(P[0] + y * PAS / 2, y, x if i % 2 else z, n)
        elif nom.startswith('anneau'): a, b = P; maillon((a + b) / 2 + (b - a) * .15, b - a, fer_poignet(nom[-1]).to_3x3() @ V((0, 0, 1)), noms[0], .56, .46, .068, 14)
        else: chaine_os(noms, P, (.3, 1, .1), 1., 12 if nom[:4] in ('brid', 'chev') else 10)
def ferrures():
    """Iron that holds the stones: a belt, straps folded over the top, two lugs for the chains."""
    X, Y = BLOC.x / 2 + .035, BLOC.y / 2 + .035
    for c in 'LR':
        alea.seed(130 + (c == 'L')); B = bloc_repos(c); o = 'bloc_' + c; q = lambda x, y, z: B @ V((x, y, z)); d3 = B.to_3x3()
        # one wide belt, not level, bolted; it stands off the stones where they stick out
        zc = lambda x, y: -.50 + (.075 * x / X - .05 * y / Y) * (1 if c == 'L' else -1); X, Y = X + .01, Y + .01
        for (a, b, n) in (((-X, -Y), (X, -Y), (0, -1, 0)), ((X, -Y), (X, Y), (1, 0, 0)), ((X, Y), (-X, Y), (0, 1, 0)), ((-X, Y), (-X, -Y), (-1, 0, 0))):
            g = lambda t, e=0., z=0.: (lambda x, y: q(x, y, zc(x, y) + z) + d3 @ V(n) * e)(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); bande([g(t, R(-.01, .02), R(-.012, .012)) for t in (-.03, .17, .34, .5, .66, .83, 1.03)], [d3 @ V(n)] * 7, .33, .075, o, biseau=.018, use=.010)
            for t in (.07, .24, .42, .60, .78, .93): clou(g(t + R(-.02, .02), .08, R(-.05, .05)), d3 @ V(n), R(.050, .066), o)
        # a few short cramps bent over the top, all different, their ends torn
        for f, n, bas, w in (((-.70, 0, -.92, .26), (.34, 0, -.80, .22), (-.30, 1, -1.02, .24), (.74, 1, -.78, .24), (.30, 2, -.90, .25), (-.44, 3, -.84, .23)) if c == 'L' else ((-.26, 0, -1.0, .26), (.76, 0, -.80, .22), (-.08, 1, -.84, .24), (.62, 1, -.96, .24), (-.40, 2, -.82, .23), (.36, 3, -.98, .25))):
            nn = V(((0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0))[n]); lat = V((1, 0, 0)) if n < 2 else V((0, 1, 0)); D = Y if n < 2 else X; k_ = R(-.09, .09); g = lambda k, z: B @ (lat * (f + k_ * (z + .5)) + nn * k + V((0, 0, z)))
            bande([g(D - .46, .13), g(D - .10, .13), g(D + .05, .06), g(D + .125, -.24), g(D + .125, -.60), g(D + .06, bas)], [d3 @ v for v in (up, up, up + nn, nn, nn, nn)], w, .065, o, biseau=.016, use=.012); pointe(g(D + .085, bas + .04), d3 @ V((0, 0, -1)), R(.12, .22), w * .72, o, haut=tuple(d3 @ nn), pied=.02, ventre=1.0, plat=.34)
            for z in (-.16, -.50, bas + .13): clou(g(D + .18, z), d3 @ nn, R(.052, .068), o)
        for a in ANCRES: P = [q(a.x - .24, 0, .03), q(a.x - .17, 0, .17), q(a.x, 0, .25), q(a.x + .17, 0, .17), q(a.x + .24, 0, .03)]; tube(P, .072, o, 'FER', seg=6, sub=2, bouts=('plat', 'plat'), bosses=.05); [clou(q(a.x + x, y, .04), d3 @ up, .06, o) for x in (-.30, .30) for y in (-.10, .10)]
        for i in range(3): x = R(-.8, .8); p = q(x, -Y - .10, -1.0); racine(p, d3 @ V((0, -.2, -1)), R(.4, .8), .025, o, 'FER', n=4, tombe=.8)      # rust that hangs in strings

# ------------------------------------------------------------ chains lying on the body
def os_peau(p):
    t = min((k / 10 for k in range(91)), key=lambda k: (corps(k)[0] - p).length); w = os_corps(t); return max(w, key=w.get)
def chaines_corps():
    def tour(T, k, haut, **q): chaine_posee([surf(t, a, 1.) + dehors(t, a) * (haut + e) for t, a, e in T], [dehors(t, a) for t, a, e in T], os_peau, PAS * k, k, **q)
    alea.seed(140)
    # from the right flank, across the breast, over the left shoulder, down the back to the right hip
    tour([(5.5, -100, .05), (5.75, -124, .06), (6.05, -150, .06), (6.4, -172, .07), (6.75, 160, .10), (7.2, 128, .16), (7.35, 88, .20), (7.2, 48, .16), (6.6, 14, .14), (5.8, -14, .14), (4.8, -36, .10), (4.1, -58, .06), (4.7, -82, .05), (5.5, -100, .05)], 1.06, .055, m=12)
    # from the left flank, over the right shoulder
    tour([(5.4, 96, .05), (5.7, 128, .06), (6.15, 158, .06), (6.7, -166, .08), (7.15, -130, .16), (7.3, -92, .20), (7.05, -50, .18), (6.5, -16, .15), (5.7, 14, .14), (4.7, 34, .10), (4.2, 62, .06), (4.9, 84, .05), (5.4, 96, .05)], 1.06, .055, m=12)
    # a second pair crosses the first one on the back, lower and thicker
    tour([(6.9, -74, .22), (6.5, -40, .20), (5.9, -14, .24), (5.2, 12, .24), (4.5, 34, .16), (3.9, 54, .10), (3.3, 72, .08)], 1.20, .06, m=10); tour([(6.8, 78, .20), (6.35, 44, .20), (5.7, 18, .28), (5.0, -8, .30), (4.3, -30, .20), (3.7, -50, .10), (3.1, -70, .08)], 1.20, .06, m=10)
    tour([(7.45, -110, .14), (7.6, -70, .12), (7.7, -30, .12), (7.7, 10, .12), (7.6, 50, .12), (7.45, 95, .14)], .92, .05, m=8, seg=5)      # yoke at the foot of the neck
    # heap on the right shoulder: a great loop that stands above the back, two turns under it
    S = J['bras_R']; pose = lambda pts, os_, k, m: chaine_posee([S + V(p) for p in pts], [(V(p) + V((0, 0, .3))).normalized() for p in pts], lambda p: os_, PAS * k, k, m=m)
    pose(((.42, -.62, .10), (.14, -.54, .52), (-.22, -.24, .70), (-.36, .16, .66), (-.18, .50, .46), (.22, .62, .44), (.48, .36, .68), (.42, -.02, .84), (.28, -.36, .66)), 'omoplate_R', 1.18, 12)
    pose(((.62, -.10, .50), (.46, -.02, .86), (.12, .06, 1.08), (-.28, .10, 1.06), (-.56, .14, .84), (-.62, .16, .52), (-.52, .10, .10)), 'omoplate_R', 1.36, 12)
    pose(((-.62, -.34, .10), (-.40, -.52, .40), (-.02, -.60, .58), (.36, -.44, .70), (.66, -.10, .62), (.80, .30, .44)), 'omoplate_R', 1.05, 10)
    S = J['bras_L']; pose(((-.46, -.46, .22), (-.10, -.36, .46), (.16, .0, .44), (.04, .36, .36), (-.38, .52, .40)), 'omoplate_L', 1., 12)
    pose(((-.70, .30, .46), (-.42, .10, .72), (-.04, -.04, .82), (.30, -.10, .60), (.40, -.10, .22)), 'omoplate_L', 1.15, 10)
    # waist: two turns, thin chains that droop in front, a loop on the left hip
    for t0, k, d in ((1.95, .80, .05), (1.55, .86, .12)): tour([(t0 + .12 * math.sin(rad(a * 2 + 40 * k)), a, d + .03 * math.sin(rad(a * 3))) for a in range(0, 361, 30)], k, .03, m=8, seg=5)
    for a0, a1, t0, creux, k in ((118, 238, 1.65, 1.05, .46), (96, 196, 1.75, .62, .42), (150, 262, 1.5, .70, .44)):
        P = [(lambda s_, a: (lambda p: V((p.x * 1.10, p.y * 1.10, p.z)))(hanche(a, s_)))(creux * 3 * f * (1 - f) + .02, a0 + (a1 - a0) * f) for f in [i / 6 for i in range(7)]]; chaine_posee(P, [V((math.sin(rad(a0 + (a1 - a0) * i / 6)), math.cos(rad(a0 + (a1 - a0) * i / 6)), .2)) for i in range(7)], lambda p: 'bassin', PAS * k, k, m=8, seg=4)
    P = [surf(1.8, 70, 1.35), V((1.12, .20, 6.95)), V((1.38, .05, 6.40)), V((1.42, -.22, 5.95)), V((1.30, -.50, 6.2)), V((1.02, -.66, 6.8)), surf(1.8, 128, 1.35)]; chaine_posee(P, [V((1, -.1, 0))] * 7, lambda p: 'bassin', PAS * .95, .95, m=10)
    P = [surf(1.8, -60, 1.35), V((-1.14, .30, 6.85)), V((-1.40, .20, 6.1)), V((-1.46, .10, 5.2)), V((-1.44, -.06, 4.55)), V((-1.40, -.26, 5.3)), V((-1.22, -.50, 6.3)), surf(1.8, -128, 1.35)]; chaine_posee(P, [V((-1, -.1, 0))] * 8, lambda p: 'bassin', PAS * .95, .95, m=10)
    # ankles: a turn of chain above each iron
    for c in 'LR':
        L = LJ[c]; s = cote(c); P = [L.peau(5.75 - .10 * math.sin(rad(a)) - a * .0006, a, 1.28) for a in range(0, 541, 45)]; chaine_posee(P, [L.vers(5.7, a) for a in range(0, 541, 45)], lambda p: 'jambe_' + c, PAS * .74, .74, m=8, seg=5)
        A_ = J['patte_' + c]; P = [A_ + V((s * x, y, z)) for x, y, z in ((.40, -.02, .02), (.40, -.24, -.16), (.30, -.44, -.30), (.08, -.56, -.36), (-.16, -.50, -.28), (-.34, -.28, -.10), (-.40, .0, .02))]; chaine_posee(P, [(p - A_ + V((0, 0, .5))).normalized() for p in P], lambda p: 'patte_' + c, PAS * .56, .56, m=8, seg=5)

# ------------------------------------------------------------ cloth
def os_toile(noms, par, t, dans=.12):
    """Weights along a chain of rag bones; the top is stuck to the body."""
    pere = par if isinstance(par, dict) else {par: 1.}; n = len(noms)
    if not n or t <= dans: return pere
    x = (t - dans) / (1 - dans) * n; k = min(int(x), n - 1); f = x - k; a = {noms[k]: 1.} if k else {noms[0]: min(f * 2.5, 1.)}
    if k == 0 and f < .4: [a.__setitem__(p, a.get(p, 0) + w * (1 - f * 2.5)) for p, w in pere.items()]
    elif k and f < .5: a = {noms[k]: .5 + f, noms[k - 1]: .5 - f}
    return a
def percer(k0, m, trous):
    """Tears: the middle of a cell opens into an uneven hole, on both faces, with its rim."""
    B = F.B; f0 = len(B.f)
    for i, j in trous:
        q = k0 + 2 * (i * (m - 1) + j); a, b = B.f[q], B.f[q + 1][::-1]
        if len(a) != 4: continue
        c = [sum((V(B.v[k]) for k in f), V()) / 4 for f in (a, b)]; g = [R(.25, .62) for _ in range(4)]; n = len(B.v); new = []
        for f, m_ in ((a, c[0]), (b, c[1])): new += [V(B.v[k]).lerp(m_, g[z]) for z, k in enumerate(f)]
        for z, p in enumerate(new): k = (a + b)[z]; B.v.append(tuple(p)); B.c.append(B.c[k]); B.w.append(B.w[k]); B.piece.append(B.piece[a[0]])
        u = B.uv[q]; ui = [tuple(u[z][w] * (1 - g[z]) + sum(x[w] for x in u) / 4 * g[z] for w in (0, 1)) for z in range(4)]; ou = {k: z for z, k in enumerate(a)}; fs = []
        for z in range(4): y = (z + 1) % 4; fs += [((a[z], a[y], n + y, n + z), [u[z], u[y], ui[y], ui[z]]), ((b[y], b[z], n + 4 + z, n + 4 + y), [u[y], u[z], ui[z], ui[y]]), ((n + z, n + y, n + 4 + y, n + 4 + z), [ui[z], ui[y], ui[y], ui[z]])]
        m0 = B.m[q]; B.f[q], B.uv[q] = fs[0]; B.f[q + 1], B.uv[q + 1] = fs[1]
        for x, y in fs[2:]: B.f.append(x); B.uv.append(y); B.m.append(m0); B.dessous.append(False)
def toile(nom, par, chute, n, nv, poids, l, pointe=None, plis=2., creux=.06, e=.020, dents=.32, hors=None, trous=(), sale=(.25, .6), fils=2, mat='LINGE', fuseau=0.):
    """Torn cloth. chute(u, t): its shape, t metres down over l; hors(u): outwards; n x nv points; pointe(u): length of the strands, 0 to 1; fuseau: how much it narrows towards its end, with ragged sides; dents: how far up it is torn between two long points; poids(p, u, t)."""
    pointe = pointe or (lambda u: 1.); ph = R(0, tau); q_ = alea.randrange(2); env = [pointe(j / (n - 1)) for j in range(n)]; court = [max(x * (1 - dents * R(.6, 1.9)), .10) for x in env]; lon = [x * R(.88, 1.05) if (j + q_) % 2 or R(0, 1) < .12 else c + .02 for j, (x, c) in enumerate(zip(env, court))]; P, T_ = [], []
    for i in range(nv):
        P.append([]); T_.append([])
        for j in range(n):
            u = j / (n - 1); t = lon[j] if i == nv - 1 else court[j] * (i + (R(-.2, .2) if i else 0)) / (nv - 2); k = (.62 * math.sin(ph + (u + .10 * t) * plis * tau) + .38 * math.sin(2.3 * ph + (u - .22 * t) * plis * 2.17 * tau)) * (.35 + .9 * min(t * 1.8, 1)); u += R(-.22, .22) * (i > 0) / (n - 1); u = .5 + (u - .5) * (1 - fuseau * t ** 1.2) * (1 + (R(-.30, .22) if fuseau and i > 1 and j in (0, n - 1) else 0)); P[-1].append(chute(u, t * l) + hors(u) * (creux * k + .02 * math.sin(9 * t + ph))); T_[-1].append(t)
    k0 = len(F.B.f); mil = hors(.5); w = lambda i, j: poids(P[i][j], j / (n - 1), T_[i][j]); nappe(P, e, lambda u, v: w(round(v * (nv - 1)), round(u * (n - 1))), mat, mil, sale=sale); percer(k0, n, trous)
    for j in range(0, n, max(1, fils)): racine(P[-1][j] - (P[-1][j] - P[-2][j]).normalized() * .05, BAS + V((R(-.25, .25), R(-.25, .25), 0)), l * R(.04, .13), R(.018, .030), w(nv - 1, j), mat, n=2, seg=3)
def hanche(a, s):
    """Fall of the skirt: a around the hips, 0 behind, 90 left, 180 in front; s metres down from the belt."""
    c = math.cos(rad(a)); x = math.sin(rad(a)); g = min(s / .9, 1); g = g * g * (3 - 2 * g); av = max(-c, 0); rx = .66 + .60 * g + .06 * s; ry = (.58 + .40 * g + .08 * s if c < 0 else .54 + .24 * g + .03 * s); ry *= 1 + .34 * g * x * x; return V((x * rx, .02 + c * ry, 7.36 - .10 * av - s))
PAGNE = {'avR': (-1, 200, 2.0), 'avM': (0, 180, 2.0), 'avL': (1, 160, 2.0), 'arR': (-1, 335, 1.), 'arL': (1, 25, 1.)}      # chains of the skirt: where they hang
L_PAGNE = 4.7
def pagne():
    alea.seed(150); L = L_PAGNE; N_ = 3
    for n, (s, a, _) in PAGNE.items(): a = {'avR': 214, 'avM': 180, 'avL': 146, 'arR': 326, 'arL': 34}[n]; PAGNE[n] = (s, a, 0); l = L * (.98 if n == 'avM' else .82); TOILES.append(([f'pagne{n}{k}' for k in range(N_)], [hanche(a, .35 + (l - .35) * k / N_) for k in range(N_ + 1)], 'bassin'))
    ang = {n: v[1] for n, v in PAGNE.items()}
    def poids(p, a, t):
        """The two nearest chains by angle, the right bone by height; the top is stuck to the hips."""
        # a is the middle of the strip, for all its points: each strip follows the chains in its own way and swings apart from its neighbours. Point by point, a strip between two chains was drawn out into one stiff panel
        d = sorted(((abs((a - b + 180) % 360 - 180), n) for n, b in ang.items()))[:2]; s = d[0][0] + d[1][0]; k = d[1][0] / s if s else 1; k = k * k * (3 - 2 * k) if d[1][0] < 70 else 1; o = {}; h = (t * L - .30) / (L * .85 - .30) * N_
        b_ = abs((a + 180) % 360 - 180); c = 'L' if 0 < a % 360 < 180 else 'R'; g = lisse(b_, 40, 58) * (1 - lisse(b_, 152, 172))      # on the front and the side of a thigh it lies on the thigh; between the legs and behind, it hangs
        if g > .02: f = lisse(t * L, .10, 1.0) * .92; o = {'bassin': g * (1 - f), 'cuisse_' + c: g * f}
        k, k2 = k * (1 - g), (1 - k) * (1 - g)
        for (x, n), w in zip(d, (k, k2)):
            if w < .02: continue
            if h <= 0: o['bassin'] = o.get('bassin', 0) + w; continue
            i = min(int(h), N_ - 1); f = h - i; b = f'pagne{n}{i}'; g = min(f * 2, 1) if i == 0 else .5 + min(f, .5); o[b] = o.get(b, 0) + w * g; b = f'pagne{n}{i - 1}' if i else 'bassin'; o[b] = o.get(b, 0) + w * (1 - g)
        o = dict(sorted(o.items(), key=lambda z: -z[1])[:4]); return o
    def pan(a0, a1, l, n, nv, pointe, k=1., **q): toile('', None, lambda u, s: (lambda p: V((p.x * k, p.y * k, p.z)))(hanche(a0 + (a1 - a0) * u, s)), n, nv, lambda p, u, t: poids(p, (a0 + a1) / 2 + .15 * (a1 - a0) * (u - .5), t * l / L), l, pointe, hors=lambda u: V((math.sin(rad(a0 + (a1 - a0) * u)), math.cos(rad(a0 + (a1 - a0) * u)), 0)), **q)
    h = lambda c, p=.6: lambda u: max(1 - p * abs(2 * (u - c)) ** 1.3, .16)
    # under: long dark points all around, to the knees and a few below. angle, width, length (share of L), way out
    for a, w, l in ((128, 20, .60), (141, 18, .78), (153, 17, .70), (164, 18, .96), (176, 17, .84), (187, 18, 1.04), (199, 17, .80), (211, 18, .92), (223, 19, .68), (236, 20, .56), (296, 22, .60), (314, 20, .80), (331, 20, .66), (347, 20, .88), (3, 20, .72), (20, 20, .92), (37, 20, .70), (54, 22, .62)): pan(a - w * .62, a + w * .62, L * l * R(.95, 1.05), 6, 8, h(.5 + R(-.22, .22), .85), R(.95, .99), plis=.9, creux=.05, dents=.16, fils=3, fuseau=.30, trous=((R(3, 6).__int__(), R(1, 3).__int__()),))
    # over: shorter, wider pieces that overlap, torn between two points; on the thighs they follow the thigh
    for a, w, l in ((108, 26, .34), (124, 30, .44), (146, 28, .55), (170, 30, .66), (196, 32, .70), (218, 32, .64), (240, 30, .56), (262, 28, .44), (284, 26, .44), (306, 28, .48), (330, 30, .52), (356, 30, .56), (22, 30, .50), (46, 28, .44), (68, 26, .34), (88, 26, .27)): pan(a - w / 2, a + w / 2, L * l * R(.93, 1.07), 7, 7, h(.5 + R(-.25, .25), .80), R(1.02, 1.07), plis=1.5, creux=.06, dents=.26, fils=3, fuseau=.10, trous=((3, R(1, 5).__int__()), (4, R(1, 5).__int__())))
    # gathered yoke on the belly and on the back, its folds drawn to the left hip
    for a, l, c in ((150, .31, .4), (170, .37, .6), (191, .42, .5), (213, .36, .45), (-32, .27, .5), (-12, .33, .4), (8, .35, .6), (28, .29, .5)): pan(a - 13, a + 13, L * l, 5, 7 if a > 90 else 6, h(c, .7), 1.09, plis=1.3, creux=.07, dents=.34, fils=2, fuseau=.12, trous=((4, R(1, 3).__int__()),))
    # belt: a thick roll of rags
    for i in range(4): P = [surf(1.75 - .22 * i + .10 * math.sin(rad(a * 2 + i * 60)), a, 1.12 + .07 * math.sin(rad(a * 3 + 70 * i))) for a in range(0, 360, 30)]; P = P + P[:1]; tube(P, [R(.075, .13) for _ in P], 'bassin', 'LINGE', seg=6, sub=2, aplati=.7, bosses=.22)
    # long strip behind the right leg: rotten strap, then what is left of an iron, pierced, notched, broken into a point
    p = V((-.30, .74, 6.6)); q = [p + V((.02 * k, .12 * k, -1.32 * k)) for k in range(5)]; TOILES.append(([f'traine{k}' for k in range(4)], q, 'bassin')); noms = TOILES[-1][0]; lar = lambda s: V((.80, -.60, 0)) * s
    toile('', None, lambda u, s: cr(q, s / 5.3 * 4) + lar((u - .5) * (.62 - .05 * s)), 5, 9, lambda p, u, t: os_toile(noms, 'bassin', t * .56, .04), 3.0, lambda u: 1 - .30 * abs(2 * u - 1), hors=lambda u: V((.6, .8, 0)), plis=.8, creux=.04, dents=.35, trous=((3, 1), (5, 2), (4, 0), (6, 2)), fils=1)
    n = V((.6, .8, 0)); f = lambda x, s: cr(q, s / 5.28 * 4) + lar(x) - n * .02
    for s0, s1, w0, w1, b_ in ((2.55, 3.92, .47, .40, 'traine2'), (3.86, 5.05, .40, .30, 'traine3')):      # two plates, a long slot in each
        for x in (-1, 1): bande([f(x * (w0 + (w1 - w0) * k - .19) / 2, s0 + (s1 - s0) * k) for k in (0, .3, .5, .72, 1)], [n] * 5, .20, .045, b_, use=.014, mince=[1, .86, 1.1, .78, 1])
        for k in (.06, .40, .72, .95): w = w0 + (w1 - w0) * k; bande([f(-w / 2, s0 + (s1 - s0) * k), f(0, s0 + (s1 - s0) * k + .02), f(w / 2, s0 + (s1 - s0) * k)], [n] * 3, R(.17, .27), .050, b_, use=.010)
        for k in (.16, .55, .84): x = R(-1, 1); x = math.copysign(1, x); w = w0 + (w1 - w0) * k; pointe(f(x * w * .48, s0 + (s1 - s0) * k), lar(x) + V((0, 0, .5)), R(.08, .14), .09, b_, haut=tuple(n), pied=.02, ventre=1., plat=.45)      # notches that catch
    pointe(f(-.02, 4.98), (f(.05, 5.28) - f(-.02, 4.98)), .95, .27, 'traine3', haut=tuple(n), pied=.05, ventre=1.02, plat=.24)
LAMBEAUX = {}
def lambeaux():
    """Rags and thin chains that hang from the body: four chains of three bones; and a torn collar that hides where the head meets the neck."""
    alea.seed(160); LA, LB_ = M.LB['L'], M.LB['R']
    for nom, p, par, l, k in (('bras', LB_.peau(2.1, 200, 1.05), 'bras_R', 1.9, .50), ('aisselle', surf(5.9, 104, 1.02), 'thorax', 2.1, .52), ('sein', surf(6.7, 150, 1.0), 'thorax', 1.6, .46), ('cou', LA.peau(1.9, 205, 1.05), 'bras_L', 1.7, .48)):
        P = [p + BAS * l * i / 3 for i in range(4)]; noms = [f'lambeau_{nom}{i}' for i in range(3)]; TOILES.append((noms, P, par)); X = le_long_de(P, PAS * k)
        for i in range(len(X) - 1): c = (X[i] + X[i + 1]) / 2; t = (p.z - c.z) / l; h = V((1, .3, 0)) if i % 2 else V((-.3, 1, 0)); maillon(c, BAS, h, noms[min(int(t * 3), 2)], LONG * k, .36 * k, FIL * k, 8, 4)
        for i in range(5): a = R(0, 360); q0 = p + V((R(-.20, .20), R(-.20, .20), .08)); d = V((math.cos(a), math.sin(a), 0)); ll = l * R(.45, .95); toile('', None, lambda u, s, q0=q0, d=d, ll=ll: q0 + d * (u - .5) * .42 * (1 - .5 * s / ll) + BAS * s, 4, 6, lambda p_, u, t, ll=ll: os_toile(noms, par, t * ll / l, .05), ll, lambda u: 1 - .5 * abs(2 * u - 1), hors=lambda u, d=d: V((-d.y, d.x, 0)), plis=.7, creux=.03, e=.016, dents=.3, fils=2)
    # shoulders: torn strips that lie over them, stuck to the skin
    for c in 'LR':
        s = cote(c); L = M.LB[c]; S = J['bras_' + c]
        for i in range(12):
            a = -110 + 220 * i / 11 + R(-7, 7); u = R(1.45, 2.1) + .5 * (i % 3 == 0); top = S + V((-s * R(.05, .30), R(-.25, .25), .40)); P = [top, L.peau(1.05, a, 1.16), L.peau((1.05 + u) / 2, a + R(-6, 6), 1.16), L.peau(u, a + R(-10, 10), 1.10)]
            lame(P, [V((0, 0, 1)), (L.vers(1.05, a) + V((0, 0, .5))).normalized(), L.vers(1.4, a), L.vers(u, a)], R(.18, .32), lambda t, c=c: {'omoplate_' + c: max(1 - t * 1.5, 0) + 1e-3, 'bras_' + c: min(t * 1.5, 1)}, 'LINGE', e=.045, n=3, plis=2, dents=.42, talon=.8, large=.35)
    # collar: strips from the back of the cage onto the shoulders, dark
    T3 = TETE.to_3x3(); w = lambda p: os_corps(min((k / 5 for k in range(30, 46)), key=lambda k: (corps(k)[0] - p).length))
    for i in range(26):
        a = -150 + i * 12; t = 8.75 - .3 * (i % 3); l = R(.8, 1.5); s = -1 if a < 0 else 1; b = abs(a); P = [surf(t, a, 1.12), surf(t - .55, a * 1.0 + 5 * s, 1.16), surf(t - 1.05, a + 9 * s, 1.10) + BAS * .04, surf(t - 1.45 - .3 * (i % 2), a + 14 * s, 1.12) + BAS * (.16 if b > 90 else .04)]; lame(P, [dehors(max(t - .5 * k, 6.4), a) for k in range(4)], R(.16, .28), {**w(P[0])}, 'LINGE', e=.045, n=3, plis=2, dents=.35, talon=.8, large=.3)
    for i in range(22):
        a = rad(-110 + 220 * i / 21); p = V((.40 * math.sin(a), .10 + .40 * math.cos(a), .30 - .10 * (i % 3))); L = R(.55, 1.05); q = [p, p + V((p.x * .22, p.y * .20, -L * .4)), p + V((p.x * .30, p.y * .34, -L))]; lame([TETE @ x for x in q], T3 @ V((p.x, p.y, 0)), R(.12, .20), lambda t: {'tete': 1 - .5 * t, 'cou2': .5 * t}, 'LINGE', e=.035, n=2, plis=2, dents=.35, talon=.8)      # rags or dry hair that fall behind the cage
    for i in range(8):                                                            # torn skin and cloth under the breast
        a = (112 + 9 * i) * (1 if i % 2 else -1); t = R(6.0, 6.7); p = surf(t, a, .99); n = dehors(t, a); l = R(.35, .85); lame([p, p + BAS * l * .4 + n * .05, p + BAS * l], n, R(.10, .18), os_peau(p), 'LINGE', e=.03, n=1, dents=.4, talon=.8)
def coeur():
    """Cloudy light that fills the open chest: one great uneven lump, folds in front of it, dark veins that hold it to the ribs."""
    alea.seed(170); c = J['coeur']; w = 'coeur'
    coque([[c + V((math.sin(tau * k / 12) * r * 1.14 * R(.84, 1.12), y, math.cos(tau * k / 12) * r * 1.0 * R(.84, 1.12) - y * .34)) for k in range(12)] for y, r in ((-1.02, .10), (-.84, .36), (-.55, .56), (-.18, .64), (.20, .56), (.46, .34), (.60, .08))], w, 'COEUR', lueur=lambda p: R(.25, .75))
    for i in range(16): s = 1 if i % 2 else -1; y = -.80 + 1.2 * ((i * .618) % 1); z = R(-.5, .35); p = c + V((s * .62, y, z - y * .34)); q = c + V((s * R(.92, 1.0), y + R(-.2, .2), z * 1.5 - y * .34 + R(-.1, .1))); tube([c + V((s * .30, y * .8, z * .5 - y * .3)), p, q], [.05, .035, .022], os_peau(q), 'BOURRE', seg=5, sub=2, bosses=.25)
def construire():
    """All the pieces, in the Boite. Returns the list of rag chains with TOILES filled."""
    vider(); TOILES.clear()
    for i, f in enumerate((cage, yeux, entraves, chaines_mobiles, ferrures, chaines_corps, pagne, lambeaux, coeur)): alea.seed(200 + i); n = sum(len(x) - 2 for x in F.B.f); f(); print('  %-16s %6d triangles' % (f.__name__, sum(len(x) - 2 for x in F.B.f) - n))
    F.B.v = [(x, y, max(z, .004)) for x, y, z in F.B.v]
