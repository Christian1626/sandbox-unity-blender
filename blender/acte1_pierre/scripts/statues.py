"""The stone guards of the avenue. Blender 5.2, windowless:
  Blender -b --python statues.py -- A|B|C [h=.0035] [apercu]
A real body (Blender Studio, CC0, sources/homme.blend, see extraire.py) is posed, dressed with plates that follow its muscles, then with cloth that really falls (cloth solver), and everything becomes one block of stone: worn, chipped, broken.
Built at the size of a man, 1.69 m, facing -y, his left at +x; the game wants 6.2 m. Joints first, in the pose of the source."""
import bpy, os, sys, json, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); TR = ICI+'/../travail'
from champ import *
from mathutils.kdtree import KDTree
OS = {'bassin': (None, (0, .02, .90), (0, .025, 1.0)), 'taille': ('bassin', (0, .025, 1.0), (0, .03, 1.13)), 'torse': ('taille', (0, .03, 1.13), (0, .02, 1.42)), 'cou': ('torse', (0, .02, 1.42), (0, -.02, 1.50)), 'tete': ('cou', (0, -.02, 1.50), (0, -.03, 1.68))}
for n, s in (('G', 1), ('D', -1)):                                                              # G: his left, +x
    m = lambda x, y, z: (s*x, y, z); OS |= {'clav_'+n: ('torse', m(.02, 0, 1.38), m(.175, .03, 1.335)), 'bras_'+n: ('clav_'+n, m(.175, .03, 1.335), m(.285, .02, 1.06)), 'avant_'+n: ('bras_'+n, m(.285, .02, 1.06), m(.375, -.055, .845)), 'main_'+n: ('avant_'+n, m(.375, -.055, .845), m(.42, -.10, .72)), 'cuisse_'+n: ('bassin', m(.095, .0, .87), m(.128, .0, .475)), 'jambe_'+n: ('cuisse_'+n, m(.128, .0, .475), m(.175, .055, .085)), 'pied_'+n: ('jambe_'+n, m(.175, .055, .085), m(.215, -.10, .02))}
NOMS = list(OS); T0 = {n: A(*OS[n][1]) for n in OS}; T1 = {n: A(*OS[n][2]) for n in OS}; TRONC = ('bassin', 'taille', 'torse')

def corps():
    """Vertices of the source, its quads, and how much each bone holds them (heat weights on the cage, spread to the fine mesh). Kept in travail/corps.npz."""
    f = TR+'/corps.npz'
    if not os.path.exists(f):
        with bpy.data.libraries.load(ICI+'/../sources/homme.blend') as (a, b): b.objects = ['HOMME_cage', 'HOMME_fin']
        for o in b.objects: bpy.context.collection.objects.link(o)
        D = bpy.data.objects; c, fi = D['HOMME_cage'], D['HOMME_fin']; lire = lambda o: np.array([v.co for v in o.data.vertices]); C, V = lire(c), lire(fi); mx = (C[:, 0].min()+C[:, 0].max())/2; C[:, 0] -= mx; V[:, 0] -= mx; c.data.vertices.foreach_set('co', C.ravel())
        ar = bpy.data.objects.new('ar', bpy.data.armatures.new('ar')); bpy.context.collection.objects.link(ar); bpy.context.view_layer.objects.active = ar; bpy.ops.object.mode_set(mode='EDIT')
        for n, (p, a, b) in OS.items(): e = ar.data.edit_bones.new(n); e.head, e.tail = a, b; e.parent = ar.data.edit_bones[p] if p else None
        bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); ar.select_set(True); bpy.ops.object.parent_set(type='ARMATURE_AUTO'); W = np.zeros((len(C), len(NOMS)), np.float32); gi = {g.index: NOMS.index(g.name) for g in c.vertex_groups}
        for i, v in enumerate(c.data.vertices):
            for g in v.groups: W[i, gi[g.group]] = g.weight
        k = KDTree(len(C)); [k.insert(p, i) for i, p in enumerate(C)]; k.balance(); X = np.zeros((len(V), len(NOMS)), np.float32)
        for i, p in enumerate(V):
            for _, j, d in k.find_n(p, 4): X[i] += W[j]/(d+1e-4)
        X /= np.maximum(X.sum(1, keepdims=True), 1e-9); print('poids nuls', (X.sum(1) < .5).sum()); np.savez(f, V=V, F=np.array([p.vertices[:] for p in fi.data.polygons]), W=X)
        for o in (c, fi, ar): bpy.data.objects.remove(o)
    d = np.load(f); return d['V'], d['F'], d['W']

# ------------------------------------------------------------------ pose
def aligner(a, b):
    a, b = unit(a), unit(b); v = np.cross(a, b); c = a@b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+K+K@K/(1+c+1e-9)
def membre(P, haut, bas, bout, cible, pole):
    """Two bones that reach for a point; pole: where the elbow or the knee turns."""
    a, r = P[haut][1], P[haut][0]; l1, l2 = np.linalg.norm(T1[haut]-T0[haut]), np.linalg.norm(T1[bas]-T0[bas]); d = A(*cible)-a; L = min(np.linalg.norm(d), (l1+l2)*.995); u = unit(d); q = A(*pole); q = unit(q-u*(q@u)); x = (l1*l1-l2*l2+L*L)/(2*L); y = np.sqrt(max(l1*l1-x*x, 0)); e = a+u*x+q*y; f = a+u*L
    R1 = aligner(r@(T1[haut]-T0[haut]), e-a)@r; R2 = aligner(R1@(T1[bas]-T0[bas]), f-e)@R1; P[haut] = (R1, a); P[bas] = (R2, e); P[bout] = (R2, f); return e, f
def pose(p):
    """World rotation and place of each bone. p: bone -> angles (x, y, z) around the axes of the world, 'depl': where the hips go, 'pied_G': (x, y, yaw), 'main_G': (point, pole)."""
    P = {}
    for n, (pa, _, _) in OS.items():
        r, o = (np.eye(3), T0[n]+A(*p.get('depl', (0, 0, 0)))) if pa is None else P[pa]; o = o if pa is None else o+r@(T0[n]-T0[pa]); a = p.get(n, ())
        if n.startswith('bras'): o = o+r@A(np.sign(T0[n][0])*p.get('carrure', .018), 0, .006)
        P[n] = (euler(*a)@r if len(a) == 3 and not isinstance(a[0], tuple) and not n.startswith(('pied', 'main')) else r, o)
        if n.startswith('main') and a: c = n[-1]; membre(P, 'bras_'+c, 'avant_'+c, n, *a[:2])
        if n.startswith('pied') and a: c = n[-1]; membre(P, 'cuisse_'+c, 'jambe_'+c, n, (a[0], a[1], T0[n][2]), (np.sin(np.radians(a[2]))*1., -1, 0)); P[n] = (rot(2, a[2]), P[n][1])
    return P
def poser(P, V, W):
    r = np.zeros_like(V)
    for i, n in enumerate(NOMS):
        k = W[:, i] > 1e-4
        if k.any(): R, o = P[n]; r[k] += W[k, i:i+1]*((V[k]-T0[n])*(p_ech if n == 'tete' else 1)@R.T+o)
    return r
p_ech = .97                                                                                     # a colossus has a smaller head

# ------------------------------------------------------------------ armour, in the pose of the source
class Repos:
    """The body at rest as a field, its smoothed twin for the plates, and the tools to cut shells out of them."""
    def __init__(s, h):
        s.V, s.F, s.W = corps(); s.g = g = Grille((-.50, -.27, -.03), (.50, .22, 1.86), h); f = TR+f'/repos_{h}.npz'
        if not os.path.exists(f): d = g.de(s.V, s.F, int(np.ceil(.095/h))); np.savez(f, d=d, l=g.flou(d, .012), l2=g.flou(d, .022))
        z = np.load(f); s.d, s.l, s.l2 = z['d'], z['l'], z['l2']; s.kd = KDTree(len(s.V[::9])); [s.kd.insert(p, i) for i, p in enumerate(s.V[::9])]; s.kd.balance(); s.pieces = []
    def vue(s, lo, hi): r = object.__new__(Repos); r.__dict__.update(s.__dict__); r.g, c = s.g.coupe(lo, hi); r.d, r.l, r.l2 = s.d[c], s.l[c], s.l2[c]; return r
    def cote(s, c, *b): lo, hi = b; return s.vue((lo[0], lo[1], lo[2]), (hi[0], hi[1], hi[2])) if c == 'G' else s.vue((-hi[0], lo[1], lo[2]), (-lo[0], hi[1], hi[2]))
    def plus(s, nom, d, os_=None, lisse=0):
        """os_: a bone, a tuple of bones among which the weights of the skin are shared, or None for the skin's own."""
        P, Q = s.g.maille(d)
        if len(P) == 0: print('vide', nom); return
        s.pieces.append((nom, P, np.vstack([Q[:, :3], Q[:, [0, 2, 3]]]), s.poids(P, os_)))
    def poids(s, P, os_=None):
        if isinstance(os_, str): W = np.zeros((len(P), len(NOMS)), np.float32); W[:, NOMS.index(os_)] = 1; return W
        i = np.array([s.kd.find(p)[1] for p in P])*9; W = s.W[i].copy()
        if isinstance(os_, dict): W[:] = [os_.get(n, 0) for n in NOMS]
        elif os_: W[:, [k for k, n in enumerate(NOMS) if n not in os_]] = 0; W[W.sum(1) < 1e-3, NOMS.index(os_[-1])] = 1
        return W/W.sum(1, keepdims=True)
    def membre(s, n): c = 1 if n[-1] == 'G' else -1; d, t = s.g.segment(T0[n], T1[n]); return c, d, t

def cuirasse(r, embleme=True, lames=3, bas=.985):
    g = r.g; X, Y, Z = g.X, g.Y, g.Z; t = [.090-g.segment(T0['bras_'+c]+A(0, 0, .015), T1['bras_'+c]+A(0, 0, -.2))[0] for c in 'GD']; cou = .078-g.segment((0, .005, 1.36), (0, -.02, 1.56))[0]; reg = np.maximum(np.maximum(t[0], t[1]), np.maximum(cou, bas-Z)); zl = bas+.040*lames
    off = np.where(Z < zl, .016+.013*(1-np.mod((Z-bas)/.040, 1)), .019)+.004*pas(.02, .0, np.abs(X))*(Y > 0)*(Z > zl)
    if embleme:                                                                                  # the broken Moon, cut between the shoulder blades
        q = np.sqrt(X**2+(Z-1.265)**2); trait = np.minimum(np.abs(q-.074), np.abs(q-.060)); w = .5*np.sin((Z-1.2)*95)*.014+.010*np.sin((Z-1.2)*39+1); f = np.where(q < .066, np.abs(X-w), 1.); off = off-.0075*pas(.0065, .003, np.minimum(trait, f))*(Y > 0)
    off = off+.007*pas(.012, .008, np.abs(reg+.013)); r.plus('cuirasse', np.maximum(r.l-off, reg), TRONC)
def col(r, ampleur=1., g_=3):
    """Heavy cloth rolled around the neck."""
    g = r.g; e = g.ellipse((0, .012, 1.415), (.150*ampleur, .118*ampleur, .070)); d, _ = g.segment((0, .01, 1.30), (0, -.02, 1.60)); b = g.bruit(.09, g_, 2); th = np.arctan2(g.X, g.Y); f = np.sin((d+.35*g.Z)/.0105+b*3.2+1.1*np.sin(th*2+g_)); r.plus('col', doux(np.maximum(r.l2-.034-.010*f, e), np.maximum(r.l2-.050-.010*f, g.ellipse((0, .02, 1.405), (.115, .10, .042))), .01), {'torse': .75, 'cou': .25})
def epauliere(r, c, n=4, gros=1., bord=True):
    """Four plates that slide under each other, from the top of the shoulder to the middle of the arm."""
    g = r.g; s, d, t = r.membre('bras_'+c); S = T0['bras_'+c]; dehors = g.plan(S+A(-s*.075, 0, -.02), (-s, 0, -.42)); L = .296; pa = {'bras_'+c: .62, 'clav_'+c: .38}
    dome = np.maximum(np.maximum(doux(r.l2-.034*gros, g.ellipse(S+A(-s*.004, .004, .012), A(.098, .106, .092)*gros), .02), dehors), g.plan(S+A(s*.06, 0, -.035), (s*.40, 0, -1))); q = g.plan(S+A(s*.06, 0, -.035), (s*.40, 0, -1)); dome = np.minimum(dome, np.maximum(np.maximum(doux(r.l2-.034*gros, g.ellipse(S+A(-s*.004, .004, .012), A(.098, .106, .092)*gros), .02)-.008, dehors), np.abs(q+.007)-.007)); crete = np.maximum(np.maximum(g.ellipse(S+A(-s*.004, .004, .012), A(.112, .116, .106)*gros), np.abs(g.Y-S[1]-.004)-.010), np.maximum(dehors+.03, q+.02)); r.plus('dome', np.minimum(dome, crete), {'bras_'+c: .5, 'clav_'+c: .5})
    for i in range(n-1):
        a, b = .10+i*.145, .10+i*.145+.20; tl = (t-a)/(b-a); reg = np.maximum(np.maximum(a-t, t-b)*L, g.plan(S+A(-s*.030, 0, 0), (-s, 0, -.25))); off = (.040-.0055*i)*gros+.012*tl+.006*pas(.86, .93, tl); r.plus('lame', np.maximum(r.l2-off, reg), {'bras_'+c: 1.})
def bras(r, c, plaque=True):
    g = r.g; s, d, t = r.membre('bras_'+c); E = T1['bras_'+c]
    if plaque: r.plus('arriere', np.maximum(np.maximum(r.l-.013-.005*pas(.03, .015, np.abs(t-.86)), (np.maximum(.4-t, t-.90))*.296), d-.078), ('bras_'+c,))
    e = g.ellipse(E+A(s*.004, .012, 0), (.056, .060, .058)); r.plus('coude', np.minimum(np.maximum(e, g.plan(E+A(0, -.02, 0), (0, -1, 0))), np.maximum(g.ellipse(E+A(s*.030, .018, .002), (.022, .066, .062)), -1+0*g.X)), {'bras_'+c: .5, 'avant_'+c: .5})
def canon(r, c):
    """Forearm: a tube of plate that opens towards the elbow, two raised bands, a ridge."""
    g = r.g; s, d, t = r.membre('avant_'+c); off = .013+.016*pas(.40, .08, t)+.006*(pas(.035, .02, np.abs(t-.13))+pas(.035, .02, np.abs(t-.93))+pas(.03, .015, np.abs(t-.55))); r.plus('canon', np.maximum(np.maximum(r.l-off, np.maximum(.08-t, t-.98)*.24), d-.10), ('avant_'+c,))
def ceinture(r, z=.985, pend=0):
    g = r.g; z = z+.010*np.sin(np.arctan2(g.X, g.Y)*1.+.8); b = np.abs(g.Z-z); reg = np.maximum(b-.036, np.abs(g.X)-.26); r.plus('ceinture', np.maximum(r.l2-.046-.006*pas(.022, .029, b), reg), ('bassin', 'taille')); r.plus('boucle', g.boite((0, -.134, .985), (.040, .026, .046), r=.012), 'bassin')
    if pend: V, F = tubes([(pend, .115, .985), (pend+.012, .150, .93), (pend+.004, .150, .84), (pend+.016, .152, .74)], [.015, .014, .012, .016], 8, 14); V[:, 1] = .148+(V[:, 1]-.148)*.45; r.pieces.append(('pan', V, F, r.poids(V, ('bassin',))))
def tassettes(r, plan, lames=3):
    """Plates hung from the belt. plan: (angle from the back, half width in degrees, length)."""
    g = r.g; th = np.degrees(np.arctan2(g.X, g.Y-.0)); e = np.sqrt((g.X/.172)**2+((g.Y+.012)/.142)**2); rr = .155*(e-1)
    for a, l, L in plan:
        w = np.abs((th-a+180) % 360-180)-l; u = (.972-g.Z)/L; b = np.mod(u*lames, 1); coin = np.maximum(u-1+.10*pas(-l*.6, 0, w), -u)*L; off = .010+.105*np.clip(u, 0, 1)**.9+.010*b+.005*pas(.80, .90, b); d = np.maximum(np.maximum(np.maximum(rr-off, off-.022-rr), coin), w*.0032*(1+.6*np.clip(u, 0, 1))); r.plus('tassette', d, 'bassin')
def jambes(r0, sangles=True):
    for c in 'GD':
        r = r0.cote(c, (-.03, -.24, -.03), (.34, .18, .96)); g = r.g; s, d, t = r.membre('jambe_'+c); K = T0['jambe_'+c]; sd, dc, tc = r.membre('cuisse_'+c); b = g.bruit(.05, 8+s, 2, (1.6, 1.6, .55))
        r.plus('chausse', np.maximum(np.maximum(r.l-.022-.011*b, np.maximum(-.1-tc, tc-1)*.4), dc-.16), ('cuisse_'+c, 'jambe_'+c, 'bassin'))
        reg = np.maximum(np.maximum(.10-t, t-.97)*.40, d-.14); av = np.degrees(np.abs((np.arctan2(g.X-K[0]-(T1['jambe_'+c]-K)[0]*t, -(g.Y-K[1]-(T1['jambe_'+c]-K)[1]*t)))))
        off = .021+.013*pas(26, 0, av)+.007*(pas(.045, .03, np.abs(t-.13))+pas(.045, .03, np.abs(t-.95)))
        if sangles: off = off+.007*sum(pas(.032, .022, np.abs(t-k)) for k in (.36, .66))*pas(80, 95, av)
        r.plus('greve', np.maximum(r.l-off, reg), ('jambe_'+c,))
        G = K+A(0, -.030, .008); ge = np.minimum(np.maximum(g.ellipse(G, (.074, .060, .076)), g.plan(K+A(0, .012, 0), (0, 1, 0))), np.maximum(g.ellipse(K+A(s*.064, -.004, .008), (.020, .062, .064)), -1+0*g.X)); ge = np.minimum(ge, np.maximum(g.ellipse(G, (.080, .071, .080)), np.abs(g.X-G[0])-.007)); r.plus('genou', ge, {'cuisse_'+c: .45, 'jambe_'+c: .55})
        F = T0['pied_'+c]; u = (F[1]+.02-g.Y)/.16; dents = .006*(1-np.mod(u*4.2, 1))*(u > 0); p, _ = g.segment((F[0]-s*.004, F[1]+.012, .046), (F[0]+s*.030, F[1]-.135, .020)); r.plus('soleret', np.maximum(np.maximum(doux(r.l2-.020-dents, p-.046-dents, .02), np.maximum(g.Z-.140, -.004-g.Z)), np.abs(g.X-F[0]-s*.02)-.115), ('pied_'+c,))
def manche(r, c, t1=.55, g_=2):
    """Short sleeve of heavy cloth under the shoulder plates."""
    g = r.g; s, d, t = r.membre('bras_'+c); b = g.bruit(.045, g_, 2, (.6, .6, 2.2)); r.plus('manche', np.maximum(np.maximum(r.l-.024-.012*b-.010*np.clip(t, 0, 1), np.maximum(-.25-t, t-t1-.05*g.bruit(.05, g_+1))*.296), g.plan(T0['bras_'+c]-A(s*.05, 0, 0), (-s, 0, 0))), ('bras_'+c, 'clav_'+c))

def tete_nue(r): pass
def casque(r, quoi):
    """couronne: open helm with a broken crown; barbute: closed, comb and long neck guard; cimier: open, with a crest from brow to nape."""
    g = r.g; X, Y, Z = g.X, g.Y, g.Z; h = np.maximum(r.l2, 1.44-Z); C = A(0, -.045, 1.585); th = np.degrees(np.arctan2(X, Y-C[1])); av = 180-np.abs(th); bord = 1.592-.075*pas(60, 110, av)+.0*Z; reg = bord-Z; ep = .021
    if quoi == 'barbute': bord = 1.592-.13*pas(16, 40, av); reg = bord-Z; ep = .024
    bol = np.maximum(h-ep, reg); ourlet = np.maximum(h-ep-.008, np.abs(reg+.009)-.009); d = np.minimum(bol, ourlet); G = []
    for i in range(4):                                                                           # neck guard, plates that open downwards
        a = 1.530-.024*i; w = 74-7*i; tl = (a-Z)/.034; G.append(np.maximum(np.maximum(h-ep-.004-.011*i-.010*np.clip(tl, 0, 1), ep-.012+.011*i-h), np.maximum(np.maximum(-tl, tl-1)*.034, (np.abs(th)-w)*.0016)))
    d = np.minimum(d, np.minimum.reduce(G)); joues = np.maximum(np.maximum(h-ep-.002, ep-.016-h), np.maximum(np.maximum(1.49-Z+.0009*(av-40), Z-1.60), np.maximum(34-av, av-100)*.0016))
    if quoi != 'barbute': d = np.minimum(d, joues)
    if quoi == 'couronne':
        k = np.random.default_rng(4)
        for i in range(11):
            a = np.radians(i*360/11+8); q = A(np.sin(a)*.112, C[1]+.0+np.cos(a)*.132, 1.612); H = (.105, .10, .045, .11, .095, .035, .10, .105, .06, .11, .10)[i]; R = rot(2, -np.degrees(a)); x = (X-q[0])*R[0, 0]+(Y-q[1])*R[1, 0]; y = (X-q[0])*R[0, 1]+(Y-q[1])*R[1, 1]-.10*(Z-q[2]); u = (Z-q[2])/.118; d = np.minimum(d, np.maximum(np.maximum(np.abs(x)-.026*(1-u)-.002, np.abs(y)-.011*(1-.5*u)), np.maximum(q[2]-.02-Z, Z-q[2]-H)))
        d = np.minimum(d, np.maximum(h-ep-.012, np.abs(Z-1.612)-.017))
    if quoi in ('barbute', 'cimier'):
        H = .020 if quoi == 'barbute' else .050; e = g.ellipse((0, C[1]+.012, 1.575), (.5, .150+H, .128+H)); la = .009 if quoi == 'barbute' else .015; stries = 0 if quoi == 'barbute' else .0028*np.sin(np.degrees(np.arctan2(Y-C[1], Z-1.55))*.95); d = np.minimum(d, np.maximum(np.maximum(e-stries, np.abs(X)-la-stries), np.maximum(np.where(Y < C[1], 1.60, 1.50)-Z, -1 if quoi == 'barbute' else .006-np.abs(np.arctan2(Y-C[1], Z-1.55)-1.05)*.12+.10*0)))
    if quoi == 'barbute': f = np.maximum(np.abs(Z-1.565-.02*np.abs(X)/.06)-.007, np.abs(X)-.062); f = np.minimum(f, np.maximum(np.abs(X)-.0065, np.abs(Z-1.50)-.055)); d = np.maximum(d, -np.maximum(np.maximum(f, Y+.06), -1+0*X)); d = np.minimum(d, np.maximum(r.d-.004, 1.45-Z))
    r.plus('casque', d, 'tete')

# ------------------------------------------------------------------ hands, cloth
def poing(H, vient, a, r=.026):
    """Gauntlet closed around the point H of a shaft of direction a; vient: from the elbow. Meshes, and where the wrist goes."""
    a = unit(A(*a)); w = A(*vient); w = unit(w-a*(w@a)); l = np.cross(a, w); K = lambda x, y, z: A(*H)+w*x+l*y+a*z; M = []; R = r+.012
    for i, z in enumerate((-.036, -.012, .012, .035)): e = (.92, 1., .98, .88)[i]; M.append(tubes([K(-.034*e, R+.012, z), K(.004, (R+.016)*e, z), K(R*1.05*e, R*.62, z), K(R*1.08*e, -R*.35, z), K(R*.45, -R*1.02, z), K(-.006, -R*.9, z)], [.0145, .0155, .014, .0135, .0125, .011], 10, 20))
    M.append(tubes([K(-.050, -.004, .034), K(-.022, -R-.004, .040), K(.012, -R-.010, .030), K(.034, -R*.7, .016)], [.019, .018, .015, .011], 10, 14)); M.append(tubes([K(-.105, 0, 0), K(-.070, .004, 0), K(-.036, .018, 0), K(-.012, .030, 0)], [.034, .038, .043, .034], 14, 14)); M.append(tubes([K(-.120, 0, 0), K(-.095, 0, 0), K(-.075, 0, 0)], [.050, .043, .038], 14, 8))
    return M, K(-.085, 0, 0)
def normales(V, F): a = V[F[:, 1]]-V[F[:, 0]]; b = V[F[:, -1]]-V[F[:, 0]]; n = np.cross(a, b); N = np.zeros_like(V); [np.add.at(N, F[:, i], n) for i in range(F.shape[1])]; return unit(N)
def epaissir(V, F, ep, N=None):
    """Closed solid out of an open sheet of quads."""
    N = normales(V, F) if N is None else N; n = len(V); e = np.vstack([F[:, [i, (i+1) % 4]] for i in range(4)]); k = np.sort(e, 1); _, i, c = np.unique(k, axis=0, return_index=True, return_counts=True); b = e[i[c == 1]]; ep = np.asarray(ep, float).reshape(-1, 1) if np.ndim(ep) else ep
    return np.vstack([V+N*ep/2, V-N*ep/2]), np.vstack([F, F[:, ::-1]+n, np.stack([b[:, 1], b[:, 0], b[:, 0]+n, b[:, 1]+n], 1)])
def tomber(G, tour, fixe, obstacle, images=70, vent=(0, 0, 0), raideur=8, masse=.35, amorti=4., tirer=None):
    """Lets a sheet G[u, v] fall on the body with the cloth solver of Blender. tour: closed along u. fixe: mask of what holds. Returns G."""
    nu, nv = G.shape[:2]; sc = bpy.context.scene; i = np.arange(nu*nv).reshape(nu, nv); j = np.roll(i, -1, 0) if tour else i[1:]; i = i if tour else i[:-1]; F = np.stack([i[:, :-1], j[:, :-1], j[:, 1:], i[:, 1:]], -1).reshape(-1, 4); me = bpy.data.meshes.new('t'); me.from_pydata(G.reshape(-1, 3).tolist(), [], F.tolist()); o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o); vg = o.vertex_groups.new(name='f'); vg.add(np.where(fixe.ravel())[0].tolist(), 1, 'REPLACE')
    oV, oF = obstacle; mo = bpy.data.meshes.new('o'); mo.from_pydata(oV.tolist(), [], oF.tolist()); ob = bpy.data.objects.new('o', mo); bpy.context.collection.objects.link(ob); q = ob.modifiers.new('d', 'DECIMATE'); q.ratio = min(1, 26000/max(len(oF), 1)); bpy.context.view_layer.update(); m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.clear(); ob.data = m2; ob.modifiers.new('c', 'COLLISION'); ob.collision.thickness_outer = .010; ob.collision.cloth_friction = 12
    c = o.modifiers.new('c', 'CLOTH'); s = c.settings; s.quality = 10; s.mass = masse; s.tension_stiffness = s.compression_stiffness = 25; s.shear_stiffness = 8; s.bending_stiffness = raideur; s.tension_damping = s.compression_damping = 10; s.air_damping = amorti; s.vertex_group_mass = 'f'; c.collision_settings.distance_min = .010; c.collision_settings.collision_quality = 3; c.collision_settings.use_self_collision = False; e = None
    if any(vent): e = bpy.data.objects.new('v', None); bpy.context.collection.objects.link(e); bpy.context.view_layer.objects.active = e; e.select_set(True); bpy.ops.object.forcefield_toggle() if not e.field or e.field.type == 'NONE' else None; e.field.type = 'WIND'; e.field.strength = float(np.linalg.norm(vent)); e.field.noise = 2.2; from mathutils import Vector; e.rotation_euler = Vector(vent).to_track_quat('Z', 'Y').to_euler()
    c.point_cache.frame_start = 1; c.point_cache.frame_end = images; sc.frame_start, sc.frame_end = 1, images
    for f in range(1, images+1): sc.frame_set(f)
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); r = np.empty(3*nu*nv); ev.data.vertices.foreach_get('co', r)
    for x in (o, ob, e):
        if x: bpy.data.objects.remove(x)
    sc.frame_set(1); return r.reshape(nu, nv, 3)
def raffiner(G, k, tour):
    """Same sheet, k times finer, by smooth curves both ways."""
    def un(G, ferme):
        n = len(G); Q = np.concatenate([G[-1:], G, G[:2]]) if ferme else np.concatenate([2*G[:1]-G[1:2], G, 2*G[-1:]-G[-2:-1]]); s = np.arange(n*k if ferme else (n-1)*k+1)/k; i = np.minimum(s.astype(int), n-1 if ferme else n-2); f = (s-i)[:, None, None]; a, b, c, d = Q[i], Q[i+1], Q[i+2], Q[np.minimum(i+3, len(Q)-1)]; return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
    return un(un(G, tour).transpose(1, 0, 2), False).transpose(1, 0, 2)
def lambeaux(n, g, dents, prof, fin):
    """Torn hem: how far each thread goes, 0..1."""
    k = np.random.default_rng(g); u = np.linspace(0, 1, n); L = np.ones(n)-fin*np.abs(np.interp(u*26, np.arange(27), k.normal(size=27)))*.5-fin*.35*np.abs(np.interp(u*90, np.arange(91), k.normal(size=91)))
    for _ in range(dents): c, w, p = k.random(), k.uniform(.008, .03), k.uniform(.4, 1)*prof; L = np.minimum(L, 1-p*np.clip(1-np.abs(u-c)/w, 0, 1)**.7)
    return L
def drap(G, L, tour, ep, relief=None):
    """Sheet to solid; L: length of each thread; relief(u, v): height carved on it."""
    nu, nv = G.shape[:2]; i = np.arange(nu*nv).reshape(nu, nv); j = np.roll(i, -1, 0) if tour else i[1:]; i0 = i if tour else i[:-1]; F = np.stack([i0[:, :-1], j[:, :-1], j[:, 1:], i0[:, 1:]], -1); v = (np.arange(nv-1)+.5)/(nv-1); m = v[None] < (L if tour else np.minimum(L[1:], L[:-1]))[:, None]; V = G.reshape(-1, 3); N = normales(V, F.reshape(-1, 4)); F = F[m]; k = np.unique(F); r = -np.ones(len(V), int); r[k] = np.arange(len(k)); F = r[F]; V, N = V[k], N[k]
    if relief is not None: V = V+N*relief.ravel()[k][:, None]
    e = np.full(len(V), ep) if np.ndim(ep) == 0 else ep.ravel()[k]; return epaissir(V, F, e, N)

# ------------------------------------------------------------------ the three guards
def union(g, M, d=None, k=.004):
    d = np.full(g.n, g.h*10, np.float32) if d is None else d
    for V, F in M: l, c = g.coupe(V.min(0)-.04, V.max(0)+.04); d[c] = doux(d[c], l.de(V, F), k)
    return d
def jupe(P, haut, bas, plis, ampleur, g_, obstacle, images=60, rx=.168, ry=.138, nu=168, nv=44):
    R, o = P['bassin']; th = np.linspace(0, 2*np.pi, nu, endpoint=False); v = np.linspace(0, 1, nv); L = haut-bas; k = np.random.default_rng(g_); ph = np.cumsum(k.uniform(.75, 1.25, plis)); ph = np.interp(th, np.r_[0, ph]/ph[-1]*2*np.pi, np.arange(plis+1)*2*np.pi); r = 1+(ampleur*v[None])+(.05+.16*v[None])*np.cos(ph)[:, None]
    G = np.stack([np.sin(th)[:, None]*rx*r, np.cos(th)[:, None]*ry*r-.008, haut-v[None]*L*(1-.02*np.cos(ph)[:, None])], -1); G = (G-T0['bassin'])@R.T+o; f = np.zeros((nu, nv), bool); f[:, 0] = f[:, 1] = True; return tomber(G, True, f, obstacle, images)
def cape(haut, L, plis, ampleur, g_, obstacle, images=80, vent=(0, 0, 0), nu=150, nv=100, recul=.30, tient=.06):
    """haut: points of the edge that is held, from his left to his right."""
    H = raffiner(np.array(haut, float)[:, None].repeat(2, 1), 24, False)[:, 0]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]; u = np.linspace(0, 1, nu); H = np.stack([np.interp(u*s[-1], s, H[:, i]) for i in range(3)], 1); v = np.linspace(0, 1, nv); k = np.random.default_rng(g_); ph = np.cumsum(k.uniform(.7, 1.3, plis)); ph = np.interp(u, np.r_[0, ph]/ph[-1], np.arange(plis+1)*2*np.pi)
    c = H.mean(0); d = H-c; d[:, 2] = 0; G = H[:, None]+v[None, :, None]*L*np.array([0, recul, -1])+(d*ampleur)[:, None]*v[None, :, None]; G[..., 1] += .045*np.sin(ph)[:, None]*(.25+.75*v)*np.minimum(1, v*6); f = np.zeros((nu, nv), bool); f[:, 0] = True; f[:, v < tient] = True; f[:, 1:] &= False if tient == 0 else True; return tomber(G, False, f, obstacle, images, vent)
ECAILLE = .030
def ecailles(nu, nv, tour_, long_):
    """Rows of overlapping scales over a sheet tour_ metres wide and long_ metres long."""
    u, v = np.meshgrid(np.arange(nu)/nu*round(tour_/ECAILLE), np.arange(nv)/nv*round(long_/(ECAILLE*.8)), indexing='ij'); r = np.floor(v); x = np.mod(u+.5*np.mod(r, 2), 1)-.5; y = v-r; bord = np.sqrt((x/.56)**2+(np.maximum(y-.35, 0)/.62)**2); return .0075*(.25+.75*y)*pas(1.06, .86, bord)-.002
def user(g, d, graine, force=1., eclats=.007):
    """Centuries of rain: edges eaten, chips, faces not quite even. Returns the field and how sharp each place was."""
    conv = np.clip(g.flou(d, .010)-d, -.01, .01); n = g.bruit(.085, graine, 3); m = g.bruit(.028, graine+1, 2); d = d+np.clip(conv, 0, 1)*pas(-.15, .55, n)*1.5*force+.0014*m*force+eclats*force*pas(.46, .80, n+.35*m)*pas(.0006, .003, conv); return d, conv
RECETTES = {
 # way side: his left. A: carries the halberd that leans over the way, the other fist on the hip, whole cloak
 'A': dict(pose=dict(depl=(.022, .0, -.012), bassin=(0, 3.5, -4), taille=(0, -4, 2), torse=(-3, -4.5, 4), cou=(4, 2, 6), tete=(5, 1, 10), pied_G=(.165, .0, 24), pied_D=(-.115, .045, -16)), hampe=((-.02, -.235, 0), 30, 1.17), hanche=True, casque='couronne'),
 'B': dict(pose=dict(depl=(-.012, 0, -.006), bassin=(0, -2, 3), taille=(0, 2, -1), torse=(3, 2, -3), cou=(6, 0, 4), tete=(9, 0, 6), pied_G=(.135, .02, 15), pied_D=(-.150, -.015, -20)), epee=True, casque='barbute'),
 'C': dict(pose=dict(depl=(-.024, 0, -.012), bassin=(0, -4, 5), taille=(0, 4.5, -3), torse=(-2, 5, -7), cou=(3, -2, -5), tete=(4, -2, -14), pied_G=(.125, .06, 14), pied_D=(-.165, -.035, -26)), casque='cimier')}
def statue(q, h):
    k = RECETTES[q]; r = Repos(h); g = r.g; po = dict(k['pose']); mains = []
    # hands first: the arms reach for them
    if 'hampe' in k: base, a, l = k['hampe']; u = A(np.sin(np.radians(a)), 0, np.cos(np.radians(a))); H = A(*base)+u*l; m, w = poing(H, (.55, -.45, -.35), u); mains += m; po['main_G'] = (w, (.25, .75, -.7))
    if k.get('hanche'): m, w = poing((-.205, -.055, .985), (.62, -.35, -.62), (.45, .80, .25), .012); mains += m; po['main_D'] = (w, (-1., .55, .1))
    if 'epee' in k:
        for c, z, s in (('G', 1.045, 1), ('D', .975, -1)): m, w = poing((.0, -.275, z), (-.52*s, -.62, -.40), (0, .06, 1), .022); mains += m; po['main_'+c] = (w, (s*1., .55, -.25))
    if q == 'C': m, w = poing((.262, -.02, .80), (.10, -.18, -1), (.15, 1, .05), .014); mains += m; po['main_G'] = (w, (.6, .9, .1)); m, w = poing((-.30, -.24, 1.235), (.1, -.75, .5), (.12, -.05, 1), .022); mains += m; po['main_D'] = (w, (-.75, .35, -.8))
    P = pose(po)
    # skin: hands are cut off, the gauntlets take their place
    nu = r.d.copy()
    for c in 'GD': s = 1 if c == 'G' else -1; nu = np.maximum(nu, -np.maximum(g.plan(T0['main_'+c], T0['main_'+c]-T1['main_'+c]), .22-s*g.X))
    r.plus('peau', nu); tr = r.vue((-.36, -.26, .60), (.36, .20, 1.56)); cuirasse(tr, q != 'A', 3 if q != 'C' else 4); ceinture(tr, pend=.05 if q == 'C' else 0); jambes(r); casque(r.vue((-.17, -.27, 1.40), (.17, .20, 1.82)), k['casque'])
    bc = lambda c: r.cote(c, (.03, -.24, .74), (.46, .20, 1.50)); tr = r.vue((-.36, -.26, .60), (.36, .20, 1.56))
    if q == 'A': col(tr, 1.08, 3); [epauliere(bc(c), c, 4) for c in 'GD']; [manche(bc(c), c, .72, i+2) for i, c in enumerate('GD')]; [bras(bc(c), c, False) for c in 'GD']; [canon(bc(c), c) for c in 'GD']; tassettes(tr, ((62, 19, .27), (-62, 19, .27), (100, 17, .25), (-100, 17, .25), (140, 17, .26), (-140, 17, .26)))
    if q == 'B': col(tr, .92, 5); [epauliere(bc(c), c, 4, 1.08) for c in 'GD']; [bras(bc(c), c) for c in 'GD']; [canon(bc(c), c) for c in 'GD']; tassettes(tr, ((20, 17, .20), (-20, 17, .20), (60, 19, .25), (-60, 19, .25), (98, 17, .27), (-98, 17, .27), (140, 18, .27), (-140, 18, .27)))
    if q == 'C': epauliere(bc('D'), 'D', 4, 1.1); epauliere(bc('G'), 'G', 2, .92); canon(bc('G'), 'G'); canon(bc('D'), 'D'); tassettes(tr, tuple((a, 11.5, L) for a, L in zip(range(-168, 180, 24), (.24, .30, .28, .33, .27, .31, .34, .26, .33, .30, .25, .32, .28, .31, .27))), 2)
    M = [(poser(P, V, W), F) for _, V, F, W in r.pieces]+mains; J = {n: P[n][1] for n in NOMS}; tout = np.vstack([V for V, _ in M]); G = Grille(tout.min(0)-.06-A(.16, 0, .03), tout.max(0)+.06+A(.16, .34, 0), h); G.J = J; G.P = P; d = union(G, M); obst = G.maille(d); ca = None
    # cloth
    if q == 'A':
        S = jupe(P, .975, .50, 15, .62, 3, obst); S = raffiner(S, 4, True); n = S.shape[:2]; ju = union(G, [drap(S, lambeaux(n[0], 11, 9, .30, .10), True, .020)]); obst = G.maille(np.minimum(d, ju)); g1, d1 = J['bras_G'], J['bras_D']; C = cape([g1+A(.030, -.085, .070), g1+A(.010, .0, .118), g1+A(-.060, .085, .095), A(0, .125, 1.445)+J['bassin']-T0['bassin'], d1+A(.060, .085, .095), d1+A(-.010, .0, .118), d1+A(-.030, -.085, .070)], 1.24, 13, .55, 7, obst, vent=(.6, 1.5, 0)); C = raffiner(C, 3, False); n = C.shape[:2]; ca = union(G, [drap(C, lambeaux(n[0], 5, 9, .30, .08), False, .026)])
    if q == 'B':
        S = jupe(P, .975, .47, 9, .50, 4, obst, nu=150); S = raffiner(S, 5, True); n = S.shape[:2]; ju = union(G, [drap(S, lambeaux(n[0], 21, 5, .22, .05), True, .020, ecailles(*n, 1.35, .52))])
    if q == 'C':
        S = jupe(P, .975, .56, 17, .66, 5, obst); S = raffiner(S, 4, True); n = S.shape[:2]; ju = union(G, [drap(S, lambeaux(n[0], 31, 8, .35, .12), True, .020)]); obst = G.maille(np.minimum(d, ju)); g1 = J['bras_D']; C = cape([g1+A(-.045, -.100, .060), g1+A(-.045, -.020, .125), g1+A(.02, .075, .115), g1+A(.12, .110, .075), J['torse']+A(.085, .135, .175)], .92, 9, .75, 9, obst, vent=(-.8, 1.2, 0), nu=110, nv=80); C = raffiner(C, 4, False); n = C.shape[:2]; ca = union(G, [drap(C, lambeaux(n[0], 8, 7, .40, .12), False, .025)])
    return G, d, ju, ca

SOCLE = .055
def morceaux(q, G, d, jupe_, cape_):
    """The whole field cut where stone breaks: head, arm, and for C the trunk and the legs. A missing piece leaves a real break."""
    J, P = G.J, G.P; n = .013*G.bruit(.075, 3, 2)+.004*G.bruit(.02, 4); r = {}; cou = J['cou']*.12+J['tete']*.88; haut = unit(P['cou'][0]@A(0, -.25, 1)); C = J['tete']+haut*.10
    tete = np.maximum(-(G.plan(cou, haut)+n), np.sqrt((G.X-C[0])**2+(G.Y-C[1])**2+(G.Z-C[2])**2)-.215); r['Tete'] = np.maximum(d, tete); d = np.maximum(d, -tete-.0015)
    if q == 'A': e, w = J['avant_G'], J['main_G']; a = J['bras_G']; f = w+(w-e)*.6; D = np.minimum(G.segment(a+(e-a)*.6, e)[0], G.segment(e, f)[0])-.125; br = np.maximum(-(G.plan(a+(e-a)*.66, e-a)+n*1.3), D); r['Bras'] = np.maximum(d, br); d = np.maximum(d, -br-.0015)
    tout = doux(d, jupe_, .003)
    if q == 'C': c = J['bassin']+A(0, 0, .075); bas = np.maximum(G.plan(c, (.10, -.06, 1))+n*1.4, np.sqrt((G.X-c[0])**2+(G.Y-c[1])**2)-.235-.25*np.maximum(c[2]-G.Z, 0)); r['Bas'] = np.maximum(tout, bas); r['Haut'] = doux(np.maximum(tout, -bas-.0015), cape_, .003)
    else: r['Corps'] = tout if cape_ is None else doux(tout, cape_, .003)
    # the slab he was carved with
    b = np.maximum(G.boite((0, -.02, -SOCLE/2-.004), (.27, .235, SOCLE/2), r=.012)+.012*G.bruit(.05, 6, 2)*pas(.0, -.06, G.Z), -1.); k = 'Bas' if q == 'C' else 'Corps'; r[k] = doux(r[k], b, .012); return r
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:]; q = a[0]; h = float(next((x[2:] for x in a if x.startswith('h=')), .0035)); bpy.context.preferences.edit.use_global_undo = False
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    G, d, ju, ca = statue(q, h); d = user(G, d, ord(q))[0]; ju = user(G, ju, ord(q)+4, .30, .004)[0]; ca = ca if ca is None else user(G, ca, ord(q)+8, .30, .004)[0]; R = morceaux(q, G, d, ju, ca); s = {}
    tout = np.minimum.reduce(list(R.values())); net = G.flou(tout, .010)-tout
    for n, x in R.items(): P, Q = G.maille(x); s |= {n+'_P': P, n+'_Q': Q, n+'_U': np.clip(.5+G.lire(net, P)*60, 0, 1)}; print('STATUE', q, n, len(Q), P.min(0).round(3), P.max(0).round(3)); me = bpy.data.meshes.new(n); me.from_pydata(P.tolist(), [], Q.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(Q), bool)); bpy.context.collection.objects.link(bpy.data.objects.new(n, me))
    np.savez(TR+f'/{q}_brut.npz', main=np.array(G.J['main_G']), **s); bpy.ops.wm.save_as_mainfile(filepath=TR+f'/{q}_brut.blend')
