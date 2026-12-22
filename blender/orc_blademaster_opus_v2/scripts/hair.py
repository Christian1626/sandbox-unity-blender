"""Hair cap, topknot, ponytail, brows, beard, ribbons."""
from lib import *
import body, matieres

class Grille:
    """Distance to the skull, computed once on a 4 mm grid: the strips read it thousands of times."""
    def __init__(s, H, lo=(-.17,-.27,1.80), hi=(.17,.17,2.26), v=.004):
        s.lo, s.v = A(*lo), v; s.n = np.ceil((A(*hi)-s.lo)/v).astype(int)+1; s.d = H.at(np.stack(np.meshgrid(*[s.lo[i]+v*np.arange(s.n[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3)).reshape(s.n)
        P = np.random.default_rng(0).uniform(s.lo, A(*hi), (4000,3)); d = H.at(P); m = np.abs(d) < .02; e = np.abs(s.at(P)-d)[m]; print('GRILLE ecart mm: 95%% %.2f, max %.2f' % (np.quantile(e, .95)*1000, e.max()*1000)); assert np.quantile(e, .95) < .0005
    def at(s, P):
        q = np.clip((np.asarray(P, float)-s.lo)/s.v, 0, s.n-1.001); i = q.astype(int); f = q-i; r = 0
        for a in range(8): o = np.array([a & 1, a >> 1 & 1, a >> 2]); r = r+s.d[tuple((i+o).T)]*np.prod(np.where(o, f, 1-f), 1)
        return r
    def grad(s, P, e=.003): P = np.asarray(P, float); return unit(np.stack([s.at(P+e*k)-s.at(P-e*k) for k in np.eye(3)], 1))
HEAD = None
def hd():
    global HEAD
    if HEAD is None: HEAD = Grille(body.head())
    return HEAD
KNOT = A(0,-.004,2.232)
def snap(c, off, n=10):
    for _ in range(n): c = c-hd().grad(c)*np.clip(hd().at(c)-off, -.02, .02)[:,None]
    return c

class Cartes:
    """Hair as layers of textured strips. Bands of T_Orc_Meches.png; UV: ATLAS strand texture, METRE (0 root to 1 tip of the whole hair, shade 0 buried to 1 outside), COUCHE (random, unused). Normals follow the volume, not the strip."""
    def __init__(s): s.V, s.F, s.N, s.U, s.L, s.C, s.n = [], [], [], [], [], [], 0; s.rng = np.random.default_rng(21)
    def carte(s, pts, w, up, bande, n=16, ombre=1., u=(0,1), long=(0,1), bombe=.30, cols=4, fuseau=None, vrille=0.):
        c = catmull(pts, n) if len(pts) != n else np.asarray(pts, float); k = np.linspace(0, 1, n); up = np.asarray(up, float); T = unit(np.gradient(c, axis=0)); up = np.broadcast_to(up, c.shape) if up.ndim == 1 else np.stack([np.interp(k, np.linspace(0, 1, len(up)), up[:,j]) for j in range(3)], 1)
        O = unit(up-(up*T).sum(1)[:,None]*T); B = np.cross(T, O); r = vrille*k; O, B = O*np.cos(r)[:,None]+B*np.sin(r)[:,None], B*np.cos(r)[:,None]-O*np.sin(r)[:,None]
        W = np.broadcast_to(w, (n,))*(np.interp(k, *fuseau) if fuseau else 1.); x = np.linspace(-1, 1, cols); v0, v1 = matieres.BANDES[bande][:2]; e = .004*(v1-v0); sens = s.rng.choice([-1, 1]); a = s.rng.uniform()
        P = c[:,None]+B[:,None]*(x[None,:,None]*W[:,None,None])+O[:,None]*((bombe*(1-x*x))[None,:,None]*W[:,None,None]); N = unit(O[:,None]+B[:,None]*(x*.55)[None,:,None])
        g = lambda q: np.broadcast_to(np.asarray(q, float), (n, cols)).ravel(); K = k[:,None]
        s.V.append(P.reshape(-1, 3)); s.N.append(N.reshape(-1, 3)); s.U.append(np.c_[g(u[0]+(u[1]-u[0])*K), g(v0+e+(v1-v0-2*e)*(sens*x+1)/2)]); s.L.append(np.c_[g(long[0]+(long[1]-long[0])*K), g(np.broadcast_to(ombre, (n,))[:,None])]); s.C.append(np.c_[g(a), g(0)])
        s.F += [(s.n+i*cols+j, s.n+i*cols+j+1, s.n+(i+1)*cols+j+1, s.n+(i+1)*cols+j) for i in range(n-1) for j in range(cols-1)]; s.n += n*cols
    def noyau(s, pts, w, h, up, n=16, ombre=.25, long=(0,1), sec=8):
        """Dark filled bundle under the strips: no daylight through the hair."""
        c = catmull(pts, n) if len(pts) != n else np.asarray(pts, float); V, _ = sweep(c, w, h, up, sec, caps=False); V = V.reshape(n, sec, 3); V = np.concatenate([V, V[:,:1]], 1); m = sec+1; k = np.linspace(0, 1, n)[:,None]; v0, v1 = matieres.BANDES['plein'][:2]; g = lambda q: np.broadcast_to(q, (n, m)).ravel()
        s.V.append(V.reshape(-1, 3)); s.N.append(unit(V-c[:,None]).reshape(-1, 3)); s.U.append(np.c_[g(k), g(v0+.004+(v1-v0-.008)*np.linspace(0, 1, m)[None])]); s.L.append(np.c_[g(long[0]+(long[1]-long[0])*k), g(ombre)]); s.C.append(np.c_[g(.5), g(0)])
        s.F += [(s.n+i*m+j, s.n+i*m+j+1, s.n+(i+1)*m+j+1, s.n+(i+1)*m+j) for i in range(n-1) for j in range(sec)]; s.n += n*m
    def make(s, nom):
        V = np.vstack(s.V); me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], s.F); assert not me.validate(), nom; o = bpy.data.objects.new(nom, me); coll('Orc_Hair').objects.link(o); me.materials.append(bpy.data.materials.get('M_Hair')); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
        for l, d in (('ATLAS', s.U), ('METRE', s.L), ('COUCHE', s.C)): me.uv_layers.new(name=l).data.foreach_set('uv', np.vstack(d)[vi].astype(np.float32).ravel())
        me.attributes.new('FN', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.vstack(s.N).astype(np.float32).ravel()); print('CARTES', nom, len(s.V), 'pieces', len(s.F)*2, 'tris'); return o

def hairline(P):
    """>0 inside the hair region. Widow's peak, receding temples, sideburn, nape."""
    x, y, z = np.abs(P[:,0]), P[:,1], P[:,2]
    j = lambda v: 2*np.abs(v % 1-.5)-.5
    top = z-(2.142+.45*np.minimum(x, .034)+.35*np.maximum(x-.034, 0))+.006*j(x*70)
    side = np.minimum(y-(-.100+.16*np.maximum(2.080-z, 0)+.10*np.maximum(z-2.12, 0))+.004*j(z*41+y*8), z-2.008)
    back = np.minimum(y+.040, z-(1.950+.35*np.maximum(.03-y, 0)))
    return np.maximum(np.maximum(top, side), back)

def build_hair():
    for p in ('HR_',): wipe(p)
    rng = np.random.default_rng(5)
    H = body.head()
    V, F = _mesh_cap(H, (-.13,-.22,1.97), (.13,.10,2.215), .0018, .0075)
    ob = obj('HR_Cap', V, F, 'M_Hair', 'Orc_Hair', decimate=22000)
    q = Cartes(); surf = lambda P, e: snap(np.asarray(P, float), e)
    # hairline as a line on the skull, from the middle of the forehead to the nape; every strip starts there and is combed up to the knot
    bord = catmull([(0,-.172,2.142),(.030,-.158,2.158),(.054,-.138,2.164),(.074,-.118,2.150),(.078,-.104,2.118),(.079,-.097,2.086),(.079,-.089,2.048),(.078,-.076,2.014),(.080,-.034,2.050),(.080,-.004,2.018),(.074,.030,1.990),(.045,.055,1.972),(.0,.068,1.962)], 200)
    for couche, (nb, e, w, bande, om) in enumerate(((46, .0085, .0135, 'dense', .55), (44, .0115, .0115, 'dense2', .85), (30, .0140, .0095, 'moyen', 1.), (16, .0165, .0100, 'rare', 1.))):
        for sd in (1, -1):
            for i in range(nb):
                s = np.clip((i+rng.uniform(.1,.9))/nb, 0, 1); p = bord[int(s*199)]*A(sd,1,1); fin = KNOT+A(p[0]*.42, np.clip(p[1], -.06, .05)*.55, -.036+.004*couche); m = (p+fin)/2+unit((p+fin)/2-A(0,-.06,2.06))*.03; dep = p+unit(p-fin)*(.004+.006*rng.uniform())
                c = surf(catmull([dep, p+(m-p)*.4, m, fin], 13), e); c[0] = surf(dep[None], .0035)[0]; c[-1] = fin
                q.carte(c, w*rng.uniform(.8,1.2), hd().grad(c), bande, n=13, ombre=np.linspace(om, .75*om, 13), long=(0,.22), bombe=.12, cols=3, fuseau=([0,.25,1],[.9,1.,.55]), u=(0,.72))
    # short hair breaking the edge, forehead to sideburn
    for sd in (1, -1):
        for i in range(54):
            s = i/53*.62; p = bord[int(s*199)]*A(sd,1,1); av = bord[min(int(s*199)+6, 199)]*A(sd,1,1)-p; d = unit(unit(av)*rng.uniform(.3,1.1)+A(0,-.55,-.10)+A(0,0,-.6*(s > .25))); L = rng.uniform(.016,.032)
            c = surf([p-d*L*.7+A(0,.004,.004), p, p+d*L*.6, p+d*L], .0045); q.carte(c, rng.uniform(.0045,.0075), hd().grad(c), 'touffe', n=6, ombre=.8, long=(0,.12), bombe=.2, cols=3)
    # loose hair behind the ears and on the nape
    for sd in (1, -1):
        f = A(sd,1,1)
        for a_, b_, c_, d_, w in (((.074,-.010,2.075),(.092,.030,2.020),(.098,.066,1.980),(.128,.095,1.925),.019),((.070,.005,2.060),(.082,.055,2.005),(.080,.090,1.965),(.090,.130,1.925),.019),((.074,-.020,2.050),(.094,.010,1.995),(.112,.030,1.955),(.145,.040,1.915),.014),((.076,-.030,2.040),(.092,-.012,1.985),(.104,-.004,1.945),(.120,.005,1.900),.010)):
            P = np.array([A(*a_)*f, A(*b_)*f, A(*c_)*f, A(*d_)*f]); u = A(sd*.8,.6,.2)
            for j, (bd, ec, om) in enumerate((('dense',0,.45),('dense2',.005,.8),('moyen2',.010,1.),('moyen',.012,1.),('rare',.018,1.))): g = rng.normal(0, .006, (4,3))*np.linspace(.2,1.6,4)[:,None]; q.carte(P+unit(u)*ec+g, w*rng.uniform(.9,1.3), u, bd, n=12, ombre=om, long=(.1,.8), bombe=.35, vrille=rng.uniform(-.5,.5), fuseau=([0,.4,1],[.7,1.,.6]))
        for x, z, w in ((.012,1.955,.019),(.036,1.958,.019),(.060,1.968,.017)):
            for j, bd in enumerate(('dense','moyen','moyen2')): c = snap(catmull([(sd*x,.01,2.09),(sd*x*1.05,.05,2.04),(sd*x*1.08,.07,2.00),(sd*x*1.1+rng.uniform(-.006,.006),.08,z-.012-.014*j)], 12), .0085+.003*j); q.carte(c, w, hd().grad(c), bd, n=12, ombre=.6+.2*j, long=(.1,.6), bombe=.12)
    # long wisps falling from the knot on both sides of the face
    for sd, dx in ((1,.0),(-1,.012)):
        for k in range(5):
            P = np.array([(sd*.060,.03,2.300),(sd*(.118+.007*k),.055,2.270-.014*k),(sd*(.142+.006*k+dx),.060,2.180-.014*k),(sd*(.146+.007*k),.055,2.080),(sd*(.165-.010*k),.045,1.985+.020*k)])+rng.normal(0, .004, (5,3)); q.carte(P, (.016,.013,.013,.012,.014)[k], (sd,.3,0), ('moyen','moyen2','touffe','rare','fou')[k], n=20, long=(.15,.95), vrille=rng.uniform(-.8,.8))
    q.make('HR_Strands')
    build_tail(rng)

def _mesh_cap(H, lo, hi, vox, th):
    lo, hi = A(*lo), A(*hi); n = np.ceil((hi-lo)/vox).astype(int)+1
    X = np.stack(np.meshgrid(*[lo[i]+vox*np.arange(n[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3)
    d = H.at(X)-th; m = -hairline(X)*.85; g = np.maximum(d, m)
    h = np.maximum(.006-np.abs(d-m), 0)/.006; g = np.float32((g+h*h*.0015).reshape(n)); g[[0,-1]] = 1; g[:,[0,-1]] = 1; g[:,:,[0,-1]] = 1
    G = vdb.FloatGrid(4*vox); G.copyFromArray(np.clip(g, -4*vox, 4*vox)); G.gridClass = vdb.GridClass.LEVEL_SET; G.transform = vdb.createLinearTransform(voxelSize=vox)
    P, Q = G.convertToQuads(isovalue=0.); return P+lo, Q[:, ::-1]

GUIDE = [(0,0,2.262),(0,.010,2.318),(0,.060,2.362),(.012,.170,2.388),(.034,.310,2.350),(.062,.425,2.235),(.092,.495,2.070),(.118,.545,1.890),(.135,.625,1.715)]       # further back and centred: clear of the shoulder guard
def build_tail(rng):
    wipe('AC_Hairband')
    q = Cartes(); N = 60; g = catmull(GUIDE, N); T = unit(np.gradient(g, axis=0)); X = unit(A(1,0,0)-T*(T@A(1,0,0))[:,None]); Y = np.cross(T, X); u = np.linspace(0, 1, N); f = lambda M, k: np.stack([np.interp(k, u, M[:,j]) for j in range(3)], 1)
    wx = I_(u, [0,.05,.12,.22,.36,.52,.75,1], [.030,.074,.104,.108,.098,.092,.088,.080]); wy = I_(u, [0,.05,.12,.22,.36,.52,.75,1], [.030,.056,.074,.084,.088,.090,.090,.080])
    # separate locks leave the ring together, then part and taper one by one: gaps open towards the tip
    q.noyau(g[:34], (wx*.66)[:34]*smooth(1.02, .55, u[:34]/u[33]), (wy*.66)[:34]*smooth(1.02, .55, u[:34]/u[33]), X[:34], n=34, ombre=.12, long=(0,.5), sec=12)
    for i in range(13):
        dedans = i >= 9; a = 2*np.pi*(i/9 if not dedans else (i-9)/4+.1)+rng.uniform(-.2,.2); rho = .74 if not dedans else .30; fin = (rng.uniform(.66,1.0) if not dedans else rng.uniform(.88,1.02)); n = 24; k = np.linspace(.0, min(fin, 1.), n); s = np.linspace(0, 1, n)
        ouvre = 1+.95*smooth(.35,1.,s)*rng.uniform(-.25,1); onde = .040*rng.choice([-1,1])*np.sin(s*rng.uniform(4.2,6.)+rng.uniform(-.5,.5))*smooth(.15,.6,s); aa = a+rng.uniform(-.5,.5)*s
        c = f(g, k)+f(X, k)*((np.cos(aa)*np.interp(k, u, wx)*rho*ouvre)+onde*np.sin(a))[:,None]+f(Y, k)*((np.sin(aa)*np.interp(k, u, wy)*rho*ouvre)+onde*np.cos(a))[:,None]
        r = (.040 if not dedans else .036)*rng.uniform(.85,1.15)*np.interp(s, [0,.10,.35,.70,1], [.50,.80,.98,.62,.08]); dh = unit(c-f(g, k)+1e-6); t_ = unit(np.gradient(c, axis=0)); e1 = unit(dh-(dh*t_).sum(1)[:,None]*t_); e2 = np.cross(t_, e1)
        q.noyau(c[:-3], (r*.62)[:-3], (r*.55)[:-3], e1[:-3], n=n-3, ombre=.18 if not dedans else .10, long=(0,fin*.9), sec=7)
        for cnt, ec, l, bd, om in ((6, .80, .66, ('dense','dense2'), .62), (6, 1.04, .52, ('dense2','moyen'), 1.), (3, 1.22, .42, ('moyen2','rare'), 1.)) if not dedans else ((5, .9, .7, ('dense','dense2'), .45),):
            for j in range(cnt):
                b_ = 2*np.pi*(j+rng.uniform(-.25,.25))/cnt+i; vr = rng.uniform(-.6,.6)*s; d = e1*np.cos(b_+vr)[:,None]+e2*np.sin(b_+vr)[:,None]; fl = 1+rng.uniform(-.2,.9)*smooth(.6,1.,s); P = c+d*(r*ec*fl)[:,None]+rng.normal(0, .004, 3)*s[:,None]
                dehors = .5+.5*(d*dh).sum(1); q.carte(P, np.maximum(r*l, .006)*rng.uniform(.85,1.2)*1.25, d, bd[j % 2], n=n, ombre=om*(.35+.65*dehors), long=(0,fin), bombe=.30)
    # breakup strips over the whole tail, then single hairs
    for i in range(34):
        fou = i >= 18; a = rng.uniform(0, 2*np.pi); k0 = rng.uniform(.0,.35); k1 = min(k0+rng.uniform(.45,.75), 1.); n = 20; k = np.linspace(k0, k1, n); s = np.linspace(0, 1, n); aa = a+rng.uniform(-.7,.7)*s; h = (1.02 if not fou else 1.10)+(.10 if not fou else .42)*s**1.5*rng.uniform(.2,1.)
        d = f(X, k)*np.cos(aa)[:,None]+f(Y, k)*np.sin(aa)[:,None]; P = f(g, k)+f(X, k)*(np.cos(aa)*np.interp(k, u, wx)*h)[:,None]+f(Y, k)*(np.sin(aa)*np.interp(k, u, wy)*h)[:,None]+(d*.014*np.sin(s*5+a)[:,None] if fou else 0)
        q.carte(P, rng.uniform(.016,.028), d, 'fou' if fou else ('moyen2','rare')[i % 2], n=n, long=(k0,k1), cols=3)
    q.make('HR_Ponytail')
    # red binding and gold ring
    q = Parts(); R = rot(-6,0,0)
    for i, z in enumerate((2.178,2.196,2.214)):
        a = np.linspace(0, 2*np.pi, 40, endpoint=False); r = .049-.001*i
        P = np.c_[r*np.cos(a), r*np.sin(a), .004*np.sin(a+i*2)]@R.T+A(0,-.006+.002*i,z); q.add(*sweep(P, .013, .0075, unit(P-P.mean(0)), closed=True, shape=STRAP, roll=.12*(i-1)), 0)
    q.add(*lathe([(.046,-.022),(.056,-.022),(.060,-.018),(.060,-.010),(.055,-.007),(.055,.008),(.061,.011),(.061,.021),(.056,.025),(.046,.025)], 40, R, KNOT+A(0,.002,.012)), 1)
    q.make('AC_Hairband', ['M_Red','M_Gold'], col='Orc_Accessories')
    ribbons()

def I_(x, a, b): return np.interp(x, a, b)

def strip(q, pts, wid, up, tail=.055, folds=.006, n=34, m=0, th=.0022, rng=None):
    """Cloth ribbon with a torn swallow-tail end."""
    rng = rng or np.random.default_rng(1)
    c = catmull(pts, n); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; T = unit(np.gradient(c, axis=0))
    U = np.array([np.interp(np.linspace(0,1,n), np.linspace(0,1,len(up)), np.asarray(up, float)[:,k]) for k in range(3)]).T; U = unit(U-(U*T).sum(1)[:,None]*T); B = np.cross(T, U)
    w = np.interp(np.linspace(0,1,n), np.linspace(0,1,len(wid)), wid); E = L[-1]
    s = np.linspace(0, E, 16); lo = [(x, -np.interp(x, L, w)*(1+rng.uniform(-.05,.03))) for x in s]; hi = [(x, np.interp(x, L, w)*(1+rng.uniform(-.05,.03))) for x in s]
    e = w[-1]; end = [(E+tail*.6,-e*.72),(E+tail*.25,-e*.45),(E+tail*.42,-e*.20),(E-tail*.35,e*.05),(E+tail*.30,e*.38),(E+tail*.22,e*.55),(E+tail,e*.98)]
    p = lo+end+hi[::-1]
    V, F = plate(p, 0, th, .0006, (.02,.010), 1); i = np.interp(V[:,0], L, np.arange(n)); f = lambda M: np.stack([np.interp(i, np.arange(n), M[:,k]) for k in range(3)], 1)
    ov = np.maximum(V[:,0]-E, 0)[:,None]*T[-1]; ww = np.interp(V[:,0], L, w)
    fold = folds*np.sin(V[:,1]/ww*3.6+V[:,0]*9)*smooth(0, .08, V[:,0])
    q.add(f(c)+ov+f(B)*V[:,1:2]+f(U)*(V[:,2]+fold)[:,None], F, m)

def ribbons():
    wipe('CL_Ribbon'); q = Parts()
    strip(q, [(-.02,.040,2.205),(-.085,.150,2.195),(-.190,.290,2.165),(-.310,.450,2.115),(-.430,.610,2.070),(-.540,.770,1.960)], [.024,.044,.062,.076,.086], [(0,.3,1),(-.3,.2,1),(-.5,-.2,.8),(-.2,-.1,1)], rng=np.random.default_rng(3), folds=.015)
    strip(q, [(-.02,.045,2.195),(-.050,.160,2.090),(-.095,.290,1.950),(-.140,.400,1.800),(-.180,.480,1.650),(-.200,.540,1.510)], [.024,.042,.058,.070,.078], [(-.3,.5,.8),(-.6,.5,.6),(-.8,.3,.4),(-.7,.6,.2)], rng=np.random.default_rng(4), folds=.015)
    q.make('CL_Ribbons', ['M_Red'], col='Orc_Clothes', angle=50)

def build_face_hair():
    wipe('HF_'); wipe('AC_BeardTie'); q = Cartes(); rng = np.random.default_rng(9)
    # brows: heavy and slanted, short hair in three layers combed outwards
    for sd in (1, -1):
        f = A(sd,1,1); c = snap(catmull([A(.007,-.214,2.073)*f, A(.024,-.216,2.084)*f, A(.044,-.204,2.099)*f, A(.061,-.176,2.111)*f, A(.073,-.146,2.120)*f], 16), .0010)
        q.noyau(c, .0068*np.interp(np.linspace(0,1,16), [0,.15,.7,1], [.6,1,.8,.1]), .0022, hd().grad(c), n=16, ombre=.35, sec=6)
        for couche, (nb, e, l) in enumerate(((24, .0026, .0062), (24, .0042, .0052), (16, .0058, .0045))):
            for j in range(nb):
                u = j/(nb-1); k = u*13.4; i0 = int(k); p = lerp(c[i0], c[i0+1], k-i0); along = unit(c[min(i0+2,15)]-c[i0]); d = along*lerp(.020,.032,u)*rng.uniform(.8,1.2)+A(0,0,lerp(.011,.004,u)*rng.uniform(.2,1.3)); s0 = p-d*.4-A(0,0,.0055*rng.uniform(-1,1))
                k_ = snap(np.array([s0, s0+d*.35, s0+d*.7, s0+d]), e); q.carte(k_, l*rng.uniform(.8,1.2), hd().grad(k_), 'touffe', n=6, ombre=.6+.2*couche, long=(0,.5), bombe=.2, cols=3)
    # beard: strips from the chin, three layers, gathered at a red tie
    tie = A(0,-.214,1.846); q.noyau([(0,-.176,1.946),(0,-.198,1.918),(0,-.210,1.880),tuple(tie)], np.interp(np.linspace(0,1,14), [0,.33,.66,1], [.050,.043,.027,.012]), np.interp(np.linspace(0,1,14), [0,.33,.66,1], [.020,.023,.019,.011]), (0,-1,.1), n=14, ombre=.18, long=(0,.6), sec=14)
    for cnt, xm, z0, wd, lift, bd, om in ((26,.063,1.954,.0105,.003,'dense',.6),(24,.060,1.952,.0100,.006,'dense2',.85),(18,.054,1.952,.0095,.009,'moyen',1.),(9,.048,1.952,.0100,.012,'rare',1.)):
        for i in range(cnt):
            x = xm*(2*i/(cnt-1)-1)+rng.uniform(-.002,.002); ax = min(abs(x)/xm, 1); p = snap(A(x, -.215+.085*ax**2, z0+.022*ax**2+rng.uniform(-.005,.014))[None], .0012+lift*.25)[0]; n = hd().grad(p[None])[0]
            th = 1.45*x/xm; out = A(math.sin(th), -math.cos(th), 0); c1 = A(0,-.198,1.918)+out*A(.051,.028,0)*(1+lift*8)+A(0,0,.004*(1-ax)); c2 = A(0,-.210,1.880)+out*A(.033,.024,0)*(1+lift*8); e = tie+out*A(.013,.011,0)+A(0,0,.004)
            q.carte([p+n*.001+A(0,0,.004), p*.45+c1*.55+n*.003, c1, c2, e], wd*rng.uniform(.85,1.2), out+A(0,0,.1), bd, n=16, ombre=np.linspace(om*.8, om, 16), long=(0,.6), u=(0,.70), bombe=.2, cols=3, fuseau=([0,.3,1],[.9,1.,.55]), vrille=rng.uniform(-.15,.15))
    for i in range(70):                                                                   # stubble: the beard starts thin on the chin and the jaw
        x = rng.uniform(-1,1); y = abs(x)**1.0; p = A(x*.046, -.215+.035*x*x, 1.964+.008*x*x+rng.uniform(-.010,.012)); d = A(x*.006,-.004,-rng.uniform(.018,.030)); c = snap(np.array([p, p+d*.35, p+d*.7, p+d]), .0030); q.carte(c, rng.uniform(.004,.007), hd().grad(c), 'touffe' if i % 2 else 'rare', n=6, ombre=.75, long=(0,.2), bombe=.15, cols=3)
    for i in range(14):                                                                   # ends that escape the tie
        x = (.030+.026*rng.uniform())*(1 if i % 2 else -1); L = rng.uniform(.040,.095); q.carte([(x*.98,-.180,1.947),(x*1.05,-.196,1.920),(x*1.02,-.204,1.946-L*.7),(x*rng.uniform(.8,1.15),-.202,1.946-L)], rng.uniform(.006,.010), (x*8,-1,0), ('touffe','rare')[i % 3 == 0], n=9, long=(0,.9), cols=3, vrille=rng.uniform(-.5,.5))
    q.noyau([tie+A(0,0,-.002), tie+A(0,0,-.040), tie+A(0,.004,-.080)], np.interp(np.linspace(0,1,8), [0,.4,1], [.011,.014,.004]), np.interp(np.linspace(0,1,8), [0,.4,1], [.010,.012,.004]), (0,-1,0), n=8, ombre=.2, long=(.5,.9), sec=8)
    for i in range(30):
        a = 2*np.pi*i/12+rng.uniform(-.15,.15); r = (.009,.013,.016)[i//12]; e = rng.uniform(.100,.138); o = A(np.cos(a),np.sin(a),0)
        q.carte([tie+o*A(r,r*.85,0)+A(0,0,-.003), tie+o*A(r+.008,r+.004,0)+A(0,-.002,-.040), tie+o*A(r*.9+.003,r*.8+.003,0)+A(0,.004,-.080), tie+o*A(r*.4+.004,r*.4+.003,0)+A(rng.uniform(-.006,.006),.012,-e)], (.0095,.0085,.0085)[i//12], o, ('dense2','moyen','touffe')[i//12], n=11, ombre=(.6,.9,1.)[i//12], long=(.5,1), cols=3, vrille=rng.uniform(-.3,.3))
    q.make('HF_Hair')
    q = Parts(); a = np.linspace(0, 2*np.pi, 28, endpoint=False)
    for i, z in enumerate((.011,.001,-.009)):
        r = .0185-.001*abs(i-1); P = np.c_[r*np.cos(a), r*.85*np.sin(a), .0018*np.sin(a*1+i*2)]+tie+A(0,-.002,z); q.add(*sweep(P, .0068, .0042, unit(P-P.mean(0)), closed=True, shape=STRAP))
    q.make('AC_BeardTie', ['M_Red'], col='Orc_Accessories')
