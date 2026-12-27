"""voir.py -- <views, comma separated> <output prefix> [samples] [scale] [final|gris] : the model in the poses and frames of the mock-up; `final` shows the game mesh of <Nom>.blend with its baked textures, `gris` plain clay. Then commun/planche.py lays them side by side."""
import bpy, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modele as M, rig as G, apercu as A; from squelette import *
a = sys.argv[sys.argv.index('--') + 1:]; A.neuf(); o = M.construire(); G.squelette(); r = armature(o, G.OS, 'Os')
if a[4:] == ['final']:
    bpy.data.objects.remove(o); bpy.data.objects.remove(r)
    with bpy.data.libraries.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', M.NOM + '.blend')) as (s, d): d.objects = [M.NOM + '_Corps', M.NOM + '_Os']
    [bpy.context.scene.collection.objects.link(x) for x in d.objects]; r = d.objects[1]; r.animation_data_clear()
if a[4:] == ['gris']: m = bpy.data.materials.new('gris'); [o.data.materials.pop() for _ in list(o.data.materials)]; o.data.materials.append(m); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.25, .25, .26, 1)
r.hide_render = True; S = bpy.context.scene; spp = int(a[2]) if len(a) > 2 else 40; k = float(a[3]) if len(a) > 3 else 1.
def pose(P, f):
    C = Chaines(G.chaines(), G.OS, G.durs)
    for i in range(70): p = C.pas(G.poser(P), V(), 1 / 30)
    ecrire(r, G.OS, p, f); print('POSE', {n: round(x, 3) for n, x in G.poser.reste.items() if x > .001}, 'poignets', {c: round(x) for c, x in G.poser.poignet.items()}, 'coudes', {c: round(x) for c, x in G.poser.coude.items()}); return p
P = {1: pose(G.PROFIL, 1), 2: pose(G.TROIS, 2), 3: pose({}, 3)}
if '--garde' in sys.argv: pass
D = lambda az, el, d: V((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))) * d
# name: pose, side of the light, camera, size; crops of m3-vaincu.png: trois 10,30,910,1000  profil 905,20,1490,570  buste 980,575,1440,1010  bouclier 530,90,910,740  torse 240,30,640,500
VUES = dict(trois=(2, -1, dict(p=V((0, -.1, 1.15)) + D(-32, 2, 6.5), but=V((0, -.1, 1.235)), focale=89.5), (1350, 1455)), profil=(1, -1, dict(p=V((-9, -.325, 1.235)), but=V((0, -.325, 1.235)), largeur=2.83), (1404, 1320)),
    buste=(2, -1, None, (1380, 1305)), oeil=(2, -1, None, (1300, 1000)), bouclier=(2, -1, dict(p=V((0, -.1, 1.15)) + D(-32, 2, 6.5), but=V((.42, -.45, 1.42)), focale=134), (1026, 1755)), torse=(2, -1, dict(p=V((0, -.1, 1.15)) + D(-32, 2, 6.5), but=V((-.06, -.1, 1.88)), focale=184), (1200, 1410)),
    main=(2, -1, None, (1200, 1200)), pied=(2, -1, dict(p=V((0, -.1, .55)) + D(-32, 4, 6.5), but=V((0, -.2, .42)), focale=120), (1500, 1000)), face=(3, 1, dict(p=V((0, -9, 1.5)), but=V((0, 0, 1.22)), focale=110), (1200, 1300)), dos=(3, 1, dict(p=V((2.6, 6, 2.6)), but=V((0, -.2, 1.2)), focale=80), (1100, 1200)), dessus=(3, 1, dict(p=V((0, -.2, 9)), but=V((0, -.201, 0)), largeur=2.6), (1000, 1000)),
    droite=(3, -1, dict(p=V((-9, -.3, 1.235)), but=V((0, -.3, 1.235)), largeur=2.83), (1404, 1320)), gauche=(3, 1, dict(p=V((9, -.3, 1.235)), but=V((0, -.3, 1.235)), largeur=2.83), (1404, 1320)), envers=(2, 1, dict(p=V((1.5, 2.6, 1.9)), but=V((.35, -.3, 1.3)), focale=70), (1200, 1200)))
A.decor(1); A.lampe('SUN', (0, 0, 1), (0, 0, 0), 2., (.45, .70, 1), .05); soleils = [x for x in S.objects if x.type == 'LIGHT']
for v in a[0].split(','):
    f, cote, cam, (w, h) = VUES[v]; S.frame_set(f); p = P[f]; t = p['tete']; loc = lambda q: t[0] + t[1] @ (M.TETE @ V(q) - M.J['tete']); o3 = t[1] @ M.TETE.to_3x3()
    if v == 'buste': c = loc((0, 0, -.02)); n = o3 @ V((-.62, -.78, .08)); cam = dict(p=c + n.normalized() * 4., but=c + V((.03, 0, .010)), focale=36 * 4 / .667)
    if v == 'oeil': c = loc((-M.OEIL.x, M.OEIL.y, M.OEIL.z)); n = o3 @ V((-.62, -.78, .06)); cam = dict(p=c + n.normalized() * 3.2, but=c, focale=380)
    if v == 'main': c = p['lance'][0]; cam = dict(p=c + D(-32, 3, 4), but=c + V((0, 0, .02)), focale=260)
    for x, l in zip(soleils, (V((2.2, -2.4, 3.6)), V((-3, 1.6, 2.4)), V((3, -.6, .5)), V((2.6, 3., 1.4)))): q = V((l.x * cote, l.y, l.z)); x.location = q; x.rotation_euler = (-q).to_track_quat('-Z', 'Y').to_euler()
    L = [A.lampe('POINT', q, q + V((0, 0, 1)), e, (.10, .95, .78), .03) for q, e in ((p['coeur'][0] + p['coeur'][1] @ V((-.02, -.115, .0)), .9),)]
    if 'sol' in S.objects: S.objects['sol'].hide_render = v in ('buste', 'oeil', 'dessus')
    A.camera(**cam); A.rendre(f'{a[1]}_{v}.png', int(w * k), int(h * k), spp, a[4:] == ['gris']); [bpy.data.objects.remove(x) for x in L]
