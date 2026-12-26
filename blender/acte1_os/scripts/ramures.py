"""Le lit de la riviere de bois : des milliers de bois de cerf, vraiment lachés l'un apres l'autre sur ce qui est deja la. Blender -b --python ramures.py -- [fbx | places] [voir]
Eight shapes at four levels of detail go to the game once (Acte1_Ramures.fbx); where each antler lies goes in Acte1_Ramures.bytes, twelve floats each: place (x, y, z of Unity), size, turn (x, y, z, w), tone, how high the heap is above the floor there, shape, unused."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
from riviere_formes import ramure
from riviere import axe, terrain, au_crane
ENTIERS = ((0, 1), (1, 1), (2, 1), (3, 1), (0, -1), (3, -1)); FORMES_ = ENTIERS+((4, 1), (5, -1)); M = .08;                  # which antler, seen in a mirror or not; the last two are broken
X0, Z0 = -14., -52.
# road beyond both ends of the river, in its frame: the ossuary behind, the field of the vanquished ahead (from the table of Acte1.cs)
_ZR, _XR = np.array([-64.7, -43.3, -34.4, -28, 28, 36.4, 57.2]), np.array([-7.6, -2.27, -.87, 0, 0, .3, 3.2])
def milieu(z): z = np.asarray(z, float); return np.where(np.abs(z) < 28, axe(z), np.interp(z, _ZR, _XR))
_z = np.linspace(-60, 60, 2401); _p = np.gradient(milieu(_z), _z); _k = np.cos(np.arctan(_p))
def ecart(x, z): return (x-milieu(z))*np.interp(z, _z, _k)                                                      # metres to the middle, right side above zero; close enough for a bed this soft
def sentier(z): return .50*np.sin(z*.21+.6)+.28*np.sin(z*.53+2.)                                          # the trail that feet have trodden wanders in the bed
def demi(z): return .58+.30*np.sin(z*.9+1)*np.sin(z*.37)                                             # half its width: here a ford, there a few antlers across
def debit(z): return lis(z, -52, -22)**1.9*(1-lis(z, 14, 52))**1.1                                            # how full the river is
def large(z): return np.interp(z, [-47, -36, -29, -16, 17, 30, 47], [4.6, 4.7, 6.2, 7.4, 7.4, 6.6, 8.5])     # half width of the bed
def plafond(d, z):
    """How high an antler may stick out: under the ankle on the trail, the ankle wherever he may walk, so that his feet are seen from the camera behind him; then the knee and the waist against the banks."""
    a = np.abs(d); return np.minimum(.23+.13*lis(a, 2.8, 4.5)+.94*lis(a, 4.5, 6.4), .12+.13*lis(np.abs(d-sentier(z)), demi(z), demi(z)+.7)+9*lis(a, 2.6, 4.))
class Lit:
    def __init__(s): x, z = np.arange(X0, -X0, M), np.arange(Z0, 52, M); X, Z = np.meshgrid(x, z, indexing='ij'); s.sol = np.where(np.abs(Z) < 31, np.maximum(terrain(X, Z), 0), 0); s.H = s.sol.copy(); s.n = np.zeros(X.shape, np.int16)
    def ici(s, x, z): return np.clip(((x-X0)/M).round().astype(int), 0, s.H.shape[0]-1), np.clip(((z-Z0)/M).round().astype(int), 0, s.H.shape[1]-1)
def formes():
    """The same antler at each level: same seed."""
    return [[ramure(np.random.default_rng(100+k), i, f, m) for f in range(4)] for k, (i, m) in enumerate(FORMES_)]
def quat(R):
    w = np.sqrt(max(0, 1+R[0, 0]+R[1, 1]+R[2, 2]))/2; x = np.copysign(np.sqrt(max(0, 1+R[0, 0]-R[1, 1]-R[2, 2]))/2, R[2, 1]-R[1, 2]); y = np.copysign(np.sqrt(max(0, 1-R[0, 0]+R[1, 1]-R[2, 2]))/2, R[0, 2]-R[2, 0]); z = np.copysign(np.sqrt(max(0, 1-R[0, 0]-R[1, 1]+R[2, 2]))/2, R[1, 0]-R[0, 1]); return x, y, z, w
def semer(F):
    h = np.random.default_rng(23); L = Lit(); Q = [f[2].tout() for f in F]; Q = [q-[0, .45, 0] for q in Q]; B = []; perdus = 0
    def couche(nb, taille, roule, penche, fond, ton, formes=range(6), borne=(0, 1), sur=0., passage=0., trop_=.10):
        """nb antlers, each as far as it can from those of its layer. roule: how far the horns are turned up (below zero) or down; penche: how far it tips; fond: share of its points above which it rests; ton: dark or pale; borne: where across the bed; sur: how much more it may stick out by the banks; passage: chance to lie on the trail; trop_: too high by more than that, it goes elsewhere."""
        nonlocal perdus; C = np.zeros((nb, 2)); n = 0
        for _ in range(nb):
            z = h.uniform(-50, 50, 12); d = h.uniform(-1, 1, 12)*large(z); a = np.abs(d)/large(z); x = milieu(z)+d/np.interp(z, _z, _k); pas = np.abs(d-sentier(z)) < demi(z)+.15; ok = (h.random(12) < debit(z)*5) & (a >= borne[0]) & (a <= borne[1]) & (au_crane(x, z) > 2.6) & (~pas | (h.random(12) < passage))
            if not ok.any(): perdus += 1; continue
            v = (np.hypot(x[:, None]-C[None, :n, 0], z[:, None]-C[None, :n, 1]).min(1) if n else np.ones(12))*np.sqrt(debit(z))*(.85+.3*lis(np.abs(d), 2.5, 5.5)); j = int(np.argmax(np.where(ok, v, -1))); x, z, d = x[j], z[j], d[j]; k = formes[h.integers(len(formes))]; e = h.uniform(*taille); mieux = None
            for essai in range(6):
                g = 1-essai*.17; R = rot(2, h.uniform(0, 2*np.pi))@rot(0, h.normal()*penche*g)@rot(1, h.uniform(*roule)*g); P = Q[k]*e@R.T; I = L.ici(P[:, 0]+x, P[:, 1]+z); y = np.quantile(L.H[I]+.02-P[:, 2], fond); dp = ecart(P[:, 0]+x, P[:, 1]+z); trop = (P[:, 2]+y-L.sol[I]-plafond(dp, P[:, 1]+z)-sur*lis(np.abs(dp), 4.8, 6.2)).max()
                if mieux is None or trop < mieux[0]: mieux = trop, R, P, I, y
                if trop < .02: break
            trop, R, P, I, y = mieux
            if trop > trop_: perdus += 1; continue
            y -= max(trop, 0); np.maximum.at(L.H, I, P[:, 2]+y); np.add.at(L.n, tuple(np.unique(np.stack(I), axis=1)), 1); C[n] = x, z; n += 1; B.append((np.array([x, z, y])-R@np.array([0, .45*e, 0]), e, R, k, np.clip(h.normal(*ton), 0, 1)))
    couche(2700, (.75, 1.15), (.20, .85), .08, .78, (.14, .10), range(8), passage=.12, trop_=.05)        # filling: dark, flat, its horns along the ground
    couche(560, (.40, .80), (.25, .85), .05, .75, (.34, .18), (4, 5, 6, 7), (0, .20), passage=1., trop_=.07)          # broken on the trail
    couche(1500, (.60, 1.05), (.45, .95), .04, .74, (.52, .16), range(8), (0, .62), passage=.22, trop_=.06)      # lying flat where he walks: the river stays full there, only lower
    couche(1500, (1.1, 1.65), (-.45, .50), .12, .80, (.76, .14), sur=.35, trop_=.09)                     # the ones that are seen, one by one
    couche(64, (1.75, 2.05), (-.95, -.30), .18, .82, (.82, .10), borne=(.76, .97), sur=.75, trop_=.2)            # a few huge ones by the banks
    B = [b for b in B if b[1] < 1.7 or np.abs(ecart(b[0][0], b[0][1])) > 4.5]                 # no huge one takes root where he walks
    H = L.H-L.sol; G = H.copy()                                                          # skin of the heap, smoothed: what is under it is dark
    for _ in range(3): G = sum(np.roll(np.roll(G, a, 0), b, 1) for a in (-3, 0, 3) for b in (-3, 0, 3))/9
    S = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]); D = np.zeros((len(B), 12), '<f4')
    for n, (o, e, R, k, t) in enumerate(B): c = o+R@np.array([0, .45*e, 0]); i = L.ici(c[0], c[1]); D[n] = (o[0], o[2], o[1], e, *quat(S@R@S), t, L.sol[i]+max(G[i], .05), k, 0)
    d = np.array([ecart(b[0][0], b[0][1]) for b in B]); z = np.array([b[0][1] for b in B]); m = np.abs(z) < 24; X, Z = np.meshgrid(np.arange(X0, -X0, M), np.arange(Z0, 52, M), indexing='ij'); dd = ecart(X, Z); mm = np.abs(Z) < 24
    print('bois', len(B), 'perdus', perdus, '| au metre carre', round(m.sum()/(48*14.8), 2)); [print(f'  de {a} a {b} m : couvert {(L.n[mm & (np.abs(dd) >= a) & (np.abs(dd) < b)] > 0).mean():.2f}, haut {np.quantile(H[mm & (np.abs(dd) >= a) & (np.abs(dd) < b)], (.5, .95, 1)).round(2)}') for a, b in ((0, 1), (1, 2.6), (2.6, 4.5), (4.5, 6.4), (6.4, 7.4))]
    # what must be true: nothing over the shin where he walks, and something he can see in every circle that stops him, up to the side he comes from
    assert L.H[(np.abs(dd) < 4.5) & (np.abs(Z) < 46)].max() < .40; J = json.load(open(DEPOT+'/Assets/Orc/Modele/Acte1_Riviere.json')); vus = [(L.H[(np.hypot(X-x, Z-z) < r) & (np.abs(dd) < 5.6)].max(), L.H[np.hypot(X-x, Z-z) < r].max()) for x, z, r in np.array(J['obstacles']).reshape(-1, 3)]; print('  cercles', len(vus), ': au bord, haut mini', round(min(v[0] for v in vus), 2), 'median', round(float(np.median([v[0] for v in vus])), 2), '; dedans mini', round(min(v[1] for v in vus), 2)); assert min(v[1] for v in vus) > .6; return D, B
if __name__ == '__main__':
    quoi = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    F = formes(); D, B = semer(F); print('triangles par niveau', [[t.tri() for t in f] for f in F])
    if 'voir' in quoi:                                                                    # laid over the banks, for voir.py
        bpy.ops.wm.open_mainfile(filepath=TR+'/riviere.blend'); L = [[objet(f'r{k}_{j}', t, ('Bois',)).data for j, t in enumerate(f)] for k, f in enumerate(F)]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name[:1] == 'r' and '_' in o.name]
        for o, e, R, k, _ in B: a = bpy.data.objects.new('b', L[k][1]); bpy.context.collection.objects.link(a); a.matrix_world = Matrix(np.r_[np.c_[R*e, o], [[0, 0, 0, 1]]].tolist())
        bpy.ops.wm.save_as_mainfile(filepath=TR+'/ramures_vue.blend')
    if 'fbx' in quoi or 'places' in quoi: D.tofile(DEPOT+'/Assets/Orc/Modele/Acte1_Ramures.bytes')
    if 'fbx' in quoi:
        purger(); fbx('Ramures', [objet(f'Ramure_{k}_{j}', t, ('Bois',), usure=.35) for k, f in enumerate(F) for j, t in enumerate(f)])
