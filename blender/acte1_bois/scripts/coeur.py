"""Le coeur d'ecorce du lac noir : un coeur pendu entre trois troncs morts, a trancher. Blender 5.2, sans fenetre :
  Blender -b --python coeur.py -- [voir] [fbx]      (ORC_DEPOT : dossier du jeu)
Deux pieces : Coeur_Corps, qui bat (le muscle, ses vaisseaux coupes, ses veines), et Coeur_Troncs (les troncs, leurs racines, celles qui le tiennent). Deja tranche par le plan de la lame, comme le barrage : voir barrage.py et Acte1_Coupe.hlsl.
Metres ; face vers -y, z haut ; origine au sol, sous le coeur. L'orc fait .75 m a ce moment.
UV2 x : lueur des fissures, 1 au fond ; -1 sur la face coupee du muscle.
Quatre grosses racines le tiennent aux deux troncs de devant : elles cassent une a une. Deja coupees au milieu, une moitie va avec le coeur, l'autre avec les troncs. UV3, UV4 x : la ou la moitie est accrochee ; UV4 y : .1 + .2 x numero + .18 x pente ; UV5 : place le long de la moitie (0 accroche, 1 coupe), cap + 10. Sur le muscle, UV5 : ou est la plaque d'ecorce, en angles."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import barrage
from barrage import *
BAS = .95; barrage.KC = barrage.KC-barrage.NC[2]*BAS                                  # the plane of the blade passes that much lower than in the wall: _CoupeBas
LOBES = (np.array([-.275, 0, 1.40]), .395), (np.array([.300, .02, 1.35]), .365); POINTE = np.array([.05, -.01, .44]), .050; MILIEU = np.array([0, 0, 1.15]); PLAT = np.array([1, .86, 1])

def cone(p, a, ra, b, rb):
    """Distance to a ball ra at a that thins down to rb at b."""
    ba = b-a; l2 = ba@ba; pa = p-a; h = np.clip((pa@ba)/l2, 0, 1); q = np.linalg.norm(pa-h[:, None]*ba, axis=1); h = np.clip(h+q*(ra-rb)/l2, 0, 1); return np.linalg.norm(pa-h[:, None]*ba, axis=1)-(ra+(rb-ra)*h**2.1)
def lobes(p): p = p/PLAT; return [cone(p, c, r, *POINTE) for c, r in LOBES]
def chair(p, k=.045): a, b = lobes(p); h = np.clip(.5+.5*(b-a)/k, 0, 1); return b+(a-b)*h-k*h*(1-h)
def surface(D):
    a, b = np.zeros(len(D)), np.full(len(D), 1.3)
    for _ in range(26): m = (a+b)/2; q = chair(MILIEU+D*m[:, None]) < 0; a, b = np.where(q, m, a), np.where(q, b, m)
    return a
E = np.array([1, 1, .60])
def plaques():
    h = np.random.default_rng(5); v, _ = boule(3); s0 = MILIEU+v*surface(v)[:, None]; s0 = s0[h.permutation(len(s0))]; sites = []
    for p in s0:
        if all(np.linalg.norm((p-q)*E) > .135+.055*np.sin(p[0]*9+p[2]*7) for q in sites): sites.append(p)
    return np.array(sites)
def champ(T, A, sites):
    """At these angles from the top and round it: direction, radius, then what the plates do to it: relief in metres, light, hollow, wear, which plate."""
    D = np.stack([np.sin(T)*np.sin(A), np.sin(T)*np.cos(A), np.cos(T)], -1).reshape(-1, 3); r = surface(D); p = MILIEU+D*r[:, None]; q = p+np.stack([fbm(p, 4.2, 10+i, 3) for i in range(3)], 1)*.052+np.stack([fbm(p, 17., 20+i, 2) for i in range(3)], 1)*.010; d = np.linalg.norm((q[:, None]-sites)*E, axis=2); o = np.argpartition(d, 1, 1)[:, :2]; i = np.arange(len(p)); x = d[i, o[:, 0]] > d[i, o[:, 1]]; a, b = np.where(x, o[:, 1], o[:, 0]), np.where(x, o[:, 0], o[:, 1]); bord = (d[i, b]**2-d[i, a]**2)/(2*np.linalg.norm((sites[a]-sites[b])*E, axis=1)); hz = lambda a, b, g: np.mod(np.sin(np.minimum(a, b)*127.1+np.maximum(a, b)*311.7+g)*43758.5, 1)
    l0, l1 = lobes(q); milieu = np.abs(l0-l1)*.62+.004+(1-lis(np.abs(p[:, 1]), .02, .16))*.10*(p[:, 2] < 1.2); x = hz(a, b, 0.); large = .007+.013*x; fente = np.clip(1-bord/large, 0, 1); f1 = np.clip(1-milieu/(.018+.026*lis(p[:, 2], .6, 1.4)*(.7+.6*bruit(p, 6., 5))), 0, 1); pres = np.exp(-milieu/.17); vif = np.clip(np.where(hz(a, b, 3.) < .70, .06, .55+.45*x)+.38*pres, 0, 1)
    lueur = np.maximum(fente**.8*vif, f1**.6); creux = np.maximum(lis(fente, 0, .9)*(.55+.45*x), lis(f1, 0, .8)*1.2); dome = np.clip(bord/.07, 0, 1); f = fbm(p*[1, 1, .40], 9., 3, 3); f2 = fbm(p*[1, 1, .22], 34., 7, 3); levre = np.exp(-((bord-large*1.3)/.012)**2); relief = .030*(dome**.6-.6)-.040*creux+.010*f+.004*f2*(1-creux)+.006*levre*x+.012*(hz(a, a, 9.)-.5)*(1-creux)
    return D, r, relief, lueur, creux, np.clip(.5+levre*.24+.20*f+.12*f2-.40*creux+.10*(dome-.7), 0, 1), a
def texture(sites, n=1024):
    """What the mesh is too coarse to say: slope (RG), light (B), hollow (A)."""
    t, a = (np.arange(n)+.5)/n*np.pi, (np.arange(n)+.5)/n*2*np.pi; H, L, K, R = [], [], [], []
    for k in range(0, n, 32): T, A = np.meshgrid(t[k:k+32], a, indexing='ij'); _, r, h, l, c, _, _ = champ(T, A, sites); H.append(h); L.append(l); K.append(c); R.append(r)
    H, L, K, R = (np.concatenate(x).reshape(n, n) for x in (H, L, K, R)); du = (np.roll(H, -1, 1)-np.roll(H, 1, 1))/(4*np.pi/n*R*np.maximum(np.sin(t), .03)[:, None]); dv = np.gradient(H, axis=0)/(np.pi/n*R); im = np.stack([np.clip(.5-du*.30, 0, 1), np.clip(.5-dv*.30, 0, 1), L, np.clip(K/1.2, 0, 1)], 2); import zlib, struct; f = DEPOT+'/Assets/Orc/Textures/T_Acte1_Coeur.png'; o = (im[::-1]*255+.5).astype(np.uint8); m = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d))
    open(f, 'wb').write(b'\x89PNG\r\n\x1a\n'+m(b'IHDR', struct.pack('>IIBBBBB', n, n, 8, 6, 0, 0, 0))+m(b'IDAT', zlib.compress(b''.join(b'\0'+x.tobytes() for x in o), 9))+m(b'IEND', b'')); print('texture', os.path.getsize(f)//1024, 'Ko')
def muscle(S, sites, nz=92, na=144):
    """Two lobes of bark split into tall plates; light at the bottom of the cracks, most of all between the lobes. Normals of the smooth shape: the texture adds the rest."""
    T, A = np.meshgrid(np.linspace(0, np.pi, nz), np.linspace(0, 2*np.pi, na+1), indexing='ij'); D, r, relief, lueur, creux, use, a = champ(T, A, sites); qui = np.mod(a*.381, 1); d = nrm(sites[a]-MILIEU); P0, P = MILIEU+D*r[:, None], MILIEU+D*(r+relief)[:, None]; n = na+1; j = (np.arange(nz-1)[:, None]*n+np.arange(na)).ravel(); F = np.concatenate([np.stack([j, j+n, j+n+1], 1), np.stack([j, j+n+1, j+1], 1)]); F = F[np.linalg.norm(np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]), axis=1) > 1e-10]; N = normales(P0, F)
    if (N*D).sum() < 0: F = F[:, ::-1]; N = -N
    for k in range(nz): N[k*n] = N[k*n+na] = nrm(N[k*n]+N[k*n+na])
    N[:n], N[-n:] = [0, 0, 1], [0, 0, -1]; k = len(P); print('muscle', len(sites), 'plaques'); S.brut(P, F, N, np.stack([use, np.ones(k), qui, np.ones(k)], 1), np.stack([A.ravel()/(2*np.pi), T.ravel()/np.pi], 1), np.stack([2+np.arccos(d[:, 2]), np.arctan2(d[:, 0], d[:, 1])], 1), 0)      # which plate: taken out again by plaque()
def vaisseau(S, P, r, creux=.16):
    """A thick branch cut clean, hollow: the lip is pale, the inside black."""
    h = S.h; X, R = courbe(P, r, lambda q: 0*q+.050); n = len(X); C = 22; a = np.linspace(0, 1, C+1); t, u, v = repere(X); g = h.random()*50; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; k = h.integers(5, 8); an = a[None]*2*np.pi+(L*h.normal()*.8)[:, None]; d = np.cos(an)[..., None]*u[:, None]+np.sin(an)[..., None]*v[:, None]
    def tour(X, d, rr): Q = X[:, None]+d*rr[..., None]; q = Q[:, :C].reshape(-1, 3); b = (fbm(q, 5., g, 3)*.16).reshape(-1, C); b = np.c_[b, b[:, :1]]; return X[:, None]+d*(rr*(1+b))[..., None], b
    rid = np.abs(np.cos(a*np.pi*k+g))[None]; rr = R[:, None]*(.93+.13*rid); rr = rr*(1+.13*np.exp(-((L[-1]-L)/.035)**2))[:, None]; Q, b = tour(X, d, rr); use = .42+.30*rid+b*1.6
    m = np.searchsorted(L, L[-1]-creux); ic = np.arange(n-1, m-1, -1); Q2, b2 = tour(X[ic], d[ic], np.repeat(R[ic][:, None]*.70, C+1, 1)); Q2[-1] = X[ic[-1]]+(Q2[-1]-X[ic[-1]])*.05; bas = np.linspace(.6, .06, len(ic))[:, None]*np.ones(C+1); Q = np.concatenate([Q, Q2]); U = np.concatenate([use, np.r_[np.full((1, C+1), .97), np.full((len(ic)-1, C+1), .16)]]); U[n-1] = .97; G = np.concatenate([np.ones((n, C+1)), bas])
    Q[0] = X[0]+(Q[0]-X[0])*.1; j = (np.arange(len(Q)-1)[:, None]*(C+1)+np.arange(C)).ravel(); F = np.concatenate([np.stack([j, j+1, j+C+2], 1), np.stack([j, j+C+2, j+C+1], 1)]); p = Q.reshape(-1, 3); cle = np.unique(np.round(p, 5), axis=0, return_inverse=True)[1].ravel(); q = np.zeros((cle.max()+1, 3)); x = np.cross(p[F[:, 1]]-p[F[:, 0]], p[F[:, 2]]-p[F[:, 0]])
    for i in range(3): np.add.at(q, cle[F[:, i]], x)
    N = nrm(q)[cle]; o = (N[:n*(C+1)]*(Q[:n]-X[:, None]).reshape(-1, 3)).sum(); F, N = (F, N) if o > 0 else (F[:, ::-1], -N); ll = np.r_[L, L[-1]+(L[-1]-L[ic])]; k = len(p); lu = np.where(np.arange(len(Q))[:, None]*np.ones(C+1) > n, np.linspace(-.3, .55, len(Q))[:, None]*np.ones(C+1), 0).clip(0)
    S.brut(p, F, N, np.stack([np.clip(U, 0, 1).ravel(), G.ravel(), np.full(k, h.random()), np.ones(k)], 1), np.stack([np.tile(a, len(Q)), np.repeat(ll/1.2, C+1)], 1), np.stack([lu.ravel(), np.ones(k)], 1), 0)
def dessus(th, ph, e=0.): D = np.array([[np.sin(th)*np.sin(ph), np.sin(th)*np.cos(ph), np.cos(th)]]); return (MILIEU+D*(surface(D)[:, None]+e))[0]
def corps():
    S = Piece('Coeur_Corps', g=31, detail=4.2); h = S.h; sites = plaques(); muscle(S, sites); 'texture' in sys.argv and texture(sites)
    for P, r in (([(-.13, .02, 1.50), (-.17, .02, 1.84), (-.31, -.06, 2.07), (-.54, -.18, 2.19)], .118), ([(.15, .0, 1.48), (.15, -.02, 1.82), (.27, -.11, 2.04), (.49, -.24, 2.13)], .134), ([(-.40, .02, 1.45), (-.55, .02, 1.70), (-.74, -.02, 1.79), (-.92, -.07, 1.77)], .092), ([(.45, .02, 1.42), (.60, .03, 1.63), (.78, .05, 1.66), (.95, .04, 1.56)], .084), ([(.0, .12, 1.50), (.02, .19, 1.86), (.11, .34, 2.10), (.18, .53, 2.20)], .108), ([(-.24, .14, 1.50), (-.35, .30, 1.78), (-.49, .47, 1.90), (-.60, .60, 1.92)], .075)): vaisseau(S, P, [r*1.35, r*1.08, r*.96, r*1.0][:len(P)])
    for i in range(17):                                                               # veins that hold it: from the vessels down over the plates
        ph = i*2*np.pi/15+h.normal()*.12; n = 15; q = np.linspace(0, 1, n); g = h.random()*50; r = h.uniform(.008, .021)*(1.5 if i % 4 == 0 else 1); f = h.uniform(.62, 1.02); w = np.array([bruit(np.array([[x*3.2, g, 0]]))[0] for x in q]); X = [dessus(.10+(2.85*f-.10)*x, ph+w[k]*.42+(x*.5 if i % 2 else -x*.4), r*.35) for k, x in enumerate(q)]; S.brin(X, r*(1-.80*q**1.4), tors=h.normal(), amp=.12, bout='pointe')
        for _ in range(2 if r > .02 else 1):
            j = h.integers(4, n-3); s = h.choice([-1, 1]); m = 7; S.brin([dessus(.10+(2.85*f-.10)*(q[j]+x*.24), ph+w[j]*.42+(q[j]*.5 if i % 2 else -q[j]*.4)+s*x*.55, r*.2) for x in np.linspace(0, 1, m)], r*.6*(1-.85*np.linspace(0, 1, m)), tors=h.normal(), amp=.1, bout='pointe')
    for i in range(34):                                                               # what hangs from its foot, wet
        a = h.random()*6.3; th = h.uniform(2.30, 3.05) if i < 22 else h.uniform(1.7, 2.3); p = dessus(th, a, -.02); L = h.uniform(.10, .30)*(1.25 if th > 2.75 else .75); L = min(L, p[2]-.09); r = h.uniform(.007, .017); S.brin([p, p+[h.normal()*.012, h.normal()*.012, -L*.5], p+[h.normal()*.02, h.normal()*.02, -L]], [r*1.7, r, r*.25], amp=.1, bout='pointe')
    S.fini(); S.R[0] = (S.R[0]-[0, 0, .30])*1.16+[0, 0, .30]; return S                 # big against its trunks
GRAND = 2.3
def troncs():
    """Grown as real trees, then made small: their ridges and their bark keep the size a small trunk should have."""
    S = Piece('Coeur_Troncs', g=47, detail=1.05); h = S.h; brin, q_ = S.brin, GRAND; S.brin = lambda P, r, **k: brin(np.asarray(P, float), np.asarray(r, float), **k); g = lambda P: np.asarray(P, float)*q_
    for k, (an, pied, r, haut, pench) in enumerate(((207, 1.62, .185, 4.25, .34), (-30, 1.68, .205, 4.65, -.26), (90, 1.55, .165, 3.85, .22))):
        a = np.radians(an); u = np.array([np.cos(a), np.sin(a), 0]); w = np.array([-u[1], u[0], 0]); G = [u*pied-Z*.05, u*pied*.95+w*.09+Z*.75, u*pied*.79-w*.07+Z*1.65, u*.62+w*pench*.5+Z*2.55, u*.05+w*pench+Z*3.35, -u*.45+w*pench*1.7+Z*haut]; X = [x/q_ for x, _ in tronc(S, g(G), g([r*1.25, r, r*.90, r*.80, r*.66, r*.46]), nb=5, tors=.34, racines=1.15*q_, tete='casse', noeuds=2, dent=.80, epingle=3)]
        for _ in range(4): x = X[h.integers(len(X))]; j = h.integers(len(x)//2, len(x)-2); branche(S, g(x[j]), nrm(u*h.uniform(.1, .9)+w*h.normal()+Z*h.uniform(.1, .8)), h.uniform(.030, .052)*q_, h.uniform(.45, 1.1)*q_, h, 1, casse=.3, monte=.03, coude=.8)
        for j in range(4):                                                            # the taut roots it hangs from
            nv, nb, nn = len(S.V), len(S.B), S.n; x = X[h.integers(len(X))]; o = x[np.argmin(np.abs(x[:, 2]-(1.55+.42*j+h.normal()*.08)))]; c = dessus(h.uniform(.40, 1.05), np.arctan2(o[0], o[1])+h.normal()*.45, -.06); m = (o+c)/2+Z*h.uniform(-.16, .02)+w*h.normal()*.07; q = h.uniform(.018, .038); S.brin(g([o-(m-o)*.1, o*.7+m*.3-Z*.03+w*h.normal()*.03, m, c*.7+m*.3-Z*.02+w*h.normal()*.03, c]), g([q*1.7, q*1.1, q*.8, q, q*1.6]), tors=h.normal(), amp=.2, bout='enfoui')
            if k < 2: del S.V[nv:], S.B[nb:]; S.n = nn                                 # on the front trunks the four thick ones took their place, see liens()
        S.troncs = getattr(S, 'troncs', [])+[X]
    for i in range(4):                                                                # thick ones, straight up into the crossing of the trunks
        a = h.random()*6.3; q = h.uniform(.7, 1.2); S.brin(g([(np.cos(a)*.05, np.sin(a)*.05, 1.5), (np.cos(a)*.15, np.sin(a)*.15, 2.05), (np.cos(a+1)*.12, np.sin(a+1)*.12, 2.6), (np.cos(a+2)*.18, np.sin(a+2)*.18, 3.2)]), g(np.array([.055, .036, .034, .05])*q), tors=.6, amp=.2, bout='enfoui')
    for i in range(11):                                                               # roots that come up under it and run away through the water
        a = i*2*np.pi/11+h.normal()*.2; d = np.array([np.cos(a), np.sin(a), 0]); A, B = ramper(h, g(d*h.uniform(.05, .30)-Z*.16), d, h.uniform(.040, .080)*q_, h.uniform(1.9, 3.4)*q_, boucle=h.uniform(0, .30)); S.brin(A, B, tors=h.normal()*.5, bout='pointe', detail=.8)
    S.fini(-.10*q_); S.R[0] = S.R[0]/q_; S.R[3] = S.R[3]*[1, 1]; return S
def grandi(p): return (np.asarray(p, float)-[0, 0, .30])*1.16+[0, 0, .30]                    # as at the end of corps()
def liens(T):
    """The four that hold it: a thick root and two thin ones wound round it. One low and one high on each side."""
    L = []
    for k, (tr, z, th, ph) in enumerate(((0, 1.42, 1.50, -1.92), (1, 1.60, 1.38, 1.95), (0, 2.42, .66, -2.35), (1, 2.62, .58, 2.30))):
        S = Piece(f'Lien{k}', g=60+k, detail=1.25); h = S.h; o = min((x[np.argmin(np.abs(x[:, 2]-z))] for x in T.troncs[tr]), key=lambda p: np.hypot(p[0], p[1])); c = grandi(dessus(th, ph, -.05)); d = nrm(c-o); u = nrm(np.cross(d, Z)); v = np.cross(u, d); m = (o+c)/2-Z*.035+u*h.normal()*.03; q = GRAND; A = [o-d*.10, o*.75+m*.25, m, c*.75+m*.25, c+d*.05]; S.brin(np.array(A)*q, np.array([.105, .066, .054, .064, .100])*q, tors=.9, amp=.22, bout='enfoui', brule=.5)
        X, R = courbe(A, [.105, .066, .054, .064, .100], lambda r: 0*r+.05)
        for j in range(2): a = np.linspace(0, 1, len(X))*h.uniform(4, 6.5)*(1 if j else -1)+j*3.1+h.random(); S.brin((X+(np.cos(a)*R*1.12)[:, None]*u+(np.sin(a)*R*1.12)[:, None]*v)*q, np.linspace(1, .8, len(X))*(.026-.007*j)*q, tors=.5, amp=.15, bout='enfoui', brule=.5)
        S.fini(-9); S.R[0] = S.R[0]/q; S.bouts = o, m, c; L.append(S)
    return L
def rompre(k, S):
    """One of them, torn in its middle: what goes with the heart, what stays on the trunk."""
    o, m, c = S.bouts; av = barrage.NC, barrage.KC; barrage.NC = nrm(c-o); barrage.KC = barrage.NC@m; R = trancher(S.R); barrage.NC, barrage.KC = av; P, F, n = R[0], R[5], trancher.n0; print('LIEN', k, 'casse en', np.round(m[[0, 2, 1]], 2)); out = []
    for piv, garde in ((c, slice(0, n)), (o, slice(n, len(P)))):
        p = P[garde]; e = m-piv; l = np.linalg.norm(e); e = e/l; i0 = garde.start; f = F[(F[:, 0] >= i0) & (F[:, 0] < garde.stop)]-i0; j = np.ones(len(p)); out.append([x[garde] for x in R[:5]]+[f, np.stack([j*piv[0], j*piv[1]], 1), np.stack([j*piv[2], j*(.1+.2*k+.18*(np.arcsin(e[2])/np.pi+.5))], 1), np.stack([np.clip((p-piv)@e/l, 0, 1), j*(np.arctan2(e[1], e[0])+10)], 1)])
    return out
def joindre(L): n = np.cumsum([0]+[len(x[0]) for x in L]); return [np.concatenate([x[i]+(n[j] if i == 5 else 0) for j, x in enumerate(L)]) for i in range(9)]
if __name__ == '__main__':
    quoi = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(); C, T = corps(), troncs(); L = liens(T); cuire([C, T, *L], False); w = C.R[4]; m = w[:, 0] > 1.5; U5 = np.where(m[:, None], w-[2, 0], 0); w[m] = [2, 1]; moities = [rompre(k, S) for k, S in enumerate(L)]
    for S, u5, i in ((C, U5, 0), (T, np.zeros((len(T.R[0]), 2)), 1)): objet(S.nom, joindre([trancher(S.R, u5)]+[x[i] for x in moities]))
    os.makedirs(TR, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=TR+'/coeur.blend')
    if 'fbx' in quoi:
        f = DEPOT+'/Assets/Orc/Modele/Acte1_Coeur.fbx'; bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='Z', axis_up='Y', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, colors_type='SRGB', prioritize_active_color=True, bake_anim=False, path_mode='STRIP')
        b = open(f, 'rb').read()
        for x in {os.path.abspath(TR+'/coeur.blend').encode(), os.path.expanduser('~').encode()}: b = b.replace(x, b'/'+b'_'*(len(x)-1))
        open(f, 'wb').write(b); assert os.path.expanduser('~').encode() not in b; print('FBX', len(b)//1024, 'Ko')
    if 'voir' in quoi:
        sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'MATCAP'; sc.display.shading.show_cavity = True; sc.display.shading.cavity_type = 'BOTH'; sc.display.shading.color_type = 'SINGLE'; cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1000, 1100
        from mathutils import Vector
        for nom, p, v, l in (('face', (0, -5.2, 1.5), (0, 0, 1.75), 38), ('pres', (0, -3.0, 1.25), (0, 0, 1.25), 50), ('cote', (4.2, -3.0, 1.9), (0, 0, 1.75), 38), ('dos', (0, 3.4, 1.4), (0, 0, 1.3), 45)): cam.location = p; cam.rotation_euler = (Vector(v)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = l; sc.render.filepath = f'{TR}/coeur_{nom}.png'; bpy.ops.render.render(write_still=True)
