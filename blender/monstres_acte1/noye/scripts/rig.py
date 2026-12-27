"""Skeleton of the Noye and the pose built from a few parameters."""
import modele as M; from squelette import *
J = M.J; OS = {}
GROUPES = {'tete': ('tete',), 'tronc': ('cou', 'dos', 'thorax', 'bassin', 'coeur'), **{f'{g}_{c}': tuple(n + '_' + c for n in l) for c in 'LR' for g, l in (('bras', ('bras', 'avant')), ('main', ('main',) + tuple(f'doigt{i}{j}' for i in range(4) for j in range(3))), ('cuisse', ('cuisse', 'jambe')), ('patte', ('patte',)), ('racines', tuple(f'racine{k}{x}' for k in range(5) for x in 'ab')))}}      # for mesures.py
VOISINS = [('tete', 'tronc')] + [x for c in 'LR' for x in ((f'bras_{c}', 'tronc'), (f'cuisse_{c}', 'tronc'), (f'bras_{c}', f'main_{c}'), (f'cuisse_{c}', f'patte_{c}'), (f'racines_{c}', f'patte_{c}'), (f'cuisse_{c}', f'racines_{c}'))]
def squelette():
    OS.clear(); X = ('bassin', 'dos1', 'dos2', 'dos3', 'thorax', 'cou1', 'cou2', 'tete')
    for i, n in enumerate(X): OS[n] = (X[i - 1] if i else None, J[n], J[X[i + 1]] if i < 7 else M.TETE @ V((0, -.45, 0)))
    OS['coeur'] = ('dos3', J['coeur'], J['coeur'] + V((0, 0, .08)))
    for s, c in ((1, 'L'), (-1, 'R')): m = lambda v: V((s * v.x, v.y, v.z)); OS['oeil_' + c] = ('tete', M.TETE @ m(M.OEIL), M.TETE @ (m(M.OEIL) + m(M.REGARD) * .05))      # looks outwards: the game puts the glow of the eye there
    for c in 'LR':
        for n, p, q in (('omoplate', 'thorax', 'bras'), ('bras', 'omoplate_' + c, 'avant'), ('avant', 'bras_' + c, 'main'), ('main', 'avant_' + c, 'paume'), ('cuisse', 'bassin', 'jambe'), ('jambe', 'cuisse_' + c, 'patte'), ('patte', 'jambe_' + c, 'base')): OS[f'{n}_{c}'] = (p, J[f'{n}_{c}'], J[f'{q}_{c}'])
        for i in range(4):
            for j in range(3): a, b, _ = M.DOIGTS[f'doigt{i}{j}_{c}']; OS[f'doigt{i}{j}_{c}'] = (f'doigt{i}{j - 1}_{c}' if j else 'main_' + c, a, b)
        for k in range(5): OS[f'racine{k}a_{c}'] = ('patte_' + c, *M.RACINES[f'racine{k}a_{c}']); OS[f'racine{k}b_{c}'] = (f'racine{k}a_{c}', *M.RACINES[f'racine{k}b_{c}'])
    for noms, P, par in M.RIDEAUX:
        for k, n in enumerate(noms): OS[n] = (noms[k - 1] if k else par, P[k], P[k + 1])
def chaines():
    """Curtains only: soaked, they hang, swing slowly and late."""
    return [(noms, P, par, 0., 2.6, 8.5) for noms, P, par in M.RIDEAUX]

NEUTRE = dict(bassin=(0, 0, 0), bassinR=(0, 0, 0), dosR=(0, 0, 0), couR=(0, 0, 0), teteR=(0, 0, 0))
for c in 'LR': NEUTRE.update({'main_' + c: (0, 0, 0), 'mainR_' + c: (0, 0, 0), 'suit_' + c: 1., 'coude_' + c: (0, 0, 0), 'epaule_' + c: (0, 0, 0), 'doigts_' + c: 0., 'ouvre_' + c: 0., 'plat_' + c: 0., 'pied_' + c: (0, 0, 0), 'piedR_' + c: (0, 0, 0), 'genou_' + c: 0., 'etale_' + c: 0.})
def tourner(axe, deg): return Matrix.Rotation(math.radians(deg), 3, axe)
def poser(P):
    """main_: wrist away from its place at rest, carried by the chest (suit_ 1) or fixed in the space of the creature (0); mainR_: (bend towards the palm, tilt sideways, turn) of the hand on the forearm; doigts_: curl of every joint, > 0 closes; ouvre_: fingers spread; plat_: 1 lays the hand flat, fingers forward, whatever the forearm does. epaule_: (up, forward, 0) degrees of the shoulder blade.
    pied_: base of the leg away from rest; piedR_: (tilt, roll, yaw) of the base. The roots work alone: as the base rises they bend down and keep the ground as long as they reach it, then hang; as it lands they slide out and flatten. etale_: they spread more."""
    P = {**NEUTRE, **P}; o = {}; D = lambda n, r=I3: (o[OS[n][0]][0] + o[OS[n][0]][1] @ (OS[n][1] - OS[OS[n][0]][1]), o[OS[n][0]][1] @ r)
    o['bassin'] = (J['bassin'] + V(P['bassin']), rot(*P['bassinR'])); d = P['dosR']
    for n, k in (('dos1', .28), ('dos2', .28), ('dos3', .24), ('thorax', .20)): o[n] = D(n, rot(*(x * k for x in d)))
    o['cou1'] = D('cou1', rot(*(x * .5 for x in P['couR']))); o['cou2'] = D('cou2', rot(*(x * .5 for x in P['couR']))); o['tete'] = D('tete', rot(*P['teteR'])); o['coeur'] = D('coeur'); o['oeil_L'] = D('oeil_L'); o['oeil_R'] = D('oeil_R'); reste = {}; th = o['thorax']
    for c in 'LR':
        s = 1 if c == 'L' else -1; h, a, _ = P['epaule_' + c]; o['omoplate_' + c] = D('omoplate_' + c, Rz(-a * s) @ Ry(-h * s))
        S = D('bras_' + c)[0]; s0, e0, w0 = J['bras_' + c], J['avant_' + c], J['main_' + c]; k = P['suit_' + c]; w = w0 + V(P['main_' + c]); W = (th[0] + th[1] @ (w - J['thorax'])) * k + w * (1 - k); q0 = V((s * .55, .80, -.10)); q = th[1] @ (q0 + V(P['coude_' + c])); E, W1, A, B = membre(S, W, s0, e0, w0, q, q0)
        o['bras_' + c] = (S, A); o['avant_' + c] = (E, B); reste['main_' + c] = (W - W1).length; f = (w0 - e0).normalized(); lat = V((s, 0, 0)); lat = (lat - f * lat.dot(f)).normalized(); plie, cote, tour = P['mainR_' + c]; dos = lat.cross(f); dos = dos if dos.y < 0 else -dos; axe = f.cross(-dos).normalized(); H_ = B @ tourner(axe, plie) @ tourner(dos, cote * s) @ tourner(f, tour * s); k = P['plat_' + c]
        if k: av = V((s * .16, -1, -.16)).normalized(); ha = V((0, 0, 1)); ha = (ha - av * ha.dot(av)).normalized(); d3 = (dos - f * dos.dot(f)).normalized(); mat = lambda x, y: Matrix((x, y, x.cross(y))).transposed(); H_ = H_.to_quaternion().slerp((mat(av, ha) @ mat(f, d3).transposed()).to_quaternion(), k).to_matrix()
        o['main_' + c] = (W1, H_)
        for i in range(4):
            for j in range(3): n = f'doigt{i}{j}_{c}'; ax = M.DOIGTS[n][2]; r = tourner(ax, P['doigts_' + c] * (1., 1.15, .8)[j] * (1 if i < 3 else .8)); o[n] = D(n, (tourner(dos, (1.1 - i) * P['ouvre_' + c] * s) @ r) if j == 0 else r)
        pi, ro, la = P['piedR_' + c]; Q = Rz(la * s) @ Rx(pi) @ Ry(ro * s); B_, h0 = J['base_' + c], J['patte_' + c]; base = B_ + V(P['pied_' + c]); W = base + Q @ (h0 - B_); S = D('cuisse_' + c)[0]; s0, e0 = J['cuisse_' + c], J['jambe_' + c]; q0 = V((s * .25, -1, 0)); q = o['bassin'][1] @ q0; q = Rz(la * s * .5) @ (q0 + V((s * P['genou_' + c], 0, 0))) * .5 + q * .5
        E, W1, A, B = membre(S, W, s0, e0, h0, q, q0); o['cuisse_' + c] = (S, A); o['jambe_' + c] = (E, B); o['patte_' + c] = (W1, Q); reste['pied_' + c] = (W - W1).length
        for k_ in range(5):
            na, nb = f'racine{k_}a_{c}', f'racine{k_}b_{c}'; p0, p1, p2 = OS[na][1], OS[na][2], OS[nb][2]; ra = Rz(P['etale_' + c] * (1 if k_ > 2 else -1 if k_ < 2 else 0) * s) @ Q
            def couche(p, v, z, lim):
                """Rotation of the root that leaves p along v (at rest) so that its end lies at height z; lim: how far it may bend up or down."""
                d = ra @ v; aa = V((d.x, d.y, 0)).normalized().cross(V((0, 0, 1))); pente = lambda h: math.degrees(math.asin(max(-1, min(1, h / d.length)))); return tourner(aa, -min(max(pente(p.z - z) - pente(-d.z), -lim[0]), lim[1])) @ ra
            a = D(na)[0]; A = couche(a, p1 - p0, p1.z, (30, 34)); b = a + A @ (p1 - p0); o[na] = (a, A); o[nb] = (b, couche(b, p2 - p1, p2.z, (30, 74)))
    poser.reste = reste; return o                                               # reste: how far a hand or a foot is from where it was asked, 0 unless the limb is too short

# the two poses of the mock-up
PROFIL = dict(pied_L=(0, -.02, 0), pied_R=(.05, .10, 0), main_L=(-.10, -.28, .06), main_R=(.10, -.18, .10))
TROIS = dict(pied_L=(.04, -.36, 0), pied_R=(-.04, .10, 0), piedR_L=(0, 0, 6), main_R=(-.10, .34, .06), coude_R=(.8, -.3, .1), main_L=(-.02, -.06, .06), bassinR=(0, 0, 2), dosR=(-6, 0, -4), couR=(0, 0, 4), teteR=(2, 4, 4), mainR_R=(-10, 0, 0))
