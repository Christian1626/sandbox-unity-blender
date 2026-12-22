"""Hair cap, topknot, ponytail, brows, beard, ribbons."""
from lib import *
import body

HEAD = None
def hd():
    global HEAD
    if HEAD is None: HEAD = body.head()
    return HEAD
KNOT = A(0,-.004,2.232)
def snap(c, off, n=10):
    for _ in range(n): c = c-hd().grad(c)*np.clip(hd().at(c)-off, -.02, .02)[:,None]
    return c

def lock(q, pts, w, h, up, n=14, tip=.04, start=.35, m=0, roll=0., wave=0.):
    """Pointed strand: w,h half sizes at the fullest point, ridged section."""
    c = catmull(pts, n); u = np.linspace(0, 1, n); up = np.asarray(up, float)
    if up.ndim == 2 and len(up) != n: up = unit(np.stack([np.interp(u, np.linspace(0, 1, len(up)), up[:,k]) for k in range(3)], 1))
    e = np.where(u < .28, start+(1-start)*smooth(0, .28, u), 1-(1-tip)*smooth(.45, 1.0, u)**1.3)
    if wave: c = c+unit(np.cross(np.gradient(c, axis=0), np.broadcast_to(np.asarray(up, float), c.shape)))*(wave*np.sin(u*5.5)*u)[:,None]
    k = np.linspace(-1, 1, 5); sec = np.vstack([np.c_[k, [.05,.80,1.,.72,.05]], np.c_[k[::-1][1:-1], [-.55,-.7,-.55]]])[::-1]
    q.add(*sweep(c, w*e, h*e, up, shape=sec, roll=roll), m)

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
    q = Parts()
    # combed strands from the hairline up to the knot
    starts = []
    for x in np.linspace(-.054, .054, 21): starts.append((x, -.17+.6*abs(x), 2.140+.45*min(abs(x), .034)))
    for sd in (1, -1):
        for y, z in ((-.118,2.150),(-.108,2.130),(-.102,2.110),(-.099,2.090),(-.095,2.070),(-.090,2.050),(-.084,2.030),(-.076,2.014)): starts.append((sd*.078, y, z))
        for y, z in ((-.03,2.055),(-.005,2.02),(.02,2.00)): starts.append((sd*.080, y, z))
        starts.append((sd*.045, .055, 1.995))
    more = [((a[0]+b[0])/2, (a[1]+b[1])/2, (a[2]+b[2])/2) for a, b in zip(starts[21:], starts[22:]) if a[0]*b[0] > 0 and abs(a[1]-b[1]) < .03]
    for i, p in enumerate(starts+more):
        p = A(*p); e = KNOT+A(p[0]*.42, np.clip(p[1], -.06, .05)*.55, -.040); mid = (p+e)/2+unit((p+e)/2-A(0,-.06,2.06))*.03
        c = snap(catmull([p+A(0,-.006,-.006 if p[1] > -.09 else 0), p, mid, e], 18), .0075); c[-1] = e
        lock(q, c, rng.uniform(.0062,.0095), rng.uniform(.0032,.0050), hd().grad(c), n=18, start=.04, tip=.55, roll=rng.uniform(-.15,.15))
    # spiky tufts along forehead, temple and sideburn
    for sd in (1, -1):
        for p, d in (((.004,-.176,2.145),(.002,-.010,-.015)),((.018,-.172,2.151),(.004,-.010,-.012)),((.033,-.162,2.158),(.006,-.010,-.010)),((.050,-.142,2.160),(.004,-.016,-.004)),
                     ((.064,-.124,2.156),(.002,-.020,.002)),((.073,-.110,2.134),(.002,-.020,-.004)),((.077,-.104,2.112),(.002,-.018,-.010)),((.080,-.101,2.090),(0,-.014,-.014)),
                     ((.081,-.096,2.068),(0,-.010,-.022)),((.080,-.091,2.046),(0,-.008,-.026)),((.080,-.084,2.026),(0,-.006,-.022)),((.079,-.076,2.018),(0,-.002,-.018))):
            p = A(*p)*A(sd,1,1); d = A(*d)*A(sd,1,1)
            g = rng.uniform(.7,1.25); c = snap(catmull([p-d*1.6, p, p+d*g], 9), .0060); lock(q, c, .0070*rng.uniform(.8,1.2), .0024, hd().grad(c), n=9, start=.5, tip=.05)
    # loose hair behind the ears and at the nape
    for sd in (1, -1):
        for i, (a, b, c_, d_, w) in enumerate((((.074,-.010,2.075),(.092,.030,2.020),(.098,.066,1.980),(.128,.095,1.925),.019),((.070,.005,2.060),(.082,.055,2.005),(.080,.090,1.965),(.090,.130,1.925),.019),
                     ((.074,-.020,2.050),(.094,.010,1.995),(.112,.030,1.955),(.145,.040,1.915),.014),((.076,-.030,2.040),(.092,-.012,1.985),(.104,-.004,1.945),(.120,.005,1.900),.010))):
            f = A(sd,1,1); lock(q, [A(*a)*f, A(*b)*f, A(*c_)*f, A(*d_)*f], w, .0075, (sd*.8,.6,.2), n=14, start=.6, tip=.04, wave=.004)
        for x, z, w in ((.012,1.955,.017),(.036,1.958,.017),(.060,1.968,.015)):                       # nape, combed flat
            c = snap(catmull([(sd*x,.01,2.09),(sd*x*1.05,.05,2.04),(sd*x*1.08,.07,2.00),(sd*x*1.1,.08,z-.012)], 14), .0085); lock(q, c, w, .0050, hd().grad(c), n=14, start=.7, tip=.10)
    # long wisps falling from the knot on both sides of the face
    for sd, dx in ((1,.0),(-1,.012)):
        for k in range(3):
            lock(q, [(sd*.060,.03,2.300),(sd*(.118+.008*k),.055,2.270-.02*k),(sd*(.142+.007*k+dx),.060,2.180-.02*k),(sd*(.146+.008*k),.055,2.080),(sd*(.165-.012*k),.045,1.985+.025*k)], .0125-.0025*k, .005, (sd,0.3,0), n=22, start=.5, tip=.03, wave=.006)
    q.make('HR_Strands', ['M_Hair'], col='Orc_Hair', angle=70)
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
    q = Parts(); N = 40; g = catmull(GUIDE, N); T = unit(np.gradient(g, axis=0)); X = unit(A(1,0,0)-T*(T@A(1,0,0))[:,None]); Y = np.cross(T, X); u = np.linspace(0, 1, N)
    wx = I_(u, [0,.05,.12,.22,.36,.52,.75,1], [.036,.088,.126,.128,.108,.090,.066,.018]); wy = I_(u, [0,.05,.12,.22,.36,.52,.75,1], [.036,.066,.088,.096,.094,.084,.060,.016])
    sec = 14; cut = smooth(1., .82, u); V, F = sweep(g[:39], (wx*.80*cut)[:39]+.0005, (wy*.80*cut)[:39]+.0005, -Y[:39], sec); q.add(V, F)
    layers = [(.98, 6, .088, .034), (1.06, 7, .040, .018), (.80, 8, .036, .016), (1.12, 16, .012, .008)]              # six heavy locks, then finer ones on top
    for r, cnt, w, h in layers:
        for i in range(cnt):
            a = 2*np.pi*(i+rng.uniform(-.25,.25))/cnt; end = rng.uniform(.66, 1.0) if r == 1 else rng.uniform(.8, 1.0)
            n = 22; uu = np.linspace(0, end, n); tw = a+rng.uniform(-.35,.35)*uu
            idx = uu*(N-1); f = lambda M: np.stack([np.interp(idx, np.arange(N), M[:,k]) for k in range(3)], 1)
            ex = np.interp(uu, u, wx)*r; ey = np.interp(uu, u, wy)*r; flare = 1+1.1*smooth(.6,1.,uu/end)*rng.uniform(-.3,1)
            rad = f(X)*(np.cos(tw)*ex*flare)[:,None]+f(Y)*(np.sin(tw)*ey*flare)[:,None]
            lock(q, f(g)+rad, w*rng.uniform(.8,1.15), h, unit(rad), n=n, start=.40, tip=.03, wave=rng.choice([-1,1])*rng.uniform(.4,1)*(.034 if w > .08 else .020))
    # free wisps
    for k in range(5):
        a = (.3,2.8,1.2,1.9,-.4)[k]; n = 20; uu = np.linspace(.22, rng.uniform(.85,1.0), n); idx = uu*(N-1)
        f = lambda M: np.stack([np.interp(idx, np.arange(N), M[:,j]) for j in range(3)], 1)
        s = 1.08+.16*np.sin(uu*5+k); rad = f(X)*(np.cos(a)*np.interp(uu, u, wx)*s)[:,None]+f(Y)*(np.sin(a)*np.interp(uu, u, wy)*s)[:,None]
        lock(q, f(g)+rad, .009, .005, unit(rad), n=n, start=.3, tip=.03, wave=.02)
    q.make('HR_Ponytail', ['M_Hair'], col='Orc_Hair', angle=70)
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
    wipe('HF_'); wipe('AC_BeardTie'); q = Parts(); rng = np.random.default_rng(9)
    # brows: heavy, slanted, tufted outside
    for sd in (1, -1):
        f = A(sd,1,1)
        c = snap(catmull([A(.007,-.214,2.073)*f, A(.024,-.216,2.084)*f, A(.044,-.204,2.099)*f, A(.061,-.176,2.111)*f, A(.073,-.146,2.120)*f], 16), .0018)
        lock(q, c, .0088, .0030, hd().grad(c), n=16, start=.55, tip=.08)
        for j in range(15):
            u = j/14; t = u*13.5; i0 = int(t); p = lerp(c[i0], c[i0+1], t-i0); along = unit(c[min(i0+2,15)]-c[i0])
            d = along*lerp(.022, .030, u)+A(0,0,lerp(.010, .005, u)*rng.uniform(.5,1.2)); s0 = p-d*.45-A(0,0,.005*rng.uniform(-.6,1))
            k = snap(np.array([s0, s0+d*.5, s0+d]), .0028); lock(q, k, .0044*rng.uniform(.7,1.3), .0026, hd().grad(k), n=8, start=.35, tip=.05)
    # beard gathers at a red tie
    tie = A(0,-.214,1.846)
    core = [(0,-.176,1.946),(0,-.198,1.918),(0,-.210,1.880),tuple(tie)]
    q.add(*sweep(catmull(core, 14), [.052,.046,.030,.015], [.022,.026,.022,.013], (0,-1,.1), 16))
    for row, (cnt, xm, z0, wd) in enumerate(((23,.071,1.952,.0095),(17,.062,1.942,.0100),(9,.042,1.934,.0100))):
        for i in range(cnt):
            x = xm*(2*i/(cnt-1)-1)+rng.uniform(-.0015,.0015); ax = abs(x)/xm
            p = snap(A(x, -.215+.085*ax**2, z0+.022*ax**2+rng.uniform(-.006,.015))[None], .0005)[0]; n = hd().grad(p[None])[0]
            th = 1.45*x/xm; out = A(math.sin(th), -math.cos(th), 0); lift = (.007,.003,.010)[row]
            c1 = A(0,-.198,1.918)+out*A(.051,.028,0)*(1+lift*8)+A(0,0,.004*(1-ax)); c2 = A(0,-.210,1.880)+out*A(.033,.024,0)*(1+lift*8); e = tie+out*A(.015,.013,0)+A(0,0,.006)
            lock(q, [p+n*.0015, p*.45+c1*.55+n*.003, c1, c2, e], wd*rng.uniform(.85,1.15), .0052, out+A(0,0,.1), n=18, start=.05, tip=.60, wave=rng.uniform(-.002,.002))
    for x, L in ((-.054,.050),(.054,.052),(-.044,.072),(.045,.066),(-.030,.082),(.031,.085)):               # stray ends
        lock(q, [(x*.98,-.180,1.945),(x*1.04,-.194,1.915),(x*1.0,-.202,1.945-L)], .0062, .0036, (x*6,-1,0), n=9, start=.6, tip=.04)
    for i in range(15):
        a = 2*np.pi*i/15+rng.uniform(-.1,.1); r = .011; e = rng.uniform(.095,.130)
        lock(q, [tie+A(r*np.cos(a),r*.8*np.sin(a),-.004), tie+A(.019*np.cos(a),.016*np.sin(a)-.002,-.040), tie+A(.013*np.cos(a),.012*np.sin(a)+.004,-.075), tie+A(.010*np.cos(a),.008*np.sin(a)+.012,-e)], .0066, .0046, (np.cos(a),np.sin(a),0), n=12, start=.5, tip=.04)
    q.make('HF_Hair', ['M_Hair'], col='Orc_Hair', angle=70)
    q = Parts(); a = np.linspace(0, 2*np.pi, 28, endpoint=False)
    for i, z in enumerate((.011,.001,-.009)):
        r = .0185-.001*abs(i-1); P = np.c_[r*np.cos(a), r*.85*np.sin(a), .0018*np.sin(a*1+i*2)]+tie+A(0,-.002,z); q.add(*sweep(P, .0068, .0042, unit(P-P.mean(0)), closed=True, shape=STRAP))
    q.make('AC_BeardTie', ['M_Red'], col='Orc_Accessories')
