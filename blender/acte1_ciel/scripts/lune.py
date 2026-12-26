"""The Moon of the sky as one photograph, all by calculation :  python lune.py <NASA maps folder> <Textures folder> [working size]
Maps: lroc_color_poles_4k.tif and ldem_16_uint.tif, CGI Moon Kit, NASA's Scientific Visualization Studio, public domain, https://science.nasa.gov/svs/cgi-moon-kit
T_Lune : light sent back by the disc, linear, disc of radius 1 in a square of side 2.5, black where nothing is seen (crack, night side, sky). The sky shader only ADDS it: what is black has exactly the colour of the air in front.
R full, whole  |  G full, cracked  |  B gibbous, whole  |  A gibbous, broken
Shaded as moon dust is (Lommel-Seeliger, a little Lambert away from full: McEwen 1996), never with a plain cosine: at full moon the disc is as bright at its edge as in its middle."""
import sys, numpy as np, tifffile; from PIL import Image; from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS = None
src, out = sys.argv[1:3]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 4096; FIN = 1024; CADRE = 2.5
pic = tifffile.imread(src+'/lroc_color_poles_4k.tif')[..., 1].astype(np.float32)/255; pic = np.where(pic <= .04045, pic/12.92, ((pic+.055)/1.055)**2.4)
pic = pic**.82*.86      # the map has more contrast than the photographs (seas against highlands 0.21, 0.35 on them): brought half way, the mist of the game takes the rest
alt = (tifffile.imread(src+'/ldem_16_uint.tif').astype(np.float32)-20000)*.5/1737400
y, x = np.mgrid[N-1:-1:-1, 0:N].astype(np.float32); X = (x+.5)/N*CADRE-CADRE/2; Y = (y+.5)/N*CADRE-CADRE/2; del x, y
def lire(m, lo, la): h, w = m.shape; return nd.map_coordinates(m, [(.5-la/np.pi)*h-.5, (lo/(2*np.pi)+.5)*w-.5], order=1, mode='nearest')
def tour(roulis, lat, lon):
    """View to Moon: tilt of the face, then the small swing that shows a bit more of one edge."""
    r, a, o = np.radians([roulis, lat, lon]); R = np.array([[np.cos(r), np.sin(r), 0], [-np.sin(r), np.cos(r), 0], [0, 0, 1]]); A = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]]); O = np.array([[np.cos(o), 0, np.sin(o)], [0, 1, 0], [-np.sin(o), 0, np.cos(o)]]); return O@A@R
def photo(M, soleil, phase, relief=1.):
    """Disc of radius 1 seen from very far, lit from there (view axes: right, up, towards us)."""
    r2 = X*X+Y*Y; Z = np.sqrt(np.clip(1-r2, 0, 1)); dedans = r2 < 1; P = np.stack([X, Y, Z], -1)[dedans]; Q = P@M.T.astype(np.float32); lo = np.arctan2(Q[:, 0], Q[:, 2]); la = np.arcsin(np.clip(Q[:, 1], -1, 1)); e = np.pi/2880*1.5
    est = np.stack([np.cos(lo), 0*lo, -np.sin(lo)], -1); nord = np.stack([-np.sin(la)*np.sin(lo), np.cos(la), -np.sin(la)*np.cos(lo)], -1); c = np.maximum(np.cos(la), .05)
    gx = (lire(alt, lo+e/c, la)-lire(alt, lo-e/c, la))/(2*e); gy = (lire(alt, lo, la+e)-lire(alt, lo, la-e))/(2*e); n = Q-(est*gx[:, None]+nord*gy[:, None])*relief; n /= np.linalg.norm(n, axis=1, keepdims=True); S = M@(np.array(soleil, float)/np.linalg.norm(soleil)); mu0 = np.clip(n@S, 0, 1); mu = np.clip(n@(M@np.array([0, 0, 1.])), .02, 1)
    # shadows thrown near the edge of the night
    ras = np.flatnonzero((Q@S < .30) & (Q@S > -.05) & (mu0 > 0)); o = np.ones(len(Q), np.float32); q = Q[ras]*(1+lire(alt, lo[ras], la[ras]))[:, None]; pen = np.ones(len(ras), np.float32)
    for t in np.geomspace(.0015, .20, 34): w = q+S*t; h = np.linalg.norm(w, axis=1); pen = np.minimum(pen, 1-np.clip((lire(alt, np.arctan2(w[:, 0], w[:, 2]), np.arcsin(np.clip(w[:, 1]/h, -1, 1)))+1-h)/(.012*t+.0002), 0, 1))
    o[ras] = pen; L = np.clip(1-.019*phase+2.42e-4*phase**2-1.46e-6*phase**3, 0, 1); I = np.zeros_like(X); I[dedans] = lire(pic, lo, la)*(L*2*mu0/(mu0+mu+1e-4)+(1-L)*mu0)*o; return I

class Faille:
    """A break from a to b. The two sides come apart along v (the whole opening, where 'ouvre' is 1), so their edges match like the pieces of a plate, wide where the line runs across v, shut where it runs along it."""
    def __init__(s, h, a, b, plis, v, ouvre, dec=.5, rugueux=.10):
        s.a = np.array(a, float); d = np.array(b, float)-s.a; s.L = np.linalg.norm(d); s.t = d/s.L; s.n = np.array([-s.t[1], s.t[0]]); s.v = np.array(v, float); s.v *= 1 if s.v@s.n > 0 else -1; s.ouvre = np.array(ouvre, float); s.dec = dec
        u = np.array([0, 1.]); f = np.zeros(2)
        for k in range(10):      # midpoint breaking, sharp corners: long straight facets, little teeth
            m = (u[1:]+u[:-1])/2+(u[1:]-u[:-1])*h.uniform(-.22, .22, len(u)-1); g = np.interp(m, u, f)+h.normal(size=len(m))*rugueux*s.L*2**(-.72*k)*(.30 if k < 2 else .78 if k < 6 else .30); u = np.r_[u, m]; f = np.r_[f, g]; i = u.argsort(); u, f = u[i], f[i]
        p = np.array(plis, float).reshape(-1, 2) if len(plis) else np.zeros((0, 2)); s.u = u; s.f = f+np.interp(u, np.r_[0, p[:, 0], 1], np.r_[0, p[:, 1], 0])
    def point(s, u): return s.a+s.t*u*s.L+s.n*np.interp(u, s.u, s.f)
    def cadre(s, x, y): dx, dy = x-s.a[0], y-s.a[1]; return (dx*s.t[0]+dy*s.t[1])/s.L, dx*s.n[0]+dy*s.n[1]
    def defaire(s, x, y, fond=0.):
        """Where the rock now seen at x, y was before the break; and whether there is none. fond: looking that much deeper, the far wall comes towards the middle of the disc."""
        a, c = s.cadre(x, y); k = np.interp(a, s.ouvre[:, 0], s.ouvre[:, 1], 0, 0)*np.exp(-np.abs(c)/s.dec)/2; px, py = x-s.v[0]*k, y-s.v[1]*k; mx, my = x+s.v[0]*k, y+s.v[1]*k
        ap, cp = s.cadre(px*(1+fond), py*(1+fond)); am, cm = s.cadre(mx*(1+fond), my*(1+fond)); plus = cp > np.interp(ap, s.u, s.f); moins = cm <= np.interp(am, s.u, s.f); return np.where(plus, px, mx), np.where(plus, py, my), ~(plus | moins)
def casser(F, fond=0.):
    x, y, vide = X.copy(), Y.copy(), np.zeros_like(X, bool)
    for f in F: x, y, v = f.defaire(x, y, fond); vide |= v
    return x, y, vide
def branches(h, F, combien, long, ouvre):
    """Thin breaks that leave a big one and die out."""
    R = []
    for f, n in zip(F, combien):
        for u in np.sort(h.uniform(.08, .92, n)): p = f.point(u); sens = h.choice([-1, 1]); a = np.arctan2(f.t[1], f.t[0])+sens*h.uniform(.5, 1.25); l = h.uniform(*long); q = p+l*np.array([np.cos(a), np.sin(a)]); w = h.uniform(*ouvre); R.append(Faille(h, p, q, [], w*np.array([-np.sin(a+.5*h.normal()), np.cos(a)]), [(0, 1), (.35, .7), (1, 0)], .12, .12))
    return R
def cailloux(h, vide, I, F, n, taille):
    """Bits of crust left hanging in the open parts of the breaks: small flat polygons cut in the same picture."""
    d = nd.distance_transform_edt(vide[::4, ::4])*4/N*CADRE; J = np.argwhere(d > taille[0]*.9); K = np.zeros_like(I); C = np.zeros_like(I)
    for j in J[h.choice(len(J), min(n, len(J)), replace=False)] if len(J) else []:
        cx, cy = X[0, j[1]*4], Y[j[0]*4, 0]; r = min(h.uniform(*taille), d[tuple(j)]*.75); polygone(h, cx, cy, r, K, C, I, h.uniform(-.1, .1, 2))
    return K, C
def polygone(h, cx, cy, r, K, C, I, d, k=7, etire=1.6):
    """Draws in K a shard of radius r around cx, cy, its picture taken d away; its shaded side is a few darker facets. C: where it hides what is behind."""
    i0, i1 = np.clip(((CADRE/2-cy)/CADRE*N+np.array([-1, 1])*r*etire/CADRE*N*1.2).astype(int), 0, N); j0, j1 = np.clip(((cx+CADRE/2)/CADRE*N+np.array([-1, 1])*r*etire/CADRE*N*1.2).astype(int), 0, N)
    if i1 <= i0 or j1 <= j0: return
    x, y = X[i0:i1, j0:j1]-cx, Y[i0:i1, j0:j1]-cy; a = np.sort(h.uniform(0, 2*np.pi, k)); a0 = h.uniform(0, np.pi); D = np.full_like(x, -9.)
    for t in np.linspace(0, 2*np.pi, k, endpoint=False)+h.uniform(-.3, .3, k): e = 1+(etire-1)*abs(np.cos(t-a0)); D = np.maximum(D, x*np.cos(t)+y*np.sin(t)-r*e*h.uniform(.45, 1)*(1+.10*np.sin(9*t+(x*np.sin(t)-y*np.cos(t))/r*7)))
    t = h.uniform(0, 2*np.pi); f = x*np.cos(t)+y*np.sin(t)+r*h.uniform(.1, .5); m = D < 0; tex = nd.map_coordinates(I, [(CADRE/2-(y+cy+d[1]))/CADRE*N-.5, (x+cx+d[0]+CADRE/2)/CADRE*N-.5], order=1, mode='nearest'); v = np.maximum(tex, np.percentile(I[I > 0], 30))*np.where(f > 0, 1, .55)
    K[i0:i1, j0:j1] = np.where(m, v, K[i0:i1, j0:j1]); C[i0:i1, j0:j1] = np.maximum(C[i0:i1, j0:j1], m)
def frais(h, I, vide, force, large):
    """Fresh rock is paler than old dust: a thin pale rim that runs out in rays, as around young craters."""
    d = nd.distance_transform_edt(~vide)/N*CADRE; g = nd.zoom(nd.gaussian_filter(h.normal(size=(256, 256)), 1.2), N/256, order=1)[:N, :N]; g = g/g.std(); return I*(1+force*np.exp(-d/(large*np.clip(1+.8*g, .25, 3))))
def monter(I, F, h, caillou, force=.22, large=.010):
    x, y, vide = casser(F); J = nd.map_coordinates(I, [(CADRE/2-y)/CADRE*N-.5, (x+CADRE/2)/CADRE*N-.5], order=1, mode='constant'); r = np.hypot(X, Y); J = frais(h, J, vide & (r < 1), force, large); mur = np.zeros_like(I)
    for fond, l in ((.030, .10), (.020, .16), (.010, .26)): xf, yf, v = casser(F, fond); mur = np.where(v, mur, l*nd.map_coordinates(I, [(CADRE/2-yf)/CADRE*N-.5, (xf+CADRE/2)/CADRE*N-.5], order=1, mode='constant'))
    J = np.where(vide, mur*(r < 1), J); 
    if caillou[0]: K, C = cailloux(h, vide & (r < .97), I, F, *caillou); J = np.where(C > 0, K, J)
    return J, vide
def reduire(I): k = N//FIN; return nd.gaussian_filter(I, k*.42).reshape(FIN, k, FIN, k).mean((1, 3))

def pleines():
    """Full: one long break from the upper right edge to the foot of the disc, widest in the middle; arms leave it and die before the other edge."""
    h = np.random.default_rng(21); g = np.radians(5); I = photo(tour(24, 4, -5), (-np.sin(g), .4*np.sin(g), np.cos(g)), 5.)
    tronc = Faille(h, (.62, .86), (.02, -1.10), [(.20, .10), (.38, -.02), (.52, .06), (.66, .10), (.84, -.04)], (-.054, .010), [(-.05, .40), (.25, .62), (.45, 1), (.62, .85), (.80, .60), (1.05, .40)], .9, .075)
    ouest = Faille(h, tronc.point(.42), (-.90, .36), [(.25, -.05), (.55, .06), (.8, -.03)], (.006, .026), [(0, 1), (.3, .6), (.7, .25), (1, 0)], .5, .085); sud = Faille(h, tronc.point(.62), (-.62, -.60), [(.4, .06)], (-.008, .018), [(0, 1), (.5, .45), (1, 0)], .4, .09)
    est = Faille(h, tronc.point(.55), (.90, -.38), [(.4, -.07), (.75, .02)], (.004, .020), [(0, 1), (.5, .5), (1, .1)], .4, .09); haut = Faille(h, tronc.point(.24), (-.02, .86), [(.5, -.05)], (.012, .006), [(0, 1), (.5, .5), (1, 0)], .3, .09)
    lame = Faille(h, tronc.point(.33), tronc.point(.60), [(.3, .035), (.7, .05)], (-.024, .006), [(0, .3), (.3, 1), (.7, .8), (1, .3)], .10, .07); lame2 = Faille(h, tronc.point(.50), tronc.point(.80), [(.5, -.045)], (-.014, -.006), [(0, .3), (.4, 1), (1, .2)], .08, .07)
    G = [tronc, lame, lame2, ouest, sud, est, haut]; return I, monter(I, G+branches(h, G, (10, 2, 2, 6, 4, 4, 3), (.05, .22), (.003, .007)), h, (34, (.004, .013)))[0]
def gibbeuses():
    """Gibbous: the lower left of the disc has come off in three pieces and drifts away, one is missing (it lies in the ash wood), small shards follow."""
    h = np.random.default_rng(8); g = np.radians(50); I = photo(tour(24, 4, -5), (-np.sin(g)*np.cos(.30), np.sin(g)*np.sin(.30), np.cos(g)), 50.)
    bord = Faille(h, (-1.10, .22), (-.05, -1.12), [(.25, .10), (.5, .02), (.75, .09)], (-.085, -.070), [(-.1, 1.15), (.5, .9), (1.1, .55)], 3., .06)
    c1 = Faille(h, bord.point(.40), (-.98, -.45), [], (-.030, .045), [(0, .6), (1, 1.2)], .5, .09); c2 = Faille(h, bord.point(.66), (-.66, -.95), [], (-.020, .035), [(0, .6), (1, 1.2)], .5, .09)
    fuite = Faille(h, bord.point(.46), (.52, .56), [(.3, .06), (.65, -.05)], (.016, -.018), [(0, 1), (.4, .6), (1, 0)], .5, .08); f2 = Faille(h, bord.point(.72), (.42, -.46), [(.5, .05)], (.006, -.016), [(0, 1), (.5, .5), (1, 0)], .4, .09); f3 = Faille(h, bord.point(.2), (-.52, .52), [(.5, .03)], (.012, .008), [(0, 1), (.5, .5), (1, 0)], .3, .09)
    G = [bord, c1, c2, fuite, f2, f3]; J, vide = monter(I, G+branches(h, G, (9, 2, 2, 6, 4, 3), (.05, .2), (.003, .007)), h, (30, (.005, .020)))
    # the middle piece fell: only crumbs of it are left, small ones many, large ones few, thinning out as they drift away
    x, y, _ = casser(G); u = bord.cadre(x, y); m1 = c1.cadre(x, y); m2 = c2.cadre(x, y); parti = (u[1] < np.interp(u[0], bord.u, bord.f)) & (m1[1] > np.interp(m1[0], c1.u, c1.f)) & (m2[1] < np.interp(m2[0], c2.u, c2.f)); J[parti] = 0; K = np.zeros_like(I); C = np.zeros_like(I)
    for r in np.sort(.0055*(1-h.random(46))**-.62)[::-1]: d = h.exponential(.10)-.05; a = np.radians(217+h.normal()*(11+90*max(d, 0))); polygone(h, (.97+d)*np.cos(a), (.97+d)*np.sin(a), min(r, .06), K, C, I, np.array([.45, .40])+h.uniform(-.15, .15, 2), k=int(h.integers(6, 10)))
    return I, np.where(C > 0, K, J)
if __name__ == '__main__':
    P, A = pleines(); C, D = gibbeuses(); ech = np.percentile(P[P > 0], 99.7); doux = lambda v: v/(1+(v/.86)**5)**.2; R = [np.clip(doux(reduire(i)/ech*k), 0, 1) for i, k in ((P, 1), (A, 1), (C, 1.45), (D, 1.45))]      # a gibbous moon is dimmer: the eye opens up, and the brightest edge does not burn
    for n, i in zip('RGBA', R): d = i[(np.hypot(*np.mgrid[-1.25:1.25:FIN*1j, -1.25:1.25:FIN*1j]) < .93)]; print(n, 'mean %.3f p10 %.3f p50 %.3f p90 %.3f p10/p90 %.2f' % (d.mean(), *np.percentile(d, (10, 50, 90)), np.percentile(d, 10)/np.percentile(d, 90)))
    Image.fromarray(np.uint8(np.stack(R, 2)*255+.5), 'RGBA').save(out+'/T_Lune.png', optimize=True)
