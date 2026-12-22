"""Toolbox: signed-distance sculpting, bent plates, swept strands."""
import bpy, bmesh, math
import numpy as np
import openvdb as vdb
from mathutils import Vector

RNG = np.random.default_rng(7)
A = lambda *v: np.array(v, dtype=np.float64)

def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def lerp(a, b, t): return a + (b - a) * t

def rot(rx=0, ry=0, rz=0):
    """Degrees, XYZ order; columns are the local axes in world space."""
    rx, ry, rz = map(math.radians, (rx, ry, rz))
    X = np.array([[1,0,0],[0,math.cos(rx),-math.sin(rx)],[0,math.sin(rx),math.cos(rx)]])
    Y = np.array([[math.cos(ry),0,math.sin(ry)],[0,1,0],[-math.sin(ry),0,math.cos(ry)]])
    Z = np.array([[math.cos(rz),-math.sin(rz),0],[math.sin(rz),math.cos(rz),0],[0,0,1]])
    return Z @ Y @ X

def catmull(pts, n):
    """Smooth curve through pts, n samples evenly spaced in arc length."""
    p = np.asarray(pts, float)
    p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]])
    out = []
    for i in range(1, len(p)-2):
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]
        a, b, c, d = p[i-1], p[i], p[i+1], p[i+2]
        out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    out = np.vstack(out+[p[-2][None]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]
    q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, out[:, k]) for k in range(out.shape[1])], 1)

# ---------------------------------------------------------------- SDF
class Sdf:
    """Ordered list of primitives, evaluated on points or on a grid."""
    def __init__(self): self.ops = []

    def _add(self, f, lo, hi, k, mode):
        self.ops.append((f, np.asarray(lo, float), np.asarray(hi, float), k, mode)); return self

    def ell(self, c, r, R=None, k=.03, mode='add', sym=False):
        c, r = A(*c), A(*r)
        def f(x, y, z):
            x, y, z = x-c[0], y-c[1], z-c[2]
            if R is not None:
                x, y, z = (R[0,0]*x+R[1,0]*y+R[2,0]*z, R[0,1]*x+R[1,1]*y+R[2,1]*z, R[0,2]*x+R[1,2]*y+R[2,2]*z)
            k0 = np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2)
            k1 = np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)
            return k0*(k0-1)/np.maximum(k1, 1e-6)
        m = r.max()
        self._add(f, c-m, c+m, k, mode)
        if sym:
            R2 = None if R is None else np.diag([-1,1,1]) @ R @ np.diag([-1,1,1])
            self.ell((-c[0], c[1], c[2]), r, R2, k, mode)
        return self

    def cap(self, a, b, ra, rb=None, k=.03, mode='add', sym=False, flat=1., n=None):
        """Tapered capsule. flat<1 squashes it along direction n."""
        a, b = A(*a), A(*b); rb = ra if rb is None else rb
        ba = b-a; L = ba@ba
        nn = None if n is None else unit(A(*n))
        def f(x, y, z):
            px, py, pz = x-a[0], y-a[1], z-a[2]
            h = np.clip((px*ba[0]+py*ba[1]+pz*ba[2])/L, 0, 1)
            qx, qy, qz = px-h*ba[0], py-h*ba[1], pz-h*ba[2]
            r = ra+(rb-ra)*h
            if nn is None: return np.sqrt(qx*qx+qy*qy+qz*qz)-r
            w = qx*nn[0]+qy*nn[1]+qz*nn[2]
            g = (1/flat-1)*w
            return (np.sqrt((qx+g*nn[0])**2+(qy+g*nn[1])**2+(qz+g*nn[2])**2)-r)*flat
        m = max(ra, rb)
        self._add(f, np.minimum(a, b)-m, np.maximum(a, b)+m, k, mode)
        if sym:
            fl = A(-1, 1, 1)
            self.cap(a*fl, b*fl, ra, rb, k, mode, False, flat, None if n is None else A(*n)*fl)
        return self

    def tube(self, pts, r, k=.02, mode='add', sym=False, n=12, flat=1., nrm=None):
        """Curve through pts; r is a number or list of radii along it."""
        c = catmull(pts, n); rr = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, np.size(r)), np.atleast_1d(r))
        for s in ((1, -1) if sym else (1,)):
            cs = c*A(s, 1, 1); nn = None if nrm is None else unit(A(*nrm)*A(s, 1, 1))
            def f(x, y, z, cs=cs, nn=nn):
                d = None
                for i in range(n-1):
                    a, ba = cs[i], cs[i+1]-cs[i]; L = max(ba@ba, 1e-12)
                    px, py, pz = x-a[0], y-a[1], z-a[2]
                    h = np.clip((px*ba[0]+py*ba[1]+pz*ba[2])/L, 0, 1)
                    qx, qy, qz = px-h*ba[0], py-h*ba[1], pz-h*ba[2]
                    if nn is not None:
                        g = (1/flat-1)*(qx*nn[0]+qy*nn[1]+qz*nn[2])
                        qx, qy, qz = qx+g*nn[0], qy+g*nn[1], qz+g*nn[2]
                    e = (np.sqrt(qx*qx+qy*qy+qz*qz)-(rr[i]+(rr[i+1]-rr[i])*h))*flat
                    d = e if d is None else np.minimum(d, e)
                return d
            m = rr.max()
            self._add(f, cs.min(0)-m, cs.max(0)+m, k, mode)
        return self

    def groove(self, pts, r, k, sym=False, n=14):
        """Crease carved along a curve first snapped to the current surface."""
        c = catmull(pts, n)
        for _ in range(14): c = c-self.grad(c, .004)*np.clip(self.at(c), -.02, .02)[:,None]*.9
        return self.tube(c, r, k=k, mode='sub', sym=sym, n=n)

    def box(self, c, half, R=None, r=.01, k=.02, mode='add', sym=False):
        c, h = A(*c), A(*half)-r
        def f(x, y, z):
            x, y, z = x-c[0], y-c[1], z-c[2]
            if R is not None:
                x, y, z = (R[0,0]*x+R[1,0]*y+R[2,0]*z, R[0,1]*x+R[1,1]*y+R[2,1]*z, R[0,2]*x+R[1,2]*y+R[2,2]*z)
            qx, qy, qz = np.abs(x)-h[0], np.abs(y)-h[1], np.abs(z)-h[2]
            return np.sqrt(np.maximum(qx,0)**2+np.maximum(qy,0)**2+np.maximum(qz,0)**2)+np.minimum(np.maximum(qx,np.maximum(qy,qz)),0)-r
        m = np.linalg.norm(half)
        self._add(f, c-m, c+m, k, mode)
        if sym:
            R2 = None if R is None else np.diag([-1,1,1]) @ R @ np.diag([-1,1,1])
            self.box((-c[0], c[1], c[2]), half, R2, r, k, mode)
        return self

    def fn(self, f, lo, hi, k=.01, mode='add'): return self._add(f, lo, hi, k, mode)
    def join(self, other): self.ops += other.ops; return self

    @staticmethod
    def _mix(d, e, k, mode):
        if mode == 'add':
            h = np.maximum(k-np.abs(d-e), 0)/k; return np.minimum(d, e)-h*h*k*.25
        if mode == 'sub': e = -e
        h = np.maximum(k-np.abs(d-e), 0)/k; return np.maximum(d, e)+h*h*k*.25   # sub / and

    def at(self, P):
        P = np.asarray(P, float); d = np.full(len(P), 1.)
        for f, lo, hi, k, mode in self.ops:
            if mode == 'and': d = self._mix(d, f(P[:,0], P[:,1], P[:,2]), k, mode); continue
            m = k+.06
            i = np.where(((P > lo-m) & (P < hi+m)).all(1))[0]
            if len(i): d[i] = self._mix(d[i], f(P[i,0], P[i,1], P[i,2]), k, mode)
        return d

    def grad(self, P, e=.003):
        return unit(np.stack([self.at(P+e*u)-self.at(P-e*u) for u in np.eye(3)], 1))

    def mesh(self, lo, hi, vox):
        lo, hi = A(*lo), A(*hi); n = np.ceil((hi-lo)/vox).astype(int)+1
        ax = [np.float32(lo[i]+vox*np.arange(n[i])) for i in range(3)]
        g = np.full(n, 1., np.float32)
        for f, l, h, k, mode in self.ops:
            m = k+4*vox if mode != 'and' else 9
            i0 = np.clip(np.floor((l-m-lo)/vox).astype(int), 0, n); i1 = np.clip(np.ceil((h+m-lo)/vox).astype(int)+1, 0, n)
            if (i1 <= i0).any(): continue
            sl = tuple(slice(a, b) for a, b in zip(i0, i1))
            x, y, z = ax[0][sl[0]][:,None,None], ax[1][sl[1]][None,:,None], ax[2][sl[2]][None,None,:]
            g[sl] = self._mix(g[sl], np.float32(f(x, y, z)), k, mode)
        g[[0,-1]] = 1; g[:,[0,-1]] = 1; g[:,:,[0,-1]] = 1
        g = np.clip(g, -4*vox, 4*vox)
        G = vdb.FloatGrid(4*vox); G.copyFromArray(g); G.gridClass = vdb.GridClass.LEVEL_SET
        G.transform = vdb.createLinearTransform(voxelSize=vox)
        P, Q = G.convertToQuads(isovalue=0.)
        return P+lo, Q[:, ::-1]

    def ray(self, O, D, far=.8, off=0.):
        """March from O+far*D back towards O; first hit of the surface offset by off."""
        O = np.broadcast_to(O, D.shape); t = np.full(len(D), float(far))
        for _ in range(70):
            t -= np.clip((self.at(O+t[:,None]*D)-off)*.8, -.02, .05)
        return O+t[:,None]*D

# ---------------------------------------------------------------- objects
def coll(name):
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c

def wipe(prefix):
    for o in [o for o in bpy.data.objects if o.name.startswith(prefix)]:
        d = o.data; bpy.data.objects.remove(o)
        if isinstance(d, bpy.types.Mesh) and not d.users: bpy.data.meshes.remove(d)

def obj(name, V, F, mat, col='Orc', colors=None, smooth_=True, angle=None, decimate=None, mats=None, fmat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in np.asarray(V, float)], [], [tuple(int(i) for i in f) for f in F]); me.validate()
    ob = bpy.data.objects.new(name, me); coll(col).objects.link(ob)
    for m in (mats or [mat]): me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    if fmat is not None and len(fmat) == len(me.polygons): me.polygons.foreach_set('material_index', np.asarray(fmat, np.int32))
    if decimate:
        md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, decimate/max(1, sum(len(p.vertices)-2 for p in me.polygons)))
        dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        ob.modifiers.clear(); ob.data = m2; bpy.data.meshes.remove(me); me = m2; me.name = name
    me.polygons.foreach_set('use_smooth', [bool(smooth_)]*len(me.polygons))
    if angle: me.set_sharp_from_angle(angle=math.radians(angle))
    if colors is not None:
        P = verts(ob); paint(ob, colors(P, vnormals(ob)))
    me.update(); return ob

def verts(ob):
    a = np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def vnormals(ob):
    a = np.empty(len(ob.data.vertices)*3, np.float32); ob.data.vertices.foreach_get('normal', a); return a.reshape(-1, 3).astype(float)
def paint(ob, C):
    at = ob.data.color_attributes.get('Col') or ob.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel())

def srgb(h):
    h = h.lstrip('#'); c = np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)

class Parts:
    """Accumulates several solids into one object."""
    def __init__(self): self.V, self.F, self.M, self.n = [], [], [], 0
    def add(self, V, F, m=0):
        self.V.append(np.asarray(V, float)); self.F += [tuple(int(i)+self.n for i in f) for f in F]; self.M += [m]*len(F); self.n += len(V); return self
    def make(self, name, mats, **kw):
        kw.setdefault('angle', 38)
        return obj(name, np.vstack(self.V), self.F, None, mats=mats, fmat=self.M, **kw)

# ---------------------------------------------------------------- plates
def bend(S, sign=1, e=1e-3):
    """Turn a surface S(s,t)->(N,3) into a solid map W(s,t,n)."""
    def W(q):
        s, t, n = q[:,0], q[:,1], q[:,2]
        ds = S(s+e, t)-S(s-e, t); dt = S(s, t+e)-S(s, t-e)
        return S(s, t)+sign*n[:,None]*unit(np.cross(ds, dt))
    return W

def _solid(bm, faces, h0, h1, bev, seg, grid):
    r = bmesh.ops.extrude_face_region(bm, geom=faces)
    top = [v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]
    for v in top: v.co.z = h1
    bm.normal_update()
    if bev:
        ts = set(top)
        ed = [x for x in bm.edges if x.verts[0] in ts and x.verts[1] in ts and len(x.link_faces) == 2 and x.calc_face_angle(0) > .5]
        bmesh.ops.bevel(bm, geom=ed, offset=bev, segments=seg, profile=.6, affect='EDGES', clamp_overlap=True)
    if grid:
        co = np.array([v.co for v in bm.verts])
        for ax in (0, 1):
            g = grid[ax]
            if not g: continue
            lo, hi = co[:,ax].min(), co[:,ax].max()
            for c in np.arange(math.floor(lo/g)+1, math.ceil(hi/g))*g:
                nr = Vector((1,0,0) if ax == 0 else (0,1,0))
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=nr*float(c), plane_no=nr, dist=1e-6)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.verts.index_update()
    V = np.array([v.co for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return V, F

def ccw(poly):
    p = np.asarray(poly, float); x, y = p[:,0], p[:,1]
    return p if np.sum(x*np.roll(y,-1)-np.roll(x,-1)*y) > 0 else p[::-1]

def plate(poly, h0, h1, bev=.003, grid=(.03,.03), seg=2):
    p = ccw(poly); bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, h0)) for x, y in p])
    return _solid(bm, [f], h0, h1, bev, seg, grid)

def inset(poly, w):
    p = ccw(poly); a = unit(p-np.roll(p,1,0)); b = unit(np.roll(p,-1,0)-p)
    na, nb = np.c_[-a[:,1], a[:,0]], np.c_[-b[:,1], b[:,0]]
    m = unit(na+nb); return p, p+m*(w/np.maximum((m*na).sum(1), .45))[:,None]

def trim(poly, w, h0, h1, bev=.004, grid=(.03,.03), skip=(), seg=2):
    """Raised border following the outline; skip = indices of edges left bare."""
    o, i = inset(poly, w); n = len(o); bm = bmesh.new()
    vo = [bm.verts.new((*q, h0)) for q in o]; vi = [bm.verts.new((*q, h0)) for q in i]
    fs = [bm.faces.new((vo[k], vo[(k+1)%n], vi[(k+1)%n], vi[k])) for k in range(n) if k not in skip]
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    return _solid(bm, fs, h0, h1, bev, seg, grid)

def jag(p0, p1, n, amp, rng=RNG, depth=None):
    """Torn hem between two 2D points."""
    p0, p1 = A(*p0), A(*p1); t = np.sort(np.r_[(np.arange(1, n)+rng.uniform(-.3, .3, n-1))/n])
    d = unit(p1-p0); nr = A(-d[1], d[0]); out = [p0]
    for i, u in enumerate(t): out.append(p0+(p1-p0)*u+nr*amp*((1 if i % 2 else -1)*rng.uniform(.35, 1)))
    return np.array(out+[p1])

# ---------------------------------------------------------------- sweeps
def sweep(path, w, h, up, sec=10, roll=0., closed=False, caps=True, shape=None):
    """Sweep a section (half-width w, half-thickness h along `up`) along path."""
    P = np.asarray(path, float); n = len(P)
    T = unit(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else unit(np.gradient(P, axis=0))
    U = np.broadcast_to(np.asarray(up, float), P.shape); U = unit(U-(U*T).sum(1)[:,None]*T); B = np.cross(T, U)
    w = np.broadcast_to(np.interp(np.linspace(0,1,n), np.linspace(0,1,np.size(w)), np.atleast_1d(w)), (n,))
    h = np.broadcast_to(np.interp(np.linspace(0,1,n), np.linspace(0,1,np.size(h)), np.atleast_1d(h)), (n,))
    r = np.broadcast_to(np.interp(np.linspace(0,1,n), np.linspace(0,1,np.size(roll)), np.atleast_1d(roll)), (n,))
    U, B = U*np.cos(r)[:,None]+B*np.sin(r)[:,None], B*np.cos(r)[:,None]-U*np.sin(r)[:,None]
    if shape is None:
        a = np.arange(sec)*2*np.pi/sec; shape = np.c_[np.cos(a), np.sin(a)]
    m = len(shape)
    V = (P[:,None]+B[:,None]*(shape[None,:,0:1]*w[:,None,None])+U[:,None]*(shape[None,:,1:2]*h[:,None,None])).reshape(-1,3)
    F = [(i*m+j, i*m+(j+1)%m, ((i+1)%n)*m+(j+1)%m, ((i+1)%n)*m+j) for i in range(n if closed else n-1) for j in range(m)]
    if caps and not closed: F += [tuple(range(m))[::-1], tuple((n-1)*m+j for j in range(m))]
    return V, F

STRAP = np.array([(-1,-1),(1,-1),(1,.35),(.86,1),(-.86,1),(-1,.35)], float)

def sphere(c, r, seg=24, ring=14, sq=(1,1,1), R=None):
    th = np.linspace(0, np.pi, ring+1)[1:-1]; ph = np.arange(seg)*2*np.pi/seg
    V = [(0,0,1)]+[(math.sin(t)*math.cos(p), math.sin(t)*math.sin(p), math.cos(t)) for t in th for p in ph]+[(0,0,-1)]
    V = np.array(V)*r*A(*sq); V = V if R is None else V@R.T
    F = [(0, 1+j, 1+(j+1)%seg) for j in range(seg)]
    for i in range(ring-2): F += [(1+i*seg+j, 1+(i+1)*seg+j, 1+(i+1)*seg+(j+1)%seg, 1+i*seg+(j+1)%seg) for j in range(seg)]
    b = len(V)-1; o = 1+(ring-2)*seg; F += [(b, o+(j+1)%seg, o+j) for j in range(seg)]
    return V+A(*c), F

def frame(n, up=(0,0,1)):
    n = unit(A(*n)); x = np.cross(A(*up), n)
    if np.linalg.norm(x) < 1e-3: x = np.cross(A(0,1,0), n)
    x = unit(x); return np.stack([x, np.cross(n, x), n], 1)

def stud(c, n, r, h, up=(0,0,1), spin=0.):
    """Four-sided pyramid with a small base step."""
    R = frame(n, up); a = np.arange(4)*np.pi/2+spin; q = np.c_[np.cos(a), np.sin(a)]
    L = [np.c_[q*r, np.full(4,-.004)], np.c_[q*r, np.full(4,h*.22)], np.c_[q*r*.86, np.full(4,h*.34)], np.c_[q*r*.10, np.full(4,h)]]
    V = np.vstack(L); F = [(i*4+j, i*4+(j+1)%4, (i+1)*4+(j+1)%4, (i+1)*4+j) for i in range(3) for j in range(4)]+[(12,13,14,15),(3,2,1,0)]
    return V@R.T+A(*c), F

def rivet(c, n, r): return sphere(c, r, 10, 6, (1,1,.6), frame(n))
def lathe(prof, seg=32, R=None, c=(0,0,0), sq=(1,1)):
    """Revolve (radius, height) pairs around local Z."""
    a = np.arange(seg)*2*np.pi/seg; p = np.asarray(prof, float); m = len(p)
    V = np.array([(r*math.cos(t)*sq[0], r*math.sin(t)*sq[1], h) for r, h in p for t in a])
    F = [(i*seg+j, i*seg+(j+1)%seg, (i+1)*seg+(j+1)%seg, (i+1)*seg+j) for i in range(m-1) for j in range(seg)]
    F += [tuple(range(seg))[::-1], tuple((m-1)*seg+j for j in range(seg))]
    return (V if R is None else V@R.T)+A(*c), F

def facet(ob, faces, blend=.55, blur=1, seam=None, field=None):
    """Store planar 'chiselled' normals from a coarse copy; the shader blends them with the smooth ones."""
    from mathutils.bvhtree import BVHTree
    md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, faces/len(ob.data.polygons))
    dg = bpy.context.evaluated_depsgraph_get(); m = ob.evaluated_get(dg).to_mesh()
    T = BVHTree.FromPolygons([v.co[:] for v in m.vertices], [p.vertices[:] for p in m.polygons]); fn = np.array([p.normal[:] for p in m.polygons])
    ob.modifiers.clear(); P, N = verts(ob), vnormals(ob)
    idx = np.array([T.find_nearest(p)[2] for p in P]); Q = fn[idx]; Q[(Q*N).sum(1) < .3] = N[(Q*N).sum(1) < .3]
    e = np.empty(len(ob.data.edges)*2, np.int32); ob.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
    for _ in range(blur):
        S = Q.copy(); np.add.at(S, e[:,0], Q[e[:,1]]); np.add.at(S, e[:,1], Q[e[:,0]]); Q = unit(S)
    if seam is not None: blend = (blend*smooth(.004, .035, np.abs(P[:,2]-seam)))[:,None]
    if field is not None: i = np.abs(P[:,2]-seam) < .012; N[i] = field.grad(P[i])
    blend = blend*smooth(.55, .93, (Q*N).sum(1))[:,None]                      # in tight creases the plane is wrong: it drew black specks in Unity
    R = unit(N*(1-blend)+Q*blend)
    at = ob.data.attributes.get('FN') or ob.data.attributes.new('FN', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', R.astype(np.float32).ravel()); return ob

def planar(ob, faces, k):
    """Pushes the mesh onto a coarse copy of itself: real flat planes, so that light, shadow and silhouette agree."""
    from mathutils.bvhtree import BVHTree
    md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = faces/len(ob.data.polygons); m = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    T = BVHTree.FromPolygons([v.co[:] for v in m.vertices], [p.vertices[:] for p in m.polygons]); ob.modifiers.clear(); P = verts(ob); Q = np.array([T.find_nearest(p)[0][:] for p in P])
    ob.data.vertices.foreach_set('co', (P+(Q-P)*k).astype(np.float32).ravel()); ob.data.update(); return ob

def cut(ob, z, above):
    """Trim a mesh on a horizontal plane."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0,0,z), plane_no=(0,0,1), dist=1e-6, clear_inner=above, clear_outer=not above)
    bm.to_mesh(ob.data); bm.free(); ob.data.update()

def rim(ob, z):
    """Boundary edges lying on the plane, as vertex index pairs."""
    bm = bmesh.new(); bm.from_mesh(ob.data); e = [(a.verts[0].index, a.verts[1].index) for a in bm.edges if a.is_boundary and all(abs(v.co.z-z) < 1e-5 for v in a.verts)]; bm.free(); return np.array(e)

def stitch(fine, coarse, z):
    """Move the fine rim onto the coarse one so that no gap shows."""
    P, Q = verts(fine), verts(coarse); ef, ec = rim(fine, z), rim(coarse, z); a, b = Q[ec[:,0]], Q[ec[:,1]]
    for i in np.unique(ef):
        h = np.clip(((P[i]-a)*(b-a)).sum(1)/np.maximum(((b-a)**2).sum(1), 1e-12), 0, 1)[:,None]; c = a+(b-a)*h
        P[i] = c[((P[i]-c)**2).sum(1).argmin()]
    fine.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); fine.data.update()
