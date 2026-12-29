"""Skeleton of the Gardien, the pose built from a few parameters, and the chains that hold the blocks (fixed at both ends: commun/squelette.py only knows chains that hang).
All the free things (blocks, links) are children of `racine`, which never moves: they live in the space of the creature."""
import modele as M, fer, squelette as SQ; from modele import *; from squelette import *
OS = {}; TOUS_BOUTS = ('tete', 'oeil', 'barreau')
_c = lambda l: {f'{g}_{c}': tuple(n + '_' + c for n in x) for c in 'LR' for g, x in l}
GROUPES = {'tete': TOUS_BOUTS, 'tronc': ('dos', 'thorax', 'bassin', 'coeur', 'cou'), **_c((('bras', ('omoplate', 'bras', 'avant', 'avant2', 'fer')), ('main', ('main',)), ('cuisse', ('cuisse', 'jambe', 'ferp')), ('patte', ('patte', 'orteil1', 'orteil2', 'orteil3')), ('bloc', ('bloc',))))}
for c in 'LR': GROUPES['main_' + c] += tuple(f'd{i}{j}_{c}' for i in range(5) for j in range(3)); GROUPES['chaine_' + c] = tuple(f'bride{j}{i}_{c}' for j in (0, 1) for i in range(N_BRIDE)) + (f'anneau_{c}',) + tuple(f'long{i:02d}_{c}' for i in range(N_LONG))
VOISINS = [('tete', 'tronc')] + [x for c in 'LR' for x in ((f'bras_{c}', 'tronc'), (f'cuisse_{c}', 'tronc'), (f'bras_{c}', f'main_{c}'), (f'cuisse_{c}', f'patte_{c}'), (f'chaine_{c}', f'bras_{c}'), (f'chaine_{c}', f'bloc_{c}'))]
AXES = {}
def squelette():
    OS.clear(); O = V(); OS['racine'] = (None, O, V((0, 0, .5))); X = ('bassin', 'dos1', 'dos2', 'dos3', 'thorax', 'cou1', 'cou2', 'tete')
    for i, n in enumerate(X): OS[n] = (X[i - 1] if i else 'racine', J[n], J[X[i + 1]] if i < 7 else TETE @ V((0, 0, .5)))
    OS['coeur'] = ('thorax', J['coeur'], J['coeur'] + V((0, 0, .3)))
    for s, c in ((1, 'L'), (-1, 'R')): p = TETE @ V((s * OEIL.x, OEIL.y, OEIL.z)); OS['oeil_' + c] = ('tete', p, p + TETE.to_3x3() @ V((s * REGARD.x, REGARD.y, REGARD.z)) * .2)
    for k in range(7): a, b, d = (TETE @ barre(k - 3, h) for h in (.27, -.31, -.91)); OS[f'barreau{k}_h'] = ('tete', a, b); OS[f'barreau{k}_b'] = (f'barreau{k}_h', b, d)
    for c in 'LR':
        m2 = J['avant_' + c].lerp(J['main_' + c], .45)
        for n, p, a, b in (('omoplate', 'thorax', J['omoplate_' + c], J['bras_' + c]), ('bras', 'omoplate_' + c, J['bras_' + c], J['avant_' + c]), ('avant', 'bras_' + c, J['avant_' + c], m2), ('avant2', 'avant_' + c, m2, J['main_' + c]), ('main', 'avant2_' + c, J['main_' + c], J['paume_' + c]), ('fer', 'avant2_' + c, LB[c].p(FER_U), LB[c].p(FER_U) + (J['main_' + c] - J['avant_' + c]).normalized() * .4)): OS[f'{n}_{c}'] = (p, a, b)
        for i in range(5):
            P, axe, _ = doigt(c, i)
            for j in range(3): OS[f'd{i}{j}_{c}'] = (f'd{i}{j - 1}_{c}' if j else 'main_' + c, P[j], P[j + 1]); AXES[f'd{i}{j}_{c}'] = axe
        for n, p, a, b in (('cuisse', 'bassin', J['cuisse_' + c], J['jambe_' + c]), ('jambe', 'cuisse_' + c, J['jambe_' + c], J['patte_' + c]), ('patte', 'jambe_' + c, J['patte_' + c], J['orteil_' + c])): OS[f'{n}_{c}'] = (p, a, b)
        A_ = J['patte_' + c]
        for k, a in ((1, -13), (2, 10), (3, 33)): d = V((cote(c) * math.sin(rad(a)), -math.cos(rad(a)), 0)); q = V((A_.x, A_.y, 0)) + d * 1.02; OS[f'orteil{k}_{c}'] = ('patte_' + c, q + V((0, 0, .24)), q + d * .9 + V((0, 0, .10)))
        m = fer_cheville(c); OS['ferp_' + c] = ('jambe_' + c, m.translation.copy(), m.translation + V((0, 0, .4))); b = bloc_repos(c); OS['bloc_' + c] = ('racine', b.translation.copy(), b @ V((0, 0, -1.)))
    if not fer.CHAINES: fer.points_chaines()
    for nom, (noms, P, par) in fer.CHAINES.items():
        libre = nom in ('cassee',) or nom.startswith('cheville')
        for k, n in enumerate(noms): OS[n] = ((noms[k - 1] if k else par) if libre else 'racine', *((P[0], P[-1]) if nom.startswith('longue') else (P[k], P[k + 1])))      # the spare links all wait at one place: each has the direction of the last one, or a link that comes out would stand across its chain
    for noms, P, par in fer.TOILES:
        for k, n in enumerate(noms): OS[n] = (noms[k - 1] if k else par, P[k], P[k + 1])
    assert len(OS) <= 220, len(OS)
def chaines():
    """What hangs: the rags; every iron chain is worked out below. (bones, rest points, parent, stiffness, damping, weight). The rags are held back: at the blow they flew over the shoulder and stood there for a second"""
    bout = lambda noms, P: [*P[:-1], P[-1] + (P[-1] - P[-2]).normalized() * .92] if noms[0].startswith('traine') else P      # its plates end in a point .92 m further than its last bone: the point is what must stay above the ground
    return [(noms, bout(noms, P), par, 0., 5. if noms[0].startswith('lambeau') else 2.2 if noms[0].startswith(('pagne', 'traine')) else 1.6, 9.8) for noms, P, par in fer.TOILES]
def durs(p):
    """What the cloth does not go through: thighs, shins, hips."""
    b, r = p['bassin']; o = [(b + r @ V((.25, 0, .10)), b + r @ V((-.25, 0, .10)), .56)]
    for c in 'LR':
        a, k, d = p['cuisse_' + c][0], p['jambe_' + c][0], p['patte_' + c][0]; g = (k - a).normalized(); lat = r @ V((1, 0, 0)); av = lat.cross(g).normalized(); av = av if av.dot(r @ V((0, -1, 0))) > 0 else -av; o += [(a, k, .60), (k - g * .15, k + g * .15, .56), (k, d, .46)] + [(a + av * .26 + lat * x, k + av * .20 + lat * x, .44) for x in (-.28, .28)]
    return [(a, k, min(r, max(min(a.z, k.z) - .14, .05))) for a, k, r in o]      # a knee on the ground does not push the cloth under it

NEUTRE = dict(bassin=(0, 0, 0), bassinR=(0, 0, 0), dosR=(0, 0, 0), couR=(0, 0, 0), teteR=(0, 0, 0), ouvre=0.)
for c in 'LR': NEUTRE.update({'main_' + c: tuple(J['main_' + c]), 'mainR_' + c: (0, 0, 0), 'suit_' + c: 0., 'coude_' + c: (0, 0, 0), 'poing_' + c: 0., 'epaule_' + c: (0, 0, 0), 'pied_' + c: (0, 0, 0), 'piedR_' + c: (0, 0, 0), 'orteil_' + c: 0., 'genou_' + c: 0., 'bloc_' + c: tuple(bloc_repos(c).translation), 'blocR_' + c: (0, 0, cote(c) * 12.), 'sort_' + c: 0.})
def poser(P):
    """bassin, pied_: away from rest; ...R: (pitch > 0 forwards, roll, yaw) in degrees; dosR is shared by the four bones of the back, couR by the two of the neck.
    main_: place of the wrist in the space of the creature; suit_: share of the motion of the chest that it follows; coude_: added to the direction of the elbow; mainR_: (bent towards the palm, sideways, twist) of the hand against the forearm; poing_: 0 at rest, 1 closed, -.6 spread.
    bloc_: middle of the top of the block, in the space of the creature; blocR_ its rotation; sort_: links of the spare chain that are out (used by lier). ouvre: bars of the mask, 0 shut, 1 torn open."""
    P = {**NEUTRE, **P}; o = {'racine': (V(), I3)}; D = lambda n, r=I3: (o[OS[n][0]][0] + o[OS[n][0]][1] @ (OS[n][1] - OS[OS[n][0]][1]), o[OS[n][0]][1] @ r)
    o['bassin'] = (J['bassin'] + V(P['bassin']), rot(*P['bassinR'])); d = P['dosR']
    for n, k in (('dos1', .22), ('dos2', .26), ('dos3', .28), ('thorax', .24)): o[n] = D(n, rot(*(x * k for x in d)))
    o['cou1'] = D('cou1', rot(*(x * .5 for x in P['couR']))); o['cou2'] = D('cou2', rot(*(x * .5 for x in P['couR']))); o['tete'] = D('tete', rot(*P['teteR']))
    for n in ('coeur', 'oeil_L', 'oeil_R'): o[n] = D(n)
    T3 = TETE.to_3x3(); w = P['ouvre']
    for k in range(7):
        s = 1 if k >= 3 else -1; f = (1.25, .95, .60)[abs(k - 3) - 1 if k != 3 else 0] * w; r = T3 @ (Ry(24 * s * f) @ Rx(-13 * w)) @ T3.transposed(); r2 = T3 @ (Rx(24 * w) @ Ry(-46 * s * f)) @ T3.transposed(); o[f'barreau{k}_h'] = D(f'barreau{k}_h', r); o[f'barreau{k}_b'] = D(f'barreau{k}_b', r2)
    reste = {}; th = o['thorax']; angle = {}
    for c in 'LR':
        s = cote(c); h, a, _ = P['epaule_' + c]; o['omoplate_' + c] = D('omoplate_' + c, Rz(-a * s) @ Ry(-h * s)); S = D('bras_' + c)[0]; s0, e0, w0 = J['bras_' + c], J['avant_' + c], J['main_' + c]; W = V(P['main_' + c]); k = P['suit_' + c]; W = (th[0] + th[1] @ (W - J['thorax'])) * k + W * (1 - k)
        q0 = V((s * .55, .75, -.15)); q = th[1] @ (q0 + V((s * P['coude_' + c][0], P['coude_' + c][1], P['coude_' + c][2]))); E, W1, a_, b_ = membre(S, W, s0, e0, w0, q, q0); o['bras_' + c] = (S, a_); o['avant_' + c] = (E, b_); reste['main_' + c] = (W - W1).length; angle['coude_' + c] = math.degrees((S - E).angle(W1 - E))
        f, l, t = P['mainR_' + c]; f0 = (w0 - e0).normalized(); m = main_repere(c).to_3x3(); g = m.determinant(); X, Y, Z = (m @ V(x) for x in ((1, 0, 0), (0, 1, 0), (0, 0, 1))); tw = Matrix.Rotation(rad(t * s), 3, f0); fl = tw @ Matrix.Rotation(rad(-f * g), 3, X) @ Matrix.Rotation(rad(l * g), 3, Z)
        moit = Matrix.Rotation(rad(t * s * .6), 3, f0); n = 'avant2_' + c; o[n] = D(n, moit); o['main_' + c] = (W1, b_ @ fl); o['fer_' + c] = D('fer_' + c)
        z = P['poing_' + c]
        for i in range(5):
            for j in range(3):
                n = f'd{i}{j}_{c}'; b = ((62, 74, 48) if i < 4 else (22, 38, 44))[j] * z * (1 if z > 0 else .55 if j == 0 else .5); r = Matrix.Rotation(rad(b), 3, AXES[n]); r = r @ Matrix.Rotation(rad(-min(z, 0) * (i - 1.5) * -9 * g), 3, Z) if j == 0 and i < 4 else r; o[n] = D(n, r)
        pi_, ro, la = P['piedR_' + c]; Q = Rz(la * s) @ Rx(pi_) @ Ry(ro * s); h0 = J['patte_' + c]; B_ = V((h0.x, h0.y - 1.0, 0)); base_ = B_ + V(P['pied_' + c]); W = base_ + Q @ (h0 - B_); S = D('cuisse_' + c)[0]; s0, e0 = J['cuisse_' + c], J['jambe_' + c]; q0 = V((s * .16, -1, 0)); q = o['bassin'][1] @ q0; q = Rz(la * s * .5) @ (q0 + V((s * P['genou_' + c], 0, 0))) * .5 + q * .5
        E, W1, a_, b_ = membre(S, W, s0, e0, h0, q, q0); o['cuisse_' + c] = (S, a_); o['jambe_' + c] = (E, b_); o['patte_' + c] = (W1, Q); reste['pied_' + c] = (W - W1).length; angle['genou_' + c] = math.degrees((S - E).angle(W1 - E)); o['ferp_' + c] = D('ferp_' + c)
        t = P['orteil_' + c]; t = (t,) * 3 if not isinstance(t, tuple) else t
        for k in (1, 2, 3): o[f'orteil{k}_{c}'] = D(f'orteil{k}_{c}', Rx(-t[k - 1]))
        o['bloc_' + c] = (V(P['bloc_' + c]), (P['blocM_' + c] if 'blocM_' + c in P else rot(*P['blocR_' + c])) @ bloc_repos(c).to_3x3().transposed())
    if P.get('tour'):                                                             # the whole creature turned around a point of the ground: (degrees, x, y)
        z, x, y = P['tour']; T = Rz(z); a = V((x, y, 0)); o = {n: (p, q) if n == 'racine' else (a + T @ (p - a), T @ q) for n, (p, q) in o.items()}
    poser.reste, poser.angle = reste, angle; return o
poser.reste, poser.angle = {}, {}

# ------------------------------------------------------------ chains of the blocks
L_ANNEAU = .30; L_BRIDE = N_BRIDE * PAS; EPAIS = .10                            # EPAIS: a link lying on the ground stands this high
def bouche(o, c): m = fer_poignet(c); p, r = o['fer_' + c]; f = OS['fer_' + c][1]; g = lambda q: p + r @ (m @ V(q) - f); return g(BOUCHE), g(RESERVE), (r @ (m.to_3x3() @ V((0, 1, 0)))).normalized()
def ancres(o, c): p, r = o['bloc_' + c]; R3 = r @ bloc_repos(c).to_3x3(); return [p + R3 @ (V(a) + V((0, 0, .12))) for a in ANCRES]
def portee(sort): return sort * PAS + L_ANNEAU
class Lien:
    """One wrist chain, simulated: mouth of the iron - `sort` links - ring - two legs - two lugs of the block. Links never stretch: after each step the lengths are put right from both ends."""
    vmax = 14.                                                                    # m/s
    def __init__(s, c): s.c, s.x, s.v, s.n = c, None, None, 0
    def tension(s, o, sort):
        """How many metres are missing (> 0) or left (< 0) between the mouth and the lugs."""
        b, _, _ = bouche(o, s.c); A_ = ancres(o, s.c); mi = (A_[0] + A_[1]) / 2; h = (A_[0] - A_[1]).length / 2; return (b - mi).length - portee(sort) - math.sqrt(max(L_BRIDE ** 2 - h * h, .01))
    def pas(s, o, sort, dt, sol=EPAIS, obst=(), tours=60, sous=6, vsol=V(), droit=False):
        b, r, y = bouche(o, s.c); A_ = ancres(o, s.c); n = math.ceil(sort - 1e-6); s.sorti = sort - (n - 1); 
        # nodes: 0 mouth, 1..n main chain (the first piece is the shortest: the link that is coming out), n + 1 end of the ring, then the two legs down to the lugs
        lon = [PAS * (sort - (n - 1)) if n else 0.] + [PAS] * (n - 1) if n else []; T = [(i, i + 1, l) for i, l in enumerate(lon + [L_ANNEAU])]; j = n + 1; k = j + 1; fixe = {0: b}
        for q in (0, 1):
            p = j
            for i in range(N_BRIDE): T.append((p, k, PAS)); p = k; k += 1
            fixe[p] = A_[q]
        if s.x is None or len(s.x) != k:
            x = [None] * k; e = b + (A_[0] + A_[1] - b * 2) / 2 * min(1, portee(sort) / max((b - (A_[0] + A_[1]) / 2).length, .1))
            for i in range(n + 2): x[i] = b.lerp(e, i / (n + 1))
            for q in (0, 1):
                for i in range(N_BRIDE): x[j + 1 + q * N_BRIDE + i] = e.lerp(A_[q], (i + 1) / N_BRIDE) + V((.03 * (1 if q else -1), .02, -.05)) * math.sin(math.pi * (i + 1) / N_BRIDE)
            if s.x is not None:                                                   # a link more or less came out: keep the others where they were
                m = len(s.x); [x.__setitem__(k - i, s.x[m - i]) for i in range(1, min(m, k))]; v = [V() for _ in x]; [v.__setitem__(k - i, s.v[m - i]) for i in range(1, min(m, k))]; s.v = v
            else: s.v = [V() for _ in x]
            s.x, s.f = x, {i: p.copy() for i, p in fixe.items()}
        h = dt / sous; x, v = s.x, s.v; Bp, Br = o['bloc_' + s.c]; Br = Br @ bloc_repos(s.c).to_3x3(); Bi = Br.transposed()
        for z in range(1, sous + 1):
            f = {i: s.f.get(i, p).lerp(p, z / sous) for i, p in fixe.items()}; av = [p.copy() for p in x]
            for i in range(k): x[i] = f[i].copy() if i in f else x[i] + (v[i] * (1 - 1.1 * h) + V((0, 0, -9.8)) * h) * h
            for w in range(tours):
                for a, c, l in (T if w % 2 else T[::-1]):
                    d = x[c] - x[a]; e = d.length; 
                    if e < 1e-9: continue
                    d *= (e - l) / e; ma, mc = a not in f, c not in f
                    if ma and mc: x[a] += d * .5; x[c] -= d * .5
                    elif ma: x[a] += d
                    elif mc: x[c] -= d
                if w % 8 == 0:
                    for i in range(k):
                        if i in f: continue
                        if x[i].z < sol: x[i].z = sol
                        q = Bi @ (x[i] - Bp)                                      # the block: a box, narrower than its iron, that pushes the links out by its nearest side
                        if -2.6 < q.z < .10 and abs(q.x) < 1.24 and abs(q.y) < 1.06:
                            e = [(.10 - q.z, 2, .10), (1.24 - abs(q.x), 0, math.copysign(1.24, q.x)), (1.06 - abs(q.y), 1, math.copysign(1.06, q.y))]; _, k_, g_ = min(e); q[k_] = g_; x[i] = Bp + Br @ q
                        for a, c, q in obst: e = c - a; g = a + e * min(max((x[i] - a).dot(e) / e.length_squared, 0), 1); u = x[i] - g; (x.__setitem__(i, g + u * (q / u.length)) if 1e-6 < u.length < q else None)
            for i in range(k): v[i] = (x[i] - av[i]) / h if i not in f else V(); v[i] = v[i] * (min(1, s.vmax / max(v[i].length, 1e-6)))
            for i in range(k):
                if x[i].z < sol + .01 and i not in f: v[i].x = vsol.x + (v[i].x - vsol.x) * .6; v[i].y = vsol.y + (v[i].y - vsol.y) * .6      # rubs on the ground, which moves under a creature that walks on the spot
        w = lisse(s.tension(o, sort), -.50, -.08) if droit else 0.
        if w:                                                                     # tight, at forty metres a second: a straight line, without waiting for the steps to find it
            mi = (A_[0] + A_[1]) / 2; e = b - mi; J_ = mi + e.normalized() * math.sqrt(max(L_BRIDE ** 2 - ((A_[0] - A_[1]).length / 2) ** 2, .01))
            for _ in range(24): J_ = [J_ := q + (J_ - q) * (min(1, g_ / (J_ - q).length) if q is not b else g_ / (J_ - q).length) for q, g_ in ((A_[0], L_BRIDE), (A_[1], L_BRIDE), (b, portee(sort)))][-1]      # the ring: as far from the iron as its links allow, no further from a lug than a leg is long
            l = [0.]; [l.append(l[-1] + q) for *_, q in T[:n + 1]]; but = [b.lerp(J_, q / l[-1]) for q in l] + [J_.lerp(A_[q], (i + 1) / N_BRIDE) for q in (0, 1) for i in range(N_BRIDE)]
            for i in range(k): p = x[i].lerp(but[i], w); v[i] = (v[i] + (p - x[i]) / dt) * (1 - .7 * w); x[i] = p
            for z in range(60):                                                   # the links keep their length whatever the mix
                for a, c, l in (T if z % 2 else T[::-1]):
                    d = x[c] - x[a]; q = max(d.length, 1e-9); d *= (q - l) / q; ma, mc = a not in fixe, c not in fixe
                    if ma: x[a] += d * (.5 if mc else 1)
                    if mc: x[c] -= d * (.5 if ma else 1)
        s.f = {i: p.copy() for i, p in fixe.items()}; s.T, s.n, s.j = T, n, j; s.ecart = max(abs((x[a] - x[c]).length - l) for a, c, l in T); return s.lire(o)
    def lire(s, o):
        """Joints of every link, for the bones: [(name, head, tail)]."""
        b, r, y = bouche(o, s.c); x, n, j, c = s.x, s.n, s.j, s.c; out = [(f'anneau_{c}', x[n], x[j])]; dehors_ = x[:n + 1]                                    # dehors_[0] is the mouth
        for i in range(N_LONG):                                                   # link 0 is next to the ring
            if i < n - 1: out.append((f'long{i:02d}_{c}', x[n - i - 1], x[n - i]))
            elif i == n - 1:                                                      # the link that is coming out turns from the axis of the iron to the line of the chain
                d = x[1] - x[0]; q = y.rotation_difference(d.normalized()) if d.length > .02 else Quaternion(); d = Quaternion().slerp(q, min(max(s.sorti, 0.), 1.)) @ y; out.append((f'long{i:02d}_{c}', x[1] - d * PAS, x[1]))
            else: out.append((f'long{i:02d}_{c}', r, r + y * PAS))
        for q in (0, 1):
            p = [x[j]] + x[j + 1 + q * N_BRIDE: j + 1 + (q + 1) * N_BRIDE]; out += [(f'bride{q}{i}_{c}', p[i], p[i + 1]) for i in range(N_BRIDE)]
        return out
class Flanc(Lien):
    """The chain along the right flank: from the shoulder blade to the belt."""
    def __init__(s): s.x = None
    def pas(s, o, dt, obst=()):
        noms, P, _ = fer.CHAINES['flanc']; loc = lambda p, n: o[n][0] + o[n][1] @ (p - OS[n][1]); a, b = loc(P[0], 'thorax'), loc(P[-1], 'bassin'); n = len(P)
        if s.x is None: s.x = [a.lerp(b, i / (n - 1)) + (P[i] - P[0].lerp(P[-1], i / (n - 1))) for i in range(n)]; s.v = [V() for _ in P]; s.f = (a, b)
        h = dt / 4; x, v = s.x, s.v
        for z in range(1, 5):
            f = {0: s.f[0].lerp(a, z / 4), n - 1: s.f[1].lerp(b, z / 4)}; av = [p.copy() for p in x]
            for i in range(n): x[i] = f[i].copy() if i in f else x[i] + (v[i] * (1 - 1.6 * h) + V((0, 0, -9.8)) * h) * h
            for w in range(40):
                for i in (range(n - 1) if w % 2 else range(n - 2, -1, -1)):
                    d = x[i + 1] - x[i]; e = max(d.length, 1e-9); d *= (e - PAS) / e; q, r = i not in f, i + 1 not in f; m = .5 if q and r else 1
                    if q: x[i] += d * m
                    if r: x[i + 1] -= d * m
                if w % 8 == 0:
                    for i in range(1, n - 1):
                        for p, c, q in obst: e = c - p; g = p + e * min(max((x[i] - p).dot(e) / e.length_squared, 0), 1); u = x[i] - g; (x.__setitem__(i, g + u * (q / u.length)) if 1e-6 < u.length < q else None)
            for i in range(n): v[i] = (x[i] - av[i]) / h
        s.f = (a, b); return [(noms[i], x[i], x[i + 1]) for i in range(n - 1)]
class Vent(SQ.Chaines):
    """The rags of commun/, and the air: when what holds them goes fast, a wave runs down each of them, never the same for two. Below 2.5 m/s nothing changes, loops stay loops."""
    def pas(s, pose, monde, dt, formes={}, sol=.012):
        s.t = getattr(s, 't', 0.) + dt
        for i, (noms, P, par, raide, *_) in enumerate(s.L if s.p else ()):
            q, r = pose[par]; vb = (monde + q + r @ (P[0] - s.OS[par][1]) - s.B[i][0]) / dt; g = vb.length; f = lisse(g, 2.5, 7.) * min(g, 14.) * FLOTTE * (.35 if noms[0].startswith('traine') else 1.)
            if raide or not f: continue
            for k in range(1, len(P)): d = (s.p[i][k] - s.p[i][k - 1]).normalized(); n = d.cross(vb).normalized(); a = math.tau * (1.7 * s.t - .30 * k) + 2.4 * i; s.v[i][k] += (n * math.sin(a) + d.cross(n) * .7 * math.sin(.63 * a + i)) * (f * k / (len(P) - 1) * dt)
        return super().pas(pose, monde, dt, formes, sol)
FLOTTE, FLOT, AIR, PORTE = 5.5, 9., .20, .5                                                  # wave in the rags, wave in the free chain (m/s2 for each m/s), air that holds this chain back
SQ.Chaines = Vent
class Libre:
    """A chain held by one end: ankles, broken chain of the left wrist. It drags on the ground, and goes round the legs."""
    def __init__(s, nom): s.nom, s.x, s.t = nom, None, 0.
    def pas(s, o, dt, obst=(), sol=EPAIS + .05, vsol=V(), sous=4, tours=30, but=None, vers=0.):
        noms, P, par = fer.CHAINES[s.nom]; loc = lambda p: o[par][0] + o[par][1] @ (p - OS[par][1]); a = loc(P[0]); n = len(P)
        if s.x is None:
            s.x = [loc(p) for p in P]; s.v = [V() for _ in P]; s.f = a
            if s.nom.startswith('cheville'):                                     # laid down on the outer side of the foot: a clip that ends with it there comes back to rest without crossing the heel
                for i in range(1, n): bas = s.x[i - 1].z - PAS > sol; s.x[i] = s.x[i - 1] + (V((0, 0, -PAS)) if bas else V((cote(s.nom[-1]) * .80, .60, 0)) * PAS)
        h = dt / sous; x, v = s.x, s.v
        for z in range(1, sous + 1):
            f = s.f.lerp(a, z / sous)
            if s.nom == 'cassee': g = (f - x[0]) * PORTE; x[1:] = [p + g for p in x[1:]]      # carried along by half with the wrist: what is left of the whirl no longer irons the chain out
            av = [p.copy() for p in x]; x[0] = f.copy()
            s.t += h
            for i in range(1, n):
                w = V((0, 0, -9.8)); g = v[i].length
                if s.nom == 'cassee' and g > 2.: d = (x[i] - x[i - 1]).normalized(); b = d.cross(V((0, 0, 1))).normalized(); u = math.tau * (2.1 * s.t - i / 4.5); w = V((0, 0, -16.)) - v[i] * (AIR * g) + (b * math.sin(u) + b.cross(d) * .8 * math.cos(.7 * u)) * (FLOT * min(g - 2., 14.) * i / n)      # whirled round it would stand straight out like a stick: the air drags it behind the wrist and a wave runs along it
                x[i] = x[i] + (v[i] * (1 - .8 * h) + w * h) * h + ((but[i] - x[i]) * vers * h if vers else V())      # but, vers: drawn little by little to the shape it must end in
            for w in range(tours):
                for i in range(n - 1):
                    d = x[i + 1] - x[i]; e = max(d.length, 1e-9); d *= (e - PAS) / e; m = .5 if i else 1
                    if i: x[i] += d * m
                    x[i + 1] -= d * m
                if w % 6 == 0:
                    for i in range(1, n):
                        if x[i].z < sol: x[i].z = sol
                        for p, c, q in obst: e = c - p; g = p + e * min(max((x[i] - p).dot(e) / e.length_squared, 0), 1); u = x[i] - g; (x.__setitem__(i, g + u * (q / u.length)) if 1e-6 < u.length < q else None)
            for i in range(1, n): d = x[i] - x[i - 1]; x[i] = x[i - 1] + d * (PAS / max(d.length, 1e-9))      # last word to the length
            for i in range(n):
                v[i] = (x[i] - av[i]) / h if i else V(); v[i] *= min(1, 16 / max(v[i].length, 1e-6))
                if x[i].z < sol + .01: v[i].x = vsol.x + (v[i].x - vsol.x) * .6; v[i].y = vsol.y + (v[i].y - vsol.y) * .6
        s.f = a; return [(noms[i], x[i], x[i + 1]) for i in range(n - 1)]
def flancs(o):
    """The trunk and the right thigh, for the chain of the flank."""
    a = lambda n, p: o[n][0] + o[n][1] @ (V(p) - OS[n][1]); return [(a('dos3', (0, -.35, 8.25)), a('thorax', (0, -1.6, 8.95)), 1.02), (a('bassin', (0, .05, 6.9)), a('dos1', (0, 0, 7.5)), .72), (a('bassin', (0, .05, 6.9)), a('dos3', (0, -.35, 8.25)), .80), (o['cuisse_R'][0], o['jambe_R'][0], .66), (o['bras_R'][0], o['avant_R'][0], .42)]
class Tourne:
    """Turns the segment of a link into the rotation of its bone, without spinning: from the last image, and slowly back to its natural side."""
    def __init__(s): s.q = {}
    def __call__(s, o, L):
        for n, a, b in L:
            d0 = OS[n][2] - OS[n][1]; d = b - a; u = s.q.get(n); base_ = d0.rotation_difference(d); q = base_ if u is None else ((u @ d0).rotation_difference(d) @ u); s.q[n] = q; o[n] = (a.copy(), q.to_matrix())

# ------------------------------------------------------------ the two poses of the mock-up (left hand picture, small side view)
TROIS = dict(bassin=(.05, .10, -.52), bassinR=(0, 0, -4), dosR=(-8, 0, -8), couR=(0, 0, 4), teteR=(8, 0, 4), pied_L=(.40, -1.15, 0), pied_R=(-.85, 1.25, 0), piedR_L=(0, 0, 14), piedR_R=(0, 0, 20), genou_L=.75, genou_R=.55, epaule_R=(16, -10, 0), epaule_L=(0, 6, 0),
    main_R=(-2.25, 2.55, 6.85), coude_R=(.7, -.2, -1.3), mainR_R=(10, 0, 0), main_L=(3.10, -2.45, 5.35), coude_L=(.6, .2, .1), mainR_L=(12, 0, 0), bloc_R=(-2.50, 2.75, 4.9), blocR_R=(10, 15, -34), bloc_L=(3.85, -3.15, 2.8), blocR_L=(-11, -14, 24), sort_L=0., sort_R=0.)
PROFIL = dict(bassin=(0, .10, -.10), bassinR=(0, 0, 8), dosR=(-7, 0, -30), couR=(0, 0, 14), teteR=(6, 0, 10), pied_R=(.05, -1.95, 0), pied_L=(-.05, 1.45, 0), piedR_L=(0, 0, 4), piedR_R=(0, 0, 4), epaule_R=(4, -14, 0), epaule_L=(0, 14, 0),
    main_R=(-2.15, 1.15, 5.10), coude_R=(.2, .5, .3), mainR_R=(4, 0, 0), main_L=(1.95, -4.10, 5.20), coude_L=(.3, .2, -.3), mainR_L=(8, 0, 0), bloc_R=(-2.55, 2.75, 2.95), blocR_R=(15, 6, 4), bloc_L=(2.4, -5.45, 3.35), blocR_L=(-17, 4, -4))
def fixe(P, n=90, obst=True):
    """A still pose with everything at rest: springs, chains of the blocks, chain of the flank."""
    from squelette import Chaines
    C = Chaines(chaines(), OS, durs); L = {c: Lien(c) for c in 'LR'}; F_ = Flanc(); Q = Tourne(); PP = {**NEUTRE, **P}
    for c in 'LR':                                                                # the block hangs: pulled down until the chain is tight
        for i in range(12): o = poser(PP); b, _, _ = bouche(o, c); A_ = ancres(o, c); m = L[c].tension(o, PP['sort_' + c]) + .02; PP['bloc_' + c] = tuple(V(PP['bloc_' + c]) - ((A_[0] + A_[1]) / 2 - b).normalized() * m)
    P = PP
    for i in range(n): p = C.pas(poser(P), V(), 1 / 30)
    B_ = [Libre(n) for n in ('cassee', 'cheville_L', 'cheville_R')]; legs = lambda c: [(p['jambe_' + c][0], p['patte_' + c][0], .34)]
    for i in range(40): X = [x for c in 'LR' for x in L[c].pas(p, PP['sort_' + c], 1 / 30, tours=40)] + F_.pas(p, 1 / 30, flancs(p)) + [x for z in B_ for x in z.pas(p, 1 / 30, legs(z.nom[-1]) if z.nom != 'cassee' else ())]
    Q(p, X); fixe.info = dict(reste={k: round(v, 3) for k, v in poser.reste.items() if v > .001}, angle={k: round(v) for k, v in poser.angle.items()}, manque={c: round(L[c].tension(p, PP['sort_' + c]), 2) for c in 'LR'}, ecart={c: round(L[c].ecart, 3) for c in 'LR'}); return p
