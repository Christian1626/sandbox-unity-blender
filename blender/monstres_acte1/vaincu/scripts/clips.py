"""The clips of the Vaincu, 60 images per second: he lives behind his shield."""
import rig as G; from squelette import *
S = math.sin; tau = math.tau
MARCHE, V_MARCHE = 84 / 60, .78; REPOS, ATTAQUE, COUP = 6., 150 / 60, 96 / 60
IMPACT, ARME = .98, .80                                                        # seconds: the point goes through; end of the warning
# behind the shield: left foot in front, back bent, the shield before the chest, the spear low along the right hip
GARDE = dict(bassin=(0, .02, -.065), bassinR=(3, 0, -16), dosR=(3, 0, 4), couR=(2, 0, 6), teteR=(-6, 0, 5), pied_L=(.03, -.26, 0), pied_R=(-.05, .20, 0), piedR_L=(0, 0, 4), piedR_R=(0, 0, 24), bouclier=(-.24, -.25, -.15), bouclierR=(6, 0, -4), lance=(-.05, .18, .03), lanceR=(21, 0, -5), coude_R=(-.1, .2, .1))
def plus(P, **k):
    o = dict(P)
    for n, v in k.items(): a = o.get(n, G.NEUTRE[n]); o[n] = tuple(x + y for x, y in zip(a, v)) if isinstance(v, tuple) else a + v
    return o

# at rest: he sinks behind the shield, his head falls; it comes up again by jerks, as if someone pulled on it, looks over the rim, and falls again
R_ = Pistes(dict(
    tete=[(.30, 5.), (1.70, 17.), (2.35, 20.), (2.47, 9.), (2.62, 11.5), (2.95, 12.), (3.06, -1.), (3.20, 2.), (3.42, 1.5), (3.53, -9.), (3.70, -6.), (4.70, -5.)], penche=[(.4, -2.), (1.9, 5.), (2.46, 6.5), (2.60, 3.), (3.06, -2.), (3.55, -5.), (4.8, -3.)], lacet=[(.5, 0.), (2.3, 3.), (3.1, -2.), (3.65, -9.), (4.25, -8.), (4.75, 9.), (5.35, 7.)],
    affaisse=[(.2, -.004), (2.2, -.040), (2.46, -.042), (2.62, -.026), (3.10, -.014), (3.60, .002), (4.6, .0)], dos=[(.3, 0.), (2.25, 6.), (2.50, 4.5), (3.12, 1.), (3.62, -2.5), (4.8, -1.)],
    bou=[(.4, 0.), (2.35, -.045), (2.55, -.030), (3.10, -.018), (3.60, .012), (3.80, .004), (5.2, .0)], pique=[(.6, 0.), (2.5, 5.), (3.15, 3.5), (3.75, -2.), (4.9, -.5)]), REPOS)
def repos(t):
    a = tau * t / REPOS; o = lambda r, k=1: S(k * a - r); k, k1, k2 = R_(t), R_(t - .10), R_(t - .16)      # what is far from the spine comes late
    return plus(GARDE, bassin=(.016 * o(.4), .008 * o(1.2), k['affaisse'] + .005 * o(0, 3)), bassinR=(.6 * o(.9), 1.3 * o(.4), 1.5 * o(.8)), dosR=(k['dos'] + 1.1 * o(.6, 3), -1.4 * o(.7), 1.8 * o(1.2)), couR=(k['tete'] * .35, k['penche'] * .4, k['lacet'] * .3), teteR=(k['tete'] * .65, k['penche'], k['lacet']),
        epaule_L=(1.6 * o(.9, 3), 1.5 * o(1.0), 0), epaule_R=(1.8 * o(.7, 3) - k['dos'] * .4, 2 * o(1.4), 0), bouclier=(.010 * o(.9), .008 * o(.5, 3), k1['bou'] + .004 * o(1.2, 3)), bouclierR=(-60 * k1['bou'] + .6 * o(1., 3), 1.6 * o(1.4), 2.2 * o(1.1)), lance=(.006 * o(.3), .012 * o(.9), k1['bou'] * .5 + .006 * o(.9, 3)), lanceR=(k2['pique'] + .5 * o(1.4, 3), 3 * o(2.), 1.8 * o(1.6)), coude_L=(.05 * o(.6), 0, .04 * o(1.1, 3)))

# walk: under cover, stiff and heavy; the knees hardly bend, the soles come down flat, the right one a little late and lower
D_ = .64; PAS = V_MARCHE * MARCHE * D_                                          # share of the stride with the foot on the ground, and how far it slides back meanwhile
def bord(ti): return .340 * S(math.radians(max(-ti, 0)))                        # toes up: it rests on its heel of roots
def marche(t):
    p = t / MARCHE; a = tau * p; K = CORPS(p); P = dict(GARDE)
    for c, dep, haut, plie, y0 in (('L', 0., .125, 20, -.05), ('R', .515, .095, 24, -.02)):
        y, z, ti, f = foulee(p - dep, D_, y0 - PAS * .5, y0 + PAS * .5, haut, 17, plie, 12); s = 1 if c == 'L' else -1; sw = S(math.pi * min(max(((p - dep) % 1 - D_) / (1 - D_), 0), 1))
        P['pied_' + c] = (s * (.005 + .035 * sw), y, z + bord(ti)); P['piedR_' + c] = (ti, 0, 5 if c == 'L' else 14); P['orteil_' + c] = max(ti, 0) * (1 - sw) - f * .5
    P.update({n: K[n] for n in ('bassin', 'bassinR', 'dosR', 'couR', 'teteR', 'epaule_L', 'epaule_R')}); q = CORPS(p - .05); b, l, r = q['bouclier'], q['lance'], CORPS(p - .10)
    P.update(bouclier=tuple(x + y for x, y in zip(GARDE['bouclier'], b)), bouclierR=tuple(x + y for x, y in zip(GARDE['bouclierR'], q['bouclierR'])), lance=tuple(x + y for x, y in zip(GARDE['lance'], l)), lanceR=tuple(x + y for x, y in zip(GARDE['lanceR'], r['lanceR']))); return P
CORPS = Pistes(dict(                                                            # share of the stride: 0 the left foot comes down, .515 the right one
    bassin=[(0, (.0, -.02, -.105)), (.08, (.022, -.02, -.135)), (.28, (.040, .0, -.088)), (.48, (.010, .0, -.105)), (.59, (-.018, .0, -.140)), (.79, (-.038, -.01, -.084))],
    bassinR=[(0, (3, 0, -12)), (.09, (5, -2.6, -14)), (.30, (3, -1.6, -19)), (.52, (3, 0, -24)), (.61, (6, 3.0, -23)), (.82, (3, 1.6, -17))], dosR=[(.02, (3, 0, 2)), (.13, (7, 2, 3)), (.34, (3, 1.5, 7)), (.54, (3, 0, 12)), (.65, (7.5, -2.2, 11)), (.86, (3, -1.6, 6))],
    couR=[(.05, (2, 0, 6)), (.18, (5, 1, 6)), (.40, (2, 0, 7)), (.57, (2, 0, 8)), (.70, (5, -1, 7)), (.90, (2, 0, 6))], teteR=[(.07, (-9, 0, 4)), (.20, (-6, 2, 4)), (.42, (-9, 0, 4)), (.60, (-9, 0, 4)), (.73, (-5, -2.5, 5)), (.92, (-9, 0, 4))],
    epaule_L=[(.02, (2, 0, 0)), (.12, (-3, 1, 0)), (.40, (2, 0, 0)), (.62, (-3, 2, 0)), (.86, (3, 0, 0))], epaule_R=[(.02, (2, 3, 0)), (.12, (-3, 2, 0)), (.40, (3, -5, 0)), (.62, (-3, -7, 0)), (.86, (3, 0, 0))],
    bouclier=[(.0, (.0, -.04, -.043)), (.09, (.006, -.04, -.082)), (.30, (.012, -.05, -.046)), (.52, (-.004, -.04, -.047)), (.61, (-.008, -.04, -.086)), (.82, (-.012, -.05, -.044))], bouclierR=[(.02, (0, 0, 0)), (.11, (4, 1.5, 1)), (.32, (-1, 1, 3)), (.54, (0, 0, 2)), (.63, (4.5, -2, 0)), (.84, (-1, -1.5, -2))],
    lance=[(.0, (.0, .00, .00)), (.10, (-.01, -.02, -.022)), (.30, (-.02, -.03, .012)), (.52, (.0, .02, .010)), (.62, (.0, .05, -.020)), (.82, (.0, .05, .014))], lanceR=[(.0, (-1, 0, 0)), (.11, (4, 3, 1)), (.32, (-2, 0, 2)), (.53, (-1, 0, -1)), (.64, (4.5, -3, -3)), (.85, (-2, 0, -1))]), 1.)

def avance(t): return 0.                                                        # the lunge is one step of the left foot, and back: he does not leave his place
# attack: he gathers behind the shield, opens it like a door, the right arm cocks far behind while the heart races; the left foot stamps, the spear goes straight past the edge of the shield
A = Pistes({
    'bassin': [(0, (0, .02, -.065)), (.24, (.0, .05, -.135)), (.60, (-.03, .15, -.100)), (.80, (-.035, .17, -.092)), (.90, (-.01, -.08, -.130)), (.98, (.02, -.36, -.205)), (1.07, (.02, -.41, -.225)), (1.32, (.02, -.31, -.180)), (1.62, (.01, -.06, -.125)), (1.90, (0, .05, -.105)), (2.50, (0, .02, -.065))],
    'bassinR': [(0, (3, 0, -16)), (.24, (8, 0, -18)), (.60, (0, 2, -32)), (.80, (-1, 2, -34)), (.98, (12, 0, 4)), (1.08, (13, 0, 7)), (1.34, (10, 0, -2)), (1.70, (7, 0, -18)), (2.50, (3, 0, -16))], 'dosR': [(0, (3, 0, 4)), (.24, (15, 0, 6)), (.60, (-4, 3, -24)), (.80, (-7, 4, -29)), (.89, (2, 2, -10)), (.98, (14, -2, 22)), (1.07, (16, -2, 26)), (1.34, (13, 0, 15)), (1.70, (11, 0, 2)), (2.50, (3, 0, 4))],
    'couR': [(0, (2, 0, 6)), (.24, (6, 0, 6)), (.62, (2, 0, 15)), (.80, (4, 0, 17)), (.99, (-4, 0, -6)), (1.12, (-2, 0, -8)), (1.4, (0, 0, -5)), (1.8, (2, 0, 6)), (2.50, (2, 0, 6))], 'teteR': [(0, (-6, 0, 5)), (.24, (3, 0, 5)), (.60, (-1, -5, 17)), (.80, (4, -6, 19)), (.99, (-12, 0, -13)), (1.12, (-9, 0, -14)), (1.42, (-9, 0, -7)), (1.85, (-2, 2, 6)), (2.50, (-6, 0, 5))],
    'pied_L': [(0, (.03, -.26, 0)), (.64, (.03, -.26, 0)), (.79, (.04, -.36, .125)), (.93, (.05, -.70, .0)), (1.36, (.05, -.70, 0)), (1.54, (.05, -.48, .085)), (1.76, (.03, -.26, 0)), (2.50, (.03, -.26, 0))], 'tilt_L': [(0, 0), (.64, 0), (.72, 9), (.88, -12), (.95, 0), (1.34, 0), (1.44, 10), (1.70, -5), (1.78, 0), (2.50, 0)], 'tilt_R': [(0, 0), (.80, 0), (.98, 27), (1.10, 31), (1.34, 24), (1.66, 0), (2.50, 0)],
    'bouclier': [(0, (-.24, -.25, -.15)), (.24, (-.25, -.22, -.12)), (.44, (-.10, -.19, -.01)), (.62, (.17, -.06, .06)), (.80, (.23, .0, .060)), (.98, (.36, .10, .03)), (1.10, (.37, .10, .01)), (1.34, (.28, -.06, .03)), (1.62, (-.10, -.44, -.07)), (1.76, (-.25, -.40, -.13)), (1.92, (-.24, -.24, -.165)), (2.50, (-.24, -.25, -.15))], 'bouclierR': [(0, (6, 0, -4)), (.24, (11, 0, -7)), (.44, (2, -4, 16)), (.62, (-2, -8, 50)), (.80, (-3, -9, 60)), (.98, (2, 4, 82)), (1.10, (4, 6, 86)), (1.34, (3, 3, 66)), (1.62, (0, -2, 6)), (1.76, (10, 0, -9)), (1.92, (5, 0, -3)), (2.50, (6, 0, -4))],
    'lance': [(0, (-.05, .18, .03)), (.24, (-.06, .27, .05)), (.60, (-.10, .60, .36)), (.80, (-.11, .66, .39)), (.89, (.03, .16, .36)), (.98, (.22, -1.02, .30)), (1.07, (.24, -1.10, .27)), (1.22, (.21, -.92, .24)), (1.60, (.02, -.02, .12)), (1.90, (-.06, .24, .05)), (2.50, (-.05, .18, .03))], 'lanceR': [(0, (21, 0, -5)), (.24, (17, 0, -4)), (.52, (4, 8, -2)), (.68, (2, 12, 1)), (.80, (1, 14, 2)), (.90, (3, 6, 1)), (.98, (3, -4, 0)), (1.07, (5, -8, 0)), (1.30, (8, 0, -2)), (1.62, (15, 0, -6)), (1.90, (23, 0, -6)), (2.50, (21, 0, -5))],
    'coude_R': [(0, (-.1, .2, .1)), (.60, (-.5, .1, .9)), (.82, (-.5, .1, 1.0)), (.98, (-.5, -.3, .2)), (1.4, (-.3, -.1, .1)), (2.50, (-.1, .2, .1))], 'epaule_R': [(0, (0, 0, 0)), (.60, (8, -16, 0)), (.80, (9, -18, 0)), (.98, (0, 20, 0)), (1.10, (-2, 22, 0)), (1.50, (0, 6, 0)), (2.50, (0, 0, 0))], 'epaule_L': [(0, (0, 0, 0)), (.24, (3, 6, 0)), (.62, (0, -6, 0)), (.98, (-2, -10, 0)), (1.6, (0, 3, 0)), (2.50, (0, 0, 0))]})
def frappe(K, t, g):
    """Common to both blows: K the tracks, g: share of the shiver of the roots while the heart races."""
    k = K(t); P = dict(GARDE); f = S(tau * 6 * t) * g
    P.update({n: v for n, v in k.items() if n in P or n in G.NEUTRE}); P.update(piedR_L=(k['tilt_L'], 0, 4), piedR_R=(k['tilt_R'], 0, 24), orteil_L=max(k['tilt_L'], 0) * (k['pied_L'][2] < .002), orteil_R=max(k['tilt_R'], 0)); z = k['pied_L']; P['pied_L'] = (z[0], z[1], z[2] + bord(k['tilt_L']) + .0004 * max(k['tilt_L'], 0)); z = P['pied_R']; P['pied_R'] = (z[0], z[1], z[2] + .0004 * max(k['tilt_R'], 0))      # the pads of the toes bend under the raised heel
    P = plus(P, bassin=(.004 * f, 0, 0), dosR=(.7 * f, 0, 1.0 * S(tau * 4.3 * t) * g), teteR=(0, 1.8 * f, 0), lanceR=(.9 * S(tau * 7 * t) * g, 0, .7 * f), bouclierR=(.8 * f, 0, .9 * S(tau * 5 * t) * g)); return P
def attaque(t): return frappe(A, t, lisse(t, .30, .55) * (1 - lisse(t, .80, .90)))

# short blow of the shield: he sinks, then throws the whole disc forward with his shoulder
B_ = Pistes({
    'bassin': [(0, (0, .02, -.065)), (.30, (.0, .12, -.150)), (.46, (.0, .13, -.155)), (.62, (.01, -.20, -.130)), (.72, (.01, -.24, -.145)), (.96, (.0, -.10, -.110)), (1.25, (0, .03, -.095)), (1.60, (0, .02, -.065))], 'bassinR': [(0, (3, 0, -16)), (.30, (8, 0, -2)), (.46, (9, 0, 0)), (.62, (10, 0, -26)), (.74, (10, 0, -28)), (1.05, (6, 0, -19)), (1.60, (3, 0, -16))], 'dosR': [(0, (3, 0, 4)), (.30, (17, 0, 14)), (.46, (18, 0, 16)), (.62, (10, 0, -13)), (.74, (12, 0, -15)), (1.05, (9, 0, 0)), (1.60, (3, 0, 4))],
    'couR': [(0, (2, 0, 6)), (.35, (3, 0, -4)), (.62, (-2, 0, 13)), (.78, (4, 0, 13)), (1.60, (2, 0, 6))], 'teteR': [(0, (-6, 0, 5)), (.35, (2, 0, -4)), (.62, (-10, 0, 13)), (.76, (2, 0, 12)), (1.0, (-8, 0, 7)), (1.60, (-6, 0, 5))],
    'pied_L': [(0, (.03, -.26, 0)), (.40, (.03, -.26, 0)), (.50, (.03, -.34, .07)), (.60, (.03, -.50, 0)), (.92, (.03, -.50, 0)), (1.05, (.03, -.38, .06)), (1.20, (.03, -.26, 0)), (1.60, (.03, -.26, 0))], 'tilt_L': [(0, 0), (.40, 0), (.45, 6), (.56, -8), (.62, 0), (.92, 0), (1.0, 6), (1.14, -4), (1.21, 0), (1.60, 0)], 'tilt_R': [(0, 0), (.48, 0), (.62, 18), (.76, 20), (1.1, 0), (1.60, 0)],
    'bouclier': [(0, (-.24, -.25, -.15)), (.30, (-.20, -.20, -.07)), (.46, (-.20, -.19, -.07)), (.62, (-.20, -.72, .02)), (.70, (-.20, -.75, .02)), (.98, (-.23, -.38, -.09)), (1.22, (-.24, -.23, -.16)), (1.60, (-.24, -.25, -.15))], 'bouclierR': [(0, (6, 0, -4)), (.30, (17, 0, 4)), (.46, (19, 0, 6)), (.58, (-6, 0, -4)), (.66, (-12, 0, -8)), (.98, (4, 0, -5)), (1.22, (8, 0, -3)), (1.60, (6, 0, -4))],
    'lance': [(0, (-.05, .18, .03)), (.40, (-.08, .16, .0)), (.62, (-.10, .42, .10)), (.76, (-.10, .44, .10)), (1.60, (-.05, .18, .03))], 'lanceR': [(0, (21, 0, -5)), (.40, (25, 0, -6)), (.64, (12, 4, -8)), (1.0, (22, 0, -6)), (1.60, (21, 0, -5))],
    'epaule_L': [(0, (0, 0, 0)), (.35, (6, -8, 0)), (.62, (3, 18, 0)), (.78, (2, 18, 0)), (1.60, (0, 0, 0))], 'epaule_R': [(0, (0, 0, 0)), (.62, (0, -10, 0)), (1.60, (0, 0, 0))], 'coude_R': [(0, (-.1, .2, .1)), (1.60, (-.1, .2, .1))]})
def coup_bouclier(t): return frappe(B_, t, .6 * lisse(t, .12, .30) * (1 - lisse(t, .46, .54)))

def battement(t, T): u = t % T / T; return 1 + .10 * math.exp(-((u - .12) / .07) ** 2) + .06 * math.exp(-((u - .34) / .07) ** 2)
def coeur_attaque(t): h = lisse(t, .05, .6) * (1 - lisse(t, 1.05, 1.7)); return 1 + .10 * h + (.06 + .10 * h) * S(tau * 5 * t) * lisse(t, 0, .15) * (1 - lisse(t, 2.0, 2.5))
def coeur_coup(t): h = lisse(t, .02, .35) * (1 - lisse(t, .65, 1.1)); return 1 + .08 * h + (.05 + .09 * h) * S(tau * 5 * t) * lisse(t, 0, .12) * (1 - lisse(t, 1.2, 1.6))
CLIPS = dict(Repos=(repos, REPOS, True, 0., lambda t: battement(t, 2.)), Marche=(marche, MARCHE, True, V_MARCHE, lambda t: battement(t, MARCHE)), Attaque=(attaque, ATTAQUE, False, 0., coeur_attaque), CoupBouclier=(coup_bouclier, COUP, False, 0., coeur_coup))
PLACE = dict(Repos=(2.6, -2.4, 26), Marche=(2.9, -5.2, 20), Attaque=(2.45, -2.2, 44), CoupBouclier=(2.2, -1.5, 50))      # in front of the orc, for commun/scene.py
def ecrire_clips(r, noms=None):
    poses = {}
    for n, (f, d, boucle, v, c, *_) in CLIPS.items():
        if noms and n not in noms and n != 'Repos': continue
        loin = {}; angle = {}
        def g(t):
            p = G.poser(f(t))
            for k, x in G.poser.reste.items():
                if x > .002: loin[k] = max(loin.get(k, (0, 0)), (round(x, 3), round(t, 2)))
            for k, x in (*(('poignet_' + c, x) for c, x in G.poser.poignet.items()), *(('coude_' + c, x) for c, x in G.poser.coude.items())): b = angle.setdefault(k, [x, x]); b[0] = min(b[0], x); b[1] = max(b[1], x)
            return p
        poses[n] = clip(r, G.OS, G.chaines(), n, g, d, boucle, v, lambda t: 0., c, amorce=max(3, round(4 / d)), repos=None if boucle else poses['Repos'][0], heurte=G.durs); print('  membre trop court (ecart, seconde) :', loin or 'jamais', '; angles', {k: (round(a), round(b)) for k, (a, b) in angle.items()})
    return poses
