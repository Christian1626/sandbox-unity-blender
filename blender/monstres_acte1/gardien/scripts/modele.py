"""Gardien enchaine: mummified titan, about 10.5 m, chained to two pieces of the castle wall. Mock-up b5-gardien-enchaine.png. Metres, looks towards -Y, z up.
This file holds the measures: joints, lines of the limbs, cage, blocks, chains. corps.py carves the skin, bloc.py the stones, fer.py hammers the iron and hangs the cloth, jeu.py puts them together.
Rest pose: arms half open (between hanging and raised), knees a little bent, blocks on the ground, all the spare chain hidden inside the wrist irons."""
import sys, os, math
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, '..', '..', 'commun')]
from mathutils import Vector as V, Matrix
NOM = 'Gardien'; LUEUR = .05; TR = os.path.join(ICI, '..', 'travail')
rad = math.radians; BAS = V((0, 0, -1))

def cr(P, t):
    n = len(P) - 1; i = min(max(int(t), 0), n - 1); u = t - i; a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n)]
    return ((b * 2) + (c - a) * u + (a * 2 - b * 5 + c * 4 - d) * u * u + (b * 3 - a - c * 3 + d) * u * u * u) * .5
# ------------------------------------------------------------ trunk: a tube along the bent spine, from the hips (0) to the head (9)
#          y      z     half width, back, front (across the spine)
COUPES = [V(c) for c in ((.12, 6.45, .58, .42, .40), (.06, 6.95, .66, .46, .46), (.0, 7.35, .50, .40, .46), (-.14, 7.80, .60, .52, .60), (-.46, 8.36, .90, .74, .96), (-1.02, 8.86, 1.04, .86, 1.16), (-1.70, 9.18, 1.0, .78, 1.06), (-2.35, 9.30, .62, .50, .60), (-2.86, 9.24, .33, .33, .36), (-3.25, 9.10, .27, .27, .30))]
def corps(t):
    """Centre, direction of the back, half width, back, front, metres for one unit of t."""
    t = min(max(t, 0), 9); c = cr(COUPES, t); d = cr(COUPES, min(t + .1, 9)) - cr(COUPES, max(t - .1, 0)); l = math.hypot(d[0], d[1]); return V((0, c[0], c[1])), V((0, d[1] / l, -d[0] / l)), c[2], c[3], c[4], l / (min(t + .1, 9) - max(t - .1, 0))
def surf(t, a, k=1.):
    """Point of the skin. a in degrees, 0 on the back, 90 on the left side, 180 on the belly."""
    a = rad(a); c, h, w, b, f, _ = corps(t); return c + V((w * math.sin(a) * k, 0, 0)) + h * ((b if math.cos(a) > 0 else f) * math.cos(a) * k)
def dehors(t, a):
    u = surf(t, a + 2) - surf(t, a - 2); d = surf(min(t + .1, 9), a) - surf(max(t - .1, 0), a); n = d.cross(u).normalized(); return n if n.dot(surf(t, a) - corps(t)[0]) > 0 else -n
CENTRES = [('bassin', .8), ('dos1', 2.1), ('dos2', 3.2), ('dos3', 4.3), ('thorax', 5.9), ('cou1', 7.7), ('cou2', 8.6)]
def os_corps(t):
    if t <= CENTRES[0][1]: return {'bassin': 1.}
    for (a, p), (b, q) in zip(CENTRES, CENTRES[1:]):
        if t < q: u = (t - p) / (q - p); u = u * u * (3 - 2 * u); return {a: 1 - u, b: u}
    return {'cou2': 1.}
J = {n: corps(t)[0] for n, t in dict(bassin=.8, dos1=1.6, dos2=2.7, dos3=3.8, thorax=4.9, cou1=7.1, cou2=8.1, tete=9.).items()}
J['coeur'] = V((0, -.98, 8.50))
COTES = dict(omoplate=(.42, -2.02, 9.50), bras=(1.24, -1.75, 9.28), avant=(2.84, -1.58, 7.16), main=(3.55, -2.12, 4.80), paume=(3.70, -2.28, 4.18), cuisse=(.46, .05, 6.62), jambe=(.84, -.55, 3.68), patte=(.98, .16, .86), orteil=(1.12, -.85, .30))
for k, (x, y, z) in COTES.items(): J[k + '_L'] = V((x, y, z)); J[k + '_R'] = V((-x, y, z))
def cote(c): return 1 if c == 'L' else -1

class Ligne:
    """A limb seen as one smooth line, its thickness and a frame that does not spin. a: 0 in front (-Y), 90 outwards, 180 behind."""
    def __init__(s, P, r, sens, ref=(0, -1, 0), n=96):
        s.P, s.r, s.n, s.s = [V(p) for p in P], r, len(P) - 1, sens; h = V(ref); s.T = []
        for i in range(n + 1):
            u = i * s.n / n; d = (cr(s.P, min(u + .05, s.n)) - cr(s.P, max(u - .05, 0))).normalized(); h = (h - d * h.dot(d)).normalized(); x = d.cross(h); x = x if x.x * sens > 0 else -x; s.T.append((cr(s.P, u), d, h.copy(), x))
        s.m = n; s.L = sum((a[0] - b[0]).length for a, b in zip(s.T, s.T[1:]))
    def f(s, u): i = min(max(round(u / s.n * s.m), 0), s.m); return s.T[i]
    def p(s, u): return cr(s.P, min(max(u, 0), s.n))
    def vers(s, u, a): _, _, h, x = s.f(u); a = rad(a); return h * math.cos(a) + x * math.sin(a)
    def ray(s, u): return cr(s.r, min(max(u, 0), s.n))
    def peau(s, u, a, k=1.): return s.p(u) + s.vers(u, a) * s.ray(u) * k
def ligne_bras(c):
    """0 root, 1 shoulder, 3.5 elbow, 7 wrist."""
    S, E, W = (J[n + '_' + c] for n in ('bras', 'avant', 'main')); s = cote(c); o = V((s, 0, 0)); d, f = (E - S).normalized(), (W - E).normalized()
    return Ligne([S - d * .42 + V((-s * .20, 0, .05)), S, S.lerp(E, .36) + V((s * .03, .03, .04)), S.lerp(E, .80) + V((0, .03, .01)), E.lerp(W, .10) + V((s * .02, .02, 0)), E.lerp(W, .42) + o * .03, E.lerp(W, .80), W], [.42, .50, .37, .235, .275, .300, .200, .215], s)
def ligne_jambe(c):
    """0 hip bone, 1 hip, 3.2 knee, 7 ankle."""
    H, G, P = (J[n + '_' + c] for n in ('cuisse', 'jambe', 'patte')); s = cote(c)
    return Ligne([H + V((-s * .05, 0, .42)), H, H.lerp(G, .42) + V((s * .11, -.21, 0)), H.lerp(G, .88) + V((s * .03, -.07, 0)), G.lerp(P, .10) + V((0, .02, 0)), G.lerp(P, .36) + V((s * .06, .25, 0)), G.lerp(P, .74) + V((0, .13, 0)), P + V((0, 0, .10))], [.50, .56, .47, .262, .262, .335, .205, .168], s)      # thigh that bows out and forwards, big knee, dry calf behind the shin, thin ankle
LB = {c: ligne_bras(c) for c in 'LR'}; LJ = {c: ligne_jambe(c) for c in 'LR'}
def os_ligne(L, u, coude, noms, large=.55):
    """Bones of a limb at u; coude: where the joint is, noms: (above, below)."""
    k = min(max((u - coude + large) / (2 * large), 0), 1); k = k * k * (3 - 2 * k); return {noms[0]: 1 - k, noms[1]: k} if 0 < k < 1 else {noms[1] if k else noms[0]: 1.}

# ------------------------------------------------------------ hands
def main_repere(c):
    """Matrix of the hand: x towards the thumb side, y towards the finger tips, z out of the back of the hand."""
    W, K = J['main_' + c], J['paume_' + c]; d = (K - W).normalized(); s = cote(c); pouce = V((0, -1, 0)); pouce = (pouce - d * d.dot(pouce)).normalized(); dos = pouce.cross(d) * 1.; dos = dos if dos.x * s > 0 else -dos; m = Matrix((pouce, d, dos)).transposed().to_4x4(); m.translation = W; return m
# finger: side, start along the hand, angle of spread, lengths of its three bones, thickness, how much each joint is bent at rest
DOIGTS = [(.215, .60, 9, (.36, .27, .21), .066, (14, 20, 16)), (.075, .66, 2, (.40, .30, .23), .068, (12, 18, 16)), (-.070, .64, -5, (.37, .28, .22), .064, (14, 20, 18)), (-.200, .56, -13, (.30, .23, .19), .058, (18, 22, 18)), (.235, .22, 46, (.30, .27, .22), .072, (8, 16, 20))]
def doigt(c, i):
    """Joints of finger i (0 index ... 3 little finger, 4 thumb), the axis around which it closes (positive angle), its thickness."""
    M = main_repere(c); x, y, e, L, r, plis = DOIGTS[i]; e = rad(e); p = V((x, y, -.01)); d = V((math.sin(e), math.cos(e), 0)); axe = V((-math.cos(e), math.sin(e), 0))
    if i == 4: p.z = -.05; d = V((.66, .72, -.22)).normalized(); axe = d.cross(V((-.35, .25, -.9))).normalized()
    P = [p]; a = 0
    for l, q in zip(L, plis): a += rad(q); P.append(P[-1] + (Matrix.Rotation(a, 3, axe) @ d) * l)
    m = M.to_3x3(); return [M @ q for q in P], (m @ axe).normalized() * (1 if m.determinant() > 0 else -1), r
# ------------------------------------------------------------ feet: roots spread on the ground. angle from the front (> 0 outwards), reach, thickness, bone
RACINES = [(-21, 1.98, .125, 'orteil1'), (-5, 2.12, .135, 'orteil1'), (10, 2.06, .130, 'orteil2'), (25, 1.84, .120, 'orteil3'), (43, 1.46, .105, 'orteil3'), (118, .92, .110, 'patte'), (166, 1.02, .125, 'patte'), (205, .86, .110, 'patte'), (-82, .74, .100, 'patte')]
# ------------------------------------------------------------ head and its cage
TETE = Matrix.Translation((0, -3.62, 8.86)) @ Matrix.Rotation(rad(12), 4, 'X')      # middle of the cage; it looks along -Y, nose a little down
ECH = 1.24                                                                      # the head fills its cage, its dome stands above the upper hoop
CRANE = Matrix.Translation((0, 0, -.10)) @ Matrix.Scale(ECH, 4)
OEIL = V((.158 * ECH, -.392 * ECH, -.10 + .070 * ECH)); REGARD = V((.16, -1, -.04)).normalized(); AMANDE = (.150, .056, 14)      # close to the bars, so that a bar cuts an eye without hiding it; half width, half height, slant in degrees (outer end up)
CAGE_R, CAGE_H = .50, .84                                                       # inner radius, half height
CERCLES = ((.36, .19), (-.88, .14))                                             # the two hoops: height (-1 to 1), width
N_BARRES = 16; AVANT = [-3, -2, -1, 0, 1, 2, 3]                                # the seven bars that open, numbered from the middle of the face, > 0 towards its left
def barre(i, h, k=1.):
    """Point of the barrel at height h (-1 to 1) on bar i, k times its radius."""
    a = i * math.tau / N_BARRES; r = CAGE_R * (1.02 + .06 * (1 - h * h) - .20 * max(-h, 0) ** 2) * k; return V((r * math.sin(a), -r * 1.06 * math.cos(a), CAGE_H * h))
DOME = .35                                                                      # how far the bars rise above the upper hoop before they meet over the skull
def dome(i, e, k=1.):
    """Point of the closed top on bar i, e degrees up from the upper hoop (90: the crown)."""
    p = barre(i, CERCLES[0][0], k); c = math.cos(rad(e)); return V((p.x * c, p.y * c, p.z + DOME * k * math.sin(rad(e))))
# ------------------------------------------------------------ chains
PAS, LONG, FIL = .37, .575, .070                                                # metres from one link to the next, length of a link, radius of its iron
N_LONG, N_BRIDE = 22, 7                                                        # links of the long chain (hidden in the wrist iron at rest) and of each leg of the bridle
FER_U = 6.52                                                                   # where the wrist iron sits on the forearm line
def fer_poignet(c):
    """Matrix of the wrist iron: y along the forearm towards the hand, z out of the back of the hand."""
    W, E = J['main_' + c], J['avant_' + c]; d = (W - E).normalized(); z = main_repere(c).to_3x3() @ V((0, 0, 1)); z = (z - d * d.dot(z)).normalized(); x = d.cross(z); m = Matrix((x, d, z)).transposed().to_4x4(); m.translation = LB[c].p(FER_U); return m
BOUCHE = V((0, .34, -.30)); RESERVE = V((0, -.10, -.12))                       # in this matrix: where the chain comes out, under the palm; where the hidden links wait
def fer_cheville(c): L = LJ[c]; m = Matrix.Rotation(rad(cote(c) * 8), 4, 'Z'); m.translation = L.p(6.55) + V((0, 0, .02)); return m
# ------------------------------------------------------------ blocks: x wide, y deep, z high, origin in the middle of the top
HAUT_BLOC = 3.12; BLOC = V((2.35, 2.0, 2.65)); ANCRES = (V((-.80, 0, .10)), V((.80, 0, .10)))
def bloc_repos(c): s = cote(c); m = Matrix.Rotation(rad(s * 12), 4, 'Z'); m.translation = V((s * 4.35, -2.35, HAUT_BLOC)); return m
TOILES = []                                                                    # chains of the rags: (bones, rest points, parent), filled by fer.py
