"""Riviere : les rives sombres et le fond d'un lit a sec en S. Les bois de cerf qui le remplissent : ramures.py. Blender 5.2, sans fenetre :
  Blender -b --python riviere.py -- modele [cuire] [fbx]        Frame and vertex data: see outils.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
from ossuaire import roc
CAP = -28; LIT = 4.; MATS = ('Bois', 'Terre', 'Bloc', 'Lit')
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
def terrain(x, z):
    """Banks of dark earth on both sides of the bed, flat ground at both ends; they give way to the skull. Under zero, the floor of the game shows instead."""
    x, z = np.asarray(x, float), np.asarray(z, float); p = np.stack([x, z, 0*x], -1).reshape(-1, 3); a, b, c = (fbm(p, e, g).reshape(x.shape) for e, g in ((.16, 1), (.62, 4), (1.7, 9))); d, z0 = rive(x, z); d = np.abs(d); bout = 1-lis(np.abs(z)+a*4, 20, 33)
    return lis(au_crane(x, z), 1.2, 3.2)*(.85*lis(d+a*.6, 4.7, 7.2)+lis(d+a*1.4, 6.9, 9.9)*(1.25+.8*a)*(1-lis(d, 15, 20)*1.3)+(.22*b+.10*c)*lis(d, 5.6, 8.5))*bout-.12-lis(d, 17, 21)*1.2
def crane_petit(h):
    d = np.load(DEPOT_CRANE); T = Tas(); P = (d['P']-[.01, -.30, 1.74])*2.1; plusSDF(T, P, d['F'], 2, h.random(), .3); return T
DEPOT_CRANE = ICI+'/../../porte_ramures/travail/crane.npz'
def modele():
    purger(); h = np.random.default_rng(5); objs = []; T = Tas()
    for z, c in ((-15.5, -1), (-6.5, -1), (3.2, 1), (11.0, 1), (20.0, -1)): x = float(axe(z))+c*6.7; T.poser(crane_petit(h), rot(2, h.uniform(0, 6.3))@rot(1, h.normal()*.35), (x, z, float(terrain(x, z))+.42), 1.)          # skulls of the stags, on the heap
    objs.append(objet('Cranes', T, MATS))
    T = Tas(); x, z = np.arange(-12.5, 12.51, .65), np.arange(-40, 40.01, .65); X, Z = np.meshgrid(x, z, indexing='ij'); X = X+h.uniform(-.12, .12, X.shape); Z = Z+h.uniform(-.12, .12, Z.shape); p = np.stack([X, Z, 0*X], -1).reshape(-1, 3); a, b = fbm(p, .16, 1).reshape(X.shape), fbm(p, .8, 6).reshape(X.shape); d, z0 = rive(X, Z); Y = np.maximum(terrain(X, Z), 0)*.9+.10*lis(np.abs(d), 1.0, 3.6)+.22*b-.075-.4*lis(np.abs(Z)+a*4, 27, 39)-3.5*lis(np.abs(d)+a, 6.6, 8.6); m = len(z); k = (np.arange(len(x)-1)[:, None]*m+np.arange(m-1)).ravel(); F = np.stack([k, k+m, k+m+1, k+1], 1); F = F[(Y.ravel()[F] > -.03).any(1)]; u, inv = np.unique(F, return_inverse=True); P = np.stack([X.ravel(), Z.ravel(), Y.ravel()], 1)[u]
    T.plus(P, inv.reshape(-1, 4), np.stack([.02+.40*(1-lis(P[:, 2], .12, .45)), 1-.85*lis(P[:, 2], .12, .5), np.full(len(P), .4), np.ones(len(P))], 1), 3, P[:, :2]/LIT, np.zeros((len(P), 2))); objs.append(objet('Lit', T, MATS))
    T = Tas(); x, z = np.arange(-20, 20.01, .72), np.arange(-37, 37.01, .72); X, Z = np.meshgrid(x, z, indexing='ij'); X = X+h.uniform(-.15, .15, X.shape); Z = Z+h.uniform(-.15, .15, Z.shape); Y = terrain(X, Z); m = len(z); k = (np.arange(len(x)-1)[:, None]*m+np.arange(m-1)).ravel(); F = np.stack([k, k+m, k+m+1, k+1], 1); F = F[(Y.ravel()[F] > -.08).any(1)]; u, inv = np.unique(F, return_inverse=True); P = np.stack([X.ravel(), Z.ravel(), Y.ravel()], 1)[u]; T.plus(P, inv.reshape(-1, 4), np.stack([np.clip(.5+.4*fbm(P, .9, 3), 0, 1), np.ones(len(P)), np.clip(.5+.5*fbm(P, .25, 8), 0, 1), np.ones(len(P))], 1), 1)
    for c in (-1, 1):                                                                     # dark rocks that hold the banks, low enough for the camera to pass over them
        for z in np.arange(-30, 30.1, 1.7):
            for r, t0 in ((h.uniform(8.5, 9.6), 1.35), (h.uniform(11., 14.5), 2.1)):
                if h.random() < .22+.5*lis(abs(z), 22, 30): continue
                zz = z+h.normal()*.8; t = t0*h.uniform(.6, 1.2)*np.array([1.25, 1., .85])*(1-.45*lis(abs(zz), 20, 30)); x = float(axe(zz))+c*r; 
                if au_crane(x, zz) < 6: continue
                P, F = roc(h, t*[1.15, 1.1, 1.], 1, 5, .72); R = rot(2, h.uniform(0, 6.3))@rot(0, h.normal()*.2); P = P@R.T; y = float(terrain(x, zz)); top = min(y-t[2]*.12+P[:, 2].max(), 1.9 if r < 10 else 3.0); T.plus(P+[x, zz, top-P[:, 2].max()], F, np.stack([np.clip(.5+.25*fbm(P, 2, 4), 0, 1), np.ones(len(P)), np.full(len(P), h.random()), np.ones(len(P))], 1), 1, None, np.tile([0, 1.], (len(P), 1)))
    n = 0
    while n < 210:
        z = h.uniform(-36, 36); d = h.uniform(5, 16)*h.choice([-1, 1]); x = float(axe(z))+d; b = fbm(np.array([[x, z, 5.]]), .3, 7)[0]
        if h.random() > (.3+1.6*b) or (abs(d) < 7.2 and abs(z) < 24): continue
        touffe(T, h, x, z, max(float(terrain(x, z)), 0), h.uniform(.5, 1.05), 1, 9); n += 1
    Pt, Ft = T.tout(), np.concatenate(T.F); C, W, M = np.concatenate(T.C), np.concatenate(T.W), np.concatenate(T.M); zc = Pt[Ft].mean(1)[:, 1]
    for i, (a, b) in enumerate(((-99, -13), (-13, 0), (0, 13), (13, 99))): q = (zc >= a) & (zc < b); u, inv = np.unique(Ft[q], return_inverse=True); S = Tas(); S.P, S.F, S.C, S.M, S.U, S.W, S.n = [Pt[u]], [inv.reshape(-1, 4)], [C[u]], [M[q]], [np.zeros((len(u), 2))], [W[u]], len(u); objs.append(objet(f'Rives_{i}', S, MATS))
    ob = [[round(float(axe(z))+c*6.9, 2), round(float(z), 2), 2.2] for z in np.arange(-22, 22.1, 3) for c in (-1, 1)]
    print('TOTAL', sum(len(o.data.loop_triangles) for o in objs)); donnees('Riviere', obstacles=[v for o in ob for v in o], hauts=[]); bpy.ops.wm.save_as_mainfile(filepath=TR+'/riviere.blend')
def objets(): return [o for o in bpy.data.objects if o.type == 'MESH' and o.get('coins')]
if __name__ == '__main__':
    quoi = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['modele']
    if 'modele' in quoi: modele()
    if 'cuire' in quoi: bpy.ops.wm.open_mainfile(filepath=TR+'/riviere.blend'); cuire(objets(), portee=1.6, **lumieres(CAP)); print('TOTAL', sum(len(tris(o.data)) for o in objets())); bpy.ops.wm.save_as_mainfile(filepath=TR+'/riviere.blend')
    if 'fbx' in quoi: bpy.ops.wm.open_mainfile(filepath=TR+'/riviere.blend'); fbx('Riviere', objets())
