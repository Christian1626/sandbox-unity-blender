"""The avenue of the guards: the statues of statues.py made light, their pedestals, their halberds, and what broke. Blender 5.2, windowless, after statues.py A, B and C:
  ORC_DEPOT=<worktree> Blender -b --python allee.py -- statues modele cuire fbx       (statues: the three atlases, slow; kept in travail/allee_statues.blend)
Facing -y like the statues. Unity x, y, z = Blender -x, z, -y."""
import bpy, os, sys, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, ICI+'/../../porte_ramures/scripts'); TR = ICI+'/../travail'; DEPOT = os.path.abspath(os.environ.get('ORC_DEPOT', ICI+'/../../..'))
from champ import *; import jeu, porte
from siege import rocher, pierre_legere, eboulis, bruit
E = 3.65; CAP = 0                                                                                  # from the size of a man to 6.2 m
FACES = {'A': (('Corps', 13000), ('Tete', 2000), ('Bras', 1300)), 'B': (('Corps', 14000), ('Tete', 2000)), 'C': (('Haut', 8800), ('Bas', 7800), ('Tete', 2000))}
def statues():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for q, l in FACES.items():
        z = np.load(TR+f'/{q}_brut.npz'); L = jeu.atlas('Garde_'+q, [(f'Garde_{q}_{n}', z[n+'_P']*E, z[n+'_Q'], z[n+'_U'], t) for n, t in l], 'Garde_'+q, DEPOT, marge=.003, cage=.055, ao=1.1); jeu.cuire(L, CAP, sol=-.20, ciel=2.5, lune=True)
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
    """Something was dragged from its pedestal towards the gate: four furrows, their banks of fresh earth, slabs pushed aside. Runs from y 0 to -13. uv.y 1: earth."""
    n, m = 190, 46; y = np.linspace(.4, -13.4, n); w = np.linspace(-1.75, 1.75, m); S, W = np.meshgrid(y, w, indexing='ij'); P0 = np.stack([W, S, 0*W], -1).reshape(-1, 3); b, c = bruit(P0, 1.3, 1).reshape(n, m), bruit(P0, 4.5, 2).reshape(n, m); ax = .34*np.sin(S*.42)+.10*np.sin(S*1.1+1); q = W+.10*b; z = np.full((n, m), -.05); fin = pas(-13.2, -9.5, S)*pas(.4, -.4, S)
    for o, l in ((-.92, .13), (-.33, .18), (.30, .16), (.88, .12)): u = np.abs(q-o); z = np.maximum(z, (.17*np.exp(-((u-l*1.75)/.115)**2)+.03*c)*fin*(1+.5*b)-.02-.03*(u > .42)); z = np.where(u < l, np.minimum(z, .012+.03*np.abs(c)), z)
    z = z*pas(1.75, 1.45, np.abs(W))-.06*pas(1.35, 1.75, np.abs(W))-.05*(1-fin); P = np.stack([W+ax, S, z], -1).reshape(-1, 3); i = np.arange(n*m).reshape(n, m); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1); F = F[(np.stack([z[:-1, :-1], z[:-1, 1:], z[1:, 1:], z[1:, :-1]], -1) > .0).any(-1)]; a, b_, c_ = P[F[0, 0]], P[F[0, 1]], P[F[0, 2]]; F = F if np.cross(b_-a, c_-a)[2] > 0 else F[:, ::-1]; k = np.unique(F); r = -np.ones(len(P), int); r[k] = np.arange(len(k)); P = P[k]; N = len(P)
    return P, r[F], np.stack([np.clip(.45+2.*P[:, 2], 0, 1), np.clip(.35+6*np.maximum(P[:, 2], 0), 0, 1), np.full(N, .5), np.ones(N)], 1), np.tile([1., 1.], (N, 1))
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
    T = porte.Tas(); porte._id = np.random.default_rng(77); R = rot(0, 24)@rot(1, -17); [porte.bloc(T, R@A(*c)+A(0, 0, .18), t, r=.05, n=(3, 3, 2), dos=True, casse=3, R=R) for c, t in (((0, 0, .15), (1.05, .85, .52)), ((.04, .02, .52), (1.22, 1.0, .22)))]; pierres('Semis_Coin', T)
    for n, g, t, r, k in (('A', 140, (.62, .50, .19), (6, -9), 260), ('B', 141, (.46, .60, .17), (-10, 6), 240)): P, Q, u, _ = dalle(g, t, 0); P = P@(rot(0, r[0])@rot(1, r[1])).T; P[:, 2] += .15-P[:, 2].max(); pierre_legere('Semis_Dalle_'+n, P, Q, u*.62, k, .08)        # thick, broken, tilted, only its top out of the ash; dark
    bpy.ops.wm.save_as_mainfile(filepath=TR+'/allee.blend')
def cuire():
    bpy.ops.wm.open_mainfile(filepath=TR+'/allee.blend')
    for o in bpy.data.objects:
        if not o.name.startswith('Garde'): jeu.cuire([o], CAP, sol=None if o.name.startswith('Hallebarde') else -.02, ciel=1.5)
    bpy.ops.wm.save_as_mainfile(filepath=TR+'/allee.blend')
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for n, f in (('statues', statues), ('modele', modele), ('cuire', cuire)):
        if n in a: f()
    if 'fbx' in a: bpy.ops.wm.open_mainfile(filepath=TR+'/allee.blend'); jeu.fbx(DEPOT+'/Assets/Orc/Modele/Acte1_Allee.fbx', TR+'/allee.blend')
