"""matieres.py : writes the two shared textures of the orc. Run with Blender's Python (numpy, PNG through bpy).
T_Orc_Meches.png: strands of hair, root on the left, tip on the right, one band per kind of card. R strand id, G depth, B side of the strand, A coverage.
T_Orc_Matieres.png: 8 tiling surfaces one above the other, from scans of ambientCG (CC0). RG slope, B lightness, A roughness, all around .5."""
import bpy, os, sys, time, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); OUT = ICI+'/../../../unity-blademaster/Assets/Orc/Textures/'; SRC = ICI+'/../sources/ambientcg/'; t0 = time.time()
# band: (v0, v1, strands, clumps, how much a clump closes at its tip, shortest strand, half width in pixels, filled)
BANDES = dict(plein=(0, .125, 260, 9, .10, 1., 5.5, True), dense=(.125, .3125, 300, 11, .35, .74, 5., False), dense2=(.3125, .5, 270, 8, .45, .66, 5.5, False), moyen=(.5, .65, 110, 6, .55, .62, 4.6, False),
              moyen2=(.65, .78, 70, 4, .60, .55, 4.6, False), rare=(.78, .88, 22, 4, .5, .55, 3.4, False), fou=(.88, .94, 5, 5, .0, .6, 2.6, False), touffe=(.94, 1., 60, 1, .93, .72, 3.6, False))

def meches(N=4096, M=2048):
    rng = np.random.default_rng(3); x = np.linspace(0, 1, N); R, G, B, A = (np.zeros((M, N), np.float32) for _ in range(4)); col = np.arange(N)
    for nom, (v0, v1, nb, tou, serre, court, larg, rempli) in BANDES.items():
        a, b = v0*M, v1*M; h = b-a; m = 7; C = np.sort(rng.uniform(.10, .90, tou)) if tou > 1 else np.array([.5]); z = np.zeros((M, N), np.float32)
        for k in range(nb):
            y0 = rng.uniform(.03, .97) if tou < nb else (k+.5)/nb; c = C[np.abs(C-y0).argmin()]; d = rng.uniform(.05, 1); L = rng.uniform(court, 1) if not rempli else 2.; r0 = 0 if rempli else rng.uniform(0, .05)
            y = y0+(c-y0)*serre*x**1.6+(.012+.02*(1-d))*np.sin(x*rng.uniform(4, 11)+rng.uniform(0, 6))*x+(.10*np.sin(x*rng.uniform(2, 5)+rng.uniform(0, 6))*x if nom == 'fou' else 0)
            y = a+np.clip(y, .01, .99)*(h-2*m)+m; w = larg*rng.uniform(.6, 1.25)*np.clip((x-r0)/.05, 0, 1)**.5*np.clip((L-x)/.32, 0, 1)**.55; i = rng.uniform(0, 1); dessus = .25+.75*d
            for o in range(-m, m+1):
                l = np.round(y).astype(int)+o; e = (l-y)/np.maximum(w, 1e-3); al = np.clip(w-np.abs(l-y)+.5, 0, 1)*(w > .15); ok = (al > .02) & (l >= a) & (l < b); q = ok & ((dessus >= z[l.clip(0, M-1), col]) | (al >= A[l.clip(0, M-1), col]+.3)); l, cc = l[q], col[q]
                R[l, cc] = i; G[l, cc] = dessus*(1-.35*np.abs(e[q]).clip(0, 1)); B[l, cc] = .5+.5*e[q].clip(-1, 1); A[l, cc] = np.maximum(A[l, cc], al[q]); z[l, cc] = np.where(al[q] > .5, dessus, z[l, cc])
        s = slice(int(a), int(b))
        if rempli: g = A[s] < .5; G[s][g] = .10; B[s][g] = .5; A[s] = 1
        # colour spreads under the transparent pixels: no dark fringe in the small mips
        i = np.where(A[s] > .3, np.arange(int(b)-int(a))[:,None], 0); i = np.maximum.accumulate(i, 0)
        for X in (R, G, B): X[s] = np.where(A[s] > .3, X[s], np.take_along_axis(X[s], i, 0))
        print('MECHES', nom, 'couverture %.2f' % A[s].mean())
    return np.stack([R, G, B, A], -1)

# layer: (slope scan, slope strength, lightness scan, lightness strength, roughness scan, roughness strength)
COUCHES = [('Leather037', .55, 'Leather039', .5, 'Leather037', .9), ('Leather037', 1., 'Leather033A', .75, 'Leather033A', 1.6), ('Leather039', 1.6, 'Leather033A', .55, 'Leather032', .35), ('Fabric066', 1., 'Fabric066', .55, 'Fabric066', 1.),
           ('Fabric030', .8, 'Fabric036', 1.3, 'Fabric036', 1.), ('Metal062C', 1.6, 'Metal009', 1.2, 'Metal062C', .55), ('Metal038', 1.6, 'Metal048B', .9, 'Metal062C', .40), ('Metal046B', 2., 'Metal046B', .8, 'Leather032', .40)]          # skin, leather, hide, coarse cloth, fine cloth, steel, gold, lacquer
def lire(n, q):
    im = bpy.data.images.load(f'{SRC}{n}_{q}.jpg'); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[:1024,:1024,:3]
def flou(a, s):                                                                       # tiling blur
    f = np.fft.rfft2(a, axes=(0, 1)); y = np.fft.fftfreq(a.shape[0])[:,None]; x = np.fft.rfftfreq(a.shape[1])[None]; return np.fft.irfft2(f*np.exp(-2*(np.pi*s)**2*(x*x+y*y)), a.shape[:2], axes=(0, 1))
def matieres():
    T = []
    for ns, ks, nc, kc, nr, kr in COUCHES:
        n = lire(ns, 'NormalGL')*2-1; g = n[..., :2]/np.maximum(n[..., 2:], .3); g = (g-g.mean((0, 1)))*ks; c = lire(nc, 'Color')@np.array([.3, .6, .1], np.float32); c = c/np.maximum(flou(c, 160), .02)-1; r = lire(nr, 'Roughness')[..., 0]; r = r-flou(r, 200)
        x = np.stack([.5+g[..., 0]*.5, .5+g[..., 1]*.5, .5+c*kc*.5, .5+r*kr*.5], -1).clip(0, 1); T.append(x); print('MATIERE', ns, 'pente %.3f clarte %.3f rugosite %.3f' % (g.std(), (c*kc).std(), (r*kr).std()))
    return np.concatenate(T[::-1], 0)                                                 # Blender stores the bottom line first: layer 0 ends up on top
def ecrire(a, nom):
    im = bpy.data.images.new(nom, a.shape[1], a.shape[0], alpha=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(a.astype(np.float32).ravel()); im.filepath_raw = OUT+nom+'.png'; im.file_format = 'PNG'; im.save(); print('ECRIT', nom, a.shape, '%.1fs' % (time.time()-t0), flush=True)
if __name__ == '__main__':
    q = sys.argv[-1]
    if q in ('meches', 'tout'): ecrire(meches(), 'T_Orc_Meches')
    if q in ('matieres', 'tout'): ecrire(matieres(), 'T_Orc_Matieres')
