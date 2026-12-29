"""The clips of the Gardien, 60 images per second. A giant of ten metres: about 2.2 times the time of a man for the same gesture, nothing starts nor stops at once, and the blocks weigh more than he does: his arms follow them as much as they lead them.
A gesture gives the body, the wrists and the two blocks. bloc_: (x, y, height of its lowest point above the ground, < 0 when it digs in); blocR_: its tilt; pend_: 0 it keeps this tilt, 1 it hangs from its chain; tendu_: 1 the chain is tight and holds the block at its length. place() works out the rest, then the chains are simulated (rig.Lien)."""
import os, squelette, numpy as np, rig as G, modele as M, fer, herse; from modele import *; from squelette import *
S = math.sin; tau = math.tau; d_ = 1 / 60
def plus(P, **k):
    o = dict(P)
    for n, v in k.items(): a = o.get(n, G.NEUTRE.get(n, 0)); o[n] = tuple(x + y for x, y in zip(a, v)) if isinstance(v, tuple) else a + v
    return o
# ------------------------------------------------------------ blocks: their lowest point for any tilt
COQUE = {}
def coque_bloc(c):
    if c not in COQUE:
        P = np.load(os.path.join(M.TR, f'bloc_{c}.npz'))['P']; n = 700; i = np.arange(n) + .5; z = 1 - 2 * i / n; a = math.pi * (1 + 5 ** .5) * i; D = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1); COQUE[c] = P[np.unique((P @ D.T).argmax(0))]
    return COQUE[c]
PIED = {}
def relev(ti):
    """How much a foot that lands on its heel must come up so that its roots do not go into the ground. Tilted the other way it stays on its toes, which bend."""
    if ti >= 0: return 0.
    if not PIED: P = np.load(os.path.join(M.TR, 'pied_L.npz'))['P']; P = P[P[:, 2] < .9]; PIED['p'] = P[:: max(len(P) // 6000, 1)] - np.array((0, J['patte_L'].y - 1.0, 0)); PIED['z'] = PIED['p'][:, 2].min()
    a = rad(ti); return float(max(PIED['z'] - (PIED['p'][:, 1] * math.sin(a) + PIED['p'][:, 2] * math.cos(a)).min(), 0))
def bas(c, R3): return float((coque_bloc(c) @ np.array(R3)[2]).min())           # height of the lowest point, from the origin of the block
def place(P):
    """Completes a gesture: tilt and place of the blocks, then the wrists are pulled back if the chain is too short."""
    P = {**G.NEUTRE, **P}; manque = {}
    for c in 'LR':
        so = P['sort_' + c]
        if not P.get('tenu'):                                                     # Moulinet has already hung them
            x, y, h = P['bloc_' + c]; R0 = rot(*P['blocR_' + c]); w = P.get('orbite_' + c, 0.); P['bloc_' + c] = (x, y, h - bas(c, R0)); P['blocM_' + c] = R0
            if w:                                                                     # on its chain: ang_ 0 it hangs, 90 it is level with the wrist behind him, 180 above, 270 in front, 360 back below. It turns with the chain, so it never flips
                o = G.poser(P); b, _, _ = G.bouche(o, c); a = P['ang_' + c]; rl, lc = P.get('incl_' + c, 0.), P['blocR_' + c][2]; R1 = Rx(a) @ Ry(rl) @ Rz(lc); A_ = [R1 @ bloc_repos(c).to_3x3().transposed() @ (bloc_repos(c).to_3x3() @ (V(q) + V((0, 0, .12)))) for q in ANCRES]; h_ = (A_[0] - A_[1]).length / 2; l = G.portee(so) + math.sqrt(G.L_BRIDE ** 2 - h_ * h_) - .03
                q = b - (Rx(a) @ Ry(rl) @ V((0, 0, 1))) * l - (A_[0] + A_[1]) / 2; q0, r0 = V(P['bloc_' + c]), R0.to_quaternion(); r1 = R1.to_quaternion(); r1 = r1 if r0.dot(r1) > 0 else -r1; R = r0.slerp(r1, w).to_matrix(); q = q0.lerp(q, w); q.z = max(q.z, min(h, 0) - bas(c, R)); P['bloc_' + c] = tuple(q); P['blocM_' + c] = R
        for i in range(5):
            o = G.poser({**P, 'tour': None}); b, _, _ = G.bouche(o, c); A_ = G.ancres(o, c); m = max((a - b).length for a in A_) - G.portee(so) - G.L_BRIDE + .02
            if m <= 0: break
            P['main_' + c] = tuple(V(P['main_' + c]) + ((A_[0] + A_[1]) / 2 - b).normalized() * m); P['suit_' + c] = 0.
        if m > 0 and so < 22: P['sort_' + c] = min(so + (m + .005) / PAS, 22.); m = 0.      # an elbow at its limit holds the wrist back: the chain slips out a little more
        manque[c] = m
    place.manque = manque; return P
def obstacles(o):
    """What the chains do not go through: legs, trunk."""
    a = lambda n, p: o[n][0] + o[n][1] @ (V(p) - G.OS[n][1]); return [(o['cuisse_' + c][0], o['jambe_' + c][0], .60) for c in 'LR'] + [(o['jambe_' + c][0], o['patte_' + c][0], .50) for c in 'LR'] + [(a('dos3', (0, -.35, 8.3)), a('thorax', (0, -1.6, 9.0)), 1.05), (a('bassin', (0, .05, 6.9)), a('dos3', (0, -.35, 8.3)), .80)]

def jambes(o, nom):
    """What an ankle chain or the broken one does not go through."""
    c = nom[-1]; a = lambda n, p: o[n][0] + o[n][1] @ (V(p) - G.OS[n][1])
    if nom == 'cassee': return [(o['cuisse_L'][0], o['jambe_L'][0], .56), (o['jambe_L'][0], o['patte_L'][0], .45)]
    h = J['patte_' + c]; m = fer_cheville(c); fe = m.translation; return [(o['jambe_' + c][0], o['patte_' + c][0], .38), (a('ferp_' + c, fe + V((0, 0, -.16))), a('ferp_' + c, fe + V((0, 0, .16))), .68), (o['patte_' + c][0], a('patte_' + c, (h.x, h.y - .9, .22)), .44), (o['patte_' + c][0], a('patte_' + c, (h.x, h.y + .12, .30)), .46), (o['jambe_' + autre(c)][0], o['patte_' + autre(c)][0], .45)]
def autre(c): return 'R' if c == 'L' else 'L'
def detourne(tr):
    """From the world to the space of the body: undoes the turn (degrees, x, y)."""
    a = V((tr[1], tr[2], 0)); return Matrix.Translation(a) @ Rz(-tr[0]).to_4x4() @ Matrix.Translation(-a)
# ------------------------------------------------------------ chains worked out before the clip is written
def simuler(f, n, boucle, v, depart=None, amorce=2):
    """Bones of the chains for every image: {i: {bone: (place, turn)}}. A loop is run `amorce` times first, its end melts into the run before; a clip played once leaves from `depart` (first image of Repos) and comes back to it."""
    L = {c: G.Lien(c) for c in 'LR'}; K = {'K': G.Flanc(), **{n: G.Libre(n) for n in ('cassee', 'cheville_L', 'cheville_R')}}; TOUT = ['L', 'R', *K]; vs = V((0, v, 0)); poses = {}; X = {}; out = {}; pire = [0, 0, 0]
    for i in range(-amorce * n if boucle else (0 if depart else -120), n + 1):
        j = i % n if boucle else max(i, 0)
        if j not in poses: P = place(f(j * d_)); poses[j] = (P, G.poser(P)); pire[0] = max(pire[0], max(place.manque.values()))
        P, o = poses[j]; ob = obstacles(o)
        for c in 'LR': L[c].vmax = P.get('vmax', 14.)
        if depart and i == 0:
            for k, z in K.items(): z.x, z.v, z.f = [p.copy() for p in depart[k][0]], [V() for _ in depart[k][0]], depart[k][1]
            for c in 'LR': L[c].pas(o, P['sort_' + c], d_, tours=1, sous=1); L[c].x = [p.copy() for p in depart[c][0]]; L[c].v = [V() for _ in L[c].x]; L[c].f = depart[c][1]
        s = {c: L[c].pas(o, P['sort_' + c], d_, obst=ob, tours=26, sous=4, vsol=vs, droit=bool(P.get('tenu'))) for c in 'LR'}; s.update({k: z.pas(o, d_, G.flancs(o)) if k == 'K' else z.pas(o, d_, jambes(o, k), vsol=vs, **(dict(but=depart[k][0], vers=5 * lisse(i, n - 200, n - 80)) if P.get('tenu') else {})) for k, z in K.items()}); X[i] = s; X[i, 'x'] = {**{c: ([p.copy() for p in L[c].x], dict(L[c].f)) for c in 'LR'}, **{k: ([p.copy() for p in z.x], z.f) for k, z in K.items()}}
        if i >= 0: e = max(L[c].ecart for c in 'LR'); pire = [pire[0], *max((pire[1], pire[2]), (e, i))]
    if f.__name__.capitalize() in CORPS_SEUL:
        for i in range(n + 1): u = detourne(poses[i][0]['tour']); X[i] = {k: [(m, *(u @ p for p in l)) for m, *l in z] for k, z in X[i].items()}; poses[i] = (poses[i][0], {k: (u @ p, u.to_3x3() @ r) for k, (p, r) in poses[i][1].items()})
    def file(x, bouts):
        """Joints put back one link apart after two shapes were mixed; the ends that are held do not move."""
        for w in range(60 if bouts else 1):
            for i in range(len(x) - 1):
                d = x[i + 1] - x[i]; e = max(d.length, 1e-9); d *= (e - G.PAS) / e; a = 0 if not i else .5 if bouts else 0; b_ = 0 if bouts and i == len(x) - 2 else 1 - a if a or not bouts else 1
                if bouts and b_ == 0: a = 1
                x[i] = x[i] + d * a; x[i + 1] = x[i + 1] - d * b_
                if x[i + 1].z < G.EPAIS and not (bouts and i == len(x) - 2): x[i + 1].z = G.EPAIS
        return x
    def lerp(A, B, w, obst=()):
        """Two shapes of a chain mixed. `obst`: what the mix has to go round."""
        o = [(m, a.lerp(p, w), b.lerp(q, w)) for (m, a, b), (_, p, q) in zip(A, B)]
        if 0 < w < 1:
            for l in ([[i for i, y in enumerate(o) if y[0].startswith(f'bride{q}')] for q in (0, 1)] if o[0][0].startswith('anneau') else [range(len(o))]):
                l = list(l); x = file([o[i][1].copy() for i in l] + [o[l[-1]][2].copy()], o[0][0].startswith(('anneau', 'flanc')))
                for _ in range(16 if obst else 0):
                    for i in range(1, len(x)):
                        for p, c, q in obst: e = c - p; g = p + e * min(max((x[i] - p).dot(e) / e.length_squared, 0), 1); u = x[i] - g; x[i] = g + u * (q / u.length) if 1e-6 < u.length < q else x[i]
                    file(x, False)
                for i, k in enumerate(l): o[k] = (o[k][0], x[i], x[i + 1])
        return o
    seq = []
    for i in range(n + 1):
        s = {}
        for k in TOUT:
            A = X[i][k]; ob = jambes(poses[i % n if boucle else i][1], k) if k.startswith('cheville') else ()
            if boucle: w = lisse(i, n * .55, n); A = lerp(A, X[i - n][k], w, ob) if w and i - n in X else A
            elif depart: w = lisse(i, n - (84 if poses[i][0].get('tenu') else 60), n); A = lerp(A, depart['s'][k], w, ob) if w else A
            s[k] = A
        seq.append([x for k in TOUT for x in s[k]])
    # turns: carried from one image to the next, then the twist left over at the end is spread along the clip
    T = G.Tourne()
    if depart: T.q = dict(depart['q'])
    Q = []
    for s in seq: o = {}; T(o, s); Q.append(({m: a for m, a, _ in s}, dict(T.q)))
    but = depart['q'] if depart else Q[0][1]; i0 = n - 90 if depart else 0
    for m in Q[0][0]:
        axe = (G.OS[m][2] - G.OS[m][1]).normalized(); e = (Q[n][1][m].inverted() @ but[m]); a = 2 * math.atan2(V(e[1:]).dot(axe), e.w); a = (a + math.pi) % tau - math.pi
        for i in range(n + 1): w = lisse(i, i0, n) if depart else i / n; Q[i][1][m] = Q[i][1][m] @ Quaternion(axe, a * w)
    for i in range(n + 1): out[i] = {**poses[i % n if boucle else i][1], **{m: (p, Q[i][1][m].to_matrix()) for m, p in Q[i][0].items()}}
    simuler.info = 'chaines : manque %.3f m, ecart de longueur au pire %.3f m (image %d)' % tuple(pire); simuler.depart = dict(**X[0, 'x'], s=X[0], q=dict(Q[0][1])); simuler.P = {i: poses[i % n if boucle else i][0] for i in range(n + 1)}; return out

# ------------------------------------------------------------ at rest: bent under his chains, the blocks lie beside him
GARDE = dict(bassin=(.06, .10, -.50), bassinR=(3, 0, -5), dosR=(2, 0, 2), couR=(4, 0, 2), teteR=(14, 0, 0), pied_L=(.50, -.85, 0), pied_R=(-.45, .75, 0), piedR_L=(0, 0, 10), piedR_R=(0, 0, 20), genou_L=.60, genou_R=.60,
    main_L=(3.70, -2.85, 5.15), main_R=(-3.85, -1.60, 5.10), coude_L=(.35, .1, .0), coude_R=(.45, .25, .0), mainR_L=(14, 0, 0), mainR_R=(10, 0, 6), poing_L=.18, poing_R=.28, epaule_L=(0, 3, 0), epaule_R=(0, -2, 0), bloc_L=(5.10, -2.35, -.06), blocR_L=(4.8, 15.4, 16), bloc_R=(-5.15, -.55, -.06), blocR_R=(-.8, -25.8, -22))      # tilt of the blocks: how they lie by themselves on their broken end, worked out from their hull
REPOS, MARCHE, ATTAQUE, PIETINE = 8., 5.2, 6.95, 3.4; V_MARCHE = 1.50
# two long breaths; between them he tries his right chain, the block only rocks; his head hangs, comes up, looks for someone, falls again
R_ = Pistes(dict(
    souffle=[(.15, 0.), (1.75, 1.), (2.15, .96), (4.05, .04), (5.65, 1.12), (6.0, 1.05), (7.7, .02)], poids=[(.4, -1.), (2.6, .1), (4.3, 1.), (6.6, .3), (7.6, -.8)],
    lacet=[(.3, 0.), (1.6, -3.), (2.6, -11.), (3.5, -9.), (4.6, 8.), (5.5, 12.), (6.4, 9.), (7.5, 1.)], tete=[(.3, 4.), (1.9, -1.), (2.7, -7.), (3.7, -5.), (4.7, -8.), (5.7, -5.), (6.9, 5.), (7.6, 6.)], penche=[(.6, 1.), (2.4, -4.), (3.6, -2.), (5.0, 5.), (6.6, 3.)],
    tire=[(3.9, 0.), (4.55, .25), (5.0, 1.), (5.22, 1.08), (5.45, .35), (5.62, .16), (5.80, .26), (6.3, .10), (7.2, 0.)], bascule=[(4.45, 0.), (4.95, 1.), (5.18, 1.15), (5.36, .0), (5.44, .22), (5.54, .0), (5.60, .06), (5.68, .0)], doigts=[(.5, 0.), (2.0, .10), (3.6, .0), (4.4, .55), (5.3, .60), (6.4, .05)]), REPOS)
def repos(t):
    k, r1, r2, r3 = R_(t), R_(t - .14), R_(t - .28), R_(t - .42); s, s1, s2, s3 = (x['souffle'] for x in (k, r1, r2, r3)); ti = k['tire']; ti1 = r1['tire']      # what is far from the hips comes late
    return plus(GARDE, bassin=(.13 * k['poids'] - .05 * ti, .02 * k['poids'] + .06 * ti, .045 * s - .035 * abs(k['poids']) - .05 * ti), bassinR=(-.7 * s + 1.5 * ti, 1.5 * k['poids'], -1.0 * k['poids'] - 3 * ti), dosR=(-3.4 * s1 + 2.5 * ti, -1.6 * r1['poids'], 1.5 * r1['poids'] - 7 * ti1), couR=(-1.6 * s2 + r1['tete'] * .4, k['penche'] * .4, k['lacet'] * .4), teteR=(1.8 * s3 + k['tete'] * .8, r1['penche'] * .8, r1['lacet'] * .8),
        epaule_L=(3.6 * s2, 1.8 * s2, 0), epaule_R=(3.6 * s2 + 3 * ti, 1.6 * s2 - 7 * ti, 0), main_L=(.03 * s2 + .06 * r2['poids'], -.03 * s2 - .06 * r3['poids'], .13 * s2), main_R=(.05 * r2['poids'] + .26 * ti1, -.30 * ti1 - .03 * s2, .12 * s2 + .34 * ti1), mainR_L=(-5 * s3, 2 * r3['poids'], 0), mainR_R=(-5 * s3 - 6 * ti, 3 * r3['poids'], 0), poing_L=.08 * r1['doigts'], poing_R=k['doigts'], blocR_R=(-2.6 * k['bascule'], -1.6 * k['bascule'], 0), coude_R=(0, .1 * ti, .2 * ti))

# ------------------------------------------------------------ walk: one step lasts 2.6 s and covers 3.9 m. The foot falls, the body goes past it and dives; the block of the other side holds on the ground, then comes all at once
D_ = .60; AMPL = V_MARCHE * MARCHE * D_; PRISE = .10; BLOC_Y0 = .55              # PRISE: share of the cycle between the moment a block catches and the foot of the other side coming down
TIRE = (0, .26, .315, .39, .48, .64, .82, 1), (0, 0, .10, .36, .60, .77, .91, 1)      # share of the stride a block has made: it holds, jumps, then scrapes on and slows down
def bloc_tire(q):
    """Dragged block over one cycle that starts when it catches. Returns its place in the space of the creature (y; it slides back with the ground while it holds) and its speed on the ground, m/s."""
    q %= 1; m = lambda x: pchip(*TIRE, min(x, 1)); L = V_MARCHE * MARCHE; return BLOC_Y0 + L * (q - m(q)), max(m(min(q + .004, 1)) - m(max(q - .004, 0)), 0) * L / .008 / MARCHE
BASCULE = (0, .12, .24, .29, .35, .42, .49, .56, .64, 1), (0, 1.5, 7., 9., -9., 4., -2.5, 1.2, 0, 0)      # the chain tips it forwards while it holds, it falls back when it comes
CORPS = Pistes(dict(                                                            # share of the cycle: 0 the left foot comes down, .5 the right one. The right block holds from -.10 to .16, the left one half a cycle later
    bassin=[(0, (-.06, .06, -.42)), (.07, (.14, .22, -.68)), (.15, (.28, .28, -.64)), (.24, (.32, -.22, -.48)), (.36, (.20, -.26, -.34)), (.50, (.06, .06, -.42)), (.57, (-.14, .22, -.68)), (.65, (-.28, .28, -.64)), (.74, (-.32, -.22, -.48)), (.86, (-.20, -.26, -.34))],
    bassinR=[(0, (8, 0, -13)), (.08, (13, -2.5, -12)), (.16, (16, -3.5, -6)), (.27, (9, -3, 3)), (.40, (5, -1, 11)), (.50, (8, 0, 13)), (.58, (13, 2.5, 12)), (.66, (16, 3.5, 6)), (.77, (9, 3, -3)), (.90, (5, 1, -11))], dosR=[(.01, (-3, 0, 13)), (.09, (5, 3, 17)), (.17, (13, 5, 8)), (.26, (5, 2, -6)), (.38, (-8, 0, -12)), (.51, (-3, 0, -13)), (.59, (5, -3, -17)), (.67, (13, -5, -8)), (.76, (5, -2, 6)), (.88, (-8, 0, 12))],
    couR=[(.05, (-4, 0, -4)), (.17, (-9, -1, -6)), (.28, (6, 0, 0)), (.42, (-2, 0, 4)), (.55, (-4, 0, 4)), (.67, (-9, 1, 6)), (.78, (6, 0, 0)), (.92, (-2, 0, -4))], teteR=[(.06, (-4, 0, -4)), (.21, (-12, -4, -5)), (.33, (13, -2, 0)), (.45, (0, 0, 4)), (.56, (-4, 0, 4)), (.71, (-12, 4, 5)), (.83, (13, 2, 0)), (.95, (0, 0, -4))],
    effort_R=[(.02, .35), (.10, .80), (.16, 1.), (.23, .35), (.40, .10), (.72, 0.), (.90, .05)], effort_L=[(.40, .05), (.52, .35), (.60, .80), (.66, 1.), (.73, .35), (.90, .10), (.22, 0.)]), 1.)
CORPS.d['effort_L'].sort()
def marche(t):
    p = t / MARCHE; K, K1, K2 = CORPS(p), CORPS(p - .022), CORPS(p - .042); P = dict(GARDE)
    for c, dep in (('L', 0.), ('R', .5)):
        s = cote(c); y, z, ti, f = foulee(p - dep, D_, .05 - AMPL * .5, .05 + AMPL * .5, 1.0, 24, 34, 16, long=.45); sw = S(math.pi * min(max(((p - dep) % 1 - D_) / (1 - D_), 0), 1)); P['pied_' + c] = (s * (.06 + .05 * sw), y, z + relev(ti)); P['piedR_' + c] = (ti, 0, 8); P['orteil_' + c] = max(ti, 0) * (1 - sw) * .8 - f * .5; P['genou_' + c] = .40
        e, e1 = K['effort_' + c], K1['effort_' + c]; q = p + PRISE - (.5 if c == 'L' else 0); yb, vb = bloc_tire(q); tr = min(vb / 3., 1); fr = tr * (S(tau * 17 * t) * .5 + S(tau * 29 * t + 1) * .5); lo = lisse(yb, .3, 3.1); b0 = GARDE['blocR_' + c]; k = lisse(tr, .05, .6)
        P['bloc_' + c] = (s * (4.15 - .20 * lo), yb, -.10 + .07 * tr); P['blocR_' + c] = (b0[0] * (1 - k) + pchip(*BASCULE, q % 1) + .8 * fr, b0[1] * (1 - .45 * k) + s * 1.1 * fr, s * (12 - 5 * k)); P['main_' + c] = (s * (3.20 - .35 * lo), -1.45 + 2.55 * lo - .25 * e1, 5.20 - .25 * lo + .10 * e1); P['coude_' + c] = (.6, .1 + .4 * e, .1); P['poing_' + c] = .30 + .60 * e; P['epaule_' + c] = (5 * e - 6 * lo, -14 * lo + 8 * (1 - lo), 0); P['mainR_' + c] = (12 - 16 * e, 0, 0)
    P.update({n: K[n] for n in ('bassin', 'bassinR')}); P['dosR'] = K1['dosR']; P['couR'] = K2['couR']; P['teteR'] = tuple(a + b for a, b in zip(K2['teteR'], (8, 0, 0))); return P

# ------------------------------------------------------------ attack: the right block goes up behind him, over the shoulder, and falls in front
IMPACT = 2.27; ANNONCE = (.55, 1.86)
def tard(t): return t if t <= 1.86 else 1.86 + (t - 1.86) * .41 / .26 if t < 2.12 else t + .15      # keys were set for a blow of .26 s; so much stone needs .41 s to fall
A = Pistes({n: [(tard(t), v) for t, v in K] for n, K in {
    'bassin': [(0, GARDE['bassin']), (.40, (-.10, .14, -.74)), (.95, (.10, .34, -.30)), (1.50, (.16, .42, -.16)), (1.84, (.16, .26, -.30)), (2.12, (.05, -.62, -.92)), (2.30, (.03, -.74, -1.22)), (2.75, (.03, -.70, -1.10)), (3.55, (.02, -.66, -1.16)), (4.20, (-.05, -.38, -.94)), (4.75, (-.02, .22, -.72)), (5.6, (.02, .20, -.66)), (6.8, GARDE['bassin'])],
    'bassinR': [(0, (5, 0, -5)), (.42, (12, 2, -16)), (1.0, (0, 2, -18)), (1.52, (-5, 2, -20)), (1.84, (-6, 1, -18)), (2.12, (22, -2, 8)), (2.32, (27, -2, 12)), (3.5, (25, -1, 11)), (4.25, (18, 0, 4)), (4.8, (7, 0, -8)), (5.7, (6, 0, -8)), (6.8, (5, 0, -5))],
    'dosR': [(0, (7, 0, 2)), (.44, (20, 4, -14)), (1.05, (-6, 5, -25)), (1.55, (-19, 5, -29)), (1.86, (-23, 4, -27)), (2.02, (2, 0, -6)), (2.13, (25, -4, 11)), (2.36, (31, -4, 8)), (2.9, (30, -3, 10)), (3.6, (33, -2, 13)), (4.25, (22, 0, 2)), (4.85, (6, 0, -12)), (5.7, (9, 0, -6)), (6.8, (7, 0, 2))],
    'couR': [(0, (5, 0, 2)), (.5, (-4, 0, 6)), (1.2, (6, 0, 14)), (1.86, (12, 0, 14)), (2.14, (-8, 0, -4)), (2.42, (6, 0, -6)), (2.9, (9, 0, -4)), (3.35, (-14, 2, -2)), (3.75, (-12, -2, 3)), (4.3, (0, 0, 2)), (5.0, (0, 0, 8)), (6.8, (5, 0, 2))], 'teteR': [(0, (12, 0, 0)), (.55, (-4, 0, 6)), (1.25, (18, -4, 16)), (1.86, (24, -4, 14)), (2.16, (-14, 0, -4)), (2.46, (12, 3, -6)), (2.95, (17, 6, -4)), (3.40, (-30, 3, -4)), (3.80, (-26, -6, 6)), (4.4, (-4, 0, 2)), (5.1, (4, 0, 8)), (6.8, (12, 0, 0))],
    'pied_L': [(0, GARDE['pied_L']), (.98, GARDE['pied_L']), (1.18, (.60, -.95, .55)), (1.42, (.80, -1.35, .85)), (1.70, (1.05, -2.02, .50)), (1.90, (1.08, -2.10, 0)), (4.12, (1.08, -2.10, 0)), (4.30, (1.02, -1.98, .42)), (4.52, (.78, -1.45, .62)), (4.74, (.53, -.92, .34)), (4.90, (.50, -.85, 0)), (6.8, GARDE['pied_L'])], 'tilt_L': [(0, 0), (.95, 0), (1.18, 14), (1.62, -10), (1.90, 0), (4.08, 0), (4.30, 12), (4.70, -7), (4.90, 0), (6.8, 0)], 'tilt_R': [(0, 0), (1.80, 0), (2.12, 14), (2.35, 19), (3.6, 17), (4.40, 0), (6.8, 0)],
    'main_R': [(0, GARDE['main_R']), (.36, (-3.55, -1.10, 4.75)), (.70, (-3.60, .10, 6.0)), (1.05, (-3.20, .70, 8.4)), (1.40, (-2.30, .55, 11.2)), (1.66, (-1.75, .10, 12.45)), (1.84, (-1.55, -.55, 12.70)), (1.96, (-1.35, -3.10, 11.4)), (2.05, (-1.20, -4.75, 8.6)), (2.12, (-2.20, -5.50, 5.7)), (2.26, (-2.60, -5.55, 4.7)), (2.60, (-2.50, -5.25, 4.25)), (3.10, (-2.50, -5.05, 4.45)), (3.42, (-2.50, -4.70, 4.65)), (3.60, (-2.50, -4.85, 4.50)), (3.95, (-2.50, -4.10, 4.80)), (4.40, (-2.75, -2.90, 5.00)), (5.0, (-3.35, -1.40, 5.10)), (5.7, (-3.75, -1.35, 5.05)), (6.8, GARDE['main_R'])],
    'bloc_R': [(0, GARDE['bloc_R']), (.50, (-5.10, -.40, -.05)), (.62, (-4.95, .15, .10)), (.90, (-4.35, 2.30, 1.5)), (1.20, (-3.60, 3.30, 4.6)), (1.50, (-2.75, 2.85, 8.6)), (1.72, (-2.15, 1.70, 11.6)), (1.86, (-1.80, .10, 12.9)), (1.96, (-1.50, -3.60, 11.4)), (2.05, (-1.25, -6.20, 5.6)), (2.12, (-1.10, -6.75, -.34)), (2.24, (-1.10, -6.80, .04)), (2.36, (-1.12, -6.85, -.22)), (3.95, (-1.12, -6.85, -.22)), (4.15, (-1.30, -6.55, -.12)), (4.55, (-2.40, -4.60, -.05)), (4.75, (-2.85, -3.95, -.07)), (4.95, (-3.40, -3.05, -.05)), (5.35, (-4.85, -.95, -.05)), (5.55, (-5.15, -.55, -.06)), (6.8, GARDE['bloc_R'])],
    'blocR_R': [(0, GARDE['blocR_R']), (.46, GARDE['blocR_R']), (.72, (-8, -12, -24)), (1.86, (0, 0, -8)), (2.05, (0, 0, 4)), (2.12, (15, 7, 6)), (2.24, (5, 3, 7)), (2.36, (9, 4, 8)), (3.36, (9, 4, 8)), (3.46, (6.5, 3, 8)), (3.60, (9, 4, 8)), (3.95, (8, 4, 8)), (4.20, (0, 0, 6)), (4.40, (-8, 0, -4)), (4.72, (-2, 0, -10)), (4.95, (-7, -4, -16)), (5.36, (-4, -17, -21)), (5.55, (.5, -29, -22)), (5.72, (-1.2, -24.6, -22)), (5.86, GARDE['blocR_R']), (6.8, GARDE['blocR_R'])],
    'orbite_R': [(0, 0.), (.48, 0.), (.86, 1.), (2.03, 1.), (2.12, 0.), (6.8, 0.)], 'ang_R': [(0, 0.), (.50, 0.), (.74, 22.), (1.0, 58.), (1.35, 88.), (1.66, 116.), (1.86, 146.), (1.96, 206.), (2.05, 282.), (2.12, 334.), (2.2, 360.), (6.8, 360.)], 'incl_R': [(0, 0.), (.6, 10.), (1.2, 14.), (1.86, 4.), (2.05, -4.), (2.2, 0.), (6.8, 0.)],
    'coude_R': [(0, (.45, .25, 0)), (.8, (.9, .6, .3)), (1.5, (1.3, .3, .2)), (1.86, (1.2, .3, .4)), (2.12, (.9, .2, .4)), (3.0, (.9, .2, .5)), (4.5, (.6, .4, .2)), (6.8, (.45, .25, 0))], 'epaule_R': [(0, (0, -2, 0)), (.40, (-6, 4, 0)), (1.1, (12, -10, 0)), (1.6, (24, -8, 0)), (1.86, (26, -4, 0)), (2.12, (6, 22, 0)), (2.4, (-6, 24, 0)), (3.5, (-4, 20, 0)), (4.4, (0, -8, 0)), (6.8, (0, -2, 0))],
    'poing_R': [(0, .28), (.30, .95), (4.0, 1.), (5.5, .8), (6.8, .28)], 'mainR_R': [(0, (10, 0, 6)), (.8, (-10, 0, 6)), (1.6, (-30, 0, 6)), (1.86, (-34, 0, 6)), (2.12, (24, 0, 6)), (2.5, (16, 0, 6)), (4.4, (0, 0, 6)), (6.8, (10, 0, 6))],
    'genou_L': [(0, GARDE['genou_L']), (1.86, .40), (2.25, .75), (3.3, .70), (4.4, .50), (6.8, GARDE['genou_L'])],
    'sort_L': [(0, 0.), (.80, 0.), (1.45, 2.6), (1.90, 2.6), (2.60, 0.), (6.8, 0.)],
    'main_L': [(0, GARDE['main_L']), (.45, (3.85, -2.35, 4.75)), (1.1, (3.95, -2.25, 5.55)), (1.62, (3.60, -2.25, 6.05)), (1.86, (3.60, -2.25, 6.0)), (2.12, (3.95, -2.55, 4.70)), (2.35, (3.70, -2.95, 4.10)), (3.0, (3.70, -3.00, 4.25)), (3.7, (3.65, -3.00, 4.20)), (4.6, (3.85, -2.75, 4.85)), (5.6, (3.70, -2.80, 5.0)), (6.8, GARDE['main_L'])], 'coude_L': [(0, (.35, .1, 0)), (1.6, (.6, .5, .3)), (2.2, (.8, .4, .5)), (3.6, (.8, .4, .5)), (6.8, (.35, .1, 0))], 'epaule_L': [(0, (0, 3, 0)), (1.6, (6, -8, 0)), (2.2, (-4, 10, 0)), (3.6, (-2, 8, 0)), (6.8, (0, 3, 0))], 'poing_L': [(0, .18), (1.2, .6), (1.86, .7), (2.3, -.3), (3.0, .1), (6.8, .18)]}.items()})
def attaque(t):
    k = A(t); P = dict(GARDE); P.update({n: v for n, v in k.items() if not n.startswith('tilt')}); z = k['tilt_L']; P['piedR_L'] = (z, 0, 10); P['piedR_R'] = (k['tilt_R'], 0, 20); P['orteil_L'] = max(z, 0) * (k['pied_L'][2] < .01); P['orteil_R'] = max(k['tilt_R'], 0) * .9; x, y, h = k['pied_L']; P['pied_L'] = (x, y, h + relev(z) * (h < .3))
    e = lisse(t, .9, 1.4) * (1 - lisse(t, 1.84, 1.95)); w = lisse(t, 3.30, 3.55) * (1 - lisse(t, 3.63, 3.85)); f = S(tau * 5.2 * t); g = lisse(t, 2.5, 2.9) * (1 - lisse(t, 4.1, 4.6)); q = S(tau * (t - 2.5) / 1.35)      # spent: he pants over his block
    return plus(P, epaule_L=(3 * q * g, 0, 0), epaule_R=(3 * q * g, 0, 0), bassin=(.012 * f * e, 0, .035 * q * g), dosR=(.5 * f * e - 3 * w - 2.2 * q * g, 0, 1.1 * S(tau * 3.7 * t) * e), teteR=(0, 1.4 * f * e, 0), main_R=(.03 * f * e, .02 * S(tau * 6.1 * t) * e, 0))

# ------------------------------------------------------------ stamping: for the one who stays at his feet. The left foot goes up, turns out, crushes; its chain lashes around
ECRASE = 1.36
B_ = Pistes({
    'bassin': [(0, GARDE['bassin']), (.38, (-.42, .20, -.52)), (.80, (-.62, .30, -.26)), (1.14, (-.60, .30, -.20)), (1.36, (-.12, -.02, -.62)), (1.52, (-.06, -.06, -.84)), (1.95, (-.08, .0, -.66)), (2.6, (.02, .10, -.62)), (3.4, GARDE['bassin'])], 'bassinR': [(0, (5, 0, -5)), (.40, (7, 3, -2)), (.84, (0, 8, 4)), (1.14, (-2, 9, 6)), (1.36, (10, -2, -8)), (1.56, (13, -3, -11)), (2.1, (9, -1, -8)), (3.4, (5, 0, -5))],
    'dosR': [(0, (7, 0, 2)), (.42, (12, -3, 4)), (.90, (16, -8, 0)), (1.16, (17, -9, -2)), (1.40, (6, 3, 8)), (1.62, (17, 4, 9)), (2.2, (11, 1, 5)), (3.4, (7, 0, 2))], 'couR': [(0, (5, 0, 2)), (.5, (10, 0, 6)), (1.16, (12, 0, 8)), (1.44, (2, 0, 4)), (1.68, (12, 0, 4)), (3.4, (5, 0, 2))], 'teteR': [(0, (12, 0, 0)), (.5, (20, 0, 8)), (1.16, (24, 4, 10)), (1.46, (8, 0, 6)), (1.74, (24, -3, 6)), (2.4, (15, 0, 2)), (3.4, (12, 0, 0))],
    'pied_L': [(0, GARDE['pied_L']), (.34, (.50, -.84, .0)), (.62, (.62, -.70, .95)), (.92, (.72, -.85, 2.05)), (1.12, (.70, -1.05, 2.25)), (1.24, (.52, -1.39, 1.45)), (1.36, (.50, -1.40, -.03)), (1.50, (.50, -1.40, 0)), (2.24, (.50, -1.40, 0)), (2.38, (.50, -1.33, .26)), (2.58, (.50, -1.02, .34)), (2.76, (.50, -.85, 0)), (3.4, GARDE['pied_L'])], 'tilt_L': [(0, 0), (.30, 0), (.52, 20), (.86, 12), (1.12, -14), (1.24, -8), (1.36, 0), (2.22, 0), (2.40, 10), (2.66, -4), (2.78, 0), (3.4, 0)], 'yaw_L': [(0, 10), (.35, 10), (.92, 38), (1.10, 42), (1.26, 0), (1.35, -14), (1.52, -14), (2.30, -14), (2.74, 10), (3.4, 10)], 'orteil_L': [(0, 0.), (.40, 14.), (.8, -8.), (1.14, -24.), (1.30, -10.), (1.40, 7.), (1.60, 0.), (3.4, 0.)], 'genou_L': [(0, GARDE['genou_L']), (.9, .80), (1.14, .85), (1.40, .55), (3.4, GARDE['genou_L'])],
    'main_L': [(0, GARDE['main_L']), (.45, (3.80, -2.70, 5.10)), (.95, (3.95, -2.35, 5.60)), (1.16, (4.0, -2.30, 5.65)), (1.42, (3.75, -2.80, 4.85)), (1.62, (3.65, -2.95, 4.60)), (2.3, (3.65, -2.90, 4.85)), (3.4, GARDE['main_L'])], 'main_R': [(0, GARDE['main_R']), (.45, (-3.95, -1.55, 4.75)), (.95, (-4.20, -1.25, 4.60)), (1.16, (-4.25, -1.20, 4.62)), (1.42, (-3.75, -1.75, 4.95)), (1.62, (-3.65, -1.85, 4.70)), (2.3, (-3.75, -1.75, 4.85)), (3.4, GARDE['main_R'])], 'poing_L': [(0, .18), (.9, .7), (1.36, .8), (1.8, .1), (3.4, .18)], 'poing_R': [(0, .28), (.9, .8), (1.36, .8), (1.9, .2), (3.4, .28)], 'epaule_L': [(0, (0, 3, 0)), (1.0, (9, -4, 0)), (1.46, (-6, 6, 0)), (3.4, (0, 3, 0))], 'epaule_R': [(0, (0, -2, 0)), (1.0, (-7, -4, 0)), (1.46, (5, 2, 0)), (1.8, (-3, 0, 0)), (3.4, (0, -2, 0))]})
def pietinement(t):
    k = B_(t); P = dict(GARDE); P.update({n: v for n, v in k.items() if not n.startswith(('tilt', 'yaw'))}); P['piedR_L'] = (k['tilt_L'], 0, k['yaw_L']); x, y, h = k['pied_L']; P['pied_L'] = (x, y, h + relev(k['tilt_L']) * (h < .3)); w = lisse(t, 1.36, 1.40) * (1 - lisse(t, 1.45, 1.9)); f = S(tau * 9 * t) * w; return plus(P, dosR=(.9 * f, 0, 0), teteR=(1.4 * f, 0, 0))

# ------------------------------------------------------------ Moulinet: he turns on his left foot, the blocks scrape close by, take off, and the last turn is fourteen metres wide. Then they pull him down on one knee
# Everything is said in a space that turns with him around the ball of his left foot, AXE: `tour` degrees, counterclockwise from above. Blocks and right foot: (azimuth from his front, distance to AXE). He pushes with the right foot like a hammer thrower, the left one bores into the ground
AXE = (J['patte_L'].x + GARDE['pied_L'][0], J['patte_L'].y - 1.0 + GARDE['pied_L'][1]); TIENT = 1.7; MOULINET = 16.7 + TIENT; GENOU_M = 9.92      # second when his knee hits the ground
polaire = lambda x, y: (math.degrees(math.atan2(x - AXE[0], AXE[1] - y)), math.hypot(x - AXE[0], y - AXE[1])); autour = lambda a, r: (AXE[0] + r * S(rad(a)), AXE[1] - r * math.cos(rad(a)))
(aL, rL), (aR, rR), (aP, rP) = polaire(*GARDE['bloc_L'][:2]), polaire(*GARDE['bloc_R'][:2]), polaire(J['patte_R'].x + GARDE['pied_R'][0], J['patte_R'].y - 1.0 + GARDE['pied_R'][1])
APPUIS = [(-99., 13.), (123., 193.), (303., 373.), (603., 683.), (953., 1023.)]; POSE_R = 2.55      # turn of the body when the right foot comes down, and when it leaves
Z_ = Pistes({
    'tour': [(0, 0.), (.45, 3.), (1.30, -30.), (1.62, -34.), (2.35, -8.), (3.0, 45.), (3.9, 150.), (4.9, 290.), (5.9, 447.), (6.9, 616.), (7.9, 795.), (8.9, 977.), (9.25, 1036.), (9.6, 1075.), (9.95, 1088.), (10.7, 1083.), (12.6, 1083.), (14.2, 1078.), (15.4, 1080.)],
    'a_R': [(0, aR), (.75, aR + 1), (1.35, -93.), (1.75, -93.), (2.5, -114.), (3.4, -112.), (4.5, -102.), (5.6, -88.), (6.8, -77.), (8.2, -72.), (9.2, -73.), (9.5, -76.), (9.8, -82.), (12.7, -80.), (14.95, aR)], 'r_R': [(0, rR), (.80, rR), (1.45, 6.3), (2.2, 6.3), (3.4, 5.95), (4.3, 5.8), (5.0, 6.4), (5.8, 8.3), (6.8, 11.5), (7.5, 13.6), (8.2, 14.), (9.2, 14.), (9.5, 13.6), (9.72, 13.1), (12.95, 13.1), (13.65, 9.7), (14.15, 9.3), (14.95, rR)],
    'a_L': [(0, aL), (.80, aL), (1.45, 104.), (1.75, 102.), (2.5, 46.), (3.4, 42.), (4.5, 48.), (5.6, 58.), (6.8, 66.), (8.2, 70.), (9.2, 69.), (9.6, 72.), (9.9, 78.), (12.7, 78.), (14.95, aL)], 'r_L': [(0, rL), (.80, rL), (1.45, 4.9), (2.2, 5.6), (4.2, 5.6), (5.0, 6.7), (5.8, 8.5), (6.8, 11.), (7.5, 12.5), (9.2, 12.8), (9.55, 12.3), (9.85, 11.8), (13.1, 11.8), (13.75, 8.2), (14.2, 7.8), (14.95, rL)],
    'h_R': [(0, -.06), (.8, -.06), (1.5, -.22), (2.2, -.42), (4.4, -.46), (4.9, -.22), (5.25, .18), (5.8, .38), (6.6, .66), (7.4, .76), (9.0, .74), (9.24, .30), (9.42, -.46), (9.56, -.60), (9.80, -.52), (13.0, -.52), (13.35, -.20), (14.9, -.12), (15.2, -.06)], 'arc_R': [(0, 0.), (5.7, 0.), (6.4, .62), (7.3, 1.08), (9.0, 1.08), (9.3, 0.)],
    'h_L': [(0, -.06), (.8, -.06), (1.5, -.20), (2.2, -.40), (4.2, -.42), (4.9, -.36), (5.8, -.28), (6.5, -.20), (6.9, .06), (7.45, .72), (9.2, .60), (9.40, .20), (9.56, -.34), (9.70, .02), (9.86, -.26), (13.1, -.26), (13.4, -.16), (14.9, -.12), (15.2, -.06)], 'arc_L': [(0, 0.), (6.9, 0.), (7.5, 1.04), (9.0, 1.0), (9.3, 0.)],
    'roul_R': [(1.4, 0.), (2.4, -14.), (5.0, 8.), (6.8, 40.), (9.3, 96.), (9.7, 104.), (13.0, 104.), (14.9, 0.)], 'roul_L': [(1.4, 0.), (2.4, 12.), (5.0, -8.), (6.8, -34.), (9.3, -78.), (9.8, -88.), (13.0, -88.), (14.9, 0.)],
    'tient': [(0, 0.), (.62, 0.), (1.45, 1.), (14.4, 1.), (15.25, 0.)], 'suit_R': [(1.3, 1.), (9.30, 1.), (9.55, 0.), (13.0, 0.), (13.5, 1.), (14.9, 1.)], 'suit_L': [(1.3, 1.), (9.40, 1.), (9.70, 0.), (13.1, 0.), (13.6, 1.), (14.9, 1.)], 'el_R': [(9.2, 26.), (9.6, 12.), (9.9, 17.), (13.2, 17.)], 'el_L': [(9.3, 28.), (9.6, 40.), (9.9, 31.), (13.2, 31.)],
    'bras': [(0, 0.), (.60, 0.), (1.35, 1.), (9.66, 1.), (10.25, 0.), (12.55, 0.), (13.15, 1.), (14.5, 1.), (15.4, 0.)], 'reste_R': [(9.5, 0.), (9.80, 9.5), (10.15, 12.), (10.9, 16.2), (12.9, 16.2), (13.5, 11.), (14.0, 6.), (14.8, 0.)], 'reste_L': [(9.5, 0.), (9.90, 11.5), (10.7, 17.4), (13.0, 17.4), (13.6, 10.), (14.1, 5.), (14.95, 0.)], 'tend': [(0, 4.4), (1.4, 4.75), (2.4, 4.95), (4.5, 4.9), (7.0, 5.08), (12.6, 5.0), (14.0, 4.7), (15.4, 4.5)],
    # body. penche: how far he sits back against the blocks; lourd: bent over them, they do not want to come
    'penche': [(1.8, 0.), (3.6, .12), (5.0, .45), (6.6, .88), (7.6, 1.), (9.1, 1.05), (9.45, .3), (9.7, 0.)], 'lourd': [(0, 0.), (.9, .55), (1.6, .8), (2.4, .95), (3.4, .9), (4.6, .5), (6.0, 0.)], 'dans': [(.35, 0.), (1.5, 1.), (9.35, 1.), (9.90, 0.)],
    'bassin': [(0, GARDE['bassin']), (.55, (.10, .16, -.55)), (1.35, (-.20, .30, -.95)), (9.35, (.55, -.60, -.75)), (9.66, (.50, .30, -1.9)), (9.92, (.45, 1.10, -3.32)), (10.10, (.44, 1.12, -3.24)), (10.4, (.44, 1.10, -3.33)), (12.55, (.42, 1.08, -3.30)), (13.05, (.42, .75, -2.55)), (13.32, (.42, .72, -2.45)), (13.62, (.42, .92, -2.92)), (14.0, (.40, .70, -2.35)), (14.6, (.15, .25, -1.15)), (15.2, (.04, .08, -.66)), (16.0, GARDE['bassin'])],
    'bassinR': [(0, (3, 0, -5)), (1.35, (9, 0, -9)), (2.4, (10, 0, 10)), (4.6, (2, 0, 4)), (9.3, (0, 0, 6)), (9.92, (12, 0, -3)), (10.6, (7, 0, -5)), (12.5, (6, 0, -5)), (13.1, (20, 0, 2)), (13.62, (17, 0, -2)), (14.2, (18, 0, 0)), (15.2, (7, 0, -4)), (16.0, (3, 0, -5))],
    'dosR': [(0, (2, 0, 2)), (.6, (6, 0, 4)), (1.35, (14, 2, -30)), (1.65, (15, 2, -31)), (2.4, (13, -3, -6)), (3.4, (8, -2, -16)), (5.0, (0, 0, -10)), (7.0, (0, 0, 4)), (9.2, (0, 0, 12)), (9.60, (4, 0, 24)), (9.94, (22, 0, -6)), (10.2, (15, 0, -10)), (10.6, (12, 0, -9)), (12.3, (9, 0, -7)), (12.85, (30, 0, 0)), (13.25, (10, 2, -6)), (13.62, (27, 0, 3)), (13.9, (30, -2, 8)), (14.35, (8, 0, 5)), (15.2, (7, 0, 2)), (16.1, (2, 0, 2))],
    'couR': [(0, (4, 0, 2)), (1.4, (-6, 0, 16)), (2.4, (-8, 0, 14)), (5.0, (-4, 0, 10)), (7.6, (8, 0, 4)), (9.2, (10, 0, -6)), (9.7, (-12, 0, -8)), (9.98, (8, 0, 0)), (10.5, (9, 0, 0)), (11.2, (10, 3, -5)), (12.2, (-6, -2, 3)), (13.2, (-14, 0, 0)), (13.65, (8, 0, 0)), (14.3, (-10, 0, 0)), (16.0, (4, 0, 2))], 'teteR': [(0, (14, 0, 0)), (.7, (2, 0, -4)), (1.4, (-10, 0, 18)), (2.5, (-6, 0, 16)), (5.0, (0, 0, 14)), (7.4, (20, 0, 2)), (9.2, (26, 4, -12)), (9.7, (-14, 0, -10)), (10.02, (14, 3, 4)), (10.6, (18, 4, 2)), (11.3, (22, 6, -5)), (12.1, (-8, -4, 5)), (12.6, (-14, 0, 0)), (13.2, (-22, 0, 0)), (13.65, (16, 0, 0)), (14.3, (-14, 0, 0)), (15.2, (6, 0, 0)), (16.1, (14, 0, 0))],
    'hop_L': [(0, 0.), (.42, 0.), (.70, .55), (.92, .72), (1.10, .40), (1.22, -.05), (1.5, -.09), (9.3, -.10), (9.9, 0.), (16, 0.)], 'tilt_L': [(.40, 0.), (.70, 16.), (1.05, -10.), (1.22, 0.)], 'genou_L': [(0, .60), (1.5, .75), (9.4, .55), (9.92, .30), (14., .45), (16, .60)], 'genou_R': [(0, .60), (1.5, .60), (9.4, .55), (9.92, .22), (14., .45), (16, .60)],
    'main_L': [(0, GARDE['main_L']), (9.6, (4.2, -1.6, 4.6)), (10.0, (4.25, -.55, 2.35)), (10.35, (4.15, -.70, 1.95)), (12.4, (4.10, -.75, 2.05)), (13.0, (4.0, -.6, 2.9)), (14.6, (3.9, -2.2, 4.4)), (15.7, GARDE['main_L']), (16.3, GARDE['main_L'])], 'main_R': [(0, GARDE['main_R']), (9.6, (-3.6, -1.4, 4.6)), (10.0, (-3.55, -.45, 2.3)), (10.35, (-3.45, -.60, 1.90)), (12.4, (-3.40, -.65, 2.0)), (13.0, (-3.4, -.5, 2.9)), (14.6, (-3.6, -1.4, 4.5)), (15.7, GARDE['main_R']), (16.3, GARDE['main_R'])],
    'poing': [(0, 0.), (.9, .8), (9.6, .9), (10.2, -.15), (12.3, 0.), (12.9, .9), (14.8, .8), (15.9, 0.)], 'epaule': [(0, 0.), (1.4, 2.), (3.0, 8.), (7.0, 14.), (9.3, 16.), (9.95, -6.), (12.5, -8.), (13.2, 12.), (14.6, 6.), (15.8, 0.)]})
_t = [i / 240 for i in range(int(1.62 * 240), int(9.95 * 240))]; _a = [pchip(*zip(*Z_.d['tour']), t) for t in _t]; quand = lambda a: float(np.interp(a, _a, _t))      # second when the body has turned by so much
LACET_L = [(-99., 10.), (13., 10.)] + [x for a, b in APPUIS[1:] for x in ((a, a + .35 * (b - a)), (b, b - .35 * (b - a)))] + [(1080., 1090.), (1200., 1090.)]      # the left foot holds while the right one pushes, and turns, grinding, while the right one flies
BAS = dict(R=-88., L=94.)                                                        # azimuth, from where the creature looked at first, where each orbit is at its lowest: the block bites the ground there at every turn
def pied_droit(t, tour):
    """Right foot in the space that turns: azimuth, distance, height, yaw, tilt, toes."""
    mise = lambda k: (aP, rP, -20.) if k == 0 else (APPUIS[k][0] - 62, POSE_R, APPUIS[k][0] + 38)
    for k, (a, b) in enumerate(APPUIS):
        if tour <= b or t < 1.62:
            p, r, l = mise(k); u = 0 if k == 0 else lisse(tour, b - 26, b); return p - tour, r, 0., l - tour, (13 * lisse(tour, b - 30, b)) * (t > 1.62), 0.
        if k + 1 < len(APPUIS) and tour < APPUIS[k + 1][0]:
            c = APPUIS[k + 1][0]; s = (tour - b) / (c - b); p, r, l = mise(k); p2, r2, l2 = mise(k + 1); u = min(max((s - .05) / .85, 0), 1); g = lisse(u, 0, 1)      # it leaves and comes down straight: it is already still above the slab where it lands
            return p + (p2 - p) * g - tour, r + (r2 - r) * g - .55 * S(math.pi * u), 1.0 * S(math.pi * s ** .8), l + (l2 - l) * g - tour, pchip((0, .25, .75, 1), (13, 26, -6, 0), s), 0.
    return None
def trainer(P, k, t, tour, q, pe, racle, w, garde, couche=False):
    """Arms, chains and blocks of a body that turns: the blocks follow their orbits, the wrists are pulled out towards them. garde: share of the wrists of the guard; couche: the chain lies down to a block on the ground."""
    P['tenu'] = True; o = G.poser({**P, 'tour': None})
    for c in 'LR':
        s = cote(c); z = lambda n: k[n + '_' + c]; az = z('a'); ecart = (az + tour - BAS[c] + 180) % 360 - 180; arc = max(math.cos(rad(ecart * .75)), 0) ** 1.3; saute = .05 * racle * (S(tau * 2.7 * t + s) + S(tau * 6.1 * t)); h = z('h') - z('arc') * arc + saute; bx, by = autour(az, z('r')); R0 = rot(*GARDE['blocR_' + c]); w = min(max(k['tient'], 0.), 1.); ep = o['bras_' + c][0]; P['epaule_' + c] = (GARDE['epaule_' + c][0] + k['epaule'] + 3 * q, GARDE['epaule_' + c][1] - 4 * pe, 0); P['poing_' + c] = GARDE['poing_' + c] * (1 - abs(k['poing'])) + k['poing']; P['coude_' + c] = GARDE['coude_' + c]; m0 = V(k['main_' + c]) + (V(moulinet.garde['main_' + c]) - V(GARDE['main_' + c])) * garde; O_ = V((bx, by, h + 1.6)); R1 = R0; b = V(m0)
        for i in range(4):
            u = O_ - ep; W = ep + u.normalized() * min(k['tend'], u.length - 2.95); P['main_' + c] = tuple(m0.lerp(W, k['bras'])); b, _, _ = G.bouche(G.poser({**P, 'tour': None}), c); au = (b - O_).normalized(); el = rad(z('el')) if couche else 0.; sol = V((-S(rad(az)) * math.cos(el), math.cos(rad(az)) * math.cos(el), S(el))); d = sol.lerp(au, z('suit')).normalized(); X = V((0, 0, 1)).cross(d).normalized()
            R1 = Matrix((X, d.cross(X), d)).transposed() @ Rz(z('roul')); R1 = R0.to_quaternion().slerp(R1.to_quaternion() if R0.to_quaternion().dot(R1.to_quaternion()) > 0 else -R1.to_quaternion(), w).to_matrix(); dec = V((d.x, d.y, 0)) * 1.15 * w; O_ = V((bx + dec[0], by + dec[1], h - bas(c, R1)))
        P['bloc_' + c] = tuple(O_); P['blocM_' + c] = R1; A_ = [O_ + R1 @ (V(q_) + V((0, 0, .12))) for q_ in ANCRES]; mi = (A_[0] + A_[1]) / 2; h_ = (A_[0] - A_[1]).length / 2; P['sort_' + c] = min(max(((b - mi).length - G.L_ANNEAU - math.sqrt(G.L_BRIDE ** 2 - h_ * h_) + .03) / G.PAS, (max((b - q_).length for q_ in A_) - G.L_ANNEAU - G.L_BRIDE + .03) / G.PAS, z('reste'), 0.), 22.)
    return P
def arme(t):
    """The keys of the whirl were written without a wait. Here he stops, coiled, for TIENT seconds: time enough to see it and to run. Gives the second of the keys."""
    return t if t <= 1.30 else t - TIENT if t >= 1.75 + TIENT else pchip((1.0, 1.30, 1.50, 1.36 + TIENT, 1.52 + TIENT, 1.75 + TIENT, 2.2 + TIENT), (1.0, 1.30, 1.42, 1.50, 1.58, 1.75, 2.2), t)
def moulinet(t):
    """While he holds, his two chains are tight and he shakes more and more; just before he lets go he sinks a little deeper."""
    P = moulinet_(arme(t)); w = lisse(t, 1.35, 1.75) * (1 - lisse(t, 1.35 + TIENT, 1.62 + TIENT)); u = lisse(t, 1.4, 1.5 + TIENT) * w; f = (S(tau * 6.1 * t) * .6 + S(tau * 9.3 * t + 1) * .4) * u
    P['bassin'] = plus(dict(z=P['bassin']), z=(.03 * f, 0, -.22 * u))['z']; P['bassinR'] = plus(dict(z=P['bassinR']), z=(0, .5 * f, -5 * u))['z']; P['dosR'] = plus(dict(z=P['dosR']), z=(5 * u + .9 * f, .7 * f, -11 * u))['z']; P['teteR'] = plus(dict(z=P['teteR']), z=(-5 * u, 1.5 * f, 14 * u))['z']; return P
def moulinet_(t):
    if not hasattr(moulinet, 'garde'): moulinet.garde = place(dict(GARDE))        # the wrists of the guard once its chains have pulled them, as in the other clips
    k = Z_(t); P = {**G.NEUTRE, **GARDE}; tour = k['tour']; P['tour'] = (tour, *AXE); w = k['dans']; pe, lo = k['penche'], k['lourd']; ds = max([0.] + [lisse(tour, a - 14, a + 12) * (1 - lisse(tour, b - 16, b + 16)) for a, b in APPUIS[1:]]) if t > 1.62 else 0.; f = S(tau * 3.1 * t) * .6 + S(tau * 5.3 * t + 1) * .4; racle = lisse(t, 1.8, 2.4) * (1 - lisse(t, 4.4, 5.2)); q = S(tau * (t - 10.2) / 1.25) * lisse(t, 10.1, 10.6) * (1 - lisse(t, 12.2, 12.6))
    libre_ = lisse(t, 1.62, 2.5) * w; dedans = (.62 - .42 * ds, -1.02 + .30 * ds - .55 * pe, -.60 - .34 * ds - .16 * lo)      # over the foot that turns while the other one flies, lower and between the two when both push
    P['bassin'] = tuple(a * (1 - libre_) + b * libre_ for a, b in zip(k['bassin'], dedans)); P['bassinR'] = plus(dict(z=k['bassinR']), z=(-15 * pe * w, 2.5 * (1 - 2 * ds) * libre_, 0))['z']; P['dosR'] = plus(dict(z=k['dosR']), z=((-34 * pe + 15 * lo) * w + .7 * f * racle - 3 * q, 3.5 * ds * libre_, 0))['z']; P['couR'] = k['couR']; P['teteR'] = plus(dict(z=k['teteR']), z=(2.5 * q, 1.2 * f * racle, 0))['z']
    # feet
    la = pchip(*zip(*LACET_L), tour) - tour; P['pied_L'] = (*GARDE['pied_L'][:2], k['hop_L'] + relev(k['tilt_L'])); P['piedR_L'] = (k['tilt_L'] + 7 * libre_ * (1 - ds), 0, la if t > 1.62 else 10 - tour * lisse(t, .3, .5)); P['orteil_L'] = 7 * libre_ * (1 - ds); P['genou_L'], P['genou_R'] = k['genou_L'], k['genou_R']; e = pied_droit(t, tour) if t < GENOU_M else None; b0 = (J['patte_R'].x, J['patte_R'].y - 1.0); fin = (.25, 4.55, 0.)
    if e: x, y = autour(e[0], e[1]); P['pied_R'] = (x - b0[0], y - b0[1], e[2]); P['piedR_R'] = (e[4], 0, -e[3]); P['orteil_R'] = max(e[4], 0) * (e[2] < .02)
    else:                                                                         # thrown behind him, on its toes; it comes back under him when he gets up
        t0 = quand(APPUIS[-1][1]); a = pied_droit(t0, APPUIS[-1][1]); x, y = autour(a[0], a[1]); s = lisse(t, t0, GENOU_M - .10); g = lisse(t, 14.12, 14.86); de = (x - b0[0], y - b0[1]); z = [(u + (v - u) * s) * (1 - g) + r * g for u, v, r in zip(de, fin, GARDE['pied_R'])]; P['pied_R'] = (*z, .55 * S(math.pi * s) + 1.05 * S(math.pi * lisse(t, 13.98, 15.02))); ti = (13 + 53 * s) * (1 - g); P['piedR_R'] = (ti, 0, (-a[3] * (1 - s) + 4 * s) * (1 - g) + 20 * g); P['orteil_R'] = min(ti, 52) * (1 - lisse(g, .05, .7))
    # arms, chains, blocks
    P['vmax'] = 60. if t < 9.45 else 12.; return trainer(P, k, t, tour, q, pe, racle, w, 1 if t < 9 else lisse(t, 14.6, 15.7), 9.2 < t < 13.6)
def coeur_moulinet(t): h = lisse(t, .5, 2.2) * (1 - lisse(t, 9.3 + TIENT, 10.6 + TIENT)); return battement(t, MOULINET / 6) + .13 * h + .10 * h * S(tau * 3 * t)

# ------------------------------------------------------------ Volte: for the one who stays behind him. His head looks back first, he coils, then turns about on his left foot: the left block ploughs the ground behind him. He ends with his face to the other side
# The clip is written in the space of the body, see simuler: the game turns him, by the same numbers (VOLTE_TOUR). Works like the whirl, half a turn of it
VOLTE = 4.2; PART, POSE_V = 16., 160.                                            # turn of the body when the right foot leaves, when it comes down again
VOLTE_TOUR = [(0, 0.), (.45, 2.), (.95, -15.), (1.12, -17.), (1.42, 4.), (1.70, 50.), (2.02, 112.), (2.32, 158.), (2.62, 181.), (2.85, 185.), (3.20, 180.), (4.2, 180.)]
V_ = Pistes({
    'tour': VOLTE_TOUR, 'a_L': [(0, aL), (.50, aL), (1.0, 100.), (1.20, 98.), (1.65, 66.), (2.02, 64.), (2.35, 84.), (2.62, 104.), (2.95, 92.), (3.45, aL)], 'r_L': [(0, rL), (.50, rL), (1.0, 4.35), (1.45, 4.6), (2.1, 5.0), (2.5, 5.1), (2.9, 4.6), (3.45, rL)], 'a_R': [(0, aR), (.50, aR), (1.05, -92.), (1.60, -114.), (2.10, -112.), (2.50, -92.), (2.80, -88.), (3.45, aR)], 'r_R': [(0, rR), (.50, rR), (1.05, 6.0), (1.7, 5.7), (2.4, 5.9), (2.9, 6.4), (3.45, rR)],
    'h_L': [(0, -.06), (.55, -.06), (1.0, .10), (1.35, -.22), (2.45, -.34), (2.75, -.20), (3.4, -.06)], 'h_R': [(0, -.06), (.55, -.06), (1.05, -.02), (1.45, -.20), (2.45, -.28), (2.8, -.16), (3.4, -.06)], 'arc_L': [(0, 0.), (1., 0.)], 'arc_R': [(0, 0.), (1., 0.)], 'roul_L': [(.9, 0.), (1.7, 16.), (2.5, -10.), (3.3, 0.)], 'roul_R': [(.9, 0.), (1.7, -14.), (2.5, 8.), (3.3, 0.)],
    'tient': [(0, 0.), (.45, 0.), (1.0, 1.), (2.75, 1.), (3.45, 0.)], 'suit_R': [(0, 1.), (1., 1.)], 'suit_L': [(0, 1.), (1., 1.)], 'el_R': [(0, 0.), (1., 0.)], 'el_L': [(0, 0.), (1., 0.)], 'bras': [(0, 0.), (.40, 0.), (1.0, 1.), (2.65, 1.), (3.55, 0.)], 'reste_R': [(0, 0.), (1., 0.)], 'reste_L': [(0, 0.), (1., 0.)], 'tend': [(0, 4.4), (1.0, 4.6), (1.8, 5.0), (2.5, 5.0), (3.4, 4.5)],
    'bassin': [(0, GARDE['bassin']), (.45, (-.04, .22, -.80)), (.95, (-.26, .34, -1.12)), (1.15, (-.26, .30, -1.15)), (1.45, (.12, -.35, -.95)), (1.80, (.50, -.85, -.72)), (2.20, (.50, -.80, -.80)), (2.62, (.14, -.12, -1.42)), (2.80, (.10, -.02, -1.50)), (3.25, (.02, .16, -.82)), (4.0, GARDE['bassin'])],
    'bassinR': [(0, (3, 0, -5)), (.45, (8, 0, -5)), (.95, (13, 0, -12)), (1.45, (8, 0, 10)), (2.0, (4, 0, 10)), (2.62, (15, 0, -4)), (2.82, (18, 0, -8)), (3.3, (8, 0, -6)), (4.0, (3, 0, -5))], 'dosR': [(0, (2, 0, 2)), (.42, (12, 0, 14)), (.95, (18, 2, -26)), (1.15, (18, 2, -27)), (1.45, (14, -3, -6)), (1.85, (4, -2, 18)), (2.25, (6, 0, 26)), (2.62, (30, 0, 14)), (2.82, (34, 0, 4)), (3.3, (14, 0, -4)), (4.0, (2, 0, 2))],
    'couR': [(0, (4, 0, 2)), (.34, (0, 0, 22)), (.95, (-4, 0, 30)), (1.45, (-4, 0, 24)), (2.1, (0, 0, 12)), (2.66, (-6, 0, 0)), (2.95, (8, 0, 0)), (4.0, (4, 0, 2))], 'teteR': [(0, (14, 0, 0)), (.30, (6, 0, 34)), (.95, (2, 4, 48)), (1.45, (0, 4, 38)), (2.1, (6, 0, 16)), (2.66, (-14, 0, 0)), (2.95, (16, 0, 0)), (3.4, (-4, 0, 0)), (4.1, (14, 0, 0))],
    'main_L': [(0, GARDE['main_L']), (1., GARDE['main_L'])], 'main_R': [(0, GARDE['main_R']), (1., GARDE['main_R'])], 'poing': [(0, 0.), (.6, .8), (2.8, .9), (3.8, 0.)], 'epaule': [(0, 0.), (1.0, 4.), (2.0, 12.), (2.9, -4.), (3.8, 0.)]})
def volte(t):
    if not hasattr(moulinet, 'garde'): moulinet.garde = place(dict(GARDE))
    k = V_(t); P = {**G.NEUTRE, **GARDE}; tour = k['tour']; P['tour'] = (tour, *AXE); vol = lisse(tour, PART, 40.) * (1 - lisse(tour, 140., POSE_V)) if t > 1.2 else 0.; f = S(tau * 3.1 * t) * .6 + S(tau * 5.3 * t + 1) * .4; racle = lisse(t, 1.35, 1.7) * (1 - lisse(t, 2.4, 2.8))
    for n in ('bassin', 'bassinR', 'couR', 'teteR'): P[n] = k[n]
    P['dosR'] = plus(dict(z=k['dosR']), z=(.8 * f * racle, 0, 0))['z']; la = pchip((-99., PART, 48., 146., 180., 999.), (10., 10., 46., 170., 190., 190.), tour) - tour; P['piedR_L'] = (7 * vol, 0, la); P['orteil_L'] = 7 * vol; P['genou_L'] = .60 + .1 * vol
    # right foot: it pushes, flies round behind him, comes down where the guard wants it
    s = min(max((tour - PART) / (POSE_V - PART), 0), 1) if t > 1.2 else 0.; g = lisse(s, .04, .92); x, y = autour(aP + 180 * g - tour, rP - .45 * S(math.pi * s)); b0 = (J['patte_R'].x, J['patte_R'].y - 1.0); ti = 13 * lisse(tour, -6, PART) * (t > 1.2) if s <= 0 else pchip((0, .25, .75, 1), (13, 26, -6, 0), s); h = 1.05 * S(math.pi * s ** .8); P['pied_R'] = (x - b0[0], y - b0[1], h); P['piedR_R'] = (ti, 0, 20 - (180 * g - tour)); P['orteil_R'] = max(ti, 0) * (h < .02)
    P['vmax'] = 60. if t < 2.9 else 14.; return trainer(P, k, t, tour, 0., 0., racle, lisse(t, .4, 1.0) * (1 - lisse(t, 2.75, 3.4)), 1.)
def coeur_volte(t): h = lisse(t, .2, .9) * (1 - lisse(t, 2.4, 3.4)); return battement(t, VOLTE / 2) + .13 * h + .10 * h * S(tau * 3 * t)

# ------------------------------------------------------------ Assise: he looks over his shoulder, stands up tall, and lets himself drop on his seat. His heels come down after him. Then he sits there, dazed, and hauls himself up by his chains
ASSISE = 7.2; SIEGE = 2.00; TALONS = 2.20                                        # second when he hits the ground; when his heels do
A2_ = Pistes({
    'bassin': [(0, GARDE['bassin']), (.40, (.02, -.12, -1.00)), (.80, (.0, .10, -.30)), (1.05, (.0, .80, -.55)), (1.30, (.0, 1.50, -1.11)), (1.55, (.0, 2.30, -2.28)), (1.75, (.0, 2.90, -3.65)), (1.90, (.0, 3.25, -4.94)), (2.00, (.0, 3.42, -5.80)), (2.13, (.0, 3.50, -5.56)), (2.27, (.0, 3.50, -5.84)), (2.37, (.0, 3.50, -5.77)), (2.50, (.0, 3.50, -5.82)), (4.10, (.0, 3.50, -5.82)), (4.35, (.0, 3.55, -5.70)), (4.72, (.0, 2.75, -5.05)), (5.05, (.0, 1.75, -3.75)), (5.40, (.02, .80, -2.55)), (5.80, (.05, .12, -1.55)), (6.25, (.10, .12, -.80)), (7.0, GARDE['bassin'])],
    'bassinR': [(0, (3, 0, -5)), (.40, (13, 0, 0)), (.80, (-5, 0, 0)), (1.30, (16, 0, 0)), (1.75, (10, 0, 0)), (2.00, (-8, 0, 0)), (2.15, (-14, 0, 0)), (2.50, (-8, 0, 0)), (4.10, (-6, 0, 0)), (4.35, (-10, 0, 0)), (4.72, (26, 0, 0)), (5.05, (36, 0, 0)), (5.40, (30, 0, 0)), (5.90, (16, 0, 0)), (7.0, (3, 0, -5))], 'dosR': [(0, (2, 0, 2)), (.40, (22, 0, 8)), (.80, (-16, 0, 8)), (1.30, (8, 0, 0)), (1.75, (18, 0, 0)), (2.00, (6, 0, 0)), (2.15, (30, 0, 0)), (2.38, (8, 0, 0)), (2.65, (25, 0, 0)), (3.9, (22, 0, 0)), (4.35, (-6, 0, 0)), (4.72, (16, 0, 0)), (5.15, (22, 0, 0)), (5.60, (18, 0, 0)), (6.1, (8, 0, 0)), (7.0, (2, 0, 2))],
    'couR': [(0, (4, 0, 2)), (.32, (0, 0, 24)), (.80, (-8, 0, 26)), (1.30, (-6, 0, 8)), (2.00, (-10, 0, 0)), (2.17, (18, 0, 0)), (2.45, (4, 0, 0)), (3.0, (12, 0, -6)), (3.35, (10, 0, 8)), (3.65, (8, 0, -5)), (4.35, (-10, 0, 0)), (4.80, (8, 0, 0)), (5.8, (-6, 0, 0)), (7.0, (4, 0, 2))], 'teteR': [(0, (14, 0, 0)), (.28, (6, 0, 36)), (.80, (-6, 0, 42)), (1.30, (4, 0, 10)), (2.00, (-14, 0, 0)), (2.18, (30, 0, 0)), (2.45, (12, 4, 0)), (2.85, (22, 0, -14)), (3.10, (18, 0, 16)), (3.35, (18, 0, -13)), (3.60, (16, 0, 8)), (4.35, (-16, 0, 0)), (4.80, (12, 0, 0)), (5.8, (-8, 0, 0)), (7.0, (14, 0, 0))],
    'pied_L': [(0, GARDE['pied_L']), (1.50, GARDE['pied_L']), (1.72, (.55, -1.30, .55)), (1.98, (.62, -2.00, 1.05)), (2.10, (.62, -2.10, .60)), (2.20, (.62, -2.12, 0.)), (4.12, (.62, -2.12, 0.)), (4.30, (.58, -1.55, .28)), (4.50, (.50, -.85, 0.)), (7.2, GARDE['pied_L'])], 'pied_R': [(0, GARDE['pied_R']), (1.36, GARDE['pied_R']), (1.62, (-.50, -.10, .60)), (1.94, (-.58, -1.30, .95)), (2.08, (-.60, -1.42, .55)), (2.17, (-.60, -1.45, 0.)), (4.28, (-.60, -1.45, 0.)), (4.46, (-.55, -1.15, .24)), (4.64, (-.50, -.75, 0.)), (5.95, (-.50, -.75, 0.)), (6.20, (-.48, .05, .45)), (6.45, GARDE['pied_R']), (7.2, GARDE['pied_R'])],
    'tilt_L': [(1.40, 0.), (1.60, 16.), (1.90, -26.), (2.10, -34.), (2.20, -24.), (2.34, -30.), (3.9, -28.), (4.30, -10.), (4.52, 0.)], 'tilt_R': [(1.25, 0.), (1.46, 18.), (1.80, -22.), (2.06, -30.), (2.17, -18.), (2.32, -24.), (4.1, -22.), (4.44, -8.), (4.66, 0.), (5.80, 0.), (6.02, 14.), (6.34, -6.), (6.47, 0.)], 'genou': [(0, .60), (1.4, .8), (2.1, .55), (4.3, .7), (5.2, .9), (6.6, .60)],
    'main_L': [(0, GARDE['main_L']), (.40, (3.80, -2.70, 4.30)), (.62, (4.00, -2.40, 5.60)), (.80, (4.05, -2.10, 6.35)), (1.30, (4.05, -.70, 6.20)), (1.75, (4.05, .95, 4.70)), (2.00, (3.85, 1.75, 2.90)), (2.16, (3.70, 1.95, 1.05)), (2.40, (3.70, 1.95, 1.10)), (4.10, (3.70, 1.90, 1.10)), (4.45, (3.55, .60, 2.10)), (4.80, (3.45, -.90, 2.90)), (5.20, (3.50, -1.90, 3.40)), (5.70, (3.60, -2.40, 4.30)), (6.6, GARDE['main_L']), (7.2, GARDE['main_L'])], 'main_R': [(0, GARDE['main_R']), (.40, (-3.90, -1.50, 4.30)), (.62, (-4.05, -1.30, 5.60)), (.80, (-4.10, -1.00, 6.35)), (1.30, (-4.10, .10, 6.15)), (1.75, (-4.05, 1.35, 4.60)), (2.00, (-3.85, 1.95, 2.85)), (2.19, (-3.70, 2.10, 1.05)), (2.42, (-3.70, 2.10, 1.10)), (4.10, (-3.70, 2.05, 1.10)), (4.45, (-3.40, 1.00, 2.10)), (4.80, (-3.20, -.20, 2.95)), (5.20, (-3.60, -.90, 3.40)), (5.70, (-3.75, -1.25, 4.30)), (6.6, GARDE['main_R']), (7.2, GARDE['main_R'])],
    'poing': [(0, 0.), (.7, .5), (1.6, -.4), (2.1, -.2), (4.1, .0), (4.45, .9), (5.9, .8), (6.9, 0.)], 'plat': [(1.6, 0.), (2.05, 1.), (4.05, 1.), (4.35, 0.)], 'epaule': [(0, 0.), (.8, 12.), (1.4, 16.), (2.0, 6.), (2.18, 16.), (2.5, 8.), (4.1, 8.), (4.8, 14.), (6.4, 0.)], 'avance': [(0, 0.), (.4, 8.), (.8, -8.), (2.0, 0.), (4.1, 0.), (4.8, 18.), (5.6, 12.), (6.6, 0.)]})
def assise(t):
    if not hasattr(moulinet, 'garde'): moulinet.garde = place(dict(GARDE))
    g_ = moulinet.garde; k = A2_(t); P = {**G.NEUTRE, **GARDE}; q = S(tau * (t - 2.6) / 1.25) * lisse(t, 2.5, 2.9) * (1 - lisse(t, 3.9, 4.2)); f = (S(tau * 5.3 * t) * .6 + S(tau * 7.9 * t + 1) * .4) * lisse(t, 4.35, 4.7) * (1 - lisse(t, 5.3, 5.8)); fin = 1 - lisse(t, .1, .5) * (1 - lisse(t, 5.9, 6.9))
    P['bassin'] = plus(dict(z=k['bassin']), z=(.02 * f, 0, .02 * q))['z']; P['bassinR'] = k['bassinR']; P['dosR'] = plus(dict(z=k['dosR']), z=(-3 * q + .8 * f, 0, 0))['z']; P['couR'] = k['couR']; P['teteR'] = plus(dict(z=k['teteR']), z=(2 * q + f, 0, 0))['z']
    for c, la in (('L', 10), ('R', 20)): x, y, h = k['pied_' + c]; ti = k['tilt_' + c]; P['pied_' + c] = (x, y, h + relev(ti)); P['piedR_' + c] = (ti, 0, la); P['orteil_' + c] = max(ti, 0) * (h < .02); P['genou_' + c] = k['genou']
    P['tenu'] = True; P['vmax'] = 24.
    for c in 'LR':
        P['epaule_' + c] = (GARDE['epaule_' + c][0] + k['epaule'] + 3 * q, GARDE['epaule_' + c][1] + k['avance'], 0); P['poing_' + c] = GARDE['poing_' + c] * fin + k['poing']; P['mainR_' + c] = tuple(a * fin + b for a, b in zip(GARDE['mainR_' + c], (-55 * k['plat'], 0, 0))); P['coude_' + c] = tuple(a + b for a, b in zip(GARDE['coude_' + c], (.7 * k['plat'], .3 * k['plat'], 0))); P['main_' + c] = tuple(V(k['main_' + c]) + (V(g_['main_' + c]) - V(GARDE['main_' + c])) * fin); P['suit_' + c] = 0.
        R0 = rot(*GARDE['blocR_' + c]); x, y, h = GARDE['bloc_' + c]; O_ = V((x, y, h - bas(c, R0))); P['bloc_' + c] = tuple(O_); P['blocM_' + c] = R0; A_ = [O_ + R0 @ (V(q_) + V((0, 0, .12))) for q_ in ANCRES]; b = G.bouche(G.poser({**P, 'tour': None}), c)[0]; P['sort_' + c] = min(tendre(A_, b, 1.5 * k['plat']), 22.)
    return P
def coeur_assise(t): h = lisse(t, .2, 1.) * (1 - lisse(t, 2.0, 2.3)); return battement(t, ASSISE / 4) + .14 * h + .10 * h * S(tau * 3 * t) - .10 * lisse(t, 2.0, 2.3) * (1 - lisse(t, 3.8, 4.8))

# ------------------------------------------------------------ Fleau: a block whirled over his head, thrown straight ahead, fifteen metres away. It sticks there; he hangs on to the chain, hauls it back with both hands, turning to his right: chain and block sweep that whole side
FLEAU = 13.6; JET, PLANTE, ARRACHE = 4.50, 5.22, 9.0; TAPE = 3.02                  # seconds: the block leaves the circle, lands, comes free; his left foot comes down and opens the line of the throw
PLANT = (.0, -16.8, -1.05); ORDRE = dict(R=(-1.5, -.8, 12.25, .70))                # where the block sticks: x, y, its lowest point; middle and radius of the small circle of the wrist
F_ = Pistes({
    # block on its chain: azimuth from his front, height above the horizontal, links out
    'a': [(.75, -100.), (1.25, -122.), (1.62, -118.), (2.0, -72.), (2.4, 5.), (2.8, 105.), (3.2, 220.), (3.55, 330.), (3.9, 445.), (4.2, 548.), (4.50, 655.)], 'el': [(.75, -78.), (1.2, -62.), (1.6, -46.), (2.0, -30.), (2.5, -15.), (3.1, -6.), (4.4, 1.)], 'file': [(.75, 0.), (1.5, 1.6), (2.4, 4.), (4.4, 5.2)], 'leve': [(.70, 0.), (1.25, 1.)], 'cercle': [(1.55, 0.), (2.15, 1.), (4.32, 1.), (4.50, 0.)],
    'bloc': [(9.0, PLANT), (9.16, (-.10, -16.6, -.92)), (9.42, (-1.1, -15.2, -.66)), (9.72, (-3.4, -12.5, -.55)), (10.06, (-6.1, -8.9, -.42)), (10.40, (-7.7, -5.7, -.40)), (10.74, (-7.5, -3.1, -.30)), (11.08, (-6.4, -1.45, -.20)), (11.4, (-5.45, -.75, -.10)), (11.7, GARDE['bloc_R'])], 'couche': [(10.55, 0.), (11.5, 1.)], 'elb': [(9.0, 34.), (9.6, 22.), (11.5, 18.)], 'suit': [(9.05, 0.), (9.7, 1.)],
    'tire': [(5.22, 0.), (5.95, 0.), (6.20, .80), (6.42, .45), (6.56, 0.), (6.70, 0.), (6.98, 1.0), (7.20, .6), (7.44, .05), (8.25, .15), (8.75, .45), (9.0, .62), (9.2, .15), (9.5, 0.)],
    'bassin': [(0, GARDE['bassin']), (.45, (-.18, .14, -.82)), (1.1, (.18, .22, -.40)), (1.6, (.15, .12, -.25)), (2.6, (.10, .05, -.30)), (3.02, (.12, -.42, -.62)), (3.3, (.12, -.55, -.62)), (4.25, (.08, -.35, -.48)), (4.55, (.04, -.95, -.80)), (4.85, (.0, -1.25, -1.40)), (5.35, (-.02, -.65, -1.72)), (5.9, (-.04, -.30, -1.60)), (7.25, (-.08, -.35, -1.66)), (8.15, (-.08, -.95, -2.0)), (8.95, (-.14, -.95, -2.1)), (9.3, (-.28, -.30, -1.75)), (9.9, (-.35, .25, -1.30)), (10.7, (-.25, .30, -.95)), (11.6, (-.05, .20, -.80)), (12.8, GARDE['bassin'])],
    'bassinR': [(0, (3, 0, -5)), (.45, (9, 2, -16)), (1.1, (2, 4, -20)), (1.9, (0, 0, -8)), (3.0, (2, 0, -4)), (4.3, (-4, 0, -12)), (4.6, (8, 0, 4)), (4.95, (18, 0, 10)), (5.6, (17, 0, 6)), (7.3, (15, 0, 2)), (8.4, (9, 0, 8)), (8.95, (7, 0, -2)), (9.5, (5, 0, -22)), (10.2, (6, 0, -34)), (11.0, (7, 0, -24)), (12.8, (3, 0, -5))],
    'dosR': [(0, (2, 0, 2)), (.45, (17, 4, -15)), (1.1, (-2, 8, -27)), (1.8, (-8, 2, -12)), (3.0, (-4, 0, -4)), (4.25, (-14, 0, -16)), (4.55, (4, 0, 4)), (4.82, (30, -2, 14)), (5.25, (25, -2, 14)), (5.9, (17, 0, 14)), (7.2, (17, 0, 12)), (8.15, (27, 0, -8)), (8.95, (23, 0, -14)), (9.4, (12, 2, -26)), (10.1, (8, 4, -36)), (10.9, (16, 2, -26)), (11.6, (13, 0, -10)), (12.8, (2, 0, 2))],
    'couR': [(0, (4, 0, 2)), (.5, (4, 0, -6)), (1.4, (2, 0, 12)), (3.0, (6, 0, 6)), (4.3, (10, 0, 10)), (4.85, (-10, 0, -6)), (5.4, (4, 0, -2)), (6.2, (6, 2, 0)), (7.8, (-6, 0, 2)), (8.4, (-10, 0, 2)), (9.0, (-10, 0, 0)), (10.2, (-4, 0, -4)), (11.2, (8, 0, 4)), (12.8, (4, 0, 2))], 'teteR': [(0, (14, 0, 0)), (.5, (12, 0, -14)), (1.4, (6, -4, 16)), (2.9, (18, 0, 6)), (4.3, (22, 0, 12)), (4.85, (-18, 0, -8)), (5.45, (6, 3, -2)), (6.1, (14, 4, 2)), (6.8, (16, -3, -3)), (7.7, (-8, 0, -4)), (8.2, (-14, 0, -14)), (9.0, (-14, 0, -16)), (9.4, (-8, 0, -18)), (10.2, (2, 0, -10)), (11.2, (20, 3, 4)), (12.8, (14, 0, 0))],
    'pied_L': [(0, GARDE['pied_L']), (2.30, GARDE['pied_L']), (2.52, (.52, -1.10, .75)), (2.76, (.62, -1.90, 1.25)), (2.92, (.68, -2.32, .75)), (3.02, (.70, -2.42, -.05)), (3.3, (.70, -2.42, -.04)), (11.1, (.70, -2.42, 0.)), (11.32, (.66, -2.15, .40)), (11.60, (.56, -1.30, .52)), (11.86, (.50, -.88, .10)), (11.95, GARDE['pied_L'])], 'tilt_L': [(2.30, 0.), (2.52, 18.), (2.86, -14.), (3.02, 0.), (11.1, 0.), (11.32, 14.), (11.75, -8.), (11.95, 0.)], 'tilt_R': [(4.35, 0.), (4.7, 22.), (5.1, 34.), (5.9, 28.), (7.9, 30.), (8.6, 12.), (9.1, 0.)],
    'genou_L': [(0, .60), (3.0, .45), (5.2, .55), (9.5, .7), (12, .60)], 'genou_R': [(0, .60), (5.2, .30), (9.0, .55), (12, .60)],
    'main_R': [(0, GARDE['main_R']), (.40, (-3.80, -1.40, 4.70)), (.85, (-3.80, -.35, 5.6)), (1.25, (-3.55, .45, 7.8)), (1.65, (-2.75, .25, 10.6)), (2.0, (-1.9, -.4, 12.0)), (4.36, (-1.9, -.5, 12.1)), (4.55, (-1.55, -3.3, 11.4)), (4.70, (-1.25, -5.35, 8.6)), (4.92, (-1.0, -6.15, 5.2)), (5.25, (-.85, -5.60, 3.5)), (5.8, (-.80, -5.10, 3.35)), (8.3, (-.75, -5.05, 3.25)), (9.0, (-.95, -4.70, 3.2)), (9.30, (-1.9, -4.0, 3.4)), (9.75, (-3.5, -2.5, 3.8)), (10.2, (-4.35, -1.25, 4.2)), (10.9, (-4.15, -1.0, 4.75)), (11.9, GARDE['main_R']), (12.8, GARDE['main_R'])],
    'coude_R': [(0, GARDE['coude_R']), (1.2, (1.0, .5, .3)), (2.0, (1.3, .3, .3)), (4.4, (1.2, .3, .4)), (4.95, (.25, .3, 1.)), (9.0, (.35, .3, .8)), (10.4, (.6, .4, .2)), (12, GARDE['coude_R'])], 'epaule_R': [(0, (0, -2, 0)), (.45, (-6, 6, 0)), (1.3, (14, -10, 0)), (2.0, (26, -6, 0)), (4.4, (26, -6, 0)), (4.75, (6, 22, 0)), (5.3, (-4, 24, 0)), (9.0, (-3, 22, 0)), (10.2, (2, -10, 0)), (12.5, (0, -2, 0))], 'mainR_R': [(0, GARDE['mainR_R']), (.9, (-6, 0, 6)), (2.0, (-30, 0, 6)), (4.4, (-34, 0, 6)), (4.8, (20, 0, 6)), (5.4, (4, 0, 6)), (10.0, (0, 0, 6)), (12, GARDE['mainR_R'])], 'poing_R': [(0, .28), (.30, .95), (11.3, 1.), (12.6, .28)],
    'main_L': [(0, GARDE['main_L']), (.5, (3.6, -2.4, 4.7)), (1.15, (2.95, -1.9, 5.3)), (1.6, (3.1, -1.8, 5.5)), (2.6, (3.30, -1.55, 5.5)), (4.3, (3.9, -1.7, 6.1)), (4.75, (4.0, -1.9, 5.0)), (5.3, (3.15, -3.6, 4.0)), (6.3, (3.2, -3.5, 3.9)), (7.20, (3.2, -4.4, 3.5)), (9.60, (.2, -4.8, 4.0)), (10.6, (1.3, -3.6, 4.2)), (11.1, (2.7, -2.5, 4.5)), (12.0, GARDE['main_L'])], 'serre': [(7.20, 0.), (8.26, 1.), (9.48, 1.), (10.98, 0.)], 'coude_L': [(0, GARDE['coude_L']), (3.0, (.8, .5, .4)), (5.3, (.7, .3, .4)), (8.0, (1.5, .1, .6)), (9.8, (1.2, .1, .7)), (11.5, GARDE['coude_L'])], 'epaule_L': [(0, (0, 3, 0)), (2.5, (8, -8, 0)), (4.3, (8, -10, 0)), (5.0, (-4, 12, 0)), (7.4, (-2, 12, 0)), (8.1, (0, 24, 0)), (9.7, (0, 26, 0)), (11.0, (0, 6, 0)), (12.5, (0, 3, 0))], 'poing_L': [(0, .18), (1.0, .6), (4.3, .7), (5.2, -.2), (7.2, -.45), (8.02, -.30), (8.28, 1.), (9.56, 1.), (9.80, -.1), (12., .18)], 'mainR_L': [(0, GARDE['mainR_L']), (7.3, (10, 0, 0)), (8.05, (0, 0, -20.)), (9.7, (0, 0, -20.)), (10.6, GARDE['mainR_L'])]})
def vers(d, roule=0.):
    """Tilt of a block whose top looks along d."""
    d = d.normalized(); X = V((0, 0, 1)).cross(d).normalized(); return Matrix((X, d.cross(X), d)).transposed() @ Rz(roule)
def paume(o, c):
    """Middle of what the closed hand holds, and the way a bar goes through it, from the little finger to the thumb."""
    K = [o[f'd{i}0_{c}'][0] for i in range(4)]; B = [o[f'd{i}2_{c}'][0] for i in range(4)]; return (sum(K, V()) + sum(B, V())) / 8, (K[0] - K[3]).normalized()
def tendre(A_, b, au_moins=0.):
    """Links that must be out for a tight chain between the iron and the two lugs."""
    mi = (A_[0] + A_[1]) / 2; h_ = (A_[0] - A_[1]).length / 2; return max(((b - mi).length - G.L_ANNEAU - math.sqrt(G.L_BRIDE ** 2 - h_ * h_) + .03) / G.PAS, au_moins)
def fleau(t):
    if not hasattr(moulinet, 'garde'): moulinet.garde = place(dict(GARDE))
    g_ = moulinet.garde; k = F_(t); P = {**G.NEUTRE, **GARDE}; e = lisse(t, 1.4, 2.0) * (1 - lisse(t, 4.35, 4.6)); a = rad(k['a']); q = S(tau * (t - 5.5) / 1.25) * lisse(t, 5.4, 5.8) * (1 - lisse(t, 7.4, 7.9)); ti = k['tire']; f = (S(tau * 5.7 * t) * .6 + S(tau * 8.3 * t + 1) * .4) * min(ti, 1.)      # q: he pants between two pulls; f: he shakes when he pulls
    P['bassin'] = plus(dict(z=k['bassin']), z=(-.20 * S(a) * e, .20 * math.cos(a) * e + .52 * ti, .03 * q - .10 * ti))['z']; P['bassinR'] = plus(dict(z=k['bassinR']), z=(-3 * math.cos(a) * e - 5 * ti, -3 * S(a) * e, 0))['z']; P['dosR'] = plus(dict(z=k['dosR']), z=(-7 * math.cos(a) * e - 14 * ti - 2.5 * q + .6 * f, -6 * S(a) * e, 5 * S(a) * e))['z']; P['couR'] = plus(dict(z=k['couR']), z=(3 * math.cos(a) * e + 4 * ti, 0, 0))['z']; P['teteR'] = plus(dict(z=k['teteR']), z=(2 * q + 6 * ti, 3 * S(a) * e + 1.2 * f, 0))['z']
    x, y, h = k['pied_L']; P['pied_L'] = (x, y, h + relev(k['tilt_L'])); P['piedR_L'] = (k['tilt_L'], 0, 10); P['orteil_L'] = max(k['tilt_L'], 0) * (h < .02); P['piedR_R'] = (k['tilt_R'], 0, 20); P['orteil_R'] = k['tilt_R'] * .95; P['genou_L'], P['genou_R'] = k['genou_L'], k['genou_R']
    for n in ('coude_R', 'epaule_R', 'mainR_R', 'poing_R', 'coude_L', 'epaule_L', 'mainR_L', 'poing_L'): P[n] = k[n]
    P['epaule_R'] = plus(dict(z=P['epaule_R']), z=(3 * q, 0, 0))['z']; w = k['cercle']; X, Y, Z, r = ORDRE['R']; fin = 1 - lisse(t, .1, .5) * (1 - lisse(t, 11.6, 12.6)); m = V(k['main_R']).lerp(V((X + r * S(a + 1.0), Y - r * math.cos(a + 1.0), Z)), w); P['main_R'] = tuple(m + V((.015 * f, .50 * ti, .02 * f)) + (V(g_['main_R']) - V(GARDE['main_R'])) * fin); P['main_L'] = tuple(V(k['main_L']) + (V(g_['main_L']) - V(GARDE['main_L'])) * fin)
    # the left block stays where it is, its chain runs out when the hand goes for the other one
    R0 = rot(*GARDE['blocR_L']); x, y, h = GARDE['bloc_L']; P['bloc_L'] = (x, y, h - bas('L', R0)); P['blocM_L'] = R0; AL = [V(P['bloc_L']) + R0 @ (V(q_) + V((0, 0, .12))) for q_ in ANCRES]
    # the right one
    R0 = rot(*GARDE['blocR_R']); x, y, h = GARDE['bloc_R']; O0 = V((x, y, h - bas('R', R0))); b = G.bouche(G.poser({**P, 'tour': None}), 'R')[0]; u = V((S(a) * math.cos(rad(k['el'] - 8 * math.cos(a) * e)), -math.cos(a) * math.cos(rad(k['el'] - 8 * math.cos(a) * e)), S(rad(k['el'] - 8 * math.cos(a) * e)))); sort = k['file']; Rp = vers(V((0, math.cos(rad(k['elb'])), S(rad(k['elb'])))), 24.)
    if t <= JET:
        R1 = vers(-u, 40 * lisse(t, 1.2, 4.5)); h_ = (V(ANCRES[0]) - V(ANCRES[1])).length / 2; l = G.portee(sort) + math.sqrt(G.L_BRIDE ** 2 - h_ * h_) - .03 + .22; O1 = b + u * l; w = k['leve']; qa, qb = R0.to_quaternion(), R1.to_quaternion(); R = qa.slerp(qb if qa.dot(qb) > 0 else -qb, w).to_matrix(); O_ = O0.lerp(O1, w); O_.z = max(O_.z, GARDE['bloc_R'][2] - bas('R', R))
    elif t < PLANTE:
        if not hasattr(fleau, 'jet'): fleau.jet = None; p1, p0 = (fleau(JET - x) for x in (0., d_)); fleau.jet = V(p1['bloc_R']), (V(p1['bloc_R']) - V(p0['bloc_R'])) / d_, p1['blocM_R'].to_quaternion()
        p, v, qa = fleau.jet; T = PLANTE - JET; s = (t - JET) / T; qb = Rp.to_quaternion(); R = qa.slerp(qb if qa.dot(qb) > 0 else -qb, lisse(s, 0, 1)).to_matrix(); fin_ = V((PLANT[0], PLANT[1], PLANT[2] - bas('R', Rp))); v1 = V((0, -17., -21.)); H = (2 * s ** 3 - 3 * s * s + 1, (s ** 3 - 2 * s * s + s) * T, 3 * s * s - 2 * s ** 3, (s ** 3 - s * s) * T); O_ = p * H[0] + v * H[1] + fin_ * H[2] + v1 * H[3]
    else:
        x, y, h = k['bloc'] if t > ARRACHE else PLANT; bouge = lisse(t, 6.0, 6.2) * (1 - lisse(t, 6.3, 6.7)) + 1.5 * lisse(t, 6.78, 7.0) * (1 - lisse(t, 7.15, 7.5)) + 1.8 * lisse(t, 8.4, 8.95); d = V((0, 1, 0)).lerp((b - V((x, y, b.z))).normalized(), k['suit']); d = V((d.x, d.y, 0)).normalized(); el = rad(k['elb'] - 3.0 * bouge * (1 - k['suit'])); R1 = vers(d * math.cos(el) + V((0, 0, S(el))), 24. * (1 - k['couche'])); w = k['couche']; qa, qb = R1.to_quaternion(), R0.to_quaternion(); R = qa.slerp(qb if qa.dot(qb) > 0 else -qb, w).to_matrix(); O_ = V((x, y + .05 * bouge, h + .05 * bouge - bas('R', R)))
    P['bloc_R'] = tuple(O_); P['blocM_R'] = R; A_ = [O_ + R @ (V(q_) + V((0, 0, .12))) for q_ in ANCRES]; P['tenu'] = True; P['vmax'] = 60. if JET - 3 < t < PLANTE + .15 or 9. < t < 10.9 else 14.
    w = lisse(t, 4.66, 4.92) * (1 - lisse(t, 5.20, 5.85))
    if w: o = G.poser({**P, 'tour': None}); ep = o['bras_R'][0]; u = (A_[0] + A_[1]) / 2 - ep; P['main_R'] = tuple(V(P['main_R']).lerp(ep + (u.normalized() + V((0, 0, -.12))).normalized() * min(max(u.length - 5.3, 3.3), 4.45), w)); b = G.bouche(G.poser({**P, 'tour': None}), 'R')[0]      # the arm goes after the block it lets go
    P['sort_R'] = min(tendre(A_, b, k['file'] * (t < JET)), 22.) if t < PLANTE + .7 or t > ARRACHE + .5 else 22. if t <= ARRACHE else min(tendre(A_, b, 0.) + .6 * (1 - lisse(t, ARRACHE, ARRACHE + .4)), 22.)
    if t >= PLANTE: P['main_R'] = place({**P, 'sort_L': 22.})['main_R']; b = G.bouche(G.poser({**P, 'tour': None}), 'R')[0]      # sixteen metres away, the chain is at its full length: it decides where the wrist is
    # the left hand takes the same chain, a little further on
    w = k['serre']
    if w:
        mi = (A_[0] + A_[1]) / 2; Q = b + (mi - b).normalized() * 1.45; m = V(P['main_L']); z = dict(P)
        for _ in range(7): o = G.poser(z); c_, _x = paume(o, 'L'); z['main_L'] = tuple(V(z['main_L']) + (Q - c_))
        P['main_L'] = tuple(m.lerp(V(z['main_L']), w)); fleau.main = (Q - c_).length, abs(_x.dot((mi - b).normalized()))
    bL = G.bouche(G.poser({**P, 'tour': None}), 'L')[0]; P['sort_L'] = min(tendre(AL, bL, 0.) + 1.2 * lisse(t, 4.8, 6.0) * (1 - lisse(t, 10.4, 11.6)), 22.) if t > .3 else 0.
    return P
def coeur_fleau(t): h = lisse(t, .6, 2.) * (1 - lisse(t, 5.2, 6.4)) + lisse(t, 7.6, 8.4) * (1 - lisse(t, 10., 11.)); return battement(t, FLEAU / 5) + .13 * h + .10 * h * S(tau * 3 * t)

# ------------------------------------------------------------ Herse: he drives both blocks into the ground, sits back and pulls. The bars of the gate come out around the player and close in at every pull; he is braced, head low, all that time
HERSE = 13.0; FICHE = 1.80                                                        # second when the blocks go in
FICHES = dict(L=(3.35, -6.3), R=(-3.35, -6.2)); PROFOND = -.95; RECUL = .42       # where they stand; how deep; how far each pull drags them
H_ = Pistes({
    'leve': [(.45, 0.), (1.05, 1.)], 'bras': [(2.35, 0.), (3.15, 1.), (9.15, 1.), (9.7, 0.)], 'mou': [(1.8, 0.), (2.05, 1.6), (2.7, .7), (3.2, .15), (9.0, .15), (9.5, 2.2), (10.1, .6), (10.5, 0.)],
    'bassin': [(0, GARDE['bassin']), (.45, (.02, .02, -1.05)), (1.05, (.02, .06, -.36)), (1.36, (.0, .00, -.30)), (1.62, (.0, -.38, -.82)), (1.84, (.0, -.80, -1.45)), (2.15, (.0, -.72, -1.75)), (2.9, (.0, .10, -1.95)), (9.0, (.0, .20, -1.95)), (9.35, (.0, .05, -2.15)), (9.9, (.0, -.10, -2.05)), (10.6, (.0, .30, -1.45)), (11.6, (.05, .15, -.75)), (12.4, GARDE['bassin'])],
    'bassinR': [(0, (3, 0, -5)), (.45, (12, 0, -3)), (1.30, (-4, 0, 0)), (1.84, (20, 0, 0)), (2.9, (13, 0, 0)), (9.0, (13, 0, 0)), (9.4, (17, 0, 0)), (10.6, (8, 0, -3)), (12.4, (3, 0, -5))], 'dosR': [(0, (2, 0, 2)), (.45, (24, 0, 0)), (1.05, (-4, 0, 0)), (1.36, (-17, 0, 0)), (1.60, (6, 0, 0)), (1.84, (34, 0, 0)), (2.2, (30, 0, 0)), (2.9, (27, 0, 0)), (9.0, (28, 0, 0)), (9.45, (37, 0, 0)), (10.1, (32, 0, 2)), (10.8, (12, 0, -4)), (12.4, (2, 0, 2))],
    'couR': [(0, (4, 0, 2)), (.45, (2, 0, 0)), (1.36, (12, 0, 0)), (1.86, (-14, 0, 0)), (2.5, (-10, 0, 0)), (3.2, (8, 0, 0)), (9.0, (10, 0, 0)), (9.5, (14, 0, 0)), (10.3, (-4, 0, 0)), (12.4, (4, 0, 2))], 'teteR': [(0, (14, 0, 0)), (.45, (4, 0, 0)), (1.36, (22, 0, 0)), (1.88, (-16, 0, 0)), (2.5, (-20, 0, 0)), (3.15, (14, 0, 0)), (9.0, (18, 0, 0)), (9.5, (26, 4, 0)), (10.4, (-6, 0, 0)), (12.4, (14, 0, 0))],
    'pied_L': [(0, GARDE['pied_L']), (.62, GARDE['pied_L']), (.88, (.56, -1.15, .55)), (1.12, (.60, -1.75, .60)), (1.34, (.62, -2.02, 0.)), (10.55, (.62, -2.02, 0.)), (10.80, (.58, -1.70, .50)), (11.1, (.52, -1.05, .40)), (11.32, GARDE['pied_L'])], 'tilt_L': [(.62, 0.), (.88, 14.), (1.2, -9.), (1.34, 0.), (10.55, 0.), (10.80, 13.), (11.18, -7.), (11.32, 0.)], 'tilt_R': [(1.45, 0.), (1.84, 15.), (2.7, 5.), (3.1, 0.)],
    'main_L': [(0, GARDE['main_L']), (.45, (3.75, -2.60, 4.55)), (.95, (4.30, -3.10, 6.9)), (1.36, (4.75, -4.25, 8.1)), (1.58, (4.25, -4.95, 7.4)), (1.82, (3.2, -4.9, 4.9)), (2.2, (2.6, -4.1, 3.9)), (3.0, (2.6, -3.3, 3.8)), (9.1, (2.5, -3.0, 3.7)), (9.55, (2.7, -3.5, 2.9)), (10.1, (2.9, -3.1, 3.4)), (10.8, (3.5, -2.2, 4.8)), (12.0, GARDE['main_L']), (12.4, GARDE['main_L'])], 'main_R': [(0, GARDE['main_R']), (.45, (-3.80, -1.75, 4.50)), (.95, (-4.30, -2.70, 6.8)), (1.36, (-4.75, -4.15, 8.0)), (1.58, (-4.25, -4.85, 7.3)), (1.82, (-3.2, -4.8, 4.9)), (2.2, (-2.6, -4.0, 3.9)), (3.0, (-2.6, -3.2, 3.8)), (9.1, (-2.5, -2.9, 3.7)), (9.55, (-2.7, -3.4, 2.9)), (10.1, (-2.9, -2.9, 3.4)), (10.8, (-3.6, -1.6, 4.8)), (12.0, GARDE['main_R']), (12.4, GARDE['main_R'])],
    'poing': [(0, 0.), (.30, 1.), (9.2, 1.), (9.5, .1), (9.95, .15), (10.2, 1.), (11.4, .9), (12.4, 0.)], 'epaule': [(0, 0.), (.45, -8.), (1.36, 22.), (1.84, -4.), (2.9, -4.), (9.4, -9.), (10.6, 4.), (12.2, 0.)], 'avance': [(0, 0.), (.45, 8.), (1.36, -6.), (1.84, 24.), (3.0, 16.), (9.4, 18.), (10.6, 0.), (12.2, 0.)],
    'retour': [(10.05, 0.), (10.35, .08), (10.8, .55), (11.2, .92), (11.45, 1.)], 'h_b': [(10.05, PROFOND), (10.4, -.45), (10.9, -.20), (11.5, -.06)], 'couche': [(10.6, 0.), (11.4, 1.)]})
def tirees(t):
    """How hard he pulls, 0 to 1, and how far he goes forward to take his run before each pull; how many pulls are done."""
    a = b = n = 0.
    for i, t0 in enumerate([herse.SORTENT] + [x[0] for x in herse.TRACTIONS]): a = max(a, lisse(t, t0 - .10, t0 + .30) * (1 - (.72 if i < 3 else .45) * lisse(t, t0 + .55, t0 + 1.10)) * (1 - lisse(t, 9.0, 9.35)) * (t < (t0 + 1.45 if i < 3 else 99))); b += lisse(t, t0 - .55, t0 - .16) * (1 - lisse(t, t0 - .14, t0 + .16)); n += lisse(t, t0 - .02, t0 + .32)
    return a, b, n
def herse_(t):
    if not hasattr(moulinet, 'garde'): moulinet.garde = place(dict(GARDE))
    g_ = moulinet.garde; k = H_(t); P = {**G.NEUTRE, **GARDE}; ti, av, n = tirees(t); f = (S(tau * 5.3 * t) * .6 + S(tau * 7.9 * t + 1) * .4) * ti; q = S(tau * (t - 9.3) / 1.1) * lisse(t, 9.2, 9.5) * (1 - lisse(t, 10.2, 10.6)); rec = .10 * n
    P['bassin'] = plus(dict(z=k['bassin']), z=(.02 * f, 1.35 * ti - .30 * av + rec, .30 * ti - .25 * av + .03 * q))['z']; P['bassinR'] = plus(dict(z=k['bassinR']), z=(-11 * ti + 5 * av, 0, 0))['z']; P['dosR'] = plus(dict(z=k['dosR']), z=(-19 * ti + 9 * av + .6 * f - 3 * q, 0, .8 * f))['z']; P['couR'] = plus(dict(z=k['couR']), z=(9 * ti - 6 * av, 0, 0))['z']; P['teteR'] = plus(dict(z=k['teteR']), z=(12 * ti - 8 * av + 2 * q, 1.5 * f, 0))['z']
    x, y, h = k['pied_L']; P['pied_L'] = (x, y, h + relev(k['tilt_L'])); P['piedR_L'] = (k['tilt_L'] - 0 * ti, 0, 10); P['orteil_L'] = max(k['tilt_L'], 0) * (h < .02); P['piedR_R'] = (k['tilt_R'], 0, 20); P['orteil_R'] = k['tilt_R']; P['genou_L'] = P['genou_R'] = .60 + .25 * lisse(t, 1.6, 2.6) * (1 - lisse(t, 10., 11.5)); fin = 1 - lisse(t, .1, .5) * (1 - lisse(t, 11.4, 12.2)); P['tenu'] = True; P['vmax'] = 40. if .5 < t < 2.2 else 14.
    for c in 'LR':
        s = cote(c); P['epaule_' + c] = (GARDE['epaule_' + c][0] + k['epaule'] + 3 * q, GARDE['epaule_' + c][1] + k['avance'] - 12 * ti, 0); P['poing_' + c] = GARDE['poing_' + c] * (1 - k['poing']) + k['poing']; P['coude_' + c] = tuple(a + b * lisse(t, .4, 1.2) * (1 - lisse(t, 10.6, 11.8)) for a, b in zip(GARDE['coude_' + c], (.75, .15, .15 - 1.1 * lisse(t, .5, 1.1) * (1 - lisse(t, 1.8, 2.5))))); P['mainR_' + c] = tuple(a * (1 - lisse(t, .3, .9) * (1 - lisse(t, 11., 12.))) for a in GARDE['mainR_' + c]); P['main_' + c] = tuple(V(k['main_' + c]) + (V(g_['main_' + c]) - V(GARDE['main_' + c])) * fin)
        R0 = rot(*GARDE['blocR_' + c]); x, y, h = GARDE['bloc_' + c]; O0 = V((x, y, h - bas(c, R0))); X, Y = FICHES[c]; Rp = vers(V((-.10 * s, .24 + .06 * n + .10 * ti, 1.)), s * .35); O_p = V((X - .06 * s * n, Y + RECUL * n + .10 * ti, PROFOND + .05 * n - bas(c, Rp)))
        def pendu(P=P):
            b = G.bouche(G.poser({**P, 'tour': None}), c)[0]; h_ = (V(ANCRES[0]) - V(ANCRES[1])).length / 2; l = G.portee(0.) + math.sqrt(G.L_BRIDE ** 2 - h_ * h_) - .03 + .22; u = V((.04 * s, .10 * S(3.1 * t), -1.)).normalized(); return b + u * l, vers(-u, s * .35)
        if t <= 1.40:
            O1, R1 = pendu(); w = k['leve']; qa, qb = R0.to_quaternion(), R1.to_quaternion(); R = qa.slerp(qb if qa.dot(qb) > 0 else -qb, w).to_matrix(); O_ = O0.lerp(O1, w); O_.z = max(O_.z, GARDE['bloc_' + c][2] - bas(c, R))
        elif t < FICHE:
            J_ = herse_.__dict__.setdefault('jet', {})
            if c not in J_: z1, z0 = (herse_(1.40 - x) for x in (0., d_)); J_[c] = V(z1['bloc_' + c]), (V(z1['bloc_' + c]) - V(z0['bloc_' + c])) / d_, z1['blocM_' + c].to_quaternion()
            p, v, qa = J_[c]; T = FICHE - 1.40; z = (t - 1.40) / T; qb = Rp.to_quaternion(); R = qa.slerp(qb if qa.dot(qb) > 0 else -qb, lisse(z, 0, .8)).to_matrix(); v1 = V((0, -3., -26.)); H = (2 * z ** 3 - 3 * z * z + 1, (z ** 3 - 2 * z * z + z) * T, 3 * z * z - 2 * z ** 3, (z ** 3 - z * z) * T); O_ = p * H[0] + v * H[1] + O_p * H[2] + v1 * H[3]
        else:
            w = k['couche']; qa, qb = Rp.to_quaternion(), R0.to_quaternion(); R = qa.slerp(qb if qa.dot(qb) > 0 else -qb, w).to_matrix(); O_ = O_p.copy()
            if t > 10.05: xy = V((O_p.x, O_p.y, 0)).lerp(V((x, y, 0)), k['retour']); O_ = V((xy.x, xy.y, min(k['h_b'], h) - bas(c, R)))
        P['bloc_' + c] = tuple(O_); P['blocM_' + c] = R; A_ = [O_ + R @ (V(q_) + V((0, 0, .12))) for q_ in ANCRES]; mi = (A_[0] + A_[1]) / 2; w = k['bras']
        if w: ep = G.poser({**P, 'tour': None})['bras_' + c][0]; u = mi - ep; P['main_' + c] = tuple(V(P['main_' + c]).lerp(ep + u.normalized() * min(4.85, max(u.length - 3.15, 2.6)), w))
        b = G.bouche(G.poser({**P, 'tour': None}), c)[0]; P['sort_' + c] = min(tendre(A_, b, 0.) + k['mou'] * (1 - ti), 22.)
    return P
def coeur_herse(t): a, *_ = tirees(t); h = lisse(t, .8, 2.) * (1 - lisse(t, 9., 10.5)); return battement(t, HERSE / 5) + .10 * h + .12 * a * S(tau * 3 * t)

# ------------------------------------------------------------ Cage: he flings his blocks down in front of him, right and left, takes the bars of his mask with both hands and tears them apart. A cold light comes out and sweeps the arena; one hides behind a block. The bars snap shut on him: he gropes for his chains
REPLI = 4.20; REPLIE = 8.74; EMPLI = 3.40; LACHER = REPLIE + REPLI + 3.02; CAGE = 15.6 + REPLI + EMPLI; LACHE = 1.42; POSE = dict(R=2.00, L=2.12)                          # second when the blocks leave, when each one lands
LOIN = dict(L=(5.6, -8.9), R=(-5.6, -8.6)); ENFONCE = -.38                       # where they stand, how deep; far enough for the low light to throw a long shadow behind them
OUVRE, FAISCEAU, CLAQUE = 3.40, 5.60, 9.10                                      # the bars begin to bend; they are open at 4.5 and the light draws back for a moment, his face shows; the beam is whole; they snap shut
# LACHER: the light bursts all around, only his blocks stop it
SENS_L = (-58., 62.)                                                            # the beam goes from his right to his left, degrees from straight ahead
G_ = Pistes({
    'leve': [(.45, 0.), (1.05, 1.)], 'ouvre': [(3.22, 0.), (3.44, .10), (3.62, .13), (3.90, .50), (4.05, .46), (4.20, .47), (4.50, 1.0), (4.66, .95), (8.7, .97), (9.02, .90), (9.11, .0), (9.16, -.09), (9.25, .03), (9.36, 0.)], 'prise': [(2.80, 0.), (3.26, 1.), (9.00, 1.), (9.14, 0.)],
    'lacet': [(2.6, 0.), (3.3, -7.), (4.0, 4.), (4.50, 7.), (4.84, 5.), (5.45, SENS_L[0]), (5.62, SENS_L[0] + 1.), (8.80, SENS_L[1]), (9.10, SENS_L[1]), (9.60, 32.), (10.2, 4.), (10.9, -14.), (11.8, 10.), (12.6, 0.)],
    'bassin': [(0, GARDE['bassin']), (.45, (.02, .05, -1.05)), (1.05, (.0, .06, -.36)), (1.36, (.0, .02, -.28)), (1.62, (.0, -.50, -.80)), (1.95, (.0, -.95, -1.35)), (2.35, (.0, -.55, -1.10)), (3.1, (.0, .10, -.85)), (3.62, (.0, .22, -.95)), (4.05, (.0, .12, -1.05)), (4.55, (.0, .10, -1.12)), (4.84, (.0, .16, -1.08)), (5.40, (.0, -.20, -1.60)), (8.9, (.0, -.25, -1.66)), (9.10, (.0, -.12, -1.52)), (9.60, (.0, .42, -1.05)), (10.15, (.0, -.35, -1.75)), (10.8, (-.14, -.50, -2.05)), (11.7, (.14, -.50, -2.02)), (12.25, (.0, -.40, -1.85)), (12.75, (.0, .45, -1.60)), (13.15, (.0, .0, -1.55)), (13.65, (.0, .55, -1.35)), (14.5, (.05, .20, -.80)), (15.2, GARDE['bassin'])],
    'bassinR': [(0, (3, 0, -5)), (.45, (12, 0, -3)), (1.30, (-4, 0, 0)), (1.95, (20, 0, 0)), (3.1, (4, 0, 0)), (3.62, (-2, 0, 0)), (4.84, (0, 0, 0)), (5.40, (10, 0, 0)), (8.9, (10, 0, 0)), (9.60, (-6, 0, 0)), (10.15, (15, 0, 0)), (10.8, (21, 2, 0)), (11.7, (20, -2, 0)), (12.75, (2, 0, 0)), (13.15, (10, 0, 0)), (13.65, (0, 0, 0)), (15.2, (3, 0, -5))], 'dosR': [(0, (2, 0, 2)), (.45, (24, 0, 0)), (1.05, (-4, 0, 0)), (1.36, (-15, 0, 0)), (1.62, (8, 0, 0)), (1.95, (33, 0, 0)), (2.35, (22, 0, 0)), (3.1, (4, 0, 0)), (3.62, (-8, 0, 0)), (4.05, (-4, 0, 0)), (4.55, (3, 0, 0)), (4.84, (-3, 0, 0)), (5.40, (15, 0, 0)), (8.9, (16, 0, 0)), (9.60, (-14, 0, 0)), (10.15, (27, 0, 0)), (10.8, (34, 0, 0)), (11.7, (33, 0, 0)), (12.75, (6, 0, 0)), (13.15, (20, 0, 0)), (13.65, (0, 0, 0)), (15.2, (2, 0, 2))],
    'couR': [(0, (4, 0, 2)), (1.36, (10, 0, 0)), (1.95, (-10, 0, 0)), (3.1, (10, 0, 0)), (3.62, (2, 0, 0)), (4.84, (-2, 0, 0)), (5.40, (-6, 0, 0)), (8.9, (-6, 0, 0)), (9.06, (-7, 0, 0)), (9.50, (-16, 0, 0)), (10.2, (14, 0, 0)), (10.8, (4, 0, 0)), (12.75, (6, 0, 0)), (15.2, (4, 0, 2))], 'teteR': [(0, (14, 0, 0)), (.45, (4, 0, 0)), (1.36, (18, 0, 0)), (1.95, (-14, 0, 0)), (3.1, (20, 0, 0)), (3.62, (4, 0, 0)), (4.55, (-3, 0, 0)), (4.84, (-9, 0, 0)), (5.40, (-6, 0, 0)), (8.9, (-6, 0, 0)), (9.06, (-7, 0, 0)), (9.42, (-24, 0, 0)), (10.2, (20, 6, 0)), (10.8, (-8, -8, 0)), (11.7, (-6, 8, 0)), (12.75, (10, 0, 0)), (15.2, (14, 0, 0))],
    'pied_L': [(0, GARDE['pied_L']), (.72, GARDE['pied_L']), (.98, (.62, -1.15, .55)), (1.30, (.80, -1.80, .55)), (1.60, (.86, -2.10, 0.)), (14.10, (.86, -2.10, 0.)), (14.35, (.70, -1.65, .50)), (14.62, (.54, -1.05, .38)), (14.84, GARDE['pied_L'])], 'tilt_L': [(.72, 0.), (.98, 14.), (1.40, -9.), (1.60, 0.), (14.10, 0.), (14.35, 13.), (14.70, -7.), (14.84, 0.)], 'tilt_R': [(1.5, 0.), (1.95, 13.), (3.0, 0.), (9.9, 0.), (10.6, 9.), (12.2, 9.), (12.7, 0.)],
    'main_L': [(0, GARDE['main_L']), (.45, (3.75, -2.60, 4.55)), (.95, (4.30, -3.10, 6.9)), (1.32, (4.60, -4.10, 8.0)), (1.60, (4.20, -5.90, 7.1)), (2.05, (3.95, -6.70, 5.5)), (2.35, (2.80, -5.50, 5.6)), (2.95, (2.10, -5.55, 7.4)), (3.4, (1.9, -5.5, 7.4)), (4.6, (1.9, -5.5, 7.0)), (8.7, (4.75, -2.65, 6.2)), (9.14, (4.6, -2.9, 6.4)), (9.60, (4.3, -3.6, 6.9)), (10.05, (2.8, -5.6, 3.3)), (10.35, (2.1, -6.2, 1.25)), (10.8, (3.1, -6.1, 1.30)), (11.15, (3.7, -5.6, 1.9)), (11.55, (3.5, -5.9, 1.25)), (12.15, (3.2, -5.9, 1.7)), (12.75, (3.1, -4.2, 4.3)), (13.15, (3.2, -4.6, 4.0)), (13.65, (3.3, -3.3, 4.8)), (14.5, (3.70, -2.85, 5.14)), (15.2, GARDE['main_L'])],
    'main_R': [(0, GARDE['main_R']), (.45, (-3.80, -1.75, 4.50)), (.95, (-4.30, -2.70, 6.8)), (1.32, (-4.60, -4.00, 7.9)), (1.60, (-4.20, -5.80, 6.9)), (1.95, (-3.90, -6.45, 4.8)), (2.35, (-2.80, -5.40, 5.4)), (2.95, (-2.10, -5.50, 7.0)), (3.4, (-1.9, -5.4, 7.0)), (4.6, (-1.9, -5.4, 6.6)), (8.7, (3.0, -4.5, 5.3)), (9.14, (2.5, -4.9, 5.8)), (9.60, (-.6, -5.6, 6.3)), (10.15, (-3.0, -5.6, 3.8)), (10.6, (-3.5, -5.9, 1.9)), (11.0, (-3.0, -6.2, 1.25)), (11.45, (-2.0, -6.2, 1.30)), (11.8, (-2.6, -6.0, 1.7)), (12.15, (-3.1, -5.8, 1.7)), (12.75, (-3.1, -4.0, 4.2)), (13.15, (-3.2, -4.4, 3.9)), (13.65, (-3.4, -2.9, 4.7)), (14.5, (-3.75, -1.8, 4.9)), (15.2, GARDE['main_R'])],
    'poing': [(0, 0.), (.30, 1.), (2.05, 1.), (2.45, .15), (9.1, .3), (9.4, -.2), (9.9, .0), (11.9, .1), (12.2, 1.), (14.4, .9), (15.4, 0.)], 'plat': [(9.9, 0.), (10.3, 1.), (11.7, 1.), (12.1, 0.)], 'epaule': [(0, 0.), (.45, -8.), (1.36, 14.), (1.95, -4.), (3.2, 10.), (8.9, 10.), (9.35, 16.), (10.0, -8.), (12.0, -8.), (13.6, 4.), (15.2, 0.)], 'avance': [(0, 0.), (.45, 8.), (1.36, -4.), (1.95, 24.), (3.2, 10.), (5.40, 4.), (8.9, 4.), (9.35, -14.), (10.2, 22.), (12.1, 20.), (12.75, -6.), (13.15, 12.), (13.65, -8.), (15.2, 0.)],
    'file': [(2.1, 0.), (2.6, 4.5), (3.25, 15.5), (4.5, 22.), (9.7, 22.), (10.63, 19.2), (11.65, 12.5), (12.39, 7.5), (12.87, 5.9), (13.11, 4.9), (13.6, 2.3), (14.05, 0.)], 'retour': [(12.35, 0.), (12.62, .16), (12.95, .50), (13.12, .54), (13.34, .60), (13.70, .96), (13.95, 1.)], 'h_b': [(12.35, ENFONCE), (12.65, -.16), (13.7, -.10), (14.0, -.06)], 'couche': [(12.3, 0.), (12.9, .35), (13.5, .5), (14.1, 1.)]})
def lance(P, c, t, t0, t1, O_p, Rp, v1, f, w):
    """A block heaved off the ground, hanging from its chain, then let go: until t0 it hangs, at t1 it stands at O_p with the tilt Rp, falling at v1. `f`: the gesture itself, to read the speed it leaves with."""
    s = cote(c); R0 = rot(*GARDE['blocR_' + c]); x, y, h = GARDE['bloc_' + c]
    if t <= t0:
        b = G.bouche(G.poser({**P, 'tour': None}), c)[0]; h_ = (V(ANCRES[0]) - V(ANCRES[1])).length / 2; u = V((.04 * s, .10 * S(3.1 * t), -1.)).normalized(); O1 = b + u * (G.portee(0.) + math.sqrt(G.L_BRIDE ** 2 - h_ * h_) - .03 + .22); R1 = vers(-u, s * .35); qa, qb = R0.to_quaternion(), R1.to_quaternion(); R = qa.slerp(qb if qa.dot(qb) > 0 else -qb, w).to_matrix(); O_ = V((x, y, h - bas(c, R0))).lerp(O1, w); O_.z = max(O_.z, h - bas(c, R)); return O_, R
    J_ = f.__dict__.setdefault('jet', {})
    if c not in J_: z1, z0 = (f(t0 - x) for x in (0., d_)); J_[c] = V(z1['bloc_' + c]), (V(z1['bloc_' + c]) - V(z0['bloc_' + c])) / d_, z1['blocM_' + c].to_quaternion()
    p, v, qa = J_[c]; T = t1 - t0; z = (t - t0) / T; qb = Rp.to_quaternion(); R = qa.slerp(qb if qa.dot(qb) > 0 else -qb, lisse(z, 0, .9)).to_matrix(); H = (2 * z ** 3 - 3 * z * z + 1, (z ** 3 - 2 * z * z + z) * T, 3 * z * z - 2 * z ** 3, (z ** 3 - z * z) * T); return p * H[0] + v * H[1] + O_p * H[2] + V(v1) * H[3], R
def cage(t):
    """The keys above are those of a light that only sweeps ahead. At REPLIE he bends down to the ground, for REPLI seconds, and looks between his own legs: who hides at his back is in the light. Then he stands up straight and leans back for EMPLI seconds, the bars wide open, full of light, and throws it out all around."""
    if t <= REPLIE: return cage_(t)
    def chaine(P, c): O_ = V(P['bloc_' + c]); A_ = [O_ + P['blocM_' + c] @ (V(q_) + V((0, 0, .12))) for q_ in ANCRES]; b = G.bouche(G.poser({**P, 'tour': None}), c)[0]; P['sort_' + c] = min(tendre(A_, b, 22.), 22.)
    if t >= REPLIE + REPLI + EMPLI:
        t -= REPLI + EMPLI; P = cage_(t, lisse(t, 9.9, 10.6)); d = 1 - lisse(t, 9.05, 10.1)
        for c in 'LR' if d > 0 else (): P['main_' + c] = tuple(a + (b - a) * d for a, b in zip(P['main_' + c], (cote(c) * 2.6, -4.6, 6.6))); chaine(P, c)
        return P
    if t >= REPLIE + REPLI:
        s = t - REPLIE - REPLI; P = cage_(REPLIE, 1 - lisse(s, 0., .9)); w = lisse(s, .25, 1.9) * (1 - lisse(s, 2.78, 3.02)); u = lisse(s, .8, 2.8) * (1 - lisse(s, 2.8, 3.0)); v = lisse(s, 2.80, 3.04) * (1 - lisse(s, 3.06, EMPLI)); f = (S(tau * 6.1 * t) * .6 + S(tau * 9.3 * t + 1) * .4) * u; droit = lisse(s, 0., .9)
        P['bassin'] = plus(dict(z=P['bassin']), z=(.02 * f, .62 * w - .45 * v, .55 * w - .25 * v))['z']; P['bassinR'] = plus(dict(z=P['bassinR']), z=(-10 * w + 6 * v, .4 * f, 0))['z']; P['dosR'] = plus(dict(z=P['dosR']), z=(-32 * w + .9 * f + 12 * v, .6 * f, 0))['z']; P['couR'] = plus(dict(z=P['couR']), z=(-8 * w + 6 * v, 0, 0))['z']; P['teteR'] = plus(dict(z=P['teteR']), z=(-12 * w + 1.4 * f + 8 * v, 1.2 * f, 0))['z']; P['ouvre'] += .22 * u + .30 * v
        for c in 'LR':
            x = cote(c); P['main_' + c] = tuple(a + (b - a) * droit for a, b in zip(P['main_' + c], (x * 2.6, -4.6, 6.6))); chaine(P, c)
        return P
    P = cage_(REPLIE); s = t - REPLIE; w = lisse(s, .02, 1.05) * (1 - lisse(s, REPLI - .95, REPLI - .02)); m = lisse(s, .10, .60) * (1 - lisse(s, REPLI - .70, REPLI - .15)); la = pchip((0, 1.05, 1.35, REPLI - 1.25, REPLI - .95, REPLI), (0., -26., -26., 26., 26., 0.), s); f = S(tau * 5.3 * t) * .5 * w; mix = lambda a, b, w: tuple(x + (y - x) * w for x, y in zip(a, b))
    P['bassin'] = mix(P['bassin'], (0., .95, -2.05), w); P['bassinR'] = mix(P['bassinR'], (60., 0., .10 * la), w); P['dosR'] = mix(P['dosR'], (76. + f, 0., .25 * la), w); P['couR'] = mix(P['couR'], (22., 0., .45 * la), w); P['teteR'] = mix(P['teteR'], (6. + f, 0., .45 * la), w); P['genou_L'] = P['genou_R'] = P['genou_L'] + .5 * w
    for c in 'LR':
        x = cote(c); P['prise_' + c] *= 1 - m; P['main_' + c] = mix(P['main_' + c], (x * 2.9, -4.3, .98), m); P['mainR_' + c] = mix(P['mainR_' + c], (-50., 0., 0.), m); P['poing_' + c] += (-.1 - P['poing_' + c]) * m; O_ = V(P['bloc_' + c]); A_ = [O_ + P['blocM_' + c] @ (V(q_) + V((0, 0, .12))) for q_ in ANCRES]; b = G.bouche(G.poser({**P, 'tour': None}), c)[0]; P['sort_' + c] = min(tendre(A_, b, 22.), 22.)
    return P
def cage_(t, tourne=1.):
    """tourne: 0 once he looks straight ahead for good."""
    if not hasattr(moulinet, 'garde'): moulinet.garde = place(dict(GARDE))
    g_ = moulinet.garde; k = G_(t); P = {**G.NEUTRE, **GARDE}; tire = lisse(t, 3.30, 3.55) * (1 - lisse(t, 4.5, 4.8)) + .35 * lisse(t, 4.9, 5.3) * (1 - lisse(t, 8.95, 9.05)); f = (S(tau * 5.3 * t) * .6 + S(tau * 7.9 * t + 1) * .4) * tire; q = S(tau * (t - 9.5) / 1.25) * lisse(t, 9.5, 10.) * (1 - lisse(t, 11.8, 12.2)); la = k['lacet'] * tourne; la1 = G_(t - .10)['lacet'] * tourne      # the head leads, the chest follows
    P['bassin'] = plus(dict(z=k['bassin']), z=(.02 * f + .005 * la1, 0, .03 * q))['z']; P['bassinR'] = plus(dict(z=k['bassinR']), z=(0, .04 * la1, .18 * la1))['z']; P['dosR'] = plus(dict(z=k['dosR']), z=(.7 * f - 3 * q, 0, .50 * la1 + .8 * f))['z']; P['couR'] = plus(dict(z=k['couR']), z=(0, 0, .16 * la))['z']; P['teteR'] = plus(dict(z=k['teteR']), z=(1.2 * f + 2 * q, 1.5 * f, .16 * la))['z']
    x, y, h = k['pied_L']; P['pied_L'] = (x, y, h + relev(k['tilt_L'])); P['piedR_L'] = (k['tilt_L'], 0, 12); P['orteil_L'] = max(k['tilt_L'], 0) * (h < .02); P['piedR_R'] = (k['tilt_R'], 0, 20); P['orteil_R'] = k['tilt_R']; P['genou_L'] = P['genou_R'] = .60 + .30 * lisse(t, 1.6, 2.6) * (1 - lisse(t, 13., 14.6)); fin = 1 - lisse(t, .1, .5) * (1 - lisse(t, 14.2, 15.2)); P['tenu'] = True; P['vmax'] = 30. if .5 < t < 1.95 else 18.; P['ouvre'] = k['ouvre'] + .02 * f
    for c in 'LR':
        s = cote(c); P['epaule_' + c] = (GARDE['epaule_' + c][0] + k['epaule'] + 3 * q, GARDE['epaule_' + c][1] + k['avance'], 0); P['poing_' + c] = GARDE['poing_' + c] * fin + k['poing']; co = lisse(t, .4, 1.2) * (1 - lisse(t, 13.6, 15.)); v = lisse(t, .5, 1.1) * (1 - lisse(t, 1.8, 2.5)); m = lisse(t, 2.6, 3.2) * (1 - lisse(t, 9.0, 9.5)); P['coude_' + c] = tuple(a + b for a, b in zip(GARDE['coude_' + c], (.75 * co + .5 * m, .15 * co - .4 * m, .15 * co - 1.1 * v - .9 * m))); P['mainR_' + c] = tuple(a * fin + b for a, b in zip(GARDE['mainR_' + c], (-48 * k['plat'], 0, 0))); P['prise_' + c] = k['prise']
        P['main_' + c] = tuple(V(k['main_' + c]) + (V(g_['main_' + c]) - V(GARDE['main_' + c])) * fin); R0 = rot(*GARDE['blocR_' + c]); x, y, h = GARDE['bloc_' + c]; X, Y = LOIN[c]; Rp = vers(V((.05 * s, .22, 1.)), s * 5.); O_p = V((X, Y, ENFONCE - bas(c, Rp)))
        if t < POSE[c]: O_, R = lance(P, c, t, LACHE, POSE[c], O_p, Rp, (0, -7., -15.), cage, k['leve'])
        else:
            w = k['couche']; qa, qb = Rp.to_quaternion(), R0.to_quaternion(); R = qa.slerp(qb if qa.dot(qb) > 0 else -qb, w).to_matrix(); O_ = O_p.copy()
            if t > 12.35: xy = V((X, Y, 0)).lerp(V((x, y, 0)), k['retour']); O_ = V((xy.x, xy.y, min(k['h_b'], h) - bas(c, R)))
        P['bloc_' + c] = tuple(O_); P['blocM_' + c] = R; A_ = [O_ + R @ (V(q_) + V((0, 0, .12))) for q_ in ANCRES]; b = G.bouche(G.poser({**P, 'tour': None}), c)[0]; P['sort_' + c] = min(tendre(A_, b, k['file'] * lisse(t, POSE[c], POSE[c] + .2)), 22.)
    return P
def coeur_cage(t): plein = lisse(t, REPLIE + REPLI, LACHER) * (1 - lisse(t, LACHER, LACHER + .5)); t = min(t, REPLIE) if t < REPLIE + REPLI + EMPLI else t - REPLI - EMPLI; h = lisse(t, 2.6, 4.6) * (1 - lisse(t, 9.0, 9.2)); return battement(t, (CAGE - REPLI - EMPLI) / 6) + .30 * plein + .16 * h + .10 * h * S(tau * 3 * t) - .10 * lisse(t, 9.1, 9.3) * (1 - lisse(t, 11.5, 13.))

# ------------------------------------------------------------ Chute: he hoists both blocks as high as he can, they pull him backwards, he staggers, then topples over his whole length. One runs between his legs. Then his head lies at the height of the orc
CHUTE = 19.7; CULBUTE = 4.10                                                    # second from which nothing holds him any more: he falls like a rod standing on its toes
def tombe(h=11., a=3., w=.36, dt=1 / 240):
    """Tilt of a rod of height h (m) that falls by its own weight, from a degrees and w rad/s: [(second, degrees)] until it lies."""
    a = rad(a); t = CULBUTE; out = []
    while a < rad(84.): out.append((t, math.degrees(a))); w += 1.5 * 9.81 / h * math.sin(a) * dt; a += w * dt; t += dt
    return out + [(t, 84.)]
TOMBE = tombe(); SOLC = TOMBE[-1][0]; CONTACTS = dict(bassin=SOLC, torse=SOLC + .09, bras=SOLC + .17, blocs=SOLC + .24, tete=SOLC + .30)      # one after the other: it whips
RELEVE = SOLC + 6.30; DEBOUT = RELEVE + 3.0                                      # he stays down, then gets up in three seconds
K_ = lambda t: t + SOLC - 6. + 2.1 * (t > 9.9)                                                      # the keys below are written for a fall that ends at second 6
ALLONGE = .14                                                                   # metres: once down, his legs stretch, or his knees dig into the ground
PIEDS_C = dict(L=(.95, -.35, 0), R=(-.95, -.05, 0))
def cles(*k): return [(K_(t) if t > CULBUTE + .05 else t, v) for t, v in k]
C_ = Pistes({
    'penche': [(0, 0.), (.6, 5.), (1.5, 1.), (2.3, -3.), (2.75, -5.), (3.30, -11.5), (3.55, -9.5), (3.86, -3.0), (4.0, .8)] + TOMBE[:-6:12] + [(SOLC, 84.), (SOLC + .5, 84.)],
    'hanche': cles((0, -.50), (.55, -1.45), (1.0, -1.10), (1.9, -.55), (2.6, -.30), (3.3, -.42), (3.70, -.50), (4.1, -.28), (5.6, -.20), (6., -.12), (6.4, -.12)),      # height of the hips, from standing straight
    'dosR': cles((0, (2, 0, 2)), (.55, (30, 0, 0)), (1.1, (18, 0, 0)), (1.9, (-8, 0, 0)), (2.7, (-20, 0, 0)), (3.3, (-27, 0, 3)), (3.7, (-14, 0, -3)), (4.1, (-12, 0, 0)), (5.2, (-30, 0, 0)), (5.8, (-54, 0, 0)), (6.02, (-58, 0, 0)), (6.10, (-46, 0, 0)), (6.26, (-50, 0, 0)), (6.45, (-45, 0, 0)), (7.9, (-46, 0, 0)), (8.55, (-54, 0, 0)), (8.88, (-44, 0, 0)), (9.06, (-47, 0, 0)), (9.3, (-45, 0, 0)), (10.2, (-46, 0, 0)), (10.8, (-40, 0, 0)), (11.4, (-8, 0, 0)), (12.1, (20, 0, 0)), (12.9, (14, 0, 0)), (13.3, (22, 0, 0)), (13.9, (4, 0, 0)), (14.5, (18, 0, 0)), (15.1, (2, 0, 0)), (17.0, (2, 0, 2))),
    'couR': cles((0, (4, 0, 2)), (.6, (12, 0, 0)), (2.0, (-16, 0, 0)), (3.3, (-20, 0, 0)), (4.1, (-4, 0, 0)), (5.4, (-20, 0, 0)), (6.02, (-30, 0, 0)), (6.10, (-26, 0, 0)), (6.30, (2, 0, -18)), (6.42, (-8, 0, -20)), (6.58, (3, 0, -20)), (8.0, (2, 0, -20)), (8.55, (-12, 0, -14)), (8.88, (4, 0, -20)), (10.2, (2, 0, -20)), (10.8, (0, 0, -12)), (11.3, (0, 0, -4)), (11.8, (-8, 0, 0)), (13.0, (6, 0, 0)), (17.0, (4, 0, 2))),
    'teteR': cles((0, (14, 0, 0)), (.6, (6, 0, 0)), (2.0, (-14, 0, 0)), (3.3, (-20, 0, 0)), (4.1, (4, 0, 0)), (5.4, (-14, 0, 0)), (6.02, (-24, 0, 0)), (6.10, (-24, 0, -8)), (6.30, (-20, 20, -54)), (6.42, (-24, 18, -54)), (6.58, (-22, 22, -58)), (8.0, (-22, 22, -58)), (8.55, (-28, 12, -40)), (8.88, (-20, 22, -56)), (10.2, (-22, 22, -56)), (10.8, (-18, 18, -32)), (11.3, (-4, 12, -10)), (11.9, (-8, 0, 0)), (13.0, (8, 0, 0)), (17.0, (14, 0, 0))),
    'leve': [(.60, 0.), (1.25, 1.)], 'ang': cles((0, 0.), (2.6, 0.), (3.1, 12.), (3.45, 16.), (3.85, -6.), (4.10, -8.), (4.5, 10.), (4.9, 42.), (5.3, 88.), (5.7, 142.), (6.0, 200.), (6.24, 262.)), 'incl': cles((0, 0.), (4.6, 0.), (6.0, 14.), (6.24, 34.)),
    'bras_h': cles((1.05, 0.), (4.1, 0.), (4.5, 1.), (6.17, 1.), (6.4, 1.), (10.2, 1.), (10.9, 0.)),
    'main': [(0, (3.75, -2.2, 5.10)), (.55, (3.85, -2.30, 3.85)), (1.1, (4.05, -2.75, 5.7)), (1.6, (4.60, -2.60, 8.2)), (2.1, (4.95, -1.60, 10.4)), (2.6, (4.90, -.60, 12.1)), (3.0, (4.75, .10, 12.8)), (3.35, (4.70, .85, 12.6)), (3.7, (4.75, .20, 12.7)), (4.1, (4.70, -.70, 12.6)), (4.6, (4.5, -2.0, 12.4))] + [(K_(a), b) for a, b in ((10.2, (4.1, -13.1, .62)), (10.7, (3.9, -11.2, .80)), (11.1, (3.5, -8.9, .70)), (11.55, (3.3, -7.5, .70)), (12.1, (3.35, -5.9, 1.5)), (12.7, (3.45, -4.4, 3.4)), (13.0, (3.5, -4.6, 3.3)), (13.45, (3.45, -5.2, 3.2)), (14.0, (3.5, -3.0, 4.7)), (14.45, (3.45, -4.5, 3.7)), (15.05, (3.6, -2.4, 5.0)), (17.0, (3.75, -2.2, 5.10)))],
    'plat': cles((5.95, 0.), (6.25, .25), (10.2, .25), (10.75, .9), (11.2, 1.05), (12.0, .95), (12.5, 0.)), 'poing': cles((0, 0.), (.4, 1.), (6.10, 1.), (6.35, .05), (10.2, .05), (10.7, -.25), (12.0, -.1), (12.6, 1.), (15.6, .9), (16.8, 0.)), 'epaule': cles((0, 0.), (.6, -8.), (2.6, 30.), (5.6, 30.), (6.2, 22.), (10.2, 18.), (11.0, 6.), (13.0, -4.), (15.2, 0.)), 'avance': cles((0, 0.), (.6, 14.), (2.6, -14.), (3.4, -20.), (4.3, -10.), (6.0, 8.), (10.3, 6.), (11.2, 16.), (13.0, 14.), (14.0, -6.), (15.6, 0.)),
    'hx': cles((10.2, 0.), (10.7, .06), (11.45, .42), (12.15, .72), (12.75, .92), (13.2, 1.)), 'hz': cles((10.2, 0.), (10.7, .06), (11.45, .46), (12.15, .72), (12.7, .93), (13.2, 1.)),
    'pitch': cles((5.9, 0.), (10.2, 0.), (10.7, -6.), (11.45, -14.), (12.2, -34.), (12.8, -66.), (13.2, -76.), (13.5, -70.), (14.0, -84.), (14.5, -74.), (15.1, -84.), (17.0, -81.)),
    'tomb': cles((10.6, 82.), (11.5, 78.), (12.3, 46.), (12.8, 8.), (13.0, 0.)),
    'file': cles((6.24, 0.), (6.9, 2.5), (10.0, 2.5), (10.9, 4.), (11.8, 9.), (12.7, 20.), (13.2, 20.5), (13.65, 9.), (14.15, 8.), (14.6, 2.), (15.0, 0.)), 'retour': cles((12.1, 0.), (12.75, .17), (13.0, .20), (13.25, .24), (13.75, .52), (14.0, .56), (14.35, .60), (14.95, .95), (15.2, 1.)), 'couche': cles((12.9, 0.), (13.6, .45), (15.0, 1.)), 'h_b': cles((6.2, .0), (6.4, -.42), (12.0, -.42), (12.6, -.20), (15.0, -.10), (15.4, -.06))})
def chute(t):
    if not hasattr(moulinet, 'garde'): moulinet.garde = place(dict(GARDE))
    if not hasattr(chute, 'pose') and t > K_(6.24): chute.pose = None; u = chute(K_(6.24)); chute.pose = {c: (V(u['bloc_' + c]), u['blocM_' + c].copy()) for c in 'LR'}
    g_ = moulinet.garde; k = C_(t); P = {**G.NEUTRE, **GARDE}; deb = lisse(t, .1, 1.1); fin = lisse(t, K_(15.4), K_(16.8)); g = 1 - deb + fin; a = k['penche']; eff = lisse(t, 1.0, 1.6) * (1 - lisse(t, 3.9, 4.2)); f = (S(tau * 5.1 * t) * .6 + S(tau * 7.7 * t + 1) * .4) * eff; souf = S(tau * (t - K_(6.8)) / 1.7) * lisse(t, K_(6.9), K_(7.6)) * (1 - lisse(t, K_(10.), K_(10.4)))
    # feet: one steps aside, the other staggers backwards, then forwards, and stays there
    x0, x1 = GARDE['pied_L'], PIEDS_C['L']; u = lisse(t, .78, 1.12) - lisse(t, K_(15.5), K_(15.95)); h = .55 * (S(math.pi * lisse(t, .72, 1.18)) + .8 * S(math.pi * lisse(t, K_(15.45), K_(16.0)))); P['pied_L'] = (x0[0] + (x1[0] - x0[0]) * u, x0[1] + (x1[1] - x0[1]) * u, h)
    x0, x1 = GARDE['pied_R'], PIEDS_C['R']; u, u1, u2 = lisse(t, 2.95, 3.34), lisse(t, 3.62, 4.02), lisse(t, K_(16.05), K_(16.5)); y = x0[1] + .75 * u + (x1[1] - x0[1] - .75) * u1 + (x0[1] - x1[1]) * u2; P['pied_R'] = (x0[0] + (x1[0] - x0[0]) * (u * .6 + u1 * .4 - u2), y, .75 * S(math.pi * lisse(t, 2.90, 3.38)) + .45 * S(math.pi * lisse(t, 3.58, 4.06)) + .4 * S(math.pi * lisse(t, K_(16.0), K_(16.55))))
    ti = max(a - 9., 0) * 82 / 75. if t < K_(10.) else k['tomb']; P['piedR_L'], P['piedR_R'] = (ti, 0, 10), (ti, 0, 20 - 10 * lisse(t, 3.6, 4.) * (1 - fin)); P['orteil_L'] = P['orteil_R'] = ti * 1.10; P['genou_L'] = P['genou_R'] = .60 * g + .12 * (1 - g)
    # hips: on the arc of a rod that turns on its toes; once down, the way back up
    ar = rad(a); py = P['pied_L'][1] * .5 + P['pied_R'][1] * .5 if t > 3.62 else P['pied_L'][1] * .5 + .5 * min(P['pied_R'][1], .75); av = .89; hz = 6.62 + k['hanche']; ff = max(a, 0) / 84.; F_ = -av * math.cos(ar) + hz * S(ar); Z = av * S(max(ar, 0)) + hz * math.cos(ar) - .62 * lisse(a, 52, 84); yh = -.84 + py - F_; zh = Z
    y0, z0 = GARDE['bassin'][1] + .05, 6.62 + GARDE['bassin'][2] - .35 * lisse(t, K_(12.6), K_(13.4)) * (1 - lisse(t, K_(14.6), K_(16.4))); yh, zh = yh + (y0 - yh) * k['hx'], zh + (z0 - zh) * k['hz']; choc = .10 * S(math.pi * min(max((t - SOLC) / .34, 0), 1)) + .035 * S(math.pi * min(max((t - SOLC - .34) / .26, 0), 1)); g0 = 1 - lisse(t, .2, 1.2) + lisse(t, K_(15.), K_(16.6)); P['bassin'] = (GARDE['bassin'][0] * g0 + .03 * f, yh - .05 - ALLONGE * lisse(a, 62, 84) * (1 - k['hx']), zh - 6.62 + choc + .012 * souf); P['bassinR'] = (3 * g0 + (a * .90 + k['pitch']) * 1. + .5 * f, .8 * f, -5 * g0)
    for n in ('dosR', 'couR', 'teteR'): P[n] = tuple(x + y for x, y in zip(k[n], (1.6 * f + 1.4 * souf, 1.2 * f, 0) if n == 'dosR' else (1.5 * f, 2 * f, 0)))
    P['vmax'] = 34. if 1. < t < K_(6.6) else 14.
    for c in 'LR':
        s = cote(c); P['epaule_' + c] = (GARDE['epaule_' + c][0] + k['epaule'] + 2 * f * s, GARDE['epaule_' + c][1] + k['avance'], 0); P['poing_' + c] = GARDE['poing_' + c] * g + k['poing']; P['mainR_' + c] = tuple(x * g + y for x, y in zip(GARDE['mainR_' + c], (-62 * k['plat'], 0, 0))); pl = lisse(a, 45, 84) * (1 - lisse(t, K_(10.4), K_(11.4))); hau = lisse(t, 1.2, 2.4) * (1 - lisse(t, K_(10.2), K_(11.))); P['coude_' + c] = tuple(x + y for x, y in zip(GARDE['coude_' + c], (.9 * lisse(t, .4, 1.2) * (1 - lisse(t, K_(14.), K_(16.))) + 1.3 * pl, -1.7 * pl - 1.1 * hau * (1 - lisse(a, 30, 80)) , -.1 - .9 * hau * (1 - lisse(a, 30, 80)) + .35 * pl)))
        x, y, z = k['main']; m = V((s * x, y + (.30 * s * (1 - lisse(t, 1., 2.)) if t < 3 else 0), z + .05 * f * s)); q = Rx(a * .97) @ V((s * 4.55, -.30, 6.55)); hp = V((0, yh, zh)); l_ = hp + V((s * (4.55 - 1.1 * lisse(a, 55, 84)), q.y, q.z)); l_.z = max(l_.z, .62); v = lisse(a, 62, 84); l_ = l_.lerp(V((s * 4.1, -13.1, .62)), v * .85 + .15 * lisse(t, SOLC, SOLC + .2)); l_.z += .16 * S(math.pi * min(max((t - CONTACTS['bras']) / .3, 0), 1)); m = m.lerp(l_, k['bras_h']); m += (V(g_['main_' + c]) - V((s * 3.75, -2.2 + .30 * s * (t < 3), 5.10))) * g; P['main_' + c] = tuple(m)
        R0 = rot(*GARDE['blocR_' + c]); x, y, h = GARDE['bloc_' + c]
        if t <= K_(6.24):
            w = k['leve']; P['tenu'] = False; P['orbite_' + c] = w; P['ang_' + c] = k['ang'] + 3 * S(2.3 * t) * lisse(t, 1.3, 2.) * (1 - lisse(t, 3.8, 4.2)); P['incl_' + c] = -s * k['incl']; P['blocR_' + c] = GARDE['blocR_' + c]; P['bloc_' + c] = (x, y, h); P['sort_' + c] = 5. * lisse(t, K_(5.35), K_(6.1))      # the whip pulls five links out
        else:
            O1, R1 = chute.pose[c]; w = k['couche']; qa, qb = R1.to_quaternion(), R0.to_quaternion(); R = qa.slerp(qb if qa.dot(qb) > 0 else -qb, w).to_matrix(); xy = V((O1.x, O1.y, 0)).lerp(V((x, y, 0)), k['retour']); z1 = O1.z + bas(c, R1); zb = z1 + (k['h_b'] - z1) * lisse(t, K_(6.24), K_(6.34)); P['tenu'] = True; P['bloc_' + c] = (xy.x, xy.y, max(zb, k['h_b']) - bas(c, R)); P['blocM_' + c] = R
            A_ = [V(P['bloc_' + c]) + R @ (V(q_) + V((0, 0, .12))) for q_ in ANCRES]; b = G.bouche(G.poser({**P, 'tour': None}), c)[0]; P['sort_' + c] = min(tendre(A_, b, k['file']), 22.)
    if t <= K_(6.24): P = place(P); P['tenu'] = True
    return P
def coeur_chute(t): h = lisse(t, .8, 2.8) * (1 - lisse(t, SOLC, SOLC + .4)); return battement(t, CHUTE / 8) + .16 * h + .10 * h * S(tau * 3 * t) - .12 * lisse(t, SOLC, SOLC + .3) * (1 - lisse(t, RELEVE, RELEVE + 1.5))

def battement(t, T): u = t % T / T; return 1 + .10 * math.exp(-((u - .12) / .07) ** 2) + .06 * math.exp(-((u - .34) / .07) ** 2)
def coeur_attaque(t): h = lisse(t, .3, 1.2) * (1 - lisse(t, 2.25, 3.1)); return battement(t, ATTAQUE / 2) + .14 * h + (.10 * h) * S(tau * 3 * t) * lisse(t, .3, .6)
def coeur_pied(t): h = lisse(t, .15, .8) * (1 - lisse(t, 1.4, 2.2)); return battement(t, 3.4) + .10 * h + .07 * h * S(tau * 3 * t)
CLIPS = dict(Repos=(repos, REPOS, True, 0., lambda t: battement(t, 4.)), Marche=(marche, MARCHE, True, V_MARCHE, lambda t: battement(t, MARCHE / 2)), Attaque=(attaque, ATTAQUE, False, 0., coeur_attaque), Pietinement=(pietinement, PIETINE, False, 0., coeur_pied), Moulinet=(moulinet, MOULINET, False, 0., coeur_moulinet), Fleau=(fleau, FLEAU, False, 0., coeur_fleau), Herse=(herse_, HERSE, False, 0., coeur_herse), Cage=(cage, CAGE, False, 0., coeur_cage), Chute=(chute, CHUTE, False, 0., coeur_chute), Volte=(volte, VOLTE, False, 0., coeur_volte), Assise=(assise, ASSISE, False, 0., coeur_assise)); CORPS_SEUL = ('Volte',)      # CORPS_SEUL: written in the space of the body, the game does the turning
def avance(t): return 0.
SOL = dict(Attaque=(-1.1, -6.85, 1.9, .55, IMPACT), Pietinement=(1.48, -2.45, 1.7, .30, ECRASE), Fleau=(PLANT[0], PLANT[1] + .5, 1.9, JET - .55, PLANTE))      # warning on the ground, for the game: x, y in front of the creature, radius, start and end in seconds
PLACE = {}; ABRI = dict(Chute=(0., 2.6), Cage=(6.1, -10.6), Moulinet=(AXE[0], AXE[1] - 4.3), Fleau=(3.2, -8.4), Herse=(5.9, -7.9)); TRAJET = dict(Chute=[(2.48, .4, -13.2), (4.56, 0., -3.2), (5.78, 0., 2.6), (6.20, 0., 2.6), (7.00, -3., .2), (9.73, -5.9, -12.8), (10.34, -4.6, -15.4), (10.94, -2.3, -13.9), (K_(11.4), -2.3, -13.9), (K_(12.35), -1.6, -18.2)], Cage=[(3.10, .4, -13.2), (4.45, 6.1, -10.6), (9.30, 6.1, -10.6), (9.88, 3.6, -11.9), (10.63, 1.6, -8.9), (12.0, 1.6, -8.9), (12.9, .6, -13.)], Moulinet=[(5.10, AXE[0], AXE[1] - 9.6), (6.20, AXE[0], AXE[1] - 4.3)], Fleau=[(3.70, -.3, -14.4), (4.60, -4.6, -13.6), (5.90, -4.6, -13.6), (7.00, -2.8, -8.6), (7.40, -2.8, -8.6), (8.64, 3.2, -8.4)], Herse=[(4.52, .3, -13.1), (5.42, 2.8, -16.7), (6.05, 5.4, -15.1), (6.40, 5.4, -15.1), (7.89, 5.9, -7.9)])      # ABRI: where one is safe. TRAJET: (second, x, y), the way of the player; he never runs faster than in the game, 4.89 m/s; he runs from one point to the next, and faces the giant when he waits. Moulinet: the first turn scrapes at the shelter, the way opens when the blocks take off. Fleau: aside when the line opens on the ground, then under the chain, close to the giant where it is high, before he hauls it back. Herse: out through the gap of the broken bar, between the second pull and the third
def calculer(noms=None):
    """{clip: poses of every image}, chains of the blocks included, cloth not yet."""
    out = {}; dep = None
    for n, (f, du, boucle, v, *_) in CLIPS.items():
        if noms and n not in noms and n != 'Repos': continue
        loin = {}; angle = {}; g0 = G.poser
        o = simuler(f, round(du * 60), boucle, v, None if boucle else dep); dep = dep or simuler.depart; out[n] = o
        for i, P in simuler.P.items():
            G.poser(P)
            for k, x in G.poser.reste.items():
                if x > .004: loin[k] = max(loin.get(k, (0, 0)), (round(x, 3), round(i / 60, 2)))
            for k, x in G.poser.angle.items(): b = angle.setdefault(k, [x, x]); b[0] = min(b[0], x); b[1] = max(b[1], x)
        print('GESTE', n, simuler.info, '; membre trop court (ecart, seconde) :', loin or 'jamais', '; angles', {k: (round(a), round(b)) for k, (a, b) in angle.items()}, flush=True)
    return out
def ecrire_clips(r, noms=None):
    T = calculer(noms); poses = {}
    for n, o in T.items():
        f, du, boucle, v, c, *_ = CLIPS[n]; m = round(du * 60); seul = n in CORPS_SEUL
        vrai = squelette.ecrire
        if seul:                                                                  # the rags are worked out while he turns, the turn is taken away as each image is written
            U = [detourne(simuler_tour(f, i)) for i in range(m + 1)]; tourne = lambda M_, p: {k: (M_ @ a, M_.to_3x3() @ b) for k, (a, b) in p.items()}; o = {i: tourne(U[i].inverted(), o[i]) for i in o}; R0 = tourne(U[m].inverted(), poses['Repos'][0]); squelette.ecrire = lambda r_, OS_, p, i, *x: vrai(r_, OS_, tourne(U[i], p), i, *x)
        poses[n] = clip(r, G.OS, G.chaines(), n, lambda t: dict(o[round(t * 60)]), du, boucle, v, lambda t: 0., c, amorce=2, repos=None if boucle else R0 if seul else poses['Repos'][0], heurte=G.durs, sol=.09, **(dict(part=False) if seul else {})); squelette.ecrire = vrai
    return poses
def simuler_tour(f, i): return f(i / 60)['tour']
