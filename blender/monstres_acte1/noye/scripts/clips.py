"""The clips of the Noye, 60 images per second. Walk read on a motion capture: CMU 91_25 DragBadLegWalk, see ref/SOURCES.md."""
import rig as G; from squelette import *
S = math.sin; C_ = math.cos; tau = math.tau
MARCHE, V_MARCHE = 108 / 60, .80; REPOS, ATTAQUE = 5., 162 / 60
IMPACT, ARME = 1.00, .80                                                       # seconds: the hands reach the ground; end of the warning
GARDE = dict(bassin=(0, .02, -.045), bassinR=(3, 0, 0), dosR=(4, 0, 0), couR=(0, 0, 0), teteR=(-4, 0, 0), pied_L=(.02, -.24, 0), pied_R=(.0, .14, 0), piedR_L=(0, 0, 4), piedR_R=(0, 0, 8), main_L=(.05, .0, .07), main_R=(-.06, .04, .08), doigts_L=4., doigts_R=2.)
def plus(P, **k):
    o = dict(P)
    for n, v in k.items(): a = o.get(n, G.NEUTRE[n]); o[n] = tuple(x + y for x, y in zip(a, v)) if isinstance(v, tuple) else a + v
    return o

def repos(t):
    """Rooted, it sways as if a current went through it: the hips first, the back later, the head last, the arms float behind. The curtains follow on their own."""
    a = tau * t / REPOS; o = lambda r, k=1: S(k * a - r)      # r: how late
    P = plus(GARDE, bassin=(.045 * o(0), .022 * o(.6), .010 * o(1., 2) - .008), bassinR=(1.2 * o(.5), 2.2 * o(.2), 2.5 * o(.4)), dosR=(2.6 * o(1.1) + 1.4 * o(.6, 2), -5.5 * o(.9), 5.0 * o(1.0)), couR=(3.0 * o(1.7) + 1. * o(1., 2), -3. * o(1.6), 6. * o(1.7)), teteR=(3.0 * o(2.2) + 1.5 * o(2.0, 2), -5. * o(2.0), 5. * o(2.3)))
    for c, s, r in (('L', 1, 0.), ('R', -1, .7)):
        P = plus(P, **{f'main_{c}': (.045 * o(1.5) + .020 * o(r + .8, 2), .085 * o(1.3 + r), .035 * o(2.0 + r) + .012 * o(1.2, 2)), f'mainR_{c}': (9 * o(2.5 + r), 5 * s * o(2.2), 4 * o(1.8 + r)), f'doigts_{c}': 6 * o(3.0 + r) + 3 * o(1.4 + r, 2), f'ouvre_{c}': 3.5 * o(2.6 + r), f'epaule_{c}': (2.4 * o(1.3) * s + 1.5 * o(1.2, 2), 3 * o(1.2 + r), 0), f'etale_{c}': 1.5 * o(.6 + r)})
    return P

# walk: the left base is torn from the ground, lifted and stamped down; the right one only drags behind the hips
D_L, D_R, P_R = .68, .42, .60                                                  # share of the stride with the base on the ground; when the right one stops
L_L, L_R = V_MARCHE * MARCHE * D_L, V_MARCHE * MARCHE * D_R
Z_L = [(0, 0), (.10, .010), (.24, .115), (.50, .215), (.74, .190), (.90, .075), (1., 0)]; Y_L = [(0, 0), (.16, .015), (.36, .20), (.62, .66), (.84, .97), (1., 1.)]; T_L = [(0, 9), (.14, 17), (.34, 20), (.62, 2), (.86, -9), (1., 0)]
Z_R = [(0, 0), (.10, .012), (.30, .034), (.55, .026), (.80, .022), (.93, .012), (1., 0)]; Y_R = [(0, 0), (.14, .03), (.34, .30), (.50, .47), (.70, .82), (.88, .985), (1., 1.)]; T_R = [(0, 8), (.18, 14), (.5, 11), (.8, 6), (1., 0)]
def bord(ti): return .20 * S(math.radians(max(ti, 0))) + .24 * S(math.radians(max(-ti, 0)))      # it tips on its front edge, or on its back one: the edge stays on the ground
def base(p, d, av, ar, Y, Z, T):
    """One base of roots over a stride: p since it touched the ground, d share on the ground where it slides back at the steady speed of the walk. Returns y, z, tilt, how much the roots spread."""
    p %= 1
    if p < d: u = p / d; choc = math.exp(-(p / .055) ** 1.3) if p > 0 else 1.; ti = T[0][1] * lisse(u, .72); return av + (ar - av) * u, bord(ti), ti, 7 * lisse(p, 0, .025) * choc + 2
    s = (p - d) / (1 - d); q = lambda K: pchip([k[0] for k in K], [k[1] for k in K], s); v = (ar - av) / d * (1 - d); y = ar + (av - ar) * q(Y); y += v * (s * (1 - s) ** 5) + v * (-(1 - s) * s ** 5); return y, q(Z) + bord(q(T)), q(T), 2 * (1 - lisse(s, 0, .3)) - 6 * S(math.pi * s)
def marche(t):
    p = t / MARCHE; P = dict(G.NEUTRE); a = tau * p; K = CORPS(p)
    for c, dep, d, av, ar, Y, Z, T, lac in (('L', .0, D_L, -L_L * .56, L_L * .44, Y_L, Z_L, T_L, 6), ('R', P_R, D_R, .02, .02 + L_R, Y_R, Z_R, T_R, 14)):
        y, z, ti, et = base(p - dep, d, av, ar, Y, Z, T); sw = S(math.pi * min(max(((p - dep) % 1 - d) / (1 - d), 0), 1)); P['pied_' + c] = ((.03 + (.07 if c == 'L' else .05) * sw) * (1 if c == 'L' else -1), y, z); P['piedR_' + c] = (ti, 0, lac); P['etale_' + c] = et
    P.update(bassin=K['bassin'], bassinR=K['bassinR'], dosR=K['dosR'], couR=K['couR'], teteR=K['teteR'])
    r = lambda k: BRAS(p - k); q = r(0.)
    for c in 'LR': x = r(.0 if c == 'L' else .06); P['main_' + c] = x['main_' + c]; P['mainR_' + c] = r(.07)['mainR_' + c]; P['doigts_' + c] = r(.12)['doigts_' + c]; P['ouvre_' + c] = 3 + 3 * S(a - 1); P['epaule_' + c] = x['epaule_' + c]; P['suit_' + c] = .85
    return P
CORPS = Pistes(dict(                                                            # share of the stride: 0 the left base comes down, .60 the right one stops dragging, .68 the left one is torn out
    bassin=[(0, (.020, -.02, -.115)), (.09, (.055, -.01, -.165)), (.26, (.075, .01, -.105)), (.46, (.060, .03, -.075)), (.62, (.0, .02, -.085)), (.74, (-.075, .0, -.080)), (.86, (-.070, -.03, -.055))],
    bassinR=[(0, (4, -3, 9)), (.09, (9, -5, 7)), (.30, (6, -6, 4)), (.55, (3, -3, 6)), (.68, (0, 2, 10)), (.80, (-2, 5, 13)), (.92, (0, 1, 13))],
    dosR=[(0, (6, 2, -8)), (.11, (15, 5, -10)), (.30, (12, 9, -6)), (.55, (7, 5, -2)), (.70, (-2, -5, -6)), (.82, (-7, -9, -12)), (.93, (-2, -4, -12))],
    couR=[(0, (0, 0, -2)), (.15, (8, 2, -1)), (.35, (5, 4, 3)), (.62, (-1, 2, 0)), (.78, (-6, -3, -3)), (.92, (-5, -2, -4))],
    teteR=[(.03, (-6, 0, 0)), (.18, (4, -2, 2)), (.36, (-4, -8, 1)), (.64, (-6, -3, -1)), (.80, (-2, 5, -2)), (.94, (-9, 4, 0))]), 1.)
BRAS = Pistes(dict(                                                             # the arms hang and swing late, the right one with the left base
    main_L=[(.04, (.14, .16, .10)), (.20, (.16, .12, .06)), (.45, (.12, -.04, .07)), (.72, (.09, -.20, .10)), (.90, (.12, -.04, .13))], main_R=[(.04, (-.06, -.24, .09)), (.22, (-.08, -.20, .06)), (.48, (-.08, .02, .05)), (.74, (-.12, .20, .08)), (.90, (-.08, .04, .11))],
    mainR_L=[(.05, (-10, 0, 0)), (.25, (6, 0, 0)), (.50, (8, 0, 0)), (.78, (16, 0, 0)), (.92, (2, 0, 0))], mainR_R=[(.05, (14, 0, 0)), (.25, (10, 0, 0)), (.50, (4, 0, 0)), (.78, (-12, 0, 0)), (.92, (-4, 0, 0))],
    doigts_L=[(.1, 2.), (.35, 8.), (.75, 12.), (.92, 4.)], doigts_R=[(.1, 12.), (.35, 9.), (.72, 1.), (.90, 6.)], epaule_L=[(.05, (3, -8, 0)), (.12, (-4, -7, 0)), (.45, (1, 0, 0)), (.75, (8, 9, 0)), (.92, (9, -2, 0))], epaule_R=[(.05, (2, 9, 0)), (.12, (-5, 8, 0)), (.45, (2, 0, 0)), (.75, (5, -9, 0)), (.92, (4, 2, 0))]), 1.)

def avance(t): return 0.                                                        # it strikes without a step: it takes root
# attack: both arms rise high above the back while the heart races, both hands fall, then claw the ground and pull everything back to its feet
A = Pistes({
    'bassin': [(0, (0, .02, -.045)), (.22, (.01, .0, -.090)), (.62, (0, .10, -.015)), (.82, (0, .11, -.010)), (.93, (0, -.04, -.080)), (1.02, (0, -.13, -.185)), (1.14, (0, -.12, -.200)), (1.42, (0, .05, -.150)), (1.72, (0, .13, -.100)), (2.15, (0, .06, -.060)), (2.70, (0, .02, -.045))],
    'pi': [(0, 3), (.20, 9), (.62, -11), (.82, -13), (.93, 8), (1.02, 23), (1.14, 25), (1.45, 13), (1.75, 3), (2.70, 3)], 'dos': [(0, 4), (.20, 13), (.60, -26), (.82, -31), (.92, 0), (1.02, 40), (1.12, 44), (1.42, 32), (1.75, 10), (2.10, 1), (2.70, 4)],
    'cou': [(0, 0), (.20, 6), (.60, 4), (.82, 8), (.96, -10), (1.06, -26), (1.25, -18), (1.60, -4), (2.70, 0)], 'tete': [(0, -4), (.20, 4), (.55, 2), (.82, 14), (.96, 0), (1.07, -28), (1.18, -20), (1.50, -10), (1.80, 2), (2.2, -6), (2.70, -4)], 'secoue': [(0, 0), (1.12, 0), (1.26, 9), (1.42, -9), (1.58, 6), (1.75, -3), (1.95, 0), (2.70, 0)],
    'etale': [(0, 0), (.30, 5), (.80, 7), (1.02, 10), (1.5, 8), (2.2, 2), (2.70, 0)]})
# hands: away from their place at rest, in the space of the creature (x outwards), then bend, curl and spread
M_ = {'L': Pistes(dict(m=[(0, (.05, .0, .07)), (.16, (.10, .08, .04)), (.40, (.22, .10, .95)), (.62, (.16, .42, 2.42)), (.82, (.12, .52, 2.52)), (.90, (.0, -.10, 2.30)), (.965, (-.28, -.94, .80)), (1.00, (-.34, -.95, -.15)), (1.10, (-.34, -.93, -.20)), (1.22, (-.33, -.83, -.23)), (1.50, (-.22, -.38, -.26)), (1.68, (-.10, -.18, -.18)), (1.95, (.04, -.05, .02)), (2.70, (.05, .0, .07))], b=[(0, 0), (.16, 3), (.42, 8), (.66, -16), (.82, -26), (.91, -20), (1.00, 14), (1.10, 4), (1.30, 12), (1.52, 14), (1.75, 10), (2.1, 3), (2.70, 0)], d=[(0, 4), (.2, 16), (.60, -8), (.86, -12), (1.00, -4), (1.12, 8), (1.30, 20), (1.55, 24), (1.85, 16), (2.3, 6), (2.70, 4)], o=[(0, 0), (.6, 7), (1.0, 12), (1.3, 6), (1.7, 0), (2.70, 0)], h=[(0, 0), (.2, -4), (.62, 26), (.84, 28), (1.0, 4), (1.2, -4), (1.7, 0), (2.70, 0)], a=[(0, 0), (.62, -12), (.84, -14), (1.0, 20), (1.2, 18), (1.6, -4), (2.70, 0)], c=[(0, (0, 0, 0)), (.40, (.5, -.6, .1)), (.70, (.6, -1.2, .8)), (.86, (.7, -1.0, .6)), (1.0, (.6, 0, .2)), (1.5, (.5, .1, .1)), (2.70, (0, 0, 0))]))}
def attaque(t):
    k = A(t); P = dict(GARDE); g = lisse(t, .25, .50) * (1 - lisse(t, .80, .90)); f = S(tau * 5 * t) * g
    P.update(bassin=(k['bassin'][0] + .006 * f, k['bassin'][1], k['bassin'][2]), bassinR=(k['pi'], 0, 1.2 * f), dosR=(k['dos'], 1.2 * f, 1.5 * S(tau * 3.1 * t) * g), couR=(k['cou'], 0, k['secoue'] * .5), teteR=(k['tete'], 2 * f, k['secoue']), etale_L=k['etale'], etale_R=k['etale'])
    for c, s, r in (('L', 1, 0.), ('R', -1, .012)):      # the right hand comes a little later: never two exact halves
        m = M_['L'](max(t - r * lisse(t, .1, .4) * (1 - lisse(t, 1.9, 2.5)), 0)); w = lisse(t, .10, .35) * (1 - lisse(t, 1.75, 2.4)); mi = lambda x: V((x[0] * s, x[1], x[2])); q = mi(m['m']) + (V(GARDE['main_' + c]) - mi(GARDE['main_L'])) * (1 - w)
        P.update({'main_' + c: tuple(q), 'suit_' + c: 1 - w, 'mainR_' + c: (m['b'], 0, 0), 'doigts_' + c: m['d'] - (2 * (1 - w) if c == 'R' else 0), 'ouvre_' + c: m['o'], 'epaule_' + c: (m['h'], m['a'], 0), 'coude_' + c: (m['c'][0] * s, m['c'][1], m['c'][2])})
    return P

# it comes out of the lake: one hand, then the other, the antlers between them; it pushes, drags its roots out, shakes its head
SORTIE = 222 / 60
O_ = Pistes({'z': [(0, -3.30), (.35, -3.05), (.72, -2.75), (1.05, -2.30), (1.30, -2.18), (1.78, -1.22), (1.98, -1.12), (2.42, -.30), (2.62, -.06), (2.80, 0), (3.70, 0)], 'x': [(0, 0), (.6, .05), (1.0, -.05), (1.45, .04), (1.95, -.03), (2.5, .02), (3.70, 0)], 'pi': [(0, 0), (.9, 0), (1.30, 6), (1.78, 13), (2.08, 22), (2.45, 13), (2.80, 0), (3.70, 3)], 'dos': [(0, -8), (.9, -10), (1.30, 2), (1.78, 2), (2.08, 20), (2.45, 14), (2.80, -7), (3.05, 1), (3.70, 4)], 'ro': [(0, 0), (.6, 5), (1.0, -5), (1.5, 4), (2.0, -4), (2.6, 2), (3.70, 0)], 'cou': [(0, 6), (.9, 0), (1.30, 6), (1.78, -14), (2.12, 0), (2.7, -10), (3.05, 2), (3.70, 0)], 'tete': [(0, 22), (.8, 16), (1.30, -2), (1.78, -20), (2.12, -6), (2.7, -16), (3.05, -2), (3.70, -4)], 'secoue': [(0, 0), (2.45, 0), (2.64, 8), (2.82, -8), (3.00, 5), (3.18, -2), (3.35, 0), (3.70, 0)], 'etale': [(0, -8), (2.4, -8), (2.75, 9), (3.1, 3), (3.70, 0)]})
N_ = {'L': Pistes(dict(m=[(0, (-.30, .10, -2.60)), (.36, (-.22, -.12, -.44)), (.50, (-.10, -.27, -.80)), (.56, (-.10, -.28, -.845)), (1.98, (-.10, -.28, -.845)), (2.25, (-.04, -.16, -.45)), (2.72, (.09, .07, .04)), (3.70, (.05, .0, .07))], p=[(0, 0), (.33, 0), (.50, 1), (1.98, 1), (2.25, 0), (3.70, 0)], d=[(0, 4), (.34, -10), (.52, 2), (.80, 9), (1.9, 12), (2.2, 22), (2.7, 6), (3.70, 4)], o=[(0, 0), (.34, 9), (.60, 6), (2., 6), (2.4, 0), (3.70, 0)])),
      'R': Pistes(dict(m=[(0, (.30, .15, -2.80)), (.34, (.28, .10, -1.70)), (.72, (.20, .05, -.44)), (.86, (.03, -.03, -.80)), (.92, (.03, -.04, -.845)), (1.86, (.03, -.04, -.845)), (2.16, (.0, .02, -.45)), (2.66, (-.10, .10, .06)), (3.70, (-.06, .04, .08))], p=[(0, 0), (.69, 0), (.86, 1), (1.86, 1), (2.16, 0), (3.70, 0)], d=[(0, 6), (.70, -10), (.88, 2), (1.1, 9), (1.8, 13), (2.1, 22), (2.6, 4), (3.70, 2)], o=[(0, 0), (.70, 9), (.95, 6), (1.9, 6), (2.3, 0), (3.70, 0)]))}
def sortie(t):
    k = O_(t); P = dict(GARDE); u = lisse(t, 2.15, 2.85); b = GARDE['bassin']
    P.update(bassin=(k['x'], b[1] - .10 * lisse(t, .9, 1.6) * (1 - lisse(t, 2.1, 2.7)), b[2] + k['z']), bassinR=(k['pi'], k['ro'], 0), dosR=(k['dos'], -k['ro'], 0), couR=(k['cou'], 0, k['secoue'] * .5), teteR=(k['tete'], 0, k['secoue']), etale_L=k['etale'], etale_R=k['etale'])
    for c in 'LR': m = N_[c](t); p = GARDE['pied_' + c]; P.update({'pied_' + c: (p[0], p[1], k['z']), 'main_' + c: m['m'], 'plat_' + c: m['p'], 'doigts_' + c: m['d'], 'ouvre_' + c: m['o'], 'suit_' + c: u})
    return P

def battement(t, T): u = t % T / T; return 1 + .10 * math.exp(-((u - .12) / .07) ** 2) + .06 * math.exp(-((u - .34) / .07) ** 2)
def coeur_attaque(t): h = lisse(t, .05, .6) * (1 - lisse(t, 1.05, 1.7)); return 1 + .10 * h + (.06 + .10 * h) * S(tau * 5 * t) * lisse(t, 0, .15) * (1 - lisse(t, 2.2, 2.7))
CLIPS = dict(Repos=(repos, REPOS, True, 0., lambda t: battement(t, 2.5)), Marche=(marche, MARCHE, True, V_MARCHE, lambda t: battement(t, MARCHE)), Attaque=(attaque, ATTAQUE, False, 0., coeur_attaque), Sortie=(sortie, SORTIE, False, 0., lambda t: battement(t, .85) + .12 * lisse(t, 2.3, 2.8) * (1 - lisse(t, 2.9, 3.6))))
PLACE = dict(Repos=(1.9, -2.2, 24), Marche=(2.6, -3.4, 60), Attaque=(1.0, -2.35, 10), Sortie=(1.6, -2.6, 20))          # in front of the orc, for commun/scene.py
def ecrire_clips(r, noms=None):
    poses = {}
    for n, (f, d, boucle, v, c, *_) in CLIPS.items():
        if noms and n not in noms and n != 'Repos': continue
        loin = {}
        def g(t):
            p = G.poser(f(t))
            for k, x in G.poser.reste.items():
                if x > .002: loin[k] = max(loin.get(k, (0, 0)), (round(x, 3), round(t, 2)))
            return p
        poses[n] = clip(r, G.OS, G.chaines(), n, g, d, boucle, v, avance if n == 'Attaque' else lambda t: 0., c, amorce=max(3, round(4 / d)), repos=None if boucle else poses['Repos'][0], part=n != 'Sortie', sol=-9. if n == 'Sortie' else .012); print('  membre trop court (ecart, seconde) :', loin or 'jamais')
    return poses
