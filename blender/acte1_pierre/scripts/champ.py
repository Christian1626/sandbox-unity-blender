"""Stone carved by the computer: distance fields on a grid (numpy + OpenVDB, both inside Blender 5.2), meshes in, meshes out. Shared by statues.py and siege.py. Metres."""
import numpy as np, openvdb as vdb
A = lambda *v: np.array(v, float)
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def pas(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def rot(ax, deg): a = np.radians(deg); c, s = np.cos(a), np.sin(a); i, j = (ax+1) % 3, (ax+2) % 3; m = np.eye(3); m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
def euler(x=0, y=0, z=0): return rot(2, z)@rot(1, y)@rot(0, x)
class Grille:
    """A box of the world cut in cubes of side h. X, Y, Z broadcast over it."""
    def __init__(s, lo, hi, h):
        s.h = h; s.i0 = np.floor(np.array(lo)/h).astype(int); s.n = tuple(np.ceil(np.array(hi)/h).astype(int)-s.i0+1); a = [((np.arange(k)+i)*h).astype(np.float32) for k, i in zip(s.n, s.i0)]; s.X, s.Y, s.Z = a[0][:, None, None], a[1][None, :, None], a[2][None, None]; s.axes = a
    def de(s, V, F, bande=10):
        """Signed distance to a closed mesh, true within `bande` cubes."""
        F = np.asarray(F); t = vdb.createLinearTransform(voxelSize=s.h); V = np.ascontiguousarray(V, np.float32); F = np.ascontiguousarray(F, np.uint32)
        g = vdb.FloatGrid.createLevelSetFromPolygons(V, triangles=F, transform=t, halfWidth=bande) if F.shape[1] == 3 else vdb.FloatGrid.createLevelSetFromPolygons(V, quads=F, transform=t, halfWidth=bande)
        a = np.empty(s.n, np.float32); g.copyToArray(a, ijk=tuple(int(i) for i in s.i0)); return a
    def coupe(s, lo, hi):
        """The same cubes, only between these corners: the smaller grid and the slices that take it out of the big one."""
        a = np.clip(np.floor(np.array(lo)/s.h).astype(int)-s.i0, 0, np.array(s.n)-4); b = np.clip(np.ceil(np.array(hi)/s.h).astype(int)-s.i0+1, a+4, s.n); c = tuple(slice(int(i), int(j)) for i, j in zip(a, b)); g = object.__new__(Grille); g.h = s.h; g.i0 = s.i0+a; g.n = tuple(int(i) for i in b-a); g.axes = [x[k] for x, k in zip(s.axes, c)]; g.X, g.Y, g.Z = g.axes[0][:, None, None], g.axes[1][None, :, None], g.axes[2][None, None]; return g, c
    def maille(s, d, iso=0.):
        """Quads of the surface where d = iso."""
        g = vdb.FloatGrid(s.h*6); g.transform = vdb.createLinearTransform(voxelSize=s.h); e = d.astype(np.float32).copy(); 
        for ax in range(3):                                                                        # what leaves the box is cut flat, never open
            i = [slice(None)]*3; i[ax] = 0; e[tuple(i)] = s.h; i[ax] = -1; e[tuple(i)] = s.h
        g.copyFromArray(np.clip(e, -s.h*6, s.h*6), ijk=tuple(int(i) for i in s.i0)); P, Q = g.convertToQuads(isovalue=iso); return P.astype(float), Q.astype(int)
    def lire(s, d, P):
        """Value of the field at these points."""
        q = np.asarray(P)/s.h-s.i0; i = np.clip(np.floor(q).astype(int), 0, np.array(s.n)-2); f = np.clip(q-i, 0, 1).astype(np.float32); r = 0
        for k in range(8): b = np.array([k & 1, k >> 1 & 1, k >> 2]); j = i+b; r = r+d[j[:, 0], j[:, 1], j[:, 2]]*np.prod(np.where(b, f, 1-f), 1)
        return r
    def pente(s, d, P): e = s.h; return unit(np.stack([s.lire(d, P+k)-s.lire(d, P-k) for k in np.eye(3)*e], 1))
    def bruit(s, taille, g=0, oct=1, etire=(1, 1, 1)):
        """Smooth noise, -1..1, whose lumps measure `taille` metres."""
        r = np.zeros(s.n, np.float32)
        for o in range(oct):
            W = []; m = []
            for a, e in zip(s.axes, etire): q = a/(taille*e/2**o)+g*7.31+o*3.7; q = q-np.floor(q[0]); i = np.floor(q).astype(int); f = q-i; f = f*f*(3-2*f); w = np.zeros((len(a), i[-1]+2), np.float32); w[np.arange(len(a)), i] = 1-f; w[np.arange(len(a)), i+1] = f; W.append(w); m.append(w.shape[1])
            v = np.random.default_rng(int(g*1000)+o*77+5).uniform(-1, 1, m).astype(np.float32); v = np.tensordot(W[0], v, (1, 0)); v = np.einsum('jb,ibk->ijk', W[1], v, optimize=True); r += np.einsum('kc,ijc->ijk', W[2], v, optimize=True)*.5**o
        return r/(2-.5**(oct-1))
    def flou(s, d, r, n=3):
        """Box blur, n times, half width r metres."""
        k = max(1, int(round(r/s.h))); d = d.astype(np.float32)
        for _ in range(n):
            for ax in range(3):
                p = [(0, 0)]*3; p[ax] = (k+1, k); c = np.cumsum(np.pad(d, p, mode='edge'), axis=ax, dtype=np.float64); a = [slice(None)]*3; b = [slice(None)]*3; a[ax] = slice(2*k+1, None); b[ax] = slice(None, -2*k-1); d = ((c[tuple(a)]-c[tuple(b)])/(2*k+1)).astype(np.float32)
        return d
    # shapes
    def segment(s, a, b):
        """Distance to the segment and place along it (not clamped), 0..1."""
        a, b = np.array(a, float), np.array(b, float); u = b-a; L = u@u; x, y, z = s.X-a[0], s.Y-a[1], s.Z-a[2]; t = (x*u[0]+y*u[1]+z*u[2])/L; k = np.clip(t, 0, 1); return np.sqrt((x-k*u[0])**2+(y-k*u[1])**2+(z-k*u[2])**2).astype(np.float32), t.astype(np.float32)
    def ellipse(s, c, r, R=None):
        q = [s.X-c[0], s.Y-c[1], s.Z-c[2]]; q = q if R is None else [q[0]*R[0, i]+q[1]*R[1, i]+q[2]*R[2, i] for i in range(3)]; k0 = np.sqrt(sum((a/b)**2 for a, b in zip(q, r))); k1 = np.sqrt(sum((a/b/b)**2 for a, b in zip(q, r))); return ((k0+1e-5)*(k0-1)/(k1+1e-5/min(r))).astype(np.float32)
    def boite(s, c, t, R=None, r=0.):
        """Box of half sizes t, edges rounded by r."""
        q = [s.X-c[0], s.Y-c[1], s.Z-c[2]]; q = q if R is None else [q[0]*R[0, i]+q[1]*R[1, i]+q[2]*R[2, i] for i in range(3)]; q = [np.abs(a)-b+r for a, b in zip(q, t)]; q = np.broadcast_arrays(*q); return (np.sqrt(sum(np.maximum(a, 0)**2 for a in q))+np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0)-r).astype(np.float32)
    def plan(s, p, n): n = unit(np.array(n, float)); return (s.X-p[0])*np.float32(n[0])+(s.Y-p[1])*np.float32(n[1])+(s.Z-p[2])*np.float32(n[2])      # negative on the side the normal turns its back to
def doux(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b+(a-b)*h-k*h*(1-h)                    # smooth union
def tubes(points, rayons, cotes=10, seg=16, bout=True):
    """Closed round mesh along a smooth curve: V, triangles."""
    P = np.array(points, float); k = len(P); s = np.linspace(0, k-1, seg+1); i = np.clip(s.astype(int), 0, k-2); f = (s-i)[:, None]; Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); a, b, c, d = (Q[i+j] for j in range(4)); X = .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3); r = np.interp(s, np.arange(k), rayons); t = unit(np.gradient(X, axis=0)); u = unit(np.cross(t[0], [.31, .92, .23])); w = np.linspace(0, 2*np.pi, cotes, endpoint=False); V = []
    for j in range(seg+1): u = unit(u-t[j]*(u@t[j])); v = np.cross(t[j], u); V.append(X[j]+r[j]*(np.cos(w)[:, None]*u+np.sin(w)[:, None]*v))
    V = np.vstack(V+[X[:1], X[-1:]]); n = (seg+1)*cotes; F = [[j*cotes+c, j*cotes+(c+1) % cotes, (j+1)*cotes+(c+1) % cotes] for j in range(seg) for c in range(cotes)]+[[j*cotes+c, (j+1)*cotes+(c+1) % cotes, (j+1)*cotes+c] for j in range(seg) for c in range(cotes)]+[[n, (c+1) % cotes, c] for c in range(cotes)]+[[n+1, seg*cotes+c, seg*cotes+(c+1) % cotes] for c in range(cotes)]; return V, np.array(F)
if __name__ == '__main__':
    g = Grille((-1.2,)*3, (1.2,)*3, .03); d = g.ellipse((0, 0, 0), (1, 1, 1)); P, Q = g.maille(d); assert abs(np.linalg.norm(P, axis=1)-1).max() < .02; a, b, c = P[Q[:, 0]], P[Q[:, 1]], P[Q[:, 2]]; assert (np.einsum('ij,ij->i', np.cross(b-a, c-a), a) > 0).mean() > .99, 'inside out'
    e = g.de(P, np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])); assert abs(e-d)[np.abs(d) < .1].max() < .03; assert e[40, 40, 40] < 0; assert g.flou(np.ones((9, 9, 9)), .06).shape == (9, 9, 9); b = g.bruit(.3, 1, 2); print('champ ok', b.min(), b.max())
