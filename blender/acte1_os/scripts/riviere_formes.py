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
def bois_tombe(h, i, fin=1, gros=1., pointes=1., effile=False):
    """fin 0: far or under the others, 1: on top, 2: under the nose of the player; 3 and 4: lost in the mist, and close by, for ramures.py. gros, pointes: how thick, how long its points; effile: the beam thins out all along."""
    T = Tas(); P, pts = FORMES[i]; P = np.array(P); P = P*[1.3, 1, 1.25]*(1+h.normal(size=P.shape)*.08); m = 1 if h.random() < .5 else -1; P[:, 0] *= m; cb, ct, sb, st = ((5, 3, 7, 3), (6, 4, 10, 4), (12, 8, 24, 9), (3, 3, 4, 1), (9, 6, 15, 6))[fin]; r = np.array([.043, .035, .028, .020, .006] if effile else [.043, .037, .034, .029, .012])[:len(P)]*h.uniform(.9, 1.2)*gros; g = h.uniform(0, 9); casse = i == 5
    def f(V, C, X, N, R, s, a): q = V.reshape(-1, 3); k = .10*fbm(q, 9, g)+(.05*fbm(q, 26, g+3) if fin else 0); V = V+(unit(N).reshape(-1, 3)*k[:, None]).reshape(V.shape)*R[..., None]; V[:, -1] = V[:, 0]; return V, C
    tube(T, P, r, cb, sb, 0, g=g, bouts=(None if fin == 3 else 'ferme', 'casse' if casse and fin != 3 else 'pointe'), ku=1, kv=.85, id=.5, age=(.55, .30, .15, .0), forme=f, usure=(.42, .5, .75), cretes=.08 if fin else .05); Y = courbe(np.c_[P, r], 100)
    for t, d, l, b in pts:
        if h.random() < .05: continue
        o = Y[int(t*100)]; d = unit(np.array(d)*[m, 1, 1]+h.normal(size=3)*.13); b = np.array(b)*[m, 1, 1]; l = l*h.uniform(1.0, 1.55)*pointes; q = h.random() < .03; tube(T, [o[:3]-d*o[3]*.5, o[:3]+d*l*.32+b*l*.06, o[:3]+d*l*.62+b*l*.22, o[:3]+d*l*(.70 if q else .86)+b*l*(.28 if q else .50)], [o[3]*1.02, o[3]*.80, o[3]*.54, o[3]*(.45 if q else .06)], ct, st, 0, g=g+t*9, bouts=(None, 'casse' if q and fin != 3 else 'pointe'), ku=1, kv=.85, id=.5, age=(.2, 0), usure=(.5, .82), cretes=.06)
    if fin == 3: return T
    n = (5, 8, 16, 0, 11)[fin]; w = np.linspace(0, 2*np.pi, n+1); R = r[0]*((1.18 if effile else 1.36)+.22*np.sin(w*n/2)*(fin > 0)+.16*np.sin(w*3+g)); A = np.array([1, 0, 0.]); B = np.array([0, .25, 1.])/1.03; D = np.array([0, 1, -.25])/1.03; K = [(0, .10, .30), (.55, -.22, .22), (1, .12, .82), (.72, .62, .55)][0 if fin == 2 else 1:]         # burr: a knotted ring round a pale star
    V = np.concatenate([(np.cos(w)[:, None]*A+np.sin(w)[:, None]*B)*(R*k)[:, None]+D*r[0]*y for k, y, _ in K]); c = n+1; T.plus(V, np.array([[j*c+i_, j*c+i_+1, (j+1)*c+i_+1, (j+1)*c+i_] for j in range(len(K)-1) for i_ in range(n)])[:, ::-1], np.concatenate([np.stack([np.full(c, u), np.full(c, 1.), np.full(c, .5), np.ones(c)], 1) for _, _, u in K]), 0, np.concatenate([np.c_[w/6.283, np.full(c, k*.2)] for k, _, _ in K]), np.tile([0, .4], (len(K)*c, 1)))
    return T
