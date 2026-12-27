"""The four clips of the Rodeur, 60 images per second. Gaits read on Muybridge's plates: 729 (tigress, low walk), 720 (cat, gallop) and 710 (dog, gallop), see ref/SOURCES.md."""
import rig as G; from squelette import *
S = math.sin; tau = math.tau
MARCHE, V_MARCHE = 66 / 60, .85; COURSE, V_COURSE = 26 / 60, 6.5; REPOS, ATTAQUE = 4., 2.
BOND, ENVOL, IMPACT, MORSURE = 1.9, .80, 1.05, 1.15                             # how far the leap carries it, seconds of take-off, of the claws and of the bite
GARDE = dict(bassin=(0, .02, -.060), bassinR=(2, 0, 0), dosR=(4, 0, 0), couR=(12, 0, 0), teteR=(0, 0, 0), gueule=-1., av_L=(.02, -.10, 0), avR_L=(6, 0, 4), av_R=(-.02, .05, 0), avR_R=(-4, 0, 4), ar_L=(.02, .10, 0), arR_L=(9, 0, 4), ar_R=(-.02, -.09, 0), arR_R=(-5, 0, 4), epaule_L=-4., epaule_R=-4., ouvre_L=2., ouvre_R=2.)
def plus(P, **k):
    o = dict(P)
    for n, v in k.items(): a = o.get(n, G.NEUTRE[n]); o[n] = tuple(x + y for x, y in zip(a, v)) if isinstance(v, tuple) else a + v
    return o
def regard(P, vise=33., tourne=0.):
    """Keeps the skull at the same angle whatever the back does: a predator does not take its eyes off you."""
    P['teteR'] = (vise - 33 - P['bassinR'][0] - P['dosR'][0] - P['couR'][0] + P['teteR'][0], -(P['bassinR'][1] + P['dosR'][1]) * .8 + P['teteR'][1], tourne - (P['bassinR'][2] + P['dosR'][2] + P['couR'][2]) * .9); return P

def repos(t):
    """Lying in wait: low, breathing, the weight slides from one side to the other, the head searches."""
    a = tau * t / REPOS; r = S(2 * a); x = S(a); k = S(a + .9)
    P = plus(GARDE, bassin=(.016 * x, .006 * S(a + 2), .006 * r), bassinR=(.5 * r, 1.5 * x, 1.6 * k), dosR=(-2.4 * r, -.8 * x, -2.2 * k), couR=(2.2 * S(2 * a - .8) + 1.5 * S(a + 1), 0, 4.5 * S(a + .4)), teteR=(1.5 * S(2 * a - 1.4), 2.5 * S(a - .6), 0), gueule=2.2 * S(2 * a - .5) + 1.2 * S(3 * a), epaule_L=2.4 * r + 1.5 * x, epaule_R=2.4 * r - 1.5 * x, ouvre_L=1.4 * S(a + 1), ouvre_R=1.4 * S(a + 2.5)); return regard(P, 30 + 2 * S(2 * a - 1.2), 7 * S(a - .3) + 2.5 * S(2 * a))
def queue_repos(t): a = tau * t / REPOS; return {'queue1': [(4 + 2 * S(2 * a - i * .5) + (1.2 * i if i > 4 else 0), 5.5 * S(a - i * .55) * (.5 + i * .16) + 2.2 * S(3 * a - i * .8) * (i / 7)) for i in range(8)]}

def pas(P, c, p, d, quoi, x, lacet, *k):
    y, z, pi, dg = foulee(p, d, *k); s = 1 if c == 'L' else -1; P[f'{quoi}_{c}'] = (x * s, y, z); P[f'{quoi}R_{c}'] = (pi, dg, lacet)
def marche(t):
    """Stalking walk: hind left, fore left, hind right, fore right. Low head, the shoulder blades rise one after the other, three feet on the ground most of the time."""
    p = t / MARCHE; a = tau * p; d = .66; l = V_MARCHE * MARCHE * d; P = dict(G.NEUTRE)
    P.update(bassin=(.020 * S(a + .5), 0, -.040 + .009 * S(2 * a + .6)), bassinR=(2 + 1.2 * S(2 * a), 3.0 * S(a - .4), 5.0 * S(a + 2.2)), dosR=(3 - 1.5 * S(2 * a + .8), -4.5 * S(a - .9), -9 * S(a + 2.2)), couR=(9 + 2.0 * S(2 * a - .6), 0, 3 * S(a + 2.2)), teteR=(1.5 * S(2 * a - 1.4), 2 * S(a), 0), gueule=-2 + 1.5 * S(2 * a), epaule_L=5 * S(a - tau * .25 + 1.2), epaule_R=5 * S(a - tau * .75 + 1.2))
    for c, q, dep in (('L', 'ar', 0.), ('L', 'av', .25), ('R', 'ar', .5), ('R', 'av', .75)): pas(P, c, p - dep, d, q, -.035 if q == 'av' else -.025, 3, *((-l * .52, l * .48, .055, 24, 62, 48) if q == 'av' else (-l * .50, l * .50, .050, 26, 40, 40)))
    return regard(P, 31 + 1.5 * S(2 * a - 1))
def queue_marche(t): a = tau * t / MARCHE; return {'queue1': [(3 + 1.5 * S(2 * a - i * .6), 5 * S(a + 1.2 - i * .55) * (.6 + i * .10)) for i in range(8)]}

DOS = Pistes(dict(bassin=[(0, (0, .010, .008)), (.20, (0, .010, .050)), (.46, (0, -.030, .020)), (.68, (0, -.020, -.055)), (.86, (0, .015, -.025))], pi=[(0, -2), (.20, 9), (.46, -6), (.66, -15), (.86, -8)], dos=[(0, -15), (.18, 2), (.42, 34), (.54, 41), (.74, 10), (.90, -14)], cou=[(0, 4), (.22, 14), (.5, 2), (.75, 10)]), 1.)
APPUIS = dict(av_L=(.06, .25), av_R=(.19, .25), ar_R=(.52, .27), ar_L=(.62, .27))  # touches the ground, stays on it, in shares of the stride: a rotary gallop, stretched flight around 0, gathered flight around .48
def course(t):
    p = t / COURSE; a = tau * p; k = DOS(p); P = dict(G.NEUTRE); P.update(bassin=(k['bassin'][0] + .008 * S(a), k['bassin'][1], k['bassin'][2] - .02), bassinR=(k['pi'], 2.5 * S(a + 1), 3 * S(a + .5)), dosR=(k['dos'], -3 * S(a + .6), -5 * S(a + .5)), couR=(k['cou'], 0, 0), gueule=2 + 5 * S(a - 1.2), ouvre_L=3., ouvre_R=3., genou=.28 - .30 * S(a - 1.0 + tau / 4))
    for n, (dep, d) in APPUIS.items(): q, c = n.split('_'); l = V_COURSE * COURSE * d; pas(P, c, p - dep, d, q, -.055 if q == 'av' else .065, 0 if q == 'av' else 4, *((-l * .40, l * .60, .17, 38, 105, 62) if q == 'av' else (-l * .40, l * .60, .12, 86, 90, 60)))
    return regard(P, 24 + 3 * S(a + .5))
def queue_course(t): a = tau * t / COURSE; return {'queue1': [((10 if i < 3 else 5) + 7 * S(a - .9 - i * .5), 3 * S(a - i * .4)) for i in range(8)]}

def avance(t): u = min(max((t - .72) / (1.13 - .72), 0), 1); return BOND * u * u * (3 - 2 * u)      # same curve as Mathf.SmoothStep in Monstre.cs
K = Pistes({                                                                    # body
    'bassin': [(0, (0, .02, -.060)), (.30, (0, .09, -.150)), (.60, (0, .13, -.200)), (.70, (0, .12, -.190)), (.80, (0, .00, -.020)), (.94, (0, -.02, .160)), (1.06, (0, .02, .060)), (1.17, (0, .05, -.075)), (1.32, (0, .05, -.090)), (1.60, (0, .03, -.065)), (2., (0, .02, -.060))],
    'pi': [(0, 2), (.30, 7), (.62, 5), (.72, -2), (.82, -24), (.94, -14), (1.06, 5), (1.20, 6), (1.45, 3), (2., 2)], 'dos': [(0, 4), (.34, 12), (.62, 13), (.76, 2), (.86, -14), (.96, 4), (1.07, 14), (1.22, 9), (1.5, 5), (2., 4)],
    'cou': [(0, 12), (.35, 4), (.64, 0), (.78, -4), (.92, -12), (1.03, -14), (1.14, 15), (1.25, 8), (1.42, 6), (1.7, 11), (2., 12)], 'vise': [(0, 30), (.4, 22), (.68, 20), (.85, 14), (1.0, 6), (1.14, 36), (1.25, 27), (1.45, 27), (2., 30)], 'tourne': [(0, 0), (.9, 0), (1.10, -10), (1.20, 13), (1.32, -8), (1.46, 4), (1.65, 0)],
    'gueule': [(0, -1), (.40, -8), (.66, 0), (.84, 20), (1.05, 32), (1.15, -14), (1.24, -12), (1.42, 6), (1.7, 1), (2., -1)], 'epaule': [(0, -4), (.5, -13), (.7, -12), (.9, 8), (1.1, -4), (1.3, -10), (2., -4)], 'ouvre': [(0, 2), (.6, 4), (.85, 9), (1.05, 11), (1.3, 5), (2., 2)]})
def saut(cles, t): return pchip([k[0] for k in cles], [k[1] for k in cles], t)
# feet: (seconds, y in the world, height, tilt, fingers), the leap is taken away afterwards
PIEDS = Pistes({n: v for n, v in dict(
    av_L=[(0, (-.10, 0, 6, 0)), (.70, (-.10, 0, 6, 0)), (.80, (-.34, .24, 40, 34)), (.92, (-1.22, .74, -12, -20)), (.99, (-1.98, .62, -30, -34)), (1.038, (-2.20, .050, -12, -8)), (1.06, (-2.205, 0, -6, 0)), (1.38, (-2.205, 0, 4, 0)), (1.43, (-2.195, .040, 18, 4)), (1.53, (-2.12, .095, 30, 22)), (1.63, (-2.005, .035, 8, 2)), (1.67, (-2.0, 0, 6, 0)), (2., (-2.0, 0, 6, 0))],
    av_R=[(0, (.05, 0, -4, 0)), (.67, (.05, 0, 4, 0)), (.78, (-.28, .28, 46, 40)), (.90, (-1.10, .84, -6, -16)), (1.00, (-2.02, .70, -34, -36)), (1.066, (-2.175, .055, -12, -8)), (1.09, (-2.18, 0, -6, 0)), (1.56, (-2.18, 0, 4, 0)), (1.61, (-2.17, .040, 18, 4)), (1.71, (-1.99, .095, 30, 22)), (1.81, (-1.855, .035, 0, 2)), (1.85, (-1.85, 0, -4, 0)), (2., (-1.85, 0, -4, 0))],
    ar_L=[(0, (.10, 0, 9, 0)), (.70, (.10, 0, 6, 0)), (.835, (.10, 0, 80, 0)), (.93, (-.42, .20, 92, 66)), (1.06, (-1.55, .16, 10, 10)), (1.13, (-1.955, .045, 0, 2)), (1.155, (-1.96, 0, -6, 0)), (1.68, (-1.96, 0, 0, 0)), (1.72, (-1.955, .035, 14, 3)), (1.81, (-1.88, .080, 24, 15)), (1.89, (-1.805, .030, 10, 2)), (1.93, (-1.80, 0, 9, 0)), (2., (-1.80, 0, 9, 0))],
    ar_R=[(0, (-.09, 0, -5, 0)), (.70, (-.09, 0, -8, 0)), (.815, (-.09, 0, 74, 0)), (.91, (-.62, .22, 88, 64)), (1.04, (-1.75, .15, 8, 8)), (1.105, (-2.155, .045, 0, 2)), (1.13, (-2.16, 0, -6, 0)), (1.43, (-2.16, 0, 0, 0)), (1.47, (-2.155, .035, 12, 3)), (1.56, (-2.08, .080, 22, 15)), (1.64, (-1.995, .030, -2, 2)), (1.68, (-1.99, 0, -5, 0)), (2., (-1.99, 0, -5, 0))]).items()})
def attaque(t):
    k = K(t); f = PIEDS(t); A = avance(t); g = lisse(t, .22, .34) * (1 - lisse(t, .60, .70)); P = dict(G.NEUTRE); P.update(bassin=(.026 * S(tau * 4.6 * t) * g, k['bassin'][1], k['bassin'][2]), bassinR=(k['pi'], 2.5 * S(tau * 4.6 * t + .6) * g, 5 * S(tau * 4.6 * t) * g), dosR=(k['dos'], 0, -5 * S(tau * 4.6 * t) * g), couR=(k['cou'], 0, k['tourne'] * .4), gueule=k['gueule'])
    for n, (y, z, pi, dg) in f.items():
        q, c = n.split('_'); s = 1 if c == 'L' else -1; ecart = .02 + .10 * lisse(t, .78, .92) * (1 - lisse(t, .96, 1.06)) if q == 'av' else .02; P[n] = (ecart * s, y + A, z + .19 * S(math.radians(max(dg, 0))) * (z > .05)); P[f'{q}R_{c}'] = (pi, dg, 4)
        if q == 'av': P['epaule_' + c] = k['epaule']; P['ouvre_' + c] = k['ouvre']
    return regard(P, k['vise'], k['tourne'])
def queue_attaque(t): h = lisse(t, .1, .6) * (1 - lisse(t, .72, .95)); f = lisse(t, .8, .95) * (1 - lisse(t, 1.15, 1.8)); a = tau * t / REPOS; return {'queue1': [(4 + (1.2 * i if i > 4 else 0) + h * (9 if i < 4 else -4) + 5 * f, h * 9 * S(tau * 1.9 * t - i * .6) * (.3 + i * .12) + (1 - h) * 5.5 * S(a - i * .55) * (.5 + i * .16) * (1 - lisse(t, 0, .2) * (1 - lisse(t, 1.6, 2)))) for i in range(8)]}

def battement(t, T): u = t % T / T; return 1 + .10 * math.exp(-((u - .12) / .07) ** 2) + .06 * math.exp(-((u - .34) / .07) ** 2)
def coeur_attaque(t): h = lisse(t, .05, .6) * (1 - lisse(t, 1.0, 1.5)); return 1 + .10 * h + (.06 + .10 * h) * S(tau * 5 * t) * lisse(t, 0, .15) * (1 - lisse(t, 1.7, 2.))
CLIPS = dict(Repos=(repos, REPOS, True, 0., lambda t: battement(t, 1.), queue_repos), Marche=(marche, MARCHE, True, V_MARCHE, lambda t: battement(t, MARCHE / 2), queue_marche), Course=(course, COURSE, True, V_COURSE, lambda t: battement(t, COURSE), queue_course), Attaque=(attaque, ATTAQUE, False, 0., coeur_attaque, queue_attaque))
PLACE = dict(Repos=(1.9, -1.6, 40), Marche=(3.2, -2.2, 92), Course=(5.2, -3.0, 86), Attaque=(2.5, -3.4, 22))          # in front of the orc, for commun/scene.py
def ecrire_clips(r, noms=None):
    poses = {}
    for n, (f, d, boucle, v, c, q) in CLIPS.items():
        if noms and n not in noms: continue
        loin = {}
        def g(t):
            p = G.poser(f(t))
            for k, x in G.poser.reste.items():
                if x > .002: loin[k] = max(loin.get(k, 0), round(x, 3))
            return p
        poses[n] = clip(r, G.OS, G.chaines(), n, g, d, boucle, v, avance if n == 'Attaque' else lambda t: 0., c, q, amorce=max(3, round(2 / d)), repos=None if boucle else poses['Repos'][0]); print('  patte trop courte :', loin or 'jamais')
    return poses
