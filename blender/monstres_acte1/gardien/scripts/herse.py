"""herse.py : the gate that lies under the paving (spell Herse). Its bars come out in a ring around the player, and close in at every pull. One of them broke long ago: that is the way out.
It has no bone of the creature: in the game, one mesh for each bar and this table. Metres, seconds, space of the creature (it looks towards -y). barre(j, t) gives the place of bar j; the geometry is built with the iron tools of fer.py and gets the same rusted iron (matiere.fer_)."""
import math
# ------------------------------------------------------------ numbers for Unity
CENTRE = (0., -12.9)                                                              # middle of the ring
N = 19                                                                            # places on the ring; one is the broken bar
BRISE = 157.                                                                      # degrees, from the giant towards his left (right of the picture): where the broken bar stands. In front, a little to the right: the gap faces the camera, the player shows through it; on the sides the bars hide each other
PLACE_VIDE = 2.4                                                                  # the broken place is this many times wider than the others
POINTENT, SORTENT = 2.45, 3.35                                                    # the slabs swell and the tips show; the bars burst out
TRACTIONS = [(4.80, 5.3, 4.05), (6.25, 4.05, 2.90), (7.70, 2.90, 1.80)]           # second, radius before, after
TOMBENT = 9.05                                                                    # he lets go: they fall back into their holes
DUREE_T = .34                                                                     # a pull
# ------------------------------------------------------------
import random; _r = random.Random(11); _u = 360. / (N - 1 + PLACE_VIDE)
AZ = [BRISE] + [BRISE + _u * (PLACE_VIDE / 2 + .5 + i) + _r.uniform(-.10, .10) * _u for i in range(N - 1)]      # 0: the broken one. Azimuth: 0 towards the giant (+y), positive towards +x
HAUT = [2.1] + [_r.uniform(4.0, 5.0) for _ in range(N - 1)]; PENCHE = [(_r.uniform(-4, 4), _r.uniform(-2, 5)) for _ in range(N)]; PENCHE[0] = (3., -12.); PENCHE[1] = (-9., -3.); PENCHE[-1] = (9., -3.)      # sideways, towards the middle, degrees; the two neighbours of the broken bar lean away from it
RETARD = [abs((a + 180) % 360 - 180) / 180 * .26 + _r.uniform(0, .07) for a in AZ]      # those next to the giant come first
lisse = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(min(max((x - a) / (b - a), 0.), 1.))
def rayon(t):
    r = TRACTIONS[0][1]
    for t0, a, b in TRACTIONS: u = min(max((t - t0) / DUREE_T, 0), 1); r += (b - a) * (1 - (1 - u) ** 2.2)
    return r
def sortie(j, t):
    """Share of its height that is out of the ground, 0 to 1 and a little more."""
    t -= RETARD[j]; h = HAUT[j]; p = .34 / h * lisse(t, POINTENT, POINTENT + .5) * (1 + .15 * math.sin(31 * t) * (t < SORTENT)); u = min(max((t - SORTENT) / .30, 0), 1); m = p + (1 - p) * (1 - (1 - u) ** 2.6) + .035 * math.sin(min(max((t - SORTENT - .22) / .45, 0), 1) * math.tau) * (1 - lisse(t, SORTENT + .22, SORTENT + .7)); c = max(t - TOMBENT, 0); return m - 1.12 * min(.5 * 9.8 * c * c / (h + .6), 1)
def barre(j, t):
    """(x, y, z of its foot at ground level, azimuth, sideways tilt, tilt to the middle)."""
    r = rayon(t); a = math.radians(AZ[j]); v = 0.
    for t0, x, y in TRACTIONS: s = t - t0; v += 0 if s < 0 else -9. * math.sin(min(s / .30, 1) * math.pi) + (6. * math.exp(-(s - .3) * 3.2) * math.sin((s - .3) * 13) if s > .3 else 0.)      # the foot goes first, the top stays behind, then swings
    lat, ver = PENCHE[j]; f = 1 - .55 * lisse(r, 5.3, 1.8) if j else 1.; e = .35 * lisse(t, SORTENT, SORTENT + .4) * (j == 0); return CENTRE[0] + (r + e) * math.sin(a), CENTRE[1] + (r + e) * math.cos(a), (sortie(j, t) - 1) * (HAUT[j] + .15), AZ[j], lat * f, ver + v
def quand(d):
    """Second when the ring has closed in by d metres: the bars tear the paving open on their way."""
    for t0, a, b in TRACTIONS:
        if TRACTIONS[0][1] - d >= b: u = 1 - max((TRACTIONS[0][1] - d - b) / (a - b), 0) ** (1 / 2.2); return t0 + DUREE_T * u
    return TRACTIONS[-1][0] + DUREE_T
# ------------------------------------------------------------ geometry
def forger(j, V, fer, F, R, tau):
    """Bar j around its own foot: x along the ring, y outwards, z up. Square iron, forged and twisted, eaten by rust at the level of the ground; a leaf-shaped point; what is left of the rails, riveted with a collar."""
    h = HAUT[j]; cassee = j == 0; n = 30; ph, ph2 = R(0, tau), R(0, tau); tz = R(.30, .55) * h; tour = R(1.1, 2.2) * (1 if R(0, 1) < .5 else -1); w, e = .30 * R(.92, 1.08), .185
    axe = lambda z: V((.085 * math.sin(z * 1.25 + ph) + .03 * math.sin(z * 3.7 + ph2), .075 * math.sin(z * 1.1 + ph2) + .022 * math.sin(z * 4.3 + ph), z)); fin = h - .72 if not cassee else h; Z = [-1.6 + (fin + 1.6) * i / (n - 1) for i in range(n)]; tors = lambda z: tour * tau * .5 * min(max((z - tz + .55) / 1.1, 0), 1); N_ = [V((math.sin(tors(z)), math.cos(tors(z)), 0)) for z in Z]; ronge = [(.80 if abs(z) < .22 else 1.) * R(.88, 1.08) for z in Z]
    fer.bande([axe(z) - n_ * e / 2 for z, n_ in zip(Z, N_)], N_, w, e, 'racine', biseau=.026, use=.010, sale=.45, mince=ronge)
    if cassee:                                                                    # torn off: three long splinters bent outwards, all that is left of it
        p = axe(fin)
        for x, l, d in ((-.10, .62, (-.45, .75, .75)), (.03, .95, (.10, 1., .62)), (.12, .48, (.55, .30, .8))): fer.pointe(p + V((x, 0, -.08)), d, l, .15, 'racine', haut=(0, 1, .2), pied=.05, ventre=1.05, plat=.5)
    else:
        p = axe(fin); d = (axe(fin) - axe(fin - .4)).normalized(); fer.bande([p + V((x, -e * .72, z)) for x, z in ((-w * .72, -.06), (0, -.03), (w * .72, -.06))], [V((0, -1, 0))] * 3, .16, .05, 'racine', biseau=.012); fer.bande([p + V((x, e * .72, z)) for x, z in ((w * .72, -.06), (0, -.03), (-w * .72, -.06))], [V((0, 1, 0))] * 3, .16, .05, 'racine', biseau=.012)
        fer.pointe(p, d + V((R(-.10, .10), R(-.10, .10), 0)), .86, w * 1.25, 'racine', haut=(0, 1, 0), pied=.08, ventre=1.45, plat=.42)
        for s in (-1, 1): fer.pointe(p + V((s * w * .45, 0, -.10)), (s * .95, 0, R(.35, .8)), R(.24, .36), .10, 'racine', haut=(0, 1, 0), pied=.06, ventre=1.15, plat=.6)      # barbs
    # rails: pieces of flat iron, broken off between two bars. Behind for one bar, in front for the next: they slide over each other when the ring closes
    proche = abs((AZ[j] + 180) % 360 - 180) > 125                                 # on the side of the camera they are low and high: the player stays in sight
    for q, z in enumerate((.95, 3.35) if proche else (1.25, 2.85) if not cassee else (.62,)):
        if z > fin - .3: continue
        c = axe(z); y0 = (.15 if j % 2 else -.15) * (1.25 if q else 1.); l = [R(.62, .92), R(.62, .92)]
        if j == 1: l[0] = .30                                                     # beside the way out the rails are torn: short, curled outwards
        if j == N - 1: l[1] = .30
        if cassee: l = [R(.25, .35), R(.40, .5)]
        libre = (j == 1, j == N - 1); r_ = 5.3; pts = []
        for x in (-l[0], -l[0] * .7, -.2, .2, l[1] * .7, l[1]):
            k = abs(x) / .9; b = (x < -.2 and libre[0]) or (x > .2 and libre[1]) or cassee and abs(x) > .2; pts.append(c + V((x, y0 - x * x / (2 * r_) + (.55 * k * k if b else 0), R(-.02, .02) - .10 * k * (R(0, 1) < .5) + (.35 * k * k if b else 0))))
        g = 1 if y0 > 0 else -1; fer.bande(pts if g > 0 else pts[::-1], [V((0, g, 0))] * 6, .20, .060, 'racine', biseau=.014, use=.012, sale=.5, mince=[.55, .95, 1, 1, .95, .6])
        for p, s in ((pts[0], -1), (pts[-1], 1)): fer.pointe(p + V((0, .02 * g, R(-.05, .05))), (s, R(.1, .7), R(-.5, .6)), R(.14, .30), .13, 'racine', haut=(0, 1, 0), pied=.03, ventre=1., plat=.35)      # ragged ends
        fer.bande([c + V((x, g * (e * .5 + .13), z_)) for x, z_ in ((-.21, 0), (0, .01), (.21, 0))][::-g], [V((0, g, 0))] * 3, .30, .045, 'racine', biseau=.012)      # collar plate and its studs
        for x in (-.14, .14):
            for z_ in (-.09, .09): fer.clou(c + V((x, g * (e * .5 + .175), z_)), (0, g, 0), .040, 'racine', 1.1, haut=(0, 0, 1))
        fer.bande([c + V((x, -g * (e * .5 + .02), 0)) for x in (-.20, 0, .20)][::g], [V((0, -g, 0))] * 3, .16, .040, 'racine', biseau=.010)
    if not cassee and R(0, 1) < .38:                                              # a bit of chain still hooked to it
        p = axe(R(1.7, 2.4)) + V((R(-.1, .1), -.20, 0)); d = V((0, 0, -1))
        for i in range(int(R(2, 5))): fer.maillon(p + d * (.30 * i), d + V((R(-.1, .1), R(-.1, .1), 0)), V((1, .2, 0)) if i % 2 else V((.2, 1, 0)), 'racine', .46, .31, .052, 10, 5)
def morceau_tombe(V, fer, R, tau):
    """What broke off: the upper half of the bar, thrown down outside the ring, its point still on it."""
    Z = [i * .28 for i in range(11)]; ax = lambda z: V((z, .10 * math.sin(z * 1.4), .02 * math.sin(3 * z))); fer.bande([ax(z) for z in Z], [V((0, 0, 1))] * 11, .30, .185, 'racine', biseau=.026, use=.012, sale=.5, mince=[.4, .85] + [1.] * 9); fer.pointe(ax(2.75), (1, .08, 0), .9, .37, 'racine', haut=(0, 0, 1), pied=.08, ventre=1.45, plat=.42); fer.pointe(ax(0), (-1, .3, .2), .4, .16, 'racine', haut=(0, 0, 1), pied=.03, ventre=1., plat=.5)
    for x in (.8, 2.1): p = ax(x); fer.bande([p + V((.03 * y, y, .12 + .10 * y * y)) for y in (-.62, -.3, 0, .3, .55)], [V((0, 0, 1))] * 5, .20, .06, 'racine', biseau=.014, use=.012, mince=[.5, 1, 1, 1, .6]); [fer.clou(p + V((s * .07, q, .185)), (0, 0, 1), .04, 'racine', 1.1) for s in (-1, 1) for q in (-.12, .12)]
class Herse:
    def __init__(s, S, sens, depart):
        import bpy, numpy as np, modele as M, fer, formes as F, assemble as X, matiere as T; from mathutils import Vector as V, Matrix; from formes import R, alea
        s.V, s.M, s.sens, s.dep = V, Matrix, sens, depart; mat = T.fer_('FX_Herse', clair=1.); s.o = []
        for j in range(N + 1):
            F.vider(); alea.seed(400 + j); (forger(j, V, fer, F, R, math.tau) if j < N else morceau_tombe(V, fer, R, math.tau)); o = X.boite_objet(f'FX_Barre{j:02d}'); me = o.data; P = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3) + (3.1 * j, 0, 0); me.attributes.new('REPOS', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', P.ravel()); me.materials.clear(); me.materials.append(mat); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); s.o.append(o)
        s.n = sum(len(p.vertices) - 2 for o in s.o for p in o.data.polygons)
    def image(s, t):
        V, M, r = s.V, s.M, math.radians
        for j, o in enumerate(s.o[:N]):
            x, y, z, a, l, v = barre(j, t); o.hide_render = z < -HAUT[j] - .1; m = M.Rotation(-r(a), 4, 'Z') @ M.Rotation(r(l), 4, 'Y') @ M.Rotation(r(v), 4, 'X'); o.matrix_world = M.Translation(s.dep + s.sens @ V((x, y, 0))) @ s.sens.to_4x4() @ m @ M.Translation(V((0, 0, z)))
        o = s.o[N]; a = r(AZ[0]); u = lisse(t, SORTENT + RETARD[0], SORTENT + RETARD[0] + .55); o.hide_render = u <= 0; d = TRACTIONS[0][1] + .6 + 1.7 * u; b = a - .62 * u; p = V((CENTRE[0] + d * math.sin(b), CENTRE[1] + d * math.cos(b), .10 + 1.9 * 4 * u * (1 - u) - 1. * (1 - u))); o.matrix_world = M.Translation(s.dep + s.sens @ p) @ s.sens.to_4x4() @ M.Rotation(math.pi / 2 - a + .30 + 1.9 * (1 - u), 4, 'Z') @ M.Rotation(-1.2 * (1 - u), 4, 'Y')      # it jumps out with the others and falls flat outside, to the right, in sight of the camera
if __name__ == '__main__':                                                        # they are down before and after, out in between, and never cross the middle
    for j in range(N): assert sortie(j, 0) <= 0 and .95 < sortie(j, 4.6) < 1.05 and sortie(j, 11.) < -.1
    assert rayon(0) == 5.3 and abs(rayon(9) - 1.8) < 1e-9 and abs(rayon(quand(2.)) - 3.3) < 1e-6 and len(AZ) == N; print('herse : ok')
