"""film.py -- <clip> <view: cote, droite, trois, jeu, face> <output prefix> <first> <last> <step> [width] : quick pictures of a clip, for a contact sheet or a video."""
import bpy, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modele as M, rig as G, clips as C, apercu as A; from squelette import *
a = sys.argv[sys.argv.index('--') + 1:]; A.neuf(); o = M.construire(); G.squelette(); r = armature(o, G.OS, 'Os'); r.hide_render = True; nom, vue, pre = a[:3]; C.ecrire_clips(r, [nom]); S = bpy.context.scene; w = int(a[6]) if len(a) > 6 else 480
r.animation_data.action = bpy.data.actions[nom]; A.decor(-1 if vue == 'droite' else 1, 1.5); at = nom == 'Attaque'
p, but, k, h = dict(droite=((-4.6, -5.6, 2.0), (-.1, -.7 if at else -.35, 1.35), dict(focale=54 if at else 66), .95), cote=((12, -1.0 if at else -.5, 1.35), (0, -1.0 if at else -.5, 1.35), dict(largeur=4.9 if at else 3.4), .70 if at else .95), trois=((4.6, -5.6, 2.2), (0, -.35, 1.65 if at else 1.45), dict(focale=48 if at else 62), 1.05), jeu=((.45, -11, 3.7), (0, 0, 1.6), dict(focale=60 if at else 72), .95), face=((.0, -11, 1.7), (0, 0, 1.6), dict(focale=66), 1.05))[vue]
A.camera(p, but, **k)
for f in range(int(a[3]), int(a[4]) + 1, int(a[5])): S.frame_set(f); A.rendre(f'{pre}_{f:03d}.png', w, int(w * h), 8, True)
