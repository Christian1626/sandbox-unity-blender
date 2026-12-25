"""Les pieces : voir bois.py. Blender -b --python lieux.py -- texture | gorge lisiere semis [cuire] [fbx]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bois import *
from bois import _B

# ------------------------------------------------------------------ edge of the road: every piece can be seen from any side
def geant(nom, g, H, R, penche, nb=6, detail=1., brule=0., tete='casse', ouvre=None, vide=(), branches=5, mi=None, dent=.8, tors=None):
    """An old dead tree: roots like buttresses, a twisted trunk, few limbs, high up and broken."""
    S = Piece(nom, g=g, detail=detail); h = S.h; a = h.random()*6.3; k = 8; z = np.linspace(0, H, k); x = np.cumsum(h.normal(size=(k, 2))*.34, 0)*np.linspace(0, 1, k)[:, None]**.6+np.outer((z/H)**1.6, [np.cos(a), np.sin(a)])*penche; G = np.c_[x, z]; G[0] = [0, 0, 0]; r = R*np.interp(z/H, [0, .10, .35, .75, 1], [1.12, .95, .78, .58, .42])
    tors = tors if tors is not None else h.choice([-1, 1])*h.uniform(.13, .21)
    if mi is not None: brule = lambda p, n: lis((p[:, :2]@np.array([np.cos(mi), np.sin(mi)]))/R*.8+(n[:, :2]@np.array([np.cos(mi), np.sin(mi)]))*.55+fbm(p, .7, g)*1.1+np.clip(1.4-p[:, 2]*.22, -.9, .5), .05, .75)
    f = tronc(S, G, r, nb, tors, racines=R*3.4, tete=tete, brule=brule, ouvre=ouvre, vide=vide, noeuds=1.4, dent=dent, epingle=3)
    for i in range(branches):
        X, Q = f[h.integers(len(f))]; z0 = H*h.uniform(.48, .90); j = int(np.argmin(np.abs(X[:, 2]-z0)+(X[:, 2] < 3)*99)); d = nrm((X[j]-G[min(k-1, int(X[j][2]/H*(k-1)))])*[1, 1, 0]+h.normal(size=3)*.15); d = nrm(d+Z*h.uniform(.15, .75)); branche(S, X[j]-d*Q[j]*.3, d, R*h.uniform(.17, .30), h.uniform(2.2, 4.8)*(H/16), h, brule=brule, casse=.55, monte=.10, coude=.55)
    S.rayon = R*1.12; return S.fini()
def souche(nom, g, R, H, dent):
    S = Piece(nom, g=g); h = S.h; tronc(S, [(0, 0, 0), (.03, .02, H*.4), (h.normal()*.14, h.normal()*.14, H)], [R*1.1, R*.96, R*.86], 7, .14, racines=R*2.6, tete='casse', coeur=False, dent=dent, noeuds=.8)
    n = 14; w = np.linspace(0, 2*np.pi, n, endpoint=False); q = np.array([[np.cos(x)*R*.72, np.sin(x)*R*.72, H*.42] for x in w]+[[0, 0, H*.22]]); F = [[i, (i+1) % n, n] for i in range(n)]; S.brut(q, F, np.tile(Z, (n+1, 1)), np.tile([.3, 1, .5, 1], (n+1, 1)), q[:, :2]*.4, np.tile([0, 1], (n+1, 1)), 0)     # rotten heart
    for i in range(3): a = h.random()*6.3; S.roc((np.cos(a)*R*1.8, np.sin(a)*R*1.8, .06), np.array([.7, .55, .45])*h.uniform(.6, 1.2), finesse=2)
    S.rayon = R*1.25; return S.fini()
def couche(nom, g, L, R):
    """Fallen trunk along x, its root plate torn out of the ground at one end."""
    S = Piece(nom, g=g); h = S.h; k = 7; x = np.linspace(0, L, k)-L/2; G = np.c_[x, np.cumsum(h.normal(size=k)*.16), R*np.interp(x, [-L/2, L/2], [.80, .42])+h.normal(size=k)*.05]; r = R*np.interp(np.linspace(0, 1, k), [0, .12, .6, 1], [1.12, .95, .75, .52]); f = tronc(S, G, r, 6, .12, tete='casse', pied=False, dent=.86, noeuds=1.3)
    for i in range(11):                                                               # the plate: roots that stand up like fingers
        a = i/11*6.28+h.normal()*.2; d = np.array([-.25+h.normal()*.15, np.cos(a), np.sin(a)]); p = G[0]+np.array([.25, np.cos(a)*R*.62, np.sin(a)*R*.62]); l = h.uniform(1.5, 2.9)*R*(1.25 if d[2] > 0 else .7); q = h.uniform(.24, .42)*R; A, B = pousser(h, p-d*.2, d, q, l*1.3, .02, .5, 0, .2); A = [np.array([z[0], z[1], max(z[2], -.15)]) for z in A]; S.brin(A, B, bout='casse' if h.random() < .4 else 'pointe', haut=[1.2, 1]); 
        for _ in range(2): j = h.integers(1, len(A)); branche(S, A[j], nrm(d+h.normal(size=3)*.8), B[j]*.45, l*.5, h, 1, casse=.1)
    for i in range(5):
        X, Q = f[h.integers(len(f))]; j = h.integers(len(X)//3, len(X)-1); d = nrm([h.uniform(.2, .9), h.normal()*.7, h.uniform(.3, 1)]); branche(S, X[j], d, R*h.uniform(.16, .27), h.uniform(.8, 2.4), h, 1, casse=.7)
    S.butte((-L/2-.5, 0, 0), (-L/2+1.7, .1, 0), 2.6, lambda t: .75+0*t, (9, 9), g)
    for i in range(4): S.roc((-L/2-.4+h.random()*1.8, h.normal()*1.0, .12), np.array([.7, .6, .5])*h.uniform(.5, 1.1), finesse=2)
    S.rayon = R*1.1; return S.fini()
def arc(S, a, b, haut, r, h, ecart=.5, k=6, **o):
    """One root that leaves the ground at a and goes back into it at b."""
    a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, k+2); w = nrm(np.array([(b-a)[1], -(b-a)[0], 0])); P = a+np.outer(t, b-a)+np.outer(np.sin(t*np.pi)*h.normal()*ecart+np.sin(t*2*np.pi)*h.normal()*ecart*.6, w); P[:, 2] = haut*np.sin(np.pi*np.clip(t+h.normal()*.10*np.sin(np.pi*t), 0, 1))**o.pop('raide', .8)*(1+h.normal(size=k+2)*.09); P[0, 2] = P[-1, 2] = -r*1.5; q = r*np.interp(t, [0, .15, 1], [1.15, 1, h.uniform(.5, .8)])
    return S.brin(P, q, tors=h.normal()*.35, noeuds=o.pop('noeuds', int(h.random() < .5 and r > .12)), **o)
def couler(S, x, y, H, prof, r, h, borne=2.4, D=np.eye(3)):
    """A root laid bare by the rain: out of the top of the bank, down its front, then along the ground, never further than borne in front."""
    n = 6; u = np.linspace(0, 1, n); dx = h.normal()*1.5; w = h.random()*6; P = np.stack([x+dx*u+.22*np.sin(u*5+w)+h.normal(size=n)*.07, y+prof*(.35-.80*u**1.3)+h.normal(size=n)*.05, H*(1-u)**.85*(1+.10*np.sin(u*7+w))+r*.5], 1); P = np.r_[[[x-dx*.3, y+prof*1.75, -.3], [x-dx*.2, y+prof*1.35, H*.45], [x, y+prof*.72, H*.92]], P]; P[1:, 2] = np.maximum(P[1:, 2], S.sol(P[1:]@D)+r*.55)
    ev = lambda p, q: np.array([0, 1.8*lis(-p[1]+q, borne-1.2, borne), 0]); A, B = ramper(h, P[-1], nrm(P[-1]-P[-2]), r*.80, h.uniform(1.6, 4.2), ev); Q = np.r_[np.linspace(1.12, .82, len(P))*r, B[1:]]; P = np.r_[P, A[1:]]; S.brin(P@D, Q, tors=h.normal()*.4, noeuds=int(r > .13), haut=[1, 1, 1.15, 1])
    for _ in range(h.integers(1, 3)):                                                  # it forks on its way down
        k = h.integers(3, 6); d = nrm(P[k+1]-P[k]); A, B = ramper(h, P[k], d+np.array([h.choice([-1, 1])*h.uniform(.7, 1.2), 0, 0]), Q[k]*h.uniform(.45, .7), P[k][2]*1.3+h.uniform(.8, 2.4), ev); A = np.array(A); A[:, 2] = np.maximum(A[:, 2], S.sol(A@D)*(np.abs(A[:, 1]-y) < prof*1.3)+B[0]*.4); S.brin(A@D, B, tors=h.normal()*.4)
def enchevetrer(S, L, haut, prof, nb, h, gros=.36, y0=0.):
    """A wall of roots L long, along x, seen from -y: big ones pour over the bank, others leave the ground and climb across them, thin ones hang and rise."""
    for i in range(nb):
        f = i/nb; r = (gros*(1-f)**1.2+.05)*h.uniform(.8, 1.2)
        if i % 7 < 6: couler(S, L*((i*.381966+.2) % 1-.5)*.92, y0, haut*h.uniform(.72, 1.08), prof, r*.82, h)
        else: l = h.uniform(.4, .8)*L*(1-.35*f); c = h.uniform(-L/2+l*.35, L/2-l*.35); y = y0-prof*h.uniform(.1, .7); arc(S, (c-l/2, y+h.normal()*.4, 0), (c+l/2, y+h.normal()*.5, 0), haut*h.uniform(.45, .95), r*.8, h, .4*prof, k=8, raide=1.25)
    for i in range(nb//3):
        x = h.uniform(-L/2, L/2)*.9; p = np.array([x, y0+h.normal()*prof*.3, haut*h.uniform(.5, .9)]); branche(S, p, nrm([h.normal()*.6, .1+h.normal()*.25, h.uniform(.3, 1.)]), h.uniform(.04, .11), haut*h.uniform(.4, .8), h, 1, casse=.3, monte=.02, coude=.5)
def mur_racines(nom, g, haut):
    S = Piece(nom, g=g, detail=.78); h = S.h; S.butte((-3.5, .55, 0), (3.5, .55, 0), 3.0, lambda t: haut*.86*(.80+.22*np.sin(t*9+g)), (20, 12), g); enchevetrer(S, 6.2, haut, 1.7, 15, h, y0=.2)
    for k in range(5): S2 = h.uniform(-2.6, 2.6); A, B = ramper(h, (S2, .9, haut*h.uniform(.5, .8)), (h.normal()*.4, 1, -.2), h.uniform(.10, .22), h.uniform(2.5, 4)); S.brin(A, B)                    # a few on the other side: it can be seen from there too
    for i in range(8): S.roc((h.uniform(-3, 3), h.choice([-1, 1])*h.uniform(.7, 1.5)+.3, h.uniform(.05, .5)), np.array([.95, .75, .65])*h.uniform(.5, 1.25), finesse=2)
    S.rayon = 1.4; return S.fini()
def talus(nom, g, brins):
    S = Piece(nom, g=g, detail=.80); h = S.h; f = lambda t: 1.75*(.80+.25*np.sin(t*7+g)); S.butte((-4.2, 0, 0), (4.2, 0, 0), 4.0, f, (38, 19), g)
    for i in range(17): x = h.uniform(-3.7, 3.7); y = h.choice([-1, 1])*h.random()**.8*1.8; t = np.array([1.45, 1.0, .95])*h.uniform(.35, 1.2); S.roc((x, y, max(f((x+4.2)/8.4)*(1-(abs(y)/2.)**1.7)*lis(4.2-abs(x), 0, 1.5), 0)*.88-.02), t, finesse=3 if t[0] > 1.1 else 2)
    for i in range(brins):
        couler(S, 7*((i*.381966+.3) % 1-.5)+h.normal()*.2, 0, f(.5)*h.uniform(.75, .95), 1.7, h.uniform(.09, .21), h, 3.4, np.diag([-1., -1, 1]) if i % 2 else np.eye(3))     # half of them go down the other side
    S.rayon = 1.6; return S.fini()
def lisiere():
    return [geant('Geant_A', 1, 16.5, 1.35, 1.6), geant('Geant_B', 2, 14.2, 1.10, 2.6, nb=5, branches=6), geant('Geant_C', 3, 18, 1.55, .8, nb=7, detail=.84, branches=4, dent=.7),
        geant('Geant_Mi_A', 4, 16, 1.3, 1.4, mi=np.pi/2, branches=5), geant('Geant_Mi_B', 5, 14.8, 1.15, 2.2, nb=5, mi=np.pi/2, branches=5, dent=.7),
        geant('Geant_Noir_A', 6, 15.5, 1.3, 1.1, brule=1., vide=(1, 2), nb=7, branches=3, ouvre=[0, 0, .05, .35, .85], dent=.62, tors=.05), geant('Geant_Noir_B', 7, 14, 1.15, 2.0, brule=1., vide=(3,), nb=6, branches=3, ouvre=[0, 0, .1, .6, 1.3], dent=.55, tors=-.06),
        souche('Souche_A', 8, 1.15, 1.7, .45), souche('Souche_B', 9, .85, 1.15, .6), couche('Couche_A', 10, 11, .82), couche('Couche_B', 11, 8.2, .66), mur_racines('Mur_Racines_A', 12, 2.9), mur_racines('Mur_Racines_B', 13, 2.2), talus('Talus_A', 14, 6), talus('Talus_B', 15, 10)]

# ------------------------------------------------------------------ the gorge: x across, y along the path, towards the way out
LIBRE = 4.5                                                                        # half width of the path
CAP = np.radians(-12); tourne = lambda x, y, z: nrm([x*np.cos(CAP)-y*np.sin(CAP), x*np.sin(CAP)+y*np.cos(CAP), z]); APPOINT, LUNE = tourne(-.26, -.74, .62), tourne(-.337, .878, .339)      # fill and moon of the act, seen from the gorge, whose heading is -12 degrees
def hors(p, r):
    """Keeps a root off the path: it turns and goes along it."""
    k = 1.7*lis(LIBRE+.75+r-abs(p[0]), 0, 1.3); return np.array([np.sign(p[0]) if abs(p[0]) > .05 else 1., 0, 0])*k
def voute(s, y0, y1, clair, W, R, fin, h, bosse=.45):
    """Middle line of a root that leaves the ground at side s and goes over the path. clair: free height under it at its top. fin: share of the way over, 1 back into the ground."""
    m = max(5, int(round(4+7*fin))); a = np.linspace(.02, np.pi*fin*(.965 if fin > .95 else 1), m); H = clair+1.2*np.interp(.5, [0, 1], [R[0], R[-1]]); e = 2/2.7; x = s*W*np.sign(np.cos(a))*np.abs(np.cos(a))**e; z = H*np.abs(np.sin(a))**e; k = np.sin(np.pi*np.linspace(0, 1, m)); n = lambda q: np.convolve(h.normal(size=m+2), [.3, .4, .3], 'valid')*q*k
    P = np.stack([x+n(bosse*.7), y0+(y1-y0)*a/np.pi+n(bosse*1.3), z+np.abs(n(bosse))*1.1], 1); j = h.integers(m//2, m-1); P[j] += np.array([-np.sign(x[j]+.01)*.2, h.choice([-1, 1])*.8, .55])*bosse                                 # one elbow, high up: a vault is not a hoop
    P[0, 2] = 0; return P, np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(R)), R)
def pendre(S, f, nb, h, bas=6.7):
    """Thin roots that hang from the vault, longer away from the path."""
    for _ in range(nb):
        X, Q = f[h.integers(len(f))]; ok = np.where(X[:, 2] > 5.2)[0]
        if not len(ok): continue
        j = ok[h.integers(len(ok))]; fond = bas if abs(X[j][0]) < LIBRE+.8 else 2.2; L = min(h.uniform(.8, 4.2), X[j][2]-Q[j]-fond)
        if L < .35: continue
        p = X[j]-Z*Q[j]*.7; A, B = pousser(h, p, np.array([h.normal()*.45, h.normal()*.45, -1]), h.uniform(.030, .085)*(1+.25*L), L, -.02, .34, .9, .10); S.brin(A, B, tors=.5, bout='pointe'); A = np.array(A)
        if L > 1.2:
            for _ in range(h.integers(1, 3)): i = h.integers(1, len(A)-1); C, D = pousser(h, A[i], np.array([h.normal(), h.normal(), -.9]), B[i]*.6, L*h.uniform(.25, .5), -.02, .4, .8, .10); C = [c for c in C if c[2] > fond]; S.brin(C, D[:len(C)], bout='pointe') if len(C) > 2 else None
def couronne(S, f, nb, h, brule=0.):
    """Limbs on the back of the vault, against the sky."""
    for _ in range(nb):
        X, Q = f[h.integers(len(f))]; ok = np.where(X[:, 2] > 6.5)[0]
        if not len(ok): continue
        j = ok[h.integers(len(ok))]; d = nrm([h.normal()*.8, h.normal()*.7, h.uniform(.5, 1.1)]); branche(S, X[j]+d*Q[j]*.3, d, h.uniform(.11, .30), h.uniform(1.6, 4.4), h, 0 if h.random() < .5 else 1, casse=.45, monte=.05, coude=.6)
def pied(S, c, R, h, nb=5):
    """Torn earth and stones held at the foot of a trunk, on the side away from the path."""
    s = np.sign(c[0]); a = np.array([c[0]+s*R*.9, c[1]-R*1.9, 0]); b = np.array([c[0]+s*R*1.1, c[1]+R*1.9, 0]); q = h.random()*9; S.butte(a, b, R*3.2, lambda t: R*1.15*(.8+.25*np.sin(t*8+q)), (14, 11), h.integers(99))
    for _ in range(nb):
        w = h.uniform(-1.2, 1.2) if s > 0 else np.pi+h.uniform(-1.2, 1.2); p = np.array([c[0], c[1], 0])+np.array([np.cos(w), np.sin(w)*1.4, 0])*R*h.uniform(1.0, 2.0); S.roc(p+Z*h.uniform(.0, .75)*R*.6, np.array([1.25, .95, .8])*h.uniform(.4, 1.05)*R*.85, finesse=2)
# foot: y and side; where it lands on the other side; free height; half width; radius; share of the way over.
# The moon is seen, and lights the path, along x-.434 z, y+2.74 z. The first vault is whole: its shadow falls before the entrance. The next ones are broken along that line, up on the left; long limbs still cross over at the second one, and the last one stays open for the castle.
GRANDES = ((-14.6, 1, -11.2, 9.2, 7.8, 1.10, 1), (-8.6, 1, -5.6, 8.2, 7.5, 1.00, .47), (-2.4, 1, 1.0, 8.4, 7.7, 1.12, .50), (4.0, -1, 7.0, 8.4, 7.8, 1.10, .21), (9.6, 1, 12.6, 9.0, 7.7, 1.06, .47), (17.4, -1, 15.4, 8.6, 7.8, 1.04, .25))
AUTRES = ((-16.2, -1, -11.8, 9.8, 7.9, .74, .66), (-7.4, -1, -5.2, 7.9, 7.6, .88, .22), (-1.2, -1, .4, 7.8, 7.6, .90, .19), (4.8, 1, 7.4, 8.4, 7.6, .84, .39), (10.6, -1, 12.2, 8.6, 7.7, .92, .19), (16.2, 1, 19.0, 8.6, 7.6, .84, .40))
def fourche(S, G, Q, s, h, evite):
    """A second leg: from the ground, further along the path, up into the side of the trunk G."""
    j = h.integers(2, 4); d = h.choice([-1, 1])*h.uniform(2.3, 3.4); a = np.array([s*h.uniform(6.6, 7.6), G[0][1]+d, 0]); b = G[j]; c = G[j+1]; P = np.array([a, a+[s*.25, -d*.10, b[2]*.38], a*[.45, .45, 0]+b*[.55, .55, .80]+[s*.3, 0, 0], b*.8+c*.2, c]); q = Q[j]*h.uniform(.44, .60); return tronc(S, P, [q*1.25, q, q*.85, q*.75, q*.5], 3, h.choice([-1, 1])*h.uniform(.2, .34), racines=q*4.6, evite=evite, tete='fondu', noeuds=.8, epingle=2, coeur=False)
def jour(L):
    """Where the moon falls on the path, seen from above (exit at the top): O, or what stops it, 1 to 6 for the vaults, a to f for their second trunk, M the walls, s the ends. Then how much of the moon shows from the camera of the game while one walks."""
    from mathutils.bvhtree import BVHTree; V, F, n = [], [], 0; qui = []
    for S in L: qui += [(S.nom[6] if S.nom[-1] == 'A' else 'abcdef'[int(S.nom[6])-1]) if S.nom[0] == 'A' else S.nom[0] if S.nom[0] == 'M' else 's']*len(S.R[5]); V.append(S.R[0]); F.append(S.R[5]+n); n += len(S.R[0])
    jet = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist()).ray_cast; xs = np.arange(-4.4, 4.5, .55); tot = []
    for y in np.arange(20, -34.1, -1.5): l = ['O' if (c := jet((x, y, .15), LUNE.tolist(), 60)[2]) is None else qui[c] for x in xs]; tot.append((y, np.mean([v == 'O' for v in l]))); print(f'{y:6.1f} '+''.join(l))
    a = np.array(tot); u = nrm(np.cross(LUNE, Z)); w = np.cross(u, LUNE); D = [nrm(LUNE+.055*r*(np.cos(q)*u+np.sin(q)*w)).tolist() for r in (0, .55, .95) for q in np.linspace(0, 6.28, 7)[:-1]]; print('chemin eclaire', round(a[np.abs(a[:, 0]) <= 20, 1].mean(), 2), 'approche', round(a[a[:, 0] < -20, 1].mean(), 2)); print('lune vue', ' '.join(f'{y}:{np.mean([jet((0, y, 4.2), d, 60)[0] is None for d in D]):.1f}' for y in range(-34, 17, 3)))
def gorge():
    L = []; F = []; tors = lambda h: h.choice([-1, 1])*h.uniform(.17, .27); bout = lambda h, a, b: lambda p, d, r, k: pousser(h, p, d+h.normal(size=3)*.45, r, h.uniform(a, b), .02, .5, 0, .15)
    for i, (y, s, y1, clair, W, R, fin) in enumerate(GRANDES):
        S = Piece(f'Arche_{i+1}_A', (s*W, y, 0), g=100+i, detail=.66, haut=True); h = S.h; e = 1 if fin == 1 else 1.35; G, Q = voute(s, y, y1, clair, W, [R*1.2*e, R*.98*e, R*.80*e, R*.62*e, R*.50*e], fin, h, .75); f = tronc(S, G, Q, 5, tors(h), racines=R*3.9, evite=hors, tete='racines' if fin == 1 else bout(h, *((3.4, 6.0) if i == 1 else (.8, 2.9))), noeuds=1.6, epingle=3, ouvre=[0, .05, .5, h.uniform(.8, 1.1), .7, .1] if fin == 1 else [0, .05, .1, .3, 1.0], coeur=fin < 1)
        if i in (0, 1, 2, 4): fourche(S, G, Q, s, h, hors)
        pendre(S, f, 7, h); couronne(S, f, 6, h); pied(S, G[0], R*1.1, h); L.append(S); F.append(f)
    for i, (y, s, y1, clair, W, R, fin) in enumerate(AUTRES):
        k = i; S = Piece(f'Arche_{k+1}_B', (s*W, y, 0), g=140+i, detail=.66, haut=True); h = S.h; G, Q = voute(s, y, y1, clair, W, [R*1.25, R*1.05, R*.86, R*.66], fin, h, .65); f = tronc(S, G, Q, 4, tors(h)*1.2, racines=R*3.9, evite=hors, tete=bout(h, .7, 2.4), noeuds=1.3, epingle=4, ouvre=[0, .1, .2, .9], coeur=fin < .6); pendre(S, f, 4, h); couronne(S, f, 4, h); pied(S, G[0], R*1.1, h, 4)
        if k < 5:                                                                     # long roots that run from this vault to the next one, over the path: what is left of the roof
            for _ in range(2):
                X, r = F[k][h.integers(len(F[k]))]; Y, r2 = F[k+1][h.integers(len(F[k+1]))]; a = X[h.choice(np.where(X[:, 2] > 6.4)[0])]; b = Y[h.choice(np.where(Y[:, 2] > 6.4)[0])]; u = np.linspace(-.04, 1.04, 8); P = a+np.outer(u, b-a)+h.normal(size=(8, 3))*[.45, .1, .22]*np.sin(np.pi*np.clip(u, 0, 1))[:, None]; P[:, 2] = np.maximum(P[:, 2]+.35*np.sin(np.pi*np.clip(u, 0, 1)), 7.2*(np.abs(P[:, 0]) < LIBRE+.6)); S.brin(P, h.uniform(.12, .22)*np.linspace(1.1, .5, 8), tors=h.normal()*.5, noeuds=1)
        L.append(S)
    # walls between the vaults: earth and roots climbing over each other, dense enough to hide what is outside
    ys = [-14, -8, -2, 4, 10, 16]
    for k, (a, b) in enumerate(zip(ys, ys[1:])):
        for s in (-1, 1):
            S = Piece(f'Mur_{k+1}_{"G" if s < 0 else "D"}', (s*7.4, (a+b)/2, 0), g=200+2*k+(s > 0), detail=.60, haut=True); h = S.h; l = b-a+1.8; H = h.uniform(2.4, 3.7); w = h.random()*9; S.butte((-l/2-1.3, 1.8, 0), (l/2+1.3, 1.8, 0), 4.6, lambda t, H=H, w=w: H*1.05*(.82+.25*np.sin(t*7+w)), (18, 12), k*7+s); enchevetrer(S, l, H, 1.9, 14, h, gros=.50, y0=.4)
            for _ in range(6): S.roc((h.uniform(-l/2, l/2), h.uniform(-1.3, .6), h.uniform(0, .9)), np.array([1.2, .9, .75])*h.uniform(.4, 1.2), finesse=2)
            S.placer(-s*np.pi/2, (s*7.35, (a+b)/2, 0)); L.append(S)
    # both ends thin out: waist high, then knee high, then one root across the way
    for nom, y0, sens, g in (('Seuil_Entree', -15., -1, 300), ('Seuil_Sortie', 16.8, 1, 301)):
        S = Piece(nom, (0, y0+sens*6, 0), g=g, detail=.78); h = S.h
        for i in range(19):
            f = h.random()**1.1; s = 1 if i % 2 else -1; y = y0+sens*(.4+10.8*f); hh = np.interp(f, [0, .35, .75, 1], [1.55, 1.05, .55, .22])*h.uniform(.75, 1.2); l = hh*h.uniform(3.2, 4.8)+1.1; w = np.pi/2+h.normal()*.5; d = np.array([np.cos(w), np.sin(w), 0])*l/2; x = s*(LIBRE+1.05+h.random()**1.4*3.4+abs(d[0])); arc(S, np.array([x, y, 0])-d, np.array([x, y, 0])+d, hh, np.interp(f, [0, 1], [.25, .10])*h.uniform(.6, 1.3), h, .45, raide=1.5)
            if h.random() < .6: p = np.array([x, y, 0])+d*h.uniform(-.6, .6); A, B = ramper(h, p+Z*.05, nrm([h.normal(), h.normal(), 0]), h.uniform(.05, .11), h.uniform(1.2, 2.6), hors, boucle=.15); S.brin(A, B)
        for i in range(6): s = h.choice([-1, 1]); y = y0+sens*h.uniform(.5, 9); S.roc((s*(LIBRE+h.uniform(.8, 3)), y, .05), np.array([.9, .7, .55])*h.uniform(.4, 1.1), finesse=2)
        yy = y0+sens*11.2; A = [(x, yy+.8*np.sin(x*.6+g)+h.normal()*.2, .02+.05*np.sin(x*1.9)) for x in np.linspace(-6.8, 6.4, 13)]; A[0] = (*A[0][:2], -.4); A[-1] = (*A[-1][:2], -.3); S.brin(A, np.linspace(.21, .07, 13), noeuds=1)
        for j in (4, 8): B, C = ramper(h, A[j], [h.normal()*.5, h.choice([-1, 1]), 0], .09, h.uniform(1.4, 2.4)); S.brin(B, C)
        L.append(S)
    # what crosses the floor: low enough to walk on, wandering, never square to the path
    S = Piece('Sol_Racines', (0, 0, 0), g=310, detail=.62); h = S.h
    for y in (-17.5, -13, -9.5, -5.2, -1.4, 2.6, 7.2, 11.4, 16.2):
        s = h.choice([-1, 1]); A, B = ramper(h, (s*6.2, y, .02), (-s, h.normal()*1.1, 0), h.uniform(.10, .18), h.uniform(5, 9.5), droit=.75); A = np.array(A); A[:, 2] = np.minimum(A[:, 2], .05); S.brin(A, B, noeuds=1)
        for j in sorted(h.integers(3, max(4, len(A)-4), 2)): t = nrm(A[j+1]-A[j]); w = h.choice([-1, 1])*h.uniform(.6, 1.1); C, D = ramper(h, A[j], [t[0]*np.cos(w)-t[1]*np.sin(w), t[0]*np.sin(w)+t[1]*np.cos(w), 0], B[j]*.6, h.uniform(1.2, 3), droit=.7); C = np.array(C); C[:, 2] = np.minimum(C[:, 2], .04); S.brin(C, D)
    L.append(S); L = [S.fini() for S in L]; jour(L); bas = np.concatenate([S.R[0] for S in L]); bas = bas[(np.abs(bas[:, 0]) < LIBRE) & (bas[:, 2] > 2.2)]; j = bas[:, 2].argmin(); print('point le plus bas au dessus du passage', bas[j].round(2), 'part sous 6,5 m', round((bas[:, 2] < 6.5).mean(), 4)); return L
def obstacles(L):
    """Discs that stop the steps, out of the strands themselves: what stands between the ankle and the chest, near enough to the path to be met."""
    C = [(x[0], x[1], r*1.02) for S in L if S.nom != 'Sol_Racines' for X, R in S.B for x, r in zip(X, R) if x[2]-r < 1.7 and x[2]+r > .42 and r > .05 and abs(x[0])-r < LIBRE+1.6]; C.sort(key=lambda c: -c[2]); G = []
    for x, y, r in C:
        if not any(np.hypot(x-a, y-b)+r < q+.22 for a, b, q in G): G.append((x, y, r))
    return G
# ------------------------------------------------------------------ sown before and after the gorge
def serpent(S, a, b, haut, r, h, queue=1.6, fourche=1):
    """A root that crawls, rises in a loop from a to b, then crawls away thinner, forking: no end is ever seen cut."""
    a, b = np.array(a, float), np.array(b, float); d = nrm(b-a); u = np.linspace(0, 1, 7); w = np.array([d[1], -d[0], 0]); M = a+np.outer(u, b-a)+np.outer(np.sin(u*np.pi)*h.normal()*.3+np.sin(u*2*np.pi)*h.normal()*.2, w); M[:, 2] = r*.25+haut*np.sin(np.pi*u**h.uniform(.75, 1.3))**1.5*(1+h.normal(size=7)*.07)
    X, q = ramper(h, M[0], -d+w*h.normal()*.5, r*1.05, queue*.7); Y, z = ramper(h, M[-1], d+w*h.normal()*.5, r*.72, queue*1.3); P = np.r_[np.array(X)[:0:-1], M, np.array(Y)[1:]]; R = np.r_[np.array(q)[:0:-1], np.linspace(1.05, .72, 7)*r, np.array(z)[1:]]; S.brin(P, R, debut='pointe', tors=h.normal()*.35, noeuds=int(r > .1))
    for _ in range(fourche): k = h.integers(len(X)+1, len(P)-2); A, B = ramper(h, P[k], nrm(P[k+1]-P[k])+w*h.choice([-1, 1])*h.uniform(.7, 1.2), R[k]*.6, queue*h.uniform(.7, 1.2)); S.brin(A, B)
def semis():
    L = []; P = lambda nom, g: (lambda S: (S, S.h))(Piece(nom, g=g, detail=1.15))
    S, h = P('Boucle_A', 401); serpent(S, (-.9, 0, 0), (.8, .25, 0), .55, .17, h); serpent(S, (-.5, -.6, 0), (.3, .5, 0), .20, .07, h, 1.); S.rayon = .55; L.append(S)
    S, h = P('Boucle_B', 402); serpent(S, (-1.3, 0, 0), (1.1, .4, 0), 1.10, .22, h, 2.2); serpent(S, (-.2, .6, 0), (1.3, -.6, 0), .55, .11, h, 1.4); S.roc((.2, .25, .05), (.7, .5, .45), finesse=2); S.rayon = .95; L.append(S)
    S, h = P('Racine_A', 403); A = [(x, .5*np.sin(x*1.1)+h.normal()*.08, .03+.10*np.sin(x*1.8+1)) for x in np.linspace(-2.3, 2.4, 11)]; A[0] = (*A[0][:2], -.3); A[-1] = (*A[-1][:2], -.15); S.brin(A, np.linspace(.20, .05, 11), noeuds=1); S.brin([A[4], (A[4][0]+.6, A[4][1]-.6, .03), (A[4][0]+1.1, A[4][1]-1.3, .02), (A[4][0]+1.5, A[4][1]-1.9, -.12)], [.10, .08, .06, .02]); L.append(S)
    S, h = P('Noeud_A', 404); S.roc((.05, .1, .10), (1.0, .8, .75), finesse=2)                       # a knot closed on a stone: roots go over it, all in about the same direction
    for i in range(4): a = .5+h.normal()*.45; d = np.array([np.cos(a), np.sin(a), 0]); o = np.array([-d[1], d[0], 0])*(i-1.5)*.24; serpent(S, o-d*h.uniform(.5, .8), o+d*h.uniform(.5, .9), h.uniform(.38, .62), h.uniform(.08, .16), h, 1.1, i % 2)
    S.rayon = .65; L.append(S)
    S, h = P('Bout_A', 405); S.brin([(-.05, 0, -.4), (0, 0, .15), (.18, .05, .7), (.42, .02, 1.25)], [.40, .31, .25, .22], bout='casse', noeuds=1)
    for a in (2.8, -1.1, .9): d = np.array([np.cos(a), np.sin(a), 0]); A, B = ramper(h, d*.12+Z*.30, d-Z*.5, .15, h.uniform(1.2, 2.2), evase=True); S.brin(A, B)
    S.rayon = .42; L.append(S)
    S, h = P('Bout_B', 406); S.brin([(-1.1, .1, .10), (-.4, 0, .16), (.4, .05, .15), (1.2, -.1, .11)], [.21, .20, .17, .14], debut='casse', bout='casse', noeuds=1); branche(S, (.2, 0, .2), (.3, .8, .5), .07, .8, h, 1, casse=.5); L.append(S)
    S, h = P('Touffe_A', 407); S.roc((0, .1, .05), (.55, .45, .38), finesse=2)
    for i in range(5): a = h.random()*6.3; d = np.array([np.cos(a), np.sin(a), 0]); o = h.normal(size=3)*[.25, .25, 0]; serpent(S, o-d*.3, o+d*.3, h.uniform(.05, .22), h.uniform(.03, .055), h, .8, 0)
    L.append(S); return [S.fini() for S in L]

# ------------------------------------------------------------------ light, Blender, file for the game
def cuire(L, ensemble):
    """Sky seen (G). In the gorge, whose heading is known, also the share of the fill light (A) and of the moon (UV2 y)."""
    from mathutils.bvhtree import BVHTree; h = np.random.default_rng(1)
    for lot in ([L] if ensemble else [[S] for S in L]):
        V, F, n = [np.array([[-90, -90, -.02], [90, -90, -.02], [90, 90, -.02], [-90, 90, -.02]])], [np.array([[0, 1, 2], [0, 2, 3]])], 4
        for S in lot: V.append(S.R[0]); F.append(S.R[5]+n); n += len(S.R[0])
        jet = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist()).ray_cast
        for S in lot:
            P, N, C, U, W = S.R[:5]; k = len(P); R = nrm(nrm(h.normal(size=(k, 16, 3)))+N[:, None]*1.05); o = (P+N*.03).tolist(); C[:, 1] *= np.array([.16+.84*sum(jet(o[i], d, 3.)[0] is None for d in R[i].tolist())/16 for i in range(k)])
            if ensemble:
                for axe, por, bruit_, ou in ((APPOINT, 3.5, .16, 'a'), (LUNE, 40, .035, 'l')):
                    D = nrm(axe+h.normal(size=(k, 6, 3))*bruit_); x = np.array([sum(jet(o[i], d, por)[0] is None for d in D[i].tolist())/6 if N[i]@axe > -.15 else 0 for i in range(k)])
                    if ou == 'a': C[:, 3] = x
                    else: W[:, 1] = x
            else: C[:, 3] = np.clip(C[:, 1]*1.1, 0, 1)
            print('cuit', S.nom, C.mean(0).round(2), W.mean(0).round(2), flush=True)
MATS = ('Ecorce', 'Pierre')
def objet(S, ou=(0, 0, 0)):
    P, N, C, U, W, F, M = S.R; o = np.argsort(M, kind='stable'); F, M = F[o], M[o]; a = P[F];                      # bark first: Unity numbers the materials in the order it meets them
    vol = np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])).sum()/6; fa = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); env = ((fa*N[F].mean(1)).sum(1) < 0).mean(); me = bpy.data.meshes.new(S.nom); me.from_pydata((P-S.o).tolist(), [], F.tolist()); mm = sorted(set(M.tolist())); me.polygons.foreach_set('material_index', np.array([mm.index(x) for x in M])); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); c = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); c.data.foreach_set('color_srgb', np.clip(C, 0, 1).ravel()); me.update()
    li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); me.uv_layers.new(name='UV').data.foreach_set('uv', U[li].ravel()); me.uv_layers.new(name='UV2').data.foreach_set('uv', W[li].ravel()); me.normals_split_custom_set_from_vertices(N.tolist())
    for m in mm: me.materials.append(bpy.data.materials.get(MATS[m]) or bpy.data.materials.new(MATS[m]))
    ob = bpy.data.objects.new(S.nom, me); ob.location = S.o+np.array(ou); ob['rayon'] = S.rayon; ob['origine'] = S.o.tolist(); ob['haut'] = getattr(S, 'haut', False); bpy.context.collection.objects.link(ob); print(f'{S.nom:16s} {len(F):7d} triangles, {np.round(P.min(0), 1)} a {np.round(P.max(0), 1)}, volume {vol:.1f}, a l envers {env*100:.1f} %', flush=True); assert env < .03, S.nom; return len(F)
LOTS = {}
def faire(lot, cuit):
    import time; t = time.time(); bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(); [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes)]; L = LOTS[lot]()
    if len(sys.argv) > 1 and any(a.startswith('seul=') for a in sys.argv): q = next(a for a in sys.argv if a.startswith('seul='))[5:].split(','); L = [S for S in L if any(S.nom.startswith(x) for x in q)]
    print('pousse en', round(time.time()-t, 1), 's', flush=True)
    if cuit: cuire(L, lot == 'gorge')
    x = 0; tot = 0
    for S in L:
        if lot != 'gorge': l = max(np.abs(S.R[0][:, 0]).max(), 1.5); x += l+.8
        tot += objet(S, (0, 0, 0) if lot == 'gorge' else (x, 0, 0))
        if lot != 'gorge': x += l+.8
    if lot == 'gorge':
        G = obstacles(L); w = np.array([0, 2.0944, 4.18879]); V = [(x+r*np.cos(a), y+r*np.sin(a), 0) for x, y, r in G for a in w]; me = bpy.data.meshes.new('Obstacles'); me.from_pydata(V, [], [(3*i, 3*i+1, 3*i+2) for i in range(len(G))]); o = bpy.data.objects.new('Obstacles', me); o['rayon'] = 0; o['origine'] = [0, 0, 0]; o.hide_render = True; bpy.context.collection.objects.link(o); print('obstacles', len(G), 'dans le passage', [tuple(np.round(c, 2)) for c in G if abs(c[0])-c[2] < LIBRE-.15])
    os.makedirs(TR, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=f'{TR}/{lot}.blend'); print(lot, tot, 'triangles', round(time.time()-t, 1), 's')
def fbx(lot):
    """One file for the game. Blender writes the folder of the source in it: wiped, the repository is public."""
    nom = {'gorge': 'Gorge', 'lisiere': 'Lisiere', 'semis': 'Semis_Gorge'}[lot]; f = f'{DEPOT}/Assets/Orc/Modele/Acte1_{nom}.fbx'; src = f'{TR}/{lot}.blend'; bpy.ops.wm.open_mainfile(filepath=src)
    for o in bpy.data.objects: o.location = o['origine'] if lot == 'gorge' else (0, 0, 0)
    for o in bpy.data.objects: o.data.name = o.name = o.name+('#h' if o.get('haut') else '')+('' if lot == 'gorge' else '#%.2f' % o['rayon'])+('#p' if [m.name for m in o.data.materials] == ['Pierre'] else '')
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='Z', axis_up='Y', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, colors_type='SRGB', prioritize_active_color=True, add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
    b = open(f, 'rb').read()
    for x in {os.path.abspath(src).encode(), src.encode(), os.path.expanduser('~').encode()}: b = b.replace(x, b'/'+b'_'*(len(x)-1))
    open(f, 'wb').write(b); assert os.path.expanduser('~').encode() not in b; print('FBX', nom, len(b)//1024, 'Ko')
def texture():
    """Grain of the bark out of the scan (Poly Haven, bark_willow_02, CC0): slope (RG), how light (B), roughness (A). Same packing as T_Colosse_Grain."""
    def lire(n): i = bpy.data.images.load(f'{ICI}/../ref/bark_willow_02/bark_willow_02_{n}.jpg'); i.colorspace_settings.name = 'Non-Color'; w, h_ = i.size; a = np.empty(w*h_*4, np.float32); i.pixels.foreach_get(a); return a.reshape(h_, w, 4)[..., :3]
    c = lire('diff').mean(2); n = lire('nor_gl'); d = lire('disp').mean(2); r = lire('rough').mean(2); y, x = np.fft.fftfreq(c.shape[0])[:, None]*c.shape[0], np.fft.rfftfreq(c.shape[1])[None]*c.shape[1]; haut = lambda q, f: np.fft.irfft2(np.fft.rfft2(q)*(1-np.exp(-(x*x+y*y)/(2*f**2))), q.shape)
    c, d = haut(c, 4.), haut(d, 3.); b = np.clip(.5+c/c.std()*.10+d/d.std()*.12, 0, 1); o = np.stack([n[..., 0], n[..., 1], b, np.clip(.5+haut(r, 4.)/r.std()*.15, 0, 1)], 2).astype(np.float32)
    i = bpy.data.images.new('T', c.shape[1], c.shape[0], alpha=True, is_data=True); i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(o.ravel()); i.filepath_raw = DEPOT+'/Assets/Orc/Textures/T_Acte1_Ecorce_Grain.png'; i.file_format = 'PNG'; i.save(); print('texture', o.mean((0, 1)), o.std((0, 1)))
LOTS.update(lisiere=lisiere, gorge=gorge, semis=semis)
if __name__ == '__main__':
    quoi = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['lisiere']
    if 'texture' in quoi: texture()
    for lot in ('gorge', 'lisiere', 'semis'):
        if lot in quoi: faire(lot, 'cuire' in quoi)
        if lot in quoi and 'fbx' in quoi: fbx(lot)
