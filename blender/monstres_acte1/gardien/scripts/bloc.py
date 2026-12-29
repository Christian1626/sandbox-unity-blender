"""The two blocks: pieces of the castle wall, several cut stones and their mortar, broken underneath. Same frame as modele.BLOC: origin in the middle of the top, z up.
bloc.py -- <L,R> [side of a cube, .014] : travail/bloc_<c>.npz (P, Q, C, F, N). C: r hollow, g 1 mortar, b edge that is chipped, a shade of the stone."""
import bpy, sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from corps import *
def relief(P, N, ech=1.6):
    """Height of a scanned rock (dark_rock_02, CC0) laid on the points from three sides."""
    im = bpy.data.images.load(os.path.join(ICI, '..', 'ref', 'tex', 'dark_rock_02_Displacement_2k.png'), check_existing=True); im.colorspace_settings.name = 'Non-Color'; n = im.size[0]; a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(n, n, 4)[..., 0]; a = (a - a.mean()) / a.std(); w = np.abs(N) ** 4; w /= np.maximum(w.sum(1, keepdims=True), 1e-9); r = 0
    for k, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))): r = r + w[:, k] * a[((P[:, j] / ech % 1) * n).astype(int) % n, ((P[:, i] / ech % 1) * n).astype(int) % n]
    return np.clip(r, -2.5, 2.5)
def bloc(c, h):
    X, Y, Z = M.BLOC / 2; C = Champ((-X - .35, -Y - .35, -2 * Z - .45), (X + .35, Y + .35, .22), h, 61 + (c == 'L')); g, R = C.g, C.R; quoi = np.zeros(g.n, np.int16); k = 0
    def pierre(p, t, rot_, n=6, arr=.025, creux=.0):
        nonlocal k; k += 1; p, t = np.array(p, float), np.array(t, float); w = np.linalg.norm(t); g2, s = g.coupe(p - w - .05, p + w + .05); d = g2.boite(p, t, rot_, arr)
        for i in range(n):                                                        # corners and edges knocked off
            e = np.array([C.h.choice((-1, 1)), C.h.choice((-1, 1)), C.h.choice((-1, 1)) * (C.R(0, 1) < .75)], float) * np.array([R(.4, 1), R(.4, 1), R(.3, 1)]); q = unit(e) ; b = p + rot_ @ (np.sign(e) * t * np.array([1, 1, 1 if e[2] else 0])); d = np.maximum(d, g2.plan(b - rot_ @ q * R(.03, .16) * w ** .5, rot_ @ q))
        a = C.d[s]; m = d < a; quoi[s][m] = k; C.d[s] = np.minimum(a, d)
    # mortar: a core a little smaller than the stones, narrower and shorter below
    g2 = g; d = np.maximum(g.boite((0, 0, -Z * .80), (X - .10, Y - .10, Z * .76), None, .05), g.plan((0, 0, 0), (0, 0, 1))); d = np.maximum(d, np.maximum(np.abs(g.X) * .94 - g.Z * .22 - X * 1.12, np.abs(g.Y) * .94 - g.Z * .22 - Y * 1.14)); C.d = np.minimum(C.d, d.astype(np.float32)); quoi[...] = 0
    z = 0.; rang = 0
    while rang < 2:                                                               # two courses of cut stones on top, joints that do not line up
        ht = (R(.50, .56), R(.52, .60))[rang]; n = 3 + (rang % 2); coupes = [-1 + 2 * (i + (R(-.16, .16) if 0 < i < n else 0)) / n for i in range(n + 1)]
        for i in range(n):
            for j in range(2):
                x0, x1 = coupes[i] * X, coupes[i + 1] * X; m_ = R(-.15, .15); y0, y1 = ((-Y, m_), (m_, Y))[j]; pierre(((x0 + x1) / 2, (y0 + y1) / 2 + (-1 if j == 0 else 1) * R(-.02, .04), z - ht / 2), ((x1 - x0) / 2 - .016, (y1 - y0) / 2 - .010, ht / 2 - .014), euler(R(-1.6, 1.6), R(-1.6, 1.6), R(-1, 1)), 6)
        z -= ht; rang += 1
    # below, the wall was torn off: tall slabs side by side, long and slanted, each broken at its own height; the whole narrows towards the bottom
    for tour, (k0, haut_, lon, nx, ny) in enumerate(((1.03, z + .10, (.40, .82), 5, 4), (.74, z - .20, (.62, 1.0), 4, 3), (.38, z - .30, (.86, 1.10), 2, 2))):
        for i in range(nx * 2 + ny * 2):
            if i < 2 * nx: f = (i % nx + .5 + R(-.14, .14)) / nx * 2 - 1; x, y, lx, ly = f * X * k0, (-1 if i < nx else 1) * Y * k0, X * k0 / nx * R(1.0, 1.35), R(.15, .24)
            else: q = i - 2 * nx; f = (q % ny + .5 + R(-.14, .14)) / ny * 2 - 1; x, y, lx, ly = (-1 if q < ny else 1) * X * k0, f * Y * k0, R(.15, .24), Y * k0 / ny * R(1.0, 1.35)
            l = R(*lon) * (1.12 - .30 * abs(f)); x, y = x * .94, y * .94; pierre((x * .96, y * .96, haut_ - l - R(0, .10)), (lx * R(.86, 1.02), ly, l), euler(-y / Y * R(2, 12), x / X * R(2, 12), R(-10, 10)), 18, .006)
    for i in range(7): b = unit(np.array([R(-1, 1), R(-1, 1), R(-.35, .35)])); p = np.array([R(-X, X) * .7, R(-Y, Y) * .7, R(-2.0, -.5)]); f = np.abs(g.plan(p, b) + .10 * g.bruit(.45, 3.1 * i + 1, 3)) - R(.012, .024); zone = np.sqrt((g.X - p[0]) ** 2 + (g.Y - p[1]) ** 2 + (g.Z - p[2]) ** 2) - R(.9, 1.6); C.d = np.maximum(C.d, -np.maximum(f, zone).astype(np.float32))      # long cracks through several stones
    nom = 'bloc_' + c; P, Q = g.maille(C.d); P, Q = garde(P, Q); v = voisins(Q, len(P)); P = moyenne(P, v, 1); N = normales(P, Q); e = np.clip(np.round(P / h).astype(int) - g.i0, 0, np.array(g.n) - 1); q = np.zeros(len(P), int)
    for d_ in (.0, .02, .04): i = np.clip(np.round((P - N * d_) / h).astype(int) - g.i0, 0, np.array(g.n) - 1); w = quoi[i[:, 0], i[:, 1], i[:, 2]]; q = np.where(q == 0, w, q)
    mort = (q == 0).astype(float); ec = relief(P, N); tail = pas(-.3, .3, bruits(P, 1.7, 3, 2))
    d = .017 * ec * (.45 + .9 * tail) + .010 * bruits(P, 2.6, 5, 3) - .016 * np.abs(bruits(P + .1 * np.stack([bruit(P, 4, 30 + i) for i in range(3)], 1), 5.5, 6, 2)) ** .6 - mort * (.012 + .02 * bruits(P, 14, 7, 2)); P = P + N * d[:, None]; N = normales(P, Q); lap = ((moyenne(P, v, 2) - P) * N).sum(1) / h; creux = np.clip(moyenne(lap, v, 2) * 2.2 + .30, 0, 1); arete = np.clip(-moyenne(lap, v, 3) * 3.5 - .25, 0, 1); ton = np.random.default_rng(9).random(k + 1)[q]
    np.savez(os.path.join(M.TR, nom + '.npz'), P=P.astype(np.float32), Q=Q.astype(np.int32), C=np.stack([creux, moyenne(mort, v, 1), arete, ton], 1).astype(np.float32), F=P.astype(np.float32), N=N.astype(np.float32)); print('ECRIT', nom, len(P), 'points', k, 'pierres', P.min(0).round(2), P.max(0).round(2), '%.0f s' % (time.time() - t0), flush=True)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for c in a[0].split(','): bloc(c, float(a[1]) if len(a) > 1 else .014)
