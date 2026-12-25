"""Old weathered bone, made by calculation, repeats on both sides. Blender -b --python texture.py [-- out.png]
v runs along the fibre. Slope (RG), how light (B), hollows (A: 0 at the bottom of a crack). Written to Assets/Orc/Textures/T_Acte1_Os.png."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
N = 2048; h = np.random.default_rng(77); ky = np.fft.fftfreq(N)[:, None]*N; kx = np.fft.rfftfreq(N)[None]*N
def onde(u, v, u0=0, v0=0):
    """Noise with about u waves across and v along, without those longer than u0, v0. Mean 0, deviation 1."""
    f = np.exp(-((kx/u)**2+(ky/v)**2)); f = f-np.exp(-((kx/max(u0, 1e-3))**2+(ky/max(v0, 1e-3))**2)) if u0 else f; a = np.fft.irfft2(np.fft.rfft2(h.normal(size=(N, N)))*f, (N, N)); return ((a-a.mean())/a.std()).astype(np.float32)
Y, X = np.meshgrid(np.arange(N), np.arange(N), indexing='ij')
def tordre(a, dx, dy): return a[(Y+dy.astype(int)) % N, (X+dx.astype(int)) % N]
def fentes(nb, l, long, derive, fourche=.45):
    """Drying cracks: they open along the fibre, taper at both ends, fork, and never close on themselves."""
    D = np.zeros((N, N), np.float32)
    def une(x, y, n, w, d, k=0):
        t = np.arange(n); pas = np.interp(t, np.linspace(0, n, max(3, n//70)+1), h.normal(size=max(3, n//70)+1))*derive+np.interp(t, np.linspace(0, n, max(3, n//14)+1), h.normal(size=max(3, n//14)+1))*derive*.8+d; X_ = x+np.cumsum(pas); W = w*np.sin(np.pi*np.clip((t+1)/(n+1), 0, 1))**.6*(1+.35*np.interp(t, np.linspace(0, n, n//25+2), h.normal(size=n//25+2))); m = int(w*3)+3; o = np.arange(-m, m+1)
        c = np.floor(X_).astype(int)[:, None]+o[None]; v = np.clip(1.25-np.abs(c-X_[:, None])/np.maximum(W, .35)[:, None], 0, 1)*np.clip(W/w*1.5, .15, 1)[:, None]; r = ((y+t) % N)[:, None]; np.maximum.at(D, (np.broadcast_to(r, c.shape), c % N), v.astype(np.float32))
        if k < 2 and n > 120 and h.random() < fourche: i = h.integers(n//4, n*3//4); une(X_[i], y+i, int((n-i)*h.uniform(.5, 1.1)), w*.65, h.choice([-1, 1])*derive*h.uniform(.25, .7), k+1)
    for _ in range(nb): une(h.uniform(0, N), h.integers(0, N), int(h.uniform(*long)), h.uniform(*l), 0)
    return D
dx, dy = onde(7, 5)*14+onde(30, 14)*3, onde(5, 4)*18
long1 = fentes(5, (1.8, 3.4), (700, 1500), .17); long2 = fentes(46, (.9, 1.7), (400, 1500), .19); fines = np.maximum(fentes(150, (.6, 1.1), (60, 380), .22, .4), fentes(70, (.6, 1.), (40, 170), .3, .3).T)
def leve(a, r): f = np.fft.rfft2(a); return np.fft.irfft2(f*np.exp(-((kx*r)**2+(ky*r*.4)**2)), (N, N)).astype(np.float32)
bord = leve(long1, .012)*3.                                                                                       # the lips of a crack curl up a little
e = tordre(onde(7, 3.4)+.45*onde(38, 17)+.25*onde(130, 60), dx, dy); ecailles = lis(e, .55, .62)*.6+lis(e, 1.25, 1.31)*.4       # the outer sheet of the bone, still there or gone: smooth where it stays, fibrous where it left
nu = 1-lis(e, .50, .62); fibre = onde(200, 60, 60, 16)*(.25+.75*nu); pores = np.maximum(lis(onde(150, 120, 40, 34), 1.7, 2.3)*lis(onde(7, 6)+.3*nu, .5, 1.2), lis(onde(34, 26, 9, 8), 2.35, 2.75)); bosses = onde(9, 6)+.5*onde(26, 16); grain = onde(420, 240, 120, 80)
H = .50*bosses+.16*ecailles+.020*fibre+.030*grain+.18*bord-1.1*long1-.55*long2-.25*fines-.50*pores
gx, gy = (np.roll(H, -1, 1)-np.roll(H, 1, 1))*3.2, (np.roll(H, -1, 0)-np.roll(H, 1, 0))*3.2; creux = np.clip(1-np.maximum.reduce([long1*.85, long2*.72, fines*.40, pores*.5]), 0, 1)
B = np.clip(.52+.05*ecailles+.026*onde(3, 3)+.014*onde(17, 15)+.010*fibre+.015*grain-.36*(1-creux)-.06*leve(long1, .02)*3, 0, 1); o = np.stack([np.clip(.5+.5*np.tanh(gx), 0, 1), np.clip(.5+.5*np.tanh(gy), 0, 1), B, creux], -1).astype(np.float32); print('moyennes', o.mean((0, 1)).round(3), 'ecart', o.std((0, 1)).round(3))
f = sys.argv[sys.argv.index('--')+1] if sys.argv[-1].endswith('.png') else DEPOT+'/Assets/Orc/Textures/T_Acte1_Os.png'
i = bpy.data.images.new('T', N, N, alpha=True, is_data=True); i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(o.ravel()); i.filepath_raw = f; i.file_format = 'PNG'; i.save()
ap = np.clip(o[..., 2]*(.45+.55*o[..., 3])*(1+.9*(o[..., 0]-.5)+.7*(o[..., 1]-.5)), 0, 1); v = np.dstack([ap*1.0, ap*.95, ap*.85, np.ones_like(ap)]).astype(np.float32)[::2, ::2]; k = bpy.data.images.new('V', N//2, N//2); k.pixels.foreach_set(v.ravel()); k.filepath_raw = TR+'/texture_vue.png'; k.file_format = 'PNG'; k.save()
