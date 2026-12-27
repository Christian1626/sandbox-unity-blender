"""Noye: drowned giant of rotten wood and sludge that comes out of the black lake. Mock-up m2-noye.png. Rest pose: stooped, arms hanging in front, both root bases on the ground."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'commun'))
from formes import *
import formes as F

NOM = 'Noye'; LUEUR = .45      # LUEUR: share of the light of the heart in scene.py, and of its glints: wet skin sends back more of it than bark
DETAIL = {'tete': 1.9, 'main': 1.1, 'doigt': 1.25, 'rideau': .6, 'racine': .75, 'patte': .75, 'jambe': .85}      # size in the atlas
BAS = V((0, 0, -1))
# ------------------------------------------------------------ body: a tube along the bent spine, from the hips (0) to the nape (9)
#          y     z     half width, back, front
COUPES = [V(c) for c in ((.05, 1.24, .130, .10, .10), (.07, 1.42, .190, .15, .13), (.07, 1.58, .140, .14, .11), (.02, 1.75, .205, .18, .16), (-.12, 1.93, .270, .23, .21), (-.31, 2.11, .325, .27, .20), (-.52, 2.23, .315, .28, .185), (-.73, 2.265, .190, .19, .15), (-.90, 2.265, .120, .125, .12), (-1.03, 2.25, .085, .09, .09))]
def corps(t):
    """Centre, direction of the back, half width, depth of the back, depth of the front, metres for one unit of t."""
    t = min(max(t, 0), 9); c = cr(COUPES, t); d = cr(COUPES, min(t + .1, 9)) - cr(COUPES, max(t - .1, 0)); l = math.hypot(d[0], d[1]); return V((0, c[0], c[1])), V((0, d[1] / l, -d[0] / l)), c[2], c[3], c[4], l / (min(t + .1, 9) - max(t - .1, 0))
def surf(t, a, k=1.):
    """Point of the skin. a in degrees, 0 on the back, 90 on the left side, 180 on the belly."""
    a = math.radians(a); c, h, w, b, f, _ = corps(t); return c + V((w * math.sin(a) * k, 0, 0)) + h * ((b if math.cos(a) > 0 else f) * math.cos(a) * k)
def dehors(t, a):
    u = surf(t, a + 2) - surf(t, a - 2); d = surf(t + .1, a) - surf(t - .1, a); n = d.cross(u).normalized(); return n if n.dot(surf(t, a) - corps(t)[0]) > 0 else -n
CENTRES = [('bassin', 1.), ('dos1', 2.), ('dos2', 3.), ('dos3', 4.), ('thorax', 5.4), ('cou1', 7.3), ('cou2', 8.4)]
def os_corps(t):
    if t <= 1: return {'bassin': 1.}
    for (a, p), (b, q) in zip(CENTRES, CENTRES[1:]):
        if t < q: u = (t - p) / (q - p); u = u * u * (3 - 2 * u); return {a: 1 - u, b: u}
    return {'cou2': 1.}

J = {n: corps(t)[0] for n, t in dict(bassin=1., dos1=1.6, dos2=2.6, dos3=3.6, thorax=4.6, cou1=6.8, cou2=7.8, tete=9.).items()}
J['coeur'] = V((0, -.40, 1.94))
COTES = dict(omoplate=(.10, -.42, 2.28), bras=(.40, -.50, 2.19), avant=(.76, -.27, 1.70), main=(.83, -.72, 1.00), paume=(.860, -.81, .785), cuisse=(.16, .05, 1.36), jambe=(.27, -.30, .93), patte=(.31, .07, .26), base=(.31, .09, .0))
for k, (x, y, z) in COTES.items(): J[k + '_L'] = V((x, y, z)); J[k + '_R'] = V((-x, y, z))
TETE = Matrix.Translation(J['tete']) @ Matrix.Rotation(math.radians(50), 4, 'X') @ Matrix.Diagonal((1.30, 1.06, 1.12, 1))   # skull laid out along -Y, then widened and lowered
OEIL = V((.080, -.150, .030)); REGARD = V((.88, -.42, .20)).normalized()        # left eye, in the skull, and where it looks

def teinte(noir=.55, os=0., vase=.14, algue=.05, vert=0.):
    x = R(0, 1)
    for p, m in ((os, 'OSM'), (vase, 'VASE'), (algue, 'ALGUE'), (vert, 'VERDI'), (noir, 'POURRI')):
        if x < p: return m
        x -= p
    return 'TREMPE'
def plume(t, a, l, w, mat, leve=.10, biais=0., os_=None, k0=.86, pend=0., **q):
    """Strand lying on the body, root towards the head, tip towards the rump. biais in degrees: slides down the side; pend: the end hangs."""
    P, N = [], []; b = math.radians(biais); s = 1 if a >= 0 else -1; u, v = t, a
    for k in range(4):
        f = k / 3; P.append(surf(u, v, k0 + .17 * min(f * 2, 1)) + dehors(u, v) * leve * l * f * f * 2 + BAS * pend * l * f * f); N.append(dehors(u, v)); c = corps(u); ray = max((c[3] + c[4]) / 2, c[2]); u = max(u - l / 3 * math.cos(b) / c[5], 0); v += s * math.degrees(l / 3 * math.sin(b) / ray)
    lame(P, N, w * (.6 if mat == 'ALGUE' else .8 if mat == 'VERDI' else 1), os_ or os_corps(t - l * .3 / corps(t)[5]), mat, **q)
def meche(p, d, l, w, N, os_, mat, tombe=.5, **q):
    """Strand that starts along d and ends up hanging."""
    p, d, N = V(p), V(d).normalized(), V(N).normalized(); P = [p]
    for k in range(3): P.append(P[-1] + d * l / 3); d = (d + BAS * tombe).normalized()
    lame(P, N, w * (.6 if mat == 'ALGUE' else 1), os_, mat, **q)
def noeud(p, d, r, l, os_, gouttes=1, long=.10, mat='POURRI'):
    """Knuckle: swollen wood, wrapped in a rag of sludge that drips."""
    p, d = V(p), V(d).normalized(); h, x = base(d, (R(-1, 1), R(-1, 1), .1)); o = (h * R(-1, 1) + x * R(-1, 1)) * r * .14; tube([p - d * l * .62, p - d * l * .18 + o, p + d * l * .20 + o * .6, p + d * l * .66], [r * .72, r * R(1.10, 1.22), r * R(1.0, 1.12), r * .70], os_, mat, seg=7, sub=1, bouts=('rond', 'rond'), bosses=.13, sale=(.5, .4))
    a = R(0, tau); u = h * math.cos(a) + x * math.sin(a); lame([p - d * l * .7 + u * r * .75, p + u * r * 1.10, p + d * l * R(.6, 1.0) + u * r * .92, p + d * l * R(1.1, 1.7) + u * r * .84], u, r * R(1.0, 1.5), os_, 'VASE', e=r * .30, n=1, dents=.6, talon=.5)
    for i in range(gouttes): a += R(1.2, 3.); u = h * math.cos(a) + x * math.sin(a); coulure(p + u * r * .9, long * R(.6, 1.3), r * R(.16, .26), os_, 'VASE', n=4, seg=4, goutte=.006 if R(0, 1) < .4 else 0.)
def gaine(p, d, r, l, os_, mat='VASE', gouttes=2, long=.10):
    """Collar of sludge around a joint, and what drips from it."""
    p, d = V(p), V(d).normalized(); h, x = base(d, (R(-1, 1), R(-1, 1), .1)); tube([p - d * l * .5, p - d * l * .2, p + d * l * .15, p + d * l * .5], [r * .92, r * R(1.05, 1.2), r * R(1.0, 1.18), r * .86], os_, mat, seg=7, sub=1, bouts=('rond', 'rond'), bosses=.16, sale=(.5, .4))
    for i in range(gouttes): a = R(0, tau); coulure(p + (h * math.cos(a) + x * math.sin(a)) * r * .85 + d * l * R(-.2, .4), long * R(.5, 1.2), r * R(.14, .24), os_, mat, n=4, seg=4, goutte=.006 if i % 2 else 0.)

def torse():
    for ts in ((.0, .5, 1., 1.5, 2., 2.4), (5.6, 5.9, 6.3, 6.8, 7.4, 8.2, 9.)): coque([[surf(t, a, {2.4: .45, 5.6: .45, 5.9: .74}.get(t, .82)) for a in range(0, 360, 40)] for t in ts], lambda p: os_corps(min(range(91), key=lambda k: (corps(k / 10)[0] - V((0, p.y, p.z))).length) / 10), 'SOMBRE', sale=.6)
    coque([[surf(t, a, .84) for a in (-64 + R(-12, 10), -42, -21, 0, 21, 42, 64 + R(-10, 12))] + [surf(t, a, .60) for a in (52, 20, -20, -52)] for t in (2., 2.6, 3.2, 3.8, 4.4, 5., 5.5)], lambda p: os_corps(min(range(20, 56), key=lambda k: (surf(k / 10, 0, .7) - V((0, p.y, p.z))).length) / 10), 'SOMBRE')      # wall of the back, behind the heart
    # heart: a lump of light and its torn membranes, hung between the ribs
    c = J['coeur']; coque([[c + V((math.sin(i * tau / 8) * r * .72 * R(.7, 1.25), math.cos(i * tau / 8) * r * .72 * R(.7, 1.2) + z * -.30, z * .9)) for i in range(8)] for z, r in ((-.27, .014), (-.19, .055), (-.10, .095), (.0, .125), (.09, .110), (.16, .070), (.23, .018))], 'coeur', 'COEUR', lueur=lambda p: R(.05, .25))
    for i in range(22):
        t = 3.0 + 2.6 * ((i * .618) % 1); a = R(75, 178) * signe(); d = R(-.35, .35); P = [surf(t + d * (f - .5), a + (f - .5) * 52, .66 + .10 * math.sin(f * 3)) for f in (0, .5, 1)]; lame(P, dehors(t, a), R(.055, .100), os_corps(t), 'COEUR', e=.010, n=1, dents=.55, talon=.06, lueur=R(.05, .35))
    for i in range(11): z = -.20 + .034 * i; x = R(.07, .16) * (1 if i % 2 else -1); p = c + V((x, -R(.03, .10), z)); tube([p, p.lerp(c, .55) + V((0, -.085, z * .4)), c + V((-x * R(.3, .9), -.080, z + R(-.10, .10)))], [.022, .015, .006], 'coeur', 'POURRI', seg=4, sub=2, bosses=.25)      # black veins hold it
    for i in range(12): t = R(3., 5.2); a = R(60, 100) * signe(); tube([surf(t, a, .85), surf(t + R(-.3, .3), a * 1.4, .55), surf(t + R(-.4, .4), a * 1.75, .85)], [.013, .009, .005], os_corps(t), 'POURRI', seg=4, sub=1)
    # ribs, almost level, thick, broken in front of the heart
    for s in (-1, 1):
        for i, (z, y, w, d, t) in enumerate(((2.045, -.36, .262, .27, 4.8), (1.925, -.29, .272, .265, 4.2), (1.810, -.20, .258, .235, 3.6), (1.700, -.11, .228, .200, 3.0), (1.605, -.04, .185, .160, 2.4))):
            fin = ((140, 158, 146, 156, 138), (134, 160, 148, 142, 150))[s > 0][i]; P = [V((s * w * math.sin(a), y + d * math.cos(a), z - .052 * (1 - math.cos(a)) + .012 * math.sin(a * 5 + i))) for a in (math.radians(28 + (fin - 28) * k / 5) for k in range(6))]
            tube(P, [.022, .027, .0295, .0290, .0275, .0220], os_corps(t), 'OSC', seg=6, sub=1, aplati=1.12, haut=(0, 0, 1), bouts=('plat', 'plat'), sale=(.30, .0), bosses=.15, lueur=.012)
            e = P[-1]; d_ = (P[-1] - P[-2]).normalized(); lame([e - d_ * .03, e + d_ * .015 + V((0, 0, .006)), e + d_ * R(.035, .060)], (0, 0, 1), .042, os_corps(t), 'OSC', n=1, talon=.95, sale=(.2, .0))
            k = 2 + (i + (s > 0)) % 3; gaine(P[k], P[k] - P[k - 1], .031, .024, os_corps(t), gouttes=1, long=.09)      # sludge tied around them
    # belly: a leaning trunk from the hips to the breast, and tendons
    faisceau(V((.03, .02, 1.42)), V((-.035, -.215, 1.80)), .070, .050, melange('bassin', 'dos2', .1, .9), (0, -1, 0), n=8, eclats=3, noir=.35, mats=('POURRI', 'TREMPE'), longs=(.6, 1.))
    for x0, x1, z1 in ((-.10, -.15, 1.72), (.11, .13, 1.70), (.08, .03, 1.86), (-.06, -.10, 1.62)): tube([V((x0, -.03, 1.42)), V((x0 * .8, -.10, 1.56)), V((x1, -.16, z1))], [.022, .015, .010], melange('bassin', 'dos2', .1, .9), 'POURRI', seg=5, sub=2, bosses=.25)
    # shingles, from the rump to the nape: each row covers the root of the one behind it; the flanks stay open around the heart
    for j in range(21):
        t = 1.3 + j * .36; c = corps(t); tour = 14 if t < 6.7 else 10; ouvert = 2.2 < t < 5.3
        for i in range(tour):
            a = -180 + 360 * (i + .5 * (j % 2) + R(-.3, .3)) / tour; a = (a + 180) % 360 - 180; b = abs(a)
            if ouvert and b > (74 if t < 4.4 else 88) + R(-10, 8): continue
            if 5.2 < t < 6.0 and b > 140: continue                              # the light of the heart comes out under the throat
            l = R(.20, .33) * (.72 if t > 6.7 else 1) * (.6 if b > 100 else 1); w = (c[3] + c[2]) * tau / 2 / tour * R(1.0, 1.5); plume(t, a, l, w, teinte(.30 if t > 4 else .14, .03 if b < 60 else 0, .10, .05 if t > 4 else .14, .30 if t > 4 else .54), leve=R(.0, .09), biais=R(5, 40) if b > 25 else R(-15, 25), pend=.15 if b > 90 else 0, plis=2 if i % 3 == 0 else 1, n=2 if l > .22 else 1)
    for i in range(14): a = R(25, 118) * (1 if i % 2 else -1); plume(R(1.9, 2.8), a, R(.42, .60), R(.050, .080), teinte(.14, 0, .12, .10, .58), leve=R(.02, .07), biais=R(-10, 15), k0=.92, pend=.35, n=2, plis=2, large=.3, talon=.4)      # coat of bark that falls from the small of the back over the hips
    # mane: long soaked strands thrown from the nape over the shoulders and the breast
    for i in range(46):
        t = 5.8 + 2.9 * ((i * .618 + .3) % 1); a = R(18, 84) * (1 if i % 2 else -1); l = R(.26, .42) * (.62 if t > 7.6 else 1); plume(t, a, l, R(.036, .062), teinte(.32, 0, .16, .12, .20), leve=R(.02, .12), biais=R(48, 88), k0=.94, pend=R(.10, .45), n=2 if i % 2 else 1, large=.30, talon=.55, plis=2 if i % 3 == 0 else 1)
    for i in range(20):      # they fall on the ribs from the collar
        a = R(92, 176) * (1 if i % 2 else -1); t = R(6.0, 7.4); p = surf(t, a, .98); n = dehors(t, a); meche(p, n * .5 + V((0, .2, -.6)), R(.10, .24) * (.6 if abs(a) > 150 else 1), R(.028, .048), n, os_corps(t), teinte(.30, 0, .24, .22, .12), tombe=.9, n=1)
    # crest of splinters swept back; the great ones stand on the right shoulder
    for i in range(18): t = 3.4 + 4.6 * ((i * .618 + .13) % 1); f = math.exp(-((t - 5.8) / 1.3) ** 2); plume(t, R(-34, 34), R(.13, .20) + .08 * f, R(.036, .056), teinte(.40, 0, .08), leve=R(.12, .26) + .16 * f, k0=.86, n=2, large=.25, e=.020, tourne=R(-50, 50))
    for t, a, l, w, d in ((6.1, -38, .44, .060, (-.62, .80, .30)), (5.7, -58, .40, .050, (-.82, .62, .16)), (6.4, -14, .40, .050, (-.30, .86, .62)), (6.9, 6, .34, .040, (-.12, .62, .85)), (5.4, -24, .36, .055, (-.42, .95, .45)), (6.0, 44, .30, .046, (.62, .85, .42)), (6.6, 30, .27, .038, (.35, .75, .70)), (5.2, 20, .30, .046, (.25, 1., .42)), (5.0, -66, .30, .040, (-.85, .75, -.05)), (7.4, -8, .22, .030, (-.05, .5, .9))):
        p = surf(t, a, .86); d = V(d).normalized(); o = V((R(-1, 1), R(-1, 1), R(-1, 1))) * l * .06; P = [p, p + d * l * .35 + o, p + d * l * .72 - o * .6 + V((0, 0, .012)), p + d * l * 1.12]; tube(P, [w * .46, w * .42, w * .27, .002], os_corps(t), 'TREMPE' if w > .045 else 'POURRI', seg=5, sub=2, cretes=.16, bosses=.22, sale=(.7, .1))      # broken branch, never a flat triangle
        for f, k in ((.30, .34), (.52, .22)): u = (d.cross(V((R(-1, 1), R(-1, 1), R(-1, 1))))).normalized(); q = p + d * l * f + u * w * .22; tube([q, q + d * l * k * .5 + u * w * .30, q + d * l * k + u * w * R(.5, .9)], [w * .20, w * .14, .001], os_corps(t), 'POURRI', seg=4, sub=1, bosses=.2)      # fibre that peels off it
        gaine(p + d * l * .22, d, w * .55, .06, os_corps(t), gouttes=1, long=.09)
    # hip bones: broken wings on each side, a pale shard hanging in the middle
    for s in (-1, 1):
        for p0, p1, w in (((.055, -.135, 1.410), (.240, -.175, 1.655), .088), ((.125, -.150, 1.385), (.305, -.105, 1.570), .074), ((.030, -.150, 1.430), (.120, -.200, 1.590), .050)):
            p0, p1 = V((s * p0[0], *p0[1:])), V((s * p1[0], *p1[1:])); lame([p0, p0.lerp(p1, .4) + V((s * .012, -.020, 0)), p1], (s * .3, -1, .15), w * (1 if s < 0 else .85), 'bassin', 'OSC', e=w * .42, n=3, large=.45, talon=.8, plis=2, dents=.30, sale=(.35, .0))
    for x, l, w in ((-.045, .27, .056), (.020, .36, .050), (.070, .23, .040)): meche((x, -.135, 1.42), (x, -.25, -1), l, w, (x, -1, 0), 'bassin', 'OSC' if w > .052 else 'OSM' if w > .045 else 'TREMPE', tombe=.4, n=3, plis=2, sale=(.45, .30))

def bras(s):
    c = 'L' if s > 0 else 'R'; S, E, W, K = (J[n + '_' + c] for n in ('bras', 'avant', 'main', 'paume')); br, av, ma = ('bras_' + c, 'avant_' + c, 'main_' + c); om = 'omoplate_' + c; out = V((s, 0, 0)); up = V((0, 0, 1))
    tube([surf(6, s * 55, .55), S + V((-s * .06, 0, .03)), S], [.13, .14, .115], om, 'SOMBRE', seg=8, sub=1, bouts=('rond', 'rond'))
    # shoulder: soaked strands thrown over it, longer behind; a black plate of bark on the front
    d = (E - S).normalized()
    for i in range(28):
        a = -115 + 230 * ((i * .618) % 1) + R(-6, 6); u = V((s * math.cos(math.radians(a)), math.sin(math.radians(a)), .35)).normalized(); f = (i % 4) / 3; p = S + up * (.10 - .10 * f) - out * (.10 - .10 * f) + u * (.045 + .075 * f); w_ = melange(om, br, -.2, .5) if f < .5 else br; l = R(.24, .42)
        dr = (u * (.55 - .4 * f) + d * .8).normalized(); P = [p, p + dr * l * .33 + u * .012, p + (dr + d).normalized() * l * .68 + u * .012, p + (dr * .5 + d * 1.2).normalized() * l + u * R(.0, .03)]; lame(P, u, R(.040, .066), w_, teinte(.36, 0, .14, .08, .16), n=2, plis=2 if i % 2 else 1)
    q = S + V((-s * .015, -.135, .015)); plaque([q + out * s * 0 + V((x * s, y, z)) for x, y, z in ((-.10, .0, .07), (-.02, -.012, .10), (.08, .02, .06), (.10, .03, -.03), (.03, .0, -.12), (-.06, -.01, -.09), (-.11, .01, -.01))], .030, om, 'VASE', dehors=(s * .25, -1, .25), dents=.34, bosse=1.15)
    faisceau(S + V((0, 0, .02)), E, .105, .078, br, (s, 0, 0), n=9, eclats=5, longs=(.6, 1.), noir=.42, coeur=melange(om, br, -.1, .25), mats=('POURRI', 'TREMPE'), gonfle=1.06, vrille=.5)
    faisceau(E, W, .070, .064, av, (s, 0, 0), n=7, eclats=6, longs=(.72, 1.02), noir=.22, mats=('POURRI', 'TREMPE'), gonfle=1.22, vrille=.55, larg=(.80, 1.25))
    f = (W - E).normalized(); L = (W - E).length; h, x = base(f, (s, 0, 0))
    noeud(E, d + f, .086, .13, {br: .5, av: .5}, gouttes=3, long=.18); noeud(W - f * .02, f, .076, .085, {av: .5, ma: .5}, gouttes=3, long=.16)
    for i in range(3): a = i * 2.1 + R(-.4, .4); u = h * math.cos(a) + x * math.sin(a); lame([E + f * L * .72 + u * .078, E + f * L * .90 + u * .092, W + f * .03 + u * .088], u, R(.05, .075), av, 'TREMPE' if i else 'POURRI', n=2, plis=2, talon=.7)      # the bones of the forearm cover the wrist
    for a, l, w in ((2.6, .24, .058), (3.6, .19, .046), (1.7, .17, .042), (.6, .13, .036)): u = h * math.cos(a) + x * math.sin(a); p = E + f * .06 + u * .045; lame([p, p - f * l * .4 + u * .035, p - f * l + u * .070], u, w, av, 'TREMPE', e=w * .6, n=2, talon=1.)      # broken wood sticks out of the elbow
    for i in range(9): a = R(0, tau); u = h * math.cos(a) + x * math.sin(a); p = E + f * L * R(.12, .72) + u * .078; l = R(.12, .24); lame([p, p + f * l * .5 + u * .014, p + f * l + u * R(.012, .040)], u, R(.024, .040), av, teinte(.35, 0, .2, .08), n=1)
    for i in range(6): a = R(-.9, .9); u = h * math.cos(a) + x * math.sin(a); p = S.lerp(E, R(.35, .8)) + u * .085; racine(p, u - up, R(.08, .16), .006, br, 'ALGUE', n=3)
    main(s, c, W, K, f)

DOIGTS = {}
def main(s, c, W, K, f):
    """Three huge fingers and a thumb turned to the body, three bones each, hooked towards the palm."""
    ma = 'main_' + c; d = (K - W).normalized(); lat = V((s, 0, 0)); lat = (lat - d * lat.dot(d)).normalized(); dos = lat.cross(d); dos = dos if dos.y < 0 else -dos      # back of the hand looks forward
    tube([W - d * .02, W.lerp(K, .5), K - d * .01], [.060, .070, .062], ma, 'POURRI', seg=8, sub=1, bouts=('rond', 'rond'), aplati=1.35, haut=tuple(lat), bosses=.10)
    for i in range(4):
        ecart, sp, k = ((.112, 22, 1.), (.030, 5, 1.10), (-.058, -11, 1.04), (-.102, -46, .94))[i]; a = math.radians(sp); di = d * math.cos(a) + lat * math.sin(a); axe = di.cross(-dos).normalized(); b = (K if i < 3 else W.lerp(K, .52)) + lat * ecart + dos * (.012 if i == 1 else 0); r = .0415 if i < 3 else .0385; tourne = lambda deg: Matrix.Rotation(math.radians(deg), 3, axe) @ di
        p = W + lat * ecart * .45 + dos * .035; lame([p, p.lerp(b, .5) + dos * .034, b + di * .010 + dos * .030], dos + lat * ecart * 3, r * 1.9, ma, 'TREMPE', e=r * .9, n=2, talon=.8, plis=2); lame([p + lat * .02, p.lerp(b, .45) + dos * .026 + lat * .028, b + dos * .012 + lat * .034], dos + lat, r * 1.5, ma, 'POURRI', n=1, talon=.8); tube([W + lat * ecart * .35, W.lerp(b, .6), b], [r * 1.15, r * .95, r * 1.1], ma, 'TREMPE' if i % 2 else 'POURRI', seg=6, sub=1, bouts=('rond', 'rond'), cretes=.06)
        P = [b]; ang = ((14, 34, 58) if i < 3 else (6, 30, 56)); lon = [x * k for x in (.200, .180, .250)]; noms = [f'doigt{i}{j}_{c}' for j in range(3)]
        for j in range(3): P.append(P[-1] + tourne(ang[j]) * lon[j])
        for j in range(3): DOIGTS[noms[j]] = (P[j], P[j + 1], axe)
        for j in (0, 1):
            u = (P[j + 1] - P[j]).normalized(); q = r * (1 - .12 * j); n = u.cross(axe); n = n if n.dot(dos) > 0 else -n
            os_long([P[j], P[j + 1]], q * .70, noms[j], 'TREMPE', noeuds=1.42, seg=7, cretes=.09, haut=tuple(n), sale=(.35, .35), bosses=.09)
            y = (n + axe * R(-.6, .6)).normalized(); p = P[j] + y * q * .55; lame([p + u * .012, p + u * lon[j] * .5 + y * q * .22, p + u * lon[j] * .96 + y * q * .30], y, q * 1.2, noms[j], 'TREMPE' if i % 2 else 'POURRI', e=q * .5, n=1, talon=.9)
            noeud(P[j] + u * .006, u, q * 1.02, .052, {ma if j == 0 else noms[j - 1]: .5, noms[j]: .5}, long=.11, mat='TREMPE' if (i + j) % 3 else 'POURRI')
        u = tourne(ang[2] - 14); v = (tourne(ang[2] + 34) + lat * (-.45 if i < 3 else .30)).normalized(); e = P[2]; q = r * .86; tube([e - u * .012, e + u * lon[2] * .26, e + u * lon[2] * .52 + v * lon[2] * .07, e + u * lon[2] * .68 + v * lon[2] * .24, e + u * lon[2] * .72 + v * lon[2] * .52], [q * .95, q * .84, q * .62, q * .36, .0008], noms[2], 'TREMPE' if i % 2 else 'POURRI', seg=6, sub=2, aplati=1.25, haut=tuple(dos), bosses=.07, sale=(.2, 1.), cretes=.05); noeud(e, u, q * 1.05, .046, {noms[1]: .5, noms[2]: .5}, long=.10)
        y = (dos + lat * .4 * signe()).normalized(); p = e + u * .02 + y * q * .7; lame([p, p + u * .05 + y * .012, p + u * .10 + y * .022], y, q * 1.0, noms[2], 'POURRI', n=1)
        t_ = P[3]; coulure(P[2] + u * lon[2] * .45 - dos * q * .5, .085, .005, noms[2], 'VASE', n=4, seg=4, goutte=.007)

# ------------------------------------------------------------ legs: two trunks that widen into a base of roots
# one line from the hip (0) through the knee (2.3) down to the ground (10), and the thickness of the leg along it: nothing starts or stops at the knee
RAYONS = (.150, .147, .138, .135, .137, .148, .174, .216, .268, .310, .320)
def tronc(c, z):
    G, P, B_ = (J[n + '_' + c] for n in ('jambe', 'patte', 'base')); return G.lerp(P, (G.z - z) / (G.z - P.z)) + V((0, -.035 * math.sin(math.pi * min(max((G.z - z) / (G.z - P.z), 0), 1)), 0)) if z > P.z else P.lerp(B_, (P.z - z) / P.z)
def ligne(c): H, G = J['cuisse_' + c], J['jambe_' + c]; return [H + V((0, 0, .05)), H.lerp(G, .45) + V((0, .015, 0)), H.lerp(G, .86) + V((0, .015, 0))] + [(tronc(c, z + min(z, .15)) + tronc(c, z - min(z, .15))) / 2 for z in (.80, .66, .52, .38, .26, .15, .06, .0)]
def cote(c, u, a):
    """Direction that leaves the line at u, across it. a: 0 to the front, 90 outwards."""
    L = LIGNES[c]; t = (cr(L, min(u + .15, 10)) - cr(L, max(u - .15, 0))).normalized(); h = V((0, -1, 0)); h = (h - t * h.dot(t)).normalized(); x = t.cross(h); x = x if x.x * (1 if c == 'L' else -1) > 0 else -x; a = math.radians(a); return h * math.cos(a) + x * math.sin(a)
def rayon(u, a=90):
    """Thinner towards the other leg near the ground; uneven all around: three big folds and five small ones that turn on the way down."""
    b = math.radians(a + 14 * u); return cr(RAYONS, u) * (1 - .34 * max(0, math.cos(math.radians(a + 90))) * min(max((u - 5) / 3, 0), 1)) * (1 + (.03 + .009 * u) * math.sin(3 * b + 1) + .05 * math.sin(5 * b + 2))
def peau(c, u, a, k=1.): return cr(LIGNES[c], u) + cote(c, u, a) * rayon(u, a) * k
def os_jambe(c, u):
    if u < 3: k = min(max((u - 1.35) / 1.55, 0), 1); k = k * k * (3 - 2 * k); return {'cuisse_' + c: 1 - k, 'jambe_' + c: k} if 0 < k < 1 else {('jambe_' if k else 'cuisse_') + c: 1.}
    return os_tronc(c, cr(LIGNES[c], u).z)
def os_tronc(c, z): u = min(max((z - .20) / .34, 0), 1); u = u * u * (3 - 2 * u); return {'jambe_' + c: u, 'patte_' + c: 1 - u} if 0 < u < 1 else {('jambe_' if u else 'patte_') + c: 1.}
SECTEURS = ((-26, .47), (26, .60), (82, .64), (140, .86), (184, .80))          # roots with bones: angle from the front, > 0 outwards, and reach; the long ones trail behind
def cap(s, a): a = math.radians(a); return V((s * math.sin(a), -math.cos(a), 0))
LIGNES = {}
RACINES = {}
def ruban(c, u0, u1, a0, a1, w, mat, k=(.88, 1.03, 1.08, 1.12), **q):
    """Strand lying on the leg from u0 to u1, turning from a0 to a1; k: how far from the middle, under 1 it is sunk."""
    x = [(u0 + (u1 - u0) * j / 3, a0 + (a1 - a0) * j / 3) for j in range(4)]; lame([peau(c, u, a, k[j]) for j, (u, a) in enumerate(x)], [cote(c, u, a) for u, a in x], w, lambda t: os_jambe(c, u0 + (u1 - u0) * t), mat, **q)
def jambe(s):
    c = 'L' if s > 0 else 'R'; H, G, P, B_ = (J[n + '_' + c] for n in ('cuisse', 'jambe', 'patte', 'base')); cu, ja, pa = ('cuisse_' + c, 'jambe_' + c, 'patte_' + c); LIGNES[c] = ligne(c)
    faisceau(H + V((0, 0, .04)), G.lerp(H, .14), .148, .130, cu, (s, 0, 0), n=11, eclats=8, longs=(.55, 1.), noir=.66 if s < 0 else .52, gonfle=1.04, coeur=melange('bassin', cu, -.1, .25), mats=('VERDI', 'TREMPE'), vrille=.5)
    for i in range(34):                                                         # skirt of soaked strands, from the hips down the thigh
        a = R(-50, 205) if i % 5 else R(-20, 60); f = (i * .618) % 1; u = cap(s, a); p = H + V((0, 0, .15 - .20 * f)) + u * (.075 + .055 * f) + V((-s * .02, 0, 0)); l = R(.30, .56); w = .25 + .6 * f; q = G - H; e = p + u * .035 + q.normalized() * l * .5 + BAS * l * .1
        m = teinte(.06, .0, .12, .26, .52); lame([p, p.lerp(e, .55) + u * .030, e, e + (q.normalized() * .55 + BAS * .6).normalized() * l * .48], u, R(.040, .068) * (.58 if m == 'ALGUE' else 1), lambda t, w=w: {'bassin': (1 - w) * (1 - t), cu: 1 - (1 - w) * (1 - t)}, m, n=2, plis=2 if i % 3 == 0 else 1, large=.26, talon=.30)
    # one dark trunk from the middle of the thigh to the ground, drawn in at the bottom: a wide rigid base would dig into the ground when it tips
    us = (1., 1.6, 2.1, 2.6, 3.2, 4., 5., 6., 7., 8., 9., 10.); coque([[peau(c, u, a, {9.: .76, 10.: .64}.get(u, .88)) for a in range(0, 360, 24)] for u in us], lambda p: os_jambe(c, min((k / 10 for k in range(10, 101)), key=lambda k: (cr(LIGNES[c], k) - p).length - rayon(k))) , 'POURRI', sale=.5)
    # great roots: born in the thigh, the knee or the shin, they turn around the leg, swell, cross each other, bend and spread; between the legs they stay short
    for k, (a, L) in enumerate(SECTEURS): u = cap(s, a); RACINES[f'racine{k}a_{c}'] = (B_ + u * .17 + V((0, 0, .13)), B_ + u * (.17 + .46 * (L - .17)) + V((0, 0, .035))); RACINES[f'racine{k}b_{c}'] = (RACINES[f'racine{k}a_{c}'][1], B_ + u * L + V((0, 0, .008)))
    def pousse(a, L, r, u0, k, mat, tors, seg=6):
        """One root from u0 on the leg to its tip at L from the middle of the base, seen in the direction a; k: its bones, None for the short ones."""
        ser = R(4, 13) * signe(); Q, r_, us = [], [], []; vague = R(0, tau)      # ser: it snakes
        for j in range(6): f = j / 5; u = u0 + (6.7 - u0) * f; b = a - tors * max((6.7 - u) / 6.7, 0) ** 1.6 + 9 * math.sin(vague + 5 * f); Q.append(peau(c, u, b, (.72, .92, 1.0, 1.02, 1.03, 1.05)[j])); r_.append(r * (.12, .50, .72, .86, .98, 1.06)[j]); us.append(u)
        d = Q[5] - B_; r0 = math.hypot(d.x, d.y); a0 = math.degrees(math.atan2(d.x * s, -d.y)); da = (a - a0 + 180) % 360 - 180; creux = R(1.7, 2.3)      # from there on, one hollow curve down to the tip
        for j, f in enumerate((.16, .34, .54, .76, 1.)): ep = r * (1.08, 1.02, .84, .56, .08)[j]; q = B_ + cap(s, a0 + da * min(f * 1.5, 1) + ser * (.05, .25, .60, .75, -.10)[j]) * (r0 + (max(L, r0 + .05) - r0) * f); q.z = max(d.z * (1 - f) ** creux, ep * .66 if j < 4 else .006); Q.append(q); r_.append(ep)
        def w(t):
            j = t * 10
            if j < 5: return os_jambe(c, us[int(j)] + (us[min(int(j) + 1, 5)] - us[int(j)]) * (j % 1))
            if k is None: return {pa: 1.}
            x = min(max((j - 6.4) / 1.3, 0), 1); y = min(max((j - 8.2) / 1.2, 0), 1); return {pa: 1 - x, f'racine{k}a_{c}': x * (1 - y), f'racine{k}b_{c}': x * y}
        tube(Q, r_, w, mat, seg=seg, sub=1, bouts=('rond', 'pointe'), aplati=.80, bosses=.17, cretes=.06 if seg % 2 == 0 else 0, sale=(.2, 1.3), haut=tuple(cote(c, u0, a))); return Q, w
    for i in range(16):
        a = -150 + 360 * (i + R(-.3, .3)) / 16; k = min(range(5), key=lambda j: abs((SECTEURS[j][0] - a + 180) % 360 - 180)); loin = abs((SECTEURS[k][0] - a + 180) % 360 - 180); court = -140 < ((a + 180) % 360 - 180) < -52; gros = (1.12, .62, .88, .48)[i % 4]
        L = R(.28, .31) if court else SECTEURS[k][1] * (R(.95, 1.22) if abs(a) < 105 else R(.76, 1.05)) * (1 if gros > .6 else .85); Q, w = pousse(a, L, R(.050, .060) * gros * (.8 if court else 1), (R(3.2, 4.6), R(1.5, 2.6), R(2.2, 3.4), R(4.2, 5.6))[i % 4], None if court or loin > 34 else k, teinte(.52, 0, .08, 0, .26), R(70, 125), 6 if gros > .6 else 5)
        if not court:
            for j, f in ((8, .45), (9, .30)): q = Q[j]; u = (Q[j + 1] - Q[j]).normalized(); y = V((-u.y, u.x, 0)) * signe(); e = q + (u + y * R(.5, 1.)).normalized() * L * f * R(.6, 1.); tube([q, q.lerp(e, .5) + V((0, 0, .008)), V((e.x, e.y, .005))], [.016, .012, .002], lambda t, j=j: w(min(j + 2 * t, 10) / 10), 'POURRI', seg=4, sub=1, bosses=.2)
    # bark, weed and sludge that run over the knee and hang from it; a knob of paler wood shows through
    k = cote(c, 2.3, 20); q = peau(c, 2.3, 20, .92); tube([q + V((0, .02, .11)), q + k * .022 + V((0, 0, .045)), q + k * .030 - V((0, 0, .02)), q - V((0, -.02, .12))], [.012, .052, .056, .010], os_jambe(c, 2.3), 'TREMPE', seg=7, sub=1, bouts=('rond', 'rond'), bosses=.16, sale=(.2, .3))
    for i in range(11): a = R(-80, 200); u0 = R(1.2, 2.2); ruban(c, u0, u0 + R(1.3, 2.4), a, a + R(15, 50), R(.034, .060), teinte(.08, 0, .14, .20, .50), n=2, plis=2 if i % 2 else 1, large=.3, talon=.4)
    for i in range(14): a = R(-80, 215); u0 = 3. + 3.4 * ((i * .618) % 1); ruban(c, u0, min(u0 + R(1.4, 2.6), 8.2), a, a + R(18, 46), R(.024, .044), teinte(.34, 0, .10, .14, .36), k=(.90, 1.10, 1.14, 1.18), n=2, plis=2 if i % 2 else 1, large=.3, talon=.4)
    n = 13; plaque([B_ + cap(s, k * 360 / n) * (.19 if 200 < k * 360 / n < 320 else R(.25, .33)) + V((0, 0, .004)) for k in range(n)], .060, pa, 'VASE', sale=(1., .9), dehors=(0, 0, 1), dents=.30, bosse=1.7, creux=.02, biseau=.35)      # clod of mud that the roots tear away with them
    for i in range(7): u_ = R(4., 7.5); a = R(-60, 220); u = cote(c, u_, a); ronce(peau(c, u_, a, .95), u + V((0, 0, R(-.3, .5))), R(.07, .15), .009, os_jambe(c, u_), 'POURRI', courbe=(0, 0, R(-.3, .5)), rameaux=1)
    for i in range(16): u_ = R(2., 6.); a = R(-70, 220); coulure(peau(c, u_, a, 1.04), R(.09, .24), R(.008, .015), os_jambe(c, u_), 'VASE' if i % 2 else 'ALGUE', n=5, seg=4, goutte=.007 if i % 4 == 0 else 0.)

def crane():
    T = TETE; o3 = T.to_3x3(); t = 'tete'; q = lambda x, y, z: T @ V((x, y, z)); C = 'OSM'
    def anneau(y, w, h, b, creux=1.): p = [(0, h), (w * .38, h - .003), (w * .72, h - .014), (w * .98, h * .40), (w * creux, b * .30), (w * .86, b * .92)]; return [q(x, y, z) for x, z in p] + [q(w * .4, y, b + .010), q(-w * .4, y, b + .010)] + [q(-x, y, z) for x, z in p[:0:-1]]
    R0 = [(.075, .040, .045, -.020), (.035, .078, .084, -.038), (-.030, .092, .098, -.046), (-.085, .096, .100, -.050, .70), (-.135, .090, .092, -.052, .52), (-.185, .082, .080, -.054, .60), (-.225, .068, .068, -.056), (-.300, .055, .053, -.058), (-.380, .046, .040, -.060), (-.450, .040, .026, -.060), (-.505, .034, .010, -.058), (-.550, .024, -.014, -.055)]
    coque([anneau(*a) for a in R0], t, C, sale=.55)
    pl = lambda C_, e, dents=.07, os_=t, mat=C, **k: plaque([q(*p) for p in C_], e, os_, mat, dents=dents, dehors=k.pop('dehors', None) or (o3 @ V(k.pop('vers'))), fil=o3 @ V((0, 1, 0)), **k)
    H_ = lambda y: next(b[2] + (a[2] - b[2]) * (y - b[0]) / (a[0] - b[0]) for a, b in zip(R0, R0[1:]) if y >= b[0]); W_ = lambda y: next(b[1] + (a[1] - b[1]) * (y - b[0]) / (a[0] - b[0]) for a, b in zip(R0, R0[1:]) if y >= b[0])
    for s in (-1, 1):
        # roof of the skull: long bones on each side of a black seam, each one chipped along its lower edge and lying on the next
        for y0, y1, e in ((-.545, -.400, .009), (-.440, -.290, .011), (-.330, -.170, .012), (-.205, -.040, .013), (-.075, .050, .012)):
            ym = (y0 + y1) / 2; h = lambda y: H_(max(y, -.549)); w = lambda y: W_(max(y, -.549)); pl([(s * .003, y0, h(y0) + .002), (s * .003, ym, h(ym) + .005), (s * .004, y1, h(y1) + .003), (s * w(y1) * .62, y1 - .010, h(y1) - .006), (s * w(ym) * .92, ym + .030, h(ym) * .80 - .004), (s * w(ym) * .84, ym, h(ym) * .82), (s * w(y0) * .90, y0 + .030, h(y0) * .72), (s * w(y0) * .55, y0 + .004, h(y0) - .004)], e, vers=(s * .25, 0, 1), dents=.07, biseau=.16, bosse=1.35, sale=(.5, .02))
        # cheeks: scales from the eye to the nose
        for y0, y1, z0, z1 in ((-.225, -.310, .050, -.030), (-.285, -.365, .040, -.036), (-.340, -.425, .030, -.042), (-.400, -.480, .018, -.046), (-.455, -.530, -.004, -.050)):
            w0, w1 = W_(y0) + .003, W_(y1) + .006; ym = (y0 + y1) / 2; pl([(s * w0 * .90, y0, z0), (s * w1 * .92, ym, z0 - .004), (s * w1, y1, z0 - .022), (s * (w1 + .003), y1 + .016, (z0 + z1) / 2), (s * w1 * .98, y1 + .006, z1), (s * w0, ym, z1 - .010), (s * w0 * .98, y0, z1 + .004)], .011, vers=(s, 0, .10), dents=.13, biseau=.20, bosse=1.5, sale=(.6, .05))
        # socket: a round rim of thick blocks around a deep dark hole
        e = V((s * OEIL.x, OEIL.y, OEIL.z)); n = V((s * REGARD.x, REGARD.y, REGARD.z)); h, x = base(n, (0, 0, 1)); x = x if x.y < 0 else -x; rond = lambda r, d, a: e + n * d + (h * math.cos(a) + x * math.sin(a)) * r
        plaque([q(*rond(.0395, -.012, k * tau / 18)) for k in range(18)], .002, t, 'TROU', dehors=o3 @ n, dents=0, coupe=1); boule(q(*(e - n * .005)), o3 @ n, (0, 0, 1), .0310, t)
        def anneau_(r, d, e_, mat, seg, var, m=20): P = [q(*(e + n * (d + .008 * math.cos(b) + .009 * math.sin(b)) + (h * math.cos(b) + x * math.sin(b) * 1.06) * r * (1 + R(-var, var)))) for b in (k * tau / m for k in range(m))]; r_ = [e_ * (1 + .22 * math.cos(k * tau / m)) * (1 + R(-var, var) * 2) for k in range(m)]; tube(P + P[:1], r_ + r_[:1], t, mat, seg=seg, sub=1, bouts=('plat', 'plat'), bosses=.05, sale=(.4, .4), haut=tuple(o3 @ n), aplati=.8)
        anneau_(.0360, .006, .0068, 'GRIFFE', 5, .015); anneau_(.0500, .004, .0150, C, 6, .03)
        pl([(s * .028, -.262, .078), (s * .060, -.240, .066), (s * .086, -.214, .064), (s * .104, -.172, .076), (s * .092, -.150, .090), (s * .062, -.170, .098), (s * .036, -.205, .092)], .014, vers=(s * .5, -.2, 1), dents=.20, biseau=.20, bosse=1.5, sale=(.45, .02)); pl([(s * .066, -.186, .092), (s * .104, -.180, .076), (s * .113, -.120, .086), (s * .108, -.066, .090), (s * .084, -.058, .104), (s * .058, -.100, .112)], .018, vers=(s * .5, 0, 1), dents=.20, biseau=.22, bosse=1.5, sale=(.45, .02))      # brow, ragged, over the eye: two blocks
        for i in range(4): x_, y_ = R(.012, .080), R(-.13, .03); z_ = H_(y_) - x_ * x_ * 3.2; coulure(q(s * x_, y_, z_ + .010), R(.05, .10), R(.010, .016), t, 'VASE' if i % 2 else 'ALGUE', d=tuple(o3 @ V((s * R(.0, .5), -1, -.12))), n=4, seg=4, aplati=.5)      # sludge and weed that slide from the antlers
        pl([(s * .050, -.290, .034), (s * .074, -.236, .030), (s * .086, -.206, -.004), (s * .100, -.160, -.026), (s * .096, -.150, -.050), (s * .074, -.220, -.050), (s * .056, -.290, -.030)], .014, vers=(s, -.2, .1), dents=.14, biseau=.2, bosse=1.4, sale=(.5, .05))      # cheek bone under it
        pl([(s * .104, -.085, .066), (s * .108, -.035, .072), (s * .098, .020, .060), (s * .102, -.010, .024), (s * .110, -.075, .026)], .014, vers=(s, .2, .3), dents=.20, biseau=.22, bosse=1.5, sale=(.6, .1)); pl([(s * .110, -.092, .020), (s * .106, -.030, .030), (s * .096, .026, .016), (s * .100, -.010, -.030), (s * .110, -.080, -.020)], .012, vers=(s, .2, -.1), dents=.20, biseau=.22, sale=(.8, .3))      # temple
        # bar of the cheek: from under the eye back to a free hooked point
        P = [q(s * .066, -.265, -.024), q(s * .090, -.200, -.030), q(s * .108, -.125, -.030), q(s * .121, -.055, -.018), q(s * .130, .000, .008)]; lame(P, o3 @ V((s, 0, -.1)), .040, t, C, e=.026, n=3, large=.35, talon=.6, plis=2, dents=.35, sale=(.6, .02)); lame([q(s * .104, -.120, -.036), q(s * .112, -.075, -.050), q(s * .106, -.030, -.066)], o3 @ V((s, 0, -.2)), .030, t, C, n=1)
        tube([q(s * .026, -.480, -.040), q(s * .025, -.535, -.036), q(s * .019, -.566, -.040), q(s * .016, -.576, -.056)], [.024, .025, .0225, .016], t, C, seg=6, sub=1, bouts=('rond', 'rond'), bosses=.08, sale=(.4, .1), haut=tuple(o3 @ V((0, 0, 1)))); lame([q(s * .015, -.480, .014), q(s * .013, -.530, .004), q(s * .010, -.562, -.020)], o3 @ V((s * .3, -.4, 1)), .022, t, C, n=2, talon=.9, sale=(.4, .05))
        # teeth, bigger in the middle, two small ones at the tip
        for i in range(12): y = -.205 - i * .0275; w = W_(y); l = (.018, .022, .026, .030, .036, .040, .038, .043, .036, .040, .032, .026)[i] * R(.85, 1.2); r = .0150 if i in (4, 5, 7, 9) else .0125; l *= 1.25; tube([q(s * w * .90, y + .008, -.036), q(s * w * .97, y - l * .10, -.056 - l * .30), q(s * w * .90, y - l * .46, -.056 - l)], [r, r * .74, .0004], t, C, seg=5, sub=1, aplati=1.15, bosses=.06, sale=(.55, -.1))
        for x_, l in ((.007, .024), (.016, .018)): tube([q(s * x_, -.572, -.058), q(s * x_, -.582, -.064 - l * .5), q(s * x_, -.590, -.064 - l)], [.0085, .0065, .0005], t, C, seg=4, sub=1, sale=(.4, 0))
        for i in range(5): P0 = V((s * R(.05, .09), R(-.01, .06), R(.0, .07))); d = V((s * R(.2, .9), 1, R(-.4, .4))).normalized() * R(.06, .11); lame([q(*P0), q(*(P0 + d * .5)), q(*(P0 + d))], o3 @ V((s, -.3, .4)), R(.026, .036), t, C if i % 2 else 'POURRI', n=1, talon=.9)      # ragged nape
    coque([[q(x * w, y, z + dz) for x, dz in ((-1, .008), (0, .016), (1, .008), (.8, -.006), (-.8, -.006))] for y, w, z in ((-.02, .060, -.055), (-.16, .066, -.062), (-.30, .046, -.064), (-.46, .032, -.064), (-.56, .016, -.060))], t, 'SOMBRE', sale=.7)
    # antlers: a short one on its right, a tall one on its left with a branch full of weed; laid out in the space of the creature
    B0 = lambda s: T @ V((s * .046, .000, .070))
    def ramure(P, r, bouts='pointe'): P = [V(p) for p in P]; n = len(P) - 1; tube(P, [r * (1 - (k / n)) ** .62 + .003 for k in range(n)] + [.001], t, C, seg=7, sub=2, bouts=('rond', bouts), cretes=.05, bosses=.07, sale=(.75, .05), haut=(0, -1, .2))
    b = B0(-1); L = [b, b + V((-.055, .010, .100)), b + V((-.130, .025, .215)), b + V((-.200, .030, .330)), b + V((-.232, .030, .450))]; ramure(L, .042); a = V(L[1]).lerp(V(L[2]), .65); ramure([a, a + V((.022, -.030, .070)), a + V((.034, -.040, .155))], .022); ramure([V(L[3]), V(L[3]) + V((-.045, .01, .035)), V(L[3]) + V((-.060, .015, .085))], .012)
    b = B0(1); G_ = [b, b + V((.045, .010, .120)), b + V((.110, .020, .260)), b + V((.190, .030, .400)), b + V((.262, .030, .540)), b + V((.310, .020, .680))]; ramure(G_, .046)
    a = V(G_[1]).lerp(V(G_[2]), .3); BR = [a, a + V((.090, -.070, .030)), a + V((.185, -.130, .060)), a + V((.262, -.165, .150)), a + V((.290, -.175, .215))]; ramure(BR, .030); ramure([V(BR[2]), V(BR[2]) + V((-.01, -.03, .05)), V(BR[2]) + V((-.02, -.04, .095))], .011)
    for i, d, r in ((2, (-.050, -.030, .150), .018), (3, (.090, -.020, .110), .017), (4, (-.030, .010, .120), .014)): a = V(G_[i]); d = V(d); ramure([a, a + d * .5 + V((d.x * .15, 0, 0)), a + d], r)
    from mathutils.bvhtree import BVHTree
    T_ = BVHTree.FromPolygons(B.v, B.f)
    for s in (-1, 1):                                                           # nostrils: big dark ovals near the tip, moulded on the bones that lie there
        n = (o3 @ V((s * .84, -.40, .34))).normalized(); c = q(s * .034, -.500, -.008); h, x = base(n, tuple(o3 @ V((0, .80, 1)))); m = 14; P = [V(c)] + [c + (h * math.cos(k * tau / m) * .038 + x * math.sin(k * tau / m) * .0235) * f for f in (.6, 1.) for k in range(m)]; P = [T_.ray_cast(p + n * .08, -n, .13)[0] or p for p in P]; z = [(p - c).dot(n) for p in P]; P = [p + n * (.5 * (max(z) - u) + .002) for p, u in zip(P, z)]; bord_ = P[-m:]; P.append(c - n * .02)
        ajoute(P, [f for k in range(m) for f in ((0, 1 + k, 1 + (k + 1) % m), (1 + k, 1 + m + k, 1 + m + (k + 1) % m, 1 + (k + 1) % m), (1 + m + (k + 1) % m, 1 + m + k, 2 * m + 1))], 'TROU', [u for k in range(m) for u in ([(0, 0)] * 3, [(0, 0)] * 4, [(0, 0)] * 3)], [(0, 0, 0)] * len(P), t); L_ = [c + (p - c) * 1.03 - n * .0040 for p in bord_]; tube(L_ + L_[:1], .0060, t, C, seg=5, sub=1, bouts=('plat', 'plat'), bosses=.10, sale=(.3, .3), haut=tuple(n), aplati=.8)
    # where moss and black crust take hold: roots and forks of the antlers, the seam of the skull, behind the brows
    crane.mousse = [(B0(s) + V((0, 0, .02)), .085) for s in (-1, 1)] + [(q(0, y, H_(y) + .012), .042) for y in (.03, -.06, -.14, -.22, -.30, -.38)] + [(q(s * .085, y, .085), .055) for s in (-1, 1) for y in (-.05, .01)] + [(q(s * .10, -.06, -.02), .040) for s in (-1, 1)] + [(V(p), .055) for p in (BR[0], BR[2], BR[3], G_[2], L[2])]
    crane.branche = [V(p) for p in BR]; p = q(0, -.578, -.066); coulure(p, .085, .0050, t, 'EAU', n=3, seg=5, goutte=.0125, ecart=.01)      # a drop always about to fall from the snout
    for s in (-1, 1):                                                           # burr at the root of the antlers, sludge and moss around it
        c = B0(s); collier(c, .043, o3, t)
        for i in range(12): racine(q(s * R(.01, .085), R(-.10, .05), .088), o3 @ V((s * R(-.2, 1), R(-.6, .8), R(.2, .7))), R(.03, .075), R(.004, .007), t, 'MOUSSE' if i % 2 else 'ALGUE', n=2, seg=3)
    for x, y0, y1, w in ((.004, .040, -.300, .020), (.058, -.02, -.120, .022), (-.050, .0, -.170, .024), (-.030, -.08, -.250, .013)): P = [q(x + R(-.006, .006), y0 + (y1 - y0) * k / 4, (H_(y0 + (y1 - y0) * k / 4)) + .012 - abs(x) * .20) for k in range(5)]; tube(P, [w * z for z in (.8, 1.1, .7, .8, .1)], t, 'VASE', seg=5, sub=1, aplati=.45, haut=tuple(o3 @ V((0, 0, 1))), bosses=.30)      # sludge that ran down the forehead
def collier(c, r, o3, os_):
    for i in range(7): a = i * tau / 7 + R(-.2, .2); u = V((math.cos(a), math.sin(a), 0)); p = c + u * r * .95; lame([p - V((0, 0, .035)), p + u * .010, p + u * .006 + V((0, 0, .040))], u, r * 1.15, os_, ('OSM', 'MOUSSE', 'VASE')[i % 3], n=1, talon=.9, e=r * .5, sale=(.8, .1))
def boule(c, n, haut, r, os_):
    """Eye: the uv are the plane of the face it looks from, -1 to 1."""
    h, x = base(n, haut); c, n = V(c), V(n).normalized(); vs = []; seg, m = 16, 6
    for i in range(m): b = math.pi * (i + .5) / m; vs += [c + n * math.cos(b) * r + (h * math.cos(a) + x * math.sin(a)) * math.sin(b) * r for a in (k * tau / seg for k in range(seg))]
    vs += [c + n * r, c - n * r]; fs = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(m - 1) for k in range(seg)] + [((k + 1) % seg, k, m * seg) for k in range(seg)] + [((m - 1) * seg + k, (m - 1) * seg + (k + 1) % seg, m * seg + 1) for k in range(seg)]
    pl = lambda p: ((p - c).dot(x) / r, (p - c).dot(h) / r) if (p - c).dot(n) > -r * .3 else (3, 3); ajoute(vs, fs, 'OEIL', [[pl(vs[k]) for k in f] for f in fs], [(0, 0, 1)] * len(vs), os_)

# curtains of weed and sludge: bunches of strands that share a chain of two or three bones
RIDEAUX = []
def rideau(par, a, b, l, n, os=2, r=.0235, algue=.4, plat=.12, dedans=(0, 0, 0)):
    """n strands hanging between a and b, the longest one l long. dedans: from there to the place where they are born, in the body."""
    a, b = V(a), V(b); i = len(RIDEAUX); n = max(n, 3); noms = [f'rideau{i}_{k}' for k in range(os)]; A = a.lerp(b, .5); RIDEAUX.append((noms, [A + BAS * l * k / os for k in range(os + 1)], par)); long = R(0, n - 1)
    for j in range(n):
        p = a.lerp(b, (j + .5 + R(-.3, .3)) / n) + V((R(-1, 1), R(-1, 1), 0)) * .012; lj = l * (1. if abs(j - long) < .5 else R(.38, .86)); mat = 'ALGUE' if R(0, 1) < algue else 'VERDI' if R(0, 1) < .3 else 'VASE'
        def w(t, lj=lj):
            x = t * lj / l * os; k = round(x)
            if x < .14: return {par: 1 - x / .14, noms[0]: x / .14}
            if 0 < k < os and abs(x - k) < .3: u = (x - k + .3) / .6; return {noms[k - 1]: 1 - u, noms[k]: u}
            return {noms[min(int(x), os - 1)]: 1.}
        if R(0, 1) < plat: P = [p + BAS * lj * k / 3 + V((R(-1, 1), R(-1, 1), 0)) * .02 * k for k in range(4)]; P[0] += V(dedans); lame(P, (R(-1, 1), R(-1, 1), .1), R(.034, .060), w, mat, e=.012, n=3, dents=.5, large=.25, talon=.3)
        else: coulure(p + V(dedans) * .6, lj, r * R(.75, 1.25), w, mat, n=7 if lj > .4 else 5, seg=4, goutte=.0085 if R(0, 1) < .3 else 0.)
def rideaux():
    for s, c in ((1, 'L'), (-1, 'R')):
        S, E, W, H, G = (J[n + '_' + c] for n in ('bras', 'avant', 'main', 'cuisse', 'jambe')); z = V((0, 0, .05))
        rideau('bras_' + c, S.lerp(E, .12) - z, S.lerp(E, .88) - z, .92, 7, 3); rideau('thorax', surf(5.9, s * 90, .9), surf(5.2, s * 108, .9), .80, 5, 3)
        rideau('avant_' + c, E.lerp(W, .02) - z, E.lerp(W, .42) - z, .82, 7, 3); rideau('avant_' + c, E.lerp(W, .48) - z, E.lerp(W, .95) - z, .60, 6)
        rideau('bassin', H + V((s * .11, -.08, .06)), H + V((s * .14, .10, .06)), .84, 5, 3, algue=.55, dedans=(-s * .07, 0, .06)); rideau('bassin', H + V((s * .06, .16, .08)), H + V((-s * .08, .17, .08)), 1.02, 5, 3, algue=.5, plat=.35, dedans=(0, -.09, .07)); rideau('cuisse_' + c, G + V((s * .10, .02, .02)), G + V((s * .03, .11, .02)), .56, 3)
    rideau('bassin', (-.10, -.09, 1.34), (.10, -.09, 1.34), .62, 5, 3, algue=.6); rideau('cou1', surf(7.0, 130, .9), surf(7.2, -120, .9), .52, 5, 2, algue=.3); rideau('cou2', surf(8.5, 160, .9), surf(8.2, -130, .9), .40, 4, 2, algue=.5)
    B_ = crane.branche; rideau('tete', B_[1], B_[3], .32, 5, 2, r=.009, algue=.6, plat=0.)
def mousses():
    for t, a, n in ((6.6, 70, 9), (6.6, -72, 9), (7.7, 40, 8), (7.8, -46, 8), (5.6, 40, 6), (5.0, -36, 6), (3.6, 50, 6), (3.2, -48, 6), (1.2, 70, 6), (1.2, -80, 6)):
        for _ in range(n): u, v = t + R(-.3, .3), a + R(-16, 16); racine(surf(u, v, 1.02) + dehors(u, v) * R(.01, .04), dehors(u, v) + V((0, .4, -.6)), R(.05, .13), R(.004, .008), os_corps(u), 'MOUSSE' if R(0, 1) < .5 else 'ALGUE', n=3, tombe=.6, seg=3)

def construire():
    import matieres; vider(); [d.clear() for d in (RIDEAUX, DOIGTS, RACINES, LIGNES)]
    for i, (f, *a) in enumerate(((torse,), (crane,), (bras, 1), (bras, -1), (jambe, 1), (jambe, -1), (rideaux,), (mousses,))): alea.seed(7 + i); f(*a)      # each part has its own chance: changing one leaves the others as they were
    elaguer(.06); return maillage(NOM, matieres.materiaux(MATS, yeux=[TETE @ (V((s * OEIL.x, OEIL.y, OEIL.z)) + V((s * REGARD.x, REGARD.y, REGARD.z)) * .022) for s in (-1, 1)], coeur=J['coeur'], foyer_=1.05, large=.7, oeil='rond', mousse=crane.mousse))
