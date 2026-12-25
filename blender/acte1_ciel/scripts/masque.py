"""Textures du ciel de l'acte 1, tout par le calcul :  python masque.py <chateau.png> <dossier Textures>
T_Acte1_Chateau : R couverture, G lumiere de la pierre, B distance (0 la porte, 1 le fond).
T_Acte1_Fissure : la Lune vue de face, disque de rayon 1 dans un carre de cote 2.2. R distance au bord de la fente (0.5 = bord, plus = dedans, 0.08 de rayon par unite), GB glissement de l'eclat (0.5 = aucun, 0.2 de rayon par unite)."""
import sys, numpy as np; from PIL import Image, ImageFilter; from scipy import ndimage as nd
src, out = sys.argv[1:3]
a = np.asarray(Image.open(src)).astype(float)/255; b = np.asarray(Image.open(src.replace('.png', '_loin.png'))).astype(float)/255; c = a[..., 3]; plein = c > .02
i = nd.distance_transform_edt(~plein, return_indices=True)[1]; g = (a[..., 0]/np.maximum(c, .02))[i[0], i[1]]; z = (b[..., 0]/np.maximum(b[..., 3], .02))[i[0], i[1]]      # the colour runs past the edge: no pale line around the towers
H, W = c.shape; bas = np.arange(H)[:, None] > H*.80; haut = np.maximum.accumulate(np.where(bas, c, 0), 0); c = np.where(bas, np.maximum(c, haut), c)                                 # no hole at the foot of the hill
k = nd.label(c > .3)[0]; n = np.bincount(k.ravel()); n[0] = 0; c = np.where((k > 0) & (k != n.argmax()), 0, c); c = c*np.clip(np.minimum(np.arange(W), W-1-np.arange(W))/(W*.03), 0, 1)      # stones left alone in the air; the hill melts before the edge of the picture
g = np.clip((g-.04)/.62, 0, 1)**.8; z = np.clip((z-.20)/.72, 0, 1); Image.fromarray(np.uint8(np.stack([c, g, z], 2).clip(0, 1)*255+.5)).save(out+'/T_Acte1_Chateau.png', optimize=True)

h = np.random.default_rng(77); N = 1024; y, x = np.mgrid[N-1:-1:-1, 0:N]; X = (x+.5)/N*2.2-1.1; Y = (y+.5)/N*2.2-1.1; D = np.full((N, N), 9.)
def brise(P, r, n):
    """Midpoint breaking: straight pieces, sharp corners."""
    P = np.array(P, float)
    for k in range(n):
        d = P[1:]-P[:-1]; l = np.linalg.norm(d, axis=1, keepdims=True); m = (P[1:]+P[:-1])/2+np.c_[-d[:, 1:], d[:, :1]]*h.normal(size=(len(d), 1))*r; Q = np.empty((len(P)*2-1, 2)); Q[::2] = P; Q[1::2] = m; P = Q
    return P
def fente(P, w, n=4, r=.13):
    """Crack along these points, w: half width at each of them. It narrows and widens slowly: a river, not a string of beads."""
    global D
    Q = brise(P, r, n); u = np.linspace(0, len(P)-1, len(Q)); w = np.interp(u, np.arange(len(P)), w)*(1+.35*np.sin(u*5.3+len(P))*np.sin(u*2.1+1))
    for (p, q, u, v) in zip(Q[:-1], Q[1:], w[:-1], w[1:]): d = q-p; t = np.clip(((X-p[0])*d[0]+(Y-p[1])*d[1])/max(d@d, 1e-9), 0, 1); D = np.minimum(D, np.hypot(X-p[0]-t*d[0], Y-p[1]-t*d[1])-(u+(v-u)*t))
    return Q
# one long crack from the upper right edge to the foot of the disc; it forks like lightning, and its longest arm dies near the left edge
fente([(.70, .80), (.55, .52), (.33, .34), (.20, .08), (.05, -.10), (.13, -.36), (.06, -.62), (.22, -1.04)], [.020, .015, .015, .019, .021, .016, .013, .015])
fente([(.20, .08), (-.06, .22), (-.30, .16), (-.55, .32), (-.86, .26)], [.013, .011, .009, .007, .003]); fente([(.05, -.10), (-.20, -.27), (-.42, -.30), (-.60, -.55)], [.014, .011, .008, .003])
fente([(.13, -.36), (.38, -.42), (.56, -.60), (.72, -.62)], [.011, .009, .006, .003]); fente([(.33, .34), (.10, .55), (.08, .80)], [.010, .007, .003]); fente([(.33, .34), (.60, .20), (.80, .24)], [.010, .007, .003])
for P in ([(-.30, .16), (-.36, -.02), (-.56, -.10)], [(-.20, -.27), (-.14, -.52), (-.24, -.70)], [(.55, .52), (.74, .46), (.84, .32)], [(.60, .20), (.62, -.02), (.74, -.10)], [(-.55, .32), (-.50, .50)]): fente(P, [.007, .005, .003][:len(P)], 4, .16)
# slivers of the crust that have slipped a little: their picture is moved, their rim is one more thin crack
G = np.zeros((N, N, 2))
for P, d in (([(.20, .08), (.33, .34), (.60, .20), (.48, .02), (.34, .06)], (.022, -.018)), ([(.05, -.10), (.20, .08), (-.06, .22), (-.18, .02)], (-.020, .016)), ([(.05, -.12), (.13, -.36), (-.04, -.46), (-.18, -.28)], (-.016, -.022))):
    Q = brise(P+[P[0]], .10, 3); ded = np.zeros((N, N), bool)
    for p, q in zip(Q[:-1], Q[1:]): ded ^= ((p[1] > Y) != (q[1] > Y)) & (X < (q[0]-p[0])*(Y-p[1])/(q[1]-p[1]+1e-12)+p[0])
    bd = np.full((N, N), 9.)
    for p, q in zip(Q[:-1], Q[1:]): e = q-p; t = np.clip(((X-p[0])*e[0]+(Y-p[1])*e[1])/max(e@e, 1e-9), 0, 1); bd = np.minimum(bd, np.hypot(X-p[0]-t*e[0], Y-p[1]-t*e[1])-.003)
    D = np.minimum(D, bd); G[ded] = d
Image.fromarray(np.uint8(np.stack([np.clip(.5-D/.16, 0, 1), np.clip(.5+G[..., 0]/.2, 0, 1), np.clip(.5+G[..., 1]/.2, 0, 1)], 2)*255+.5)).resize((512, 512), Image.BOX).save(out+'/T_Acte1_Fissure.png', optimize=True)
