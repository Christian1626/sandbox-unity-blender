"""The bridge that carries the avenue over the void, and the cliffs at both ends. Everything follows the outline that plan.py writes (lines `vide`). Blender 5.2, windowless, after plan.py:
  ORC_DEPOT=<worktree> Blender -b --python pont.py -- modele cuire fbx
Frame of the avenue, in Unity's axes (x right, y up, z towards the gate), turned into Blender's at the end: Blender = -x, -z, y. Pieces that are used several times are made for a flank that looks at +z of Unity (-y here), with x along the bridge."""
import bpy, os, sys, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, ICI+'/../../porte_ramures/scripts'); TR = ICI+'/../travail'; DEPOT = os.path.abspath(os.environ.get('ORC_DEPOT', ICI+'/../../..'))
from champ import *; import jeu, porte
from siege import pierre_legere
L = [l.split() for l in open(ICI+'/plan.txt')]; P_ = np.array([[float(l[2]), float(l[3])] for l in L if l[0] == 'vide']); VIDE = {-1: P_[P_[:, 0] < 0], 1: P_[P_[:, 0] > 0]}
FLANC, BASTIONS, AILE, COIN, NEZ, TRAVEES, DEMI, OUVRE, BAS, CLE = 8.6, {-1: (-15.7, 7.5), 1: (-4.1, 19.1)}, 2.25, 12.3, 13.3, (-21.5, -9.9, 1.7, 13.3, 24.9), 5.8, 3.55, -26., -1.75      # x of the flank; the bastions and their shape, as in plan.py; middles of the arches; half a span; half an opening; foot of the piers; top of the openings
CHUTES = {-1: ((-9.9, 3.3),), 1: ((13.3, 3.3),)}                                                 # where the vault fell with the edge: z, half length. See ENTAILLES in plan.py
def loin(Q, x, z):
    """Metres to the outline, positive in the void."""
    x, z = np.broadcast_arrays(x, z); p = np.stack([x.ravel(), z.ravel()], 1); a = Q; b = np.roll(Q, -1, 0); d = np.full(len(p), 1e9); dans = np.zeros(len(p), bool)
    for u, v in zip(a, b): e = v-u; w = p-u; t = np.clip(w@e/(e@e), 0, 1); d = np.minimum(d, np.hypot(*(w-t[:, None]*e).T)); c = (u[1] > p[:, 1]) != (v[1] > p[:, 1]); dans ^= c & (p[:, 0] < (v[0]-u[0])*(p[:, 1]-u[1])/np.where(v[1] == u[1], 1, v[1]-u[1])+u[0])
    return np.where(dans, d, -d).reshape(x.shape)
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
def falaise(nom, c, lo, hi, k, tris, v=.16, h=.24, pied=None):
    g = Grille((lo[0], lo[1], BAS-2), (hi[0], hi[1], .9), h); V = loin(VIDE[c], g.X[..., 0], g.Y[..., 0])[..., None].astype(np.float32); s = strates(g, k, v)-.55; d = V-s*pas(.2, -1.0, g.Z)
    haut = -.10+(.13+.20*g.bruit(1.1, k+5, 2)+.12*g.bruit(4, k+6)+.85*np.clip(np.round(3*g.bruit(2.3, k+7, 2))/3-.15, 0, 1))*np.exp(-((V+.45)/.75)**2); d = np.maximum(np.maximum(d, g.Z-haut), -(V+3.2)-.05*g.Z); d = np.maximum(d, BAS-1-g.Z); d = d if pied is None else np.maximum(d, np.minimum(pied[0]*(g.Y-pied[1]), 12.6-np.abs(g.X))-s*.6); P, Q = g.maille(d); u = np.clip(.5+(g.lire(g.flou(d, h*2), P)-g.lire(d, P))*1.6, 0, 1); pierre_legere(nom, bl(P), Q, u, tris)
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
def courses(T, h, L, z0, y1, pas_z=(.60, .85, 1.3)):
    """Stones laid along a broken line seen from above, course after course, from z0 down to y1. Fewer and larger as it goes down."""
    z = z0; i = 0
    while z > y1:
        g = 0 if z > -7 else 1 if z > -14 else 2; e = pas_z[g]+h.uniform(-.05, .06); z -= e; i += 1
        for a, b in zip(L, L[1:]):
            a, b = np.array(a, float), np.array(b, float); lg = np.hypot(*(b-a)); u = (b-a)/lg; n = A(u[1], -u[0], 0); k = max(1, round(lg/(1.35, 2.1, 3.2)[g])); q = np.r_[0, (np.arange(1, k)+(.22 if i % 2 else -.22)+h.uniform(-.08, .08, k-1))/k, 1] if k > 1 else [0, 1]
            for s0, s1 in zip(q, q[1:]): m = a+(b-a)*(s0+s1)/2; B(T, A(*m, z+e/2)-n*(.42+h.normal()*.02), ((s1-s0)*lg-.02, .84, e-.022), r=.05, n=((3, 1, 2), (2, 1, 1), (1, 1, 1))[g], dos=True, casse=1.6, bosse=.012, R=rot(2, np.degrees(np.arctan2(u[1], u[0]))), tour=.004)
def pile():
    """One pier. It comes out of the bridge as a bastion, corners cut, and a guard stands on it."""
    T = porte.Tas(); porte._id = np.random.default_rng(301); a, b, c = AILE-.06, COIN-FLANC-.06, NEZ-FLANC-.06; L = [(-a, 1.9), (-a, -b), (-a/2, -c), (a/2, -c), (a, -b), (a, 1.9)]; courses(T, np.random.default_rng(302), L, -.42, BAS); fini('Pont_Pile', T)
def bec():
    """The same without a guard: flush with the edge, and a cutwater that begins under the deck."""
    T = porte.Tas(); porte._id = np.random.default_rng(303); h = np.random.default_rng(304); a = AILE-.06; courses(T, h, [(-a, 1.9), (-a, .06), (a, .06), (a, 1.9)], -.42, -2.4); [courses(T, h, [(-a, .1), (0, -2.4*k), (a, .1)], -2.4+z, -2.4+z-.3, (.42,)*3) for k, z in ((.25, .1), (.5, -.3), (.78, -.7))]; courses(T, h, [(-a, 1.9), (-a, 0), (0, -2.4), (a, 0), (a, 1.9)], -3.5, BAS); fini('Pont_Bec', T)
def arc(nom, casse):
    """The flank over one opening: ring of wedges, courses up to the deck. casse: the crown fell with what it carried."""
    tombe = lambda x, z: casse and abs(x+.35*np.sin(z*2.7)) < 3.1+.6*(z+1.6)
    T = porte.Tas(); porte._id = np.random.default_rng(311); h = np.random.default_rng(312); zc = CLE-OUVRE; nv = 15; ep = .74; R_ = DEMI-AILE
    for i in range(nv): a = np.pi*(i+.5)/nv; r = OUVRE+ep/2+(.08 if i == nv//2 else 0); l = np.pi*(OUVRE+ep/2)/nv; tombe(np.cos(a)*r, zc+np.sin(a)*r) or B(T, (np.cos(a)*r, .30+h.normal()*.02, zc+np.sin(a)*r), (l-.03, .95, ep+(.16 if i == nv//2 else h.uniform(-.05, .06))), r=.05, n=(2, 1, 3), dos=True, casse=1.8, bosse=.012, R=rot(1, 90-np.degrees(a)))
    z = zc+1.2
    while z < -.5:
        e = min(.56+h.uniform(-.04, .05), -.40-z); zm = z+e/2; x0 = np.sqrt(max((OUVRE+ep-.12)**2-(zm-zc)**2, 0)) if zm-zc < OUVRE+ep-.12 else 0
        for c in (-1, 1):
            x = x0
            while x < R_-.05:
                w = h.uniform(.8, 1.4); w = R_-x if R_-x-w < .5 else w; tombe(c*(x+w/2), zm) or B(T, (c*(x+w/2), .42+h.normal()*.02, zm), (w-.022, .84, e-.022), r=.045, n=(3, 1, 2), dos=True, casse=1.6, bosse=.012); x += w
        z += e
    fini(nom, T)
def coeur():
    """What is behind the stones: vaults, sides of the piers, body of the deck; rubble and mortar where the edge fell, broken sheer."""
    g = Grille((-NEZ, -29.5, BAS-1), (NEZ, 33, 0), .25); x, y = g.X[..., 0], g.Y[..., 0]; V = np.maximum(loin(VIDE[-1], *np.broadcast_arrays(x, y)), loin(VIDE[1], *np.broadcast_arrays(x, y)))[..., None].astype(np.float32); m = np.zeros(V.shape, np.float32)
    for c, l in CHUTES.items():
        for z0, d in l: m = np.maximum(m, (pas(d+.9, d+.3, np.abs(y-z0))*pas(1., 2., c*x))[..., None])
    gradin = np.floor((-g.Z-.3+.35*g.bruit(1.7, 5, 2))/.45)*.42; d = V+.5*(1-m)+m*(.12-np.clip(gradin, 0, .5)-.35*g.bruit(.9, 6, 2)-.22*g.bruit(.35, 7, 2)); zc = CLE-OUVRE
    for t in TRAVEES: d = np.maximum(d, OUVRE+.05-np.where(g.Z > zc, np.hypot(g.Y-t, g.Z-zc), np.abs(g.Y-t)))
    d = np.maximum(np.maximum(d, g.Z+.32), BAS-g.Z); P, Q = g.maille(d); u = np.clip(.5+(g.lire(g.flou(d, .4), P)-g.lire(d, P))*1.6, 0, 1); pierre_legere('Pont_Coeur', bl(P), Q, u, 9000)
def rive(c, y0, y1, nom, g):
    """Edge of the deck and of its bastions between two places: long pale slabs worn by feet, a hand above the paving, that hang over the void. No wall any more. Where the edge itself fell they are broken and lean out."""
    T = porte.Tas(); porte._id = np.random.default_rng(320+g); h = np.random.default_rng(330+g); Q = VIDE[c]
    def met(x, z, y, t, R, clair=(.80, 1.), **k): B(T, bl([[x, z, y]])[0], t, R=R, dos=True, **k); T.C[-1][:, 2] = h.uniform(*clair)
    def suit(L, tablier):
        L = np.array(L, float); o = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; en = lambda s: np.array([np.interp(s, o, L[:, i]) for i in (0, 1)]); s = 0
        while s < o[-1]-.1:
            l = h.uniform(1.1, 1.75); l = o[-1]-s if o[-1]-s-l < .7 else l; a, b = en(s), en(s+l); s += l; m = (a+b)/2; u = (b-a)/max(np.hypot(*(b-a)), 1e-6); n = A(u[1], -u[0]); n = n if loin(Q, *(m+n*.25)) > 0 else -n; l = np.hypot(*(b-a)); creux = FLANC-abs(m[0]) if tablier else 0; mordu = creux > .15; w = 1.15 if not mordu else h.uniform(.75, 1.2); cap = np.degrees(np.arctan2(n[1], n[0]))
            p = m+n*(.16-w/2+h.normal()*.02); met(*p, -.14+h.uniform(-.015, .02)-.05*min(creux, 1.5), (w, l-.03, .46), rot(2, cap+h.normal()*(5 if mordu else .4))@rot(1, h.normal()*.4+(2.5+1.2*creux if mordu else 0)), r=.05, n=(3, 4, 1), casse=3.2 if mordu else 2.2, bosse=.012)
            for j in range(2 if creux > 1.2 else 0): p = m+n*(-.12+.12*j+h.normal()*.10); h.random() < .7 and met(*p, -.60-.46*j, (h.uniform(.7, 1.1), l*h.uniform(.6, .95), .44), rot(2, cap+h.normal()*8)@rot(1, h.uniform(0, 8)), (.4, .8), r=.05, n=(3, 3, 2), casse=3, bosse=.014)      # the courses under it, broken with it
    a = y0
    for z in BASTIONS[c]+(None,):
        b = y1 if z is None else min(z-AILE, y1); k = np.abs(Q[:, 0]) < FLANC+.3; D = Q[k & (Q[:, 1] >= a-.01) & (Q[:, 1] <= b+.01)]; D = D[np.argsort(D[:, 1])]
        if b-a > .8 and len(D) > 1: suit(D, True)
        if z is None or z > y1: break
        if z > y0: p = [(c*FLANC, z-AILE), (c*COIN, z-AILE), (c*NEZ, z-AILE/2), (c*NEZ, z+AILE/2), (c*COIN, z+AILE), (c*FLANC, z+AILE)]; [suit(q, False) for q in zip(p, p[1:])]
        a = max(z+AILE, y0)
    fini(nom, T)
def vieux():
    """An older bridge, seen from above and from far: four arches, the last one gone, its deck bitten everywhere."""
    g = Grille((-3.4, -23, BAS+6), (3.4, 23, .6), .28); s = strates(g, 77, .03, 1.); d = np.abs(g.X)-2.1+.5*np.abs(g.bruit(2.6, 78, 2))*pas(-2.5, 0, g.Z); o = np.full(g.n, 99., np.float32)
    for t in (-16.5, -5.5, 5.5, 16.5): o = np.minimum(o, np.where(g.Z > -5.6, np.hypot(g.Y-t, g.Z+5.6), np.abs(g.Y-t))-4.2)
    d = np.maximum(np.maximum(d, g.Z+.25*g.bruit(1.4, 79, 2)), -o); trou = np.maximum(np.abs(g.Y-6.2-.6*g.bruit(1.8, 80, 2))-2.6-.5*np.floor(g.Z/-.6)*-.35, -4.5-g.Z); d = np.maximum(d, -trou); d = np.maximum(d, np.maximum(-21.5-g.Y, g.Y-20.5-.5*np.floor(g.Z/.8))+.7*g.bruit(1.3, 81, 2)); d = np.maximum(d-.28*s, BAS+6.5-g.Z)
    P, Q = g.maille(d); u = np.clip(.5+(g.lire(g.flou(d, .5), P)-g.lire(d, P))*1.4, 0, 1); pierre_legere('Pont_Vieux', bl(P), Q, u, 5200)
def modele():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    sol(); pile(); bec(); arc('Pont_Arc', False); arc('Pont_Arc_Casse', True); coeur()
    vieux()
    for c, q in ((-1, 'G'), (1, 'D')):
        for i, (a, b) in enumerate(((-28.4, 1.7), (1.7, 31.4))): rive(c, a, b, f'Pont_Rive_{q}{i}', i+2*(c > 0))
        lo = lambda x0, z0, x1, z1: ((min(c*x0, c*x1), z0), (max(c*x0, c*x1), z1))
        for i, (x0, z0, x1, z1, k, n, pied) in enumerate(((5.5, -34, 30, -20, 0, 6500, (1, -24.6)), (29.6, -36, 56, -20, 1, 3500, None), (5.5, 24, 23, 50, 2, 6500, (-1, 28.4)), (10, 49.8, 23, 69.5, 3, 5500, None), (10, 69.2, 36, 80, 4, 5000, None), (35.7, 66, 62, 80, 5, 3500, None))): falaise(f'Pont_Roche_{q}{i}', c, *lo(x0, z0, x1, z1), 400+10*k+(c > 0), n, h=.24 if n > 4000 else .32, pied=pied)
    for i, (H, R) in enumerate(((3., 5.), (-3., 7.), (4., 6.5))): aiguille(f'Pont_Aiguille_{"ABC"[i]}', 450+i*7, H, R, 4200)
    bpy.ops.wm.save_as_mainfile(filepath=TR+'/pont.blend')
def cuire():
    """Sky and moon. What is made once stands where it is and hides the rest; the pieces that come back are alone: only their own folds are dark."""
    bpy.ops.wm.open_mainfile(filepath=TR+'/pont.blend'); O = [o for o in bpy.data.objects if o.name != 'Pont_Sol']; seuls = [o for o in O if o.name.startswith(('Pont_Pile', 'Pont_Bec', 'Pont_Arc', 'Pont_Aiguille', 'Pont_Vieux'))]; places = [o for o in O if o not in seuls and o.name != 'Pont_Coeur']
    jeu.cuire(places, 0, [bpy.data.objects['Pont_Coeur'], bpy.data.objects['Pont_Sol']], ciel=6., lune=True); [jeu.cuire([o], 0, ciel=2.) for o in seuls]
    for o in seuls:                                                                                 # out in the void they are dark shapes: the moon barely takes them
        if o.name.startswith('Pont_Aiguille'): u = np.empty(2*len(o.data.loops), np.float32); d = o.data.uv_layers['UV'].data; d.foreach_get('uv', u); u[::2] *= .4; d.foreach_set('uv', u); d = o.data.color_attributes[0].data; u = np.empty(4*len(d), np.float32); d.foreach_get('color_srgb', u); u[1::4] *= .4; d.foreach_set('color_srgb', u)
    o = bpy.data.objects['Pont_Coeur']; d = o.data.color_attributes[0].data; u = np.empty(4*len(d), np.float32); d.foreach_get('color_srgb', u); u[1::4] *= .45; d.foreach_set('color_srgb', u)      # what the bites show is black against the paving
    for o in places:                                                                                # without a texture the share of the moon is read in the first set
        a, b = (o.data.uv_layers[n] for n in ('UV', 'UV2')); u = np.empty(2*len(o.data.loops), np.float32); b.data.foreach_get('uv', u); a.data.foreach_set('uv', u); o.data.uv_layers.remove(b)
    bpy.ops.wm.save_as_mainfile(filepath=TR+'/pont.blend')
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if 'modele' in a: modele()
    if 'cuire' in a: cuire()
    if 'fbx' in a: bpy.ops.wm.open_mainfile(filepath=TR+'/pont.blend'); jeu.fbx(DEPOT+'/Assets/Orc/Modele/Acte1_Pont.fbx', TR+'/pont.blend')
