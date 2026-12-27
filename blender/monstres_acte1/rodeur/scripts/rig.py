"""Skeleton of the Rodeur and the pose built from a few parameters."""
import modele as M; from squelette import *
J = M.J; OS = {}
GROUPES = {'tete': ('tete', 'machoire'), 'cou': ('cou',), 'tronc': ('dos', 'thorax', 'bassin', 'coeur'), 'queue': ('queue',), **{f'{g}_{c}': tuple(n + '_' + c for n in l) for c in 'LR' for g, l in (('bras', ('bras', 'avant')), ('patte_av', ('main', 'doigt0', 'doigt1', 'doigt2', 'doigt3')), ('cuisse', ('cuisse', 'jambe', 'canon')), ('patte_ar', ('patte',)))}}      # for mesures.py
VOISINS = [('tete', 'cou'), ('cou', 'tronc'), ('tronc', 'queue')] + [x for c in 'LR' for x in ((f'bras_{c}', 'tronc'), (f'cuisse_{c}', 'tronc'), (f'bras_{c}', f'patte_av_{c}'), (f'cuisse_{c}', f'patte_ar_{c}'), (f'cuisse_{c}', 'queue'))]
def squelette():
    OS.clear(); X = ('bassin', 'dos1', 'dos2', 'dos3', 'thorax', 'cou1', 'cou2', 'tete')
    for i, n in enumerate(X): OS[n] = (X[i - 1] if i else None, J[n], J[X[i + 1]] if i < 7 else M.TETE @ V((0, -.30, 0)))
    OS['machoire'] = ('tete', M.TETE @ M.GOND, M.TETE @ V((0, -.33, -.15))); OS['coeur'] = ('dos3', J['coeur'], J['coeur'] + V((0, 0, .06)))
    for s, c in ((1, 'L'), (-1, 'R')): e = V((s * M.OEIL.x, M.OEIL.y, M.OEIL.z)); OS['oeil_' + c] = ('tete', M.TETE @ e, M.TETE @ (e + V((s * .043, -.025, .003))))      # looks outwards: the game puts the glow of the eye there
    for c in 'LR':
        for n, p, q in (('omoplate', 'thorax', 'bras'), ('bras', 'omoplate_' + c, 'avant'), ('avant', 'bras_' + c, 'main'), ('main', 'avant_' + c, 'paume'), ('cuisse', 'bassin', 'jambe'), ('jambe', 'cuisse_' + c, 'canon'), ('canon', 'jambe_' + c, 'patte'), ('patte', 'canon_' + c, 'orteils')): OS[f'{n}_{c}'] = (p, J[f'{n}_{c}'], J[f'{q}_{c}'])
        for i in range(4): a, b = M.DOIGTS[f'doigt{i}_{c}']; OS[f'doigt{i}_{c}'] = ('main_' + c, a, b)
    for i in range(8): OS[f'queue{i + 1}'] = (f'queue{i}' if i else 'bassin', M.QUEUE[i], M.QUEUE[i + 1])
    for n in M.CRINS: OS[n] = M.crin(n)
    for noms, P, par in M.LAMBEAUX: OS[noms[0]] = (par, P[0], P[1]); OS[noms[1]] = (noms[0], P[1], P[2])
def chaines():
    """Tail on soft springs, tufts of the mane stiffer, strips that only hang."""
    return [([f'queue{i + 1}' for i in range(8)], M.QUEUE, 'bassin', 260., 9., 1.0)] + [([n], [OS[n][1], OS[n][2]], OS[n][0], 900., 14., 0.) for n in M.CRINS] + [(noms, P, par, 0., 3.2, 9.8) for noms, P, par in M.LAMBEAUX]

NEUTRE = dict(bassin=(0, 0, 0), bassinR=(0, 0, 0), dosR=(0, 0, 0), couR=(0, 0, 0), teteR=(0, 0, 0), gueule=0., genou=0.)
for c in 'LR': NEUTRE.update({'av_' + c: (0, 0, 0), 'avR_' + c: (0, 0, 0), 'ar_' + c: (0, 0, 0), 'arR_' + c: (0, 0, 0), 'epaule_' + c: 0., 'ouvre_' + c: 0.})
def poser(P):
    """av_ and ar_: where the ball of the foot stands, away from rest. avR_ and arR_: (tilt of the hand or of the hind foot around that ball, tilt of the fingers from flat, yaw). ouvre_: fingers spread. genou: knees turned outwards."""
    P = {**NEUTRE, **P}; o = {}; D = lambda n, r=I3: (o[OS[n][0]][0] + o[OS[n][0]][1] @ (OS[n][1] - OS[OS[n][0]][1]), o[OS[n][0]][1] @ r)
    o['bassin'] = (J['bassin'] + V(P['bassin']), rot(*P['bassinR'])); d = P['dosR']
    for n, k in (('dos1', .30), ('dos2', .30), ('dos3', .22), ('thorax', .18)): o[n] = D(n, rot(*(x * k for x in d)))
    o['cou1'] = D('cou1', rot(*(x * .5 for x in P['couR']))); o['cou2'] = D('cou2', rot(*(x * .5 for x in P['couR']))); o['tete'] = D('tete', rot(*P['teteR'])); o['machoire'] = D('machoire', Rx(P['gueule'])); o['coeur'] = D('coeur'); o['oeil_L'] = D('oeil_L'); o['oeil_R'] = D('oeil_R'); reste = {}
    for c in 'LR':
        s = 1 if c == 'L' else -1; k0, p0 = J['paume_' + c], J['main_' + c]; pi, dg, la = P['avR_' + c]; G = k0 + V(P['av_' + c]); Q = Rz(la * s) @ Rx(pi); W = G + Q @ (p0 - k0); avance = (o['thorax'][1].transposed() @ (W - D('omoplate_' + c)[0]) - (p0 - J['omoplate_' + c])).y; o['omoplate_' + c] = D('omoplate_' + c, Rx(max(-20, min(20, avance * 38 + P['epaule_' + c]))))
        S = D('bras_' + c)[0]; s0, e0 = J['bras_' + c], J['avant_' + c]; q0 = V((s * .12, 1, 0)); q = o['thorax'][1] @ q0; E, W1 = ik(S, W, (e0 - s0).length, (p0 - e0).length, q); o['bras_' + c] = (S, cadre(E - S, q) @ cadre(e0 - s0, q0).transposed()); o['avant_' + c] = (E, cadre(W1 - E, q) @ cadre(p0 - e0, q0).transposed()); o['main_' + c] = (W1, Q); reste['av_' + c] = (W - W1).length
        for i in range(4): n = f'doigt{i}_{c}'; o[n] = (D(n)[0], Rz(la * s) @ Rx(dg) @ Rz((1.5 - i) * P['ouvre_' + c] * s * -1))
        k0, h0 = J['patte_' + c], J['canon_' + c]; pi, dg, la = P['arR_' + c]; G = k0 + V(P['ar_' + c]); Q = Rz(la * s) @ Rx(pi); W = G + Q @ (h0 - k0); S = D('cuisse_' + c)[0]; s0, e0 = J['cuisse_' + c], J['jambe_' + c]; q0 = V((s * .10, -1, 0)); q = o['bassin'][1] @ (q0 + V((s * P['genou'], 0, 0)))
        E, W1 = ik(S, W, (e0 - s0).length, (h0 - e0).length, q); o['cuisse_' + c] = (S, cadre(E - S, q) @ cadre(e0 - s0, q0).transposed()); o['jambe_' + c] = (E, cadre(W1 - E, q) @ cadre(h0 - e0, q0).transposed()); o['canon_' + c] = (W1, Q); o['patte_' + c] = (W1 + Q @ (k0 - h0), Rz(la * s) @ Rx(dg)); reste['ar_' + c] = (W - W1).length
    poser.reste = reste; return o                                               # reste: how far a foot is from where it was asked, 0 unless the leg is too short

# the two poses of the mock-up
PROFIL = dict(av_L=(0, -.075, 0), avR_L=(4, 0, 0), av_R=(0, .10, 0), avR_R=(-6, 0, 0), ar_L=(0, .60, .0), arR_L=(40, 0, 0), ar_R=(0, -.13, 0), arR_R=(-8, 0, 0))
TROIS = dict(bassin=(0, .0, .0), av_R=(-.02, -.03, 0), avR_R=(4, 0, 8), av_L=(.10, -.20, 0), avR_L=(10, 0, 10), ar_R=(-.06, .50, 0), arR_R=(40, 0, 6), ar_L=(.04, -.05, 0), couR=(20, 0, -4), teteR=(-6, 0, -10), gueule=0., queue=[(38, 0), (16, 0), (4, 5), (-16, 5), (-26, 5), (-26, 5), (-10, 5), (24, 5)])
