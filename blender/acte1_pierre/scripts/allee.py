"""The avenue of the guards: the statues of statues.py made light, their pedestals, their halberds, and what broke. Blender 5.2, windowless, after statues.py A, B and C:
  ORC_DEPOT=<worktree> Blender -b --python allee.py -- statues modele cuire fbx       (statues: the three atlases, slow; kept in travail/allee_statues.blend. lumiere: only their light again)
Facing -y like the statues. Unity x, y, z = Blender -x, z, -y."""
import bpy, os, sys, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, ICI+'/../../porte_ramures/scripts'); TR = ICI+'/../travail'; DEPOT = os.path.abspath(os.environ.get('ORC_DEPOT', ICI+'/../../..'))
from champ import *; import jeu, porte
from siege import rocher, pierre_legere, eboulis, bruit
E = 3.65; CAP = 0; FACE = 180                                                                                  # from the size of a man to 6.2 m; the guards face him: their light comes from the other side
FACES = {'A': (('Corps', 13000), ('Tete', 2000), ('Bras', 1300)), 'B': (('Corps', 14000), ('Tete', 2000)), 'C': (('Haut', 8800), ('Bas', 7800), ('Tete', 2000))}
def statues():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for q, l in FACES.items():
        z = np.load(TR+f'/{q}_brut.npz'); L = jeu.atlas('Garde_'+q, [(f'Garde_{q}_{n}', z[n+'_P']*E, z[n+'_Q'], z[n+'_U'], t) for n, t in l], 'Garde_'+q, DEPOT, marge=.003, cage=.055, ao=1.1); jeu.cuire(L, FACE, sol=-.20, ciel=2.5, lune=True)
    bpy.ops.wm.save_as_mainfile(filepath=TR+'/allee_statues.blend')
def lumiere():
    bpy.ops.wm.open_mainfile(filepath=TR+'/allee_statues.blend')
    for q in FACES:
        L = [o for o in bpy.data.objects if o.name.startswith('Garde_'+q)]
        for o in L: o.data.color_attributes['Col'].data.foreach_set('color_srgb', np.tile([.5, 1, .5, 1.], len(o.data.vertices)))
        jeu.cuire(L, FACE, sol=-.20, ciel=2.5, lune=True)
    bpy.ops.wm.save_as_mainfile(filepath=TR+'/allee_statues.blend')
def socle(g):
    """Two metres of pedestal, cut like the stones of the gate. g 1: a corner gone and its slabs moved; g 2: only the foot is left."""
    T = porte.Tas(); h = np.random.default_rng(90+g); z = -.30; porte._id = np.random.default_rng(70+g)
    for l, e, n in ((2.95, .62, 6), (2.62, .24, 6)): porte.bloc(T, (0, 0, z+e/2), (l, l, e), r=.028, n=(4, 4, 1), dos=True, casse=1.3, bosse=.002, tour=.005); z += e-.01
    s = 2.26; hd = 1.10
    for i, dz in enumerate((.56, .54) if g < 2 else (.56,)):
        k = h.uniform(.38, .62)
        for a in (-1, 1):
            for b in (-1, 1):
                if (g == 1 and i == 1 and a > 0 and b > 0) or (g == 2 and (a, b) in ((1, 1), (-1, 1), (1, -1))): continue
                kk = k if (i+(b > 0)) % 2 else 1-k; u = s*(kk if a < 0 else 1-kk); cx = -s/2+u/2 if a < 0 else s/2-u/2; porte.bloc(T, (cx+h.normal()*.008, b*s/4, z+dz/2), (u-.010, s/2-.010, dz-.010), r=.018, n=(3, 3, 2), dos=True, casse=1.3, bosse=.0015, tour=.004)
        z += dz
    porte.bloc(T, (0, 0, 1.0 if g < 2 else .5), (s-.20, s-.20, 1.7 if g < 2 else .7), r=.05, n=(4, 4, 3), dos=True, casse=2., bosse=.03); T.C[-1][:, :2] *= .72
    if g < 2:
        for l, e, q in ((2.42, .16, 1.6), (2.66, .24, 2.8)): porte.bloc(T, (0, 0, z+e/2), (l, l, e), r=.028, n=(5, 5, 1), dos=True, casse=q*.6, bosse=.002, tour=.005); z += e-.01
    print('socle', g, 'haut', round(z, 2), 'triangles', sum(2 if len(f) == 4 and len(set(f)) == 4 else 1 for F in T.F for f in F)); return T
def pierres(nom, T): P = np.concatenate(T.P); return jeu.objet(nom, P, np.concatenate(T.F), C=np.concatenate(T.C)*[1, 1, 1, 0]+[0, 0, 0, 1], U=np.tile([1., 0], (len(P), 1)))
def hallebarde(L, casse=False):
    """Ten metres of stone pole, its iron carved with it: a long leaf, a crescent, a hook. Stands on its butt."""
    g = Grille((-1.0, -.24, -.05), (1.0, .24, L+.05), .019); X, Y, Z = g.X, g.Y, g.Z; r = np.sqrt(X**2+Y**2); z0 = L-2.35; hampe = np.maximum(r-.095-.012*np.cos(np.arctan2(Y, X)*6), np.maximum(-Z, Z-z0-.6))
    for z in (.10, 2.6, 5.2, z0-.75, z0-.05, z0+.50): hampe = np.minimum(hampe, np.maximum(r-.135-.02*(z > z0-.2), np.abs(Z-z)-.05))
    if not casse:
        t = (Z-z0-.45)/1.9; w = .24*np.sin(np.clip(t, 0, 1)**.62*np.pi)**.8+.02; feuille = np.maximum((np.abs(X)-w)*.8, np.maximum((np.abs(Y)-.075*(1-np.abs(X)/np.maximum(w, .02))-.018)*.8, np.maximum(z0+.4-Z, Z-L)))
        q = np.sqrt((X-.02)**2+(Z-z0-.18)**2); lune = np.maximum(np.maximum(np.sqrt((X-.16)**2+(Z-z0-.20)**2)-.66, .52-np.sqrt((X+.16)**2+(Z-z0-.28)**2)), np.maximum(.06-X, np.abs(Y)-.055+.045*pas(.35, .8, X))); croc = np.maximum(np.maximum(np.abs(Z-z0-.22+.35*(X+.1)**2)-.13*np.clip(1+X/.72, 0, 1)-.01, X), np.maximum(-.72-X, np.abs(Y)-.045)); ecu = np.maximum(np.abs(X)-.20, np.maximum(np.abs(Z-z0-.20)-.24, np.abs(Y)-.09)); hampe = doux(hampe, np.minimum(np.minimum(feuille, lune), np.minimum(croc, ecu)), .02)
    d = hampe; c = np.clip(g.flou(d, .04)-d, 0, 1); d = d+c*pas(-.1, .5, g.bruit(.35, 5, 3))*1.2+.008*g.bruit(.16, 6, 2)
    if casse: d = np.maximum(d, Z-L*.62-.18*g.bruit(.12, 8, 2)-X*.6)
    P, Q = g.maille(d); return P, Q, np.clip(.5+g.lire(g.flou(d, .04)-d, P)*22, 0, 1)
def trainee():
    """Something was dragged from its pedestal towards the gate: two flat scrapes, 2 cm high at most, streaks of crushed stone with fresh earth between them, and the paving they broke pushed out along their edges. Runs from y 0 to -19, thinner and thinner. uv.y 1: earth."""
    n, m, L = 200, 84, 19.; y = np.linspace(.3, -L, n); w = np.linspace(-1.35, 1.35, m); S, W = np.meshgrid(y, w, indexing='ij'); p = np.stack([W, S, 0*W], -1).reshape(-1, 3); f = lambda ex, ey, g: bruit(p*[ex, ey, 1], 1, g).reshape(n, m)*.5; axe = lambda s: .30*np.sin(s*.36)+.08*np.sin(s*1.1+1); t = np.clip(-S/L, 0, 1)
    q = W+.16*f(1.2, .5, 1); voie = np.maximum(1-((q+.62)/.40)**4, 1-((q-.60)/.46)**4); k = .9*np.clip(voie, -1.6, 1)-.02-1.35*t**1.4+2.3*f(10, .34, 2)+1.5*f(1.5, .8, 3)+.8*f(6, 4, 4); z = np.clip(.013*k, -.03, .020); P = np.stack([W+axe(S), S, z], -1).reshape(-1, 3); terre = pas(-.12, .10, f(6.5, .22, 5)+.25*f(4, 3, 6)+.10*(voie < .5)); C = np.stack([.5-.34*terre+.35*(1-terre)*pas(-.1, .3, f(11, .3, 7)), np.ones((n, m)), .35+.3*f(2, .3, 8), np.ones((n, m))], -1).reshape(-1, 4)
    i = np.arange(n*m).reshape(n, m); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); F = F[(z.reshape(-1)[F] > .001).any(1)]; u = np.unique(F); r = -np.ones(len(P), int); r[u] = np.arange(len(u)); V, G, K, U = [P[u]], r[F].tolist(), [C[u]], [np.stack([np.ones(len(u)), terre.reshape(-1)[u]], 1)]; N = len(u); h = np.random.default_rng(12)
    def eclat():        # a shard of paving: flat top, broken outline, worn rim
        j = h.integers(5, 8); a = (np.arange(j)+h.uniform(-.28, .28, j))/j*2*np.pi; c = np.stack([np.cos(a), np.sin(a)], 1)*h.uniform(.75, 1.15, (j, 1))*[h.uniform(.17, .36), h.uniform(.13, .24)]; e = h.uniform(.10, .15); Q = np.concatenate([np.c_[c*g, np.full(j, z)] for g, z in ((1.04, -e), (1., -.020), (.90, 0))]); o = (np.arange(j)+1) % j
        return Q, [[l*j+i_, l*j+o[i_], (l+1)*j+o[i_], (l+1)*j+i_] for l in (0, 1) for i_ in range(j)]+[[2*j+i_ for i_ in range(j)]]
    for c in (-1, 1):
        s = -.2
        while s > -14.5:
            s -= h.uniform(.05, .32)+(h.random() < .14)*1.0
            if h.random() < .05-s/19: continue
            Q, D = eclat(); e = h.uniform(.55, 1.75)*(1+s/36); Q = Q*e@(rot(1, -c*h.uniform(4, 24))@rot(0, h.normal()*8)@rot(2, h.uniform(0, 360))).T; Q = Q+[c*(1.08+h.exponential(.30))+axe(s), s, h.uniform(.04, .12)-Q[:, 2].max()]; V.append(Q); G += [[v+N for v in f] for f in D]; N += len(Q); K.append(np.tile([.5, 1, h.uniform(.1, .6), 1.], (len(Q), 1))); U.append(np.tile([1., h.uniform(0, .35)], (len(Q), 1)))
    return np.concatenate(V), G, np.concatenate(K), np.concatenate(U)
def main_ouverte():
    """The hand of the source body, torn off at the wrist."""
    from statues import corps; V, F, W = corps(); g = Grille((.31, -.19, .69), (.45, .02, .90), .003); d = g.de(V, F, 12); a, b = A(.375, -.055, .845), A(.42, -.10, .72); d = np.maximum(d-.0035, -(g.plan(a, b-a)+.02+.006*g.bruit(.02, 3, 2))); d = d+.0012*g.bruit(.012, 4, 2); P, Q = g.maille(d); u = np.clip(.5+g.lire(g.flou(d, .008)-d, P)*90, 0, 1); P = (P-(a+b)/2)@rot(0, 78).T@rot(1, 25).T*E*1.25; P[:, 2] -= P[:, 2].min()+.10; return P, Q, u
def dalle(g, t, tris): P, Q, u, _ = rocher(t, g); return P, Q, u, tris
def modele():
    bpy.ops.wm.open_mainfile(filepath=TR+'/allee_statues.blend'); [pierres('Socle_'+'ABC'[g], socle(g)) for g in range(3)]
    P, Q, u = hallebarde(10.2); pierre_legere('Hallebarde_A', P, Q, u, 1900, .55); fer = P[Q].mean(1)[:, 2] > 7.45; k = np.unique(Q[fer]); r = -np.ones(len(P), int); r[k] = np.arange(len(k)); tip = (P[k]-[0, 0, 7.45], r[Q[fer]], u[k]); P, Q, u = hallebarde(10.2, True); pierre_legere('Hallebarde_B', P, Q, u, 800, .5); pierre_legere('Hallebarde_Fer', *tip, 1500, .55)
    P, F, C, U = trainee(); jeu.objet('Trainee', P, F, C=C, U=U)
    for i, (t, n) in enumerate((((.62, .48, .30), 520), ((.95, .70, .16), 520), ((.55, .75, .13), 380), ((.34, .28, .20), 220), ((1.05, .85, .55), 800))): pierre_legere('Gravat_'+'ABCDE'[i], *dalle(120+i, t, n)[:3], n)
    # kit that announces the avenue: light, no texture of their own
    pierre_legere('Semis_Main', *main_ouverte(), 620, .45); z = np.load(TR+'/B_brut.npz'); P = z['Tete_P']*E; P = P-P.mean(0); P = P@rot(0, 100).T@rot(2, 30).T; P[:, 2] -= P[:, 2].min()+.22; pierre_legere('Semis_Tete', P, z['Tete_Q'], z['Tete_U'], 760, .6); pierre_legere('Semis_Fer', (tip[0]-[0, 0, 1.2])@rot(1, 84).T+[0, 0, .10], tip[1], tip[2], 460, .5)
    T = porte.Tas(); porte._id = np.random.default_rng(77); R = rot(0, 24)@rot(1, -17); [porte.bloc(T, R@A(*c)+A(0, 0, .18), t, r=.05, n=(3, 3, 2), dos=True, casse=3, R=R) for c, t in (((0, 0, .15), (1.05, .85, .52)), ((.04, .02, .52), (1.22, 1.0, .22)))]; o = pierres('Semis_Coin', T); o.data.uv_layers['UV'].data.foreach_set('uv', np.tile([.45, .5], len(o.data.loops)))        # dirty with earth and half out of the moon: its broken face was a white patch
    for n, g, t, r, k in (('A', 140, (.62, .50, .19), (6, -9), 260), ('B', 141, (.46, .60, .17), (-10, 6), 240)): P, Q, u, _ = dalle(g, t, 0); P = P@(rot(0, r[0])@rot(1, r[1])).T; P[:, 2] += .15-P[:, 2].max(); pierre_legere('Semis_Dalle_'+n, P, Q, u*.62, k, .08)        # thick, broken, tilted, only its top out of the ash; dark
    bpy.ops.wm.save_as_mainfile(filepath=TR+'/allee.blend')
def cuire():
    bpy.ops.wm.open_mainfile(filepath=TR+'/allee.blend')
    for o in bpy.data.objects:
        if not o.name.startswith('Garde'): jeu.cuire([o], CAP, sol=None if o.name.startswith('Hallebarde') else -.02, ciel=1.5)
    bpy.ops.wm.save_as_mainfile(filepath=TR+'/allee.blend')
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for n, f in (('statues', statues), ('lumiere', lumiere), ('modele', modele), ('cuire', cuire)):
        if n in a: f()
    if 'fbx' in a: bpy.ops.wm.open_mainfile(filepath=TR+'/allee.blend'); jeu.fbx(DEPOT+'/Assets/Orc/Modele/Acte1_Allee.fbx', TR+'/allee.blend')
