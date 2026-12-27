"""voir.py -- <views, comma separated> <output prefix> [samples] [scale] [final] : the model in the poses and frames of the mock-up; `final` shows the game mesh of <Nom>.blend with its baked textures. Then commun/planche.py lays them side by side."""
import bpy, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modele as M, rig as G, apercu as A; from squelette import *
a = sys.argv[sys.argv.index('--') + 1:]; A.neuf(); o = M.construire(); G.squelette(); r = armature(o, G.OS, 'Os')
if a[4:] == ['final']:
    bpy.data.objects.remove(o); bpy.data.objects.remove(r)
    with bpy.data.libraries.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', M.NOM + '.blend')) as (s, d): d.objects = [M.NOM + '_Corps', M.NOM + '_Os']
    [bpy.context.scene.collection.objects.link(x) for x in d.objects]; r = d.objects[1]; r.animation_data_clear()
r.hide_render = True; S = bpy.context.scene; spp = int(a[2]) if len(a) > 2 else 40; k = float(a[3]) if len(a) > 3 else 1.
def pose(P, f):
    P = dict(P); q = P.pop('queue', None); C = Chaines(G.chaines(), G.OS)
    for i in range(50): p = C.pas(G.poser(P), V(), 1 / 30, {'queue1': q} if q else {})
    ecrire(r, G.OS, p, f); print('POSE', {n: round(x, 3) for n, x in G.poser.reste.items() if x > .001}); return p
P1, P2 = pose({**G.PROFIL, 'gueule': 1.}, 1), pose(G.TROIS, 2)
D = lambda az, el, d: V((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))) * d
# name: frame, side of the light, camera, size of the crop of the mock-up
VUES = dict(profil=(1, 1, dict(p=V((8, .297, .60)), but=V((0, .297, .60)), largeur=2.56), (1562, 814)), trois=(2, -1, dict(p=V((.0, -.02, .60)) + D(-50, 9, 1.95), but=V((.0, -.02, .60)), focale=32), (1396, 1320)),
    tete=(1, -1, None, (1300, 1326)), tete_p=(1, 1, dict(p=V((8, -.72, .74)), but=V((0, -.72, .74)), largeur=.72), (1000, 1000)), corps=(1, 1, dict(p=V((8, .10, .78)), but=V((0, .10, .78)), largeur=.95), (1400, 1050)), arriere=(1, 1, dict(p=V((8, .62, .42)), but=V((0, .62, .42)), largeur=1.05), (1440, 1260)), main=(2, -1, dict(p=V((-.15, -.36, .28)) + D(-43, 7, 2.4), but=V((-.15, -.36, .28)), focale=110), (1280, 1560)),
    face=(1, 1, dict(p=V((.0, -5, 1.0)), but=V((0, 0, .60)), focale=95), (900, 1000)), dessus=(1, 1, dict(p=V((0, .2, 7)), but=V((0, .201, 0)), largeur=2.7), (1000, 1400)), jeu=(1, 1, dict(p=V((1.6, -5.4, 2.3)), but=V((0, 0, .60)), focale=70), (1200, 1000)), dos=(2, -1, dict(p=V((-2.2, 2.9, 1.9)), but=V((0, .1, .65)), focale=62), (1200, 1000)))
A.decor(1); soleils = [x for x in S.objects if x.type == 'LIGHT']; pos = [x.matrix_world.copy() for x in soleils]
for v in a[0].split(','):
    f, cote, cam, (w, h) = VUES[v]; S.frame_set(f); p = P1 if f == 1 else P2; t = p['tete']; loc = lambda q: t[0] + t[1] @ (M.TETE @ V(q) - J_)
    J_ = M.J['tete']
    if v == 'tete': c = loc((0, -.10, .02)); n = (t[1] @ M.TETE.to_3x3()) @ V((-.86, -.50, .16)); cam = dict(p=c + n.normalized() * 2.2, but=c, focale=118)
    for x, l in zip(soleils, (V((2.2, -2.4, 3.6)), V((-3, 1.6, 2.4)), V((3, -.6, .5)))): q = V((l.x * cote, l.y, l.z)); x.location = q; x.rotation_euler = (-q).to_track_quat('-Z', 'Y').to_euler()
    eux = [(loc((s * .105, -.125, .02)), .012) for s in (-1, 1)] + [(p['coeur'][0], 1.6), (p['coeur'][0] + V((0, -.12, -.03)), .8)]; L = [A.lampe('POINT', q, q + V((0, 0, 1)), e, (.10, .95, .78), .02) for q, e in eux]
    if 'sol' in S.objects: S.objects['sol'].hide_render = v in ('tete', 'dessus')
    A.camera(**cam); A.rendre(f'{a[1]}_{v}.png', int(w * k), int(h * k), spp); [bpy.data.objects.remove(x) for x in L]
