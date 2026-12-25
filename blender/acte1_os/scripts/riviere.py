"""Riviere : un lit a sec en S, plein de bois de cerf tombes. Blender 5.2, sans fenetre :
  Blender -b --python riviere.py -- modele [cuire] [fbx]        Frame and vertex data: see outils.py. The antlers are really dropped one after the other on what already lies there."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
from riviere_formes import bois_tombe, FORMES
from ossuaire import roc, eclat
CAP = -28; LIBRE = 4.5; LIT = 4.; MATS = ('Bois', 'Terre', 'Bloc', 'Lit')
def axe(z): z = np.asarray(z, float); return np.where(np.abs(z) < 28, 6*np.sin(2*np.pi*z/56)*np.cos(np.pi*z/56)**2, 0.)                   # same formula in the contract and in Acte1_Riviere.cs
_Z = np.linspace(-44, 44, 881); _X = axe(_Z)
def rive(x, z):
    """Metres to the axis, right side above zero, and where along it."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); s = x.shape; p = np.stack([x.ravel(), z.ravel()], 1); D = np.full(len(p), 1e9); I = np.zeros(len(p), int)
    for a in range(0, len(_Z), 40): d = (p[:, :1]-_X[a:a+40])**2+(p[:, 1:]-_Z[a:a+40])**2; i = d.argmin(1); m = d[np.arange(len(p)), i]; k = m < D; D[k] = m[k]; I[k] = i[k]+a
    z0 = _Z[I]; return (np.sqrt(D)*np.where(p[:, 0] >= axe(z0), 1, -1)).reshape(s), z0.reshape(s)
def au_crane(x, z):
    """Metres to the skull of the ossuary, which lies across the start of the right bank (from its place in the table: 14 degrees and (-8.3, 53.6) apart)."""
    a, b = np.array([7.6, -24.8]), np.array([17.6, -18.]); e = b-a; x, z = np.asarray(x, float), np.asarray(z, float); t = np.clip(((x-a[0])*e[0]+(z-a[1])*e[1])/(e@e), 0, 1); return np.hypot(x-a[0]-t*e[0], z-a[1]-t*e[1])
def amas(x, z, d): q = au_crane(x, z); return lis(q, 1.2, 3.2), 1.25*np.exp(-((q-3.)/1.5)**2)*lis(np.abs(d), 4.5, 6.4)                # the bank gives way to it, and the antlers pile up against it
def talus(d, z0, bosse=0.):
    """How high the antlers are piled: to the waist along both sides, over his head in the outer bends, nothing at both ends."""
    ext = np.clip(np.sign(d)*axe(z0)/3.9, 0, 1); a = np.abs(d)+bosse*.9; bout = 1-lis(np.abs(z0)+bosse*3, 17, 29); return (1.10+1.45*ext**1.3)*lis(a, 4.35, 6.9+.5*ext)*(1-.55*lis(a, 9, 13))*(.12+.88*bout)*(1+.30*bosse)
def terrain(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); p = np.stack([x, z, 0*x], -1).reshape(-1, 3); a, b, c = (fbm(p, e, g).reshape(x.shape) for e, g in ((.16, 1), (.62, 4), (1.7, 9))); d, z0 = rive(x, z); bout = 1-lis(np.abs(z)+a*4, 20, 33)
    k, tas = amas(x, z, d)
    return np.maximum(np.maximum(talus(d, z0, a)*k, tas)-.62, -.3)+k*(lis(np.abs(d)+a*1.5, 8.2, 11.5)*(1.15+.8*a)*(1-lis(np.abs(d), 15, 20)*1.3)+(.22*b+.10*c)*lis(np.abs(d), 6, 9))*bout-.12-lis(np.abs(d), 17, 21)*1.2
class Lit:
    """What already lies there, seen from above."""
    P = .11
    def __init__(s): s.x, s.z = np.arange(-19, 19.01, s.P), np.arange(-37, 37.01, s.P); X, Z = np.meshgrid(s.x, s.z, indexing='ij'); s.H = np.maximum(terrain(X, Z), 0); a = fbm(np.stack([X, Z, 0*X], -1).reshape(-1, 3), .16, 1).reshape(X.shape); s.d, z0 = rive(X, Z); k, tas = amas(X, Z, s.d); s.V = np.maximum(np.maximum(talus(s.d, z0, a), 0)*k, tas)
    def ici(s, q): return np.clip(((q[..., 0]+19)/s.P).round().astype(int), 0, len(s.x)-1), np.clip(((q[..., 1]+37)/s.P).round().astype(int), 0, len(s.z)-1)
    def lacher(s, Q, r, x, z, enf=.72):
        """Q: points of the antler round its own place, r: their thickness. Height at which it comes to rest: most of it on the others, a few points among them."""
        i = s.ici(Q[:, :2]+[x, z]); y = np.quantile(s.H[i]+r*.6-Q[:, 2], enf); np.maximum.at(s.H, i, np.minimum(y+Q[:, 2]+r, s.H[i]+.5)); return y
def crane_petit(h):
    d = np.load(DEPOT_CRANE); T = Tas(); P = (d['P']-[.01, -.30, 1.74])*2.1; plusSDF(T, P, d['F'], 2, h.random(), .3); return T
DEPOT_CRANE = ICI+'/../../porte_ramures/travail/crane.npz'
def jeter(T, L, h, x, z, e, fin, i=None, plat=.22, enf=.72, age=0., forme=None, haut=.62, aplati=1.):
    S = bois_tombe(h, (5 if h.random() < .05 else h.integers(5)) if i is None else i, fin) if forme is None else forme; d, z0 = rive(x, z); fil = np.arctan2(float(axe(z0+.5)-axe(z0-.5)), 1.); yaw = -fil+(h.normal()*.8 if h.random() < .55 else h.uniform(0, 2*np.pi))+(np.pi if h.random() < .5 else 0); R = rot(2, yaw)@rot(0, h.normal()*plat)@rot(1, h.normal()*plat*2.0+(np.pi if h.random() < .5 else 0)); S.P = [p*[1, 1, aplati] for p in S.P]; Q = S.tout()*e; Q = Q-[0, Q[:, 1].mean(), 0]; Q = Q[::3]@R.T; H0 = L.H.copy() if haut else None; y = L.lacher(Q, np.full(len(Q), .02), x, z, enf)
    if haut:                                                                              # nothing over haut where one walks: those of the bed sink into the mud, those of the banks go elsewhere
        k = np.abs(rive(Q[:, 0]+x, Q[:, 1]+z)[0]) < 4.2; t = (Q[k, 2]+y).max() if k.any() else 0
        if t > haut:
            if plat > .1: L.H = H0; return None
            y -= t-haut
    c = (S.tout()[:, 1].mean())*e
    T.poser(S, R, np.array([x, z, y])-R@np.array([0, c, 0]), e, id=float(np.clip(h.normal(.52, .24), 0, 1)), age=age); return y
def modele():
    purger(); h = np.random.default_rng(5); objs = []; L = Lit(); BORD = np.arange(-28, 28.1, 8.); chunks = [Tas() for _ in range(len(BORD)+1)]; ch = lambda z: chunks[int(np.clip(np.searchsorted(BORD, z), 0, len(BORD)))]; n = [0, 0, 0]
    def place(lo, hi, zmax=30, essais=14, creux=True):
        """Where the heap is the lowest under what it should be, among a few tries."""
        z = h.uniform(-zmax, zmax, essais); d = h.uniform(lo, hi, essais)*h.choice([-1, 1], essais); t = np.arctan(np.gradient(axe(np.linspace(-44, 44, 881)), .1))[np.clip(((z+44)*10).astype(int), 0, 880)]; x = axe(z)+d*np.cos(t); z = z-d*np.sin(t); i = L.ici(np.stack([x, z], 1)); m = (L.V[i]-L.H[i]) if creux else 0*x; k = int(np.argmax(m)); return x[k], z[k], float(m[k]) if creux else 1.
    for _ in range(620):                                                                 # the banks: a first layer, plain, then the fine ones on top
        x, z, m = place(4.5, 10.5)
        if m < .15: continue
        jeter(ch(z), L, h, x, z, h.uniform(1.5, 2.5), 0, plat=.28, age=.2); n[0] += 1
    L.V = L.V+.22*(L.V > .15)
    for _ in range(245):
        x, z, m = place(4.3, 10.5)
        if m < .10: continue
        jeter(ch(z), L, h, x, z, h.uniform(1.7, 3.0), 1, plat=.30, enf=.66); n[1] += 1
    k = 0
    while k < 890:                                                                       # the bed: lying flat, to the ankle in the middle, to the calf along the banks; far beyond both ends, fewer and fewer
        z = h.uniform(-41, 41); d = h.uniform(-1, 1)*(5.2 if abs(z) < 24 else 8.); a = abs(d)/4.6; b = fbm(np.array([[z*.9, d, 3.]]), .35, 2)[0]
        if h.random() > (.62+.5*min(a, 1.))*np.clip(.9+.9*b, .3, 1.2)*(1-lis(abs(z), 24, 41)*.90): continue
        gros = h.random() < .06; jeter(ch(z), L, h, float(axe(z))+d, z, h.uniform(2.2, 3.1) if gros else h.uniform(1.05, 1.95), 0 if a < .9 or h.random() < .6 else 1, i=5 if gros else None, plat=.04, enf=.55, age=.12*a, haut=.26+.26*min(a, 1.)**2+.12*gros, aplati=.62); k += 1          # one in seventeen: a thick beam broken halfway
    for z, c in ((-15.5, -1), (-6.5, -1), (3.2, 1), (11.0, 1), (20.0, -1)): i = L.ici(np.array([[float(axe(z))+c*6.3, z]])); jeter(ch(z), L, h, float(axe(z))+c*6.3, z, 1., 1, forme=crane_petit(h), plat=.2, enf=.55)
    print('bois', n, k)
    for i, T in enumerate(chunks):
        if T.n: objs.append(objet(f'Bois_{i}', T, MATS))
    # heaps to break on the way: apart, each round its own place
    for i, (z, d) in enumerate(((-19, 1.2), (-11.5, -1.8), (-3.5, 1.4), (4.5, -1.2), (12, 1.9), (19.5, -.8))):
        T = Tas(); x0 = float(axe(z))+d
        for j in range(7): jeter(T, L, h, x0+h.normal()*.5, z+h.normal()*.5, h.uniform(.7, 1.2), 1, plat=.09, enf=.70, haut=.52)
        for j in range(3): S = eclat(h, h.uniform(.3, .6), .06); T.poser(S, rot(2, h.uniform(0, 6)), (x0+h.normal()*.8, z+h.normal()*.8, .02))
        T.P = [p-[x0, z, 0] for p in T.P]; objs.append(objet(f'Casse_{i}', T, MATS, Matrix.Translation((x0, z, 0))))
    T = Tas(); x, z = np.arange(-12.5, 12.51, .65), np.arange(-40, 40.01, .65); X, Z = np.meshgrid(x, z, indexing='ij'); X = X+h.uniform(-.12, .12, X.shape); Z = Z+h.uniform(-.12, .12, Z.shape); p = np.stack([X, Z, 0*X], -1).reshape(-1, 3); a, b = fbm(p, .16, 1).reshape(X.shape), fbm(p, .8, 6).reshape(X.shape); d, z0 = rive(X, Z); Y = np.maximum(terrain(X, Z), 0)*.9+np.maximum(talus(d, z0, a)*amas(X, Z, d)[0], amas(X, Z, d)[1])*.18+.10*lis(np.abs(d), 1.0, 3.6)+.22*b-.075-.4*lis(np.abs(Z)+a*4, 27, 39)-3.5*lis(np.abs(d)+a, 7.4, 9.6); m = len(z); k = (np.arange(len(x)-1)[:, None]*m+np.arange(m-1)).ravel(); F = np.stack([k, k+m, k+m+1, k+1], 1); F = F[(Y.ravel()[F] > -.03).any(1)]; u, inv = np.unique(F, return_inverse=True); P = np.stack([X.ravel(), Z.ravel(), Y.ravel()], 1)[u]
    T.plus(P, inv.reshape(-1, 4), np.stack([.02+.40*(1-lis(P[:, 2], .12, .45)), 1-.85*lis(P[:, 2], .12, .5), np.full(len(P), .4), np.ones(len(P))], 1), 3, P[:, :2]/LIT, np.zeros((len(P), 2))); objs.append(objet('Lit', T, MATS))
    T = Tas(); x, z = np.arange(-20, 20.01, .72), np.arange(-37, 37.01, .72); X, Z = np.meshgrid(x, z, indexing='ij'); X = X+h.uniform(-.15, .15, X.shape); Z = Z+h.uniform(-.15, .15, Z.shape); Y = terrain(X, Z); m = len(z); k = (np.arange(len(x)-1)[:, None]*m+np.arange(m-1)).ravel(); F = np.stack([k, k+m, k+m+1, k+1], 1); F = F[(Y.ravel()[F] > -.08).any(1)]; u, inv = np.unique(F, return_inverse=True); P = np.stack([X.ravel(), Z.ravel(), Y.ravel()], 1)[u]; T.plus(P, inv.reshape(-1, 4), np.stack([np.clip(.5+.4*fbm(P, .9, 3), 0, 1), np.ones(len(P)), np.clip(.5+.5*fbm(P, .25, 8), 0, 1), np.ones(len(P))], 1), 1)
    for c in (-1, 1):                                                                     # dark rocks that hold the banks, low enough for the camera to pass over them
        for z in np.arange(-30, 30.1, 1.7):
            for r, t0 in ((h.uniform(9.6, 11.2), 1.55), (h.uniform(12.2, 15.5), 2.0)):
                if h.random() < .22+.5*lis(abs(z), 22, 30): continue
                zz = z+h.normal()*.8; t = t0*h.uniform(.6, 1.2)*np.array([1.25, 1., .85])*(1-.45*lis(abs(zz), 20, 30)); x = float(axe(zz))+c*r; 
                if au_crane(x, zz) < 6: continue
                P, F = roc(h, t*[1.15, 1.1, 1.], 1, 5, .72); R = rot(2, h.uniform(0, 6.3))@rot(0, h.normal()*.2); P = P@R.T; y = float(terrain(x, zz)); top = min(y-t[2]*.12+P[:, 2].max(), 3.0); T.plus(P+[x, zz, top-P[:, 2].max()], F, np.stack([np.clip(.5+.25*fbm(P, 2, 4), 0, 1), np.ones(len(P)), np.full(len(P), h.random()), np.ones(len(P))], 1), 1, None, np.tile([0, 1.], (len(P), 1)))
    n = 0
    while n < 210:
        z = h.uniform(-36, 36); d = h.uniform(5, 16)*h.choice([-1, 1]); x = float(axe(z))+d; b = fbm(np.array([[x, z, 5.]]), .3, 7)[0]
        if h.random() > (.3+1.6*b) or (abs(d) < 9.2 and abs(z) < 24): continue
        touffe(T, h, x, z, max(float(terrain(x, z)), 0), h.uniform(.5, 1.05), 1, 9); n += 1
    Pt, Ft = T.tout(), np.concatenate(T.F); C, W, M = np.concatenate(T.C), np.concatenate(T.W), np.concatenate(T.M); zc = Pt[Ft].mean(1)[:, 1]
    for i, (a, b) in enumerate(((-99, -13), (-13, 0), (0, 13), (13, 99))): q = (zc >= a) & (zc < b); u, inv = np.unique(Ft[q], return_inverse=True); S = Tas(); S.P, S.F, S.C, S.M, S.U, S.W, S.n = [Pt[u]], [inv.reshape(-1, 4)], [C[u]], [M[q]], [np.zeros((len(u), 2))], [W[u]], len(u); objs.append(objet(f'Rives_{i}', S, MATS))
    ob = [[round(float(axe(z))+c*6.9, 2), round(float(z), 2), 2.2] for z in np.arange(-22, 22.1, 3) for c in (-1, 1)]
    print('TOTAL', sum(len(o.data.loop_triangles) for o in objs)); donnees('Riviere', obstacles=[v for o in ob for v in o], hauts=[]); bpy.ops.wm.save_as_mainfile(filepath=TR+'/riviere.blend')
def objets(): return [o for o in bpy.data.objects if o.type == 'MESH' and o.get('coins')]
if __name__ == '__main__':
    quoi = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['modele']
    if 'modele' in quoi: modele()
    if 'cuire' in quoi: bpy.ops.wm.open_mainfile(filepath=TR+'/riviere.blend'); cuire(objets(), portee=1.6, vider=('Bois_',), **lumieres(CAP)); print('TOTAL', sum(len(tris(o.data)) for o in objets())); bpy.ops.wm.save_as_mainfile(filepath=TR+'/riviere.blend')
    if 'fbx' in quoi: bpy.ops.wm.open_mainfile(filepath=TR+'/riviere.blend'); fbx('Riviere', objets())
