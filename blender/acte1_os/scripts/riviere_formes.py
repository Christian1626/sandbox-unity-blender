"""The shed antlers of the river, one metre long: turned and scaled by those who use them. Origin on the burr, beam along y, lying flat."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
# beam (x, y, z), then points: place on the beam, direction, length, bend
FORMES = (
 ([(0, 0, 0), (.05, .22, .05), (.15, .48, .10), (.17, .75, .06), (.08, .98, .02)], [(.07, (-.8, .45, .35), .30, (.5, .7, .3)), (.30, (-.8, .5, .3), .27, (.5, .6, .3)), (.55, (-.75, .6, .2), .33, (.5, .6, .4)), (.78, (.55, .8, .25), .30, (-.3, .3, .5)), (.90, (-.5, .9, .3), .22, (.1, .2, .5))]),
 ([(0, 0, 0), (-.07, .20, .03), (-.12, .46, .09), (-.05, .74, .13), (.12, .96, .10)], [(.06, (.7, .5, .5), .34, (-.4, .8, .2)), (.24, (.9, .2, .3), .22, (0, .9, .4)), (.52, (.6, .7, .4), .36, (-.3, .6, .4)), (.74, (-.8, .5, .3), .22, (.4, .5, .3)), (.86, (-.1, 1, .5), .20, (0, 0, .5))]),
 ([(0, 0, 0), (.10, .18, .02), (.24, .40, .02), (.30, .66, .08), (.22, .92, .16)], [(.10, (-.4, .8, .6), .32, (-.5, .3, .4)), (.36, (.8, .5, .3), .30, (-.3, .8, .2)), (.60, (-.8, .5, .4), .30, (.3, .8, .2)), (.80, (.7, .7, .1), .28, (-.3, .5, .4)), (.90, (-.6, .8, .3), .20, (.2, .3, .4))]),
 ([(0, 0, 0), (.02, .24, .08), (-.06, .50, .14), (-.20, .72, .12), (-.38, .88, .03)], [(.08, (.8, .4, .2), .36, (0, .9, .5)), (.36, (.7, .6, .5), .30, (-.6, .5, .3)), (.60, (.5, .9, .1), .34, (-.6, .2, .4)), (.80, (.1, 1, .4), .28, (-.5, 0, .3)), (.92, (-1, .1, .3), .18, (-.2, .5, .3))]),
 ([(0, 0, 0), (-.03, .26, .02), (.04, .52, .05), (.18, .72, .13), (.40, .82, .20)], [(.12, (.9, .3, .4), .26, (0, .9, .3)), (.46, (-.7, .7, .3), .38, (.5, .6, .2)), (.70, (-.3, .9, .5), .30, (.6, .3, .2)), (.84, (.2, .9, .1), .26, (.4, .2, .4)), (.92, (1, -.1, .2), .18, (.1, .4, .3))]),
 ([(0, 0, 0), (.06, .16, .05), (.18, .34, .08), (.24, .52, .06)], [(.10, (-.7, .6, .3), .32, (.5, .6, .4)), (.50, (.85, .3, .4), .24, (-.2, .9, .3))]))          # the last one is broken halfway
def bois_tombe(h, i, fin=1):
    """fin 0: far or under the others, 1: on top, 2: under the nose of the player. For the painted bed and the skulls; the antlers of the river are ramure()."""
    T = Tas(); P, pts = FORMES[i]; P = np.array(P); P = P*[1.3, 1, 1.25]*(1+h.normal(size=P.shape)*.08); m = 1 if h.random() < .5 else -1; P[:, 0] *= m; cb, ct, sb, st = ((5, 3, 7, 3), (6, 4, 10, 4), (12, 8, 24, 9))[fin]; r = np.array([.043, .037, .034, .029, .012])[:len(P)]*h.uniform(.9, 1.2); g = h.uniform(0, 9); casse = i == 5
    def f(V, C, X, N, R, s, a): q = V.reshape(-1, 3); k = .10*fbm(q, 9, g)+(.05*fbm(q, 26, g+3) if fin else 0); V = V+(unit(N).reshape(-1, 3)*k[:, None]).reshape(V.shape)*R[..., None]; V[:, -1] = V[:, 0]; return V, C
    tube(T, P, r, cb, sb, 0, g=g, bouts=('ferme', 'casse' if casse else 'pointe'), ku=1, kv=.85, id=.5, age=(.55, .30, .15, .0), forme=f, usure=(.42, .5, .75), cretes=.08 if fin else .05); Y = courbe(np.c_[P, r], 100)
    for t, d, l, b in pts:
        if h.random() < .05: continue
        o = Y[int(t*100)]; d = unit(np.array(d)*[m, 1, 1]+h.normal(size=3)*.13); b = np.array(b)*[m, 1, 1]; l = l*h.uniform(1.0, 1.55); q = h.random() < .03; tube(T, [o[:3]-d*o[3]*.5, o[:3]+d*l*.32+b*l*.06, o[:3]+d*l*.62+b*l*.22, o[:3]+d*l*(.70 if q else .86)+b*l*(.28 if q else .50)], [o[3]*1.02, o[3]*.80, o[3]*.54, o[3]*(.45 if q else .06)], ct, st, 0, g=g+t*9, bouts=(None, 'casse' if q else 'pointe'), ku=1, kv=.85, id=.5, age=(.2, 0), usure=(.5, .82), cretes=.06)
    n = (5, 8, 16)[fin]; w = np.linspace(0, 2*np.pi, n+1); R = r[0]*(1.36+.22*np.sin(w*n/2)*(fin > 0)+.16*np.sin(w*3+g)); A = np.array([1, 0, 0.]); B = np.array([0, .25, 1.])/1.03; D = np.array([0, 1, -.25])/1.03; K = [(0, .10, .30), (.55, -.22, .22), (1, .12, .82), (.72, .62, .55)][0 if fin == 2 else 1:]         # burr: a knotted ring round a pale star
    V = np.concatenate([(np.cos(w)[:, None]*A+np.sin(w)[:, None]*B)*(R*k)[:, None]+D*r[0]*y for k, y, _ in K]); c = n+1; T.plus(V, np.array([[j*c+i_, j*c+i_+1, (j+1)*c+i_+1, (j+1)*c+i_] for j in range(len(K)-1) for i_ in range(n)])[:, ::-1], np.concatenate([np.stack([np.full(c, u), np.full(c, 1.), np.full(c, .5), np.ones(c)], 1) for _, _, u in K]), 0, np.concatenate([np.c_[w/6.283, np.full(c, k*.2)] for k, _, _ in K]), np.tile([0, .4], (len(K)*c, 1)))
    return T

# ------------------------------------------------------------------ whole antlers, to be known at first sight: a beam that thins out, a crown at the root, thick horns on one side that curl up
# beam (x, y, z), how thick along it, then horns: place on the beam, angle with it, side (1: +x, where they all grow, or -1), how much they rise (radians), length, thickness
COEURS = (
 ([(0, 0, 0), (-.13, .11, .03), (-.25, .33, .05), (-.25, .60, .06), (-.10, .82, .09), (.13, .92, .14)], (1.12, 1., .92, .84, .64, .07), [(.15, 82, 1, .50, .24, .74), (.42, 84, 1, .45, .37, .76), (.64, 78, 1, .50, .30, .76)], None),                                  # bowed like a C, three horns inside
 ([(0, 0, 0), (.07, .16, .03), (.10, .40, .05), (.04, .64, .07), (-.10, .82, .10), (-.32, .92, .16)], (1.15, 1., .88, .88, .72, .08), [(.08, 85, 1, .35, .30, .74), (.45, 80, 1, .50, .26, .68), (.72, 70, 1, .40, .34, .90), (.85, 64, 1, .80, .20, .74)], None),           # long, with a crown
 ([(0, 0, 0), (-.03, .14, .02), (-.06, .32, .04), (-.20, .50, .07), (-.37, .64, .12), (-.43, .86, .20)], (1.15, 1.05, 1.10, .80, .64, .07), [(.10, 84, 1, .40, .25, .74), (.38, 60, 1, .20, .58, 1.0), (.72, 80, 1, .50, .23, .76)], (1, .50, 78, .50, .26, .78)),           # two arms wide open, each with its horn
 ([(0, 0, 0), (-.06, .14, .02), (-.08, .34, .04), (0, .56, .06), (.16, .72, .10), (.38, .80, .16)], (1.2, 1.05, 1., .96, .78, .08), [(.12, 84, 1, .40, .25, .74), (.36, 82, -1, .50, .29, .76), (.60, 72, -1, .35, .37, .90), (.79, 76, -1, .70, .20, .76)], None),            # heavy, horns on both sides
 ([(0, 0, 0), (.05, .16, .03), (.04, .33, .04), (-.02, .50, .05)], (1.15, 1., .94, .90), [(.16, 84, 1, .40, .30, .78), (.62, 80, 1, .45, .27, .76)], 'casse'),                                                                                                        # root end, broken
 ([(0, 0, 0), (-.03, .12, .01), (-.12, .28, .03), (-.28, .42, .10)], (.92, .98, .78, .08), [(.36, 74, 1, .35, .36, .94), (.66, 74, -1, .50, .22, .76)], 'sans'))                                                                                                     # crown end, broken
def _champ(p, L, k=.018):
    """How far from the skin of all the limbs melted together, and which way is out."""
    D, G = [], []
    for X, r in L:
        a, e = X[:-1], np.diff(X, axis=0); t = np.clip(((p[:, None]-a)*e).sum(-1)/(e*e).sum(-1), 0, 1); v = p[:, None]-a-e*t[..., None]; l = np.linalg.norm(v, axis=-1); d = l-(r[:-1]+(r[1:]-r[:-1])*t); j = d.argmin(1); i = np.arange(len(p)); D.append(d[i, j]); G.append(v[i, j]/np.maximum(l[i, j], 1e-9)[:, None])
    D = np.array(D); m = D.min(0); w = np.exp(-(D-m)/k); return m-k*np.log(w.sum(0)), unit((w[..., None]*np.array(G)).sum(0)), D
def ramure(h, i, fin, m=1, gros=.047):
    """An antler one metre long, on the ground, horns up. fin 0: at the feet of the camera, 3: lost in the mist. m -1: seen in a mirror."""
    P, ep, pts, fin_ = COEURS[i]; P = np.array(P)*(1+h.normal(size=(len(P), 3))*.05)*[m, 1, 1]; r = np.array(ep)*gros; cb, sb, ct, st = ((11, 16, 8, 6), (7, 9, 5, 4), (5, 5, 4, 3), (3, 3, 3, 1))[fin]; T = Tas(); L = []; g = h.uniform(0, 9); seule = fin_ == 'sans'; bout = 'casse' if fin_ == 'casse' and fin < 3 else 'pointe'
    def relief(V, C, X, N, R, s, a): q = V.reshape(-1, 3); k = (.09*fbm(q, 11, g)+.05*fbm(q*[1, .25, 1], 60, g+3)) if fin < 2 else np.zeros(len(q)); V = V+(unit(N).reshape(-1, 3)*k[:, None]).reshape(V.shape)*R[..., None]; V[:, -1] = V[:, 0]; return V, C
    def membre(P, r, c, n, bouts, us, age, v0): X, rr = tube(T, P, r, c, n, 0, g=g+v0, bouts=bouts, ku=1, kv=1.1, v0=v0, id=.5, age=age, forme=relief, usure=us, cretes=.05 if fin < 2 else 0); Q = courbe(np.c_[P, r], 40); L.append((Q[:, :3], np.maximum(Q[:, 3], .001))); return Q
    B = membre(P, r, cb, sb, ('casse' if seule and fin < 3 else None if fin == 3 else 'ferme', bout), (.34, .44, .55, .85), (.6, .3, .1, 0), 0.)
    def corne(Q, t, ang, cote, monte, l, e, k):
        n = len(Q)-1; j = min(int(t*n), n-1); c = Q[j]; ax = unit(Q[min(j+2, n), :3]-Q[max(j-2, 0), :3]); lat = unit(np.cross(ax, (0, 0, 1.)))*cote*m; a = np.radians(ang+h.normal()*5); z = np.array([0, 0, 1.]); d = unit(ax*np.cos(a)+(lat*np.cos(monte)+z*np.sin(monte))*np.sin(a)); l = l*h.uniform(.9, 1.12); u = np.array([0, .22, .48, .74, 1.])[:, None]
        return membre(c[:3]+l*(d*(u-.36*u*u)+(ax*.46+z*.20)*u*u), c[3]*e*np.array([1.16, .82, .66, .46, .09]), ct, st, (None, 'pointe'), (.44, .60, .95), (.15, 0), k)
    H = [corne(B, *p, 1.7*(k+1)) for k, p in enumerate(pts)]
    if isinstance(fin_, tuple): corne(H[fin_[0]], fin_[1], fin_[2], -1, *fin_[3:], 9.3)
    p = T.tout(); d0, _, D = _champ(p, L); propre = np.concatenate([np.full(len(q), -1) for q in T.P]); dehors = d0 > -.42*gros                       # the skin swells where limbs meet; what is deep inside another one stays there
    for _ in range(3): d, n, _ = _champ(p, L); p = p+n*np.where(dehors, np.clip(np.minimum(D.min(0), .15*gros)-d, 0, .5*gros), 0)[:, None]
    d, n, _ = _champ(p, L); k = 0
    for j, q in enumerate(T.P): T.P[j] = p[k:k+len(q)]; k += len(q)
    T.N = n
    if fin == 3 or seule: return T
    n = (20, 11, 6)[fin]; w = np.linspace(0, 2*np.pi, n+1); R = r[0]*(1.52+(.17*np.sin(w*n/2+.6) if fin < 2 else 0)+.12*np.sin(w*3+g)); A = np.array([1, 0, 0.]); U = np.array([0, .10, 1.]); U /= np.linalg.norm(U); Y = np.cross(U, A)*-1; Y = Y*np.sign(Y[1]); K = [(.20, -.30, .85), (.62, -.24, .55), (1, -.02, .80), (.96, .34, .62), (.60, .62, .40)][0 if fin < 2 else 2:]     # crown of the root: pearls round a pale star
    V = np.concatenate([(np.cos(w)[:, None]*A+np.sin(w)[:, None]*U)*(R*k)[:, None]+Y*r[0]*y for k, y, _ in K]); c = n+1; F = np.array([[j*c+i_, j*c+i_+1, (j+1)*c+i_+1, (j+1)*c+i_] for j in range(len(K)-1) for i_ in range(n)]); T.plus(V, F, np.concatenate([np.stack([np.full(c, u), np.full(c, 1.), np.full(c, .5), np.ones(c)], 1) for _, _, u in K]), 0, np.concatenate([np.c_[w/6.283, np.full(c, k*.2)] for k, _, _ in K]), np.tile([0, .3], (len(K)*c, 1))); return T
