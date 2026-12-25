"""Textures du ciel de l'acte 1, tout par le calcul :  python masque.py <chateau.png> <dossier Textures>
T_Acte1_Chateau : R couverture, G lumiere de la pierre, B distance (0 la porte, 1 le fond).
T_Acte1_Fissure : la Lune vue de face, disque de rayon 1 dans un carre de cote 2.2. R distance au bord de la fente (0.5 = bord, plus = dedans, 0.08 de rayon par unite), GB glissement de l'eclat (0.5 = aucun, 0.2 de rayon par unite)."""
import sys, numpy as np; from PIL import Image, ImageFilter; from scipy import ndimage as nd
src, out = sys.argv[1:3]
a = np.asarray(Image.open(src)).astype(float)/255; b = np.asarray(Image.open(src.replace('.png', '_loin.png'))).astype(float)/255; c = a[..., 3]; plein = c > .02
i = nd.distance_transform_edt(~plein, return_indices=True)[1]; g = (a[..., 0]/np.maximum(c, .02))[i[0], i[1]]; z = (b[..., 0]/np.maximum(b[..., 3], .02))[i[0], i[1]]      # the colour runs past the edge: no pale line around the towers
H, W = c.shape; bas = np.arange(H)[:, None] > H*.80; haut = np.maximum.accumulate(np.where(bas, c, 0), 0); c = np.where(bas, np.maximum(c, haut), c)                                 # no hole at the foot of the hill
g = np.clip((g-.04)/.62, 0, 1)**.8; z = np.clip((z-.20)/.72, 0, 1); Image.fromarray(np.uint8(np.stack([c, g, z], 2).clip(0, 1)*255+.5)).save(out+'/T_Acte1_Chateau.png', optimize=True)

h = np.random.default_rng(77); N = 1024; y, x = np.mgrid[N-1:-1:-1, 0:N]; X = (x+.5)/N*2.2-1.1; Y = (y+.5)/N*2.2-1.1; D = np.full((N, N), 9.)
def brise(P, r, n):
    """Midpoint breaking: straight pieces, sharp corners."""
    P = np.array(P, float)
    for k in range(n):
        d = P[1:]-P[:-1]; l = np.linalg.norm(d, axis=1, keepdims=True); m = (P[1:]+P[:-1])/2+np.c_[-d[:, 1:], d[:, :1]]*h.normal(size=(len(d), 1))*r; Q = np.empty((len(P)*2-1, 2)); Q[::2] = P; Q[1::2] = m; P = Q
    return P
def fente(P, w, n=4, r=.17):
    """Crack along these points, w: half width at each of them."""
    global D
    Q = brise(P, r, n); w = np.interp(np.linspace(0, len(P)-1, len(Q)), np.arange(len(P)), w); w = w*(1+.45*h.normal(size=len(w)).clip(-1, 1))
    for (p, q, u, v) in zip(Q[:-1], Q[1:], w[:-1], w[1:]): d = q-p; t = np.clip(((X-p[0])*d[0]+(Y-p[1])*d[1])/max(d@d, 1e-9), 0, 1); D = np.minimum(D, np.hypot(X-p[0]-t*d[0], Y-p[1]-t*d[1])-(u+(v-u)*t))
    return Q
# the main one falls from the upper right edge to the foot of the disc, widest at the heart; the others leave it like the forks of a river
fente([(.66, .84), (.50, .56), (.30, .42), (.13, .12), (.06, -.10), (.16, -.34), (.10, -.62), (.20, -1.02)], [.030, .022, .026, .050, .070, .034, .022, .012])
fente([(.10, .10), (-.12, .20), (-.34, .16), (-.56, .30), (-.80, .28)], [.040, .024, .016, .010, .003]); fente([(.02, -.10), (-.18, -.30), (-.40, -.34), (-.58, -.56)], [.044, .022, .014, .003])
fente([(.12, -.12), (.34, -.20), (.56, -.14), (.86, -.26)], [.036, .020, .012, .003]); fente([(.16, -.36), (.38, -.50), (.46, -.74)], [.022, .013, .003]); fente([(.30, .42), (.10, .56), (.06, .80)], [.018, .010, .003])
fente([(-.34, .16), (-.40, -.02), (-.58, -.10)], [.012, .008, .002]); fente([(-.18, -.30), (-.12, -.52), (-.24, -.74)], [.014, .009, .002]); fente([(.50, .56), (.66, .46), (.74, .28)], [.013, .008, .002]); fente([(.34, -.20), (.40, -.02), (.54, .10)], [.012, .008, .002]); fente([(-.56, .30), (-.60, .48)], [.006, .002]); fente([(.38, -.50), (.60, -.52)], [.008, .002])
# slivers of the crust that have slipped: their picture is moved, their rim is one more thin crack
G = np.zeros((N, N, 2))
for P, d in (([(.13, .12), (.30, .42), (.50, .56), (.44, .34), (.32, .16)], (.045, -.035)), ([(.02, -.10), (.10, .10), (-.12, .20), (-.20, .02)], (-.04, .03)), ([(.12, -.12), (.34, -.20), (.36, -.38), (.16, -.34)], (.035, .04)), ([(.02, -.12), (.14, -.34), (.02, -.44), (-.14, -.28)], (-.03, -.045))):
    Q = brise(P+[P[0]], .10, 3); n = len(Q); ded = np.zeros((N, N), bool)
    for p, q in zip(Q[:-1], Q[1:]): ded ^= ((p[1] > Y) != (q[1] > Y)) & (X < (q[0]-p[0])*(Y-p[1])/(q[1]-p[1]+1e-12)+p[0])
    bd = np.full((N, N), 9.)
    for p, q in zip(Q[:-1], Q[1:]): e = q-p; t = np.clip(((X-p[0])*e[0]+(Y-p[1])*e[1])/max(e@e, 1e-9), 0, 1); bd = np.minimum(bd, np.hypot(X-p[0]-t*e[0], Y-p[1]-t*e[1])-.010)
    D = np.minimum(D, bd); G[ded] = d
Image.fromarray(np.uint8(np.stack([np.clip(.5-D/.16, 0, 1), np.clip(.5+G[..., 0]/.2, 0, 1), np.clip(.5+G[..., 1]/.2, 0, 1)], 2)*255+.5)).resize((512, 512), Image.BOX).save(out+'/T_Acte1_Fissure.png', optimize=True)
