"""Porte aux ramures : la porte du chateau de l'acte 1. Blender 5.2, sans fenetre :
  Blender -b --python porte.py -- modele cuire fbx texture      (then voir.py for a quick look; ORC_DEPOT: folder of the game when this file is not in its blender/)
Tout est fait par le calcul, sans image. Metres ; x droite, y vers le fond (la face est vers -y), z haut. L'orc mesure 2,18 m, la porte 7 fois plus.
Couleur de sommet : R usure (.5 neutre, plus : arete polie, moins : creux), G lumiere ambiante, B numero de la piece, A part de la lumiere d'appoint qui arrive la (ombres cuites des trophees et des tours)."""
import bpy, os, sys, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); TR = ICI+'/../travail'; DEPOT = os.path.abspath(os.environ.get('ORC_DEPOT', ICI+'/../../..'))
ORC = 2.18; H = 7*ORC; A = 4.9; FL = 2.7; RA = (A*A+FL*FL)/(2*FL); ZC = H-RA        # half width of the opening, rise and radius of the arch
def arche(x): return ZC+np.sqrt(np.maximum(RA*RA-np.asarray(x, float)**2, 0))
JOINTS = np.array([0, 92, 202, 294, 393, 495, 596, 700])/700; BOIS = .55; ANNEAU = 4.35                                                              # front of the planks; centre of the ring: his shoulder when he is 2.5 times as tall (4.1 m)

# ------------------------------------------------------------------ noise, meshes
_V = np.random.default_rng(3).random((64, 64, 64))*2-1
def bruit(p, e=1., g=0.):
    p = np.asarray(p, float)*e+g*17.3; i = np.floor(p).astype(int); f = p-i; f = f*f*(3-2*f); r = 0
    for k in range(8): b = np.array([k & 1, k >> 1 & 1, k >> 2]); j = (i+b) & 63; r = r+_V[j[:, 0], j[:, 1], j[:, 2]]*np.prod(np.where(b, f, 1-f), 1)
    return r
def fbm(p, e=1., g=0., n=3): return sum(bruit(p, e*2**k, g+k)*.5**k for k in range(n))/1.6
class Tas:
    def __init__(s): s.P, s.F, s.C, s.M, s.U, s.n = [], [], [], [], [], 0
    def plus(s, P, F, C, m=0, U=None): s.U.append(np.zeros((len(P), 2)) if U is None else U); s.P.append(P); s.F.append(np.asarray(F)+s.n); s.C.append(C); s.M.append(np.full(len(F), m)); s.n += len(P)
def rot(ax, a): c, s = np.cos(a), np.sin(a); i, j = (ax+1) % 3, (ax+2) % 3; m = np.eye(3); m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
def cube(ax, dos):
    """Skin of a cube cut along these values, corners shared. dos: with its back."""
    X, Y, Z = ax; q, f = [], []
    def face(a, b, fixe, v, inv):
        n = sum(map(len, q)); U, W = np.meshgrid(ax[a], ax[b], indexing='ij'); p = np.zeros((U.size, 3)); p[:, a], p[:, b], p[:, fixe] = U.ravel(), W.ravel(), v; q.append(p); m, l = len(ax[a]), len(ax[b]); i = (np.arange(m-1)[:, None]*l+np.arange(l-1)).ravel()+n; k = np.stack([i, i+l, i+l+1, i+1], 1); f.append(k[:, ::-1] if inv else k)
    face(0, 2, 1, -1, False); face(1, 2, 0, 1, False); face(1, 2, 0, -1, True); face(0, 1, 2, 1, False); face(0, 1, 2, -1, True)
    if dos: face(0, 2, 1, 1, True)
    q = np.concatenate(q); f = np.concatenate(f); _, a, b = np.unique(np.round(q, 5), axis=0, return_index=True, return_inverse=True); return q[a], b.ravel()[f]
_id = np.random.default_rng(9)
def bloc(T, c, t, r=.055, n=(4, 1, 3), casse=1., bosse=.007, tour=0., R=None, dos=False, m=0, creux=.16, a=0., plie=None, uv=None):
    """A worn cut stone, or anything else that began as a box: round edges eaten by chips, faces not quite flat. Dark where it goes into the wall."""
    t = np.array(t, float); g = _id.random()*50; r = min(r, t.min()*.45); e = [np.r_[-1, np.linspace(-1+2*r/L, 1-2*r/L, k+1), 1] for L, k in zip(t, n)]
    if not dos: e[1] = np.r_[-1, -1+2*r/t[1], 1]
    q, f = cube(e, dos); p = q*t/2; d = p-np.clip(p, r-t/2, t/2-r); l = np.linalg.norm(d, axis=1, keepdims=True); nor = d/np.maximum(l, 1e-9); p = p-d+nor*r; bord = (np.abs(q) > .999).sum(1) >= 2; coin = (np.abs(q) > .999).sum(1) >= 3; pres = ((np.abs(q) > .999).sum(1) == 1) & ((np.abs(p) > t/2-r*1.05).sum(1) >= 2)
    x = p+np.array(c); k = np.maximum(fbm(x, 2.1, g)+.12, 0)*(bord*1.+coin*.6+pres*.35)*casse; p = p-nor*(k*min(.16, t.min()*.30))[:, None]+nor*(fbm(x, 1.3, g+3)*bosse)[:, None]*(~bord)[:, None]
    y0 = -t[1]/2; ao = np.clip(1-(p[:, 1]-y0-.02)/creux, 0, 1)*.8+.2 if not dos else np.ones(len(p)); C = np.stack([np.clip(.5+.32*bord+.14*coin+.06*pres-.9*k*bord+.10*fbm(x, 3, g+7), 0, 1), ao*(1-.25*np.clip(k*3, 0, 1)), np.full(len(p), _id.random()), np.full(len(p), a)], 1)
    U = uv(p) if uv else None
    if tour: p = p@rot(1, tour+_id.normal()*.004).T@rot(2, _id.normal()*tour*.6).T
    if R is not None: p = p@R.T
    p = p+np.array(c)
    if plie: p = plie(p)
    T.plus(p, f, C, m, U)
def tube(T, P, r, cotes=7, seg=12, m=0, ao=None, cretes=.10, g=0., ferme=False):
    """Round thing along a curve through these points: antler, ring."""
    P = np.array(P, float); r = np.array(r, float); k = len(P); s = np.linspace(0, k-1, seg+1); i = np.clip(s.astype(int), 0, k-2); f = (s-i)[:, None]; Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); a, b, c, d = (Q[i+j] for j in range(4)); X = .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3); rr = np.interp(s, np.arange(k), r)
    t = np.gradient(X, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(t[0], [.3, .9, .2]); u /= np.linalg.norm(u); V = []; w = np.linspace(0, 2*np.pi, cotes, endpoint=False)
    for j in range(seg+1): u = u-t[j]*(u@t[j]); u /= np.linalg.norm(u); v = np.cross(t[j], u); V.append(X[j]+(rr[j]*(1+cretes*np.sin(3*w+g+j*.25)))[:, None]*(np.cos(w)[:, None]*u+np.sin(w)[:, None]*v))
    V = np.concatenate(V); F = [[j*cotes+c, j*cotes+(c+1) % cotes, (j+1)*cotes+(c+1) % cotes, (j+1)*cotes+c] for j in range(seg) for c in range(cotes)]; z = np.repeat(np.linspace(0, 1, seg+1), cotes); n = len(V); T.plus(V, F, np.stack([.5+.28*z**2+.12*np.tile(np.sin(3*w+g), seg+1), np.interp(z, [0, .15, 1], ao or [.55, .9, 1]), np.full(n, _id.random()), np.zeros(n)], 1), m); return X
def clou(T, c, r, m, h=.5):
    """Forged head of a nail or of a rivet."""
    w = np.linspace(0, 2*np.pi, 8, endpoint=False)+_id.random(); V = [np.array([0, -h*r, 0])]+[np.array([np.cos(x)*r*k, -h*r*y, np.sin(x)*r*k]) for k, y in ((.62, .82), (1, 0)) for x in w]; V = np.array(V)*(1+.10*_id.normal(size=(17, 1)))+c; F = [[0, 1+(i+1) % 8, 1+i, 0] for i in range(8)]+[[1+i, 1+(i+1) % 8, 9+(i+1) % 8, 9+i] for i in range(8)]; T.plus(V, F, np.stack([np.r_[.85, np.full(8, .75), np.full(8, .35)], np.r_[1, np.ones(8), np.full(8, .4)], np.full(17, _id.random()), np.zeros(17)], 1), m)

# ------------------------------------------------------------------ masonry
def mur(T, x0, x1, z0, z1, y=0, prof=.5, trou=None, R=None, o=(0, 0, 0), h=(.52, .80), l=(.85, 1.75), saille=.045, casse=1.5, g=0, haut=None):
    """Courses of cut stones of uneven length. trou(x, z): nothing there. haut(x): broken top."""
    h_ = np.random.default_rng(100+g); z = z0
    while z < z1-.05:
        dz = min(h_.uniform(*h), z1-z); dz = z1-z if z1-z-dz < .3 else dz; x = x0-h_.uniform(0, .5)
        while x < x1:
            dx = h_.uniform(*l); a, b = max(x, x0), min(x+dx, x1); x += dx
            if b-a < .28: b = min(a+.28, x1); x = max(x, b)
            if b-a < .12: continue
            c = np.array([(a+b)/2, 0, z+dz/2]); s = saille*h_.normal(); 
            if trou and trou(c[0], c[2], b-a, dz) or haut and z+dz*.6 > haut(c[0]): continue
            p = np.array([c[0], y+prof/2+s, c[2]]); p = (R@p if R is not None else p)+np.array(o); bloc(T, p, (b-a-.012, prof, dz-.012), r=h_.uniform(.022, .045), n=(max(2, int((b-a)/.34)), 1, 3), casse=casse, R=R, tour=.006)
        z += dz
def fond(T, x0, x1, z0, z1, y, o=(0, 0, 0), R=None):
    P = np.array([[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]], float); P = (P@R.T if R is not None else P)+np.array(o); T.plus(P, [[0, 1, 2, 3]], np.tile([.4, 0, .5, 0], (4, 1)))
def creneaux(T, x0, x1, z, y, prof=.7, R=None, o=(0, 0, 0), g=0, l=1.35, vide=1.0, ruine=.25):
    h = np.random.default_rng(g); x = x0
    while x+l <= x1+.01:
        k = 2 if h.random() > ruine else h.integers(0, 2)
        for i in range(k):
            p = np.array([x+l/2+h.normal()*.02, y+prof/2, z+.36+i*.70]); bloc(T, (R@p if R is not None else p)+np.array(o), (l-.03-.05*i, prof, .68), r=.05, n=(3, 2, 2), dos=True, R=R, tour=.02, casse=1.6)
        x += l+vide
def tour(T, xc, lar, dep, z1, g):
    """Square tower that stands out of the wall by dep: three faces, a foot in steps, two string courses, corbels and battlements."""
    G, D = xc-lar/2, xc+lar/2; Q = rot(2, np.pi/2)
    for z0, z2, s in ((0, .85, .42), (.85, 1.6, .22), (1.6, z1, 0)):
        mur(T, G-s, D+s, z0, z2, -dep-s, .55, g=g+int(z0*7), h=(.55, .85), l=(.9, 1.7)); 
        for c, q in ((G-s, -1), (D+s, 1)): RR = rot(2, q*np.pi/2); mur(T, 0, dep+s-.02, z0, z2, 0, .55, R=RR, o=(c, -dep-s if q > 0 else 0, 0), g=g+int(z0*7)+q+3, h=(.55, .85), l=(.8, 1.4))
    for z in (6.2, 12.4):
        for x in np.arange(G-.1, D+.05, .95): bloc(T, (min(x+.47, D-.3), -dep-.02, z), (.93, .5, .26), r=.05, n=(3, 1, 1), casse=1.8, dos=True)
        for c, q in ((G, -1), (D, 1)):
            for y in np.arange(0, dep, .9): bloc(T, (c+q*.02, -dep+y+.42, z), (.5, .88, .26), r=.05, n=(1, 3, 1), casse=1.8, dos=True)
    for x in np.linspace(G+.25, D-.25, 6): bloc(T, (x, -dep-.22, z1-.25), (.34, .8, .62), r=.07, n=(1, 3, 2), dos=True)
    for c, q in ((G, -1), (D, 1)):
        for y in np.linspace(.2, dep-.3, 3): bloc(T, (c+q*.22, -dep+y+.2, z1-.25), (.8, .34, .62), r=.07, n=(3, 1, 2), dos=True)
    bloc(T, (xc, -dep/2-.1, z1+.18), (lar+1.05, dep+1.0, .30), r=.06, n=(9, 5, 1), dos=True, casse=1.4); creneaux(T, G-.45, D+.5, z1+.33, -dep-.55, .6, g=g+40, l=1.2, vide=.72)
    for c, q in ((G-.45, -1), (D+.45, 1)): RR = rot(2, q*np.pi/2); creneaux(T, .3, dep+.4, z1+.33, 0, .6, R=RR, o=(c, -dep-.5 if q > 0 else .5, 0), g=g+44+q, l=1.1, vide=.7)
def cadre():
    T = Tas(); mur(T, -5.2, 5.2, 11.2, 18.2, 0, .9, trou=lambda x, z, l, h: z+h*.5 < arche(np.clip(abs(x)-l*.5, 0, A+.4))+.45 and abs(x)-l*.5 < A+.3, g=1)
    a1 = np.arcsin((A+.1)/RA); n = 17; w = np.linspace(-a1, a1, n+1)
    for i in range(n):
        a = (w[i]+w[i+1])/2; cle = i == n//2; r = RA+.50+(.14 if cle else 0); bloc(T, (np.sin(a)*r, .10-(.12 if cle else 0), ZC+np.cos(a)*r), ((w[1]-w[0])*(RA+.5)-.02, .62, 1.02+(.28 if cle else 0)), r=.05, n=(2, 1, 3), R=rot(1, a), casse=1.2)
    fond(T, -9.5, 9.5, 0, 18.2, 1.25); creneaux(T, -4.6, 4.9, 18.2, -.05, .7, g=5)
    for s in (-1, 1): tour(T, s*7.15, 4.3, 1.9, 19.6 if s < 0 else 18.3, 200+s*20)
    # threshold: three long worn steps
    for i in range(7): bloc(T, (-4.3+i*1.43, .25, .02), (1.40, 1.7, .22), r=.05, n=(4, 4, 1), dos=True, casse=1.5)
    return T
def rempart(g):
    T = Tas(); L = 12.; meurtriere = lambda x, z, l, h: g == 1 and 5.0 < z < 6.9 and abs(x-2.2) < l*.5
    mur(T, -L/2, L/2, 1.5, 9.3, 0, .5, g=300+g, trou=meurtriere); mur(T, -L/2, L/2, 0, .8, -.42, .6, g=310+g); mur(T, -L/2, L/2, .8, 1.5, -.20, .55, g=320+g); fond(T, -L/2, L/2, 0, 10.2, .38)
    for x in np.arange(-L/2, L/2-.1, 1.2): bloc(T, (x+.6, -.02, 9.42), (1.18, .66, .26), r=.05, n=(3, 2, 1), dos=True, casse=1.8); bloc(T, (x+.6, -.06, 9.86), (1.18, .6, .60), r=.05, n=(3, 1, 2), dos=True)
    creneaux(T, -L/2+.2, L/2, 10.16, -.36, .62, g=330+g, l=1.4, vide=1.0, ruine=.35)
    x = -L/2; Q = [(x, 1.5)]                                                          # one buttress at the seam of the modules
    for xc, l in Q:
        for z0, z1, s in ((0, .9, 1.15), (.9, 5.2, .90), (5.2, 7.9, .60)):
            mur(T, xc-l/2, xc+l/2, z0, z1, -s, .5, g=340+g+int(z0), h=(.5, .75), l=(.7, 1.0))
            for c, q in ((xc-l/2, -1), (xc+l/2, 1)): mur(T, 0, s, z0, z1, 0, .4, R=rot(2, q*np.pi/2), o=(c, -s if q > 0 else 0, 0), g=350+g+q+int(z0), h=(.5, .75), l=(.6, 1.0))
        bloc(T, (xc, -.35, 8.02), (l+.12, .9, .24), r=.06, n=(3, 3, 1), dos=True); bloc(T, (xc, -.78, 5.32), (l+.12, .55, .24), r=.06, n=(3, 2, 1), dos=True)
    return T
def pilier(g):
    """Three orcs tall: a foot in two slabs, courses of four stones laid crosswise, a moulded head. g 1: one corner gone; g 2: the top has fallen beside it."""
    T = Tas(); h = np.random.default_rng(400+g); z = 0; HP = 3*ORC; s = 1.55
    for l, e in ((2.25, .38), (1.95, .30)): bloc(T, (0, 0, z+e/2-.05), (l, l, e), r=.06, n=(6, 6, 2), dos=True, casse=2.2, tour=.01); z += e-.05
    haut = HP-.95 if g < 2 else 4.1; i = 0; bloc(T, (0, 0, (z+haut-.45)/2), (s-.34, s-.34, haut-.45-z), r=.05, n=(2, 2, 8), dos=True, casse=.5); T.C[-1][:, :2] *= .45
    while z < haut:
        dz = haut-z if haut-z < 1.0 else h.uniform(.55, .85); de = h.normal()*.012, h.normal()*.012; tt = h.normal()*.012
        for b in (-1, 1):
            kk = h.uniform(.34, .66)
            for a in (-1, 1):
                if (g == 1 and z > 3.4 and a > 0 and b < 0 and z < 5.2) or (g == 2 and z > haut-1.2 and h.random() < .45): continue
                u, v = (s*kk if a < 0 else s*(1-kk)), s/2; cx = -s/2+u/2 if a < 0 else s/2-u/2; cy = b*s/4; p = np.array([cx, cy]) if i % 2 else np.array([cy, cx]); d = (u, v) if i % 2 else (v, u); bloc(T, (p[0]+de[0], p[1]+de[1], z+dz/2), (d[0]-.008, d[1]-.008, dz-.008), r=h.uniform(.03, .05), n=(4, 4, 4), dos=True, casse=3.2, tour=.008)
        z += dz; i += 1
    if g < 2:
        for l, e, q in ((1.80, .24, 1.4), (2.10, .34, 2.0), (1.85, .22, 2.6)): bloc(T, (0, 0, z+e/2), (l, l, e), r=.06, n=(6, 6, 2), dos=True, casse=q, tour=.015); z += e
    else:
        for (x, y, a, t) in ((1.7, -.5, .5, (.95, .8, .62)), (2.35, .55, 1.3, (.75, .7, .5)), (-1.65, .9, 2.2, (.6, .75, .55)), (1.35, -1.5, .1, (.5, .4, .35)), (.4, -1.8, 2.8, (1.15, .9, .40))): bloc(T, (x, y, t[2]/2-.10), t, r=.06, n=(3, 3, 2), dos=True, casse=2.5, R=rot(2, a)@rot(0, h.normal()*.14)@rot(1, h.normal()*.14))
    return T
def donjon():
    """What stands behind the gate: only shapes in the mist."""
    T = Tas()
    for x, y, l, z, f in ((-17.5, 10, 2.2, 15.5, 5.5), (-13, 15, 1.5, 19, 6.5), (15, 12, 1.7, 17.5, 6), (20.5, 16, 2.4, 14.5, 4.5), (25, 13, 1.3, 13.5, 5)):
        for i in range(int(z)): bloc(T, (x, y, i+.5), (l*(1+.012*(z-i)), l*(1+.012*(z-i)), 1.0), r=.08, n=(2, 2, 1), dos=True, casse=1.5)
        bloc(T, (x, y, z+.1), (l+.22, l+.22, .30), r=.08, n=(3, 3, 1), dos=True, casse=2)
        for cx, cy, r, q in ((0, 0, l*.60, f*1.5), (-l*.45, -l*.45, .22, f*.42), (l*.45, -l*.45, .22, f*.34), (-l*.45, l*.45, .22, f*.40), (l*.45, l*.45, .22, f*.36)): w = np.linspace(0, 2*np.pi, 8, endpoint=False)+.39; V = np.r_[[[x+cx+.06, y+cy, z+q]], np.stack([x+cx+np.cos(w)*r, y+cy+np.sin(w)*r, np.full(8, z+.2)], 1)]; T.plus(V, [[0, 1+i, 1+(i+1) % 8, 0] for i in range(8)], np.tile([.5, 1, .3, 0], (9, 1)))
    return T

# ------------------------------------------------------------------ the leaves: oak 0, iron 1, bone 2
def crane():
    """Skull of the husks (ours, see ecorce_concept/v2), without its antlers, nose down against the wood. Origin between the antlers."""
    f = TR+'/crane.npz'
    if not os.path.exists(f):
        avant = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=DEPOT+'/Assets/Orc/Modele/Ecorce.fbx'); m = next(o for o in bpy.data.objects if o not in avant and o.type == 'MESH'); P = np.array([m.matrix_world@v.co for v in m.data.vertices]); E = np.array([e.vertices[:] for e in m.data.edges]); lab = np.arange(len(P))
        while True:
            l0 = lab.copy(); np.minimum.at(lab, E[:, 0], lab[E[:, 1]]); np.minimum.at(lab, E[:, 1], lab[E[:, 0]]); lab = lab[lab]
            if (lab == l0).all(): break
        te = {g.index for g in m.vertex_groups if g.name == 'tete'}; dom = np.array([bool(v.groups) and max(v.groups, key=lambda g: g.weight).group in te for v in m.data.vertices]); L, n = np.unique(lab[dom & (P[:, 2] < 1.9)], return_counts=True); gr = L[np.argmax(n)]; v = np.where(lab == gr)[0]; dents = [l for l, k in zip(L, n) if l != gr and k < 16 and (P[lab == l][:, 2] > 1.36).all()]; v = np.concatenate([v]+[np.where(lab == l)[0] for l in dents]); nv = -np.ones(len(P), int); nv[v] = np.arange(len(v)); F = np.array([[nv[i] for i in p.vertices] for p in m.data.polygons if all(nv[i] >= 0 for i in p.vertices) and len(p.vertices) == 3]); np.savez(f, P=P[v], F=F)
        for o in set(bpy.data.objects)-avant: bpy.data.objects.remove(o)
        d = np.load(f); me = bpy.data.meshes.new('c'); me.from_pydata(d['P'].tolist(), [], d['F'].tolist()); o = bpy.data.objects.new('c', me); bpy.context.collection.objects.link(o); q = o.modifiers.new('d', 'DECIMATE'); q.ratio = .42; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); np.savez(f, P=np.array([v.co for v in e.vertices]), F=np.array([t.vertices for t in e.loop_triangles])); print('crane', len(e.loop_triangles)); bpy.data.objects.remove(o)
    d = np.load(f); P = d['P']-[.01, -.30, 1.74]; return P@rot(0, .72).T, d['F']      # nose from 40 to 80 degrees down
CR = None
def ramure(T, s, g, m=2, moignon=False):
    """One antler, grown from the skull. s: side; the beam goes out, up, then comes back over the head; the points stand on its outer edge, towards us."""
    h = np.random.default_rng(g); k = lambda a, b: h.uniform(a, b); l, o = k(.85, 1.15), k(.85, 1.20); B = np.array([(.045, -.02, .02), (.12*o, -.05, .11), (.24*o, -.11, .22*l), (.36*o, -.18, .37*l), (.39*o, -.25, .54*l), (.32*o, -.29, .70*l)])*[s, 1, 1]
    if moignon: tube(T, B[:3], [.050, .044, .036], 7, 6, m, g=g); return
    X = tube(T, B, [.052, .046, .042, .036, .027, .004], 7, 14, m, g=g); at = lambda t: X[int(t*14)]
    for t, d, n, r in ((.06, (.10, -.20, .06), .20, .030), (.20, (.10, -.24, .05), .24, .029), (.44, (.16, -.18, .14), .26, .027), (.64, (.20, -.10, .16), .27, .024), (.80, (.12, -.10, .22), .22, .019)):
        if h.random() < .12: continue
        d = np.array(d)*[s*k(.7, 1.3), k(.7, 1.3), 1]; d /= np.linalg.norm(d); n *= k(.75, 1.25); a = at(t); tube(T, [a, a+d*n*.45+[0, 0, .02], a+d*n*.85+[0, 0, .13*n/.3], a+d*n+[0, 0, .24*n/.3]], [r*1.1, r*.95, r*.6, .003], 6, 6, m, g=g+t*9, ao=[.9, 1, 1])
def poser(T, S, e, R, o):
    n0 = 0
    for P, F, C, M in zip(S.P, S.F, S.C, S.M): T.plus(P*e@R.T+np.array(o), F-n0, C, 0); T.M[-1] = M; n0 += len(P)
def vantail(s):
    """s -1: left, 1: right. Planks that follow the arch, straps, rivets, trophies."""
    T = Tas(); h = np.random.default_rng(700+s); lar = h.uniform(.85, 1.15, 9); lar *= (A-.05)/lar.sum(); x = .045; BA = (1.15, 4.05, 7.0, 9.95, 12.55)
    for l in lar:
        z0 = .10; coupe = [z0]+([BA[h.integers(1, 4)]+h.uniform(-.1, .1)] if h.random() < .6 else [])+[99]; dy = h.normal()*.022
        for a, b in zip(coupe, coupe[1:]):
            top = min(b, H); c = (s*(x+l/2), BOIS+.09+dy+h.normal()*.01, (a+top)/2); f = None
            if b > H: f = lambda p, a=a, top=top: np.stack([p[:, 0], p[:, 1], a+(p[:, 2]-a)*(arche(p[:, 0])-.03-a)/(top-a)], 1)
            q = h.integers(0, 7); u0, u1, v0 = JOINTS[q]+.010, JOINTS[q+1]-.010, h.random(); uv = lambda p, l=l, u0=u0, u1=u1, v0=v0: np.stack([u0+(np.clip(p[:, 0]/l, -.5, .5)+.5)*(u1-u0), v0+p[:, 2]/4.2], 1)
            bloc(T, c, (l-h.uniform(.012, .035), .18, top-a-.02), r=.026, n=(4, 1, max(3, int((top-a)/.16))), casse=.55, bosse=.010, creux=.07, plie=f, uv=uv, m=0)
        x += l
    ond = lambda p: p+np.stack([0*p[:, 0], .012*np.sin(p[:, 0]*2.3+p[:, 2]), .014*np.sin(p[:, 0]*1.7+s)], 1)
    for i, z in enumerate(BA):
        bout = min(A-.08, np.sqrt(max(RA*RA-(z+.25-ZC)**2, 0))-.05) if z > ZC else A-.08; bloc(T, (s*(.05+bout)/2, BOIS-.055, z), (bout-.05, .075, .46), r=.02, n=(22, 1, 3), casse=.30, bosse=.010, creux=.05, plie=ond, m=1)
        for u in np.arange(.62, bout-.1, .54):
            for w in (-.15, .15): clou(T, (s*u, BOIS-.095, z+w), .046, 1)
    for u, l in ((.235, .37), (A-.22, .30)):                                          # the two edges of the leaf
        z1 = float(arche(u))-.05; bloc(T, (s*u, BOIS-.075, z1/2+.05), (l, .075, z1-.1), r=.02, n=(3, 1, 40), casse=.30, bosse=.012, creux=.05, m=1)
        for z in np.arange(.45, z1-.2, .56): clou(T, (s*u, BOIS-.115, z), .062, 1)
    # trophies: as many as fit without lying on each other, none on the ring
    P = []; k = np.random.default_rng(31+s)
    for petit, grand, nb in ((1.25, 1.42, 9), (.95, 1.12, 99), (.66, .80, 99)):                       # the big ones first, the small ones in the gaps: each skull must read alone from the forecourt
        for _ in range(2500):
            e = k.uniform(petit, grand); u, z = k.uniform(.45+.42*e, A-.35-.36*e), k.uniform(.75+.75*e, H-.8*e)
            if nb == 0 or z > arche(u+.35*e)-.85*e or (u < .95+.45*e and 2.6-.75*e < z < 5.7+.8*e) or any(((u-a)/.86)**2+((z-b)/1.32)**2 < ((e+f)/2)**2 for a, b, f in P): continue
            P.append((u, z, e)); nb -= 1
    for i, (u, z, e) in enumerate(P): S = Tas(); trophee(S, 1000+i*7+s); poser(T, S, e, rot(1, k.normal()*.13), (s*u, BOIS-.10, z))
    print('vantail', s, len(P), 'trophees'); return T
def trophee(S, g):
    global CR; CR = CR if CR is not None else crane(); h = np.random.default_rng(g); t = h.random()
    if t < .86: P, F = CR; n = len(P); S.plus(P*1.55, F[:, [0, 1, 2, 2]], np.stack([np.clip(.5+.25*fbm(P, 9, g), 0, 1), np.clip(.50+(-P[:, 1])*2.4, .30, 1), np.full(n, h.random()), np.zeros(n)], 1), 2); ramure(S, 1, g*2+1, moignon=t < .06); ramure(S, -1, g*2+2, moignon=.06 < t < .12); clou(S, (0, -.25, -.09), .046, 1, .9)
    else: s = 1 if t < .93 else -1; ramure(S, s, g*2+1); clou(S, (s*.13, -.13, .11), .046, 1, .9); clou(S, (s*.34, -.23, .33), .040, 1, .9)
def heurtoir():
    """Iron stag that holds the ring. Origin at the top of the ring, where it hangs."""
    global CR; CR = CR if CR is not None else crane(); T = Tas(); P, F = CR; n = len(P); e = 2.3
    for i, (r, z) in enumerate(((.62, .0), (.50, -.05))): w = np.linspace(0, 2*np.pi, 14, endpoint=False); V = np.r_[[[0, z-.03, .32]], np.stack([np.cos(w)*r*(1+.05*np.cos(w*7)), np.full(14, z), .32+np.sin(w)*r*1.12], 1), np.stack([np.cos(w)*r*1.04, np.full(14, .12), .32+np.sin(w)*r*1.16], 1)]; T.plus(V, [[0, 1+j, 1+(j+1) % 14, 0] for j in range(14)]+[[1+j, 15+j, 15+(j+1) % 14, 1+(j+1) % 14] for j in range(14)], np.stack([np.r_[.45, np.full(14, .85), np.full(14, .3)], np.r_[.5, np.full(14, .8), np.full(14, .3)], np.full(29, .2*i), np.zeros(29)], 1), 1)
    for a in np.linspace(0, 2*np.pi, 7)[:-1]: clou(T, (np.cos(a)*.53, -.03, .32+np.sin(a)*.60), .05, 1)
    T.plus(P*[e, e*1.1, e]+[0, -.07, .62], F[:, [0, 1, 2, 2]], np.stack([np.clip(.55+.3*fbm(P, 7), 0, 1), np.clip(.45+(-P[:, 1])*2.4, .3, 1), np.full(n, .4), np.zeros(n)], 1), 1)
    for s in (-1, 1): tube(T, np.array([(.10, -.08, .70), (.38, -.18, .78), (.62, -.30, 1.02), (.58, -.42, 1.36)])*[s, 1, 1], [.105, .092, .066, .010], 8, 10, 1, g=s); tube(T, np.array([(.42, -.20, .82), (.58, -.42, .86), (.64, -.50, 1.06)])*[s, 1, 1], [.068, .048, .008], 6, 6, 1, g=s+2)
    R = .72; w = np.linspace(0, 2*np.pi, 37); X = np.stack([np.sin(w)*R, -.36+.10*(1-np.cos(w))*.5, -R+np.cos(w)*R], 1); tube(T, X, [.092]*37, 10, 48, 1, ao=[.8, 1, .8], cretes=.03); C = T.C[-1]; C[:, 0] = np.clip(.62+.25*fbm(T.P[-1], 4), 0, 1); return T

# ------------------------------------------------------------------ into Blender
MATS = ('Pierre', 'Chene', 'Fer', 'Os')
def objet(nom, T, mats, o=(0, 0, 0)):
    P = np.concatenate(T.P)-np.array(o); F = np.concatenate(T.F); C = np.concatenate(T.C); M = np.concatenate(T.M); me = bpy.data.meshes.new(nom); me.from_pydata(P.tolist(), [], [list(dict.fromkeys(f)) for f in F.tolist()]); me.polygons.foreach_set('material_index', M.astype(int)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    c = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); c.data.foreach_set('color_srgb', np.clip(C, 0, 1).ravel()); me.update()
    U = np.concatenate(T.U); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); me.uv_layers.new(name='UV').data.foreach_set('uv', U[li].ravel()); me.calc_loop_triangles(); t = me.loop_triangles; k = len(t); a = np.empty(k); q = np.empty(3*k); v = np.empty(3*k, int); t.foreach_get('area', a); t.foreach_get('normal', q); t.foreach_get('vertices', v); q = q.reshape(-1, 3)*(a*a)[:, None]; v = v.reshape(-1, 3); N = np.zeros((len(P), 3))
    for i in range(3): np.add.at(N, v[:, i], q)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20); me.normals_split_custom_set_from_vertices(N.tolist())                 # a cut stone has flat faces: its big faces win over its edges
    for m in mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    ob = bpy.data.objects.new(nom, me); ob.location = o; bpy.context.collection.objects.link(ob); me.calc_loop_triangles(); print(f'{nom:12s} {len(me.loop_triangles):7d} triangles, {np.round(P.min(0), 2)} a {np.round(P.max(0), 2)}'); return ob
def modele():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(); objet('Cadre', cadre(), MATS[:1])
    for s, n in ((-1, 'Vantail_G'), (1, 'Vantail_D')): objet(n, vantail(s), MATS[1:], (s*A, BOIS+.1, 0))                       # origin on the hinges: they can turn
    objet('Heurtoir', heurtoir(), (MATS[1], MATS[2])).location = (0, BOIS-.16, ANNEAU+.72)
    for g in (0, 1): objet(f'Rempart_{"AB"[g]}', rempart(g), MATS[:1]).location.x = 20+14*g
    for g in range(3): objet(f'Pilier_{"ABC"[g]}', pilier(g), MATS[:1]).location = (-24-4*g, -6, 0)
    T = Tas(); fond(T, -.5, .5, 0, 1, 0); objet('Fond', T, MATS[:1])                                                     # one metre of black. The levels of detail of Unity drop the backing of the big meshes, and the mist shows between the stones: this one has none
    objet('Donjon', donjon(), MATS[:1]); os.makedirs(TR, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=TR+'/porte.blend')
APPOINT = np.array([-.26, -.74, .62]); APPOINT /= np.linalg.norm(APPOINT)                                                                    # fill light of the game: from the left, in front, above. Same in Porte.cs
LUNE = np.array([-np.sin(np.radians(21))*.941, np.cos(np.radians(21))*.941, .339])                                                         # towards the moon: behind, 21 degrees to the left, 19.8 up. Same in Porte.cs
def cuire():
    """Light that reaches each vertex: sky seen within 2.5 m (G), how much of the fill light the rest hides (A), and for the walls, which throw no shadow in the game, whether the moon gets there (u)."""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector; h = np.random.default_rng(1); D = bpy.data.objects
    for noms in (('Cadre', 'Vantail_G', 'Vantail_D', 'Heurtoir'), ('Rempart_A',), ('Rempart_B',), ('Pilier_A',), ('Pilier_B',), ('Pilier_C',), ('Donjon',)):
        V, F, n = [], [], 0
        for x in noms: me = D[x].data; o = D[x].location; V += [v.co+o for v in me.vertices]; F += [[i+n for i in p.vertices] for p in me.polygons]; n = len(V)
        for a, b in {'C': ((-60, -9.72), (9.72, 60)), 'R': ((-60, -6), (6, 60))}.get(noms[0][0], ()): V += [Vector((x, .1, z)) for x, z in ((a, 0), (b, 0), (b, 9.4), (a, 9.4))]; F.append([n, n+1, n+2, n+3]); n += 4      # the wall goes on: without it the moon leaks round the end
        arbre = BVHTree.FromPolygons(V, F)
        for x in noms:
            me = D[x].data; o = D[x].location; k = len(me.vertices); N = np.empty(3*k); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3); R = h.normal(size=(k, 14, 3)); R /= np.linalg.norm(R, axis=2, keepdims=True); R = R+N[:, None]*1.05; R /= np.linalg.norm(R, axis=2, keepdims=True); S = APPOINT+h.normal(size=(k, 8, 3))*.075; jet = arbre.ray_cast; c = me.color_attributes['Col']; C = np.empty(4*k); c.data.foreach_get('color_srgb', C); C = C.reshape(-1, 4)
            for i, v in enumerate(me.vertices):
                p = v.co+o+Vector(N[i])*.02; C[i, 1] *= .25+.75*sum(jet(p, d, 2.5)[0] is None for d in R[i].tolist())/14; C[i, 3] = sum(jet(p, d, 7)[0] is None for d in S[i].tolist())/8 if N[i]@APPOINT > -.1 else 0
            if noms[0] in ('Cadre', 'Rempart_A', 'Rempart_B') and x[0] in 'CR':
                M = LUNE+h.normal(size=(k, 6, 3))*.03; m = np.array([sum(jet(v.co+o+Vector(N[i])*.02, d, 30)[0] is None for d in M[i].tolist())/6 if N[i]@LUNE > -.1 else 0 for i, v in enumerate(me.vertices)])
                li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); me.uv_layers[0].data.foreach_set('uv', np.stack([m[li], 0*m[li]], 1).ravel())
            elif x[0] in 'PD': me.uv_layers[0].data.foreach_set('uv', np.tile([1., 0], len(me.loops)))
            C[C[:, 1] == 0, 3] = 0; c.data.foreach_set('color_srgb', C.ravel()); print('cuit', x, C.mean(0).round(2))
    bpy.ops.wm.save_as_mainfile(filepath=TR+'/porte.blend')
def texture():
    """Grain of the oak out of the scanned planks (Poly Haven, wood_trunk_wall, CC0): slope (RG), how light (B), roughness (A). Same packing as T_Colosse_Grain."""
    def lire(n): i = bpy.data.images.load(ICI+'/../../ecorce_concept/v2/ref/tex/wood_trunk_wall_'+n+'.jpg'); i.colorspace_settings.name = 'Non-Color'; w, h_ = i.size; a = np.empty(w*h_*4, np.float32); i.pixels.foreach_get(a); return a.reshape(h_, w, 4)[..., :3]
    c = lire('diffuse').mean(2); n = lire('nor_gl'); f = np.fft.rfft2(c); y, x = np.fft.fftfreq(c.shape[0])[:, None]*c.shape[0], np.fft.rfftfreq(c.shape[1])[None]*c.shape[1]; c = np.fft.irfft2(f*(1-np.exp(-(x*x+y*y)/(2*5.**2))), c.shape); b = np.clip(.5+c*2.4, 0, 1); o = np.stack([n[..., 0], n[..., 1], b, np.clip(.62+c*.9, 0, 1)], 2).astype(np.float32)
    i = bpy.data.images.new('T', c.shape[1], c.shape[0], alpha=True, is_data=True); i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(o.ravel()); i.filepath_raw = DEPOT+'/Assets/Orc/Textures/T_Porte_Grain.png'; i.file_format = 'PNG'; i.save(); print('texture', o.mean((0, 1)))
def fbx():
    """One file for the game. Blender writes the folder of the source in it: wiped, the repository is public."""
    f = DEPOT+'/Assets/Orc/Modele/Porte.fbx'; bpy.ops.wm.open_mainfile(filepath=TR+'/porte.blend')
    for o in bpy.data.objects:
        if o.name.startswith(('Rempart', 'Pilier')): o.location = (0, 0, 0)
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, colors_type='SRGB', prioritize_active_color=True, add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
    b = open(f, 'rb').read()
    for x in {os.path.abspath(TR+'/porte.blend').encode(), (TR+'/porte.blend').encode(), os.path.expanduser('~').encode()}: b = b.replace(x, b'/'+b'_'*(len(x)-1))
    open(f, 'wb').write(b); print('FBX', len(b)//1024, 'Ko', os.path.expanduser('~').encode() in b)
if __name__ == '__main__':
    quoi = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['modele']
    if 'modele' in quoi: modele()
    if 'cuire' in quoi: cuire()
    if 'fbx' in quoi: fbx()
    if 'texture' in quoi: texture()
