"""Colossus of basalt worn by the orc: about a hundred blocks cut on his body in the rest pose, one bone each. Neighbours are cut by the plane halfway between them, less a joint: the lava shows there.
Each block is several broken pieces welded together at 4 mm, then sculpted: chipped edges, layers in steps, the relief of a scanned black rock (../ref, CC0), cracks. The game gets a light mesh and two baked images: colour (alpha: hot cracks) and normal in the axes of the block (alpha: hollows).
The cutter is read from roches.py. Unity axes. Run: blender -b --factory-startup -P colosse.py -- out.json <texture folder> [preview folder]"""
import bpy, bmesh, json, math, random, sys, os, time
import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
T0 = time.time(); ICI = os.path.dirname(os.path.abspath(__file__)); args = sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=ICI+'/../travail/orc_uv.blend')
A = bpy.data.objects['ARM_Orc']; A.data.pose_position = 'REST'; OS = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in A.data.bones}; JOINT = .012
src = open(ICI+'/roches.py').read(); exec(src[src.index('def coupe('):src.index('def fini(')])

# ---- the body without his hair, cloths, beads and shoulder plate, one search tree per region
faces = {}
for o in (bpy.data.objects['Orc_Corps'], bpy.data.objects['Orc_Tenue']):
    G = [g.name for g in o.vertex_groups]; me = o.data; dom = [G[max(v.groups, key=lambda g: g.weight).group] if v.groups else '' for v in me.vertices]
    for p in me.polygons: faces.setdefault(dom[p.vertices[0]], []).append([me.vertices[i].co.copy() for i in p.vertices])
def arbre(*noms):
    V, F = [], []
    for n in noms:
        for f in faces.get(n, []): F.append(range(len(V), len(V)+len(f))); V += f
    return BVHTree.FromPolygons(V, [tuple(f) for f in F])
ARBRES = {'tronc': arbre('spine_01', 'spine_02', 'spine_03', 'L_clavicle', 'R_clavicle', 'pelvis')}
for c in 'LR': ARBRES['bras_'+c] = arbre(*[c+x for x in ('_arm_twist', '_arm_upper', '_arm_lower', '_hand', '_clavicle')]); ARBRES['jambe_'+c] = arbre(*[c+x for x in ('_leg_upper', '_leg_twist', '_leg_lower', '_foot', '_toe')])

for o in (bpy.data.objects['Orc_Corps'], bpy.data.objects['Orc_Tenue']): bpy.context.scene.collection.objects.unlink(o) if o.name in bpy.context.scene.collection.objects else [c.objects.unlink(o) for c in list(o.users_collection)]

# ---- where the blocks go: region, bone, place on the skin, way out, thickness, reach along the skin, height of the point if it is a spike
B = []
def poser(region, os_, centre, d, ep, large, pointe=0.):
    large *= 1 if pointe else 1.24; ep *= 1 if pointe else 1.12
    d = d.normalized(); p, n, _, _ = ARBRES[region].ray_cast(centre+d*1.2, -d, 1.3)
    if p is None: p = ARBRES[region].find_nearest(centre+d*.25)[0]             # an open seam of the skin
    B.append(dict(r=region, os=os_, p=p, n=d, ep=ep, l=large, pointe=pointe))
r = random.Random(4)
def ronde(region, os_, centre, axe, angles, ep, large, penche=0.):
    """Blocks around an axis. Angle 0 looks forward (-Y), 90 to his left (+X), 180 back."""
    z = axe.normalized(); av = Vector((0, -1, 0)); av = (av-z*av.dot(z)).normalized(); g = av.cross(z); g = g if g.x > 0 else -g
    for a in angles: e = ep[1] if isinstance(ep, tuple) and abs(a) < 60 else ep[0] if isinstance(ep, tuple) else ep; t = math.radians(a+r.uniform(-13, 13)); poser(region, os_, centre+z*r.uniform(-.05, .05), av*math.cos(t)+g*math.sin(t)+z*(penche+r.uniform(-.12, .12)), e*r.uniform(.72, 1.32), large)
Z = Vector((0, 0, 1))
def T(z, y=.03): return Vector((0, y, z))
ronde('tronc', 'spine_01', T(1.40), Z, (28, 90, 142, 180, 220, 270, 332), (.12, .07), .22)
ronde('tronc', 'spine_02', T(1.57), Z, (50, 104, 150, 196, 252, 310), (.18, .08), .26)
ronde('tronc', 'spine_03', T(1.76), Z, (112, 160, 204, 248), .25, .29, .18); ronde('tronc', 'spine_03', T(1.68), Z, (24, 336), .085, .19)      # the chest stays low: his face and his beads show
for x in (-1, 1):
    c = 'L' if x > 0 else 'R'; bras, jambe = 'bras_'+c, 'jambe_'+c; h = lambda n: OS[c+n][0]; q = lambda n: OS[c+n][1]
    poser('tronc', c+'_clavicle', Vector((.15*x, .07, 1.75)), Vector((.25*x, .35, 1)), .13, .17); x > 0 and poser('tronc', c+'_clavicle', Vector((.24*x, -.02, 1.72)), Vector((.35*x, -.35, 1)), .09, .15)
    e = h('_arm_twist'); up = q('_arm_upper')-h('_arm_upper'); lo = q('_arm_lower')-h('_arm_lower')
    if x > 0:                                             # the bare shoulder becomes a boulder; the other one keeps its red plate, with stones under it
        for d, ep, l in (((1, .45, .65), .25, .25), ((1, .55, .20), .32, .30), ((.95, -.65, .25), .25, .26), ((.35, 1, .55), .24, .25)): poser(bras, 'L_arm_twist', e+Vector((.03, 0, -.02)), Vector(d), ep, l)
    else:
        for d, ep, l in (((-1, .50, -.75), .14, .22), ((-.95, -.55, -.80), .11, .20), ((-.30, 1, -.15), .20, .25)): poser(bras, 'R_arm_twist', e+Vector((-.03, 0, -.02)), Vector(d), ep, l)
    ronde(bras, c+'_arm_upper', h('_arm_upper')+up*.72, -up, [a*x for a in (10, 85, 160)], .13, .21)
    ronde(bras, c+'_arm_lower', h('_arm_lower')+lo*.20, -lo, [a*x for a in (0, 72, 138, 205)], .19, .24, .20); ronde(bras, c+'_arm_lower', h('_arm_lower')+lo*.66, -lo, [a*x for a in (35, 100, 168, 300)], .155, .22)
    poser(bras, c+'_hand', h('_hand')+Vector((0, .01, -.03)), Vector((x, .1, .1)), .085, .12); poser(bras, c+'_hand', h('_hand')+Vector((0, .05, -.05)), Vector((.4*x, 1, 0)), .075, .11)
    g, pied = h('_leg_lower'), h('_foot'); ti = pied-g
    ronde(jambe, c+'_leg_upper', g+Z*.13, Z, [a*x for a in (15, 85, 150)], .11, .24); ronde(jambe, c+'_leg_lower', g-Z*.05, Z, [a*x for a in (5, 80, 140, 200, 290)], .165, .24, .25)
    ronde(jambe, c+'_leg_lower', g+ti*.50, -ti, [a*x for a in (40, 112, 180, 320)], .145, .24); ronde(jambe, c+'_leg_lower', g+ti*.86, -ti, [a*x for a in (80, 150, 235)], .13, .21)
    poser(jambe, c+'_foot', pied+Vector((.02*x, -.10, -.03)), Vector((.15*x, -.5, 1)), .10, .19); poser(jambe, c+'_foot', pied+Vector((.02*x, -.05, -.06)), Vector((1*x, -.1, .35)), .10, .17); poser(jambe, c+'_toe', h('_toe')+Vector((.02*x, -.06, -.01)), Vector((.1*x, -.35, 1)), .07, .13)
# spikes: broken shards driven into the shoulders and the back, leaning back and out. Never on the spine: the ponytail hangs there
for region, os_, c, d, ep, l, h in (('bras_L', 'L_arm_twist', (.36, .07, 1.76), (.55, .30, 1), .30, .13, .30), ('bras_L', 'L_arm_twist', (.38, .10, 1.72), (1, .75, .75), .26, .11, .25), ('tronc', 'spine_03', (.20, .05, 1.76), (.35, 1, .75), .22, .12, .33), ('tronc', 'spine_03', (-.22, .05, 1.74), (-.40, 1, .70), .22, .12, .30), ('tronc', 'spine_02', (.21, .05, 1.60), (.55, 1, .35), .17, .10, .23), ('tronc', 'spine_02', (-.22, .05, 1.59), (-.60, 1, .35), .17, .10, .22)): poser(region, os_, Vector(c), Vector(d), ep, l, h)

# ---- one block: a box on the skin, cut halfway to each neighbour, then chipped, plus smaller pieces welded on it
VOXEL, TRIS = .0042, 860; formes = []; unity = lambda v: (-v.x, v.z, -v.y); HAUTS, BAS = [], []
def bloc(i, b):
    g = random.Random(900+i); n = b['n']; u = n.cross(Z if abs(n.z) < .9 else Vector((0, 1, 0))).normalized(); w = n.cross(u); pt = b['pointe']; l = b['l']; bas, haut = -.055, b['ep']; bm = bmesh.new(); V, plans = [], []
    K = 6 if pt else 7; a0 = g.uniform(0, 6)
    for k in range(K):
        a = a0+k*6.2832/K+g.uniform(-.3, .3); d = (u*math.cos(a)+w*math.sin(a))*l*g.uniform(.88, 1.10); V += [d*.85+n*bas, d+n*haut*.35, d*g.uniform(.80, .95)+n*haut*g.uniform(.90, 1.06)] if not pt else [d*.85+n*bas, d+n*haut*.35, d*.62+n*(haut+pt*.35*g.uniform(.6, 1.2))]
    if pt: V.append(n*(haut+pt)+(u*g.uniform(-.3, .3)+w*g.uniform(-.3, .3))*l)
    bmesh.ops.convex_hull(bm, input=[bm.verts.new(v) for v in V]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    for k, o in enumerate(B):
        if k == i or o['r'] != b['r'] or pt or o['pointe']: continue            # a spike goes through its neighbours
        x = o['p']+o['n']*o['ep']*.5-b['p']-n*b['ep']*.5; m = o['p']+o['n']*.03-b['p']-n*.03
        if m.length < .75: e = (m+x*.5).normalized(); plans.append(((o['p']-b['p'])*.5-e*JOINT, e)); coupe(bm, *plans[-1])
    for k in range(2 if pt else 5):
        a = g.uniform(0, 6.2832); d = (u*math.cos(a)+w*math.sin(a)+n*g.uniform(.15, 1.1)).normalized(); c = max((v.co.dot(d) for v in bm.verts), default=0); coupe(bm, d*(c-g.uniform(.010, .045)), d)
    if b['p'].z < .4: plans.append((Vector((0, 0, .006-b['p'].z)), Vector((0, 0, -1)))); coupe(bm, *plans[-1])      # nothing under the floor
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update()
    if len(bm.verts) < 5: print('VIDE', i, b['os']); return
    dehors = [f for f in bm.faces if f.calc_center_median().dot(n) > haut*.3 and f.normal.dot(n) > -.1] or bm.faces[:]; pieces = []
    for k in range(1 if pt else g.randint(1, 2)):
        f = g.choices(dehors, [x.calc_area() for x in dehors])[0]; q = [g.random() for _ in f.verts]; c = sum((v.co*x for v, x in zip(f.verts, q)), Vector())/sum(q); t = l*g.uniform(.45, .72); ax = Vector((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))).normalized(); c -= f.normal*t*.42
        P = [Vector((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))).normalized()*t*g.uniform(.75, 1.1) for _ in range(11)]; pieces.append([c+x-ax*x.dot(ax)*.45 for x in P])
    for P in pieces:
        b2 = bmesh.new(); bmesh.ops.convex_hull(b2, input=[b2.verts.new(x) for x in P]); bmesh.ops.delete(b2, geom=[v for v in b2.verts if not v.link_faces], context='VERTS')
        for co, no in plans: coupe(b2, co, no)
        if len(b2.verts) > 4: m2 = bpy.data.meshes.new('p'); bmesh.ops.recalc_face_normals(b2, faces=b2.faces); b2.to_mesh(m2); bm.from_mesh(m2); bpy.data.meshes.remove(m2)
        b2.free()
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); me = passer(me, 'REMESH', mode='VOXEL', voxel_size=VOXEL); sculpter(i, b, me, g)

# ---- the sculptor: arrays of points, one block at a time
SC = bpy.context.scene
def passer(me, type_, **reglages):
    o = bpy.data.objects.new('t', me); SC.collection.objects.link(o); m = o.modifiers.new('m', type_); [setattr(m, k, v) for k, v in reglages.items()]; r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return r
def image(nom): im = bpy.data.images.load(ICI+'/../ref/'+nom); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[..., :3]
def lire(T, u, v):
    H, W = T.shape[:2]; x, y = (u % 1)*W-.5, (v % 1)*H-.5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); a, c = (x-x0)[:, None], (y-y0)[:, None]; L = lambda i, j: T[j % H, i % W]; return (L(x0, y0)*(1-a)+L(x0+1, y0)*a)*(1-c)+(L(x0, y0+1)*(1-a)+L(x0+1, y0+1)*a)*c
def trois(T, Q, N): w = np.abs(N)**6; w /= w.sum(1, keepdims=True)+1e-9; return lire(T, Q[:, 1], Q[:, 2])*w[:, :1]+lire(T, Q[:, 0], Q[:, 2])*w[:, 1:2]+lire(T, Q[:, 0], Q[:, 1])*w[:, 2:]
HASARD = np.random.default_rng(5).random((64, 64, 64)).astype(np.float32)
def bruit(P, o=1):
    s, t, a = 0, 0, 1.
    for k in range(o):
        X = P*2.03**k+k*17.3; i = np.floor(X).astype(int); f = X-i; f = f*f*(3-2*f); v = 0
        for c in range(8): d = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); j = (i+d) & 63; v = v+HASARD[j[:, 0], j[:, 1], j[:, 2]]*np.prod(np.where(d, f, 1-f), 1)
        s, t, a = s+v*a, t+a, a*.55
    return s/t
lis = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); somme = lambda i, x, n: np.stack([np.bincount(i, x[:, k], n) for k in range(3)], 1)
def lisse(X, E, n, tours):
    d = np.bincount(E.ravel(), minlength=n)[:, None]
    for _ in range(tours): X = .5*X+.5*(somme(E[:, 0], X[E[:, 1]], n)+somme(E[:, 1], X[E[:, 0]], n))/d
    return X
def normales(P, F): a = np.cross(P[F[:, 2]]-P[F[:, 0]], P[F[:, 3]]-P[F[:, 1]]); N = sum(somme(F[:, k], a, len(P)) for k in range(4)); return N/(np.linalg.norm(N, axis=1, keepdims=True)+1e-12)
def deplier(P, F, nb):
    # seen along the six axes of the block: the outer face stays in one piece. The side against his body is hardly ever seen, it gets fewer pixels
    x = np.cross(nb, [.3, 1, .1] if abs(nb[2]) > .9 else [0, 0, 1.]); x /= np.linalg.norm(x); A = np.stack([x, np.cross(nb, x), nb]); a = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]])@A.T; m = len(F)
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); o = np.lexsort((e[:, 1], e[:, 0])); q = (e[o][1:] == e[o][:-1]).all(1); V = np.stack([o[1:][q] % m, o[:-1][q] % m], 1); S = a.copy()
    for _ in range(8): S = .5*S+.25*(somme(V[:, 0], S[V[:, 1]], m)+somme(V[:, 1], S[V[:, 0]], m))
    pour = np.concatenate([S, -S], 1); L = pour.argmax(1)
    for tour in range(5):
        c = np.arange(m)
        while True:
            k = V[L[V[:, 0]] == L[V[:, 1]]]; d = c.copy(); t = np.minimum(c[k[:, 0]], c[k[:, 1]]); np.minimum.at(d, k[:, 0], t); np.minimum.at(d, k[:, 1], t); d = d[d]
            if (d == c).all(): break
            c = d
        petit = np.bincount(c, minlength=m)[c] < 14
        if not petit.any() or tour == 4: break
        for u, v in ((0, 1), (1, 0)): k = V[petit[V[:, u]] & ~petit[V[:, v]]]; L[k[:, u]] = L[k[:, v]]
    p = P[F]@A.T; ax = L % 3; i, j = np.array([1, 0, 0])[ax], np.array([2, 2, 1])[ax]; q = np.arange(m)[:, None]; U = np.stack([p[q, np.arange(3), i[:, None]], p[q, np.arange(3), j[:, None]]], 2)*np.where(L == 5, .4, 1.)[:, None, None]; U[..., 0] += c[:, None]*3.; return U
RELIEF = image('dark_rock_02_Displacement_2k.png')[..., :1]; RELIEF = np.clip((RELIEF-RELIEF.mean())/RELIEF.std(), -2.5, 2.5); ECH = .95                # the scan is 2 m wide: shrunk, its ledges fit on a block
# ---- colour: the scan read where the relief was read, then ash, broken edges, burnt joints ('couleur' as last argument: this step alone, from the last bake)
def ecrire(nom, X, a, T=2048): im = bpy.data.images.new(nom, T, T, alpha=True); im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(np.concatenate([np.clip(X, 0, 1), np.clip(a, 0, 1)[:, None]], 1).astype(np.float32).ravel()); im.filepath_raw = args[1]+'/'+nom+'.png'; im.file_format = 'PNG'; im.save(); print('IMAGE', nom, os.path.getsize(im.filepath_raw)//1000, 'ko')
def colorier(KN, KO, KQ, KM, KD):
    S_ = image('dark_rock_02_Diffuse_2k.png'); S_ = np.where(S_ < .04045, S_/12.92, ((S_+.055)/1.055)**2.4); teinte = S_/S_.mean((0, 1)); vide = KQ.sum(1) == 0; creux, fente, fond = KM[:, 0]*2-1, KM[:, 1], KM[:, 2]; nu = KN*2-1; grand, fin = bruit(KQ*1.7, 3), bruit(KQ*9+5, 3)
    C = np.array([.082, .078, .080])*np.clip(trois(teinte, KQ, KD), .15, 4)**1.35; C *= (.62+.85*lis(grand, .32, .68))[:, None]; C *= (1-.62*lis(-creux, .05, .75))[:, None]*(.5+.5*KO)[:, None]
    C += np.array([.165, .155, .150])*(lis(creux+(fin-.5)*.9, .34, .80)*(.35+.65*lis(grand, .35, .6)))[:, None]                                   # freshly broken edges
    cendre = lis(nu[:, 1]+(fin-.5)*1.1-.25*creux, .42, .90)*lis(grand+.25*(fin-.5), .30, .50); C = C*(1-cendre*.65)[:, None]+np.array([.205, .194, .184])*(cendre*.65)[:, None]                       # ash lies on what faces the sky
    rouille = lis(.55-fond+(fin-.5)*.5, .0, .50); C = C*(1-rouille[:, None]*np.array([.30, .62, .72])); C *= (1-.75*lis(fente, .15, .6))[:, None]
    C = np.clip(C, 0, 1); C = np.where(C < .0031308, C*12.92, 1.055*C**(1/2.4)-.055); ecrire('T_Colosse_Couleur', C, fente*lis(bruit(KQ*2.3+11, 2), .36, .56)); ecrire('T_Colosse_Relief', KN, KO*np.clip(1+creux*.45, .3, 1.25))
    # fine grain of another scan, repeated by the shader: slope, lightness, roughness
    G, D, H = image('seaside_rock_nor_gl_1k.png'), image('seaside_rock_Diffuse_1k.png').mean(2), image('seaside_rock_Displacement_1k.png')[..., 0]; h = G.shape[0]; n = G*2-1; z = lambda x: np.clip((x-x.mean())/x.std()*.16, -.5, .5); ecrire('T_Colosse_Grain', np.stack([.5+.5*n[..., 0]/np.maximum(n[..., 2], .3), .5+.5*n[..., 1]/np.maximum(n[..., 2], .3), .5+z(D)*.6+z(H)*.5], 2).reshape(-1, 3), .5+z(image('seaside_rock_Rough_1k.png')[..., 0]).ravel(), h)
if args[-1] == 'couleur': colorier(**np.load(args[1]+'/cuisson.npz')); sys.exit()
def sculpter(i, b, me, g):
    n = len(me.vertices); P = np.empty(n*3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); E = np.empty(len(me.edges)*2, int); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); F = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', F); F = F.reshape(-1, 4); h = np.random.default_rng(i); nb = np.array(b['n'])
    P = lisse(P, E, n, 2); N = normales(P, F); arete = ((P-lisse(P, E, n, 24))*N).sum(1); W = np.clip(arete-.0015, 0, None)**1.5; W = W/W.sum(); NL = lisse(N, E, n, 10); NL /= np.linalg.norm(NL, axis=1, keepdims=True)+1e-9
    for v in h.choice(n, 15, p=W):                                                             # chips: scooped facets along the edges, a few big ones
        d = NL[v]+h.normal(0, .28, 3); d /= np.linalg.norm(d); gros = h.random() < .24; e, ray = (h.uniform(.012, .026), h.uniform(.07, .13)) if gros else (h.uniform(.004, .011), h.uniform(.022, .055)); x = P-P[v]; q = x@d+e-e*(np.linalg.norm(x, axis=1)/ray)**2; P = P-d*np.maximum(q, 0)[:, None]*.94
    N = normales(P, F); a, c = h.uniform(0, 6.28), h.normal(0, .35); z = np.array([math.sin(c)*math.cos(a), math.sin(c)*math.sin(a), math.cos(c)]); x = np.cross([.3, 1, .1], z); x /= np.linalg.norm(x); R = np.stack([x, np.cross(z, x), z]); dec = h.uniform(0, 9, 3)
    calme = 1-.85*lis(((P-lisse(P, E, n, 24))*N).sum(1), .003, .011); calme *= .35 if b['pointe'] else 1                          # thin edges crumble if they are pushed about
    e = h.uniform(.050, .095); H = P@z+.030*(bruit(P*6+dec, 3)-.5)+3; k = np.floor(H/e).astype(int); f = H/e-k; cote = 1-np.abs(N@z)**2; zone = lis(bruit(P*3.5+dec+30, 2), .52, .66)*cote*calme; P = P-N*((h.random(4096)[k & 4095]*.016+.005*np.exp(-(np.minimum(f, 1-f)*e/.004)**2))*zone)[:, None]      # layers: each one set back by its own amount, a groove between them
    P = lisse(P, E, n, 1); N = normales(P, F); NL = lisse(N, E, n, 6); NL /= np.linalg.norm(NL, axis=1, keepdims=True)+1e-9; Q = (P@R.T)/ECH+dec; QN = NL@R.T; P = P+N*(trois(RELIEF, Q, QN)[:, 0]*.0050*calme)[:, None]
    fente = np.zeros(n); fond = np.clip((P@nb)/b['ep'], 0, 1)
    for _ in range(h.integers(0, 3)):                                                          # cracks: wobbling planes across the outer face, open near the joints, closing towards the middle
        t = np.cross(nb, h.normal(0, 1, 3)); t /= np.linalg.norm(t); c = P[h.integers(n)]*.55; w = (P-c)@t+.075*(bruit(P*9+h.uniform(0, 9), 3)-.5)+.02*(bruit(P*40, 2)-.5); ouv = lis(np.linalg.norm(P@R.T[:, :2], axis=1)/b['l']+.5*(bruit(P*6+4, 2)-.5), .10, .75); g1 = np.exp(-(w/(.0042+.0050*ouv))**2)*lis(ouv, .0, .35); fente = np.maximum(fente, g1)
    P = P-N*(fente*.021)[:, None]; P = P+N*((bruit(P*110, 2)-.5)*.0012)[:, None]; N = normales(P, F)
    creux = np.clip(((P-lisse(P, E, n, 5))*N).sum(1)/.0030, -1, 1)*.5+np.clip(((P-lisse(P, E, n, 36))*N).sum(1)/.0095, -1, 1)*.5
    me.vertices.foreach_set('co', P.ravel()); me.update(); HAUTS.append(dict(P=P, F=F, Q=Q, N=QN, M=np.stack([creux*.5+.5, fente, fond], 1))); nt = len(F)*2
    me = passer(me, 'DECIMATE', ratio=TRIS/nt, use_collapse_triangulate=True); m = len(me.vertices); p = np.empty(m*3); me.vertices.foreach_get('co', p); t = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', t); P, F = p.reshape(-1, 3), t.reshape(-1, 3); BAS.append(dict(b=b, P=P, F=F, U=deplier(P, F, nb))); bpy.data.meshes.remove(me)
for i, b in enumerate(B): bloc(i, b)
B_ = [x['b'] for x in BAS]; print('SCULPTE', len(BAS), 'blocs', sum(len(x['F'])*2 for x in HAUTS), '->', sum(len(x['F']) for x in BAS), 'triangles %.0fs' % (time.time()-T0), flush=True)

# ---- all the blocks side by side, far from each other, to bake them in one go
def joindre(nom, L, cote):
    dec = [np.array([(k % 10)*1.4, (k//10)*1.4, 0]) for k in range(len(L))]; n0 = np.cumsum([0]+[len(x['P']) for x in L]); P = np.concatenate([x['P']+d for x, d in zip(L, dec)]); F = np.concatenate([x['F']+a for x, a in zip(L, n0)])
    me = bpy.data.meshes.new(nom); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F))*cote); me.update(calc_edges=True); me.shade_smooth(); o = bpy.data.objects.new(nom, me); SC.collection.objects.link(o); return o
for o in list(SC.objects): o.hide_render = True
haut, bas = joindre('Haut', HAUTS, 4), joindre('Bas', BAS, 3)
for nom in 'QNM': a = haut.data.color_attributes.new(nom, 'FLOAT_COLOR', 'POINT'); X = np.concatenate([x[nom] for x in HAUTS]); a.data.foreach_set('color', np.concatenate([X, np.ones((len(X), 1))], 1).astype(np.float32).ravel())
me = bas.data; me.uv_layers.new(name='UV'); [o.select_set(False) for o in bpy.context.selected_objects]; bas.select_set(True); bpy.context.view_layer.objects.active = bas; nl = len(me.loops); U = np.concatenate([x['U']+[k*4000., 0] for k, x in enumerate(BAS)]); me.uv_layers[0].data.foreach_set('uv', (U.reshape(-1, 2)-U.reshape(-1, 2).min(0)).astype(np.float64).astype(np.float32).ravel()); F = np.concatenate([x['F'] for x in BAS])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0010, shape_method='CONVEX'); bpy.ops.object.mode_set(mode='OBJECT'); me.uv_layers[0].data.foreach_get('uv', uv := np.empty(nl*2, np.float32)); U = uv.reshape(-1, 2)
x = U.reshape(-1, 3, 2); print('ATLAS rempli a %.0f%%' % (50*np.abs(np.cross(x[:, 1]-x[:, 0], x[:, 2]-x[:, 0])).sum()), '%.0fs' % (time.time()-T0), flush=True)

# ---- bake: normal, hollows, and where to read the scan
T = 2048; SC.render.engine = 'CYCLES'; SC.cycles.device = 'CPU'; SC.cycles.use_denoising = False; SC.cycles.use_adaptive_sampling = False; SC.world = bpy.data.worlds.new('m'); SC.world.light_settings.distance = .09; mh, mb = bpy.data.materials.new('h'), bpy.data.materials.new('b')
for o, m in ((haut, mh), (bas, mb)): m.use_nodes = True; o.data.materials.append(m)
nt = mh.node_tree; nt.nodes.clear(); at, em, so = nt.nodes.new('ShaderNodeVertexColor'), nt.nodes.new('ShaderNodeEmission'), nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(at.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], so.inputs[0]); ti = mb.node_tree.nodes.new('ShaderNodeTexImage'); mb.node_tree.nodes.active = ti; haut.hide_render = bas.hide_render = False; haut.select_set(True); bas.select_set(True); bpy.context.view_layer.objects.active = bas
def cuire(type_, attribut=None, spp=1, **k):
    im = bpy.data.images.new('c', T, T, float_buffer=True, alpha=False, is_data=True); ti.image = im; SC.cycles.samples = spp
    if attribut: at.layer_name = attribut
    bpy.ops.object.bake(type=type_, use_selected_to_active=True, cage_extrusion=.016, max_ray_distance=.036, margin=6, margin_type='EXTEND', use_clear=True, **k); a = np.empty(T*T*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); print('CUIT', type_, attribut, '%.0fs' % (time.time()-T0), flush=True); return a.reshape(-1, 4)[:, :3]
KN = cuire('NORMAL', normal_space='OBJECT', normal_r='NEG_X', normal_g='POS_Z', normal_b='NEG_Y'); KO = cuire('AO', spp=24)[:, 0]; KQ, KM = cuire('EMIT', 'Q'), cuire('EMIT', 'M'); KD = cuire('EMIT', 'N')

np.savez(args[1]+'/cuisson.npz', KN=KN, KO=KO, KQ=KQ, KM=KM, KD=KD); colorier(KN, KO, KQ, KM, KD)

# ---- the light mesh, one shape per block
nb0 = 0; r_ = lambda a, d: np.round(a.astype(float), d).ravel().tolist()
for x in BAS:
    b, P, F = x['b'], x['P'], x['F']; u = U[nb0:nb0+F.size]; nb0 += F.size; cle, ou, inv = np.unique(np.concatenate([F.reshape(-1, 1), np.round(u*8192)], 1), axis=0, return_index=True, return_inverse=True); idx = F.ravel()[ou]; c = P.mean(0); a = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); N = sum(somme(F[:, k], a, len(P)) for k in range(3)); N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-12; nn = np.array(b['n']); X = lambda a: np.stack([-a[:, 0], a[:, 2], -a[:, 1]], 1)
    formes.append(dict(nom=b['os'], centre=r_(X((np.array(b['p'])+c)[None]), 4), dehors=r_(X(nn[None]), 4), sommets=r_(X(P[idx]-c), 4), normales=r_(X(N[idx]), 3), uv=r_(u[ou], 5), fond=r_(np.clip(P[idx]@nn/b['ep'], 0, 1), 3), tris=inv.ravel().tolist()))      # the two mirrors of the axes cancel out: same winding as roches.py
json.dump(dict(formes=formes), open(args[0], 'w')); print('COLOSSE', len(formes), 'blocs', sum(len(f['tris'])//3 for f in formes), 'triangles', sum(len(f['uv'])//2 for f in formes), 'sommets', os.path.getsize(args[0])//1000, 'ko %.0fs' % (time.time()-T0))

if len(args) > 2:
    for o in (haut, bas): SC.collection.objects.unlink(o)
    m = bpy.data.materials.new('g'); m.diffuse_color = (.16, .15, .15, 1)
    for k, (x, y) in enumerate(zip(HAUTS, BAS)): o = joindre('Bloc_%d' % k, [x], 4); o.location = y['b']['p']; o.data.materials.append(m)
    for nom in ('Orc_Corps', 'Orc_Tenue'): SC.collection.objects.link(bpy.data.objects[nom]); bpy.data.objects[nom].hide_render = False
    SC.render.engine = 'BLENDER_WORKBENCH'; SC.display.shading.show_cavity = True; SC.display.shading.show_shadows = True; SC.render.resolution_x, SC.render.resolution_y = 1100, 1250; c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 2.9; k = bpy.data.objects.new('c', c); SC.collection.objects.link(k); SC.camera = k
    for nom, a in (('dos', 180), ('biais', 145), ('face', 0), ('cote', 90)): a = math.radians(a); d = Vector((math.sin(a), -math.cos(a), .25)); k.location = d*6+Vector((0, 0, 1.28)); k.rotation_euler = (math.pi/2-math.atan(.25), 0, a); SC.render.filepath = f'{args[2]}/{nom}.png'; bpy.ops.render.render(write_still=True)
