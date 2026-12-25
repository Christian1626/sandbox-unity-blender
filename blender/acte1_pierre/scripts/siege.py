"""The field of the vanquished: what a dead army of giants left. Blender 5.2, windowless:
  ORC_DEPOT=<worktree> Blender -b --python siege.py -- fer modele cuire fbx       (fer: the iron pieces, carved, slow; kept in travail/)
Blender frame seen by the player who comes in: he stands at +y and looks towards -y, his right is -x (Unity x, y, z = Blender -x, z, -y)."""
import bpy, os, sys, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); TR = ICI+'/../travail'; DEPOT = os.path.abspath(os.environ.get('ORC_DEPOT', ICI+'/../../..'))
from champ import *; import jeu
_h = np.random.default_rng(5); CAP = -20
_V = np.random.default_rng(3).random((64, 64, 64))*2-1
def bruit(p, e=1., g=0.):
    p = np.asarray(p, float)*e+g*17.3; i = np.floor(p).astype(int); f = p-i; f = f*f*(3-2*f); r = 0
    for k in range(8): b = np.array([k & 1, k >> 1 & 1, k >> 2]); j = (i+b) & 63; r = r+_V[j[:, 0], j[:, 1], j[:, 2]]*np.prod(np.where(b, f, 1-f), 1)
    return r
JOINTS = np.array([0, 92, 202, 294, 393, 495, 596, 700])/700                                       # the scanned planks of T_Porte_Grain
BOIS, FER, TOILE, PIERRE = 'Bois', 'Fer', 'Toile', 'Pierre'
class Tas:
    """Pieces that become one object. G: which way the grain of the wood runs."""
    def __init__(s): s.P, s.F, s.C, s.M, s.U, s.G, s.n = [], [], [], [], [], [], 0
    def plus(s, P, F, C, m, U=None, G=None): n = len(P); s.P.append(P); s.F += [[i+s.n for i in f] for f in F]; s.C.append(C); s.M += [m]*len(F); s.U.append(np.full((n, 2), -1.) if U is None else U); s.G.append(np.tile([0, 0, 1.], (n, 1)) if G is None else G); s.n += n
    def pose(s, T, o=(0, 0, 0), R=np.eye(3), e=1.):
        for P, C, U, G in zip(T.P, T.C, T.U, T.G): s.P.append(P*e@R.T+A(*o)); s.C.append(C); s.U.append(U); s.G.append(G@R.T)
        s.F += [[i+s.n for i in f] for f in T.F]; s.M += T.M; s.n += T.n; return s
    def objet(s, nom, aire=2):
        P = np.concatenate(s.P); G = unit(np.concatenate(s.G)); g = np.stack([-G[:, 0], G[:, 2], -G[:, 1]], 1); g = np.where(g[:, 1:2] < 0, -g, g); k = np.sqrt(8*g[:, 1]+8); mats = [m for m in (PIERRE, BOIS, FER, TOILE) if m in s.M]; o = jeu.objet(nom, P, s.F, [mats.index(m) for m in s.M], mats, np.concatenate(s.C), np.concatenate(s.U), np.stack([g[:, 0]/k+.5, g[:, 2]/k+.5], 1), aire); print(f'{nom:14s} {sum(len(f)-2 for f in s.F):6d} triangles  {P.min(0).round(2)} {P.max(0).round(2)}'); return o
def lisse(pts, n):
    P = np.array(pts, float); k = len(P)
    if k == 2: return P[0]+np.linspace(0, 1, n+1)[:, None]*(P[1]-P[0])
    s = np.linspace(0, k-1, n+1); i = np.clip(s.astype(int), 0, k-2); f = (s-i)[:, None]; Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); a, b, c, d = (Q[i+j] for j in range(4)); return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
def bois(T, pts, w, h=None, carre=True, casse=1., bouts=('net', 'net'), haut=(0, 0, 1), pas_=.32, m=BOIS, nb=None, galbe=None):
    """Beam, pole or plank along a line: w wide, h thick. bouts: 'net' sawn, 'brise' snapped in splinters, 'pointe' sharpened."""
    h = h or w; P = np.array(pts, float); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = nb or max(2, int(L/pas_)); X = lisse(P, n); s = np.linspace(0, 1, n+1); t = unit(np.gradient(X, axis=0)); g = _h.random()*40; X = X+(np.stack([bruit(np.stack([s*L*.5, 0*s+k*5, 0*s], 1), 1, g) for k in range(3)], 1)*.018*min(L, 4)**.5)*casse
    u = unit(np.cross(t[0], A(*haut)) if abs(t[0]@unit(A(*haut))) < .97 else np.cross(t[0], [1, .2, 0])); S = A((-1, -.72), (-.72, -1), (0, -1.02), (.72, -1), (1, -.72), (1, 0), (1, .72), (.72, 1), (0, 1.02), (-.72, 1), (-1, .72), (-1, 0)) if carre else np.stack([np.cos(np.linspace(0, 2*np.pi, 9)[:-1]), np.sin(np.linspace(0, 2*np.pi, 9)[:-1])], 1); k = len(S); V = []; pe = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([S, S[:1]]), axis=0), axis=1))]; pe = np.abs(2*pe[:-1]/pe[-1]-1)
    rr = np.ones(n+1) if galbe is None else np.interp(s, np.linspace(0, 1, len(galbe)), galbe)
    if bouts[1] == 'pointe': rr[-1] = .06; X[-1] = X[-2]+t[-1]*max(w, h)*2.4; rr[-2] = max(rr[-2], .95)
    if bouts[0] == 'pointe': rr[0] = .06; X[0] = X[1]-t[0]*max(w, h)*2.4
    for j in range(n+1): u = unit(u-t[j]*(u@t[j])); v = np.cross(t[j], u); q = X[j]+(S[:, :1]*w/2*u+S[:, 1:]*h/2*v)*rr[j]; e = bruit(q, 2.6/max(w, .1)**.3, g); coin = (np.abs(S).min(1) > .5) if carre else np.zeros(k, bool); V.append(q-unit(q-X[j]+1e-9)*(np.maximum(e, 0)*(.10+.10*coin)*min(w, h)*casse)[:, None])
    V = np.array(V); us = np.clip(.5+.22*coin+.12*np.array([bruit(q, 3, g+2) for q in V]), 0, 1); Z = np.repeat(s[:, None]*L, k, 1)
    for i, b in ((0, bouts[0]), (n, bouts[1])):
        if b == 'brise': d = -t[0] if i == 0 else t[-1]; r_ = _h.uniform(-.2, 1.9, k)*max(w, h)*.8; V[i] = V[i]+d*r_[:, None]; Z[i] += r_*(-1 if i == 0 else 1); us[i] = .8
    ce = [V[0].mean(0)+(t[0]*max(w, h)*.35 if bouts[0] == 'brise' else 0), V[-1].mean(0)-(t[-1]*max(w, h)*.35 if bouts[1] == 'brise' else 0)]; q = _h.integers(0, 7); u0, u1, v0 = JOINTS[q]+.012, JOINTS[q+1]-.012, _h.random(); N = (n+1)*k; P_ = np.vstack([V.reshape(-1, 3), ce]); uv = np.stack([np.r_[np.tile(u0+(u1-u0)*pe, n+1), (u0+u1)/2, (u0+u1)/2], np.r_[v0+Z.ravel()/4.2, v0, v0+L/4.2]], 1)
    F = [[j*k+c, j*k+(c+1) % k, (j+1)*k+(c+1) % k, (j+1)*k+c] for j in range(n) for c in range(k)]+[[N, (c+1) % k, c] for c in range(k)]+[[N+1, n*k+c, n*k+(c+1) % k] for c in range(k)]; gr = np.vstack([np.repeat(t, k, 0), t[:1], t[-1:]]); T.plus(P_, F, np.stack([np.r_[us.ravel(), .3, .3], np.r_[np.ones(N), .55, .55], np.full(N+2, _h.random()), np.ones(N+2)], 1), m, uv if m == BOIS else None, gr); return X
def cercle(T, c, ax, r, w, e, m=FER, seg=22, u=None, arc=(0, 360), casse=.5, carre=None):
    """Iron hoop, or a felloe: a flat band w wide and e thick bent around the axis ax. carre: (a, b) half sides, for a square beam."""
    ax = unit(A(*ax)); u = unit(np.cross(ax, [0, 0, 1]) if abs(ax[2]) < .9 else A(1., 0, 0)) if u is None else unit(A(*u)-ax*(A(*u)@ax)); v = np.cross(ax, u); a = np.radians(np.linspace(*arc, seg+1)); g = _h.random()*30
    if carre: q = 45+90*np.arange(5); X = np.array([A(*c)+u*carre[0]*np.sign(np.cos(np.radians(k)))+v*carre[1]*np.sign(np.sin(np.radians(k))) for k in q]); X = np.vstack([np.linspace(X[i], X[i+1], 4)[:-1] for i in range(4)]+[X[-1:]])
    else: X = A(*c)+r*(np.cos(a)[:, None]*u+np.sin(a)[:, None]*v)
    n = len(X); d = unit(X-A(*c)); V = np.concatenate([np.stack([X+ax*w/2*i+d*e*j for i, j in ((-1, 0), (-1, .8), (-.8, 1), (.8, 1), (1, .8), (1, 0))], 1)]).reshape(-1, 3); V = V+d.repeat(6, 0)*(bruit(V, 3, g)*.25*e*casse)[:, None]; F = [[j*6+k, j*6+(k+1) % 6, j*6+6+(k+1) % 6, j*6+6+k] for j in range(n-1) for k in range(6)]+[[5, 4, 3, 2, 1, 0], [(n-1)*6+k for k in range(6)]]
    N = len(V); t = unit(np.gradient(X, axis=0)).repeat(6, 0); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))].repeat(6); q = _h.integers(0, 7); uv = np.stack([JOINTS[q]+.012+np.tile([0, .3, .35, .65, .7, 1], n)*(JOINTS[q+1]-JOINTS[q]-.024), _h.random()+s/4.2], 1); C = np.stack([np.clip(np.tile([.4, .7, .75, .75, .7, .4], n)+.12*bruit(V, 4, g), 0, 1), np.ones(N), np.full(N, _h.random()), np.ones(N)], 1); T.plus(V, F, C, m, uv if m == BOIS else None, t)
def clou(T, c, n, r, m=FER, h=.55):
    n = unit(A(*n)); u = unit(np.cross(n, [.3, .8, .5])); v = np.cross(n, u); w = np.linspace(0, 2*np.pi, 8)[:-1]; V = np.vstack([A(*c)+n*h*r]+[A(*c)+r*k*(np.cos(a)*u+np.sin(a)*v)+n*h*r*y for k, y in ((.62, .8), (1, -.1)) for a in w]); F = [[0, 1+i, 1+(i+1) % 7] for i in range(7)]+[[1+i, 8+i, 8+(i+1) % 7, 1+(i+1) % 7] for i in range(7)]; T.plus(V, F, np.stack([np.r_[.85, np.full(7, .75), np.full(7, .4)], np.r_[1, np.ones(7), np.full(7, .6)], np.full(15, _h.random()), np.ones(15)], 1), m)
# ------------------------------------------------------------------ wood
def roue(R=1.05, rais=10, manque=(), perdus=(), jante=.19, e=1.):
    """Cart wheel, its axle along y, centre at the origin. manque: felloes gone; perdus: spokes snapped."""
    T = Tas(); bois(T, [(0, -.30, 0), (0, .30, 0)], .40*e, .40*e, False, .5, galbe=(.8, 1, 1.05, 1, .8), nb=4); cercle(T, (0, -.24, 0), (0, 1, 0), .19*e, .07, .025*e, seg=10); cercle(T, (0, .24, 0), (0, 1, 0), .19*e, .07, .025*e, seg=10); nj = 5
    for i in range(nj):
        if i in manque: continue
        a = 360/nj; cercle(T, (0, 0, 0), (0, 1, 0), R-jante*.98, .17*e, jante, BOIS, 6, arc=(i*a+1.2, (i+1)*a-1.2), casse=.9)
        cercle(T, (0, 0, 0), (0, 1, 0), R-.01, .15*e, .028*e, FER, 6, arc=(i*a, (i+1)*a)) if i % 4 != 1 else None
    for i in range(rais):
        a = 2*np.pi*(i+.5)/rais; d = A(np.cos(a), 0, np.sin(a)); f = i in perdus; j = int((i+.5)/rais*nj) in manque; bois(T, [d*.15, d*((R-jante*.6) if not (f or j) else R*_h.uniform(.35, .7))], .105*e, .085*e, True, 1.2, ('net', 'brise' if f or j else 'net'), (0, 1, 0), nb=3)
    return T
def belier():
    """Nine metres of ram on its carriage. The nose has fallen: the front wheels gave way. Head towards -x (the player's right)."""
    T = Tas(); C = Tas(); y = 1.15; gros = lambda T, p, w, h=None, *a, **k: bois(T, p, w*1.42, (h or w)*(1.42 if (h or w) > .1 else 1.6), *a, **k)
    for s in (-1, 1): gros(C, [(3.7, s*y, 1.0), (-3.3, s*y*1.02, 1.0)], .36, .40, casse=1.3, bouts=('net', 'brise' if s > 0 else 'net'))
    for x in (3.4, 1.9, -.6, -2.9): gros(C, [(x, -y-.35, 1.22), (x+.04, y+.35, 1.22)], .26, .24, casse=1.2)
    for x, z in ((2.9, 4.25), (.35, 3.75), (-2.0, 2.75)):                                          # frames that carried the ram on its ropes
        for s in (-1, 1): gros(C, [(x+.06*s, s*y, 1.1), (x-.04, s*.20, z+.12)], .27, .25, casse=1.2, bouts=('net', 'brise' if x < 0 and s > 0 else 'net')); clou(C, (x-.16, s*(y-.12), 1.35), (-1, 0, 0), .06)
        gros(C, [(x+.18, -.92, 1.1+(z-1.1)*.42), (x+.18, .92, 1.1+(z-1.1)*.40)], .17, .2, casse=1.3)
    gros(C, [(3.45, .0, 4.42), (-.55, .02, 3.72)], .26, .28, casse=1.4, bouts=('net', 'brise'))
    for s in (-1, 1): gros(C, [(2.7, s*1.02, 1.5), (.55, s*.42, 3.35)], .16, .15, casse=1.3); gros(C, [(.2, s*1.05, 1.4), (-1.75, s*.65, 2.25)], .15, .14, casse=1.3)
    for i, x in enumerate((3.35, 3.02, 2.66, 2.35, 1.62)): gros(C, [(x, .06, 4.62-.18*(3.45-x)), (x+_h.normal()*.03, 1.02+.1*(i % 2), 2.95-.18*(3.45-x)-.12*i*(i % 2))], .30, .05, casse=2, bouts=('net', 'brise'))      # what is left of its roof
    for i, x in enumerate((3.38, 2.95, 1.2)): gros(C, [(x, -.06, 4.62-.18*(3.45-x)), (x+.04, -.95+.2*i, 3.1-.18*(3.45-x)+.2*i)], .32, .05, casse=2, bouts=('net', 'brise'))
    # the ram itself: a squared trunk, hoops, the head apart (carved)
    a, b = A(4.35, 0, 3.72), A(-4.05, 0, 1.62); d = unit(b-a); v = np.cross([0, 1, 0], d); bois(C, [a, (a+b)/2+A(0, 0, .03), b], .82, .78, casse=1.0, pas_=.45)
    for t in (.06, .22, .40, .58, .74, .90): cercle(C, a+(b-a)*t, d, 0, .20, .045, carre=(.415, .395), u=(0, 1, 0)); [clou(C, a+(b-a)*t+A(0, s*.46, 0)+v*k, (0, s, 0), .05) for s in (-1, 1) for k in (-.22, .22)]
    global TETE_BELIER; R = rot(1, -7); TETE_BELIER = (R@b+A(0, 0, .12), R@d)
    T.pose(C, (0, 0, .12), R)
    T.pose(roue(1.50, 10, (), (3,), .30, 1.7), R@A(2.65, 1.78, 1.34)+A(0, 0, .10), rot(1, 25)@rot(2, 4)); T.pose(roue(1.50, 10, (1,), (2, 5), .30, 1.7), R@A(2.65, -1.78, 1.34)+A(0, 0, .10), rot(1, 70)@rot(0, 5)); bois(T, [R@A(2.65, -2.2, 1.34)+A(0, 0, .1), R@A(2.65, 2.2, 1.34)+A(0, 0, .1)], .32, .32, False)
    T.pose(roue(1.36, 9, (0, 3), (1, 2, 6), .28, 1.7), (-2.35, 1.95, .72), rot(0, 58)@rot(1, 40)); T.pose(roue(1.36, 9, (2, 3), (4, 5, 7), .28, 1.7), (-1.7, -2.25, .16), rot(0, 84)@rot(1, 10)); bois(T, [(-2.4, -1.7, .42), (-1.95, 1.4, .72)], .32, .32, False, bouts=('brise', 'net'))
    for i in range(9): x, yy, w = _h.uniform(-3.6, 3.9), _h.choice([-1, 1])*_h.uniform(1.9, 3.0), _h.uniform(0, 3.1); d = A(np.cos(w), np.sin(w), _h.uniform(-.05, .12))*_h.uniform(.5, 1.2); bois(T, [A(x, yy, .06)-d, A(x, yy, .10)+d], .36, .09, casse=2, bouts=('brise', 'net'), haut=(0, .2, 1))
    return T
def perche(H, lean, hampe=.17, l=2.0, g=0, etoffe=True):
    """Leaning pole of a banner, its crossbar tied near the top. Returns the pole and where the cloth hangs: middle, half width, direction."""
    T = Tas(); X = bois(T, [(0, 0, -.5), (lean[0]*.45, lean[1]*.45, H*.5), (lean[0], lean[1], H)], hampe, hampe, False, .8, ('net', 'pointe' if g % 2 == 0 else 'brise'), galbe=(1.15, 1, .72), pas_=.6); p = X[-1]*.93+X[0]*.07; a = np.radians(12+g*31); d = A(np.cos(a), np.sin(a), _h.uniform(-.10, .06)); c = p-A(0, 0, .05)+unit(A(-np.sin(a), np.cos(a), 0))*hampe*.55; bois(T, [c-d*l*.62, c+d*l*.55], .085, .085, False, .8, ('net', 'brise'), nb=6)
    for s in (-.05, .03, .11): cercle(T, p+A(0, 0, s-.05), (lean[0], lean[1], H), hampe*.40, .045, .035, BOIS, 9)
    return T, (c, l, d)
def toile(L, W, g, dents, nu=20, nv=34):
    """Rag of a banner: hangs from its top edge, along x, down z. uv: x across, y 0 at the top. The shader makes it move."""
    T = Tas(); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); k = np.random.default_rng(g); w = 1-.10*v-.10*v*v; x = (u-.5)*W*w+.05*W*v*k.normal(); ph = 2.6*np.pi*2*(u+.12*np.sin(v*3+g)); y = (.055+.085*v)*np.sin(ph)*np.minimum(1, v*5+.25)+.10*v*v; z = -v*L*(1-.03*np.cos(ph))-.06*np.sin(np.pi*u)*(1-v); V = np.stack([x, y, z], -1).reshape(-1, 3); H = 1-.16*np.abs(np.interp(np.linspace(0, 1, nu), np.linspace(0, 1, 9), k.normal(size=9)))
    for _ in range(dents): c, b, p = k.random(), k.uniform(.05, .15), k.uniform(.12, .55); H = np.minimum(H, 1-p*np.clip(1-np.abs(np.linspace(0, 1, nu)-c)/b, 0, 1)**.85)
    trous = [(k.uniform(.15, .85), k.uniform(.25, .75), k.uniform(.035, .075), k.uniform(.05, .13)) for _ in range(3)]; V[:, 2] = np.maximum(V[:, 2], -np.repeat(H, nv)*L*(1+.0*V[:, 0])); m = lambda a, b: all((a-x0)**2/r0**2+(b-y0)**2/r1**2 > 1 for x0, y0, r0, r1 in trous) and b < np.interp(a, np.linspace(0, 1, nu), H); F = [[i*nv+j, (i+1)*nv+j, (i+1)*nv+j+1, i*nv+j+1] for i in range(nu-1) for j in range(nv-1) if m((i+.5)/(nu-1), (j+.3)/(nv-1))]; V = V+np.stack([bruit(V, 3, g), bruit(V, 3, g+1), 0*V[:, 0]], 1)*.02
    c = np.full(len(V), .5); T.plus(V, F, np.stack([c, .75+.25*np.sin(ph).ravel(), c*0+k.random(), c*0+1], 1), TOILE, np.stack([u, v], -1).reshape(-1, 2), np.tile([0, 0, 1.], (len(V), 1))); return T
def lance(L, g, brisee=False):
    """Pike of a giant. Its iron is a flat leaf."""
    T = Tas(); bois(T, [(0, 0, -.35), (.02*L*_h.normal(), .02*L*_h.normal(), L*.5), (0, 0, L)], .085, .085, False, .7, ('net', 'brise' if brisee else 'net'), galbe=(1, 1, .8), pas_=.7)
    if not brisee: fer_lance(T, L)
    return T
def fer_lance(T, z, e=1.):
    V = A((0, 0, .72), (.085, 0, .30), (0, .022, .30), (-.085, 0, .30), (0, -.022, .30), (.034, 0, .06), (0, .034, .06), (-.034, 0, .06), (0, -.034, .06), (.050, 0, -.16), (0, .050, -.16), (-.050, 0, -.16), (0, -.050, -.16))*e+[0, 0, z]; F = [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1]]+[[a+i, b+i, b+(i+1) % 4, a+(i+1) % 4] for a, b in ((1, 5), (5, 9)) for i in range(4)]; T.plus(V, F, np.tile([.7, 1, _h.random(), 1], (13, 1)), FER); cercle(T, (0, 0, z-.03), (0, 0, 1), .046*e, .05, .02, seg=8)
def pieux(n, g, L=1.9):
    """A row of sharpened stakes that leans over its trestle."""
    T = Tas(); l = n*.42; bois(T, [(-l/2-.3, 0, .62), (l/2+.3, .03, .58)], .17, .17, False)
    for i in range(n): x = -l/2+.42*i+.2; s = 1 if i % 2 else -1; bois(T, [(x, -s*.62, -.12), (x+_h.normal()*.06, s*L*.42, L*.72*_h.uniform(.85, 1.1))], .14, .14, False, bouts=('net', 'pointe' if _h.random() > .25 else 'brise'), nb=4)
    return T
def echelle(L, g):
    T = Tas(); [bois(T, [(s*.36, 0, 0), (s*.33+.03*s, .04*s, L*(1 if s > 0 else .78))], .11, .09, casse=1.3, bouts=('net', 'brise')) for s in (-1, 1)]
    for i in range(int(L/.52)):
        if i in (3, 6, 7) and g == 0: continue
        z = .35+i*.52
        if z < L*.76: bois(T, [(-.42, 0, z), (.42, .02, z+_h.normal()*.04)], .062, .062, False, bouts=('net', 'brise' if _h.random() < .2 else 'net'), nb=2)
    return T
def tour_siege():
    """Siege tower that fell on its knees: seen from afar, so big timbers and holes."""
    T = Tas(); B = Tas(); H = 10.5; c = 2.1; ha = {(-1, -1): 1., (1, -1): .93, (-1, 1): .72, (1, 1): .55}
    for (i, j), k in ha.items(): bois(B, [(i*c, j*c, .5), (i*c*.86, j*c*.86, H*k)], .38, .38, casse=1.4, bouts=('net', 'brise' if k < 1 else 'net'), pas_=.8)
    for n, z in enumerate((.9, 3.3, 5.7, 8.1)):
        e = c*(1-.14*z/H)
        for a, b, ok in (((-1, -1), (1, -1), z < H*.9), ((-1, 1), (1, 1), z < H*.52), ((-1, -1), (-1, 1), z < H*.7), ((1, -1), (1, 1), z < H*.52)):
            if ok: bois(B, [(a[0]*(e+.25 if a[1] == b[1] else e), a[1]*(e if a[1] == b[1] else e+.25), z), (b[0]*(e+.25 if a[1] == b[1] else e), b[1]*(e if a[1] == b[1] else e+.25), z)], .27, .30, casse=1.4, pas_=.8)
        if n < 3: q = -1 if n % 2 else 1; bois(B, [(q*e, -e, z), (-q*e*.95, -e*.95, z+2.3)], .2, .2, casse=1.4, pas_=.8); bois(B, [(-e, q*e, z), (-e*.95, -q*e*.95 if n < 2 else 0, z+2.3 if n < 2 else z+1.2)], .2, .2, casse=1.4, bouts=('net', 'net' if n < 2 else 'brise'), pas_=.8)
        for x in np.arange(-e, e, .42):
            if _h.random() < .55 and n < 3: bois(B, [(x+.2, -e*.9, z+.2), (x+.2, e*_h.uniform(.1, .95), z+.2)], .36, .07, casse=2, bouts=('net', 'brise'), pas_=.9)
    for f, y, z0, z1 in ((0, -1, .7, 5.4), (1, -1, 5.0, 9.2)):
        for x in np.arange(-c*.95, c*.9, .46):
            if _h.random() < .72: k = _h.uniform(.55, 1); bois(B, [(x+.2, y*(c+.24-.03*z0), z0+_h.uniform(0, .5)), (x+.2, y*(c+.24-.03*z1), z0+(z1-z0)*k)], .40, .07, casse=2.2, bouts=('brise', 'brise'), haut=(0, 1, 0), pas_=.8)
    for x in np.arange(-c*.95, c*.9, .46):
        if _h.random() < .6: bois(B, [(-c-.2, x+.2, .7), (-c-.1, x+.2, _h.uniform(2.2, 5.6))], .40, .07, casse=2.2, bouts=('net', 'brise'), haut=(1, 0, 0), pas_=.8)
    T.pose(B, (0, 0, -.55), rot(1, 13)@rot(0, 9)); T.pose(roue(1.15, 10, (1,), (2, 3)), (2.9, 1.0, .75), rot(2, 90)@rot(0, 20)); T.pose(roue(1.15, 10, (3, 4), (7,)), (-.6, 3.4, .22), rot(0, 80)); bois(T, [(-3.4, 2.6, .15), (.8, 4.4, .25)], .34, .34, casse=1.4, bouts=('brise', 'net')); bois(T, [(3.6, -.6, .1), (5.0, 2.8, .8)], .30, .30, casse=1.4, bouts=('brise', 'brise')); return T
# ------------------------------------------------------------------ carved iron: slow, once, kept in travail/fer.npz
def rouille(g, d, graine, piqure=.006, morsure=.02):
    """Iron that slept in the rain: pits, edges eaten, flakes lifted. Returns the field and its wear."""
    r = max(.02, 2*g.h); conv = np.clip(g.flou(d, r)-d, -r, r); n = g.bruit(.22, graine, 3); m = g.bruit(.055, graine+1, 2); e = d+np.clip(conv, 0, 1)*pas(-.1, .6, n)*1.3+piqure*np.maximum(m, 0)*pas(-.2, .5, n)+morsure*pas(.45, .8, n+.3*m)*pas(.0, r*.2, conv); return e
def epee():
    """10.5 m of sword, planted. z 0 is the ground."""
    g = Grille((-2.25, -.55, -.7), (2.25, .55, 10.85), .020); X, Y, Z = g.X, g.Y, g.Z; k = np.random.default_rng(12)
    w = np.interp(Z, [-.7, 6.6], [.56, .66]); ep = .185; a = np.abs(X); prof = np.minimum((w-a)*.62+.012, ep); gout = .075*pas(.20, .05, a)*pas(1.2, 1.9, Z)*pas(6.9, 6.3, Z); lame = np.maximum(np.maximum(np.abs(Y)-prof+gout, a-w), np.maximum(-.75-Z, Z-6.9))
    dents = [(1, 1.35, .20, .16), (-1, 2.15, .13, .10), (1, 2.95, .10, .08), (-1, 3.45, .30, .22), (1, 4.35, .16, .13), (1, 4.72, .09, .08), (-1, 5.1, .10, .08), (-1, 5.9, .18, .11), (1, 5.85, .11, .10)]
    for s, z, p, l in dents: lame = np.maximum(lame, (p-(w-s*X)-np.abs(Z-z-.4*(w-s*X)*k.uniform(-1, 1))*p/l*1.0)*.7)
    fissure = np.maximum(np.abs(Z-3.45-.35*(X+.5)-.05*np.sin(X*17))-.012, np.maximum(-X-.62, X+.02)); lame = np.maximum(lame, -np.maximum(fissure, .06-np.abs(Y)))
    zg = 7.06-.10*pas(.5, 1.7, a); h = .19+.07*pas(.9, .2, a)+.13*pas(1.35, 1.72, a); garde = np.maximum(np.maximum(np.abs(Z-zg)-np.minimum(h, (2.02-a)*.85), np.abs(Y)-.20-.05*pas(1.3, 1.7, a)-.05*pas(.5, .2, a)), a-2.0); garde = np.maximum(garde, (np.abs(Z-zg)+np.abs(Y)-.44-.10*pas(1.3, 1.7, a))*.7); ecu = np.maximum(np.maximum(a-.42, np.abs(Y)-.30), (a+np.abs(Z-6.98)-.70)*.7); ecu = np.maximum(ecu, -np.maximum(np.abs(np.sqrt(X**2+(Z-6.98)**2)-.235)-.028, .275-np.abs(Y)))
    zz = Z; th = np.arctan2(Y, X); fil = .022*np.abs(np.sin((zz*7.5+th*.5)*np.pi)); r = np.interp(Z, [7.2, 7.6, 8.4, 9.3, 9.55], [.19, .185, .215, .165, .19]); fus = np.maximum(np.sqrt(X**2+(Y*1.18)**2)-r-fil, np.maximum(7.1-Z, Z-9.62))
    for z, q in ((7.42, .035), (8.42, .03), (9.44, .04)): fus = np.minimum(fus, np.maximum(np.sqrt(X**2+(Y*1.15)**2)-r-.02-q, np.abs(Z-z)-.055))
    pom = np.maximum(g.ellipse((0, 0, 10.02), (.47, .33, .47)), np.abs(Y)-.27); pom = np.maximum(pom, -np.maximum(np.abs(np.sqrt(X**2+(Z-10.02)**2)-.25)-.03, .235-np.abs(Y))); pom = np.minimum(pom, np.maximum(np.sqrt(X**2+Y**2)-.13, np.abs(Z-10.5)-.10)); d = doux(doux(lame, np.minimum(garde, ecu), .02), np.minimum(fus, pom), .02); return g, rouille(g, d, 3, .012, .035)
def tete_belier():
    """Iron block of the ram, blunt, its nose along -x; origin where the wood enters it."""
    g = Grille((-1.55, -.80, -.80), (.55, .80, .80), .016); X, Y, Z = g.X, g.Y, g.Z; m = np.maximum(np.abs(Y), np.abs(Z)); n = np.abs(Y)+np.abs(Z); corps = np.maximum(np.maximum(m-.60, n-1.04), np.maximum(-1.18-X, X-.12)); nez = np.maximum(np.maximum(m-.70, n-1.20), np.maximum(-1.34-X+.22*m, X+.78)); col_ = np.maximum(np.maximum(m-.66, n-1.13), np.abs(X-.05)-.10); d = np.minimum(np.minimum(corps, nez), col_); d = np.maximum(d, -np.maximum(np.abs(np.abs(X+.48)-.012)-.010, .585-m))
    for y in (-.40, .40):
        for z in (-.40, .40): d = np.minimum(d, g.ellipse((-1.27, y, z), (.07, .10, .10)))
    for x in (-.28, -.62):
        for s in (-1, 1):
            for z in (-.30, .30): d = np.minimum(d, g.ellipse((x, s*.60, z), (.07, .05, .07))); d = np.minimum(d, g.ellipse((x, z, s*.60), (.07, .07, .05)))
    return g, rouille(g, d, 7, .012, .05)
def bouclier(sorte):
    """Round shield, 2.1 m, or a long one of 2.6: planks, iron rim, boss. Lies on z, face up."""
    g = Grille((-1.2, -1.45, -.25), (1.2, 1.45, .45), .014); X, Y, Z = g.X, g.Y, g.Z; R = np.sqrt(X**2+Y**2); e = R-1.04 if sorte == 0 else np.maximum(np.maximum(np.abs(X)-.72, Y-1.22), (np.abs(X)*.86+np.maximum(-Y, 0)*.52-.86)); bomb = .20*(1-np.minimum(R/1.2, 1)**2) if sorte == 0 else .16*(1-np.minimum(np.abs(X)/.85, 1)**2)
    joint = np.abs(np.mod(X+.13+.01*np.sin(Y*3), .26)-.13); d = np.maximum(np.abs(Z-bomb)-.034+.016*pas(.012, .004, .13-joint), e); d = np.minimum(d, np.maximum(np.abs(Z-bomb)-.058, np.abs(e+.055)-.055)); d = np.minimum(d, np.maximum(np.minimum(np.sqrt((X/.30)**2+(Y/.30)**2+((Z-bomb)/.19)**2)-1, 5)*.19, bomb-Z)); d = np.minimum(d, np.maximum(R-.38, np.abs(Z-bomb)-.052)); 
    if sorte == 1: d = np.minimum(d, np.maximum(np.minimum(np.abs(X), np.abs(Y-.1))-.055, np.maximum(np.abs(Z-bomb)-.054, e)))
    for a in np.arange(12)*np.pi/6: c = (np.cos(a)*.985, np.sin(a)*.985) if sorte == 0 else None; d = np.minimum(d, g.ellipse((c[0], c[1], .20*(1-(.985/1.2)**2)+.055), (.035, .035, .026))) if c else d
    k = 2.6 if sorte == 0 else -.4; fend = np.abs(X*np.cos(k)+Y*np.sin(k)-.35-.05*np.sin(Y*9)-.03*np.sin(X*23))-.035*np.clip((R-.3)*2, 0, 1); d = np.maximum(d, -np.maximum(fend, .30-(X*np.sin(k)-Y*np.cos(k)))); bite = np.sqrt((X-.95)**2+(Y-.55)**2)-.30-.05*np.sin(np.arctan2(Y-.55, X-.95)*7); d = np.maximum(d, -bite) if sorte == 0 else np.maximum(d, -(np.sqrt((X+.75)**2+(Y-1.1)**2)-.42-.05*np.sin(np.arctan2(Y-1.1, X+.75)*8))); return g, rouille(g, d, 9+sorte, .007, .02)
def heaume(quoi, e=4.3):
    """Helmet of one of the giants, empty, 1 m high: the one the statues wear."""
    from statues import Repos, casque; r = Repos(.004).vue((-.17, -.27, 1.40), (.17, .20, 1.80)); r.pieces = []; casque(r, quoi); _, V, F, _ = r.pieces[0]; g = Grille(V.min(0)-.02, V.max(0)+.02, .004); d = g.de(V, F, 12); n = np.maximum(r.l2, 0)*0; dedans = Grille.de(g, *creux(r), 12); d = np.maximum(d, -dedans); g2 = Grille((0, 0, 0), (1, 1, 1), 1.); g2.h = .004*e; g2.i0 = g.i0; g2.n = g.n; g2.axes = [a*e for a in g.axes]; g2.X, g2.Y, g2.Z = g2.axes[0][:, None, None], g2.axes[1][None, :, None], g2.axes[2][None, None]; return g2, rouille(g2, d*e, 21, .006, .02)
def creux(r): P, Q = r.g.maille(np.maximum(r.l2-.006, 1.42-r.g.Z)); return P, np.vstack([Q[:, :3], Q[:, [0, 2, 3]]])
def fer():
    s = {}
    for n, (g, d) in (('Epee', epee()), ('Tete_Belier', tete_belier()), ('Bouclier_A', bouclier(0)), ('Bouclier_B', bouclier(1)), ('Casque_A', heaume('barbute')), ('Casque_B', heaume('cimier'))):
        P, Q = g.maille(d); net = g.flou(d, max(.02, g.h*2))-d; P0 = P.copy()
        if n.startswith('Casque'): P[:, 2] -= P[:, 2].min(); P[:, 1] -= P[:, 1].mean()
        s |= {n+'_P': P, n+'_Q': Q, n+'_U': np.clip(.5+g.lire(net, P0)*(22 if n == 'Epee' else 30), 0, 1)}; print('fer', n, len(Q), P.min(0).round(2), P.max(0).round(2))
    np.savez(TR+'/fer.npz', **s)
# ------------------------------------------------------------------ stone
def rocher(t, g_, h=None, tris=700):
    """Broken rock: a few beds of stone, each snapped along its own steep breaks, so that it steps down like a stair. t: half sizes."""
    k = np.random.default_rng(g_); t = A(*t); h = h or max(t)/30; g = Grille(-t*1.3, t*1.3, h); d = np.full(g.n, 9., np.float32); nb = 1 if t[2] < .2 else k.integers(3, 5); R = euler(k.normal()*9, k.normal()*9, 0); az = np.sort(k.uniform(0, 2*np.pi, 7)+np.arange(7)*.9); z = np.linspace(-1, 1, nb+1)*t[2]
    for i in range(nb):
        n = R@A(0, 0, 1.); m = R@unit(A(k.normal()*.10, k.normal()*.10, 1.)); e = np.maximum(g.plan(n*(z[i+1]-k.uniform(0, .10)*t[2]), m), g.plan(n*(z[i]-.05), -n)); r = 1.-.36*(i/max(nb-1, 1))**1.4; o = A(k.normal()*.10, k.normal()*.10, 0)*t*(i > 0)
        for a in az: q = a+k.normal()*.22; v = A(np.cos(q), np.sin(q), 0); e = np.maximum(e, g.plan(R@(o+v*t*r*k.uniform(.72, 1.)), R@unit(v/t*t.min()+A(0, 0, k.uniform(-.05, .40)))))
        d = np.minimum(d, e)
    e = max(t); c = g.flou(d, h*1.6)-d; d = d+np.clip(c, 0, 1)*.55+g.bruit(e*.40, g_, 3)*e*.030+g.bruit(e*.11, g_+1, 2)*e*.013; P, Q = g.maille(d); return P, Q, np.clip(.5+c_lire(g, d, P, h*2)*9/e, 0, 1), tris
def c_lire(g, d, P, r): return g.lire(g.flou(d, r)-d, P)
def eboulis(R0, R1, nb, g_, h=.030, haut=.95):
    """Ground broken upwards by what fell in it: plates of paving that stand up around it, and what crumbled between them."""
    k = np.random.default_rng(g_); g = Grille((-R1-.8, -R1-.8, -.35), (R1+.8, R1+.8, haut+.75), h); d = np.full(g.n, 1., np.float32)
    for i in range(nb):
        a = 2*np.pi*(i+k.uniform(-.3, .3))/nb; r = k.uniform(R0, R1); l = 1-(r-R0)/(R1-R0); t = A(k.uniform(.35, .75), k.uniform(.40, .85), k.uniform(.13, .24)); R = rot(2, np.degrees(a)+k.normal()*14)@rot(1, -(18+38*l+k.normal()*8))@rot(0, k.normal()*9); c = A(np.cos(a)*r, np.sin(a)*r, .02+.40*l*haut); f, s = g.coupe(c-1.15, c+1.15); e = f.boite(c, t, R, .02); 
        for _ in range(3): n = R@unit(A(k.normal(), k.normal(), .15)); e = np.maximum(e, f.plan(c+n*k.uniform(.28, .6)*t[:2].max(), n))
        d[s] = np.minimum(d[s], e)
    for i in range(nb*2): a, r, t = k.uniform(0, 6.3), k.uniform(R0*.6, R1+.5), k.uniform(.10, .30); c = A(np.cos(a)*r, np.sin(a)*r, k.uniform(-.05, .12)+.25*max(0, 1-r/R1)); f, s = g.coupe(c-.5, c+.5); e = f.boite(c, A(t, t*k.uniform(.6, 1), t*k.uniform(.4, .7)), euler(*k.uniform(-40, 40, 3)), .012); d[s] = np.minimum(d[s], np.maximum(e, f.plan(c+A(0, 0, t*.3), unit(k.normal(size=3)*[1, 1, .3]+[0, 0, 1]))))
    x = np.sqrt(g.X**2+g.Y**2); d = np.minimum(d, g.Z-.42*haut*pas(R1*1.0, R0*.6, x)+.10*pas(R1-.3, R1+.5, x)+.05*g.bruit(.5, g_+3, 2)); d = np.maximum(d, x-R1-.7); c = g.flou(d, h*2)-d; d = d+np.clip(c, 0, 1)*.7+g.bruit(.30, g_, 3)*.022+g.bruit(.08, g_+1, 2)*.008; P, Q = g.maille(d); u = np.clip(.5+c_lire(g, d, P, h*2)*10, 0, 1); f = P[Q].mean(1)[:, 2] > -.25; Q = Q[f]; k = np.unique(Q); r = -np.ones(len(P), int); r[k] = np.arange(len(k)); return P[k], r[Q], u[k]
def pierre_legere(nom, P, Q, u, tris, id_=None):
    """Carved stone without a texture of its own: its wear is kept in its vertices."""
    h = jeu.objet(nom+'_fin', P, Q, C=np.stack([u, u, u, np.ones(len(u))], 1), aire=1); me = jeu.alleger(h, tris); V = np.array([v.co for v in me.vertices]); F = [p.vertices[:] for p in me.polygons]; from mathutils.kdtree import KDTree; k = KDTree(len(P)); [k.insert(p, i) for i, p in enumerate(P)]; k.balance(); w = np.array([np.mean([u[i] for _, i, _ in k.find_n(v, 9)]) for v in V]); x = h.data; bpy.data.objects.remove(h); bpy.data.meshes.remove(x); bpy.data.meshes.remove(me); i = np.floor(V*A(1.1, 1.1, .6)).astype(int); ids = np.full(len(V), id_ if id_ is not None else _h.random()); o = jeu.objet(nom, V, F, C=np.stack([w, np.ones(len(V)), ids, np.ones(len(V))], 1), aire=1); print(f'{nom:14s} {len(F):6d} triangles'); return o
# ------------------------------------------------------------------ all of it
def modele():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    z = np.load(TR+'/fer.npz'); L = jeu.atlas('Fer', [(n, z[n+'_P'], z[n+'_Q'], z[n+'_U'], t) for n, t in (('Epee', 15000), ('Tete_Belier', 3200), ('Bouclier_A', 2600), ('Bouclier_B', 2200), ('Casque_A', 2600), ('Casque_B', 2600))], FER, DEPOT, marge=.004, cage=.09); O = {o.name: o for o in L}
    belier().objet('Belier'); O['Tete_Belier'].location = TETE_BELIER[0]; d = TETE_BELIER[1]; O['Tete_Belier'].rotation_euler = (0, np.arctan2(d[2], -d[0]), 0)
    # the head becomes a part of the ram: same mesh, two materials more
    b, t = bpy.data.objects['Belier'], O['Tete_Belier']; bpy.context.view_layer.update(); t.data.transform(t.matrix_world); t.matrix_world.identity(); t.location = (0, 0, 0); t.rotation_euler = (0, 0, 0)
    for n, H, lean, g, L_, W in (('Banniere_A', 8.2, (.9, .5), 0, 4.0, 1.7), ('Banniere_B', 6.6, (-1.0, -.4), 1, 3.1, 1.5), ('Banniere_C', 7.4, (1.7, .2), 2, 3.6, 1.6)): T, (c, l, d) = perche(H, lean, g=g, l=W); d = d*A(1, 1, .4); a = np.degrees(np.arctan2(d[1], d[0])); T.pose(toile(L_, W, 40+g, 4+g), c-A(0, 0, .06), rot(2, a)); T.objet(n)
    for i, (L_, b) in enumerate(((5.2, False), (4.3, False), (3.0, True))): lance(L_, i, b).objet('Lance_'+'ABC'[i])
    pieux(6, 0).objet('Pieux_A'); pieux(4, 1, 2.3).objet('Pieux_B'); echelle(5.4, 0).objet('Echelle_A'); echelle(3.2, 1).objet('Echelle_B'); tour_siege().objet('Tour')
    pierre_legere('Talus', *eboulis(.7, 2.7, 11, 83, .036, .42), 2400)
    for i, (t, n) in enumerate((((1.1, .8, .75), 900), ((.75, .6, .42), 600), ((1.5, 1.1, .55), 1100), ((.42, .33, .26), 260))): P, Q, u, _ = rocher(t, 50+i); pierre_legere('Roc_'+'ABCD'[i], P, Q, u, n)
    P, Q, u = eboulis(.75, 2.3, 15, 60); pierre_legere('Souche', P, Q, u, 5200); P, Q, u = eboulis(.2, 1.3, 8, 61, haut=.55); pierre_legere('Souche_B', P, Q, u, 1500)
    # kit that announces the field: light, no place in the atlas
    for n, m, R, k, e in (('Semis_Bouclier', 'Bouclier_A', rot(0, 62)@rot(2, 40), 1050, .9), ('Semis_Casque', 'Casque_B', rot(0, 24)@rot(1, 20), 640, .9)): P = z[m+'_P']*e@R.T; P[:, 2] -= P[:, 2].min()+(.55 if 'Bou' in n else .28); o = pierre_legere(n, P, z[m+'_Q'], z[m+'_U'], k); o.data.materials.clear(); o.data.materials.append(bpy.data.materials[FER]); o.data.uv_layers['UV'].data.foreach_set('uv', np.full(2*len(o.data.loops), -1.))
    T = Tas(); bois(T, [(0, 0, -.3), (.35, .1, 1.5), (.75, .2, 2.7)], .16, .16, False, .9, ('net', 'brise'), nb=4); r = toile(1.5, .8, 77, 5, 12, 16); T.pose(r, (.80, .06, 2.45), rot(2, 70)@rot(0, 8)); cercle(T, (.72, .19, 2.45), (.3, .1, 1), .075, .05, .035, BOIS, 8); T.objet('Semis_Perche'); pieux(3, 5, 1.7).objet('Semis_Pieux')
    bpy.ops.wm.save_as_mainfile(filepath=TR+'/siege.blend')
def cuire():
    bpy.ops.wm.open_mainfile(filepath=TR+'/siege.blend'); D = bpy.data.objects; bpy.context.view_layer.update(); jeu.cuire([D['Belier'], D['Tete_Belier']], CAP, ciel=2., sol=0); jeu.cuire([D['Epee']], CAP, [D['Souche']], sol=0, ciel=2.); jeu.cuire([D['Souche']], CAP, [D['Epee']], sol=-.4, ciel=1.5)
    for o in D:
        if o.name not in ('Belier', 'Tete_Belier', 'Epee', 'Souche'): jeu.cuire([o], CAP, sol=None if o.name.startswith(('Ban', 'Lan', 'Casque', 'Bouc')) else 0, ciel=1.5)
    bpy.ops.wm.save_as_mainfile(filepath=TR+'/siege.blend')
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if 'fer' in a: fer()
    if 'modele' in a: modele()
    if 'cuire' in a: cuire()
    if 'fbx' in a: bpy.ops.wm.open_mainfile(filepath=TR+'/siege.blend'); jeu.fbx(DEPOT+'/Assets/Orc/Modele/Acte1_Vaincus.fbx', TR+'/siege.blend')
