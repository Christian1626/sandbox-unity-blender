"""Kits de passage : petites pieces des deux lieux, semees par Acte1 entre un lieu et le suivant. Blender -b --python semis.py -- [fbx]
Each piece at its own origin, on the floor, seen from any side: only the sky is baked, not the lights. Under 3000 triangles each."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ossuaire as o; from outils import *; from riviere_formes import bois_tombe; from riviere import crane_petit
def pose(S, R, xz=(0, 0), e=1., enf=.06, q=.10): b = (S.tout()*e@R.T)[:, 2]; return dict(R=R, o=(*xz, -np.quantile(b, q)-enf), e=e)
def pieces(h):
    A, B = {}, {}; tour = lambda: rot(2, h.uniform(0, 6.3))
    def ajoute(T, S, R=None, xz=(0, 0), e=1., enf=.06, q=.10, **k): T.poser(S, **pose(S, tour()@(rot(0, h.normal()*.12)@rot(1, h.normal()*.12)) if R is None else R, xz, e, enf, q), id=h.random(), **k)
    T = Tas(); [ajoute(T, o.eclat(h, h.uniform(.3, 1.1), h.uniform(.07, .15)), xz=h.normal(size=2)*.75, enf=.03) for _ in range(9)]; A['Eclats'] = T, 0
    T = Tas(); P, F = o.vertebre(h, True); P, F = P, F; S = Tas(); plusSDF(S, P, F, 3, .5, .6); ajoute(T, S, rot(1, 1.15)@rot(0, .3), e=.62, enf=.30); A['Vertebre'] = T, 1.0
    T = Tas(); [ajoute(T, o.os_long(h, l, r), tour()@rot(0, .04), xz=p, enf=r*.9) for l, r, p in ((2.3, .17, (0, 0)), (1.5, .12, (.7, .5)), (1.1, .10, (-.6, .4)))]; ajoute(T, o.eclat(h, .8, .12), xz=(.2, -.7)); A['Os_longs'] = T, 0
    T = Tas(); S, _ = o.cote('b', 0, 1, 7.5, h, casse=.62, gros=.62, x0=0, bas=1); c = S.tout().mean(0); S.P = [p-c for p in S.P]; ajoute(T, S, rot(2, .6)@rot(1, .03)@rot(0, 1.53), e=.72, enf=.20, q=.30, age=.2);          # fallen, one end in the earth: upright it looked planted by hand
    ajoute(T, o.eclat(h, .9, .14), xz=(1.1, .3)); A['Cote_cassee'] = T, .75
    T = Tas(); S = o.petite_cote(h, 3.6, .19); T.poser(S, rot(2, .4)@rot(0, 1.05)@rot(1, -.12), (-1.6, -.7, -.30), 1., age=.2); S = o.petite_cote(h, 2.7, .15); T.poser(S, rot(2, 1.3)@rot(0, -1.15)@rot(1, .10), (.3, -.4, -.22), 1., age=.2); ajoute(T, o.eclat(h, .6, .1), xz=(-.6, .6)); A['Cotes_enfouies'] = T, .45
    T = Tas(); P, F = o.vertebre(h, False); S = Tas(); plusSDF(S, P, F, 3, .5, .7); ajoute(T, S, rot(2, .7)@rot(1, .5), e=.95, enf=.75); A['Vertebre_dressee'] = T, 1.3
    for i, (f, e) in enumerate(((0, 1.5), (2, 1.9), (3, 1.2))): T = Tas(); ajoute(T, bois_tombe(h, f, 1), rot(0, .05)@rot(1, .15), e=e, enf=.05, q=.2); B[f'Bois_{i}'] = T, 0
    for i, n in enumerate((4, 7)): T = Tas(); [ajoute(T, bois_tombe(h, h.integers(6), 1), rot(2, h.uniform(0, 6.3))@rot(0, h.normal()*.25)@rot(1, h.normal()*.6), h.normal(size=2)*.35, h.uniform(1., 1.7), .05, .25-.03*j) for j in range(n)]; B[f'Fouillis_{i}'] = T, (.0, .9)[i]
    T = Tas(); ajoute(T, bois_tombe(h, 5, 1), rot(1, .3), e=1.6); [ajoute(T, o.eclat(h, h.uniform(.25, .6), .06), xz=h.normal(size=2)*.6, enf=.02) for _ in range(4)]; B['Bois_casse'] = T, 0
    T = Tas(); S = crane_petit(h); d = np.array([.045, -.035, .16]); [S.poser(bois_tombe(h, i, 0), rot(2, -s*.9)@rot(0, 1.0), d*[s, 1, 1], .85) for s, i in ((1, 0), (-1, 4))]; T.poser(S, rot(2, .5)@rot(1, 1.0), (0, 0, .30), 1.05); B['Crane'] = T, .35
    return A, B
def modele():
    purger(); h = np.random.default_rng(31); A, B = pieces(h); J = {}; k = 0
    for nom, L, mats in (('Ossuaire', A, ('Os', 'Terre', 'Peau', 'Bloc')), ('Riviere', B, ('Bois', 'Terre', 'Bloc'))):
        J[nom] = {n: r for n, (_, r) in L.items()}
        for n, (T, r) in L.items():
            if nom == 'Ossuaire' and n in ('Vertebre', 'Vertebre_dressee'): pass
            ob = objet(f'{nom}__{n}', T, mats, Matrix.Translation((k*9., 0, 0))); k += 1
    ob = [x for x in bpy.data.objects if x.get('coins')]; cuire(ob, (0, 0, 1), (0, 0, 1), portee=2.)
    for x in ob:                                                                          # turned any way: the two lights follow the sky
        c = x.data.color_attributes['Col']; C = np.empty(4*len(x.data.vertices)); c.data.foreach_get('color', C); C = C.reshape(-1, 4); C[:, 3] = np.clip(C[:, 1]*1.2, 0, 1); c.data.foreach_set('color', C.ravel()); d = x.data.uv_layers['UV2'].data; W = np.empty(2*len(d)); d.foreach_get('uv', W); W[0::2] = 1; d.foreach_set('uv', W)
    [donnees('Semis_'+n, pieces=list(L), rayons=[float(v) for v in L.values()]) for n, L in J.items()]; bpy.ops.wm.save_as_mainfile(filepath=TR+'/semis.blend')
def exporter():
    for nom in ('Ossuaire', 'Riviere'):
        bpy.ops.wm.open_mainfile(filepath=TR+'/semis.blend'); L = [x for x in bpy.data.objects if x.name.startswith(nom+'__')]
        for x in L: x.location = (0, 0, 0); x.name = x.name.split('__')[1]
        bpy.context.view_layer.update(); fbx('Semis_'+nom, L)
if __name__ == '__main__':
    quoi = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if 'fbx' not in quoi or 'modele' in quoi: modele()
    if 'fbx' in quoi: exporter()
