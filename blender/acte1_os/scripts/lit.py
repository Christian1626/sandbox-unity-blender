"""A heap of shed antlers seen from above, 4 m wide, repeats on both sides: the layer under the real ones, in the river. Blender -b --python lit.py
Same channels as texture.py: slope (RG), how light (B), hollows (A). Written to Assets/Orc/Textures/T_Acte1_Lit.png."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
from riviere_formes import bois_tombe
N, L = 1536, 4.; h = np.random.default_rng(9); V, F, C, n = [], [], [], 0; G = np.zeros((64, 64))
for k in range(150):                                                                      # each one falls on those that are there, also across the edges
    S = bois_tombe(h, k % 6, 1); e = h.uniform(1., 1.7); R = rot(2, h.uniform(0, 6.3)); P = (S.tout()-[0, .45, 0])*[1, 1, .6]*e@R.T+[*h.uniform(0, L, 2), 0]; i = ((P[:, :2]/L*64).astype(int)) % 64; y = np.quantile(G[i[:, 0], i[:, 1]]-P[:, 2], .6); P[:, 2] += y; np.maximum.at(G, (i[:, 0], i[:, 1]), np.minimum(P[:, 2]+.02, G[i[:, 0], i[:, 1]]+.10)); f = np.concatenate(S.F); f = np.r_[f[:, :3], f[:, [0, 2, 3]]]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; id = h.random()
    for dx in (-L, 0, L):
        for dy in (-L, 0, L):
            Q = P+[dx, dy, 0]
            if Q[:, 0].max() < 0 or Q[:, 0].min() > L or Q[:, 1].max() < 0 or Q[:, 1].min() > L: continue
            V.append(Q); F.append(f+n); C.append(np.full(len(f), id)); n += len(Q)
V, F, C = np.concatenate(V), np.concatenate(F), np.concatenate(C); a = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True); print('tas', len(F), 'triangles, haut', V[:, 2].max().round(2)); H = np.zeros((N, N)); I = np.full((N, N), -1); bas = Vector((0, 0, -1)); g = (np.arange(N)+.5)*L/N
for j in range(N):
    for i in range(N):
        p, _, t, _ = a.ray_cast(Vector((g[i], g[j], 3.)), bas)
        if p and p.z > -.02: H[j, i] = p.z; I[j, i] = t
sol = I < 0; id = np.where(sol, .5, C[np.maximum(I, 0)]); K = np.fft.fftfreq(N)[:, None]*N, np.fft.rfftfreq(N)[None]*N
def flou(x, r): return np.fft.irfft2(np.fft.rfft2(x)*np.exp(-2*(np.pi*r/L)**2*(K[0]**2+K[1]**2)), (N, N))
D = flou(H, .012)*.6+H*.4; px = L/N; gx, gy = (np.roll(D, -1, 1)-np.roll(D, 1, 1))/(2*px), (np.roll(D, -1, 0)-np.roll(D, 1, 0))/(2*px); s = 1/np.sqrt(1+gx**2+gy**2); creux = np.clip(1.05-2.6*np.clip(flou(H, .05)-H, 0, 9)/.11*.5-1.6*np.clip(flou(H, .20)-H, 0, 9)/.2*.5, .0, 1)*np.where(sol, .25, 1); B = np.clip(.56+.30*(id-.5)+.05*h.normal(size=(N, N))*0, 0, 1)*np.where(sol, .15, 1)
o = np.stack([.5+.5*-gx*s*-1, .5+.5*-gy*s*-1, B, creux], -1).astype(np.float32); print('sol vu', sol.mean().round(3), 'creux', creux.mean().round(2)); i = bpy.data.images.new('T', N, N, alpha=True, is_data=True); i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(np.clip(o, 0, 1).ravel()); i.filepath_raw = DEPOT+'/Assets/Orc/Textures/T_Acte1_Lit.png'; i.file_format = 'PNG'; i.save()
v = np.clip(o[..., 2]*(.2+.8*o[..., 3])*(1-.9*(o[..., 0]-.5)-.9*(o[..., 1]-.5))*1.3, 0, 1); w = np.dstack([v, v*.95, v*.86, np.ones_like(v)]).astype(np.float32)[::2, ::2]; k = bpy.data.images.new('V', N//2, N//2); k.pixels.foreach_set(w.ravel()); k.filepath_raw = TR+'/lit_vue.png'; k.file_format = 'PNG'; k.save()
