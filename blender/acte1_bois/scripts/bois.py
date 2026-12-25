"""Bois de l'acte 1 : la gorge de racines, le kit de lisiere et les pieces semees autour de la gorge. Blender 5.2, sans fenetre :
  Blender -b --python lieux.py -- texture | gorge lisiere semis [cuire] [fbx]      (ORC_DEPOT : dossier du jeu si ce fichier n'est pas dans son blender/)
Ici : comment pousse le bois. Les lieux et les pieces sont dans lieux.py.
Tout est fait par le calcul. Metres ; x a droite, y vers la sortie du lieu, z haut. L'orc mesure 2,18 m.
Un tronc est un faisceau de brins qui s'enroulent, comme un figuier etrangleur : ils se separent en bas pour devenir les racines, en haut pour devenir les branches. Un brin est un tube dont les aretes suivent la torsion.
Couleur de sommet : R usure (.5 neutre, plus : crete, moins : creux), G ciel vu, B numero du brin, A part de la lumiere d'appoint. UV : ecorce, le long du brin en y. UV2 : x brule (bois) ou terre (pierre), y part de la lune."""
import bpy, os, sys, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); TR = ICI+'/../travail'; DEPOT = os.path.abspath(os.environ.get('ORC_DEPOT', ICI+'/../../..')); sys.path.insert(0, ICI+'/../../porte_ramures/scripts')
from porte import bruit, fbm, rot
ORC = 2.18; TUILE = 1.9; Z = np.array([0, 0, 1.])                                 # metres of bark in one tile of the scan (2.15 in life)
def nrm(v): v = np.asarray(v, float); return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def lis(x, a, b): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def courbe(P, r, pas):
    """Smooth curve through the points, cut in steps of pas(radius)."""
    P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), len(P)); k = len(P); s = np.linspace(0, k-1, (k-1)*12+1); i = np.clip(s.astype(int), 0, k-2); f = (s-i)[:, None]; Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); a, b, c, d = (Q[i+j] for j in range(4))
    X = .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3); R = np.interp(s, np.arange(k), r); l = np.linalg.norm(np.diff(X, axis=0), axis=1); q = np.r_[0, np.cumsum(l/pas((R[1:]+R[:-1])/2))]; n = max(2, int(round(q[-1]))); t = np.linspace(0, q[-1], n+1); return np.stack([np.interp(t, q, X[:, j]) for j in range(3)], 1), np.interp(t, q, R)
def repere(X, u0=None):
    t = nrm(np.gradient(X, axis=0)); u = np.cross(t[0], u0 if u0 is not None else [.3, .9, .2]); u = nrm(u); U = np.empty_like(X)
    for j in range(len(X)): u = u-t[j]*(u@t[j]); u = u/max(np.linalg.norm(u), 1e-9); U[j] = u
    return t, U, np.cross(t, U)

class Piece:
    """Everything that is one mesh. o: where its origin will be."""
    def __init__(s, nom, o=(0, 0, 0), g=0, detail=1., haut=False): s.nom, s.o, s.h, s.B, s.V, s.n = nom, np.array(o, float), np.random.default_rng(g*7919+13), [], [], 0; s.rayon = 0.; s.detail = detail; s.haut = haut
    def brut(s, P, F, N, C, U, W, m, brin=-1): s.V.append((np.asarray(P, float), np.asarray(F, int)+s.n, np.asarray(N, float), np.asarray(C, float), np.asarray(U, float), np.asarray(W, float), np.full(len(F), m), np.full(len(P), brin))); s.n += len(P)
    def brin(s, P, r, tors=.22, amp=.15, haut=None, bout='pointe', debut='enfoui', brule=0., noeuds=0, detail=1.):
        """One strand along these points. haut: how much taller than wide, per point. brule: number, or function of the vertices. Ends: pointe, enfoui (nobody sees it) or casse (torn, long splinters)."""
        h = s.h; detail = detail*s.detail; P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), len(P)).copy(); X, R = courbe(P, r, lambda q: np.clip(q*.56+.07, .12, .42)/detail); n = len(X); rm = np.percentile(R, 80); t, u, v = repere(X); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; g = h.random()*90; idb = h.random()
        # cross section: ridges of uneven width, each one a sharp hollow, a flank and a crest
        if rm > .11: k = int(np.clip(round(2*np.pi*rm/.44*detail), 3, 10)); w = h.uniform(.6, 1.4, k); w = np.r_[0, np.cumsum(w)]/w.sum(); A = np.concatenate([[w[i], w[i]+(w[i+1]-w[i])*.30, w[i]+(w[i+1]-w[i])*.68] for i in range(k)]); H = np.tile([-1., .45, .9], k); arete = np.repeat(np.arange(k), 3)
        else: k = 5 if rm > .035 else 4; A = np.arange(k)/k; H = np.where(np.arange(k) % 2, .5, -.5); arete = np.arange(k)
        C = len(A); a = np.r_[A, 1]; H = np.r_[H, H[0]]; arete = np.r_[arete, arete[0]]
        vit = np.array([[bruit(np.array([[x*.55, q*3.1, g]]))[0] for q in range(k)] for x in L]); force = np.clip(.62+.85*vit, .05, 1.3)[:, arete]                                 # each ridge comes and goes
        ang = a[None]*2*np.pi+(tors*L)[:, None]+.55*np.array([bruit(np.array([[x*.35, g, 2.2]]))[0] for x in L])[:, None]; d = np.cos(ang)[..., None]*u[:, None]+np.sin(ang)[..., None]*v[:, None]
        rr = R[:, None]*(1+amp*H[None]*force); Q = X[:, None]+d*rr[..., None]; q = Q[:, :C].reshape(-1, 3); b = (fbm(q, .75/max(rm, .25)**.5, g, 2)*.20+fbm(q, 2.3, g+5, 2)*.05).reshape(n, C); b = np.c_[b, b[:, :1]]; rr = rr+R[:, None]*b; use = .5+.26*H[None]*force+.25*b
        ph = np.r_[0, np.cumsum(np.diff(L)/(2*np.pi*np.maximum((R[1:]+R[:-1])/2, .02)))]; K = max(1, round(2*np.pi*rm/TUILE)); ou = (h.random(), h.random()*3)
        for _ in range(noeuds):                                                       # knots: a swollen lip round a hollow, where a limb was
            j, c0 = h.integers(2, max(3, n-2)), h.random(); rk = R[j]*h.uniform(.42, .72); da = (a-c0+.5) % 1-.5; e = np.hypot((L-L[j])[:, None]/1.35, da[None]*2*np.pi*R[j])/rk; rr = rr+rk*(.42*np.exp(-((e-.95)/.42)**2)-.62*np.exp(-(e/.52)**2)); use = use+.22*np.exp(-((e-.95)/.35)**2)-.5*np.exp(-(e/.6)**2)
        if bout == 'pointe': rr[-1] *= .08
        if bout == 'enfoui': rr[-1] *= .2
        if debut == 'enfoui': rr[0] *= .2                                             # closed, in case it shows
        Q = X[:, None]+d*rr[..., None]
        if haut is not None: e = 1+(np.interp(L/L[-1], np.linspace(0, 1, len(haut)), haut)-1)*lis(1-np.abs(t[:, 2]), .05, .55); up = nrm(Z-t*(t@Z)[:, None]); y = ((Q-X[:, None])*up[:, None]).sum(2); Q = Q+(y*(e-1)[:, None])[..., None]*up[:, None]-(((Q-X[:, None])-y[..., None]*up[:, None])*(1-1/np.sqrt(e))[:, None, None])
        extra = []
        def dents(j, sens):                                                           # torn wood: long splinters on the rim, pale heart sunk behind them
            l = np.minimum(np.abs(h.normal(size=C))*R[j]*.8, R[j]*1.5)+R[j]*.10; l = np.r_[l, l[:1]]; Q[j] = Q[j]+sens*t[j]*l[:, None]; use[j] = .95; c = X[j]+(Q[j]-X[j])*.62-sens*t[j]*(l*.8+R[j]*.25*h.random(C+1))[:, None]; extra.append((j, c, X[j]-sens*t[j]*R[j]*h.uniform(.2, .7), sens))
        if bout == 'casse': dents(n-1, 1)
        if debut == 'casse': dents(0, -1)
        du = np.empty_like(Q); du[:, 1:-1] = Q[:, 2:]-Q[:, :-2]; du[:, 0] = du[:, -1] = Q[:, 1]-Q[:, -2]; N = nrm(np.cross(du, np.gradient(Q, axis=0))); N[-1] = nrm(N[-1]+t[-1]*(1. if bout == 'pointe' else 0)); mauvais = (N*(Q-X[:, None])).sum(2).mean(); assert mauvais > 0, (s.nom, 'brin a l envers')
        i = (np.arange(n-1)[:, None]*(C+1)+np.arange(C)).ravel(); F = np.concatenate([np.stack([i, i+1, i+C+2], 1), np.stack([i, i+C+2, i+C+1], 1)]); p = Q.reshape(-1, 3); m = len(p); br = np.asarray(brule(p, N.reshape(-1, 3)) if callable(brule) else np.full(m, float(brule)))
        s.brut(p, F, N.reshape(-1, 3), np.stack([np.clip(use, 0, 1).ravel(), np.ones(m), np.full(m, idb), np.ones(m)], 1), np.stack([np.tile(a*K, n)+ou[0], np.repeat(ph*K, C+1)+ou[1]], 1), np.stack([br, np.ones(m)], 1), 0, len(s.B)); s.B.append((X, R))
        for j, c, o, sens in extra:
            V = np.r_[Q[j], c, [o]]; m = C+1; ax = sens*t[j]; F = []
            for x in range(C): F += [[x, x+1, m+x+1], [x, m+x+1, m+x], [m+x, m+x+1, 2*m]]
            F = np.array(F); F = F if sens > 0 else F[:, ::-1]; NN = nrm(np.r_[np.tile(ax, (m, 1))*.6-nrm(Q[j]-X[j])*.8, np.tile(ax, (m, 1))-nrm(Q[j]-X[j])*.35, [ax]]); q = br[j*m:j*m+m]; s.brut(V, F, NN, np.c_[np.r_[np.full(m, .95), np.full(m, .72), .35], np.r_[np.ones(m), np.full(m, .75), .45], np.full(2*m+1, idb), np.ones(2*m+1)], np.stack([np.r_[a*K*.4, a*K*.4, .2], np.r_[np.zeros(m), np.full(m, .22), .4]], 1)+ou[0], np.stack([np.r_[q, q, q.mean()], np.ones(2*m+1)], 1), 0, len(s.B)-1)
        return X, R
    def roc(s, c, t, g=None, finesse=3, terre=0., R=None):
        """A stone: a ball cut by a few broad planes, then broken by finer noise. Same recipe as Roc in Nature.cs."""
        h = s.h if g is None else np.random.default_rng(g); v, f = boule(finesse); D = nrm(h.normal(size=(13, 3))); o = h.uniform(.62, .90, 13); g = h.random()*70; p = v*(1+.16*fbm(v, 1.1, g))[:, None]
        for d, q in zip(D, o): e = p@d-q; p = p-np.outer(np.maximum(e, 0), d)*.94
        p = p+v*(.05*fbm(p, 3.1, g)-.05*(1-np.abs(bruit(p, 2.2, g)))**6)[:, None]; N0 = normales(p, f); som = np.zeros_like(p); nb = np.zeros(len(p))
        for i in range(3): np.add.at(som, f[:, i], p[f[:, (i+1) % 3]]); np.add.at(nb, f[:, i], 1)
        use = np.clip(.5+((p-som/nb[:, None])*N0).sum(1)*(14 if finesse > 2 else 7), 0, 1); q = p*np.asarray(t, float)/2
        if R is None: R = rot(2, h.random()*6.3)@rot(0, h.normal()*.25)
        q = q@R.T+np.asarray(c, float); n = len(q); s.brut(q, f, normales(q, f), np.stack([use, np.ones(n), np.full(n, h.random()), np.ones(n)], 1), np.zeros((n, 2)), np.stack([np.full(n, terre), np.ones(n)], 1), 1)
    def butte(s, a, b, large, haut, n=(26, 12), g=0, creux=None):
        """Bank of earth from a to b: a ridge with an uneven crest, steep on both sides. haut: function of 0..1 along it."""
        a, b = np.array(a, float), np.array(b, float); u = nrm(b-a); w = np.array([u[1], -u[0], 0]); L = np.linalg.norm(b-a); I, J = np.meshgrid(np.linspace(0, 1, n[0]), np.linspace(-1, 1, n[1]), indexing='ij'); I, J = I.ravel(), J.ravel(); p = a+np.outer(I*L, u)+np.outer(J*large/2*(1+.25*bruit(np.stack([I*L*.4, J*0, J*0+g], 1))), w); bd = np.minimum(I, 1-I)*L; pr = (1-np.abs(J)**1.7)*lis(bd, 0, min(1.6, L*.3)); y = haut(I)*pr*(1+.38*fbm(p, .55, g+3))+.30*pr*fbm(p, 1.7, g+7)+.12*pr*fbm(p, 4.2, g+9)
        p[:, 2] = np.where((np.abs(J) > .999) | (bd < 1e-6), -.25, y-.10); p += np.stack([fbm(p, 1.1, g+k) for k in (11, 12)]+[0*y], 1)*.22*lis(y, .1, .6)[:, None]; i = (np.arange(n[0]-1)[:, None]*n[1]+np.arange(n[1]-1)).ravel(); f = np.concatenate([np.stack([i, i+n[1]+1, i+1], 1), np.stack([i, i+n[1], i+n[1]+1], 1)]); N = normales(p, f)
        if N[:, 2].mean() < 0: f = f[:, ::-1]; N = -N
        s.terre = p; m = len(p); s.brut(p, f, N, np.stack([np.clip(.5+.5*fbm(p, 1.6, g+20), 0, 1), np.ones(m), np.full(m, .5), np.ones(m)], 1), np.zeros((m, 2)), np.stack([np.ones(m), np.ones(m)], 1), 1); return lambda t: a+u*L*t
    def sol(s, P):
        """Height of the bank under each point, weighted by the nearest corners of its mesh."""
        d = ((P[:, None, :2]-s.terre[None, :, :2])**2).sum(2)+1e-3; w = 1/d**2; return (w*s.terre[:, 2]).sum(1)/w.sum(1)
    def placer(s, angle, o):
        """Turns the whole piece and puts it somewhere: it was grown along x."""
        R = rot(2, angle); o = np.array(o, float); s.V = [(v[0]@R.T+o, v[1], v[2]@R.T, *v[3:]) for v in s.V]; s.B = [(X@R.T+o, r) for X, r in s.B]; return s
    def fini(s, sol=-.10):
        """Strands that touch flow into each other: pushed out and turned towards each other near the seam. What nobody can see is taken out."""
        P, F, N, C, U, W, M, B = (np.concatenate([v[i] for v in s.V]) for i in range(8)); cache = np.zeros(len(P)); pousse = np.zeros(len(P)); incl = np.zeros_like(P); bo = [(X.min(0)-R.max()*1.8, X.max(0)+R.max()*1.8) for X, R in s.B]; qui = [np.where(B == i)[0] for i in range(len(s.B))]; cache[:] = 9
        for i, v in enumerate(qui):
            lo, hi = P[v].min(0), P[v].max(0); ri = s.B[i][1].max()
            for j, (X, R) in enumerate(s.B):
                if i == j or (bo[j][0] > hi).any() or (bo[j][1] < lo).any(): continue
                w = v[((P[v] > bo[j][0]) & (P[v] < bo[j][1])).all(1)]
                if not len(w): continue
                a, b = X[:-1], X[1:]; ab = b-a; l2 = (ab*ab).sum(1); d = np.full(len(w), 9.); dir_ = np.zeros((len(w), 3)); rj = np.zeros(len(w))
                for z in range(0, len(w), 4000):
                    q = P[w[z:z+4000]]; t = np.clip(((q[:, None]-a)*ab).sum(2)/l2, 0, 1); c = a+t[..., None]*ab; e = q[:, None]-c; r = R[:-1]+(R[1:]-R[:-1])*t; k = np.linalg.norm(e, axis=2); x = k-r; m = x.argmin(1); y = np.arange(len(q)); d[z:z+4000] = x[y, m]; dir_[z:z+4000] = e[y, m]/np.maximum(k[y, m], 1e-6)[:, None]; rj[z:z+4000] = r[y, m]
                cache[w] = np.minimum(cache[w], d+.16*rj); k = np.maximum(.55*np.minimum(ri, rj), .02); f = (1-np.clip(d/k, 0, 1))**2; pousse[w] = np.maximum(pousse[w], f*k*.25); incl[w] += dir_*(f*.55)[:, None]
        cote = np.clip(1-.85*lis(pousse/np.maximum(.02, pousse.max() if len(pousse) else 1), .5, 1), 0, 1); P = P+N*pousse[:, None]; N = nrm(N+incl); C[:, 0] = np.clip(C[:, 0]-1.4*np.minimum(pousse*1.6, .22), 0, 1)
        garde = ~((cache[F] < -.02).all(1) | (P[F][:, :, 2] < sol).all(1)); F, M = F[garde], M[garde]; ut = np.unique(F); inv = np.zeros(len(P), int); inv[ut] = np.arange(len(ut)); s.R = [x[ut] for x in (P, N, C, U, W)]+[inv[F], M]; return s
_B = {}
def boule(n):
    if n not in _B:
        t = (1+5**.5)/2; v = [nrm(x) for x in ((-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1))]; f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
        for _ in range(n):
            mil, g = {}, []
            def mi(a, b):
                c = (min(a, b), max(a, b))
                if c not in mil: mil[c] = len(v); v.append(nrm(v[a]+v[b]))
                return mil[c]
            for a, b, c in f: ab, bc, ca = mi(a, b), mi(b, c), mi(c, a); g += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
            f = g
        v = np.array(v); f = np.array(f); x = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); f = f if ((x*v[f[:, 0]]).sum(1) > 0).all() else f[:, ::-1]; _B[n] = v, f
    return _B[n]
def normales(p, f):
    x = np.cross(p[f[:, 1]]-p[f[:, 0]], p[f[:, 2]]-p[f[:, 0]]); N = np.zeros_like(p)
    for i in range(3): np.add.at(N, f[:, i], x)
    return nrm(N)

# ------------------------------------------------------------------ how wood grows
def ramper(h, p, d, r, L, evite=None, boucle=0., droit=1., fin=True, evase=False):
    """A root: down to the ground, then along it, half sunk, wavy, now and then a loop in the air. evase: it leaves a trunk, straight down at first, then wider and wider. Returns its points and radii."""
    p = np.array(p, float); d = nrm(d); P, R, s = [p.copy()], [r], 0.; z0 = p[2]; vire = h.normal()*.5; b0, b1 = h.uniform(.25, .45)*L, h.uniform(.6, .85)*L
    while s < L:
        q = s/L; ri = r*max((1-q)**.75, .10); dl = np.clip(ri*1.5, .16, .62); vire = .72*vire+h.normal()*.62/droit; hor = nrm(d*[1, 1, 0]) if abs(d[2]) < .999 else nrm(h.normal(size=3)*[1, 1, 0]); a = vire*min(dl, .5); hor = np.array([hor[0]*np.cos(a)-hor[1]*np.sin(a), hor[0]*np.sin(a)+hor[1]*np.cos(a), 0])
        if evite is not None: hor = nrm(hor+evite(p, ri)*min(1, dl*2.2))
        but = ri*(.18+.34*(1-q)**2)+(boucle*np.sin(np.pi*np.clip((s-b0)/(b1-b0), 0, 1))**2 if boucle else 0)-(ri*2.4*lis(q, .82, 1) if fin else 0); pente = np.clip((but-p[2])/dl*.62, -1.5, 1.1); reste = (p[2]-but)/max(z0-but, .1)
        if evase and reste > .10: w = np.pi/2*(1-np.clip(reste, 0, 1)**1.25*.93); d = nrm(d*.35+(hor*np.sin(w)-Z*np.cos(w))*.65)
        else: d = nrm(nrm(d)*.45+nrm(hor+Z*pente)*.75)
        p = p+d*dl; s += dl; P.append(p.copy()); R.append(r*max((1-min(s/L, 1))**.75, .10))
    return P, R
def pousser(h, p, d, r, L, monte=.05, coude=.55, tombe=0., fin=.16):
    """A branch or a hanging root: straight for a while, then an elbow."""
    p = np.array(p, float); d = nrm(d); P, R, s = [p.copy()], [r], 0.; pro = 0
    while s < L:
        q = s/L; dl = np.clip(r*1.6*(1-q*.5), .14, .55)
        if s >= pro: d = nrm(d+h.normal(size=3)*coude*(.55+.45*q)); pro = s+h.uniform(.35, .95)*max(.55, r*3)*min(1, L/2+.3)
        d = nrm(d+Z*monte*dl*3-Z*tombe*dl); p = p+d*dl; s += dl; P.append(p.copy()); R.append(r*(1-(1-fin)*min(s/L, 1)**.85))
    return P, R
def branche(S, p, d, r, L, h, rang=0, brule=0., casse=.35, monte=.06, coude=.5, tombe=0.):
    bout = 'casse' if h.random() < casse and r > .05 else 'pointe'; P, R = pousser(h, p, d, r, L, monte, coude, tombe, .55 if bout == 'casse' else .14); S.brin(P, R, tors=h.normal()*.5, amp=.13, bout=bout, brule=brule, noeuds=int(r > .16)); P = np.array(P)
    if rang < 2 and r > .035:
        for i in range(h.integers(2, 5) if rang == 0 else h.integers(1, 3)):
            j = h.integers(max(1, len(P)//4), len(P)); t = nrm(P[j]-P[j-1]); x = nrm(np.cross(t, h.normal(size=3))); branche(S, P[j], t*h.uniform(.6, 1.1)+x*h.uniform(.5, .9)+Z*monte*2, R[j]*h.uniform(.42, .68), L*h.uniform(.28, .55), h, rang+1, brule, casse, monte, coude*.7, tombe)
def ergots(S, X, R, nb, h, brule=0., bas=.6):
    """Broken twigs left along the wood: what makes its edge bite against the sky."""
    for k in range(nb):
        j = h.integers(1, len(X)-1); t = nrm(X[j]-X[j-1]); x = nrm(np.cross(t, h.normal(size=3))); r = min(R[j]*h.uniform(.10, .22), .10)+.012
        if X[j][2] < bas: continue
        d = nrm(x+t*h.uniform(-.2, .7)); L = h.uniform(.35, 1.0)*(.5+R[j]); p = X[j]+x*R[j]*.72; v, b, n = len(S.V), len(S.B), S.n; S.brin([p, p+d*L*.5+h.normal(size=3)*.05, p+d*L+h.normal(size=3)*.12*L], [r*1.25, r*.8, r*.35], amp=.12, bout='casse' if r > .055 and h.random() < .5 else 'pointe', brule=brule)
        if k: del S.V[v:], S.B[b:]; S.n = n                                                    # seen end on they look like dark lozenges: one is enough, the others are only drawn to keep the shape of everything after them

def tronc(S, G, R, nb=5, tors=.16, racines=None, evite=None, tete='casse', brule=0., ouvre=None, coeur=True, vide=(), noeuds=1, pied=True, epingle=0, dent=.9):
    """A bundle of strands round the curve G. racines: length of the roots, or nothing. tete: what the strands do at the far end: casse, fondu (thin out inside the bundle), racines, or a function(p, d, r, k). ouvre: how far they part, along the trunk. vide: strands left out, a cleft."""
    h = S.h; X, RR = courbe(G, R, lambda q: 0*q+.55); n = len(X); t, u, v = repere(X); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; o = 1+np.interp(L/L[-1], np.linspace(0, 1, len(ouvre)), ouvre) if ouvre is not None else np.ones(n); a0 = h.random()*6.3; faits = []
    j0 = int(np.argmax(X[:, 2] > RR[0]*1.45)) if pied else 0
    if coeur: S.brin(X[max(j0-1, 0):n-1], RR[max(j0-1, 0):n-1]*.66, tors=tors, amp=.10, bout='casse' if tete == 'casse' else 'enfoui', brule=brule)
    for k in range(nb):
        if k in vide: continue
        a = a0+(k+h.uniform(-.22, .22))/nb*2*np.pi; g = h.random()*50; der = np.array([bruit(np.array([[l*.16, g, 1.]]))[0] for l in L]); aa = a+tors*L+der*.9; rho = RR*(.64+.24*np.array([bruit(np.array([[l*.22, g, 7.]]))[0] for l in L]))*o; e = h.uniform(.36, .62); r = RR*e*(1+.16*np.array([bruit(np.array([[l*.3, g, 11.]]))[0] for l in L])); q = X+(np.cos(aa)*rho)[:, None]*u+(np.sin(aa)*rho)[:, None]*v; j1 = n
        if tete == 'casse': j1 = max(4, n-h.integers(0, max(1, int(n*(1-dent)))+1))
        P, Q = q[j0:j1], r[j0:j1]; H = [1.]*len(P); av, ar = [], []
        if racines:
            d = nrm((P[0]-X[j0])*[1, 1, 0]); A, B = ramper(h, P[0], d*.12-Z, Q[0]*1.04, racines*h.uniform(.75, 1.2)+P[0][2], evite, evase=True); av = [(x, y) for x, y in zip(A[1:], B[1:])][::-1]; P = np.r_[np.array([x for x, _ in av]), P]; Q = np.r_[[y for _, y in av], Q]; m = len(av); H = np.interp(np.arange(len(P)), [0, max(m-8, 1), max(m-3, 2), m+2, len(P)+3], [1.05, 1.3, 1.6, 1, 1])
            j = max(2, int(len(av)*h.uniform(.45, .75))); z = nrm(P[m-j-1]-P[m-j]); c, s_ = np.cos(.75*(1 if h.random() < .5 else -1)), np.sin(.75*(1 if h.random() < .5 else -1)); A, B = ramper(h, P[m-j], [z[0]*c-z[1]*s_, z[0]*s_+z[1]*c, 0], Q[m-j]*.72, racines*h.uniform(.35, .6), evite); S.brin(A, B, tors=h.normal()*.4, bout='pointe', brule=brule)
        if tete == 'racines':
            d = nrm((P[-1]-X[-1])*[1, 1, 0]+nrm((X[-1]-X[-3])*[1, 1, 0])*.3); A, B = ramper(h, P[-1], d*.25-Z, Q[-1], P[-1][2]+h.uniform(1.6, 3.4), evite, evase=True); P = np.r_[P, A[1:]]; Q = np.r_[Q, B[1:]]; H = np.r_[H, np.ones(len(A)-1)]
        elif callable(tete): z = tete(P[-1], nrm(P[-1]-P[-2]), Q[-1], k);
        if callable(tete) and z: P = np.r_[P, z[0][1:]]; Q = np.r_[Q, z[1][1:]]; H = np.r_[H, np.ones(len(z[0])-1)]
        if tete == 'fondu': Q = Q*np.interp(np.arange(len(Q)), [0, len(Q)*.75, len(Q)-1], [1, 1, .35])
        x, y = S.brin(P, Q, tors=tors*1.6+h.normal()*.12, haut=list(H), bout='casse' if tete == 'casse' or callable(tete) and h.random() < .3 else 'pointe', brule=brule, noeuds=int(h.random() < noeuds)+int(h.random() < noeuds-1)); faits.append((x, y))
        if epingle: ergots(S, x, y, epingle, h, brule, 1.8)
    if racines:                                                                       # smaller roots between the big ones
        for _ in range(nb+2):
            a = h.random()*6.3; d = np.array([np.cos(a), np.sin(a), 0]); p = X[j0]*[1, 1, 0]+d*RR[0]*.80+Z*h.uniform(.5, 1.3)*RR[0]; A, B = ramper(h, p, d*.3-Z*.8, RR[0]*h.uniform(.14, .27), racines*h.uniform(.45, .95)+p[2], evite, boucle=h.uniform(0, .5)*(h.random() < .5), evase=True); S.brin(A, B, tors=h.normal()*.5, bout='pointe', brule=brule)
    return faits
