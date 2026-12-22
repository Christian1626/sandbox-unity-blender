"""Curved sabre, traced from the 'Arme' drawing. Local axes: x along the blade, y towards the spine, z thickness."""
from lib import *
import body
from hair import strip
K = 1/845                     # drawing pixels to metres
OX, OY = 212, 168             # grip centre in the drawing
SP = [(400,143),(520,146),(650,148),(760,143),(870,130),(940,118),(1000,105),(1080,84),(1150,62),(1195,42),(1227,24)]
ED = [(400,236),(520,244),(650,250),(760,255),(850,256),(985,242),(1080,205),(1130,168),(1165,125),(1200,75),(1227,24)]
HA = [(400,196),(418,206),(440,192),(505,212),(555,195),(620,213),(655,210),(725,195),(785,215),(815,205),(865,202),(925,180),(990,187),(1040,146),(1140,92),(1152,70),(1227,24)]
def P2(l): l = np.array(l, float); return np.c_[(l[:,0]-OX)*K, (OY-l[:,1])*K]

def build_sword():
    wipe('WP_'); q = Parts(); sp, ed, ha = P2(SP), P2(ED), P2(HA)
    n = 90; u = np.unique(np.r_[np.linspace(0,1,n), np.interp(ha[:,0], [ha[0,0],ha[-1,0]], [0,1])]); n = len(u)
    x = lerp(sp[0,0], sp[-1,0], u); sm = catmull(sp, 200); em = catmull(ed, 200)
    ys = np.interp(x, sm[:,0], sm[:,1]); ye = np.interp(x, em[:,0], em[:,1]); yh = np.clip(np.interp(x, ha[:,0], ha[:,1]), ye, ys)
    t = .0085*(1-.75*smooth(.75,1,u)); rows = [(ys, t*.55), (ys-.006*(1-u**6), t), (yh+.0016, t*.86), (yh-.0016, t*.80), (ye, np.full(n,.0006))]
    for s in (1, -1):
        V = np.concatenate([np.c_[x, y, s*h] for y, h in rows]); F, M = [], []
        for r in range(4):
            for i in range(n-1):
                f = (r*n+i, r*n+i+1, (r+1)*n+i+1, (r+1)*n+i); F.append(f if s < 0 else f[::-1]); M.append((1,0,2,1)[r])
        for m in (0,1,2): q.add(V, [f for f, k in zip(F, M) if k == m], m)
    i = np.arange(n-1); V = np.r_[np.c_[x, ys, t*.55], np.c_[x, ys, -t*.55]]; q.add(V, [(a, a+1, n+a+1, n+a) for a in i], 1)
    # guard: octagonal ring, inner disc, collar, prongs
    Rx = np.array([[0,0,1],[0,1,0],[-1,0,0]], float)                        # lathe axis -> x
    def octo(x0, x1, ry, rz, m, bev=.006, k=8):
        a = np.arange(k)*2*np.pi/k+np.pi/k; o = np.c_[np.sin(a)*ry, np.cos(a)*rz]
        L = [(x0,1-bev/ry),(x0+bev,1),(x1-bev,1),(x1,1-bev/ry)]
        V = np.concatenate([np.c_[np.full(k,X), o*s] for X, s in L]); F = [(i*k+j, i*k+(j+1)%k, (i+1)*k+(j+1)%k, (i+1)*k+j) for i in range(3) for j in range(k)]+[tuple(range(k))[::-1], tuple(3*k+j for j in range(k))]
        q.add(V, F, m)
    gx = (370-OX)*K
    octo(gx-.032, gx+.022, .118, .082, 3, .010); octo(gx-.044, gx+.032, .088, .058, 3, .006); octo(gx-.082, gx-.030, .052, .042, 3, .006); octo(gx-.066, gx-.050, .060, .049, 3, .004)
    for y0, y1, ln in ((.018,.062,.088),(-.080,-.040,.058)):
        for s in (1,-1):
            p = [(gx+.02,y0),(gx+ln*.55,y0),(gx+ln*.72,y0+.012),(gx+ln+.010,y1-.004),(gx+ln-.012,y1),(gx+.02,y1)]
            V, F = plate(p, .006, .024, .004, None); V = V*A(1,1,s); q.add(V, F if s > 0 else [f[::-1] for f in F], 3)
    # grip, binding, pommel
    q.add(*lathe([(.026,-.150),(.029,-.10),(.030,0),(.029,.08),(.027,.105)], 20, Rx, sq=(1,1)), 4)
    x0, x1 = -.128, .092; tt = np.linspace(0, 1, 170)
    for ph, sg in ((0,1),(math.pi,1),(.6,-1)):
        a = ph+sg*tt*2*np.pi*(4.6 if sg > 0 else 3.4); c = np.c_[lerp(x0,x1,tt), .0315*np.cos(a), .0315*np.sin(a)]; q.add(*sweep(c, .0125 if sg > 0 else .008, .0045, np.c_[0*a, np.cos(a), np.sin(a)], shape=STRAP), 5)
    octo((24-OX)*K-.004, (24-OX)*K+.016, .050, .044, 3, .006, 6); octo((24-OX)*K+.010, (100-OX)*K-.010, .062, .052, 3, .007, 6); octo((100-OX)*K-.014, (100-OX)*K+.006, .054, .046, 3, .004, 6)
    V = np.vstack(q.V)
    C, f, d, o = body.grip_center(); X = unit(f); Y = unit(A(0,0,1)-X*X[2]); Z = np.cross(X, Y); R = np.stack([X, Y, Z], 1); ORG = C
    q.V = [v@R.T+ORG for v in q.V]
    q.make('WP_Sabre', ['M_Blade','M_BladeEdge','M_BladeLine','M_Gold','M_LeatherWarm','M_Red'], col='Orc_Weapon', angle=30)
    # tassel tied behind the guard
    k = A(.108,-.030,.0)@R.T+ORG; q = Parts()
    q.add(*sphere(k+A(0,0,-.012), .021, 14, 10, (1,1,1.1)), 0)
    a = np.linspace(0, 2*np.pi, 28, endpoint=False); q.add(*sweep(np.c_[np.full(28,.108), .036*np.cos(a), .034*np.sin(a)]@R.T+ORG, .010, .006, np.c_[0*a, np.cos(a), np.sin(a)]@R.T, closed=True, shape=STRAP), 0)
    s = -1
    strip(q, [k, k+A(-.020,.010,-.080), k+A(-.055,.035,-.170), k+A(-.080,.055,-.270)], [.014,.022,.036,.048], [(-.4,-1,.1),(-.2,-1,.2),(-.5,-1,.1)], tail=.050, folds=.007, rng=np.random.default_rng(21))
    strip(q, [k, k+A(.010,-.010,-.075), k+A(.015,.000,-.150), k+A(.0,.020,-.215)], [.013,.019,.030,.038], [(.3,-1,.1),(.4,-1,.1),(.2,-1,.2)], tail=.045, folds=.006, rng=np.random.default_rng(22))
    q.make('WP_Tassel', ['M_Red'], col='Orc_Weapon', angle=50)
