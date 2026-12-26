"""The bridge that carries the avenue over the void, and the cliffs at both ends. Everything follows the outline that plan.py writes (lines `vide`). Blender 5.2, windowless, after plan.py:
  ORC_DEPOT=<worktree> Blender -b --python pont.py -- modele cuire fbx
Frame of the avenue, in Unity's axes (x right, y up, z towards the gate), turned into Blender's at the end: Blender = -x, -z, y. Pieces that are used several times are made for a flank that looks at +z of Unity (-y here), with x along the bridge."""
import bpy, os, sys, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, ICI+'/../../porte_ramures/scripts'); TR = ICI+'/../travail'; DEPOT = os.path.abspath(os.environ.get('ORC_DEPOT', ICI+'/../../..'))
from champ import *; import jeu, porte
from siege import pierre_legere
L = [l.split() for l in open(ICI+'/plan.txt')]; P_ = np.array([[float(l[2]), float(l[3])] for l in L if l[0] == 'vide']); VIDE = {-1: P_[P_[:, 0] < 0], 1: P_[P_[:, 0] > 0]}
FLANC, PILES, DEMI, OUVRE, BAS, CLE = 11.4, (-13.9, 1.7, 17.3), 7.8, 5.6, -24., -1.75
CHUTES = {-1: (5.6,), 1: (-2.2, 13.4)}                                                           # where the masonry fell with the edge, see ENTAILLES in plan.py. Above: x of the flank; heart of the piers; half a span; half an opening; foot of the piers; top of the openings
def loin(Q, x, z):
    """Metres to the outline, positive in the void."""
    x, z = np.broadcast_arrays(x, z); p = np.stack([x.ravel(), z.ravel()], 1); a = Q; b = np.roll(Q, -1, 0); d = np.full(len(p), 1e9); dans = np.zeros(len(p), bool)
    for u, v in zip(a, b): e = v-u; w = p-u; t = np.clip(w@e/(e@e), 0, 1); d = np.minimum(d, np.hypot(*(w-t[:, None]*e).T)); c = (u[1] > p[:, 1]) != (v[1] > p[:, 1]); dans ^= c & (p[:, 0] < (v[0]-u[0])*(p[:, 1]-u[1])/np.where(v[1] == u[1], 1, v[1]-u[1])+u[0])
    return np.where(dans, d, -d).reshape(x.shape)
def bord(c, y): x = np.linspace(6, 13, 700); return x[np.argmax(loin(VIDE[c], c*x, np.full(700, y)) > 0)]      # where the deck ends
def bl(P): return np.asarray(P, float)*[-1, -1, 1]                                                  # x, z, y of Unity -> Blender
# ------------------------------------------------------------------ the floor of the whole act, with its two holes
def sol():
    from mathutils.geometry import delaunay_2d_cdt; V, E = [(-420, -640), (420, -640), (420, 300), (-420, 300)], [(0, 1), (1, 2), (2, 3), (3, 0)]
    for Q in VIDE.values(): n = len(V); V += [tuple(q) for q in Q]; E += [(n+i, n+(i+1) % len(Q)) for i in range(len(Q))]
    from mathutils import Vector; V, _, F, *_ = delaunay_2d_cdt([Vector(v) for v in V], E, [], 0, 1e-5); V = np.array([tuple(v) for v in V]); F = np.array([list(f) for f in F]); c = V[F].mean(1); F = F[(loin(VIDE[-1], c[:, 0], c[:, 1]) < 0) & (loin(VIDE[1], c[:, 0], c[:, 1]) < 0)]; P = bl(np.c_[V, 0*V[:, 0]])
    a, b, d = (P[F[:, i]] for i in range(3)); F[np.cross(b-a, d-a)[:, 2] < 0] = F[np.cross(b-a, d-a)[:, 2] < 0][:, ::-1]; jeu.objet('Pont_Sol', P, F); print('sol', len(F), 'triangles')
# ------------------------------------------------------------------ rock
def strates(g, k, v, h0=0., rive=True):
    """What the rock adds to its outline at each height: beds of stone, each one cut by upright breaks into blocks that stand out more or less and lean their own way."""
    r = np.random.default_rng(k); H = r.uniform(-1, 1, (4, 509)); w = g.bruit(5, k, 2); Z = (g.Z+1.1*w+h0)/2.5; i = np.floor(Z).astype(int); f = Z-i; dec = H[3][i % 509]*3
    U, W = (g.X+.5*g.bruit(3, k+1, 2)+dec)/2.9, (g.Y+.5*g.bruit(3, k+2, 2)-dec)/2.9; a, b = np.floor(U).astype(int), np.floor(W).astype(int); u, q = U-a, W-b; c = (i*73+a*19+b*157) % 509; joint = np.minimum(np.minimum(np.minimum(u, 1-u), np.minimum(q, 1-q))*2.9, np.minimum(f, 1-f)*2.5)
    return v*np.clip(-g.Z, 0, None)+(.85*H[0][c]+(u-.5)*1.1*H[1][c]+(q-.5)*1.1*H[2][c]-.35*np.exp(-(joint/.16)**2))*(pas(.2, -1.2, g.Z) if rive else 1)+.5*g.bruit(4.5, k+3, 2)+.16*g.bruit(.9, k+4, 3)
def falaise(nom, c, lo, hi, k, tris, v=.16, h=.24):
    g = Grille((lo[0], lo[1], BAS-2), (hi[0], hi[1], .9), h); V = loin(VIDE[c], g.X[..., 0], g.Y[..., 0])[..., None].astype(np.float32); s = strates(g, k, v)-.55; d = V-s*pas(.2, -1.0, g.Z)
    haut = -.10+(.13+.20*g.bruit(1.1, k+5, 2)+.12*g.bruit(4, k+6)+.85*np.clip(np.round(3*g.bruit(2.3, k+7, 2))/3-.15, 0, 1))*np.exp(-((V+.45)/.75)**2); d = np.maximum(np.maximum(d, g.Z-haut), -(V+3.2)-.05*g.Z); d = np.maximum(d, BAS-1-g.Z); P, Q = g.maille(d); u = np.clip(.5+(g.lire(g.flou(d, h*2), P)-g.lire(d, P))*1.6, 0, 1); pierre_legere(nom, bl(P), Q, u, tris)
def aiguille(nom, k, H, R, tris):
    """What is left of the cliff out in the void: a few towers of rock leaning on each other, snapped along upright breaks, their heads broken off aslant. Foot at BAS."""
    h = np.random.default_rng(k); g = Grille((-R*2.1, -R*2.1, BAS-1), (R*2.1, R*2.1, H+2), .28); d = np.full(g.n, 9., np.float32); bas = np.clip((H-g.Z)/(H-BAS), 0, 1)
    for i in range(6):
        a = i*2.4+h.normal()*.4; o = A(np.cos(a), np.sin(a), 0)*R*(0 if i == 0 else h.uniform(.45, .85)); top = H if i == 0 else H-(H-BAS)*h.uniform(.10, .62); r = R*(h.uniform(.50, .62) if i == 0 else h.uniform(.34, .55)); e = g.plan(A(*o[:2], top), unit(A(h.normal()*.45, h.normal()*.45, 1)))
        for q in np.sort(h.uniform(0, 6.283, 3)).tolist()+[a+u for u in (0, 1.3, 2.5, 3.8, 5.1)]: q += h.normal()*.2; e = np.maximum(e, g.plan(o+A(np.cos(q), np.sin(q), 0)*r*h.uniform(.72, 1.05)+A(0, 0, top), unit(A(np.cos(q), np.sin(q), h.uniform(.03, .13)))))
        for z in np.arange(top-h.uniform(1.5, 4), BAS, -h.uniform(4., 7.)): q = h.uniform(0, 6.283); n = A(np.cos(q), np.sin(q), 0); e = np.maximum(e, np.minimum(g.plan(o+n*r*h.uniform(.55, .85), n), g.plan(A(0, 0, z), unit(A(h.normal()*.2, h.normal()*.2, 1)))))      # a whole side fell above this bed
        d = np.minimum(d, e)
    d = d-.62*strates(g, k, 0., 3, False)+.12*g.bruit(.8, k+2, 2); d = np.maximum(d, BAS-g.Z); P, Q = g.maille(d); u = np.clip(.5+(g.lire(g.flou(d, .6), P)-g.lire(d, P))*1.4, 0, 1); pierre_legere(nom, bl(P), Q, u, tris)
# ------------------------------------------------------------------ masonry
B = porte.bloc
def fini(nom, T):
    P = np.concatenate(T.P); o = jeu.objet(nom, P, np.concatenate(T.F), C=np.concatenate(T.C)*[1, 1, 1, 0]+[0, 0, 0, 1], U=np.tile([1., 0], (len(P), 1))); o.data.calc_loop_triangles(); print(f'{nom:14s} {len(o.data.loop_triangles):6d} triangles'); return o
def pile():
    """One pier with its cutwater, as far down as the mist lets see. Fewer and larger stones as it goes down."""
    T = porte.Tas(); porte._id = np.random.default_rng(301); h = np.random.default_rng(302); z = -2.1; i = 0; a = 47.5; nez = 2.4; lg = np.hypot(2.2, nez)
    while z > BAS:
        e = .60+.022*(-z)+h.uniform(-.05, .08); z -= e; k = h.uniform(.36, .64)
        for c in (-1, 1):
            u = unit(A(-c*2.2, -nez, 0)); n = A(c*nez, -2.2, 0)/lg; R = rot(2, c*np.degrees(np.arctan2(nez, 2.2)));
            for s0, s1 in (((0, k), (k, 1)) if z > -13 else ((0, 1),)): m = (s0+s1)/2; w = (s1-s0)*lg; p = A(c*2.2, 0, 0)+u*lg*m-n*(.42+h.normal()*.018); B(T, p+A(0, 0, z+e/2), (w-.02, .84, e-.022), r=.05, n=(4, 1, 2) if z > -9 else (2, 1, 1), dos=True, casse=1.6, bosse=.012, R=R, tour=.004)
            B(T, (c*(2.2-.42+h.normal()*.015), 1.6, z+e/2), (.84, 3.3, e-.022), r=.05, n=(1, 3, 2) if z > -9 else (1, 2, 1), dos=True, casse=1.6, bosse=.012)                      # its side, under the arch
        i += 1
    for j, (q, e) in enumerate(((1., .30), (.80, .34), (.56, .36), (.30, .40))):                    # the cap: slabs that draw back to the flank
        for c in (-1, 1): R = rot(2, c*np.degrees(np.arctan2(nez, 2.2))); u = unit(A(-c*2.2, -nez, 0)); n = A(c*nez, -2.2, 0)/lg; B(T, A(c*2.2*q, 0, 0)+u*lg*q/2-n*(.45*q-.06*(j == 0))+A(0, 0, -2.1+.02+j*.34+e/2), (lg*q+.10, .95*q, e), r=.05, n=(4, 1, 1), dos=True, casse=2.4, bosse=.012, R=R, tour=.01)
    fini('Pont_Pile', T)
def arc(nom, casse):
    """The flank over one opening: ring of wedges, courses up to the deck, a string of stones under its edge. casse: those above one shoulder of the ring fell."""
    tombe = lambda x, z: casse and z > -2.35+.75*max(0, abs(x-3.9)-1.3)+.5*(np.sin(x*3.1)*.5)
    T = porte.Tas(); porte._id = np.random.default_rng(311); h = np.random.default_rng(312); zc = CLE-OUVRE; nv = 19; ep = .82
    for i in range(nv): a = np.pi*(i+.5)/nv; r = OUVRE+ep/2+(.10 if i == nv//2 else 0); l = np.pi*(OUVRE+ep/2)/nv; B(T, (np.cos(a)*r, .30+h.normal()*.02, zc+np.sin(a)*r), (l-.03, .95, ep+(.20 if i == nv//2 else h.uniform(-.05, .06))), r=.05, n=(2, 1, 3), dos=True, casse=1.8, bosse=.012, R=rot(1, 90-np.degrees(a)))
    z = zc
    while z < -.62:
        e = min(.60+h.uniform(-.04, .05), -.42-z); zm = z+e/2
        x0 = np.sqrt(max((OUVRE+ep-.12)**2-(zm-zc)**2, 0)) if zm-zc < OUVRE+ep-.12 else 0
        for c in (-1, 1):
            x = x0 if x0 else (0 if c > 0 else .0)
            while x < DEMI-.05:
                w = h.uniform(.95, 1.75); w = DEMI-x if DEMI-x-w < .6 else w
                if not (x > OUVRE+.5 and zm < -2.6 or tombe(c*(x+w/2), zm)): B(T, (c*(x+w/2), .42+h.normal()*.02, zm), (w-.022, .84, e-.022), r=.045, n=(4, 1, 2), casse=1.6, bosse=.012)
                x += w
        z += e
    x = -DEMI
    while x < DEMI-.05: w = h.uniform(1.1, 1.7); w = DEMI-x if DEMI-x-w < .7 else w; tombe(x+w/2, 0) and abs(x+w/2-3.9) < 2.3 or B(T, (x+w/2, .25, -.36+h.normal()*.01), (w-.02, 1.1, .30), r=.05, n=(4, 1, 1), dos=True, casse=2.2, bosse=.01, tour=.004); x += w
    fini(nom, T)
def coeur():
    """What is behind the stones: vaults, sides of the piers, body of the deck. One smooth block, dark."""
    y0, y1 = -31., 34.; bas = []
    for m in (25.1, 9.5, -6.1, -21.7): t = np.linspace(0, np.pi, 15); r = OUVRE+.05; bas += [(m+r, BAS-1)]+[(m+np.cos(a)*r, CLE-OUVRE+np.sin(a)*r) for a in t]+[(m-r, BAS-1)]
    C = np.array([(y1, BAS-1)]+bas+[(y0, BAS-1)]); n = len(C); X = np.linspace(-FLANC+.5, FLANC-.5, 9); V = np.concatenate([np.c_[np.full(n, x), C] for x in X]); F = [[j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i] for j in range(8) for i in range(n-1)]; k = np.full((len(V), 4), (.34, .55, .4, 1.)); F = [f[::-1] for f in F]; 
    pas_ = np.arange(6.6, 11.3, .42); X = np.r_[-pas_[::-1], -2, 2, pas_]; Y = np.unique(np.concatenate([[y0, y1]]+[np.arange(z-3, z+3.01, .42) for q in CHUTES.values() for z in q]).round(2)); r = np.random.default_rng(341); n = len(V); W = []      # its top, under the paving: broken down in steps where the edge fell
    for x in X:
        for y in Y: c = 1 if x > 0 else -1; e = abs(x)-bord(c, y)-.05 if any(abs(y-z) < 2.7 for z in CHUTES[c]) else -1; W.append((x+(e > 0)*r.normal()*.07, y+(e > 0)*r.normal()*.07, -.3 if e < 0 else -.3-min(2.5, .42*np.round((.9+1.05*e+r.normal()*.25)/.42))))
    m = len(Y); F += [(n+i*m+j, n+i*m+j+1, n+(i+1)*m+j+1, n+(i+1)*m+j) for i in range(len(X)-1) for j in range(m-1)]; V = np.r_[V, W]; k = np.full((len(V), 4), (.34, .55, .4, 1.)); jeu.objet('Pont_Coeur', bl(V), F, C=k, U=np.tile([0., 0], (len(V), 1)))
def rive(c, y0, y1, nom, g):
    """Edge of the deck between two places: slabs that hang over the void, a low wall between the statues, whole here, down to its foot there, gone where the edge itself fell."""
    T = porte.Tas(); porte._id = np.random.default_rng(320+g); h = np.random.default_rng(330+g); Q = VIDE[c]; statues = [1.7+7.8*i for i in range(-4, 5)]; face = rot(2, 0)
    def met(x, y, z, t, R=np.eye(3), **k): B(T, bl([[c*x, y, z]])[0], t, R=R, dos=True, **k)
    y = y0
    while y < y1-.1:
        l = min(h.uniform(1.0, 1.7), y1-y); l = y1-y if y1-y-l < .6 else l; m = y+l/2; x = min(bord(c, m-l*.35), bord(c, m), bord(c, m+l*.35)); creux = 11.6-x; mordu = creux > .12; w = 1.25 if not mordu else h.uniform(.8, 1.2)
        met(x+.14-w/2+(h.normal()*.02), m, -.19+h.uniform(-.012, .02)-(.05*creux), (w, l-.03, .50), R=rot(1, c*(h.normal()*.4+(3.5*creux if mordu else 0)))@rot(2, h.normal()*(4 if mordu else .4)), r=.05, n=(3, 4, 1), casse=3.2 if mordu else 2., bosse=.012)
        if mordu and h.random() < .8: met(x-.75, m+h.normal()*.2, -.15, (h.uniform(.7, 1.0), l*.8, .42), R=rot(2, h.normal()*9)@rot(0, h.normal()*2), r=.05, n=(3, 3, 1), casse=3, bosse=.012)
        for j in range(4 if creux > 1.2 else 0): e = .30+j*h.uniform(.38, .55); x+e < 11 and h.random() < .85 and met(x+e-.3+h.normal()*.08, m+h.normal()*.15, -.62-.5*j, (h.uniform(.7, 1.1), l*h.uniform(.6, .95), .48), R=rot(2, h.normal()*7)@rot(1, c*h.uniform(0, 7)), r=.05, n=(3, 3, 2), casse=3, bosse=.014)      # the courses under it, each one broken a little further out
        y += l
    for i, s in enumerate(statues[:-1]):                                                            # one stretch of low wall between two statues
        a, b = max(s+1.52, y0), min(s+7.8-1.52, y1)
        if b-a < .8: continue
        etat = 'ABCADBAC'[(i*3+g+(c > 0)*2) % 8]; y = a; n = 0
        while y < b-.1:
            l = min(h.uniform(.95, 1.45), b-y); l = b-y if b-y-l < .5 else l; m = y+l/2; t = (m-a)/(b-a); ok = 11.6-min(bord(c, m-.4), bord(c, m+.4)) < .12; haut = {'A': 3, 'B': 3 if t < .36 else 2 if t < .55 else 1 if t < .72 else 0, 'C': 1 if t < .25 or t > .84 else 0, 'D': 3 if t > .62 else 1 if t > .40 else 0}[etat]
            if ok and haut:
                for j, (zz, e, w) in enumerate(((.02, .40, .52), (.41, .34, .46), (.74, .20, .62))[:haut]): met(11.16+h.normal()*.012, m+h.normal()*.01, zz+e/2, (w, l-.02, e), R=rot(2, h.normal()*.5)@rot(0, h.normal()*.3), r=.045, n=(2, 4, 2), casse=1.7+(j == haut-1)*1.2, bosse=.012)
            elif ok and h.random() < .45: s_ = h.uniform(.35, .6); met(10.55+h.normal()*.25, m, s_*.28, (s_*1.3, s_, s_*.75), R=rot(2, h.uniform(0, 180))@rot(1, h.normal()*12), r=.05, n=(2, 2, 2), casse=3, bosse=.015)
            y += l
    fini(nom, T)
def modele():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    sol(); pile(); arc('Pont_Arc', False); arc('Pont_Arc_Casse', True); coeur()
    for c, q in ((-1, 'G'), (1, 'D')):
        for i, (a, b) in enumerate(((-28.4, 1.7), (1.7, 31.6))): rive(c, a, b, f'Pont_Rive_{q}{i}', i+2*(c > 0))
        lo = lambda x0, z0, x1, z1: ((min(c*x0, c*x1), z0), (max(c*x0, c*x1), z1))
        for i, (x0, z0, x1, z1, k, n) in enumerate(((8.5, -34, 30, -20, 0, 6500), (29.6, -36, 56, -20, 1, 3500), (8.5, 28.5, 23, 50, 2, 6500), (10, 49.8, 23, 69.5, 3, 5500), (10, 69.2, 36, 80, 4, 5000), (35.7, 66, 62, 80, 5, 3500))): falaise(f'Pont_Roche_{q}{i}', c, *lo(x0, z0, x1, z1), 400+10*k+(c > 0), n, h=.24 if n > 4000 else .32)
    for i, (H, R) in enumerate(((3., 5.), (-3., 7.), (9., 6.5))): aiguille(f'Pont_Aiguille_{"ABC"[i]}', 450+i*7, H, R, 4200)
    bpy.ops.wm.save_as_mainfile(filepath=TR+'/pont.blend')
def cuire():
    """Sky and moon. What is made once stands where it is and hides the rest; the pieces that come back are alone: only their own folds are dark."""
    bpy.ops.wm.open_mainfile(filepath=TR+'/pont.blend'); O = [o for o in bpy.data.objects if o.name != 'Pont_Sol']; seuls = [o for o in O if o.name.startswith(('Pont_Pile', 'Pont_Arc', 'Pont_Aiguille'))]; places = [o for o in O if o not in seuls and o.name != 'Pont_Coeur']
    jeu.cuire(places, 0, [bpy.data.objects['Pont_Coeur'], bpy.data.objects['Pont_Sol']], ciel=6., lune=True); [jeu.cuire([o], 0, ciel=2.) for o in seuls]
    for o in seuls:                                                                                 # out in the void they are dark shapes: the moon barely takes them
        if o.name.startswith('Pont_Aiguille'): u = np.empty(2*len(o.data.loops), np.float32); d = o.data.uv_layers['UV'].data; d.foreach_get('uv', u); u[::2] *= .4; d.foreach_set('uv', u); d = o.data.color_attributes[0].data; u = np.empty(4*len(d), np.float32); d.foreach_get('color_srgb', u); u[1::4] *= .4; d.foreach_set('color_srgb', u)
    for o in places:                                                                                # without a texture the share of the moon is read in the first set
        a, b = (o.data.uv_layers[n] for n in ('UV', 'UV2')); u = np.empty(2*len(o.data.loops), np.float32); b.data.foreach_get('uv', u); a.data.foreach_set('uv', u); o.data.uv_layers.remove(b)
    bpy.ops.wm.save_as_mainfile(filepath=TR+'/pont.blend')
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if 'modele' in a: modele()
    if 'cuire' in a: cuire()
    if 'fbx' in a: bpy.ops.wm.open_mainfile(filepath=TR+'/pont.blend'); jeu.fbx(DEPOT+'/Assets/Orc/Modele/Acte1_Pont.fbx', TR+'/pont.blend')
