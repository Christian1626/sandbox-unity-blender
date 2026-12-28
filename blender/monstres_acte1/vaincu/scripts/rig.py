"""Skeleton of the Vaincu and the pose built from a few parameters."""
import modele as M; from squelette import *
J = M.J; OS = {}
GROUPES = {'tete': ('tete', 'oeil'), 'tronc': ('cou', 'dos', 'thorax', 'bassin', 'coeur'), 'bouclier': ('bouclier',), 'lance': ('lance',), **{f'{g}_{c}': tuple(n + '_' + c for n in l) for c in 'LR' for g, l in (('bras', ('omoplate', 'bras', 'avant')), ('main', ('main',)), ('cuisse', ('cuisse', 'jambe')), ('patte', ('patte', 'orteil')))}}      # for mesures.py
VOISINS = [('tete', 'tronc'), ('main_L', 'bouclier'), ('main_R', 'lance')] + [x for c in 'LR' for x in ((f'bras_{c}', 'tronc'), (f'cuisse_{c}', 'tronc'), (f'bras_{c}', f'main_{c}'), (f'cuisse_{c}', f'patte_{c}'))]
def squelette():
    OS.clear(); X = ('bassin', 'dos1', 'dos2', 'thorax', 'cou', 'tete'); T, L = M.construire.armes
    for i, n in enumerate(X): OS[n] = (X[i - 1] if i else None, J[n], J[X[i + 1]] if i < 5 else J[n] + V((0, -.10, .24)))
    OS['coeur'] = ('thorax', J['coeur'], J['coeur'] + V((0, 0, .06)))
    for s, c in ((1, 'L'), (-1, 'R')): m = lambda v: V((s * v.x, v.y, v.z)); p = M.TETE @ m(M.OEIL); OS['oeil_' + c] = ('tete', p, p + M.TETE.to_3x3() @ m(M.REGARD) * .05)
    for c in 'LR':
        for n, p, q in (('omoplate', 'thorax', 'bras'), ('bras', 'omoplate_' + c, 'avant'), ('avant', 'bras_' + c, 'main'), ('main', 'avant_' + c, 'paume'), ('cuisse', 'bassin', 'jambe'), ('jambe', 'cuisse_' + c, 'patte'), ('patte', 'jambe_' + c, 'orteil')): OS[f'{n}_{c}'] = (p, J[f'{n}_{c}'], J[f'{q}_{c}'])
        q = J['orteil_' + c]; OS['orteil_' + c] = ('patte_' + c, q, q + V((0, -.16, -.03)))
    g = T @ M.PRISE_B; OS['bouclier'] = ('main_L', g, g + T.to_3x3() @ V((0, -.25, 0))); OS['lance'] = ('main_R', L.translation.copy(), L @ V((0, -M.POINTE, 0)))
    for noms, P, par in M.TOILES:
        par = max(par, key=par.get) if isinstance(par, dict) else par
        for k, n in enumerate(noms): OS[n] = (noms[k - 1] if k else par, P[k], P[k + 1])
def chaines():
    """Rags only: dry, light, they hang and swing."""
    return [(noms, P, max(par, key=par.get) if isinstance(par, dict) else par, 0., 4.5, 9.) for noms, P, par in M.TOILES]
def durs(p):
    """What the cloth does not go through: thighs, shins, belly."""
    o = [(p['bassin'][0] + p['bassin'][1] @ V((0, 0, .10)), p['bassin'][0] - p['bassin'][1] @ V((0, 0, .06)), .165)]
    for c in 'LR':
        a, b, d = p['cuisse_' + c][0], p['jambe_' + c][0], p['patte_' + c][0]; g = (b - a).normalized(); lat = p['bassin'][1] @ V((1, 0, 0)); av = lat.cross(g).normalized(); av = av if av.dot(p['bassin'][1] @ V((0, -1, 0))) > 0 else -av
        o += [(a, b, .215), (b - g * .06, b + g * .06, .235), (b + g * .04, d, .150)]      # the knee plate stands out
        o += [(a + av * .13 + lat * k, b + av * .13 + lat * k, .13) for k in (-.115, .115)]      # two rails: a cloth laid on a round thigh slips off it, between the legs; it stays in the groove
    return o

NEUTRE = dict(bassin=(0, 0, 0), bassinR=(0, 0, 0), dosR=(0, 0, 0), couR=(0, 0, 0), teteR=(0, 0, 0), bouclier=(0, 0, 0), bouclierR=(0, 0, 0), suit_L=0., lance=(0, 0, 0), lanceR=(0, 0, 0), suit_R=0.)
for c in 'LR': NEUTRE.update({'coude_' + c: (0, 0, 0), 'epaule_' + c: (0, 0, 0), 'pied_' + c: (0, 0, 0), 'piedR_' + c: (0, 0, 0), 'orteil_' + c: 0., 'genou_' + c: 0.})
COUDE = {'L': V((.75, .55, -.25)), 'R': V((-.55, .80, .0))}                       # where the elbow points at rest
def poser(P):
    """bouclier: place of the grip away from rest, in the space of the creature; bouclierR: (pitch > 0 leans its top forward, roll, yaw) of the shield. lance: place of the fist away from rest; lanceR: (pitch > 0 lowers the point, roll of the blade, yaw > 0 turns the point to its left), 0 is level and straight ahead. suit_: share of the motion of the chest that they follow. The wrist, the elbow and the shoulder are worked out from there: the fist never leaves the bar.
    epaule_: (up, forward, 0) degrees of the shoulder blade. pied_: sole away from rest; piedR_: (tilt > 0 toes down, roll, yaw outwards); orteil_: toes bent back while the heel rises."""
    P = {**NEUTRE, **P}; o = {}; D = lambda n, r=I3: (o[OS[n][0]][0] + o[OS[n][0]][1] @ (OS[n][1] - OS[OS[n][0]][1]), o[OS[n][0]][1] @ r)
    o['bassin'] = (J['bassin'] + V(P['bassin']), rot(*P['bassinR'])); d = P['dosR']
    for n, k in (('dos1', .30), ('dos2', .35), ('thorax', .35)): o[n] = D(n, rot(*(x * k for x in d)))
    o['cou'] = D('cou', rot(*P['couR'])); o['tete'] = D('tete', rot(*P['teteR']))
    for n in ('coeur', 'oeil_L', 'oeil_R'): o[n] = D(n)
    reste = {}; th = o['thorax']; T, L = M.construire.armes
    for c in 'LR':
        s = 1 if c == 'L' else -1; h, a, _ = P['epaule_' + c]; o['omoplate_' + c] = D('omoplate_' + c, Rz(-a * s) @ Ry(-h * s)); S = D('bras_' + c)[0]; s0, e0, w0 = J['bras_' + c], J['avant_' + c], J['main_' + c]
        n = 'bouclier' if c == 'L' else 'lance'; g0 = OS[n][1]; g = g0 + V(P[n]); k = P['suit_' + c]; Gp = (th[0] + th[1] @ (g - J['thorax'])) * k + g * (1 - k); r = rot(*P[n + 'R']); r = (th[1] @ r).to_quaternion().slerp(r.to_quaternion(), 1 - k).to_matrix() if k else r
        if c == 'L': Q = r @ T.to_3x3().transposed(); A = r @ M.BARRE; A0 = T.to_3x3() @ M.BARRE; o[n] = (Gp, Q)
        else: Q = r @ L.to_3x3().transposed(); A = r @ V((0, -1, 0)); A0 = L.to_3x3() @ V((0, -1, 0)); o[n] = (Gp, Q)
        H0 = M.poing(g0, A0, w0 - e0, s); q0 = COUDE[c]; q = (th[1] @ (q0 + V(P['coude_' + c]))); F = Gp - S
        for _ in range(6): H = M.poing(Gp, A, F, s); W = Gp + H @ M.POIGNET; E, W1, *_x = membre(S, W, s0, e0, w0, q, q0); F = W1 - E      # the hand turns around the bar until it follows the forearm
        E, W1, a_, b_ = membre(S, W, s0, e0, w0, q, q0); o['bras_' + c] = (S, a_); o['avant_' + c] = (E, b_); o['main_' + c] = (W, H @ H0.transposed()); reste['main_' + c] = (W - W1).length; poser.poignet[c] = 90 - math.degrees((W1 - E).angle(A)); poser.coude[c] = math.degrees((S - E).angle(W1 - E))
        pi, ro, la = P['piedR_' + c]; Q = Rz(la * s) @ Rx(pi) @ Ry(ro * s); h0 = J['patte_' + c]; B_ = V((h0.x, J['orteil_' + c].y, 0)); base_ = B_ + V(P['pied_' + c]); W = base_ + Q @ (h0 - B_); S = D('cuisse_' + c)[0]; s0, e0 = J['cuisse_' + c], J['jambe_' + c]; q0 = V((s * .12, -1, 0)); q = o['bassin'][1] @ q0; q = Rz(la * s * .5) @ (q0 + V((s * P['genou_' + c], 0, 0))) * .5 + q * .5
        E, W1, a_, b_ = membre(S, W, s0, e0, h0, q, q0); o['cuisse_' + c] = (S, a_); o['jambe_' + c] = (E, b_); o['patte_' + c] = (W1, Q); reste['pied_' + c] = (W - W1).length; o['orteil_' + c] = D('orteil_' + c, Rx(-P['orteil_' + c]))
    poser.reste = reste; return o                                               # reste: how far a hand or a foot is from where it was asked, 0 unless the limb is too short
poser.poignet = {}; poser.coude = {}

# the two poses of the mock-up; the grip of the shield is at (.33, -.47, 1.33) at rest, the fist of the spear at its place in modele.repos_armes()
PROFIL = dict(bassin=(0, .02, -.05), bassinR=(2, 0, -14), dosR=(5, 0, -30), couR=(4, 0, 20), teteR=(3, 0, 20), pied_L=(-.05, -.32, 0), pied_R=(.05, .42, 0), piedR_R=(0, 0, 8), bouclier=(-.14, -.22, -.04), bouclierR=(5, 0, 8), lance=(.02, .50, .06), lanceR=(24, 0, 6), coude_R=(.0, .3, .2))
TROIS = dict(bassin=(0, .0, -.070), bassinR=(1, 0, -14), dosR=(1, 0, 4), couR=(-2, 0, 2), teteR=(0, 0, 11), pied_L=(.20, -.26, 0), pied_R=(-.24, .20, 0), piedR_L=(0, 0, 14), piedR_R=(0, 0, 30), genou_L=.3, genou_R=.3, bouclier=(.04, -.16, -.01), bouclierR=(5, 0, 26), lance=(-.10, .34, .11), lanceR=(42, 0, -46), coude_R=(-.2, 0, .1))
