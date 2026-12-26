"""Texture du chateau de l'acte 1, tout par le calcul :  python masque.py <chateau.png> <dossier Textures>
T_Acte1_Chateau : R couverture, G lumiere de la pierre, B distance (0 la porte, 1 le fond)."""
import sys, numpy as np; from PIL import Image; from scipy import ndimage as nd
src, out = sys.argv[1:3]
a = np.asarray(Image.open(src)).astype(float)/255; b = np.asarray(Image.open(src.replace('.png', '_loin.png'))).astype(float)/255; c = a[..., 3]; plein = c > .02
i = nd.distance_transform_edt(~plein, return_indices=True)[1]; g = (a[..., 0]/np.maximum(c, .02))[i[0], i[1]]; z = (b[..., 0]/np.maximum(b[..., 3], .02))[i[0], i[1]]      # the colour runs past the edge: no pale line around the towers
H, W = c.shape; bas = np.arange(H)[:, None] > H*.80; haut = np.maximum.accumulate(np.where(bas, c, 0), 0); c = np.where(bas, np.maximum(c, haut), c)                                 # no hole at the foot of the hill
k = nd.label(c > .3)[0]; n = np.bincount(k.ravel()); n[0] = 0; c = np.where((k > 0) & (k != n.argmax()), 0, c); c = c*np.clip(np.minimum(np.arange(W), W-1-np.arange(W))/(W*.03), 0, 1)      # stones left alone in the air; the hill melts before the edge of the picture
g = np.clip((g-.04)/.62, 0, 1)**.8; z = np.clip((z-.20)/.72, 0, 1); Image.fromarray(np.uint8(np.stack([c, g, z], 2).clip(0, 1)*255+.5)).save(out+'/T_Acte1_Chateau.png', optimize=True)
