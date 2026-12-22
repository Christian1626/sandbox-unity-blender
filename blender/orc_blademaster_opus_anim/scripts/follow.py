"""Parts that follow the body: skirt plates, banner, sash tails, back cloth, hair, ribbons, beads, tassel.
No cloth simulation: bone chains oriented against the real posed surface of the trousers."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from lib import unit
from rig import A, ARM, verts, chains, ss
import pose
from pose import ob, upd, rest, delta, axang

CACHE = {}
def skinned(n):
    """Vertices, dense weights, bone names and faces of a mesh, cached."""
    if n not in CACHE:
        o = bpy.data.objects[n]; names = [g.name for g in o.vertex_groups]; X = np.zeros((len(o.data.vertices), len(names)))
        for v in o.data.vertices:
            for g in v.groups: X[v.index, g.group] = g.weight
        CACHE[n] = (np.c_[verts(o), np.ones(len(X))], X, names, [tuple(p.vertices) for p in o.data.polygons])
    return CACHE[n]
def posed(n, D=None):
    P, X, names, F = skinned(n); T = np.stack([(D or {}).get(b, None) if D and b in D else delta(b) for b in names]); return np.einsum('ij,jkl,il->ik', X, T, P, optimize=True)[:,:3]
def tree(names):
    V, F, k = [], [], 0
    for n in names: p = posed(n); V += p.tolist(); F += [tuple(i+k for i in f) for f in skinned(n)[3]]; k += len(p)
    return BVHTree.FromPolygons(V, F)
def depth(P, t):
    """Signed distance to a surface, > 0 inside."""
    r = np.empty(len(P))
    for i, p in enumerate(P): q, n, _, d = t.find_nearest(Vector(p)); r[i] = -d if (Vector(p)-q).dot(n) > 0 else d
    return r

# ------------------------------------------------------------------ skirt
PL, REST = {}, {}
def plate_pts(b):
    """Sample of the free part of a plate: the strip next to the hinge always sits inside the belt."""
    if b not in PL:
        P, X, names, F = skinned('AR_Skirt'); i = np.where(X[:,names.index(b)] > .5)[0]; Q = P[i]; r = rest(b); u = (Q[:,:3]-r[:3,3])@r[:3,1]/ob().data.bones[b].length; Q = Q[u > .30]; PL[b] = Q[::max(1, len(Q)//90)]
    return PL[b]
def rx4(a): return np.array(Matrix.Rotation(math.radians(a), 4, 'X'))
def worst(Q, X, t): d = np.sort(depth((Q@X.T)[:,:3], t)); return float(d[-max(3, len(d)//12):].mean())
SK, ANG = {}, {}                                                                            # last plate angles (angle, part given by the constraint, slide) and cloth angles
def skirt(step=5, limit=105):
    """Smallest hinge angles that clear the trousers; keyed on top of what the thigh constraints already give. Returns angle and remaining depth (mm)."""
    bs = [(s, p) for s in 'LR' for p in ('front','back')]; pb = ob().pose.bones
    for s, p in bs:
        for k in '12': pb[f'{s}_skirt_{p}_0{k}'].matrix_basis = Matrix()
    upd(); t = tree(['CL_Pants']); out = {}; Dp = delta('pelvis'); keys = []
    for s, p in bs:
        D = Dp; tot = 0
        for k in '12':
            b = f'{s}_skirt_{p}_0{k}'; r = rest(b); ri = np.linalg.inv(r); par = ob().data.bones[b].parent.name; L = ri@rest(par)@np.linalg.inv(now_(par))@now_(b); auto = math.degrees(math.atan2(L[2,1], L[1,1]))
            Q = plate_pts(b); base = REST.get(b, 0.)+.004; best = None
            for a in range(-tot if k == '2' else 0, limit-tot+1, step):
                X = D@r@rx4(a)@ri; d = max(0, worst(Q, X, t)-base); c = d+.00012*abs(tot+a)
                if best is None or c < best[0]: best = (c, a, X, d)
                if d == 0: break
            _, a, D, d = best; tot += a; sl = min(d, .060) if k == '1' else 0.                    # plates hang on cords: slide outwards when the thigh reaches the belt
            if sl: D = D@r@np.array(Matrix.Translation((0,0,sl)))@ri; d -= sl
            SK[b] = (a, auto, sl); keys.append((b, a-auto, sl)); out[b] = (round(tot), round(d*1000))
    for b, a, sl in keys: th = math.radians(a); pb[b].matrix_basis = Matrix.Translation(Matrix.Rotation(th, 3, 'X')@Vector((0,0,sl)))@Matrix.Rotation(th, 4, 'X')
    upd(); return out
def now_(n): return np.array(ob().pose.bones[n].matrix)
def calibrate():
    """Depth of each plate in the modelled pose, taken as the reference."""
    PL.clear(); CACHE.clear(); REST.clear(); pose.reset(); t = tree(['CL_Pants'])
    for s in 'LR':
        for p in ('front','back'):
            for k in ('01','02'): b = f'{s}_skirt_{p}_{k}'; REST[b] = max(0., worst(plate_pts(b), np.eye(4), t))
    return {k: round(v*1000) for k, v in REST.items()}

# ------------------------------------------------------------------ chains
def bones_of(n): r = []; [r.append(b.name) for b in ob().data.bones if b.name[:-3] == n and b.name[-2:].isdigit()]; return sorted(r)
def aim(n, dirs):
    """Point the bones of a chain along armature-space directions."""
    bs = bones_of(n); D = delta(ob().data.bones[bs[0]].parent.name)[:3,:3]
    for b, d in zip(bs, dirs):
        r = rest(b)[:3,:3]; cur = D@r[:,1]; d = unit(np.asarray(d, float)); ax = np.cross(cur, d); s = np.linalg.norm(ax); R = axang(ax/s, math.degrees(math.atan2(s, cur@d))) if s > 1e-7 else np.eye(3)
        ob().pose.bones[b].matrix_basis = Matrix((r.T@D.T@R@D@r).tolist()).to_4x4(); D = R@D
def lengths(n): return [ob().data.bones[b].length for b in bones_of(n)]
def attached(n): D = delta(ob().data.bones[bones_of(n)[0]].parent.name)[:3,:3]; return [D@rest(b)[:3,1] for b in bones_of(n)]
def head_of(n): b = bones_of(n)[0]; p = ob().data.bones[b].parent.name; return (delta(p)@np.r_[rest(b)[:3,3],1])[:3]
def heading(b='pelvis'): f = delta(b)[:3,:3]@A(0,-1,0); f[2] = 0; return unit(f)

def hang(n, side, t, xs, margin, over=None, bias=0., step=4):
    """Cloth hanging from the belt: vertical unless legs or ground push it. side: +1 front, -1 back. over: chain it must stay in front of."""
    f = heading()*side; lat = np.cross(f, A(0,0,1)); p = head_of(n); dirs = []; nodes = [p]
    def surf(q):
        """How far the legs stick out along f at this height, across the cloth width."""
        r = -9.
        for x in xs:
            o = q+lat*x*side; o = o-f*(o@f)+f*3.; h = t.ray_cast(Vector(o), Vector(-f))
            if h[0] is not None: r = max(r, np.array(h[0])@f)
        return r
    ANG[n] = []
    for i, L in enumerate(lengths(n)):
        r = rest(bones_of(n)[i])[:3,1]; a0 = math.degrees(math.atan2(-r[1]*side, -r[2]))+bias; best = None
        for a in np.arange(a0, 125, step):
            d = f*math.sin(math.radians(a))+A(0,0,-1)*math.cos(math.radians(a)); ok = True
            for u in (.5, 1.):
                q = p+d*L*u; need = surf(q)+margin
                if over is not None: need = max(need, np.interp(-q[2], [-x[2] for x in over], [x@f for x in over])+.030)
                if q@f < need or q[2] < .015: ok = False; break
            if ok: best = d; break
        d = best if best is not None else f; ANG[n].append((float(a), a0)); dirs.append(d); p = p+d*L; nodes.append(p)
    aim(n, dirs); return nodes

def flow(n, v=(0,0,0), k=(.0,.6), grav=.35):
    """Hair and ribbons: attached shape, pulled down by gravity when the head tilts, then swept along v (metres per frame, opposite to the motion)."""
    B = attached(n); R = [rest(b)[:3,1] for b in bones_of(n)]; v = np.asarray(v, float); m = np.linalg.norm(v); N = len(B); out = []
    for i, (b, r) in enumerate(zip(B, R)):
        u = (i+1)/N; d = unit(b*(1-grav*u)+unit(heading('head')*-r[1]+A(0,0,r[2])+np.cross(heading('head'), A(0,0,1))*-r[0])*grav*u); w = min(.92, m*(k[0]+(k[1]-k[0])*u)); out.append(unit(d*(1-w)+unit(v)*w) if m > 1e-6 else d)
    aim(n, out)

def settle(wind=(0,0,0), tassel=None):
    """Static placement of everything that follows, for one key pose."""
    upd(); info = skirt(); upd(); t = tree(['CL_Pants','AR_Knee','CL_Shins'])
    nb = hang('banner', 1, t, (-.15,-.05,.06,.16), .030); hang('tails', 1, t, (-.12,.0,.12), .055, over=nb); hang('back', -1, t, (-.20,-.06,.09), .030)
    flow('hair_tail', wind, (.1,.9)); flow('ribbon_a', wind, (.25,1.)); flow('ribbon_b', wind, (.25,1.))
    c = delta('spine_03')[:3,:3]; lean = math.degrees(math.asin(np.clip(-(c@A(0,0,1))@heading('spine_03')*-1, -1, 1))); pose.rot('beads_01', rx=-max(0, lean)*.55)
    aim('tassel', [tassel or (0,0,-1)]*2); upd(); return info
