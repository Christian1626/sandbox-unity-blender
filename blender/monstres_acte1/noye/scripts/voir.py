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
    C = Chaines(G.chaines(), G.OS)
    for i in range(60): p = C.pas(G.poser(P), V(), 1 / 30)
    ecrire(r, G.OS, p, f); print('POSE', {n: round(x, 3) for n, x in G.poser.reste.items() if x > .001}); return p
P1, P2, P3 = pose(G.PROFIL, 1), pose(G.TROIS, 2), pose({}, 3)
D = lambda az, el, d: V((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))) * d
# name: pose, side of the light, camera, size of the crop of the mock-up; crops of m2-noye.png: trois 60,0,880,1000  profil 820,20,1380,520  tete 935,530,1460,1000  main 60,560,320,920
VUES = dict(profil=(1, -1, dict(p=V((-9, -.28, 1.373)), but=V((0, -.28, 1.373)), largeur=3.32), (1344, 1200)), trois=(2, -1, dict(p=V((.05, -.05, 1.36)) + D(-34, 3, 6.2), but=V((.05, -.05, 1.44)), focale=64), (1312, 1600)),
    tete=(1, -1, None, (1312, 1175)), main=(2, -1, None, (1040, 1440)), pied=(2, -1, dict(p=V((0, -.1, .55)) + D(-34, 5, 5), but=V((0, -.1, .50)), focale=78), (1408, 968)), buste=(2, -1, dict(p=V((0, -.35, 1.9)) + D(-34, 2, 5), but=V((0, -.35, 1.95)), focale=95), (1200, 1320)),
    face=(3, 1, dict(p=V((.0, -9, 1.6)), but=V((0, 0, 1.40)), focale=100), (1100, 1200)), dos=(3, 1, dict(p=V((2.6, 6, 2.6)), but=V((0, -.2, 1.35)), focale=66), (1000, 1200)), dessus=(3, 1, dict(p=V((0, -.2, 9)), but=V((0, -.201, 0)), largeur=2.6), (1000, 1000)), cote=(3, 1, dict(p=V((9, -.28, 1.373)), but=V((0, -.28, 1.373)), largeur=3.32), (1344, 1200)))
A.decor(1); soleils = [x for x in S.objects if x.type == 'LIGHT']
for v in a[0].split(','):
    f, cote, cam, (w, h) = VUES[v]; S.frame_set(f); p = (P1, P2, P3)[f - 1]; t = p['tete']; loc = lambda q: t[0] + t[1] @ (M.TETE @ V(q) - M.J['tete'])
    if v == 'tete': c = loc((0, -.20, .03)); n = (t[1] @ M.TETE.to_3x3()) @ V((-.82, -.46, .34)); cam = dict(p=c + n.normalized() * 3.2 + V((0, 0, .1)), but=c + V((-.05, .12, .03)), focale=122)
    if v == 'main': c = p['main_R'][0]; cam = dict(p=c + D(-34, 3, 4), but=c + V((-.02, -.02, -.40)), focale=112)
    for x, l in zip(soleils, (V((2.2, -2.4, 3.6)), V((-3, 1.6, 2.4)), V((3, -.6, .5)))): q = V((l.x * cote, l.y, l.z)); x.location = q; x.rotation_euler = (-q).to_track_quat('-Z', 'Y').to_euler()
    eux = [(p['oeil_' + c][0] + p['oeil_' + c][1] @ (G.OS['oeil_' + c][2] - G.OS['oeil_' + c][1]) * 1.1, .02) for c in 'LR'] + [(p['coeur'][0] + V((0, -.03, 0)), 5.)]; L = [A.lampe('POINT', q, q + V((0, 0, 1)), e, (.10, .95, .78), .03) for q, e in eux]
    if 'sol' in S.objects: S.objects['sol'].hide_render = v in ('tete', 'dessus')
    A.camera(**cam); A.rendre(f'{a[1]}_{v}.png', int(w * k), int(h * k), spp); [bpy.data.objects.remove(x) for x in L]
