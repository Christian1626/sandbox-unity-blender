"""Giant steel blade (key 6): the silhouette of the orc's own sword, stretched to 9 m, with the relief that size needs. Pure numpy once the outline is read.
Frame of the blade: x thickness, y towards the notched back (the cutting edge is on the -y side), z along the blade from the guard. Metres, at full size. Writes the mesh and the outline.
Run: blender -b --factory-startup Maitre_des_Lames_vfx.blend --python acier_lame.py -- out.json [preview folder]"""
import bpy, sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locomotion, tryndamere as T
from pose import B0, E0, G0
SZ, SY, SX = 4.30, 2.15, 5.2                                                 # how much longer, wider, thicker than the real one
NZ, NW = 440, 36; r = np.random.default_rng(6)
T.forger(); X = T.points()[:, :3]-G0; N0 = np.cross(B0, E0); s, e = X@B0, X@E0; me = bpy.data.objects['WP_Sabre'].data
# outline, from the edges of the mesh: lowest and highest crossing at each station
lame = {i for i, m in enumerate(me.materials) if 'Blade' in m.name}; co = np.array([v.co for v in me.vertices])-G0; S, W = co@B0, co@E0; A = np.array([ed for p in me.polygons if p.material_index in lame for ed in p.edge_keys]); a, b = S[A], W[A]; o = np.argsort(a, 1); a, b = np.take_along_axis(a, o, 1), np.take_along_axis(b, o, 1)
z0, z1 = s.min()+.02, s.max(); Z = z0+(z1-z0)*np.linspace(0, .9995, NZ); lo, hi = [], []
for z in Z:
    m = (a[:, 0] <= z) & (a[:, 1] >= z) & (a[:, 1]-a[:, 0] > 1e-7); y = b[m, 0]+(b[m, 1]-b[m, 0])*(z-a[m, 0])/(a[m, 1]-a[m, 0]); lo.append(y.min()); hi.append(y.max())
lo, hi = np.array(lo), np.array(hi); print('CONTOUR z %.2f a %.2f, large %.2f' % (z0, z1, (hi-lo).max()))
dos, fil = -lo, -hi                                                          # y up is the back
def bruit(x, y, f, k):
    """Value noise."""
    g = np.random.default_rng(k).random((64, 64)); x, y = x*f, y*f; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x-i, y-j; u, v = u*u*(3-2*u), v*v*(3-2*v); G = lambda a, b: g[a % 64, b % 64]
    return (G(i, j)*(1-u)+G(i+1, j)*u)*(1-v)+(G(i, j+1)*(1-u)+G(i+1, j+1)*u)*v-.5
def cellules(x, y, c, k):
    """Distance to the edge of the cell, and a number per cell."""
    q = np.random.default_rng(k).random((96, 96, 3)); gx, gy = np.floor(x/c).astype(int), np.floor(y/c).astype(int); d1 = np.full(x.shape, 9.); d2 = d1.copy(); n = np.zeros(x.shape)
    for i in range(-2, 3):
        for j in range(-2, 3):
            h = q[(gx+i) % 96, (gy+j) % 96]; d = np.hypot((gx+i+h[..., 0])*c-x, (gy+j+h[..., 1])*c-y); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); n = np.where(m, h[..., 2], n); d1 = np.where(m, d, d1)
    return (d2-d1)/2, n
# full size: z along, y across, half thickness from the section. w goes from 0 on the edge to 1 on the back, more points near both
w = np.linspace(0, 1, NW); w = w+.10*np.sin(2*np.pi*w)*-1; zz = (Z-z0)*SZ; L = zz[-1]
Yf, Yd = fil*SY, dos*SY; ech = np.ones(NZ); nick = np.zeros(NZ)
for _ in range(26):                                                          # nicks along the cutting edge
    c, l, p = r.uniform(.4, L-.5), r.uniform(.03, .11), r.uniform(.02, .07); nick = np.maximum(nick, p*np.clip(1-np.abs(zz-c)/l, 0, 1))
Yf = Yf+.010*bruit(zz, 0*zz, 9, 3); Yd = Yd+.05*bruit(zz, 0*zz, 3.1, 8)+.03*bruit(zz, 0*zz, 11, 9)
ZG, WG = np.meshgrid(zz, w, indexing='ij'); Y = Yf[:, None]+(Yd-Yf)[:, None]*WG+nick[:, None]*np.exp(-WG*14); large = (Yd-Yf)[:, None]; y_fil = np.maximum(Y-Yf[:, None]-nick[:, None]*np.exp(-WG*14), 0); y_dos = (Yd[:, None]-Y)
demi = .030*SX*(1-.55*(ZG/L)**2.2)*np.clip((L-ZG)/.55, 0, 1)**.55           # half thickness of the flat, thinner towards the tip
zig = .40+.13*(2*np.abs((ZG/1.05+.3*bruit(ZG, 0*ZG, .7, 5)) % 1-.5)-.5)     # the zigzag line of his sword: the ground bevel starts there
bis = np.clip(y_fil/np.maximum(large*zig, 1e-3), 0, 1); prof = (.12+.88*bis**.85)*np.clip(bis*9, 0, 1)
gros = np.clip((y_dos)/.16, 0, 1); prof *= .52+.48*gros**.7                  # the back is chamfered
def flou(h, a, b):
    """Rounds the relief: a step between two columns of the grid would draw a staircase."""
    for ax, k in ((0, a), (1, b)): g = np.exp(-.5*(np.arange(-3*k, 3*k+1)/k)**2); h = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 3*k, 'edge'), g/g.sum(), 'valid'), ax, h)
    return h
def relief(sg):
    """Forged by hand: wide dents on the flat, bites on the back. The finer grain, the scratches and the cracks are drawn by Acier.shader."""
    k = 20 if sg > 0 else 50; d, n = cellules(ZG+.10*bruit(ZG, Y, 4, k), Y+.10*bruit(ZG, Y, 4, k+1), .34, k+2); plat = np.clip((bis-.90)/.14, 0, 1); h = flou(plat*.034*(n-.5), 3, 1)+plat*.022*bruit(ZG, Y, 3.5, k+3)+(1-plat)*.012*bruit(ZG, Y, 2.6, k+5)
    d2, n2 = cellules(ZG+.06*bruit(ZG, Y, 5, k+8), Y+.3*bruit(ZG, Y, 2, k+9), .22, k+6); return h-flou(np.exp(-y_dos/.12)*np.where(n2 > .45, .075*n2, 0), 1, 1)
V, NN, UV, U1, F = [], [], [], [], []; n0 = 0
for sg in (1, -1):
    h = relief(sg); x = np.maximum(demi*prof+h*np.clip(prof*1.6, 0, 1)*np.clip(demi/.10, 0, 1), .002); P = np.stack([sg*x, Y, ZG], -1); du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); n = np.cross(du, dv)*-sg; n /= np.linalg.norm(n, axis=-1, keepdims=True)+1e-9; n = np.where((n[..., 0]*sg < 0)[..., None], -n, n)
    from_ = lambda q, k: np.stack([np.convolve(np.pad(c_, k, 'edge'), np.ones(2*k+1)/(2*k+1), 'valid') for c_ in q]); lissee = from_(from_(x, 3).T, 2).T; bosse = np.clip((x-lissee)/.010, -1, 1)
    V.append(P.reshape(-1, 3)); NN.append(n.reshape(-1, 3)); UV.append(np.stack([ZG/L, WG], -1).reshape(-1, 2)); U1.append(np.stack([bosse, np.clip(y_fil/large, 0, 1)], -1).reshape(-1, 2)); I = np.arange(NZ*NW).reshape(NZ, NW)+n0; q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); q = q if sg < 0 else q[:, ::-1]; F += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; n0 += NZ*NW
# the back and the butt close the two faces
def bande(i0, i1, nx):
    global n0
    k = len(i0); P = np.concatenate([V[0][i0], V[1][i1]]); V.append(P); NN.append(np.tile(nx, (2*k, 1))); UV.append(np.concatenate([UV[0][i0], UV[1][i1]])); U1.append(np.tile((.6, 1.), (2*k, 1))); j = np.arange(k-1)+n0; F.append(np.stack([j, j+1, j+k], 1)); F.append(np.stack([j+1, j+k+1, j+k], 1)); n0 += 2*k
I = np.arange(NZ*NW).reshape(NZ, NW); bande(I[:, -1], I[:, -1], (0, 1, 0)); bande(I[0], I[0], (0, 0, -1))
V, NN, UV, U1, F = [np.concatenate(q) for q in (V, NN, UV, U1, F)]
# origin: the point of the axis where the blade leaves the guard; the back is not centred on the axis of the grip
out = sys.argv[sys.argv.index('--')+1:]; vers = lambda p: [round(float(c), 5) for c in (-p[0], p[2], -p[1])]
json.dump(dict(sommets=[round(float(c), 4) for c in V.ravel()], normales=[round(float(c), 3) for c in NN.ravel()], uv=[round(float(c), 4) for c in UV.ravel()], uv1=[round(float(c), 2) for c in U1.ravel()], tris=[int(i) for i in F.ravel()], echelle=[1/SX, 1/SY, 1/SZ], longueur=float(L),
    origine=vers(G0+B0*z0), long=vers(B0), dos=vers(-E0), fil=[round(float(c), 4) for q in range(0, NZ, 8) for c in (Yf[q], zz[q])], dosligne=[round(float(c), 4) for q in range(0, NZ, 8) for c in (Yd[q], zz[q])]), open(out[0], 'w'))
print('LAME %d sommets, %d triangles, %.2f m, large %.2f, epais %.2f' % (len(V), len(F), L, (Yd-Yf).max(), 2*V[:, 0].max()))
if len(out) > 1:
    from shoot import shot
    for x in list(bpy.data.objects):
        if x.type in ('MESH', 'CURVE'): bpy.data.objects.remove(x)
    m = bpy.data.meshes.new('l'); m.from_pydata([(p[2], p[0], p[1]) for p in V], [], [f.tolist() for f in F]); m.update(); ob_ = bpy.data.objects.new('l', m); bpy.context.scene.collection.objects.link(ob_); sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.show_cavity = True
    for nom, az, el, c, h in (('biais', 25, 35, (L/2, 0, 0), 4.2), ('pres', 15, 25, (5.5, 0, .2), 1.8)): shot(f'{out[1]}/lame_{nom}.png', az, c, h, (1900, 800), el=el)
