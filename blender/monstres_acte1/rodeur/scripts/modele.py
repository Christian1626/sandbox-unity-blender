"""Rodeur: four-legged prowler of dead wood under a carnivore skull. Mock-up m1-rodeur.png. Rest pose: standing, mouth half open."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'commun'))
from formes import *
import formes as F

NOM = 'Rodeur'
DETAIL = {'tete': 1.7, 'machoire': 1.7, 'main': 1.25, 'doigt': 1.25, 'patte': 1.1, 'queue': .8, 'lambeau': .7}      # size in the atlas
J = dict(bassin=(0, .40, .85), dos1=(0, .27, .875), dos2=(0, .12, .885), dos3=(0, -.03, .875), thorax=(0, -.16, .855), cou1=(0, -.33, .85), cou2=(0, -.45, .83), tete=(0, -.56, .80), coeur=(0, .035, .775))
COTES = dict(omoplate=(.085, -.24, .96), bras=(.135, -.33, .73), avant=(.170, -.10, .47), main=(.165, -.37, .170), paume=(.170, -.455, .104), cuisse=(.110, .42, .82), jambe=(.150, .30, .47), canon=(.150, .62, .30), patte=(.155, .39, .068), orteils=(.155, .29, .02))
J = {k: V(p) for k, p in J.items()}
for k, (x, y, z) in COTES.items(): J[k + '_L'] = V((x, y, z)); J[k + '_R'] = V((-x, y, z))
QUEUE = [V((0, y, z)) for y, z in ((.47, .885), (.64, .965), (.84, 1.0), (1.03, .945), (1.19, .825), (1.32, .665), (1.40, .49), (1.43, .30), (1.40, .13))]      # nine points, eight bones
TETE = Matrix.Translation(J['tete']) @ Matrix.Rotation(math.radians(33), 4, 'X')   # skull laid out along -Y, then lowered
GOND = V((0, -.012, -.040))                                                     # hinge of the jaw, in the skull
OEIL = V((.071, -.108, .022))                                                   # left eye, in the skull

# ------------------------------------------------------------ body: a tube along y, described by its sections
#        y     centre  up    down  half width
COUPES = [(-.60, .785, .050, .055, .050), (-.54, .800, .070, .075, .066), (-.45, .815, .100, .115, .092), (-.34, .808, .150, .180, .128), (-.24, .800, .185, .225, .150), (-.12, .815, .165, .225, .164), (.02, .845, .125, .190, .150), (.16, .862, .105, .115, .100), (.30, .862, .095, .110, .108), (.42, .858, .085, .125, .112), (.50, .880, .050, .060, .050)]
def coupe(y):
    y = min(max(y, COUPES[0][0]), COUPES[-1][0]); i = max(k for k in range(len(COUPES) - 1) if COUPES[k][0] <= y); a, b = COUPES[i], COUPES[i + 1]; t = (y - a[0]) / (b[0] - a[0]); t = t * t * (3 - 2 * t) * .5 + t * .5; return [p + (q - p) * t for p, q in zip(a[1:], b[1:])]
def surf(y, a, k=1.):
    """Point of the skin. a in degrees, 0 on the back, 90 on the left side, 180 under the belly."""
    a = math.radians(a); c, h, b, w = coupe(y); return V((w * math.sin(a) * k, y, c + (h if math.cos(a) > 0 else b) * math.cos(a) * k))
def dehors(y, a):
    e = 2.; p = surf(y, a); u = surf(y, a + e) - surf(y, a - e); d = surf(y + .02, a) - surf(y - .02, a); n = d.cross(u).normalized(); m = p - V((0, y, coupe(y)[0])); return n if n.dot(m) > 0 else -n
CENTRES = [('cou2', -.51), ('cou1', -.39), ('thorax', -.20), ('dos3', -.025), ('dos2', .12), ('dos1', .275), ('bassin', .44)]
def os_corps(y):
    if y <= CENTRES[0][1]: return {'cou2': 1.}
    for (a, p), (b, q) in zip(CENTRES, CENTRES[1:]):
        if y < q: t = (y - p) / (q - p); t = t * t * (3 - 2 * t); return {a: 1 - t, b: t}
    return {'bassin': 1.}
# loose tufts of the mane, with a bone each: parent, y, angle
CRINS = dict(crin1=('cou2', -.52, 0), crin2=('cou1', -.38, 0), crin3=('thorax', -.22, 0), crin4=('dos3', -.02, 0), crin_L=('cou1', -.42, 80), crin_R=('cou1', -.42, -80))
def crin(nom, l=.20): p, y, a = CRINS[nom]; q = surf(y, a, .9); return p, q, q + (V((0, 1, 0)) + dehors(y, a) * .45).normalized() * l

def plume(y, a, l, w, mat, leve=.10, biais=0., os_=None, k0=.80, tuft=None, **q):
    """Splinter lying on the body, base towards the head, tip lifted. biais in degrees: slides down the side."""
    P, N = [], []; b = math.radians(biais); c = coupe(y); ray = max((c[1] + c[2]) / 2, c[3])
    for f in (0, .33, .67, 1): yy = y + f * l * math.cos(b); aa = a + math.degrees(f * l * math.sin(b) / ray) * (1 if a >= 0 else -1); P.append(surf(yy, aa, k0 + (.21 * min(f * 2., 1))) + dehors(yy, aa) * leve * l * f * f * 2.2); N.append(dehors(yy, aa))
    d = os_ or os_corps(y + l * .3); lame(P, N, w, (lambda t: {**{n: x * (1 - min(t * 1.6, .85)) for n, x in d.items()}, tuft: min(t * 1.6, .85)}) if tuft else d, mat, **q)
def teinte(noir=.45, os=.0): x = R(0, 1); return 'OS' if x < os else 'CHARBON' if x < os + noir else 'BOIS'

def torse():
    # dark inside, seen between the splinters: neck and shoulders, then loins and hips; nothing in the cage but the heart
    for ys in ((-.60, -.54, -.45, -.34, -.24, -.19, -.16), (.17, .20, .26, .34, .43, .49)): coque([[surf(y, a, {-.16: .3, -.19: .6, .17: .3, .20: .62}.get(y, .80)) for a in range(0, 360, 45)] for y in ys], lambda p: os_corps(p.y), 'SOMBRE', sale=.6)
    coque([[surf(y, 0, .55) + V((math.sin(i * tau / 6) * .034, 0, math.cos(i * tau / 6) * .034)) for i in range(6)] for y in (-.18, -.10, .0, .09, .18)], lambda p: os_corps(p.y), 'SOMBRE')
    # heart: a lump of light and its torn membranes
    c = J['coeur']; coque([[c + V((math.sin(i * tau / 7) * r * R(.75, 1.2), y, math.cos(i * tau / 7) * r * 1.05 * R(.75, 1.2) - y * .25)) for i in range(7)] for y, r in ((-.16, .034), (-.10, .078), (-.03, .100), (.04, .094), (.10, .070), (.16, .036), (.21, .012))], 'coeur', 'COEUR', lueur=lambda p: R(.05, .25))
    for i in range(18):
        y = -.17 + .33 * ((i * .618) % 1); a = R(55, 172) * signe(); d = R(-28, 28); P = [surf(y + (f - .5) * .10 * math.cos(math.radians(d)), a + (f - .5) * 62, .70 + .08 * math.sin(f * 3)) for f in (0, .5, 1)]; lame(P, dehors(y, a), R(.045, .075), os_corps(y), 'COEUR', e=.008, n=1, dents=.55, talon=.06, lueur=R(.05, .35))
    for i in range(9): y = R(-.16, .15); a = R(30, 80) * signe(); tube([surf(y, a, .8), surf(y + R(-.05, .05), a * 1.5, .62) + V((R(-.02, .02), 0, 0)), surf(y + R(-.08, .08), a * 2.1, .82)], [.009, .007, .004], os_corps(y), 'GRIFFE', seg=4, sub=1)
    # ribs, leaning back, some broken
    for s in (-1, 1):
        for i in range(7):
            y = -.150 + i * .054; fin = (168, 150, 162, 128, 158, 140, 118)[i] - (18 if s > 0 and i == 2 else 0); n = 5; P = [surf(y + .055 * f + .012 * math.sin(f * 3), s * (22 + (fin - 22) * f), .92 + .06 * math.sin(f * 3)) for f in (k / n for k in range(n + 1))]
            tube(P, [.017, .0165, .0150, .0135, .0115, .0070], (lambda p: lambda t: p)(os_corps(y)), 'OS' if i % 3 != 1 else 'BOIS', seg=5, sub=1, aplati=.62, haut=(s, 0, 0), bouts=('plat', 'plat' if i in (1, 3, 5) else 'pointe'), sale=(.95, .45), bosses=.18, lueur=.012)
    for i in range(9):
        s = 1 if i % 2 else -1; y = -.15 + .30 * ((i * .618) % 1); a = R(70, 150); d = R(-50, 50); P = [surf(y + f * .13 * math.sin(math.radians(d)), s * (a + (f - .5) * 78 * math.cos(math.radians(d))), .95 + .06 * f) for f in (0, .5, 1)]; lame(P, dehors(y, s * a), R(.016, .030), os_corps(y), teinte(.55, .12), n=1, talon=.6, e=.009)
    for a, r in ((168, .012), (182, .015), (196, .011), (150, .009), (212, .009)): tube([surf(y, a + R(-9, 9), .96 + R(-.05, .05)) for y in (-.25, -.13, -.02, .09, .21)], [r * .7, r, r * .8, r, r * .7], lambda t: os_corps(-.25 + .46 * t), 'CHARBON' if a % 4 else 'BOIS', seg=5, sub=2, bouts=('rond', 'rond'), bosses=.22)
    for i in range(14): y = -.20 + .40 * ((i * .618) % 1); p = surf(y, 180 + R(-34, 34), .97); lame([p, p + V((R(-.01, .01), .008, -.03)), p + V((R(-.02, .02), R(0, .03), -R(.06, .11)))], (R(-1, 1), R(-1, 1), 0), R(.012, .024), os_corps(y), 'CHARBON' if i % 3 else 'BOIS', n=1, talon=.6)
    # breast bone and the spikes that hang from it
    for y in (-.30, -.22, -.14): plaque([surf(y - .045, 180, .98) + V((x * .026, 0, 0)) for x in (-1, 1)] + [surf(y + .045, 180, 1.0) + V((x * .020, 0, 0)) for x in (1, -1)], .014, 'thorax', dehors=(0, 0, -1), sale=(.8, .35), lueur=.02)
    lame([surf(-.33, 180, .9), surf(-.33, 180, 1.0) + V((.006, -.02, -.06)), surf(-.33, 180, 1.0) + V((.0, -.02, -.10))], (0, -1, .2), .052, 'thorax', 'OS', n=1, lueur=lambda t: .07 * (1 - t) ** 2); lame([surf(-.26, 168, .9), surf(-.26, 168, 1.05) + V((.01, 0, -.04)), surf(-.26, 168, 1.05) + V((.015, .01, -.09))], (0, -1, .2), .030, 'thorax', 'OS', n=1, lueur=lambda t: .07 * (1 - t) ** 2)
    for i in range(7): y = -.36 + .022 * i; a = 180 + (i * 37 % 60) - 30; p = surf(y, a, .90); lame([p, p + dehors(y, a) * .022 + V((0, .03, -.01)), p + dehors(y, a) * .020 + V((0, .075, -.02))], dehors(y, a), R(.028, .042), 'thorax', 'COEUR', n=1, talon=.1, dents=.55, lueur=lambda t, k=R(.12, .4): k * math.exp(-((t - .45) / .25) ** 2))     # light of the heart under the throat
    # shingles, from the rump to the neck: each row covers the root of the one behind it
    for y in [.47 - i * .056 for i in range(18)]:
        c = coupe(y); tour = 14 if y > .2 else 13
        fenetre = -.150 < y < .200; bord = lambda: R(-14, 10)
        for i in range(tour):
            a = -180 + 360 * (i + R(.2, .8)) / tour
            if fenetre and abs(a) > (48 if y > -.05 else 62) + bord(): continue
            cou = y < -.36; l = R(.13, .20) * (1.15 if y < .1 else 1) * (.8 if cou else 1) * (.5 if -.27 < y <= -.06 and abs(a) > 48 else 1); w = (c[1] + c[3]) * tau / 2 / tour * R(1.05, 1.55); plume(y - .05, a, l, w, teinte(.5, .05 if abs(a) < 95 else 0), leve=R(.08, .24), biais=R(-10, 26), plis=2 if w > .058 and R(0, 1) < .5 else 1)
    # crest: long blades swept back, tallest on the withers
    for i in range(40):
        y = .43 - .93 * ((i * .618 + .13) % 1); f = math.exp(-((y + .16) / .23) ** 2); a = R(-1, 1) * (30 if f > .3 else 18); l = (.135 + .175 * f) * R(.85, 1.12); t = min(CRINS, key=lambda n: abs(CRINS[n][1] - y) + (9 if n[-1] in 'LR' else 0)); plume(y - .03, a, l, R(.044, .068) * (1 + .3 * f), teinte(.55, .10), leve=R(.17, .30) + .08 * f, k0=.84, tuft=t if y < .06 else None, e=.014, tourne=R(40, 85) * signe())
    # rump: big dark blades of bark that overlap and stick out behind the hips
    for i in range(20): s = 1 if i % 2 else -1; f = i // 2 / 9; plume(.17 + .20 * f, s * (24 + 58 * ((i // 2 * .618) % 1)), R(.18, .25), R(.056, .078), teinte(.80, .05), leve=R(.18, .42), biais=R(0, 26), k0=.90, plis=2, e=.018)
    # mane: rows of overlapping blades all around the neck, from the skull to the shoulders; under the throat they hang
    for j, (y0, n) in enumerate(((-.590, 12), (-.555, 14), (-.515, 15), (-.470, 16), (-.420, 15), (-.365, 12))):
        for i in range(n):
            a = -180 + 360 * (i + .5 * (j % 2) + R(-.25, .25)) / n; a = (a + 180) % 360 - 180; y = y0 + R(-.012, .012); haut, bas = abs(a) < 42, abs(a) > 122; os_ = bas and i % 4 == 0; l = R(.19, .27) * (1 if haut else .55 if os_ else .90 if bas else .88); l = l if haut or bas else min(l, -.185 - y); t = 'crin1' if haut and y < -.44 else 'crin2' if haut else None if bas else 'crin_L' if a > 0 else 'crin_R'
            plume(y, a, l, R(.046, .072), 'OS' if os_ else teinte(.50), leve=R(.30, .52) if bas else R(.06, .20) if haut and y0 < -.45 else R(.20, .36) if haut else R(.12, .34), tourne=R(-30, 30), biais=R(0, 30) if not bas else R(-12, 4), k0=.80, tuft=t, plis=2, n=3, large=.30, talon=.55)
    for i in range(12):      # moss: tufts of four hanging threads between the blades
        a = R(48, 118) * (1 if i % 2 else -1); y = -.54 + .17 * (i // 2) / 5 + R(-.01, .01); d = {**{n: x * .3 for n, x in os_corps(y).items()}, 'crin_L' if a > 0 else 'crin_R': .7}
        for k in range(4): yy, aa = y + R(-.014, .014), a + R(-11, 11); racine(surf(yy, aa, 1.) + dehors(yy, aa) * R(.045, .070), V((0, .9, -.7)) + dehors(yy, aa) * .25, R(.06, .12), R(.0034, .0060), d, 'MOUSSE', n=3, tombe=.55)
    # bone shards along the back: small, thick, keeled, their root under the bark
    for i in range(15): y = -.34 + .74 * ((i * .618 + .2) % 1); plume(y, R(6, 40) * signe(), R(.10, .16), R(.040, .058), 'OS', leve=R(.16, .36), biais=R(-10, 30), k0=.92, plis=2, n=3, talon=.6, sale=(.85, .0))
    for i in range(14):
        y = (-.36 + .16 * (i // 2 % 4) / 3) if i < 6 else (.20 + .22 * ((i // 2 * .618) % 1)); a = R(34, 64) * (1 if i % 2 else -1); l, w = R(.070, .108), R(.019, .028); n = dehors(y, a); x = V((0, 1, 0)).cross(n).normalized(); av = n.cross(x).normalized(); av = av if av.y > 0 else -av; b = R(-.35, .35); av, x = av * math.cos(b) + x * math.sin(b), x * math.cos(b) - av * math.sin(b); c = surf(y, a, 1.0) + n * .036
        plaque([c + x * w * u * R(.85, 1.15) + av * l * v + n * (.030 * max(v, 0) ** 2) for u, v in ((-.65, -.05), (-1.05, .22), (-.72, .36), (-.88, .58), (-.30, .74), (0, 1.12), (.34, .70), (.95, .52), (.70, .30), (.92, .10), (.55, -.08))], R(.014, .019), os_corps(y + l * .4), dehors=n, dents=0, coupe=1, biseau=.34, bosse=1.7, sale=(.85, .12))
    # belly roots
    for i in range(12): y = R(.14, .40); a = R(140, 220); racine(surf(y, a, .95), (0, .2, -1), R(.05, .13), R(.0025, .0045), os_corps(y), 'MOUSSE' if i % 2 else 'CHARBON', n=3, seg=3)

def jambe_avant(s):
    c = 'L' if s > 0 else 'R'; O, S, E, P, K = (J[n + '_' + c] for n in ('omoplate', 'bras', 'avant', 'main', 'paume')); om, br, av, ma = ('omoplate_' + c, 'bras_' + c, 'avant_' + c, 'main_' + c); out = V((s, 0, 0))
    # shoulder blade: a fan of long splinters falling from the withers onto the arm
    tube([O + V((0, .02, -.02)), O.lerp(S, .5) + out * .015, S], [.050, .080, .070], om, 'SOMBRE', seg=7, sub=1, bouts=('rond', 'rond'), haut=(s, 0, 0))
    for i in range(20):
        u = R(-1, .7) if i > 5 else (i - 3) / 3; f = (i * .618) % 1; p0 = O.lerp(S, f * .72) + V((s * (.035 + .040 * f), .085 * u, R(-.02, .03))); vers = S.lerp(E, .34 * f + .05) + V((s * .072, .080 * u + .03, 0)); d = vers - p0; l = R(.16, .27) * (.52 if u > .05 else 1); d = d.normalized() * l; n = (out + V((0, .35 * u, .25))).normalized()
        lame([p0 - n * .015, p0 + d * .35 + n * .020, p0 + d * .7 + n * .026, p0 + d + n * R(.014, .030)], n, R(.042, .066), om, teinte(.48, .04), plis=2, n=3)
    faisceau(S + V((0, .01, .03)), E, .088, .052, br, (s, 0, 0), n=9, eclats=5, longs=(.6, .98), noir=.38, coeur=melange(om, br, -.1, .25)); faisceau(E, P, .055, .044, av, (s, 0, 0), n=10, eclats=6, longs=(.5, .95), noir=.42, vrille=.7, gonfle=1.15)
    d = P - E; L = d.normalized()
    for i in range(7): a = R(0, tau); h, x = base(d, (s, 0, 0)); u = h * math.cos(a) + x * math.sin(a); q = E + d * R(.02, .60) + u * .044; l = R(.10, .18); lame([q - L * .01, q + L * l * .5 + u * .012, q + L * l + u * R(.008, .022)], u, R(.022, .034), av, teinte(.5, .10), n=1)
    # elbow: a block of bone, points backwards
    arr = V((s * .15, 1, -.1)).normalized(); up = V((0, .1, 1)); x = arr.cross(up).normalized(); q = E + arr * .040
    plaque([q + x * a + up * b for a, b in ((-.040, .036), (0, .080), (.036, .044), (.044, -.014), (.014, -.064), (-.034, -.046))], .028, av, dehors=arr, dents=.17, bosse=1.35); plaque([q + out * .024 - arr * .030 + V((0, a, b)) for a, b in ((-.022, .030), (.018, .044), (.030, .0), (.012, -.044), (-.020, -.026))], .016, av, dehors=out, dents=.10)
    plaque([E.lerp(P, t) + out * .046 + V((0, y, 0)) for t, y in ((.14, .008), (.22, -.020), (.42, -.030), (.52, -.012), (.40, .012), (.24, .020))], .013, av, dehors=(s, -.4, .3))
    lame([S.lerp(E, .02) + out * .066 + V((0, .02, .09)), S.lerp(E, .18) + out * .090 + V((0, .015, .04)), S.lerp(E, .36) + out * .078], out, .040, om, 'OS', talon=.3, large=.4)
    # tendons over the wrist, then the hand
    faisceau(P + V((0, .01, .015)), K + V((0, -.004, .006)), .042, .060, ma, (0, 0, 1), n=8, longs=(.8, 1.1), noir=.6, gonfle=1.0, larg=(.7, 1.0)); main(s, P, K, ma, 4, .122, .118, .0200, (34, 11, -12, -36), c, 'doigt')
    for x0, l in ((-.028, .15), (.026, .125)): b = P + V((x0, .02, .045)); lame([b + V((0, .02, .035)), b + V((x0 * .3, -.045, .010)), b + V((x0 * .8, -l * .78, -.052))], (x0 * 4, -.5, .8), .044, ma, 'OS', talon=.25, large=.3, n=3, plis=2, dents=.45, sale=(.8, .05))
    u = V((-s * .75, .45, -.45)).normalized(); b = P + V((-s * .022, .012, -.012)); os_long([b, b + u * .055], .0115, ma); griffe(b + u * .055, u, (0, 0, -1), .062, .010, ma)
def griffe(p, d, bas, l, r, os_):
    """Claw: hooked, flat on the sides, black."""
    p, d, bas = V(p), V(d).normalized(), V(bas); tube([p - d * r * .9, p + d * l * .32 + bas * l * .02, p + d * l * .68 + bas * l * .16, p + d * l * .90 + bas * l * .42], [r * 1.05, r * .98, r * .60, .0006], os_, 'GRIFFE', seg=5, sub=2, aplati=1.35, haut=tuple(-bas), bosses=.06, sale=(.6, 0))
DOIGTS = {}
def main(s, P, K, ma, n, lp, lg, r, angles, c, nom):
    """Fingers spread out: knuckle, long bone swollen at both ends, claw that stands on its tip."""
    av = V((0, -1, 0))
    for i in range(n):
        a = math.radians(angles[i]) * -s; d = V((math.sin(a), -math.cos(a), 0)); lon = (1, 1.08, 1.04, .90)[i]; b = V((K.x, K.y, 0)) + V((math.sin(a) * .078, 0.014 - math.cos(a) * .020, K.z)); f = b + d * lp * .88 * lon; f.z = b.z * .50; g = f'{nom}{i}_{c}' if nom == 'doigt' else nom; u = (f - b).normalized()
        if nom == 'doigt': DOIGTS[g] = (b, f)
        dep = P.lerp(b, .25) + V((0, 0, .006)); lame([dep, dep.lerp(b, .55) + V((0, 0, .012)), b + u * .012 + V((0, 0, .010))], (0, -.4, 1), r * 1.9, ma, 'BOIS' if i % 2 else 'CHARBON', n=1, talon=.8)
        os_long([b - u * .010, f], r * .86, g, seg=6, sale=(.45, .15), haut=(0, 0, 1)); plaque([b + V((-d.y, d.x, 0)) * x + u * y + V((0, 0, r * .75)) for x, y in ((-r * .7, .0), (0, -.030), (r * .8, .002), (r * .7, .036), (0, .058), (-r * .8, .032))], .010, g, dehors=(d.x * .3, d.y * .5, 1), dents=.08)
        z = f.z; l = lg * lon; w = (d * math.cos(.35) + V((0, 0, -math.sin(.35)))).normalized(); tube([f - w * r * .7, f + d * l * .30 + V((0, 0, .012)), f + d * l * .66 + V((0, 0, -z * .20)), V((f.x, f.y, .001)) + d * l * .86], [r * .78, r * .76, r * .48, .0006], g, 'GRIFFE', seg=5, sub=2, aplati=1.45, bosses=.06, sale=(.6, 0))

def jambe_arriere(s):
    c = 'L' if s > 0 else 'R'; H, G, K, P, T = (J[n + '_' + c] for n in ('cuisse', 'jambe', 'canon', 'patte', 'orteils')); cu, ja, ca, pa = ('cuisse_' + c, 'jambe_' + c, 'canon_' + c, 'patte_' + c); out = V((s, 0, 0))
    faisceau(H + V((-s * .01, 0, .03)), G, .106, .060, cu, (s, 0, 0), n=11, eclats=6, longs=(.55, .98), noir=.36, gonfle=1.10, coeur=melange('bassin', cu, -.1, .25)); faisceau(G, K, .056, .040, ja, (s, 0, 0), n=9, eclats=5, longs=(.55, .98), noir=.42, vrille=.6, gonfle=1.15); faisceau(K, P, .042, .052, ca, (s, 0, 0), n=8, eclats=5, longs=(.6, 1.), noir=.42, vrille=.6, gonfle=1.06)
    for i in range(15):                                                         # haunch: big dark plates of bark sliding from the hips onto the thigh
        u = (i % 5 - 2) / 2; f = i // 5 / 2; p0 = H + V((s * (.010 + .035 * f), .105 * u + .01, .085 - .115 * f)); d = V((s * (.05 - .03 * f), .070 * u + .035, -1)).normalized() * R(.13, .21); n = (out + V((0, .5 * u, .35 - .2 * f))).normalized(); w = .5 * f + .3
        lame([p0, p0 + d * .35 + n * .034, p0 + d * .7 + n * .038, p0 + d + n * R(.022, .038)], n, R(.050, .076), {'bassin': 1 - w, cu: w}, teinte(.66, .05), plis=2, n=3)
    for A, B_, r, os_, k in ((H, G, .090, cu, 5), (G, K, .048, ja, 6), (K, P, .040, ca, 5)):
        d = B_ - A; L = d.normalized(); h, x = base(d, (s, 0, 0))
        for i in range(k): a = R(0, tau); u = h * math.cos(a) + x * math.sin(a); q = A + d * R(.12, .66) + u * r * .9; l = R(.08, .17); l = min(l, (q.z - .035) / max(-L.z, .01)); lame([q - L * .01, q + L * l * .5 + u * .013, q + L * l + u * R(.008, .024)], u, R(.022, .034), os_, teinte(.5, .08), n=1)
    av = V((s * .25, -1, .1)).normalized(); up = V((0, 0, 1)); x = av.cross(up).normalized(); q = G + av * .040                                                             # knee cap, two blocks
    plaque([q + x * a + up * b for a, b in ((-.040, .024), (-.024, .060), (.026, .056), (.044, .010), (.028, -.052), (-.026, -.046))], .030, ja, dehors=av, dents=.17, bosse=1.3); plaque([q + x * a + up * b + V((0, .012, 0)) for a, b in ((-.026, .040), (-.022, .095), (.002, .150), (.022, .105), (.030, .050))], .015, cu, dehors=av, dents=.12)
    plaque([G + out * .046 + V((0, a, b)) for a, b in ((-.034, .012), (-.004, .034), (.030, .010), (.022, -.028), (-.018, -.034))], .017, ja, dehors=out, dents=.10); plaque([H + out * .098 + V((0, a, b)) for a, b in ((-.012, .034), (.016, .060), (.026, .036), (.044, .030), (.034, -.012), (.040, -.034), (.018, -.066), (.010, -.024), (-.014, -.010))], .017, cu, dehors=(s, .2, .3), dents=0, coupe=1, biseau=.32, bosse=1.6)
    ar = V((s * .15, .9, .42)).normalized(); up = V((0, -.42, .9)); x = ar.cross(up).normalized(); q = K + ar * .026; plaque([q + x * a + up * b for a, b in ((-.036, .030), (0, .078), (.034, .038), (.040, -.024), (.008, -.072), (-.032, -.038))], .026, ca, dehors=ar, dents=.17, bosse=1.35)     # point of the hock
    lame([K.lerp(P, .55) + V((0, -.030, .02)), K.lerp(P, .8) + V((0, -.050, .012)), P + V((0, -.052, .012))], (0, -1, .4), .042, ca, 'OS', n=1, talon=.3); main(s, P + V((0, .03, .05)), P, ca, 4, .108, .108, .0195, (34, 11, -12, -35), c, pa)
    u = V((-s * .5, .7, -.35)).normalized(); b = K.lerp(P, .80) + V((-s * .015, .024, 0)); griffe(b, u, (0, 0, -1), .058, .009, ca)

def crane():
    T = TETE; o3 = T.to_3x3(); t = 'tete'; m = 'machoire'; q = lambda x, y, z: T @ V((x, y, z)); C = 'OS'
    def anneau(y, w, h, b, creux=1.): p = [(0, h), (w * .55, h - .007), (w * .97, h * .42), (w * creux, b * .35), (w * .84, b)]; return [q(x, y, z) for x, z in p] + [q(0, y, b + .012)] + [q(-x, y, z) for x, z in p[:0:-1]]
    R0 = [(.045, .045, .062, -.030), (.0, .070, .086, -.045), (-.055, .076, .090, -.050), (-.080, .070, .086, -.052, .66), (-.128, .060, .072, -.054, .66), (-.155, .053, .060, -.055), (-.215, .044, .044, -.056), (-.280, .037, .030, -.057), (-.340, .031, .014, -.058), (-.378, .023, .0, -.050)]
    coque([anneau(*a) for a in R0], t, C, sale=.62)
    pl = lambda C_, e, dents=.07, os_=t, **k: plaque([q(*p) for p in C_], e, os_, dents=dents, dehors=k.pop('dehors', None) or (T.to_3x3() @ V(k.pop('vers'))), fil=T.to_3x3() @ V((0, 1, 0)), **k)
    # muzzle: chevrons that overlap from the brow to the nose
    for y, w, h in ((-.318, .024, .018), (-.262, .030, .032), (-.206, .036, .046), (-.150, .041, .062)): pl([(0, y - .056, h - .006), (w * .5, y - .030, h + .004), (w * .95, y - .040, h - .016), (w, y + .022, h - .010), (w * .55, y + .036, h + .006), (0, y + .030, h + .012), (-w * .55, y + .036, h + .006), (-w, y + .022, h - .010), (-w * .95, y - .040, h - .016), (-w * .5, y - .030, h + .004)], .011, vers=(0, -.2, 1), dents=.09, biseau=.20, bosse=1.5, sale=(.55, .04))
    for s in (-1, 1): pl([(s * .003, -.150, .080), (s * .020, -.175, .074), (s * .040, -.130, .082), (s * .046, -.080, .094), (s * .038, -.030, .104), (s * .044, .012, .108), (s * .020, .020, .112), (s * .003, -.010, .114), (s * .008, -.080, .102)], .013, vers=(s * .25, -.1, 1), dents=.08, biseau=.20, sale=(.55, .03))
    pl([(0, -.050, .112), (.018, -.020, .116), (.030, .030, .114), (.018, .070, .104), (0, .100, .100), (-.018, .070, .104), (-.030, .030, .114), (-.018, -.020, .116)], .014, vers=(0, 0, 1), dents=.09, sale=(.55, .05))
    for s in (-1, 1):
        W = lambda y: .053 + (y + .155) * .12; H_ = lambda y: .060 + (y + .155) * .25
        # sides of the muzzle: two rows of chipped plates, each one covers the root of the next towards the nose
        for y0, y1 in ((-.275, -.372), (-.205, -.300), (-.140, -.232)): ym = (y0 + y1) / 2; pl([(s * (W(y0) - .010), y0, H_(y0) - .006), (s * (W(ym) - .008), ym, H_(ym) + .001), (s * (W(y1) - .002), y1 + .012, H_(y1) - .001), (s * (W(y1) + .006), y1, H_(y1) * .45 - .004), (s * (W(y1) + .007), y1 + .018, -.016), (s * (W(ym) + .004), ym, -.012), (s * (W(y0) + .003), y0, -.014)], .011, vers=(s, 0, .35), dents=.10, biseau=.18, bosse=1.5, sale=(.6, .03))
        for y0, y1 in ((-.312, -.374), (-.258, -.326), (-.200, -.272), (-.135, -.214)): ym = (y0 + y1) / 2; pl([(s * (W(y0) + .002), y0, -.008), (s * (W(ym) + .003), ym, -.013), (s * (W(y1) + .005), y1 + .006, -.016), (s * (W(y1) + .007), y1, -.038), (s * (W(y1) + .001), y1 + .014, -.066), (s * (W(ym) - .002), ym, -.057), (s * (W(y0) - .002), y0, -.064)], .010, vers=(s, 0, -.05), dents=.12, biseau=.18, bosse=1.4, sale=(.65, .08))
        # behind and in front of the eye: closes the socket around the ball
        pl([(s * .084, -.080, .056), (s * .100, -.030, .056), (s * .102, -.022, .002), (s * .093, -.066, .000), (s * .087, -.082, .028)], .007, vers=(s, -.2, 0), coupe=1, sale=(.75, .35)); pl([(s * .046, -.185, .046), (s * .064, -.150, .044), (s * .071, -.140, .018), (s * .069, -.150, -.010), (s * .052, -.190, -.014)], .006, vers=(s, -.4, .1), coupe=1, sale=(.6, .25))
        # crown of spikes at the back of the skull
        for (x, y, z), d, l, w in (((.098, .010, .086), (.30, 1, .50), .095, .034), ((.106, .030, .066), (.55, 1, .22), .085, .036), ((.112, .036, .022), (.70, 1, .02), .100, .038), ((.108, .020, -.022), (.60, 1, -.30), .085, .034), ((.098, .000, -.058), (.45, 1, -.55), .070, .028)):
            p = V((s * x, y, z)); d = V((s * d[0], d[1], d[2])).normalized() * l; n = V((s, -.4, .25)); lame([q(*(p - d * .35)), q(*(p + d * .25 + n * .006)), q(*(p + d))], o3 @ n, w, t, 'OS', n=1, talon=.9, large=.3, sale=(.55, .0), e=w * .42)
        # brow: the heavy plate that makes the eye angry; then the cheek bone under it
        pl([(s * .026, -.150, .074), (s * .050, -.150, .062), (s * .072, -.100, .070), (s * .086, -.040, .076), (s * .080, .010, .092), (s * .060, .036, .104), (s * .050, -.030, .108), (s * .034, -.090, .096)], .013, vers=(s * .5, -.1, 1), dents=.10, bosse=1.5, sale=(.55, .06))
        pl([(s * .080, -.085, .064), (s * .094, -.045, .060), (s * .094, .000, .068), (s * .116, .062, .100), (s * .090, .030, .094), (s * .074, .034, .102), (s * .072, -.020, .092)], .014, vers=(s * .8, -.1, 1), dents=.09, bosse=1.6, sale=(.55, .05))
        pl([(s * .032, -.196, .050), (s * .056, -.172, .036), (s * .078, -.136, .040), (s * .092, -.096, .045), (s * .101, -.050, .053), (s * .104, -.012, .070), (s * .090, -.040, .072), (s * .078, -.092, .070), (s * .056, -.146, .064)], .016, vers=(s * .9, -.2, .8), dents=.10, biseau=.20, bosse=1.4, sale=(.45, .02))
        pl([(s * .046, -.232, -.030), (s * .066, -.175, -.016), (s * .085, -.120, -.006), (s * .098, -.050, .008), (s * .120, .040, .026), (s * .104, .004, -.006), (s * .100, -.035, -.022), (s * .082, -.105, -.040), (s * .056, -.190, -.048)], .015, vers=(s, 0, .1), dents=.11, bosse=1.5, creux=.5, sale=(.5, .05))
        pl([(s * .088, -.030, .034), (s * .110, .030, .060), (s * .128, .088, .070), (s * .112, .048, .026), (s * .134, .075, -.004), (s * .108, .030, -.024), (s * .112, .036, -.064), (s * .090, -.012, -.050), (s * .084, -.045, -.018)], .014, vers=(s, 0, 0), dents=.05, coupe=1, creux=.6, sale=(.6, .15))
        pl([(s * .040, -.045, .100), (s * .066, .000, .108), (s * .070, .050, .096), (s * .048, .078, .100), (s * .026, .040, .110)], .012, vers=(s * .3, .1, 1), dents=.06)
        # eye: dark ball, slit of light
        e = V((s * OEIL.x, OEIL.y, OEIL.z)); n = V((s * .86, -.50, .06)).normalized(); boule(q(*(e - n * .006)), o3 @ n, (0, 0, 1), .0275, t)
        h, x = base(n, (0, 0, 1)); rond = lambda r, d, m: [q(*(e + n * d + (h * math.cos(k * tau / m) + x * math.sin(k * tau / m)) * r)) for k in range(m)]
        plaque(rond(.043, -.006, 10), .003, t, 'SOMBRE', dehors=o3 @ n, dents=0, coupe=1); r = rond(.0275, .007, 14); tube(r + r[:1], [.0042 * R(.85, 1.2) for _ in r] + [.0042], t, 'GRIFFE', seg=5, sub=1, bouts=('plat', 'plat'), bosses=.10, sale=(.6, .6))      # black bottom of the socket, round lid of dark horn
        # horns: the long one swept back with its spurs, the short one behind the brow; made of rings that slip into each other
        L = [(s * .032, .000, .040), (s * .052, .058, .100), (s * .072, .125, .122), (s * .090, .195, .143), (s * .106, .260, .167), (s * .118, .325, .198)]; corne([q(*p) for p in L], .0345, t); L = [V(p) for p in L]; collier(L, .0315, q, t)
        for f, d, l, r in ((2.0, (s * .55, .55, .75), .065, .012), (3.3, (s * -.10, .55, .9), .090, .0135), (4.2, (s * .8, .7, .1), .042, .008)): a = cr(L, f); corne([q(*(a + V(d).normalized() * l * k)) for k in (0, .5, 1)], r, t)
        L = [(s * .056, .000, .034), (s * .112, .044, .076), (s * .150, .098, .112), (s * .172, .140, .160)]; corne([q(*p) for p in L], .0255, t); collier([V(p) for p in L], .0235, q, t); a = V(L[1]).lerp(V(L[2]), .3); corne([q(*(a + V((s * .7, .5, .1)).normalized() * .042 * k)) for k in (0, .5, 1)], .009, t)
        # teeth of the upper jaw, one long fang near the tip
        for i in range(9): y = -.158 - i * .0245; w = .050 - i * .0028; l = (.015, .018, .021, .020, .023, .022, .028, .044, .024)[i] * R(1.15, 1.55); dent(q(s * w * .90, y, -.050), q(s * w * .98, y - .002, -.056 - l * .5), q(s * w * .90, y + .004, -.056 - l), .0078 if i != 7 else .0098, t)
        # lower jaw: bar, plates, teeth
        B0 = [(s * .080, .000, -.036), (s * .080, -.040, -.072), (s * .066, -.110, -.094), (s * .050, -.190, -.110), (s * .034, -.270, -.124), (s * .018, -.345, -.134)]; tube([q(*p) for p in B0], [.020, .022, .0185, .0155, .0135, .0095], m, C, seg=6, sub=1, bouts=('rond', 'rond'), aplati=1.35, haut=tuple(o3 @ V((0, 0, 1))), sale=(.7, .4), bosses=.05)
        for k, l in ((1, 1), (2, 1), (3, 1), (4, .9)): a, b = V(B0[k]), V(B0[k + 1] if k < 5 else B0[k]); d = b - a; h = .024 * (1 - .11 * k); pl([tuple(a + d * f + V((s * .013, 0, z * h))) for f, z in ((-.12, .7), (.5, .95), (1.02, .6), (1.10, -.4), (.55, -1.15), (-.05, -.9))], .007, vers=(s, 0, -.15), os_=m, dents=.10, biseau=.2, sale=(.6, .06))
        pl([(s * .088, .020, .000), (s * .096, -.010, -.046), (s * .090, -.050, -.086), (s * .080, -.075, -.096), (s * .082, -.060, -.056), (s * .086, -.030, -.020)], .010, vers=(s, 0, 0), os_=m, sale=(.6, .2))
        for i in range(8): f = 1.75 + i * .42; a = cr([V(p) for p in B0], min(f, 5)); l = (.015, .018, .017, .021, .021, .022, .034, .022)[i] * R(1.15, 1.55); dent(q(a.x, a.y, a.z + .010), q(a.x * 1.04, a.y, a.z + .015 + l * .5), q(a.x * .96, a.y + .003, a.z + .015 + l), .0074 if i != 6 else .0092, m)
    coque([[q(x * w, y, z + dz) for x, dz in ((-1, .008), (0, .012), (1, .008), (.8, -.008), (-.8, -.008))] for y, w, z in ((-.03, .070, -.070), (-.12, .058, -.097), (-.22, .038, -.117), (-.33, .014, -.132))], m, 'SOMBRE', sale=.7)
    pl([(-.020, -.374, -.018), (.020, -.374, -.018), (.026, -.366, -.052), (.0, -.374, -.064), (-.026, -.366, -.052)], .013, vers=(0, -1, 0), coupe=1)
    tube([q(0, -.356, .006), q(0, -.382, .002), q(0, -.394, -.011), q(0, -.390, -.024)], [.012, .017, .016, .008], t, 'GRIFFE', seg=7, sub=1, bouts=('rond', 'rond'), aplati=.8, haut=tuple(o3 @ V((0, 0, 1))), bosses=.04)
    for s in (-1, 1): tube([q(s * .008, -.370, .002), q(s * .014, -.392, -.008), q(s * .015, -.396, -.018)], [.009, .0108, .005], t, 'GRIFFE', seg=5, sub=1, bouts=('rond', 'rond'), bosses=.03)
    for x, y, l in ((.012, .02, .17), (-.030, .03, .15), (.034, .04, .13), (-.008, .05, .19)): lame([q(x, y, .085), q(x * 1.5, y + l * .5, .125), q(x * 2, y + l, .150 + l * .3)], o3 @ V((0, -.4, 1)), .034, t, 'CHARBON' if x > 0 else 'BOIS')
def dent(a, b, c, r, os_): tube([a, b, c], [r, r * .72, .0004], os_, 'OS', seg=4, sub=1, bosses=.05, sale=(.55, -.12))
def corne(P, r, os_):
    """Straight horn of stacked bone sheaths."""
    n = len(P) - 1; Q, r_ = [], []
    for i in range(n): a, b = V(P[i]), V(P[i + 1]); f = lambda k: r * (1 - (i + k) / n) ** .72 + .0012; Q += [a, a.lerp(b, .90)]; r_ += [f(0) * 1.10, f(.9) * .97]
    tube(Q + [P[-1]], r_ + [.0006], os_, 'OS', seg=6, sub=1, bouts=('rond', 'pointe'), bosses=.05, sale=(.75, .0))
def collier(L, r, q, os_):
    """Scales that rise from the skull and close around the root of a horn."""
    c = cr(L, .62); d = (cr(L, .80) - cr(L, .44)).normalized(); h, x = base(d, (0, -1, .3))
    for a in (-1.9, -.95, 0., .95, 1.9): a += R(-.2, .2); u = h * math.cos(a) + x * math.sin(a); k = R(.85, 1.2); P = [c - d * .034 + u * r * 1.15, c + u * r * 1.22, c + d * .040 * k + u * r * 1.16]; lame([q(*p) for p in P], [q(*(p + u)) - q(*p) for p in P], r * 1.35, os_, 'OS', n=1, talon=.85, e=r * .42, sale=(.8, .05))
def boule(c, n, haut, r, os_):
    """Eye: the uv are the plane of the face it looks from, -1 to 1, for the slit of light."""
    h, x = base(n, haut); c, n = V(c), V(n).normalized(); vs = []; seg, m = 16, 6
    for i in range(m): b = math.pi * (i + .5) / m; vs += [c + n * math.cos(b) * r + (h * math.cos(a) + x * math.sin(a)) * math.sin(b) * r for a in (k * tau / seg for k in range(seg))]
    vs += [c + n * r, c - n * r]; fs = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(m - 1) for k in range(seg)] + [((k + 1) % seg, k, m * seg) for k in range(seg)] + [((m - 1) * seg + k, (m - 1) * seg + (k + 1) % seg, m * seg + 1) for k in range(seg)]
    pl = lambda p: ((p - c).dot(x) / r, (p - c).dot(h) / r) if (p - c).dot(n) > -r * .3 else (3, 3); ajoute(vs, fs, 'OEIL', [[pl(vs[k]) for k in f] for f in fs], [(0, 0, 1)] * len(vs), os_)

def os_queue(t):
    x = t * 8 - .5; i = int(math.floor(x)); u = x - i; a, b = max(i, 0) + 1, min(max(i + 1, 0), 7) + 1; return {f'queue{a}': 1.} if a == b else {f'queue{a}': 1 - u, f'queue{b}': u}
def queue():
    ray = lambda t: .045 * (1 - t) ** .8 + .0095; tube([le_long(QUEUE, i / 16) for i in range(17)], [ray(i / 16) * .8 for i in range(17)], os_queue, 'SOMBRE', seg=6, sub=1, bouts=('rond', 'pointe'))
    def rep(t, a): d = le_long(QUEUE, min(t + .02, 1)) - le_long(QUEUE, max(t - .02, 0)); h, x = base(d, (0, -d.z, d.y) if abs(d.y) > 1e-4 or d.z else (0, 0, 1)); return le_long(QUEUE, t), d.normalized(), h * math.cos(a) + x * math.sin(a)
    for i in range(54):
        t = (i / 54) ** 1.12 * .97 - .02; l = R(.10, .19) * (1 - .35 * t); dt = l / 1.45; P, N = [], []; a = i * 2.4 + R(-.3, .3); lev = R(.004, .030) if i % 3 else R(.035, .065)
        for f in (0, .35, .7, 1): c, d, u = rep(min(max(t + dt * f, 0), 1), a + f * .3); P.append(c + u * (ray(t + dt * f if t + dt * f < 1 else 1) * .92 + lev * f * f)); N.append(u)
        lame(P, N, (ray(t) * 1.05 + .008) * R(.75, 1.15), os_queue(t + dt * .4), teinte(.45, .05), n=2 if t < .5 else 1)
    for i in range(46): t = .06 + .92 * ((i * .618) % 1); c, d, u = rep(t, R(0, tau)); ronce(c, d * .8 + u * R(.7, 1.25), R(.08, .165) * (1 - .25 * t), .0120 * (1 - .5 * t), os_queue(t), 'CHARBON' if i % 3 else 'BOIS', courbe=tuple(d * .7 + V((0, 0, -.25))), rameaux=2 if i % 2 else 1)
    for t, a, l in ((.46, 2.7, .17), (.60, .25, .21), (.74, -.35, .19), (.84, 2.9, .16)): c, d, u = rep(t, a); ronce(c, d * .55 + u, l, .0125, os_queue(t), 'BOIS' if t < .7 else 'CHARBON', courbe=tuple(d * .55 + V((0, .05, -.15))), rameaux=3, seg=5)
    for k in (-1, 0, 1): c, d, u = rep(.985, k * 2.1); ronce(c, d + u * .55 * abs(k) + V((0, -.25 * k, 0)), .13, .007, 'queue8', 'CHARBON', courbe=(0, -.2, .1), rameaux=2)

# strips that hang and swing, two bones each: parent, start, length, width. PENTE: their middle and their end, to the last digit, because they are bones and their swing is chaotic: rounded to 0.01 mm, four of them already swing another way
LAMBEAUX = []
PENTE = [(0.0224357545, 0.0985080376, 0.630599976, 0.0108723296, 0.100047179, 0.550599933), (-0.0204529092, 0.23848784, 0.651646972, -0.0255566575, 0.234915495, 0.551647007), (0.0500672981, -0.23594588, 0.503569186, 0.0533348545, -0.234210387, 0.418569148), (-0.0610684492, -0.30034253, 0.531521916, -0.0495839678, -0.309889913, 0.436521888), (0.00902154762, -0.424183369, 0.59987253, 0.00752553809, -0.417602986, 0.514872491), (-0.0123180598, -0.522113919, 0.658437729, -0.0135062579, -0.514138758, 0.593437731), (0.176820159, -0.0603209287, 0.344999999, 0.180327877, -0.0714151338, 0.25), (0.171714202, -0.190650612, 0.239000008, 0.159124836, -0.185496032, 0.164000005), (0.164840341, 0.345858514, 0.425000012, 0.164150342, 0.352001816, 0.349999994), (0.149714455, 0.640787721, 0.205000013, 0.142593816, 0.645647466, 0.140000015), (-0.181606427, -0.0659902543, 0.344999999, -0.179552004, -0.0565886796, 0.25), (-0.166951463, -0.200360343, 0.239000008, -0.173850551, -0.196076363, 0.164000005), (-0.160021141, 0.354961067, 0.425000012, -0.167232245, 0.360415757, 0.349999994), (-0.15143992, 0.643360257, 0.205000013, -0.149721071, 0.645491779, 0.140000015)]
def lambeaux():
    L = [('dos2', surf(.10, 172), .16, .015), ('dos1', surf(.24, 190), .20, .018), ('thorax', surf(-.24, 160), .17, .016), ('thorax', surf(-.30, 205), .19, .017), ('cou1', surf(-.42, 172), .17, .017), ('cou2', surf(-.52, 195), .13, .013)]
    for s, c in ((1, 'L'), (-1, 'R')): E, P, G, K = (J[n + '_' + c] for n in ('avant', 'main', 'jambe', 'canon')); L += [('avant_' + c, E + V((s * .010, .036, -.030)), .19, .015), ('avant_' + c, E.lerp(P, .42) + V((0, .018, -.030)), .15, .013), ('cuisse_' + c, G + V((s * .01, .05, .03)), .15, .014), ('canon_' + c, K + V((0, .02, -.03)), .13, .011)]
    for i, (p, a, l, w) in enumerate(L):
        noms = [f'lambeau{i}_{k}' for k in (0, 1)]; P = [a, V(PENTE[i][:3]), V(PENTE[i][3:])]; LAMBEAUX.append((noms, P, p)); w_ = lambda t, n=noms: {n[0]: 1.} if t < .35 else {n[1]: 1.} if t > .65 else {n[0]: .5, n[1]: .5}
        lame(P, (R(-1, 1), R(-1, 1), .1), w, w_, 'CHARBON', dents=.4, e=w * .45); tube([P[0] + V((w * .5, 0, .01)), P[1] + V((w * .8, .004, .01)), P[2] + V((w * .3, .006, l * .16))], [.0042, .0035, .0006], w_, 'MOUSSE' if i % 2 else 'BOIS', seg=3, sub=2)
def mousses():
    for p, n, r, os_ in ((surf(-.47, 78, 1.22), 8, .045, 'cou1'), (surf(-.46, -82, 1.22), 8, .045, 'cou1'), (surf(-.36, 100, 1.06), 6, .040, 'thorax'), (surf(-.36, -96, 1.06), 6, .040, 'thorax'), (surf(.02, 62, 1.0), 6, .03, 'dos3'), (surf(.30, -60, 1.02), 6, .03, 'dos1'), (QUEUE[4], 7, .03, 'queue4'), (QUEUE[5], 7, .025, 'queue5')):
        for _ in range(n): o = V((R(-1, 1), R(-1, 1), R(-1, 1))) * r; racine(p + o, V((p.x * 4, R(-.5, .8), R(-.6, .3))), R(.03, .07), R(.004, .008), os_, 'MOUSSE', n=2, tombe=.5, seg=3)

def construire():
    import matieres; vider(); alea.seed(5); LAMBEAUX.clear(); DOIGTS.clear(); torse(); queue(); lambeaux(); mousses()
    for s in (1, -1): jambe_avant(s); jambe_arriere(s)
    crane(); return maillage(NOM, matieres.materiaux(MATS, yeux=[TETE @ (V((s * OEIL.x, OEIL.y, OEIL.z)) + V((s * .86, -.50, .06)).normalized() * .030) for s in (-1, 1)], coeur=J['coeur'] + V((0, .01, .01))))
