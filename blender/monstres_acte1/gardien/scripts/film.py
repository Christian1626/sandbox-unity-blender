"""film.py -- <clip> <views: trois, cote, face, dos, joueur6, joueur16> <output prefix> <first> <last> <step> [width] [gris|brut] : quick pictures of a clip with the game mesh, for a contact sheet. Only the pictures asked for are posed: nothing is written in the .blend."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, modele as M, fer, rig as G, clips as C, apercu as A, matiere as T; from modele import *; from squelette import *
a = sys.argv[sys.argv.index('--') + 1:]; nom, vues, pre, f0, f1, pas = a[0], a[1].split(','), a[2], *map(int, a[3:6]); w = int(a[6]) if len(a) > 6 else 480
bpy.ops.wm.open_mainfile(filepath=os.path.join(M.TR, 'maille.blend')); S = bpy.context.scene; fer.construire(); G.squelette(); O = [bpy.data.objects[n] for n in ('Corps', 'Fer')]; COUL = dict(PEAU=(.17, .145, .12), CRANE=(.05, .04, .035), LINGE=(.035, .032, .032), BOURRE=(.03, .025, .02), FER=(.075, .05, .04), PIERRE=(.13, .135, .14))
for o in O:
    for i, m in enumerate(o.data.materials):
        n = m.name.split('.')[0]; q = bpy.data.materials.new('v_' + n); q.use_nodes = True; p = next(x for x in q.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value = (*COUL.get(n, (.01, .05, .05)), 1); p.inputs['Roughness'].default_value = .8
        if n in ('COEUR', 'OEIL'): p.inputs['Emission Color'].default_value = (.10, .95, .78, 1); p.inputs['Emission Strength'].default_value = 3 if n == 'COEUR' else 20
        o.data.materials[i] = q
r = armature(O[0], G.OS, 'Os'); m = O[1].modifiers.new('Os', 'ARMATURE'); m.object = r; O[1].parent = r; r.hide_render = True
for x in ('orc',):                                                               # the orc is two metres eighteen: a plain post of his size stands where the player is
    bpy.ops.mesh.primitive_cylinder_add(radius=.42, depth=2.18, location=(0, -8 if nom != 'Pietinement' else -3.2, 1.09)); q = bpy.context.active_object; mt = bpy.data.materials.new('orc'); mt.use_nodes = True; next(z for z in mt.node_tree.nodes if z.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.5, .05, .02, 1); q.data.materials.append(mt)
o = C.calculer([nom])[nom]; f, du, boucle, v, *_ = C.CLIPS[nom]; n = round(du * 60); K = Chaines(G.chaines(), G.OS, G.durs); A.decor(1, 1.5); P16 = lambda d: dict(p=V((.45, -(d + 9 * math.cos(rad(16))), 1.25 + 9 * math.sin(rad(16)))), but=V((.45, -d, 1.25)), focale=None)
VUES = dict(couche=((-6.5, -19., 2.9), (-.2, -11.4, .8), dict(focale=42), 1.), trois=((-15, -21, 5.5), (0, -1.6, 5.4), dict(focale=48), 1.), cote=((-40, -2.4, 5.6), (0, -2.4, 5.6), dict(largeur=15.5), .88), droite=((40, -2.4, 5.6), (0, -2.4, 5.6), dict(largeur=15.5), .88), face=((0, -34, 5.), (0, 0, 5.4), dict(focale=78), .95), dos=((9, 24, 9), (0, -1, 5.2), dict(focale=56), 1.), pieds=((-5.5, -9, 2.6), (.4, -.8, 1.8), dict(focale=40), .8), dessus=((0, -2.5, 40), (0, -2.501, 0), dict(largeur=17), 1.), large=((-25, -30, 11), (0, -2, 3.4), dict(focale=40), .5625), haut=((1.5, -1.7, 60), (1.5, -1.701, 0), dict(largeur=33), 1.))
if clip_ := [u for u in vues if u.startswith('tete')]: VUES.update({u: (None, None, dict(focale=50), .75) for u in clip_})      # tete, tete2: close to the mask, from in front and from the side; follows it
cams = {}
for u in vues:
    if u.startswith('joueur'): d = float(u[6:]); k = P16(d); c = A.camera(k['p'], k['but'], focale=50); c.data.sensor_fit = 'VERTICAL'; c.data.angle = rad(50); cams[u] = (c, 9 / 16)
    else: p, b, k, h = VUES[u]; cams[u] = (A.camera(p or (0, -20, 8), b or (0, 0, 8), **k), h)
VU = [int(x) for x in os.environ['IMAGES'].split(',')] if os.environ.get('IMAGES') else None      # IMAGES=12,40: only these
for i in range(-(n if boucle else 60), (max(VU) if VU else f1) + 1):
    j = i % n if boucle else min(max(i, 0), n); p = K.pas(dict(o[j]), V((0, -v * i / 60, 0)), 1 / 60, {}, .09)
    if i in VU if VU else i >= f0 and (i - f0) % pas == 0:
        ecrire(r, G.OS, p, 1); S.frame_set(1)
        for u, (c, h) in cams.items(): S.camera = c; (lambda q, R_: (setattr(c, 'location', q + R_ @ TETE.to_3x3() @ V(dict(tete=(.9, -4.6, .3), tete2=(3.6, -3.2, .9)).get(u, (0, -5, 0)))), setattr(c, 'rotation_euler', (q - c.location).to_track_quat('-Z', 'Y').to_euler())))(p['tete'][0] + p['tete'][1] @ (TETE.translation - G.OS['tete'][1]), p['tete'][1]) if u.startswith('tete') else None; A.rendre(f'{pre}_{u}_{i:03d}.png', w, int(w * h), 8, True)
