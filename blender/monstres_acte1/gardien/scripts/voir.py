"""voir.py -- <views, comma separated> <output prefix> [samples] [scale] [haut|bas|gris|final] : the Gardien in the poses and frames of the mock-up. haut: carved parts; bas: game mesh, not baked; gris: clay; final: Gardien.blend with its baked textures."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, modele as M, fer, rig as G, apercu as A, assemble as X, matiere as T; from modele import *; from squelette import *
a = sys.argv[sys.argv.index('--') + 1:]; quoi = a[4] if len(a) > 4 else 'haut'; spp = int(a[2]) if len(a) > 2 else 40; k = float(a[3]) if len(a) > 3 else 1.; S = bpy.context.scene
bpy.ops.wm.open_mainfile(filepath=os.path.join(M.TR, 'monte.blend') if quoi != 'final' else os.path.join(M.TR, '..', M.NOM + '.blend')); S = bpy.context.scene; fer.construire(); G.squelette()
if quoi == 'final': r = bpy.data.objects[M.NOM + '_Os']; r.animation_data_clear()
else:
    O = [o for o in bpy.data.objects if o.type == 'MESH']; [bpy.data.objects.remove(o) for o in list(O) if o.name.startswith('haut_' if quoi == 'bas' else 'bas_')]; O = [o for o in bpy.data.objects if o.type == 'MESH']; D = T.toutes(tuple(J['coeur']))
    if quoi == 'gris': m = bpy.data.materials.new('gris'); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.25, .25, .26, 1); D = {n: m if n not in ('OEIL', 'COEUR') else x for n, x in D.items()}
    for o in O:
        for i, m in enumerate(o.data.materials): o.data.materials[i] = D.get(m.name.split('.')[0], m) if m else None
    r = armature(O[0], G.OS, 'Os')
    for o in O[1:]: m = o.modifiers.new('Os', 'ARMATURE'); m.object = r; o.parent = r
r.hide_render = True
POSES = {1: G.PROFIL, 2: G.TROIS, 3: {}}; P = {}
D = lambda az, el, d: V((math.sin(rad(az)) * math.cos(rad(el)), -math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(el)))) * d
TR3 = dict(p=V((-13.0, -15.6, 2.2)), but=V((.05, -1.25, 5.40)), focale=59.5)
def pres(q, focale): return dict(p=TR3['p'], but=q, focale=focale)
# crops of the mock-up, see maquette-zones/: view: pose, side of the light, camera, size
VUES = dict(trois=(2, -1, TR3, (1330, 1358)), profil=(1, -1, dict(p=V((-40, -1.31, 5.29)), but=V((0, -1.31, 5.29)), largeur=11.75), (1254, 1166)), tete=(2, -1, None, (1200, 1113)), bloc=(2, -1, None, (672, 1272)), poignet=(2, -1, None, (760, 1200)), pied=(2, -1, pres(V((1.55, -1.9, .85)), 235), (1160, 960)), torse=(2, -1, pres(V((0, -1.6, 8.35)), 168), (1170, 1200)),
    face=(3, 1, dict(p=V((0, -26, 3.2)), but=V((0, -1, 5.2)), focale=66), (1200, 1300)), dos=(3, 1, dict(p=V((8, 20, 9)), but=V((0, -1, 5.4)), focale=62), (1200, 1200)), repos=(3, -1, dict(p=V((-10, -21, 2.2)), but=V((0, -1.2, 5.1)), focale=66), (1330, 1358)), genou=(2, -1, pres(V((.9, -1.2, 4.2)), 200), (1000, 1100)), main=(1, -1, dict(p=V((-9, -.4, 4.6)), but=V((-2.2, 1.2, 4.7)), focale=120), (900, 1200)), buste=(3, -1, dict(p=V((-5, -13, 6.4)), but=V((0, -1.6, 8.2)), focale=88), (1300, 1200)), blocb=(3, 1, dict(p=V((8.5, -7.5, 1.7)), but=V((4.35, -2.35, 1.5)), focale=62), (1200, 1200)), orc=(3, 1, dict(p=V((1.6, -7.5, 1.9)), but=V((1.0, -.8, 1.0)), focale=48), (1300, 900)))
A.decor(1, 1., True); A.lampe('SUN', (0, 0, 1), (0, 0, 0), 2., (.45, .70, 1), .05); soleils = [x for x in S.objects if x.type == 'LIGHT']; S.world.node_tree.nodes; S.view_settings.exposure = 0
for v in a[0].split(','):
    f, cote_, cam, (w, h) = VUES[v]
    if f not in P: P[f] = G.fixe(POSES[f]); ecrire(r, G.OS, P[f], f); print('POSE', f, G.fixe.info)
    S.frame_set(f); p = P[f]; loc = lambda b, q: p[b][0] + p[b][1] @ (V(q) - G.OS[b][1])
    if v == 'tete': c = loc('tete', TETE @ V((0, 0, -.05))); n = p['tete'][1] @ TETE.to_3x3() @ V((-.62, -.78, -.02)); cam = dict(p=c + n.normalized() * 12, but=c + V((0, 0, -.05)), focale=195)
    if v == 'bloc': c = loc('bloc_L', bloc_repos('L') @ V((-.1, 0, -.35))); cam = pres(c, 172)
    if v == 'poignet': c = loc('fer_R', G.OS['fer_R'][1]); cam = pres(c + V((-.25, 0, -.75)), 230)
    for x, l in zip(soleils, (V((2.2, -2.4, 3.6)), V((-3, 1.6, 2.4)), V((3, -.6, .5)), V((2.6, 3., 1.4)))): q = V((l.x * cote_, l.y, l.z)); x.location = q; x.rotation_euler = (-q).to_track_quat('-Z', 'Y').to_euler()
    L = [A.lampe('POINT', loc('coeur', J['coeur'] + V(q)), V((0, 0, 0)), e, CYAN_, .35) for CYAN_ in ((.10, .95, .78),) for q, e in (((-.35, -.35, 0), 22), ((.35, -.35, 0), 22), ((0, -1.0, .1), 14))] + [A.lampe('POINT', loc('tete', TETE @ V((s * .17, -.42, -.04))), V((0, 0, 0)), .35, (.10, .95, .78), .06) for s in (-1, 1)]
    if 'sol' in S.objects: S.objects['sol'].hide_render = v in ('tete',)
    A.camera(**cam); A.rendre(f'{a[1]}_{v}.png', int(w * k), int(h * k), spp, False); [bpy.data.objects.remove(x) for x in L]
