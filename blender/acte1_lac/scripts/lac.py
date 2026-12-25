"""Act 1: the drowned forest of the lake (Lac) and the ash forest with its shard of the Moon (Cendre). Blender 5.2, windowless:
  Blender -b --python lac.py -- modele cuire json fbx texture     (then voir.py for a look; ORC_DEPOT: folder of the game when this file is not in its blender/)
Noise, heaps of triangles, worn blocks and antler tubes come from the gate: porte_ramures/scripts/porte.py.
Space of a place: x right, y towards the way out, z up, metres; the export turns it into Unity's x right, z towards the way out. Trunks are modelled standing even when they lie: the shader needs their fibre along the height.
Vertex colour: R wear (.5 none, above: ridge, below: hollow), G sky seen, B number of the piece, A share of the fill light. uv: x what the skin is (bark; crust of the Moon; root of a blade), y glow of the shard."""
import bpy, os, sys, json, numpy as np
from mathutils import Matrix, Vector, Euler
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI+'/../../porte_ramures/scripts')
from porte import Tas, bruit, fbm, rot, tube, bloc, objet
TR = ICI+'/../travail'; DEPOT = os.path.abspath(os.environ.get('ORC_DEPOT', ICI+'/../../..')); TAU = 2*np.pi
MATS = {'Lac': ('Noye', 'Dalle', 'Os', 'Herbe'), 'Cendre': ('Brule', 'Pierre', 'Eclat')}
lis = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
ecart = lambda a, b: np.abs((a-b+np.pi) % TAU-np.pi)

# ------------------------------------------------------------------ wood
def grille(T, P, U, C, S, m, ferme=True):
    """Rings of points (rings, sides, 3), bottom to top, closed at the end on their centre."""
    k, c = P.shape[:2]; i = np.arange(k-1)[:, None]*c+np.arange(c); j = np.arange(k-1)[:, None]*c+(np.arange(c)+1) % c; F = np.stack([i, j, j+c, i+c], 2).reshape(-1, 4); V = P.reshape(-1, 3); C = C.reshape(-1, 4); U = U.reshape(-1, 2)
    if ferme: n = len(V); d = (k-1)*c; a = np.arange(c); V = np.vstack([V, V[d:].mean(0)]); C = np.vstack([C, C[d:].mean(0)]); U = np.vstack([U, U[d:].mean(0)]); F = np.vstack([F, np.stack([d+a, d+(a+1) % c, np.full(c, n), np.full(c, n)], 1)])
    T.plus(V, F, C, m, U)
def usure(D, gain):
    """How far a point stands out of its neighbours, on the grid."""
    f = sum(np.roll(D, s, 1) for s in (-2, -1, 1, 2))/4; g = np.pad(D, ((2, 2), (0, 0)), 'edge'); return np.clip(.5+(D-(f+(g[:-4]+g[4:])/2)/2)*gain, 0, 1)
def lame(T, P, l, e, u, m=0, us=.6, peau=0.):
    """Strip with a thickness along points P: hanging bark, splinter. l, e: half width, half thickness at each point. u: side."""
    P = np.array(P, float); k = len(P); l = np.broadcast_to(l, k); e = np.broadcast_to(e, k); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.array(u, float); s = u-t*(t@u)[:, None]; s /= np.linalg.norm(s, axis=1, keepdims=True); n = np.cross(t, s)
    V = np.stack([P-s*l[:, None], P-n*e[:, None], P+s*l[:, None], P+n*e[:, None]], 1); C = np.tile([us, 1, .5, 1.], (k, 4, 1)); C[:, 1] = .75; C[..., 2] = (abs(P[0].sum())*7.3) % 1; grille(T, V, np.tile([peau, 0.], (k, 4, 1)), C, None, m)
def tronc(T, H, R, g, C=36, K=46, brise=.22, ecorce=.55, fuite=.42, racines=6, moignons=3, lambeaux=4, pointes=4, penche=.35, m=0):
    """A drowned tree without its branches: fluted trunk on spread roots, bark left in plates, long splits, a top torn into teeth, hollow inside."""
    h = np.random.default_rng(g); w = np.linspace(0, TAU, C, endpoint=False); base = H*(1-brise); P = [(h.uniform(0, TAU), h.uniform(.25, .80), (h.uniform(.12, .75) if brise < .3 else h.uniform(.35, .95))*H*brise) for _ in range(pointes+3)]; P[0] = (P[0][0], h.uniform(.55, .85), H*brise); P[1] = (P[0][0]+h.choice([-1, 1])*h.uniform(.5, .9), h.uniform(.35, .6), H*brise*h.uniform(.5, .8))
    dents = np.max([a*np.clip(1-ecart(w, c)/l, 0, 1)**.8 for c, l, a in P], 0)+np.abs(h.normal(size=C))*.14*min(1, H/6); t = np.linspace(0, 1, K); t = t+.05*np.sin(TAU*t)*(-1); z = np.where(t < .82, -.7+t/.82*(base+.7), base)[:, None]+np.clip((t-.82)/.18, 0, 1)[:, None]*dents; W = np.broadcast_to(w, z.shape); q = np.stack([np.cos(W), np.sin(W), 0*z], 2); q[..., 2] = z
    pl = lambda a, b, s, n=3: fbm((q*[a, a, b]).reshape(-1, 3), 1, g+s, n).reshape(z.shape); z1 = np.clip(z, 0, None)
    lob = sum(a*np.sin(n*W+p+.10*z*s) for n, a, p, s in ((2, .05, h.uniform(0, 6), .5), (3, .06, h.uniform(0, 6), 1), (5, .05, h.uniform(0, 6), -1), (8, .035, h.uniform(0, 6), 1)))
    rac = [(i*TAU/racines+h.normal()*.28, h.uniform(.35, .75)*(1 if C > 40 else .6), h.uniform(.16, .26) if C > 40 else h.uniform(.26, .34)) for i in range(racines)]; pied = sum(a*np.exp(-(ecart(W, c)/l)**2) for c, a, l in rac)*np.exp(-z1/(R*.55))+.09*np.exp(-z1/(R*1.2))
    nu = lis(pl(1.1, .22, 1)+.30*lis(z/H, .3, 1)-.25*np.exp(-z1/1.2)+(ecorce-.5)*-1.6, -.10, .02); cot = np.abs(pl(C/21, .30, 3, 2)); fib = pl(C/14, .16, 6, 2)                                                 # 1: bare wood
    fente = 0
    for _ in range(3): c0, z0, l = h.uniform(0, TAU), h.uniform(.0, .55)*H, h.uniform(.10, .17); c = c0+.35*bruit(np.stack([0*z.ravel(), z.ravel()*.35, 0*z.ravel()+_], 1), 1, g).reshape(z.shape); fente = np.maximum(fente, np.exp(-(ecart(W, c)/l)**2)*lis(z, z0, z0+1.2)*(1 if h.random() < .6 else lis(-z, -z0-H*.4, -z0-H*.25)))
    D = (1-nu)*(.045+.20*np.clip(cot, 0, .45)*2)*min(1, R)+nu*.045*fib-fente*R*.17; r = R*((1-fuite*np.clip(z/H, 0, 1))*(1+lob)+pied)+D; r *= (1-.55*np.clip((z-base)/np.maximum(dents, .2), 0, 1)**1.6*np.clip(dents/(H*brise), .15, 1))*(1-.16*lis(z, base*.72, base)); r += .012*R*h.normal(size=z.shape)
    axe = np.stack([bruit(np.stack([0*z.ravel()+k*9, z.ravel()*.16, 0*z.ravel()], 1), 1, g+20).reshape(z.shape) for k in (0, 1)], 2)*penche*lis(z, 0, H*.7)[..., None]*min(1, H/8); X = np.stack([np.cos(W)*r, np.sin(W)*r, z], 2); X[..., :2] += axe
    us = usure(D, 9); col = np.stack([us, np.clip(1-.7*fente-.5*np.clip(.5-us, 0, 1), .1, 1), np.full(z.shape, h.random()), np.ones(z.shape)], 2); uv = np.stack([1-nu, 0*z], 2)
    # over the teeth and down into the hollow heart
    A = X[-1]; ce = np.r_[A[:, :2].mean(0), 0]; I = [ce+(A-ce)*[f, f, 0]+np.stack([0*w, 0*w, zz], 1) for f, zz in ((.80, A[:, 2]-.10-.10*dents), (.62, base-.25+.35*dents+.2*h.normal(size=C)), (.30, np.full(C, base-.9)+.3*h.random(C)))]; ci = np.stack([np.full(C, .62), np.full(C, .8), np.full(C, .4), np.ones(C)], 1); cs = [ci, ci*[.7, .35, 1, 1], ci*[.5, .08, 1, 1]]
    grille(T, np.concatenate([X, I]), np.concatenate([uv, np.zeros((3, C, 2))]), np.concatenate([col, cs]), None, m)
    def peau(a, zz): j = int(np.argmin(np.abs(z[:int(K*.82)].mean(1)-zz))); return X[j, int(a/TAU*C) % C]
    for _ in range(moignons):                                                              # stumps of branches, snapped
        a, zz = h.uniform(0, TAU), h.uniform(.35, .78)*H; p = peau(a, zz); d = np.array([np.cos(a), np.sin(a), h.uniform(.1, .7)]); l = h.uniform(.25, .75)*min(1, H/9); r0 = h.uniform(.07, .15)*min(1, R/.8); tube(T, [p-d*.3, p+d*.04, p+d*l*.6+[0, 0, .03], p+d*l, p+d*(l+.05)], [r0*1.9, r0*1.1, r0*.80, r0*.62, r0*.08], 7, 9, m, cretes=.2, g=g+_)
    for _ in range(lambeaux):                                                              # bark that hangs from the trunk
        a, zz = h.uniform(0, TAU), h.uniform(.30, .80)*base; l = h.uniform(.7, 1.9)*min(1, H/9); b = h.uniform(.10, .30); y = np.linspace(0, 1, 7); q0 = np.array([peau(a, zz-l*k) for k in y]); d = np.array([np.cos(a), np.sin(a), 0]); lame(T, q0+d*(.01+b*y[:, None]**2.2)-np.array([0, 0, 1])*y[:, None]*0, np.interp(y, [0, .15, .7, 1], [.03, .09, .07, .01])*h.uniform(.8, 1.5), .016, (-np.sin(a), np.cos(a), 0), m, .55, 1)
    for _ in range(pointes):                                                               # splinters of the heart
        a, f = h.uniform(0, TAU), h.uniform(.35, .7); p = np.r_[ce[:2]+(A[int(a/TAU*C) % C, :2]-ce[:2])*f, base-.5]; hh = h.uniform(.5, 1.3)*max(H*brise*.7, .6)+.3; y = np.linspace(0, 1, 4)[:, None]; lame(T, p+y*[h.normal()*.08, h.normal()*.08, hh], np.array([.16, .12, .07, .004])*min(1, R*1.4), np.array([.08, .06, .035, .003])*min(1, R*1.4), (np.cos(a+1.5), np.sin(a+1.5), 0), m, .72, 0)
    return X
def fleche(T, o, H, r0, g, C=14, K=24, dev=(0, 0), m=0, z0=-.5, galbe=2.1, fin=.70):
    """One spike of a burnt trunk: it narrows in steps, where splinters fell off; each splinter left ends in a point against the heart of the wood."""
    h = np.random.default_rng(g); w = np.linspace(0, TAU, C, endpoint=False)+h.uniform(0, 6); t = np.linspace(0, 1, K)**.92; z = z0+t*(H-z0); Z, W = np.meshgrid(z, w, indexing='ij'); y = np.clip(Z/H, 0, 1); q = np.stack([np.cos(W), np.sin(W), Z], 2); pl = lambda a, b, s, n=2: fbm((q*[a, a, b]).reshape(-1, 3), 1, g+s, n).reshape(Z.shape)
    n = h.integers(4, 7); sec = np.zeros(C); a0 = h.uniform(0, TAU); bouts = np.linspace(.24, .93, n)[h.permutation(n)]+h.normal(size=n)*.04
    for i in range(n): e = ecart(w, a0+i*TAU/n+h.normal()*.2)/(np.pi/n); sec = np.maximum(sec, (bouts[i]*H-(.5+1.9*r0)*np.clip(e, 0, 2)**1.2)*(e < 1.25))
    marche = lis(Z, (sec-.06)[None], (sec+.16)[None]); reste = 1-marche.mean(1, keepdims=True); r = r0*(1-.26*y)*(1-fin+fin*reste**.8)*(1-.38*marche)*np.clip((1-y)/(1-.86), 0, 1)**.7*(1-y**galbe*.5)+.012; cot = np.abs(pl(4.2, .7, 1)); D = .13*r0*np.clip(cot, 0, .6)*2-.10*r0*lis(np.abs(pl(2.1, .10, 5)), .10, .0)+.05*r0*pl(2.5, 2.2, 8, 2)+.045*r0*h.normal(size=Z.shape); r = (r+D*(1-y)**.5)*(1+.10*np.sin(3*W+a0))+.40*r0*np.exp(-np.clip(Z, 0, None)/(r0*1.5))*(.6+.6*np.sin(5*W+a0))
    X = np.stack([np.cos(W)*r+o[0]+dev[0]*y**1.4*H, np.sin(W)*r+o[1]+dev[1]*y**1.4*H, Z], 2); us = np.clip(usure(D, 14)+.18*(marche*(1-marche)*4), 0, 1); grille(T, X, np.zeros(Z.shape+(2,)), np.stack([us, np.clip(.55+.45*(us*1.4), 0, 1), np.full(Z.shape, h.random()), np.ones(Z.shape)], 2), None, m); return X
def pieu(T, H, R, g, n=4, C=14, K=24, branches=1, pied=4, m=0):
    """A burnt trunk, split into spikes of uneven height that share one foot."""
    h = np.random.default_rng(g); fleche(T, (0, 0), H, R*.80, g, C+4, K+8, h.normal(size=2)*.03, m); a0 = h.uniform(0, TAU)
    for i in range(n): a = a0+i*TAU/n+h.normal()*.3; d = R*h.uniform(.45, .85); fleche(T, (np.cos(a)*d, np.sin(a)*d), H*h.uniform(.22, .78), R*h.uniform(.34, .58), g*31+i, C, K, np.array([np.cos(a), np.sin(a)])*h.uniform(-.02, .07), m)
    for i in range(pied): a = a0+i*TAU/max(pied, 1)+h.normal()*.5; d = R*h.uniform(1.0, 1.35); fleche(T, (np.cos(a)*d, np.sin(a)*d), h.uniform(.10, .26)*H, R*h.uniform(.16, .30), g*17+i, 8, 9, np.array([np.cos(a), np.sin(a)])*h.uniform(.02, .12), m)      # what split off at the foot and stayed
    for _ in range(branches): a, z = h.uniform(0, TAU), h.uniform(.25, .55)*H; d = np.array([np.cos(a), np.sin(a), h.uniform(.3, .9)]); l = h.uniform(.5, 1.4); p = np.array([0, 0, z])+d*R*.4*[1, 1, 0]; tube(T, [p-d*.1, p+d*l*.4, p+d*l*.7+[0, 0, .12], p+d*l+[h.normal()*.15, h.normal()*.15, .3]], [.10*R/.6, .07*R/.6, .045*R/.6, .008], 6, 7, m, cretes=.2, g=g)
def couche(T, L, R, g, C=14, K=22, souche=7, m=0, branches=2):
    """A trunk the blast has laid down, modelled standing: splinters at the foot, where it snapped, bare boughs higher up."""
    h = np.random.default_rng(g); dv = h.normal(size=2)*.012; fleche(T, (0, 0), L, R, g, C, K, dv, m, 0, fin=.25); fleche(T, (R*.3, -R*.2), L*h.uniform(.5, .75), R*.7, g+1, C-2, K-6, h.normal(size=2)*.015, m, 0, fin=.4)
    for i in range(souche):
        a = i*TAU/souche+h.normal()*.25; d = np.array([np.cos(a), np.sin(a)]); l = h.uniform(.4, 1.0)*(R/.42); fleche(T, (0, 0), l, R*h.uniform(.22, .42), g*7+i, 6, 7, d*h.uniform(.05, .35), m, -.35); T.P[-1] = T.P[-1]*[1, 1, -1]+[*(d*R*h.uniform(.25, .8)), .12]; T.F[-1] = T.F[-1][:, ::-1]
    for i in range(branches): a, z = h.uniform(0, TAU), h.uniform(.35, .85)*L; d = np.array([np.cos(a), np.sin(a), h.uniform(1.0, 2.2)]); l = h.uniform(.3, 1.0)*L*.10; p = np.array([*(dv*(z/L)**1.4*L), z]); w = h.normal(size=3)*.04*l; tube(T, [p, p+d*(R*.5+l*.35), p+d*(R*.5+l*.7)+w, p+d*(R*.5+l)+w*2.4], [R*.24, R*.17, R*.10, .006], 5, 6, m, cretes=.2, g=g+i+9)
def racine(T, L, r, haut, g, seg=26, C=12, m=0):
    """A root that rises out of the water, arches and dives again, with two daughters. Along x."""
    h = np.random.default_rng(g); u = np.linspace(0, 1, 7); P = np.stack([L*(u-.5), .10*L*np.sin(u*5+h.uniform(0, 6))*(1-u*.4), haut*np.sin(np.pi*np.clip(u*1.12-.06, 0, 1))**.8*(1-.25*u)-.45+.10*h.normal(size=7)], 1); P[0, 2] = P[-1, 2] = -.9; n = len(T.P); X = tube(T, P, r*np.interp(u, [0, .3, 1], [1.15, 1, .35]), C, seg, m, cretes=.15, g=g)
    V = T.P[n]; s = np.linspace(0, 1, seg+1).repeat(C); a = np.tile(np.linspace(0, TAU, C, endpoint=False), seg+1); q = np.stack([np.cos(a), np.sin(a), s*L*.6], 1); c = X.repeat(C, 0); d = V-c; k = 1+.30*fbm(q*[1.6, 1.6, 1.1], 1, g)-.18*np.abs(fbm(q*[3.5, 3.5, .6], 1, g+4)); T.P[n] = c+d*k[:, None]; T.C[n][:, 0] = np.clip(.5+(k-1)*1.2, 0, 1); T.U[n][:, 0] = .8
    for i in range(3): t = h.uniform(.2, .75); p = X[int(t*seg)]; dd = np.array([h.uniform(-.6, .6), h.choice([-1, 1]), 0]); l = h.uniform(.9, 2.0); tube(T, [p, p+dd*l*.4+[0, 0, .10], p+dd*l*.8+[0, 0, -p[2]*.5], p+dd*l*1.2+[0, 0, -p[2]-.5]], [r*.55, r*.42, r*.30, r*.12], 8, 9, m, cretes=.2, g=g+i); T.U[-1][:, 0] = .8

# ------------------------------------------------------------------ stone
def voronoi(S, lim):
    """Cells of these seeds: index, outline, and which neighbour stands behind each side."""
    for i, s in enumerate(S):
        P = [(np.array(p, float)*lim, -1) for p in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for j in np.argsort(np.linalg.norm(S-s, axis=1))[1:28]:
            n = S[j]-s; c = n@(S[j]+s)/2; d = [p@n-c for p, _ in P]; Q = []
            for a, (p, k) in enumerate(P):
                b = (a+1) % len(P); x = p+(P[b][0]-p)*d[a]/(d[a]-d[b]) if (d[a] <= 0) != (d[b] <= 0) else None
                if d[a] <= 0: Q.append((p, k)); Q += [(x, j)] if x is not None else []
                elif x is not None: Q.append((x, k))
            P = Q
        yield i, np.array([p for p, _ in P]), [k for _, k in P]
def rentrer(P, retrait):
    """Each side of a convex outline moved in by its own amount."""
    n = len(P); D = np.roll(P, -1, 0)-P; l = np.linalg.norm(D, axis=1, keepdims=True); D = D/np.maximum(l, 1e-9); N = np.stack([-D[:, 1], D[:, 0]], 1); A = P+N*np.array(retrait)[:, None]; R = []
    for i in range(n): j = i-1; k = D[j, 0]*D[i, 1]-D[j, 1]*D[i, 0]; q = A[i]-A[j]; R.append(P[i]+(N[i]*retrait[i]+N[j]*retrait[j])/2 if abs(k) < .05 else A[j]+D[j]*(q[0]*D[i, 1]-q[1]*D[i, 0])/k)
    return np.array(R)
def plaque(T, P, z, ep, g, incl=(0, 0), pas=.16, casse=1., m=0, strates=0., pente0=None, biseau=1.):
    """One broken piece of a stone bed: P its outline seen from above, z its top. Two neighbours keep the same torn line; chipped edge, side in beds, flat face."""
    h = np.random.default_rng(g); K = np.roll(P, -1, 0)-P; l = np.linalg.norm(K, axis=1); Q = np.concatenate([P[i]+K[i]*np.linspace(0, 1, max(1, round(l[i]/pas)), endpoint=False)[:, None] for i in range(len(P))]); n = len(Q); z3 = lambda x, k=0.: np.c_[x, np.full(len(x), k)]
    Q = Q+np.stack([.11*fbm(z3(Q, k*5.3), 1.9, 40+k, 2)+.045*bruit(z3(Q, k*3.1), 7.5, k) for k in (0, 1)], 1); c = Q.mean(0); d = Q-c; d = d/np.linalg.norm(d, axis=1, keepdims=True); br = np.clip(fbm(z3(Q), 1.9, g+9)+.02, 0, 1)*casse; num = h.random(); R = []; p0 = c if pente0 is None else pente0
    for f, zz, o, us in ((0, -ep, .35, .38), (strates*1.0, -ep*.62, .6, .46), (strates*.9, -ep*.55, .9, .74), (.0, -ep*.50, .55, .40), (.004*biseau, -.018*biseau, 1, .5+.1*biseau), (-.012*biseau, -.002, 1, .5+.34*biseau), (-.03-.045*biseau, 0, 1, .52)):
        X = Q+d*(f*(1+.6*fbm(z3(Q), 1.5, g+len(R)))[:, None])-d*(np.minimum(br, .6)*(.16 if zz > -.1 else 0))[:, None]; R.append((np.c_[X, z+zz+(X-p0)@np.array(incl)-(br*.07 if zz == -.002 else br*.10 if zz == -.018 else 0)], np.stack([np.clip(us-.4*br, 0, 1), np.full(n, o), np.full(n, num), np.ones(n)], 1)))
    grille(T, np.array([a for a, _ in R]), np.tile([1., 0], (len(R), n, 1)), np.array([b for _, b in R]), None, m)
def dalle(T, rx, ry, g, taille=1.5, z=.055, m=0, ruine=.55):
    """A bed of flat stone that breaks the surface: a few big plates that no longer lie level, each one crazed into pieces that still fit, a lower bed under the edges."""
    h = np.random.default_rng(g); L = max(rx, ry)*1.3+2.5; t = h.uniform(0, np.pi); c, s_ = np.cos(t), np.sin(t); A = np.array([[c, -s_], [s_, c]])@np.diag([1.38, .74])@np.array([[c, s_], [-s_, c]])       # the rock parts more easily one way
    def semer(e): S = []; [S.append((*p, k)) for p, k in zip(h.uniform(-L, L, (6000, 2)), .4+1.7*h.random(6000)**1.6) if all(np.hypot(p[0]-a, p[1]-b) > e*(k+c)/2 for a, b, c in S)]; return np.array(S)[:, :2]
    G, S0 = semer(taille*.72)@A.T, semer(taille*.36); S = S0@A.T; qui = np.linalg.norm(S[:, None]-G, axis=2).argmin(1); bord = lambda s: np.hypot(s[0]/rx, s[1]/ry)+.55*bruit(np.array([[s[0]*.9, s[1]*.9, g*.7]]))[0]; bg = np.array([bord(s) for s in G]); inc = h.normal(size=(len(G), 2))*.009; zg = z+h.normal(size=len(G))*.012; bas = (bg > .60) & (h.random(len(G)) < ruine); zg[bas] -= h.uniform(.03, .06, bas.sum())
    for i, P, V in voronoi(S0, 40):
        k = qui[i]; P = P@A.T
        if bg[k] > .98 or bord(S[i]) > 1.12 or (bord(S[i]) > .62 and h.random() < .22): continue
        q = [.0015 if j >= 0 and qui[j] == k else .020 for j in V]; ext = any(j >= 0 and (bg[qui[j]] > .98 or bas[qui[j]]) for j in V); P = rentrer(P, q)
        if np.linalg.norm(P-P.mean(0), axis=1).max() < taille*1.7: plaque(T, P, zg[k]+h.normal()*.004, .15, g*500+i, inc[k], pas=.17, m=m, casse=1.2 if ext else .18, strates=.09+.10*h.random() if ext and not bas[k] else .01, pente0=G[k], biseau=1. if ext else .25)
def levee(T, r, ep, g, m=0):
    """One heaved slab: a corner of the old ground."""
    h = np.random.default_rng(g); a = np.sort(h.uniform(0, TAU, 7)+np.arange(7)*.2)%TAU; a.sort(); P = np.stack([np.cos(a), np.sin(a)], 1)*(r*h.uniform(.75, 1.15, 7))[:, None]*[1.25, .9]; plaque(T, P, ep/2, ep, g, pas=.15, casse=1.5, m=m, strates=.10); n = T.n
    V = T.P[-1]; T.F.append(np.array([[0, i+1, i, 0] for i in range(1, len(V)//7-1)])+n-len(V)); T.M.append(np.full(len(T.F[-1]), m))       # its underside shows
def polyedre(plans, L=30):
    """Convex solid inside these planes (normal, offset), as a Blender mesh."""
    import bmesh; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=L)
    for n, o in plans: r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=Vector(n)*o, plane_no=n, clear_outer=True); e = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]; bmesh.ops.holes_fill(bm, edges=e)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def mailler(corps, pas, ratio=1.):
    """These solids melted into one skin of even triangles. Returns points, faces."""
    import bmesh; me = bpy.data.meshes.new('c'); tout = bmesh.new()
    for bm in corps: tmp = bpy.data.meshes.new('t'); bm.to_mesh(tmp); tout.from_mesh(tmp)
    tout.to_mesh(me); o = bpy.data.objects.new('c', me); bpy.context.collection.objects.link(o); q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = pas
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P = np.array([v.co for v in e.vertices]); F = [list(p.vertices) for p in e.polygons]; bpy.data.objects.remove(o); return P, F
def normales(P, F):
    F = np.array(F); a, b, c, d = (P[F[:, i]] for i in range(4)); n = np.cross(c-a, d-b); N = np.zeros_like(P)
    for i in range(4): np.add.at(N, F[:, i], n)
    return N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
def alleger(P, F, attrs, ratio):
    """Fewer triangles, the attributes carried along as colours."""
    me = bpy.data.meshes.new('a'); me.from_pydata(P.tolist(), [], F);
    for k, a in attrs.items(): me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', a.astype(np.float32))
    o = bpy.data.objects.new('a', me); bpy.context.collection.objects.link(o); q = o.modifiers.new('d', 'DECIMATE'); q.ratio = ratio; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); V = np.array([v.co for v in e.vertices]); G = [list(t.vertices)+[t.vertices[2]] for t in e.loop_triangles]; A = {}
    for k in attrs: x = np.empty(len(V), np.float32); e.attributes[k].data.foreach_get('value', x); A[k] = x
    bpy.data.objects.remove(o); return V, G, A
def facettes(P, pas, amp, pente, h):
    """Broken rock: each spot belongs to a small plane of its own, so that the breaks between them stay sharp."""
    from mathutils.kdtree import KDTree; S = P[h.choice(len(P), max(4, int(np.ptp(P, 0).prod()**(2/3)*3/pas**2)))]+h.normal(size=3)*.01; k = KDTree(len(S)); [k.insert(s, i) for i, s in enumerate(S)]; k.balance(); i = np.array([k.find(p)[1] for p in P]); a, t = h.normal(size=len(S))*amp, h.normal(size=(len(S), 3))*pente; return a[i]+((P-S[i])*t[i]).sum(1)
def eclat(T, g=5, m=2):
    """The piece of the Moon, 7.6 m out of the ground. Old crust with its craters on two sides, sharp breaks where it came off, light deep in the cracks."""
    h = np.random.default_rng(g); u = lambda *v: np.array(v, float)/np.linalg.norm(v)
    A = [(u(.62, -.76, .20), 2.30, 1), (u(-.42, -.90, .16), 2.15, 0), (u(1, .12, .30), 2.75, 1), (u(.80, -.10, .62), 4.75, 1), (u(-1, .10, .12), 2.35, 1), (u(-.86, -.45, .30), 2.75, 1), (u(-.35, .9, .25), 2.2, 1), (u(.5, .85, .30), 2.3, 1), (u(.42, -.25, .88), 6.35, 1), (u(-.52, .05, .85), 7.30, 1), (u(.02, -.80, .60), 5.05, 0), (u(.98, -.35, -.05), 2.75, 1), (u(0, 0, -1), .9, 1)]
    A += [(lambda n: (n, max(n@q for q in [np.array([x, y, z]) for x in (-1.9, 1.9) for y in (-1.6, 1.6) for z in (0, 4.6)]+[np.array([-.9, -.1, 7.4])])*h.uniform(.93, 1.0), int(_ % 4 > 0)))(u(*(h.normal(size=3)+[0, -.3, .3]))) for _ in range(16)]
    corps = [(A, np.zeros(3))]
    for i, (a, d, H, r, dev) in enumerate(((-.55, 2.75, 2.5, .95, .26), (2.75, 2.6, 2.9, 1.0, .22), (-2.25, 2.35, 1.5, .8, .30))):
        o = np.array([np.cos(a)*d, np.sin(a)*d, 0]); B = [(u(np.cos(b+a), np.sin(b+a), h.uniform(.02, .40)), r*h.uniform(.7, 1.1), int(k != 1)) for k, b in enumerate(np.linspace(0, TAU, 7)[:-1]+h.normal(size=6)*.25)]+[(u(h.normal()*.5, h.normal()*.5, .8), H*.80, 0), (u(-np.cos(a)*.6, -np.sin(a)*.6, .9), H*.9, 0), (u(0, 0, -1), .9, 0)]; corps.append(([(n, k+n@o, t) for n, k, t in B], o))
    P, F = mailler([polyedre([(n, k) for n, k, _ in b]) for b, _ in corps], .055); s, ty = np.full(len(P), 9.), np.zeros(len(P))
    for b, _ in corps: d = np.stack([P@n-k for n, k, _ in b], 1); i = d.argmax(1); v = np.abs(d.max(1)); q = v < s; s[q] = v[q]; ty[q] = np.array([t for *_, t in b])[i][q]
    N = normales(P, F); croute = ty*lis(fbm(P, .6, 77)+.15, -.12, -.06); f = (F0 := np.array(F))
    for _ in range(3): a = np.zeros(len(P)); n = np.zeros(len(P)); [(np.add.at(a, f[:, i], croute[f].mean(1)), np.add.at(n, f[:, i], 1)) for i in range(4)]; croute = a/np.maximum(n, 1)
    # craters, many small and a few wide, only where the skin is old
    D = np.zeros(len(P)); ou = np.where((croute > .8) & (P[:, 2] > .3))[0]; plein = []
    for r in np.sort(.55*h.random(64)**2.6+.10)[::-1]:
        c = P[h.choice(ou)]; 
        if any(np.linalg.norm(c-q) < .75*(r+k) for q, k in plein if r > .3): continue
        plein.append((c, r)); x = np.linalg.norm(P-c, axis=1)/r; D += croute*np.where(x < 1.9, r*(.26*np.minimum(x*x-1, 0)+.07*np.exp(-((x-1.03)/.20)**2)), 0)
    ch = P+.10*np.stack([fbm(P, 1.3, k) for k in (1, 2, 3)], 1); ca = facettes(ch, 1.7, .05, .07, h)+facettes(ch, .5, .012, .06, h); D += (1-croute)*ca+croute*(.05*fbm(P, .7, 5)+.022*fbm(P, 5, 6, 2)+.02)
    S = np.array([[h.uniform(-3, 3), h.uniform(-2.8, 2.8), h.uniform(-.5, 7.6)] for _ in range(9)]); q = np.sort(np.linalg.norm((ch[:, None]-S)*[1, 1, .62], axis=2), 1); fis = q[:, 1]-q[:, 0]; ouverte = lis(fbm(P, .5, 31), -.04, .20); creux = np.exp(-(fis/.05)**2)*ouverte; D -= .13*creux
    P = P+N*D[:, None]; lueur = np.clip(np.exp(-fis/.05)*ouverte*(.6+.4*(1-croute))+.40*(1-croute)*lis(-ca, .0, .22)+.35*np.exp(-np.clip(P[:, 2], 0, None)/.5)*(1-.6*croute), 0, 1); us = np.clip(.5+croute*(D-.03)*.5+1.4*(1-croute)*ca-.3*creux, 0, 1)
    P[:, :2] *= 1.50-.012*np.clip(P[:, 2:], 0, None); P[:, 2] *= 1.10; V, G, A = alleger(P, F, {'c': croute, 'l': lueur, 'u': us}, .20); T.plus(V, G, np.stack([A['u'], np.ones(len(V)), np.full(len(V), .5), np.ones(len(V))], 1), m, np.stack([A['c'], A['l']], 1))
def caillou(g, n=9, pas=.15, ratio=.5):
    """A broken stone of radius 1. Moon or burnt ground."""
    h = np.random.default_rng(g); D = h.normal(size=(n, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); P, F = mailler([polyedre([(d, h.uniform(.55, .95)) for d in D]+[(np.array(x, float), 1.1) for x in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))], 6)], pas); N = normales(P, F); b = fbm(P, 2.2, g); P = P+N*(.03*b+facettes(P, .75, .045, .20, h)+.10*np.minimum(np.linalg.norm(P-P[h.integers(len(P))], axis=1)/.45-1, 0))[:, None]; V, G, A = alleger(P, F, {'b': b}, ratio); return V, G, A['b']
def pierres(T, C, g=3, m=2):
    """Small stones held in the air around the shard: they turn in the shader, each on itself and all around its axis. C receives, for each point, the centre of its stone and its number."""
    h = np.random.default_rng(g); formes = [caillou(60+i, ratio=.30) for i in range(4)]
    for i in range(17): V, G, b = formes[i % 4]; a = h.uniform(0, TAU); d, z = h.uniform(4.6, 7.0), h.uniform(1.2, 7.8); e = .10+.36*h.random()**2.2; c = np.array([np.cos(a)*d, np.sin(a)*d, z]); T.plus(V*e@rot(i % 3, i*1.3).T+c, G, np.stack([np.clip(.5+b, 0, 1), np.ones(len(V)), np.full(len(V), h.random()), np.ones(len(V))], 1), m, np.tile([.4, .22], (len(V), 1))); C.append(np.tile(np.r_[c, (i+.5)/17], (len(V), 1)))
def roc(T, r, g, m=1, plat=.7, o=(0, 0, 0), uv=(0., 0.), ratio=.4):
    V, G, b = caillou(g, ratio=ratio); V = V*[r, r, r*plat]; h = np.random.default_rng(g); T.plus(V+np.array(o), G, np.stack([np.clip(.5+b*.9, 0, 1), np.clip(.55+V[:, 2]/r*.6, .2, 1), np.full(len(V), h.random()), np.ones(len(V))], 1), m, np.tile(uv, (len(V), 1)))

# ------------------------------------------------------------------ bone, grass
def ramure(T, g, L=9., m=2):
    """An antler longer than a house is wide: the beam, five points and their burr. Grown along x, points up."""
    h = np.random.default_rng(g); u = np.linspace(0, 1, 7); P = np.stack([L*(u-.45), 1.2*np.sin(u*2.6), L*(.05+.62*np.sin(u*2.2)**1.4*(1-.15*u))-.8], 1); k = len(T.P); X = tube(T, P, L*np.interp(u, [0, .1, .6, 1], [.052, .042, .030, .002]), 14, 44, m, cretes=.07, g=g); at = lambda t: X[int(t*44)]
    for t, d, l in ((.06, (-.5, -.55, .62), .20), (.17, (-.25, -.70, .60), .25), (.40, (-.15, .45, .85), .30), (.58, (.30, -.30, .92), .28), (.76, (.55, .35, .80), .22)):
        d = np.array(d)+h.normal(size=3)*.10; d /= np.linalg.norm(d); l *= L*h.uniform(.85, 1.15); a = at(t); r = L*.026*(1-.45*t); tube(T, [a-d*.1, a+d*l*.3+[0, 0, .02*L*.3], a+d*l*.7+[0, 0, .06*l], a+d*l+[0, 0, .22*l]], [r*1.25, r, r*.62, .015], 10, 16, m, cretes=.09, g=g+t*9)
    for i in range(k, len(T.P)): V = T.P[i]; T.C[i][:, 0] = np.clip(T.C[i][:, 0]+.22*fbm(V, 2.6, g), 0, 1); T.P[i] = V+.030*fbm(V, 1.7, g+3)[:, None]*[1, 1, 1]
def touffes(T, g, r, nb, haut=.42, m=3):
    """Dry grass: tufts of thin blades. Two triangles wide at the root, a point at the end; uv.x: how high on the blade."""
    h = np.random.default_rng(g)
    for _ in range(nb):
        a, d = h.uniform(0, TAU), r*h.random()**.5; o = np.array([np.cos(a)*d, np.sin(a)*d, 0]); t = h.uniform(.55, 1.25); teinte = h.random()
        for _ in range(h.integers(16, 30)):
            a = h.uniform(0, TAU); d = np.array([np.cos(a), np.sin(a), 0]); s = np.array([-d[1], d[0], 0]); l = haut*t*h.uniform(.5, 1.15); f = h.uniform(.10, .75); y = np.array([0, .4, .75, 1.]); X = o+d*.03+d*(f*l*y**2)[:, None]+np.array([0, 0, 1])*(l*y*(1-.25*f*y))[:, None]-[0, 0, .03]; e = np.array([.007, .0065, .004, .0008])[:, None]*(1+t*.4)*s; V = np.concatenate([X-e, X+e]); T.plus(V, [[i, i+1, i+5, i+4] for i in range(3)], np.stack([np.full(8, .5), np.tile(.25+.75*y, 2), np.full(8, np.clip(teinte+h.normal()*.15, 0, 1)), np.ones(8)], 1), m, np.stack([np.tile(y, 2), np.zeros(8)], 1))

# ------------------------------------------------------------------ the shapes of each place
def formes(lieu):
    F = {}
    def F_(nom, f, *a, **k): T = Tas(); r = f(T, *a, **k); F[nom] = (T, r)
    if lieu == 'Lac':
        F_('Tronc_A', tronc, 14.0, 1.00, 3, 72, 84, .09, .74, .17, 7, 4, 7, 5, .25); F_('Tronc_B', tronc, 13.0, .92, 15, 72, 78, .11, .50, .15, 6, 3, 6, 4, .25)
        F_('Tronc_C', tronc, 12.6, .50, 21, 30, 44, .09, .62, .16, 5, 3, 4, 3, .3); F_('Tronc_D', tronc, 11.2, .43, 32, 28, 42, .12, .35, .18, 4, 3, 3, 3, .3); F_('Tronc_E', tronc, 9.8, .56, 43, 30, 40, .07, .60, .13, 5, 2, 4, 2, .2); F_('Tronc_F', tronc, 13.2, .37, 54, 26, 44, .06, .30, .22, 4, 4, 2, 2, .4)
        F_('Tronc_G', tronc, 11.6, .46, 61, 12, 15, .08, .5, .16, 3, 1, 0, 1, .2); F_('Tronc_H', tronc, 13.4, .37, 62, 11, 15, .06, .4, .2, 3, 2, 0, 1, .3)          # far away
        F_('Dalle_A', dalle, 3.4, 2.2, 1, 1.9, m=1); F_('Dalle_B', dalle, 2.5, 1.7, 2, 1.7, m=1); F_('Dalle_C', dalle, 1.6, 1.15, 3, 1.4, m=1); F_('Dalle_D', dalle, 3.9, 1.6, 4, 1.9, m=1)
        F_('Ramure_A', ramure, 7, 10.5); F_('Ramure_B', ramure, 12, 8.6); F_('Racine_A', racine, 8.5, .42, 2.0, 3); F_('Racine_B', racine, 6.2, .30, 1.2, 8, 22, 10)
        F_('Herbe_A', touffes, 1, 1.5, 9, .46); F_('Herbe_B', touffes, 2, .7, 5, .55)
        F_('Semis_Souche_A', tronc, 1.5, .42, 71, 26, 18, .45, .6, .25, 6, 0, 0, 4, .1); F_('Semis_Souche_B', tronc, 2.6, .30, 72, 22, 20, .35, .4, .35, 5, 1, 1, 3, .2); F_('Semis_Dalle_A', dalle, 1.15, .8, 73, 1.2, .05, m=1); F_('Semis_Dalle_B', dalle, .75, .55, 74, .6, .045, m=1); F_('Semis_Racine', racine, 3.2, .17, .75, 75, 16, 8); F_('Semis_Bois', ramure, 76, 1.5)
        for n, s in (('Semis_Dalle_A', 5), ('Semis_Dalle_B', 6)): touffes(F[n][0], s, .8, 2, .34)
    else:
        F_('Pieu_A', tronc, 11.4, .90, 104, 34, 40, .46, .5, .14, 6, 3, 0, 6, .5); F_('Pieu_B', pieu, 10.8, .98, 2, 6, 18, 32, 1); F_('Pieu_C', pieu, 8.4, .60, 3, 3, 13, 24); F_('Pieu_D', tronc, 6.6, .66, 107, 26, 26, .55, .5, .12, 5, 2, 0, 4, .3); F_('Pieu_E', tronc, 3.2, .60, 109, 22, 18, .50, .5, .2, 5, 0, 0, 4, .1); F_('Pieu_F', pieu, 10.4, .52, 6, 2, 12, 26, 2)
        F_('Pieu_G', pieu, 9.0, .80, 7, 4, 7, 11, 1, 2); F_('Pieu_H', tronc, 9.6, .62, 112, 12, 16, .42, .5, .24, 3, 1, 0, 2, .4)                                    # far away
        F_('Couche_A', couche, 9.5, .46, 11, 14, 22); F_('Couche_B', couche, 7.4, .38, 12, 12, 18, 6); F_('Couche_C', couche, 5.6, .27, 13, 10, 14, 5)
        F_('Levee_A', levee, 1.5, .42, 21, m=1); F_('Levee_B', levee, 1.1, .34, 22, m=1); F_('Levee_C', levee, .8, .30, 23, m=1); F_('Roc_A', roc, .55, 41); F_('Roc_B', roc, .34, 42)
        F_('Eclat', eclat); C = []; F_('Pierres', pierres, C); F['Pierres'] = (F['Pierres'][0], np.concatenate(C)); F_('Lune_A', roc, .8, 51, 2, .8, uv=(.6, .30), ratio=.8); F_('Lune_B', roc, .42, 52, 2, .75, uv=(.3, .22), ratio=.5)
        def socle(T): bloc(T, (0, 0, .28), (1.7, 1.7, .62), r=.08, n=(6, 6, 3), casse=2.6, dos=True, m=1); bloc(T, (.05, -.04, .82), (1.35, 1.35, .52), r=.07, n=(5, 5, 3), casse=3.0, dos=True, tour=.02, m=1); [bloc(T, p, t, r=.07, n=(4, 4, 3), casse=3, dos=True, R=rot(2, a)@rot(0, .2*a)@rot(1, .12), m=1) for p, t, a in (((-.16, .10, 1.35), (.62, .50, .75), .2), ((.33, .05, 1.22), (.42, .46, .50), -.3), ((1.5, -.7, .20), (.8, .55, .5), .9), ((-1.3, .9, .12), (.55, .5, .4), 2.1))]
        F_('Socle', socle)
        F_('Semis_Pieu_A', pieu, 2.4, .32, 81, 3, 10, 13, 0, 0); F_('Semis_Pieu_B', pieu, 1.4, .22, 82, 3, 10, 10, 0, 0); F_('Semis_Branche', couche, 2.8, .13, 83, 9, 14, 4); T = F['Semis_Branche'][0]; T.P = [P[:, [2, 1, 0]]*[1, 1, -1]+[-1.3, 0, .07] for P in T.P]      # it lies
        F_('Semis_Dalle', levee, .7, .24, 84, m=1)
        def lunes(T, g, L): h = np.random.default_rng(g); [roc(T, r, g+i, 2, .75, (h.normal()*.5, h.normal()*.5, r*.25), (.4, .20), .22) for i, r in enumerate(L)]
        F_('Semis_Lune_A', lunes, 90, (.26, .13, .09, .06)); F_('Semis_Lune_B', lunes, 95, (.15, .10, .07, .05, .05)); F_('Semis_Roc', roc, .38, 97, ratio=.4)
    return F

# ------------------------------------------------------------------ where everything stands: shape, x, y, height, turn (degrees), lean (degrees, towards), scale
ROUTE = {'Lac': [(0, 30, 5), (3.9, 38.3, 4.5), (5.3, 78, 4.5)], 'Cendre': [(7.5, -39.1, 5), (10.25, -31.8, 4.5), (0, -23, 5), (0, 23, 5), (-6.4, 32.5, 5), (.4, 59.7, 5)]}
def marge(lieu, x, y):
    """Metres between this point and the edge of the road, negative on it."""
    m = 99
    for a, b in zip(ROUTE[lieu], ROUTE[lieu][1:]): d = np.array(b[:2])-a[:2]; t = np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/(d@d), 0, 1); m = min(m, np.hypot(x-a[0]-t*d[0], y-a[1]-t*d[1])-a[2]-t*(b[2]-a[2]))
    return m
def debout(l):
    """Where a piece stops the feet: points and radius. Empty for what one steps over."""
    n, x, y, z, tour, incl, vers, e = l; c, s = (np.cos(np.radians(vers)), np.sin(np.radians(vers))) if n.startswith('Couche') else (np.cos(np.radians(tour)), np.sin(np.radians(tour)))
    K = np.arange(0, {'Couche_A': 9.5, 'Couche_B': 7.4}[n]*e, .9) if n in ('Couche_A', 'Couche_B') else np.linspace(-.45, .45, 6)*{'Racine_A': 8.5, 'Racine_B': 6.2, 'Ramure_A': 10.5, 'Ramure_B': 8.6}[n]*e if n.startswith(('Racine', 'Ramure')) else [0] if n.startswith(('Tronc', 'Pieu', 'Socle', 'Levee_A', 'Levee_B', 'Roc_A', 'Lune_A')) else []
    return [(x+c*k, y+s*k) for k in K], .6 if len(K) > 1 else 1.2
def places(lieu):
    h = np.random.default_rng(12 if lieu == 'Lac' else 40); L = []; p = lambda n, x, y, z=0., tour=None, incl=0., vers=0., e=1.: L.append((n, x, y, z, h.uniform(0, 360) if tour is None else tour, incl, vers, e))
    if lieu == 'Lac':
        # by hand, against the opening shot: camera at (0, -22.6). The two giants close the frame, then each side steps back in uneven pairs, 9 m of water free in the middle
        for x in (('Tronc_A', -14.9, -4.6, 1.08), ('Tronc_B', 15.6, -1.2, 1.05), ('Tronc_C', -20.0, 5.0, 1.08), ('Tronc_F', -22.4, 6.6, .92), ('Tronc_E', -17.6, 14.0, 1.05), ('Tronc_D', -15.6, 23.5, 1.10), ('Tronc_C', -12.2, 33.0, .92), ('Tronc_F', -25.5, 17.5, 1.0), ('Tronc_D', -31.0, 10.0, .95), ('Tronc_E', -22.0, 30.5, 1.10), ('Tronc_F', -14.5, 46.0, 1.05), ('Tronc_C', -38.0, 37.0, 1.05), ('Tronc_D', -34.0, 24.0, 1.0),
                  ('Tronc_C', 20.6, 8.6, 1.12), ('Tronc_D', 23.6, 10.0, .92), ('Tronc_F', 21.8, 15.5, 1.02), ('Tronc_E', 16.8, 19.0, 1.0), ('Tronc_F', 14.0, 29.5, 1.0), ('Tronc_D', 15.2, 31.0, .84), ('Tronc_C', 25.4, 25.0, 1.05), ('Tronc_E', 32.0, 14.5, 1.15), ('Tronc_D', 15.5, 45.0, 1.0), ('Tronc_F', 34.0, 34.0, 1.08), ('Tronc_C', 36.0, 24.0, .95),
                  # behind the start and on the sides, for the player who looks round
                  ('Tronc_E', -20.5, -12.5, 1.0), ('Tronc_C', -13.5, -27.5, 1.0), ('Tronc_D', -26.5, -4.0, 1.0), ('Tronc_F', -7.0, -34.0, 1.05), ('Tronc_C', 21.5, -11.0, 1.0), ('Tronc_D', 13.0, -25.0, 1.0), ('Tronc_E', 9.5, -36.0, 1.1), ('Tronc_F', 27.5, -3.0, 1.0), ('Tronc_D', 28.0, -20.0, 1.0), ('Tronc_E', -28.0, -22.0, 1.1)): p(x[0], x[1], x[2], -.05, incl=abs(h.normal())*.7, vers=h.uniform(0, 360), e=x[3])
        for z0, z1, x0, pas in ((34, 44, 27, 6.5), (48, 58, 20, 5.5), (62, 76, 22, 6)):                 # and more and more of them, small and pale, on each side of the way out
            for c in (-1, 1):
                x = x0+h.uniform(0, 4)
                while x < 62: p(('Tronc_G', 'Tronc_H')[h.integers(2)], c*x, h.uniform(z0, z1), -.05, incl=abs(h.normal())*.8, vers=h.uniform(0, 360), e=h.uniform(.78, 1.12)); x += pas*h.uniform(.35, 1.9)
        for a in np.arange(118, 423, 7.5):                                             # all round him too, further than he can walk
            b, r = np.radians(a+h.normal()*2.5), h.uniform(39, 60); x, y = r*np.cos(b), r*np.sin(b)
            if y < 32 and h.random() < .8: p(('Tronc_G', 'Tronc_H')[h.integers(2)], x, y, -.05, incl=abs(h.normal())*.8, vers=h.uniform(0, 360), e=h.uniform(.78, 1.12))
        for i, l in enumerate(L):
            if l[2] > -14: L[i] = (l[0], l[1]-.063*(l[2]+14), *l[2:])                  # he wakes up looking at the castle, 3.6 degrees to the left of the way out
        # leaning ones: one crosses the depth on the left, one rests far on the right
        p('Tronc_F', -24.5, 11.5, -.6, incl=21, vers=20, e=.95); p('Tronc_D', 27.0, 19.5, -.5, incl=15, vers=165, e=1.0)
        p('Ramure_A', -26.0, 40.0, -1.1, 172, 6, 90, 1.75); p('Ramure_B', 23.0, 40.5, -1.0, 12, 9, 90, 1.8); p('Ramure_B', -29.5, 1.0, -1.1, 70, 10, 0, .9)
        for n, x, y, z, t, e in (('Dalle_A', -9.6, -17.4, -0.015, 12, 1.05), ('Dalle_C', -8.4, -11.6, -0.015, 70, 1.0), ('Dalle_B', -12.8, -9.8, 0, -15, 1.0), ('Dalle_D', -17.2, -1.0, 0, 20, .95), ('Dalle_B', 9.9, -13.4, -0.015, 40, 1.0), ('Dalle_C', 9.4, -9.4, -0.015, 10, 1.1), ('Dalle_D', 13.6, -5.4, 0, -20, 1.0), ('Dalle_A', 18.4, 3.4, 0, 75, .9), ('Dalle_C', -18.6, 9.0, 0, 0, 1.1),
                               # the ford: stones closer and closer, then a bank, on the side of the way out
                               ('Dalle_C', 3.6, 19.6, -0.015, 150, 1.0), ('Dalle_A', 3.0, 23.4, -0.015, 10, .95), ('Dalle_B', -3.8, 24.6, -0.015, 110, 1.05), ('Dalle_D', -.6, 28.4, -0.015, 95, 1.0), ('Dalle_A', 5.4, 30.0, -0.015, 60, 1.05), ('Dalle_A', -5.6, 31.4, -0.015, 130, 1.05), ('Dalle_D', 1.2, 34.0, -0.015, 5, 1.1), ('Dalle_B', -9.4, 28.0, 0, 45, 1.1), ('Dalle_B', 9.8, 25.6, 0, 20, 1.0)): p(n, x, y, z, t, e=e)
        for n, x, y, t, e in (('Racine_A', -10.6, 33.5, 62, 1.0), ('Racine_B', 9.6, 32.0, 115, 1.05), ('Racine_A', 11.4, 37.0, 80, 1.1), ('Racine_B', -8.6, 27.6, 40, .9), ('Racine_B', -13.0, 38.0, 100, 1.2)): p(n, x, y, -.05, t, e=e)
        for n, x, y, z in (('Herbe_A', -10.6, -17.6, 0.03), ('Herbe_B', -7.6, -16.9, 0.03), ('Herbe_A', -13.4, -9.6, 0.03), ('Herbe_B', 10.4, -13.0, 0.03), ('Herbe_A', 14.6, -5.8, 0.03), ('Herbe_B', 12.2, -5.0, 0.03), ('Herbe_A', -17.6, -.8, 0.03), ('Herbe_A', 18.6, 4.0, 0.03), ('Herbe_B', 9.8, -9.2, 0.03), ('Herbe_A', -5.8, 31.0, 0.03), ('Herbe_A', 6.2, 30.4, 0.03), ('Herbe_A', -9.4, 28.2, 0.03), ('Herbe_B', 9.6, 25.4, 0.03), ('Herbe_B', 7.6, 34.4, 0.03), ('Herbe_B', -3.8, 25.6, .02)): p(n, x, y, z)
    else:
        E = np.array([-13., 14.]); p('Eclat', *E, 0, 0); p('Pierres', *E, 0, 0)
        # standing: uneven groups round the disc of 25 m; the first one stands alone far ahead of the place, nothing on the way in and out
        for i, x in enumerate((('Pieu_A', 1.2, -34.6, 1.0), ('Pieu_C', -1.0, -33.4, 1.05), ('Pieu_E', 2.6, -36.4, 1.1), ('Pieu_F', -1.6, -36.8, .95), ('Pieu_B', 17.6, -35.0, .95), ('Pieu_D', 19.4, -33.0, 1.0), ('Pieu_E', 16.8, -37.2, .9), ('Pieu_F', -9.6, -39.5, .95), ('Pieu_C', -17.5, -33.0, 1.0),
                  # these two stand 4 m inside the ground where one fights, on purpose: from the way in, nothing further out falls inside the frame
                  ('Pieu_B', -14.8, -15.6, 1.0), ('Pieu_D', -16.6, -14.0, 1.05), ('Pieu_E', -13.6, -17.4, .9), ('Pieu_A', 15.2, -15.0, .98), ('Pieu_C', 16.9, -13.2, 1.0), ('Pieu_E', 14.2, -17.0, .85),
                  ('Pieu_A', -10.9, -24.9, 1.02), ('Pieu_E', -8.6, -26.6, .9), ('Pieu_F', -13.6, -23.6, 1.05), ('Pieu_D', -14.2, -27.4, 1.0), ('Pieu_B', 11.8, -24.4, 1.04), ('Pieu_D', 13.6, -26.6, .95), ('Pieu_E', 14.4, -23.4, 1.1), ('Pieu_F', 16.0, -26.8, .95),
                  ('Pieu_A', -19.8, -18.0, 1.0), ('Pieu_D', -17.6, -20.2, 1.0), ('Pieu_E', -21.8, -15.4, 1.1), ('Pieu_C', -24.5, -20.0, 1.0), ('Pieu_F', -26.8, -9.0, 1.0), ('Pieu_D', -26.0, -5.8, 1.05), ('Pieu_B', -28.2, 1.6, 1.0), ('Pieu_E', -26.4, 3.4, .9),
                  ('Pieu_B', 20.4, -16.8, 1.08), ('Pieu_E', 18.2, -19.0, 1.0), ('Pieu_D', 23.0, -13.6, 1.1), ('Pieu_F', 25.6, -18.4, 1.0), ('Pieu_C', 26.4, -3.8, 1.0), ('Pieu_A', 26.6, 3.6, 1.05), ('Pieu_E', 25.0, 6.2, 1.0), ('Pieu_D', 28.8, .4, 1.1), ('Pieu_A', 24.2, 12.4, 1.0), ('Pieu_E', 22.4, 14.6, 1.0), ('Pieu_F', 26.8, 15.0, .95), ('Pieu_B', 20.6, 18.8, 1.0), ('Pieu_E', 18.8, 20.6, 1.05), ('Pieu_D', 22.6, 21.0, 1.0), ('Pieu_C', 14.2, 25.4, 1.0), ('Pieu_E', 12.0, 27.0, .9), ('Pieu_F', 17.0, 28.6, 1.05),
                  ('Pieu_C', -8.6, 29.0, 1.0), ('Pieu_E', -10.4, 27.4, 1.1), ('Pieu_A', -14.6, 31.5, .95), ('Pieu_D', -18.8, 28.0, 1.1), ('Pieu_F', -23.5, 25.5, 1.0), ('Pieu_C', -28.0, 18.5, 1.05), ('Pieu_E', -30.0, 13.0, 1.15), ('Pieu_B', -32.0, 24.0, 1.1), ('Pieu_F', 9.0, 34.0, 1.0), ('Pieu_D', -11.0, 37.0, 1.0), ('Pieu_A', 32.0, 20.0, 1.0), ('Pieu_C', 33.0, 8.0, 1.1), ('Pieu_F', 34.0, -10.0, 1.1), ('Pieu_B', -35.0, 8.0, 1.05), ('Pieu_D', -34.0, -14.0, 1.2), ('Pieu_C', 24.0, 32.0, 1.1))): p(*x[:3], e=x[3], incl=abs(h.normal())*4, vers=h.uniform(0, 360))
        # the forest behind them, thicker and thicker
        for a in np.arange(0, 360, 10.5):
            for r in (h.uniform(31, 37), h.uniform(39, 47), h.uniform(50, 58)):
                b = np.radians(a+h.normal()*3.5); x, y = r*np.cos(b), r*np.sin(b)
                if abs(x) < 13 or np.hypot(x-9.7, y+60) < 29 or h.random() < .22 or any(np.hypot(x-q[1], y-q[2]) < 3 for q in L[2:]): continue
                p(('Pieu_G', 'Pieu_H')[h.integers(2)], x, y, 0, e=h.uniform(.65, 1.25), incl=abs(h.normal())*4, vers=h.uniform(0, 360))
        # laid down by the blast: the foot towards the shard, the top away from it. Thin and half buried where one fights
        k = 0
        for r0, r1, nb in ((6.4, 7.6, 9), (11.5, 14, 10), (17, 21, 13), (24, 28, 14), (32, 37, 6)):
            for a in np.arange(nb)*360/nb+h.uniform(0, 30)+h.normal(size=nb)*7:
                r = h.uniform(r0, r1); x, y = E+r*np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]); c = np.hypot(x, y); bout = E+(r+8)*np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])
                if y < -13 or abs(x) < 6.5 and abs(y) > 22 or abs(bout[0]) < 5.5 and abs(bout[1]) > 24 or c > 43: continue
                if any(np.hypot(x-q[1], y-q[2]) < 1.9 for q in L if q[0][0] == 'P' and q[0] != 'Pierres'): continue
                dedans = c < 24 or np.hypot(*bout) < 23
                if dedans and r > 14 and h.random() < .45: continue
                n = 'Couche_C' if dedans else ('Couche_A', 'Couche_B', 'Couche_A')[k % 3]; k += 1; L.append((n, x, y, .0 if dedans else .16, h.uniform(0, 360), 90-h.uniform(0, 2), a+h.normal()*1.5, h.uniform(.85, 1.1)))
        for i, a in enumerate(np.linspace(0, 360, 14)[:-1]+h.normal(size=13)*8): r = h.uniform(3.9, 5.0); x, y = E+r*np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]); p(f'Levee_{"ABC"[(i*2) % 3]}', x, y, h.uniform(.05, .30), a+90, h.uniform(22, 48), a+180, h.uniform(.85, 1.2))
        for i in range(20): a = np.radians(h.uniform(0, 360)); r = h.uniform(3.4, 7.8); p(('Roc_A', 'Roc_B', 'Lune_B', 'Roc_B', 'Lune_A')[i % 5], *(E+r*np.array([np.cos(a), np.sin(a)])), .05, e=h.uniform(.6, 1.15)*(1 if r < 6 else .6))
        for a, d in ((20, 16), (27, 17.5), (75, 21), (140, 22), (147, 20.5), (205, 17), (212, 18), (250, 12), (285, 15.5), (292, 17), (330, 11), (338, 21), (350, 8.5), (110, 8)): a = np.radians(a+h.normal()*2); p(('Roc_B', 'Levee_C')[int(d*2) % 2], np.cos(a)*d, np.sin(a)*d, .03, e=h.uniform(.55, .95), incl=8, vers=h.uniform(0, 360))
        for n, x, y, t, e in (('Socle', 2.4, 33.0, 8, .9), ('Socle', -13.4, 38.0, 200, 1.0)): p(n, x, y, 0, t, e=e)
    L = [l for l in L if all(marge(lieu, *q) > debout(l)[1] for q in debout(l)[0])]                    # nothing on the road
    if lieu == 'Lac': L = [l for l in L if not (l[0].startswith('Tronc') and l[2] > -14 and -24 < np.degrees(np.arctan2(l[1], l[2]+14)) < 17)]      # from where he wakes up: open water below the moon (-11 degrees), the castle (-4) and the way out (+3)
    return L
def matrice(l):
    n, x, y, z, tour, incl, vers, e = l; v = np.radians(vers); ax = Vector((-np.sin(v), np.cos(v), 0)); return Matrix.Translation((x, y, z))@Matrix.Rotation(np.radians(incl), 4, ax)@Matrix.Rotation(np.radians(tour), 4, 'Z')@Matrix.Scale(e, 4)

# ------------------------------------------------------------------ into Blender
def vif(me, angle=26):
    """Broken stone: at each corner, only the faces that turn less than this share their normal, big ones first. The ridges stay sharp."""
    k = len(me.polygons); assert all(len(p.vertices) == 3 for p in me.polygons); v, n, a = np.empty(3*k, int), np.empty(3*k), np.empty(k); me.loops.foreach_get('vertex_index', v); me.polygons.foreach_get('normal', n); me.polygons.foreach_get('area', a); n = n.reshape(-1, 3); f = np.repeat(np.arange(k), 3)
    ordre = np.argsort(v, kind='stable'); deb = np.searchsorted(v[ordre], np.arange(len(me.vertices)+1)); N = np.zeros((3*k, 3)); c = np.cos(np.radians(angle))
    for i in range(len(me.vertices)): l = ordre[deb[i]:deb[i+1]]; q = n[f[l]]; N[l] = ((q@q.T > c)*a[f[l]])@q
    me.normals_split_custom_set((N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)).tolist())
def modele(lieux):
    for lieu in lieux:
        bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete();
        for d in (bpy.data.meshes, bpy.data.objects): [d.remove(x) for x in list(d)]
        F = formes(lieu); src = bpy.data.collections.get('Formes') or bpy.data.collections.new('Formes'); tri = {}
        for i, (n, (T, r)) in enumerate(F.items()):
            for k, u in enumerate(T.U): T.U[k] = np.asarray(u, float)
            used = sorted({int(m) for M in T.M for m in M}); T.M = [np.array([used.index(int(m)) for m in M]) for M in T.M]; o = objet(n, T, [MATS[lieu][m] for m in used]); tri[n] = len(o.data.loop_triangles); o['rayon'] = 0.
            if n.startswith(('Eclat', 'Lune', 'Roc')): vif(o.data)
            if 2 in used and lieu == 'Cendre':                                    # the shader reads both on the shard too: without them it gets rubbish
                r = r if n == 'Pierres' else np.zeros((len(o.data.vertices), 4)); li = np.empty(len(o.data.loops), int); o.data.loops.foreach_get('vertex_index', li)
                for nom, c in (('C1', (0, 1)), ('C2', (2, 3))): o.data.uv_layers.new(name=nom).data.foreach_set('uv', r[li][:, c].ravel())      # x, y of the stone; its height, its number
            P = np.concatenate(T.P); b = P[(P[:, 2] > -.05) & (P[:, 2] < 1.2)]
            if n.startswith(('Tronc', 'Pieu', 'Semis_S', 'Semis_P', 'Eclat', 'Socle')) and len(b): o['rayon'] = float(np.percentile(np.hypot(b[:, 0], b[:, 1]), 80))
            elif n.startswith(('Levee', 'Roc', 'Lune', 'Semis_D', 'Semis_R', 'Semis_L', 'Couche', 'Semis_B')): o['rayon'] = float(np.percentile(np.hypot(P[:, 0], P[:, 1]), 70))
            o.location = (60+7*(i % 8), 8*(i//8), 0)
        L = places(lieu); tot = 0
        for i, l in enumerate(L): s = bpy.data.objects[l[0]]; o = bpy.data.objects.new(f'P{i:03d}_{l[0]}', s.data); o.matrix_world = matrice(l); bpy.context.collection.objects.link(o); tot += tri[l[0]]
        print(lieu, len(L), 'pieces,', tot, 'triangles'); os.makedirs(TR, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=f'{TR}/{lieu.lower()}.blend')
# towards the lights, in the frame of the act (Unity x, z towards the gate, height up): contract, "Lumiere cuite". A place turned by CAP sees them turned the other way
APPOINT, LUNE, CAP = np.array([-.26, -.74, .62]), np.array([-.337, .878, .339]), {'Lac': -10, 'Cendre': -14}
def vers(l, cap): a = np.radians(cap); c, s = np.cos(a), np.sin(a); l = np.array([l[0]*c-l[1]*s, l[0]*s+l[1]*c, l[2]]); return l/np.linalg.norm(l)
def cuire(lieux):
    """Sky seen within 2.5 m (G) and share of the fill light (A). A piece used at any angle takes the average around it; the shard, which never turns and throws no shadow in the game, takes the real one, and the share of the moon in B."""
    from mathutils.bvhtree import BVHTree; h = np.random.default_rng(1)
    for lieu in lieux:
        bpy.ops.wm.open_mainfile(filepath=f'{TR}/{lieu.lower()}.blend'); app, lune = vers(APPOINT, CAP[lieu]), vers(LUNE, CAP[lieu])
        for o in [o for o in bpy.data.objects if 'rayon' in o and not o.name.startswith(('Herbe', 'Pierres'))]:
            me = o.data; V = [v.co for v in me.vertices]; sol = not o.name.startswith(('Couche', 'Levee', 'Semis_Br', 'Ramure', 'Racine')); n = len(V); V2 = V+([Vector(p) for p in ((-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0))] if sol else []); arbre = BVHTree.FromPolygons(V2, [p.vertices[:] for p in me.polygons]+([[n, n+1, n+2, n+3]] if sol else []))
            N = np.empty(3*n); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3); R = h.normal(size=(n, 14, 3)); R /= np.linalg.norm(R, axis=2, keepdims=True); R = R+N[:, None]*1.05; R /= np.linalg.norm(R, axis=2, keepdims=True); c = me.color_attributes['Col']; C = np.empty(4*n); c.data.foreach_get('color_srgb', C); C = C.reshape(-1, 4); jet = arbre.ray_cast; fixe = o.name == 'Eclat'; g0 = C[:, 1].copy(); S, M = app+h.normal(size=(n, 8, 3))*.075, lune+h.normal(size=(n, 6, 3))*.03
            part = lambda p, i, X, l, d: sum(jet(p, x, d)[0] is None for x in X[i].tolist())/X.shape[1] if N[i]@l > -.1 else 0
            for i, v in enumerate(V):
                p = v+Vector(N[i])*.02; a = sum(jet(p, d, 2.5)[0] is None for d in R[i].tolist())/14 if v.z > 0 or not sol else .4; C[i, 1] = g0[i]*(.25+.75*a); C[i, 3] = part(p, i, S, app, 7) if fixe else .3+.7*a
                if fixe: C[i, 2] = part(p, i, M, lune, 30)
            c.data.foreach_set('color_srgb', np.clip(C, 0, 1).ravel()); print('cuit', o.name, C.mean(0).round(2), flush=True)
        bpy.ops.wm.save_as_mainfile(filepath=f'{TR}/{lieu.lower()}.blend')
def ecrire(lieux):
    """The places for the game: shape, position, rotation as Unity counts, scale; what stops the steps; what can hide the orc."""
    for lieu in lieux:
        bpy.ops.wm.open_mainfile(filepath=f'{TR}/{lieu.lower()}.blend'); R = {o.name: o['rayon'] for o in bpy.data.objects if 'rayon' in o}; pieces, obst = [], []
        for l in places(lieu):
            n, x, y, z, tour, incl, vers, e = l; q = matrice(l).to_quaternion(); r = round(R[n]*e, 2); pres = np.hypot(x, y) < (42 if lieu == 'Lac' else 36); haut = pres and n.startswith(('Tronc', 'Pieu', 'Eclat')); pieces.append(dict(forme=n, x=round(x, 3), y=round(z, 3), z=round(y, 3), qx=-q.x, qy=-q.z, qz=-q.y, qw=q.w, e=round(e, 3), haut=bool(haut)))
            if not pres: continue
            if n.startswith('Couche'):                                                    # a log: a string of circles along it, not where one can step over
                if n == 'Couche_C': continue
                L = {'Couche_A': 9, 'Couche_B': 7}[n]*e; obst += [(round(x+np.cos(np.radians(vers))*k, 2), round(y+np.sin(np.radians(vers))*k, 2), .55) for k in np.arange(.2, L*.75, .9)]
            elif n.startswith('Racine'): obst += [(round(x+np.cos(np.radians(tour))*k*e, 2), round(y+np.sin(np.radians(tour))*k*e, 2), .55) for k in np.linspace(-.42, .42, 6)*(8.5 if n[-1] == 'A' else 6.2)]
            elif n.startswith('Ramure'): obst += [(round(x+np.cos(np.radians(tour))*k*e, 2), round(y+np.sin(np.radians(tour))*k*e, 2), .8) for k in np.linspace(-.35, .4, 5)*(10.5 if n[-1] == 'A' else 8.6)]
            elif n.startswith(('Tronc', 'Pieu', 'Eclat', 'Levee_A', 'Levee_B', 'Roc_A', 'Lune_A', 'Socle')) and r > .3: obst.append((round(x, 2), round(y, 2), r*(.8 if n.startswith(('Levee', 'Roc', 'Lune')) else 1)))
        f = f'{DEPOT}/Assets/Orc/Modele/Acte1_{lieu}.json'; json.dump(dict(pieces=pieces, obstacles=[dict(x=a, y=b, z=round(c, 2)) for a, b, c in obst], rayons=[dict(forme=n, r=0 if n in ('Semis_Dalle_A', 'Semis_Dalle_B', 'Semis_Lune_B', 'Semis_Branche') else round(r, 2)) for n, r in R.items() if n.startswith('Semis')]), open(f, 'w'), indent=0); print(lieu, len(pieces), 'pieces', len(obst), 'obstacles')
def fbx(lieux):
    """One file per place, each shape at the origin. Blender writes the folder of the source in it: wiped, the repository is public."""
    for lieu in lieux:
        f = f'{DEPOT}/Assets/Orc/Modele/Acte1_{lieu}.fbx'; b0 = f'{TR}/{lieu.lower()}.blend'; bpy.ops.wm.open_mainfile(filepath=b0); bpy.ops.object.select_all(action='DESELECT')
        for o in bpy.data.objects:
            if 'rayon' in o: o.location = (0, 0, 0); o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='Z', axis_up='Y', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, colors_type='SRGB', prioritize_active_color=True, add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
        b = open(f, 'rb').read()
        for x in {os.path.abspath(b0).encode(), b0.encode(), os.path.expanduser('~').encode()}: b = b.replace(x, b'/'+b'_'*(len(x)-1))
        open(f, 'wb').write(b); print('FBX', lieu, len(b)//1024, 'Ko', os.path.expanduser('~').encode() in b)
def texture():
    """Grain of the bark out of the scanned willow (Poly Haven, bark_willow, CC0): slope (RG), how light (B), height (A). Same packing as T_Colosse_Grain."""
    def lire(n): i = bpy.data.images.load(ICI+'/../../ecorce_concept/v2/ref/tex/bark_willow_'+n+'.jpg'); i.colorspace_settings.name = 'Non-Color'; w, h_ = i.size; a = np.empty(w*h_*4, np.float32); i.pixels.foreach_get(a); return a.reshape(h_, w, 4)[..., :3]
    def passe(c, s): f = np.fft.rfft2(c); y, x = np.fft.fftfreq(c.shape[0])[:, None]*c.shape[0], np.fft.rfftfreq(c.shape[1])[None]*c.shape[1]; return np.fft.irfft2(f*(1-np.exp(-(x*x+y*y)/(2*s**2))), c.shape)
    c = passe(lire('diffuse').mean(2), 5.); d = passe(lire('displacement').mean(2), 3.); n = lire('nor_gl'); o = np.stack([n[..., 0], n[..., 1], np.clip(.5+c*2.2+d*.9, 0, 1), np.clip(.5+d*1.6, 0, 1)], 2).astype(np.float32)
    o = o.reshape(o.shape[0]//2, 2, o.shape[1]//2, 2, 4).mean((1, 3)).astype(np.float32); c = o[..., 0]
    i = bpy.data.images.new('T', c.shape[1], c.shape[0], alpha=True, is_data=True); i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(o.ravel()); i.filepath_raw = DEPOT+'/Assets/Orc/Textures/T_Acte1_Ecorce.png'; i.file_format = 'PNG'; i.save(); print('texture', o.mean((0, 1)))
if __name__ == '__main__':
    quoi = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['modele']; lieux = [l for l in MATS if l in quoi] or list(MATS)
    if 'modele' in quoi: modele(lieux)
    if 'cuire' in quoi: cuire(lieux)
    if 'json' in quoi: ecrire(lieux)
    if 'fbx' in quoi: fbx(lieux)
    if 'texture' in quoi: texture()
