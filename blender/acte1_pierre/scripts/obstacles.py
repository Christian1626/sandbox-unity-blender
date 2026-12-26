"""What is seen is what stops the feet: works the obstacles out from the meshes and adds them to plan.txt, then says what hangs over the way. After plan.py: Blender -b --python obstacles.py
One disc for something round, several in a row for something long. Counts what stands between .45 and 1.9 m."""
import bpy, os, math, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); TR = ICI+'/../travail'
A_ = lambda *v: np.array(v, float)
def R(ax, d): c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); return np.array({'Y': ((c, 0, s), (0, 1, 0), (-s, 0, c)), 'X': ((1, 0, 0), (0, c, -s), (0, s, c)), 'Z': ((c, -s, 0), (s, c, 0), (0, 0, 1))}[ax])
def disques(q):
    """Points on the ground -> discs. Along its longest direction for something long, in cells of two metres for something big."""
    c = q.mean(0); a = np.linalg.eigh(np.cov((q-c).T)+1e-6*np.eye(2))[1]; u = (q-c)@a; e = np.ptp(u, 0); n = np.maximum(1, np.round(e/2.)) if e.min() > 2.4 else A_(1, max(1, round(1.3*e[1]/max(e[0], .5)))); b = np.clip(((u-u.min(0))/np.maximum(e, 1e-6)*n).astype(int), 0, n.astype(int)-1)@A_(1, 100).astype(int); r = []
    for i in np.unique(b): v = u[b == i]; m = (v.min(0)+v.max(0))/2; r.append((*(c+a@m), max(.25, np.percentile(np.hypot(*(v-m).T), 92))))
    return r
if __name__ == '__main__':
    L = [l for l in open(ICI+'/plan.txt').read().splitlines() if not l.startswith('obst')]
    for lieu, f in (('Vaincus', 'siege'), ('Allee', 'allee')):
        bpy.ops.wm.open_mainfile(filepath=TR+f'/{f}.blend'); M = {}; D = []; bas = {}
        for o in bpy.data.objects: me = o.data; me.calc_loop_triangles(); V = np.array([v.co for v in me.vertices])[:, [0, 2, 1]]*[-1, 1, -1]; w = V[np.array([t.vertices for t in me.loop_triangles])]; M[o.name] = np.vstack([V, w.mean(1), (w+np.roll(w, 1, 1)).reshape(-1, 3)/2])
        for l in L:
            p = l.split()
            if p[:2] != ['pose', lieu] or p[2].startswith('Pont_'): continue                          # the edge of the bridge is the edge of the ground
            x, y, z, rx, ry, rz, *s = map(float, p[3:12]); V = (M[p[2]]*s)@(R('Y', ry)@R('X', rx)@R('Z', rz)).T+[x, y, z]; c = V[(V[:, 1] > .45) & (V[:, 1] < 1.9)][:, [0, 2]]
            if len(c) > 2: D += disques(c)
            d = np.hypot(V[:, 0], V[:, 2]); k = V[((np.abs(V[:, 0]) < 4.5) if lieu == 'Allee' else (d < 10) | (np.abs(V[:, 0]) < 3.) & (np.abs(V[:, 2]) < 28)) & (V[:, 1] > .4)]
            if len(k) and k[:, 1].min() < 6.5: bas[f'{p[2]} ({x:.1f}, {z:.1f})'] = [round(float(q), 2) for q in k[k[:, 1].argmin()]]
        D = sorted(D, key=lambda d: -d[2]); G = []
        for d in D:
            if all(math.hypot(d[0]-g[0], d[1]-g[1])+d[2] > g[2]+.18 for g in G): G.append(d)
        L += ['obst %s %.2f %.2f %.2f' % (lieu, *g) for g in G]; print('==', lieu, len(G), 'obstacles ; plus gros', [tuple(round(float(v), 1) for v in g) for g in G[:6]], '; sur le passage :', bas)
    open(ICI+'/plan.txt', 'w').write('\n'.join(L)+'\n')
