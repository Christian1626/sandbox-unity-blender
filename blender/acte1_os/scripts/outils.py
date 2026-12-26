"""Acte 1, os et bois de cerf : outils communs. Blender 5.2, sans fenetre. Forked from porte_ramures/scripts/porte.py (noise, tubes, baking).
Frame of a place: x right, y towards the way out, z up, metres; the export turns it into Unity's x, z, y. The orc is 2.18 m tall.
Vertex colour: R wear (.5 none, above: worn, below: hollow), G sky seen, B number of the piece, A share of the fill light. uv: place on the bone, v along the fibre. uv2: x share of the moon, y age (0 clean, 1 earth and moss) or, for the ground, 1 on rock."""
import bpy, os, sys, json, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ICI = os.path.dirname(os.path.abspath(__file__)); TR = ICI+'/../travail'; DEPOT = os.path.abspath(os.environ.get('ORC_DEPOT', ICI+'/../../..')); ORC = 2.18
os.makedirs(TR, exist_ok=True)
_V = np.random.default_rng(3).random((64, 64, 64)).astype(np.float32)*2-1
def bruit(p, e=1., g=0.):
    p = np.asarray(p, float)*e+g*17.3; i = np.floor(p).astype(int); f = p-i; f = f*f*(3-2*f); r = 0
    for k in range(8): b = np.array([k & 1, k >> 1 & 1, k >> 2]); j = (i+b) & 63; r = r+_V[j[:, 0], j[:, 1], j[:, 2]]*np.prod(np.where(b, f, 1-f), 1)
    return r
def fbm(p, e=1., g=0., n=3): return sum(bruit(p, e*2**k, g+k)*.5**k for k in range(n))/1.6
def lis(x, a, b): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def rot(ax, a): c, s = np.cos(a), np.sin(a); i, j = (ax+1) % 3, (ax+2) % 3; m = np.eye(3); m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
def unit(v): v = np.asarray(v, float); return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def courbe(P, n):
    """n+1 points of the smooth curve through P (points, or points and radii side by side)."""
    P = np.array(P, float); k = len(P); s = np.linspace(0, k-1, n+1) if np.isscalar(n) else np.asarray(n)*(k-1); i = np.clip(s.astype(int), 0, k-2); f = (s-i)[:, None]; Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); a, b, c, d = (Q[i+j] for j in range(4)); return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
def reperes(X, haut=(.3, .9, .2)):
    """Frames that slide along a curve without turning round it."""
    t = unit(np.gradient(X, axis=0)); u = np.zeros_like(X); w = np.cross(t[0], haut); w = unit(w if np.linalg.norm(w) > 1e-3 else np.cross(t[0], (1, 0, 0)))
    for j in range(len(X)): w = unit(w-t[j]*(w@t[j])); u[j] = w
    return t, u, np.cross(t, u)
class Tas:
    """Heap of pieces of one material each."""
    def __init__(s): s.P, s.F, s.C, s.M, s.U, s.W, s.n = [], [], [], [], [], [], 0
    def plus(s, P, F, C=None, m=0, U=None, W=None, id=.5):
        n = len(P); C = np.tile([.5, 1., id, 1.], (n, 1)) if C is None else C; F = np.asarray(F); F = F if F.shape[1] == 4 else np.c_[F, F[:, 2]]
        s.P.append(np.asarray(P, float)); s.F.append(F+s.n); s.C.append(C); s.M.append(np.full(len(F), m)); s.U.append(np.zeros((n, 2)) if U is None else U); s.W.append(np.zeros((n, 2)) if W is None else W); s.n += n
    def poser(s, T, R=np.eye(3), o=(0, 0, 0), e=1., **k):
        """Another heap, turned, scaled and moved into this one. id, age: written over its own."""
        b = s.n
        for P, F, C, M, U, W in zip(T.P, T.F, T.C, T.M, T.U, T.W):
            C = C.copy(); W = W.copy()
            if 'id' in k: C[:, 2] = np.clip(k['id']+(C[:, 2]-.5)*.2, 0, 1)
            if 'age' in k: W[:, 1] = np.clip(W[:, 1]*.6+k['age'], 0, 1)
            s.P.append(P*e@R.T+np.asarray(o)); s.F.append(F+b); s.C.append(C); s.M.append(M.copy()); s.U.append(U); s.W.append(W)
        s.n += T.n; return s
    def tout(s): return np.concatenate(s.P) if s.P else np.zeros((0, 3))
    def tri(s): F = np.concatenate(s.F); return int((F[:, 2] != F[:, 3]).sum()+len(F))
def tube(T, P, r, cotes=8, seg=12, m=0, g=0., bouts=('ferme', 'ferme'), plat=1., haut=(.3, .9, .2), cretes=.06, ku=1., kv=1., v0=0., id=.5, age=(0, 0), forme=None, usure=(.5, .5), tour=0., s=None):
    """Bone or antler along a curve. seg: how many rings, s: where they are. plat: second axis over the first. forme(X, t, u, v, w, s, R): own radii. bouts: 'pointe', 'ferme', 'casse', None. Returns centres and radii."""
    s = np.linspace(0, 1, seg+1) if s is None else np.asarray(s); n = len(s); Q = courbe(np.c_[np.array(P, float), np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r)], s); X, rr = Q[:, :3], np.maximum(Q[:, 3], .0015); t, u, v = reperes(X, haut)
    w = np.linspace(0, 2*np.pi, cotes+1); a = w[None]+tour*s[:, None]; R = rr[:, None]*(1+cretes*np.sin(3*w+g+s[:, None]*seg*.25)+cretes*.5*np.sin(5*w+g*2-s[:, None]*seg*.4))
    N = np.cos(a)[..., None]*u[:, None]+np.sin(a)[..., None]*v[:, None]*plat; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; us = np.interp(s, np.linspace(0, 1, len(usure)), usure); C = np.empty((n, cotes+1, 4)); C[..., 0] = us[:, None]+.10*np.sin(3*w+g); C[..., 1] = 1; C[..., 2] = id; C[..., 3] = 1
    V = X[:, None]+N*R[..., None]
    if forme: V, C = forme(V, C, X, N, R, s, a)
    U = np.stack(np.broadcast_arrays(w/(2*np.pi)*ku, v0+L[:, None]*kv), -1); W = np.stack(np.broadcast_arrays(0., np.interp(s, np.linspace(0, 1, len(age)), age)[:, None]+0*w), -1).copy()
    c = cotes+1; F = np.array([[j*c+i, j*c+i+1, (j+1)*c+i+1, (j+1)*c+i] for j in range(n-1) for i in range(cotes)])
    b = T.n; T.plus(V.reshape(-1, 3), F, C.reshape(-1, 4), m, U.reshape(-1, 2), W.reshape(-1, 2))
    h = np.random.default_rng(int(abs(g)*1000) % 99991)
    for bout, j, sens in ((bouts[0], 0, -1), (bouts[1], n-1, 1)):
        if bout is None: continue
        A = V[j]; cen = A[:-1].mean(0); d = t[j]*sens; rm = np.linalg.norm(A[:-1]-cen, axis=1).mean(); cj = C[j].copy(); uj = U[j]; wj = W[j]
        def anneau(B, f, use): cc = cj.copy(); cc[:, 0] = use; return B, cc, np.c_[uj[:, 0], uj[:, 1]+f*sens], wj.copy()
        if bout == 'casse':
            # splintered wall of the bone, then the hollow of the marrow
            de = h.random(cotes); de = np.r_[de, de[0]]*.9; de = de*(1+.8*np.sin(np.r_[w[:-1], w[0]]*2+g)); pieces = [anneau(A+d*(rm*de)[:, None], .15, .72), anneau(cen+(A-cen)*.68+d*(rm*(de*.55-.05))[:, None], .3, .55), anneau(cen+(A-cen)*.50-d*rm*.55, .5, .12), anneau(np.tile(cen-d*rm*.9, (c, 1)), .8, .05)]
        elif bout == 'pointe': pieces = [anneau(np.tile(cen+d*rm*1.6, (c, 1)), .1, .8)]
        else: pieces = [anneau(cen+(A-cen)*.72+d*rm*.30, .1, cj[:, 0]), anneau(np.tile(cen+d*rm*.42, (c, 1)), .2, cj[:, 0])]
        PP = [A]+[p[0] for p in pieces]; CC = [cj]+[p[1] for p in pieces]; UU = [uj]+[p[2] for p in pieces]; WW = [wj]+[p[3] for p in pieces]; k = len(PP); G = [[q*c+i, q*c+i+1, (q+1)*c+i+1, (q+1)*c+i+(q == k-2)] for q in range(k-1) for i in range(cotes)]; G = np.array(G); G = G if sens > 0 else np.where((G[:, 2] == G[:, 3])[:, None], G[:, [1, 0, 2, 2]], G[:, ::-1]); T.plus(np.concatenate(PP), G, np.concatenate(CC), m, np.concatenate(UU), np.concatenate(WW))
    return X, rr
def tailler(V, h, nb, taille, prof, zone=None):
    """Flat chips knocked off a surface: vertices beyond a plane come back onto it. Returns the new vertices and how deep each one was cut."""
    S = V.reshape(-1, 3).copy(); cen = S.mean(0); f = np.zeros(len(S)); idx = np.arange(len(S)) if zone is None else np.where(zone.ravel())[0]
    n, c = V.shape[0], V.shape[1]; N = unit(np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0))).reshape(-1, 3)
    for _ in range(nb):
        i = h.choice(idx); q = S[i].copy(); m = unit(N[i]+h.normal(size=3)*.35); r = h.uniform(*taille); d = np.linalg.norm(S-q, axis=1) < r; o = (S-q)@m+h.uniform(*prof); k = d & (o > 0) & (N@m > -.1); S[k] -= m*o[k][:, None]; f[k] = np.maximum(f[k], o[k])
    return S.reshape(V.shape), f.reshape(V.shape[:2])

def touffe(T, h, x, z, y, t, m, nb=11):
    """Dead grass: narrow blades bent by the wind, seen from both sides. Age .25 tells the shader it is straw."""
    a = h.uniform(0, 6.283, nb); r = h.random(nb)**.6*.20*t; l = t*h.uniform(.45, 1., nb); e = h.uniform(.15, .75, nb); la = h.uniform(.012, .021, nb)*(.6+.5*t); d = np.c_[np.cos(a), np.sin(a), 0*a]; c = np.c_[-np.sin(a), np.cos(a), 0*a]; b = np.array([x, z, y-.06])+d*r[:, None]; k = d*(l*e)[:, None]+np.array([.10, -.16, 0])*l[:, None]; up = np.array([0, 0, 1.])
    V = np.stack([b-c*la[:, None], b+c*la[:, None], b+k*.30+up*(l*.62)[:, None]-c*la[:, None]*.75, b+k*.30+up*(l*.62)[:, None]+c*la[:, None]*.75, b+k+up*(l*np.sqrt(np.maximum(1-e*e*.7, .1)))[:, None]], 1).reshape(-1, 3); F = np.array([[0, 1, 3, 2], [2, 3, 4, 4], [1, 0, 2, 3], [3, 2, 4, 4]]); F = np.concatenate([F+5*i for i in range(nb)]); T.plus(V, F, np.stack([np.tile([.2, .2, .6, .6, .95], nb), np.ones(5*nb), np.repeat(h.random(nb), 5), np.ones(5*nb)], 1), m, None, np.tile([0, .25], (5*nb, 1)))

# ------------------------------------------------------------------ carved bones: distance fields
class Champ:
    """A solid made of soft tubes added and taken away, then turned into a skin."""
    def __init__(s, lo, hi, pas):
        s.lo, s.pas = np.array(lo, float), pas; n = np.ceil((np.array(hi)-lo)/pas).astype(int)+1; s.ax = [(s.lo[i]+np.arange(n[i])*pas).astype(np.float32) for i in range(3)]; s.D = np.full(n, 9., np.float32)
    def dist(s, P, r, r2=None, haut=(0, 0, 1), sub=4, marge=.5):
        P = np.array(P, float); r = np.broadcast_to(np.asarray(r, float), len(P)) if np.ndim(r) == 0 or len(np.atleast_1d(r)) == len(P) else r; r2 = r if r2 is None else r2; Q = courbe(np.c_[P, r, r2], (len(P)-1)*sub); X, a, b = Q[:, :3], np.maximum(Q[:, 3], s.pas*.3), np.maximum(Q[:, 4], s.pas*.3); m = max(a.max(), b.max())+marge
        z = [slice(max(0, int((X[:, i].min()-m-s.lo[i])/s.pas)), max(1, min(len(s.ax[i]), int((X[:, i].max()+m-s.lo[i])/s.pas)+2))) for i in range(3)]; G = np.stack(np.meshgrid(*[s.ax[i][z[i]] for i in range(3)], indexing='ij'), -1); D = np.full(G.shape[:3], 9., np.float32)
        for i in range(len(X)-1):
            e = X[i+1]-X[i]; l2 = e@e
            if l2 < 1e-10: continue
            t = np.clip(((G-X[i])@e)/l2, 0, 1); q = G-X[i]-t[..., None]*e; f = unit(e); sd = np.cross(f, haut); sd = unit(sd) if np.linalg.norm(sd) > 1e-3 else np.array([1., 0, 0]); up = np.cross(sd, f); A, B = a[i]+(a[i+1]-a[i])*t, b[i]+(b[i+1]-b[i])*t; x, y, w = q@sd, q@up, q@f; mi = np.minimum(A, B); D = np.minimum(D, (np.sqrt((x/A)**2+(y/B)**2+(w/mi)**2)-1)*mi)
        return tuple(z), D
    def plus(s, P, r, r2=None, k=.12, **q):
        z, d = s.dist(P, r, r2, **q); D = s.D[z]; h = np.clip(k-np.abs(D-d), 0, None)/k; s.D[z] = np.minimum(D, d)-h*h*k*.25
    def moins(s, P, r, r2=None, k=.06, **q):
        z, d = s.dist(P, r, r2, **q); d = -d; D = s.D[z]; h = np.clip(k-np.abs(D-d), 0, None)/k; s.D[z] = np.maximum(D, d)+h*h*k*.25
    def peau(s, relief=None, tri=20000):
        """Skin, displaced outwards by relief(p, n), then thinned out."""
        import openvdb; g = openvdb.FloatGrid(9.); g.copyFromArray(np.clip(s.D, -4*s.pas, 4*s.pas)); p, t, q = g.convertToPolygons(0., 0.); P = p*s.pas+s.lo; me = bpy.data.meshes.new('p'); me.from_pydata(P.tolist(), [], q.tolist()+t.tolist()); me.update(); n = np.empty(3*len(P)); me.vertices.foreach_get('normal', n); n = n.reshape(-1, 3)
        if relief is not None: me.vertices.foreach_set('co', (P+n*relief(P, n)[:, None]).ravel()); me.update()
        o = bpy.data.objects.new('p', me); bpy.context.collection.objects.link(o); w = o.modifiers.new('s', 'SMOOTH'); w.factor = .35; w.iterations = 1; w = o.modifiers.new('d', 'DECIMATE'); w.ratio = min(1, tri/(2*len(q)+len(t))); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); P = np.array([v.co for v in e.vertices]); F = np.array([f.vertices for f in e.loop_triangles]); bpy.data.objects.remove(o); return P, F
def plusSDF(T, P, F, m=0, id=.5, age=0.): n = len(P); T.plus(P, F, np.tile([.5, 1, id, 1], (n, 1)), m, None, np.tile([0, age], (n, 1)))

# ------------------------------------------------------------------ into Blender, light, export
def normales(P, F, aire=2):
    """Per vertex, big faces first, the same for all vertices at the same place."""
    F3 = np.r_[F[:, :3], F[F[:, 2] != F[:, 3]][:, [0, 2, 3]]]; a, b, c = P[F3[:, 0]], P[F3[:, 1]], P[F3[:, 2]]; n = np.cross(b-a, c-a); n = n*np.linalg.norm(n, axis=1, keepdims=True)**(aire-1); _, k = np.unique(np.round(P, 4), axis=0, return_inverse=True); k = k.ravel(); N = np.zeros((k.max()+1, 3)); [np.add.at(N, k[F3[:, i]], n) for i in range(3)]; return unit(N)[k], k, F3
def courbure(P, F3, N, k):
    """Above zero on ridges, below in hollows, about -1 to 1."""
    m = k.max()+1; Q = np.zeros((m, 3)); Q[k] = P; Nq = np.zeros((m, 3)); Nq[k] = N; E = np.concatenate([F3[:, [0, 1]], F3[:, [1, 2]], F3[:, [2, 0]]]); E = k[E]; S, c, l = np.zeros((m, 3)), np.zeros(m), np.zeros(m); d = Q[E[:, 1]]-Q[E[:, 0]]; ln = np.linalg.norm(d, axis=1); np.add.at(S, E[:, 0], d); np.add.at(S, E[:, 1], -d); [np.add.at(c, E[:, i], 1) for i in (0, 1)]; [np.add.at(l, E[:, i], ln) for i in (0, 1)]; h = -(S*Nq).sum(1)/np.maximum(l, 1e-6); 
    A = np.zeros(m); np.add.at(A, E[:, 0], h[E[:, 1]]); np.add.at(A, E[:, 1], h[E[:, 0]]); return (.6*h+.4*A/np.maximum(c, 1))[k]
def objet(nom, T, mats, M=None, usure=1.2, aire=2):
    P = T.tout(); F = np.concatenate(T.F); C = np.concatenate(T.C).copy(); MI = np.concatenate(T.M); U = np.concatenate(T.U); W = np.concatenate(T.W); N, k, F3 = normales(P, F, aire); N = np.r_[T.N, N[len(T.N):]] if hasattr(T, 'N') else N; C[:, 0] = np.clip(C[:, 0]+usure*courbure(P, F3, N, k), 0, 1)
    me = bpy.data.meshes.new(nom); me.from_pydata(P.tolist(), [], [list(dict.fromkeys(f)) for f in F.tolist() if len(set(f)) > 2]); me.polygons.foreach_set('material_index', np.array([m for m, f in zip(MI, F.tolist()) if len(set(f)) > 2], int)); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.clip(C, 0, 1).ravel()); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); me.uv_layers.new(name='UV').data.foreach_set('uv', U[li].ravel()); me.uv_layers.new(name='UV2').data.foreach_set('uv', W[li].ravel()); me.update(); me.normals_split_custom_set_from_vertices(N.tolist())
    for m in mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    a = bpy.data.objects.new(nom, me); bpy.context.collection.objects.link(a); a['coins'] = 1
    if M is not None: a.matrix_world = M
    bpy.context.view_layer.update(); me.calc_loop_triangles(); Q = np.array([a.matrix_world@Vector(c) for c in a.bound_box]); print(f'{nom:14s} {len(me.loop_triangles):7d} tri  {np.round(Q.min(0), 1)} a {np.round(Q.max(0), 1)}'); return a
def monde(o):
    k = len(o.data.vertices); P = np.empty(3*k); o.data.vertices.foreach_get('co', P); M = np.array(o.matrix_world); P = P.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]; return P
def tris(me): me.calc_loop_triangles(); t = np.empty(3*len(me.loop_triangles), int); me.loop_triangles.foreach_get('vertices', t); return t.reshape(-1, 3)
def cuire(objs, appoint, lune, portee=3., sol=True, doubles=(), vider=()):
    """Light that reaches each vertex: sky (G), fill light (A), moon (uv2.x). doubles: thin things lit from both sides. vider: names whose faces that no light nor eye can reach are thrown away."""
    h = np.random.default_rng(1); V, F, n = [], [], 0
    for o in objs: p = monde(o); V.append(p); F.append(tris(o.data)+n); n += len(p)
    if sol: V.append(np.array([[-60, -60, 0], [60, -60, 0], [60, 60, 0], [-60, 60, 0.]])); F.append(np.array([[0, 1, 2], [0, 2, 3]])+n)
    mx = max(portee, 3.); arbre = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist(), all_triangles=True); jet = arbre.ray_cast; appoint, lune = unit(appoint), unit(lune)
    for o in objs:
        me = o.data; P = monde(o); N, k, _ = normales(P, np.c_[tris(me), tris(me)[:, 2]]); m = k.max()+1; un = np.zeros(m, int); un[k] = np.arange(len(P)); Pu, Nu = P[un], N[un]; R = unit(unit(h.normal(size=(m, 14, 3)))+Nu[:, None]*1.05); A = appoint+h.normal(size=(m, 6, 3))*.09; L = lune+h.normal(size=(m, 5, 3))*.035; dbl = o.name.startswith(tuple(doubles)) if doubles else False; ao, ap, lu, vu = np.zeros(m), np.zeros(m), np.zeros(m), np.zeros(m)
        for i in range(m):
            p = Vector(Pu[i]+Nu[i]*.03)
            if Pu[i, 2] < -.12: continue
            D = [jet(p, r, mx)[3] for r in R[i].tolist()]; ao[i] = sum(min(1, d/portee) if d is not None else 1 for d in D)/14; vu[i] = sum(d is None for d in D)
            if Nu[i]@appoint > -.1 or dbl: ap[i] = sum(jet(p, r, 12)[0] is None for r in A[i].tolist())/6
            if Nu[i]@lune > -.12 or dbl: lu[i] = sum(jet(p, r, 45)[0] is None for r in L[i].tolist())/5
        c = me.color_attributes['Col']; C = np.empty(4*len(P)); c.data.foreach_get('color', C); C = C.reshape(-1, 4); C[:, 1] *= (ao**1.15)[k]; C[:, 3] = ap[k]; c.data.foreach_set('color', C.ravel()); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); d = me.uv_layers['UV2'].data; W = np.empty(2*len(li)); d.foreach_get('uv', W); W = W.reshape(-1, 2); W[:, 0] = lu[k][li]; d.foreach_set('uv', W.ravel())
        if vider and o.name.startswith(tuple(vider)): alleger(o, N, ((vu+ap+lu) > 0)[k])
        print(f'cuit {o.name:14s} ciel {ao.mean():.2f} appoint {ap.mean():.2f} lune {lu.mean():.2f}', flush=True)
def alleger(o, N, vu):
    """Takes away the faces with no visible corner."""
    import bmesh; me = o.data; a = me.attributes.new('ordre', 'INT', 'POINT'); a.data.foreach_set('value', np.arange(len(me.vertices))); n0 = len(me.polygons); b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); f = [x for x in b.faces if not any(vu[v.index] for v in x.verts)]; bmesh.ops.delete(b, geom=f, context='FACES'); b.to_mesh(me); b.free(); i = np.empty(len(me.vertices), int); me.attributes['ordre'].data.foreach_get('value', i); me.attributes.remove(me.attributes['ordre']); me.normals_split_custom_set_from_vertices(N[i].tolist()); print(f'{o.name}: {n0-len(me.polygons)} faces cachees sur {n0}')
def direction(cap, haut):
    """From the yaw of the act (0 ahead, clockwise) and the height, both in degrees."""
    a, b = np.radians(cap), np.radians(haut); return np.array([np.sin(a)*np.cos(b), np.cos(a)*np.cos(b), np.sin(b)])
def lumieres(cap): return dict(appoint=direction(np.degrees(np.arctan2(-.26, -.74))-cap, 38.3), lune=direction(-21-cap, 19.8))          # fill of Porte.cs and moon, seen from a place turned by cap
def purger():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def donnees(nom, **k): json.dump(k, open(DEPOT+f'/Assets/Orc/Modele/Acte1_{nom}.json', 'w'))
def fbx(nom, objs):
    """One file for the game, turned half round because Unity looks the other way. Blender writes the folder of the source in it: wiped, the repository is public."""
    f = DEPOT+f'/Assets/Orc/Modele/Acte1_{nom}.fbx'; Z = Matrix.Rotation(np.pi, 4, 'Z'); bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        if o.matrix_world == Matrix(): o.data.transform(Z)
        else: o.matrix_world = Z@o.matrix_world
        o.select_set(True)
        a = o.data.color_attributes['Col']; C = np.empty(4*len(o.data.vertices)); a.data.foreach_get('color', C); o.data.color_attributes.remove(a); b = o.data.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); b.data.foreach_set('color_srgb', C)
    bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, colors_type='SRGB', prioritize_active_color=True, add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
    b = open(f, 'rb').read()
    for x in filter(None, {os.path.abspath(bpy.data.filepath).encode() if bpy.data.filepath else b'', bpy.data.filepath.encode(), os.path.expanduser('~').encode()}): b = b.replace(x, b'/'+b'_'*(len(x)-1))
    open(f, 'wb').write(b); print('FBX', nom, len(b)//1024, 'Ko, chemin personnel :', os.path.expanduser('~').encode() in b)
