"""film.py -- <clip> <view: cote, trois, jeu, face> <output prefix> <first> <last> <step> [width] : quick pictures of a clip, for a contact sheet or a video."""
import bpy, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modele as M, rig as G, clips as C, apercu as A; from squelette import *
a = sys.argv[sys.argv.index('--') + 1:]; A.neuf(); o = M.construire(); G.squelette(); r = armature(o, G.OS, 'Os'); r.hide_render = True; nom, vue, pre = a[:3]; C.ecrire_clips(r, [nom]); S = bpy.context.scene; w = int(a[6]) if len(a) > 6 else 480
A.decor(1); at = nom == 'Attaque'; d = -C.BOND / 2 if at else 0
p, but, k, h = dict(cote=((8, d + .22, .70), (0, d + .22, .70), dict(largeur=4.6 if at else 2.9), .55), trois=((4.6, d - 3.6, 1.7) if at else (2.6, -3.0, 1.35), (0, d - .25 if at else .1, .55), dict(focale=52 if at else 62), .62 if at else .75), jeu=((0, d - 8.4, 3.6), (0, d, .5), dict(focale=62 if at else 90), .75), face=((.5, d - 5, .9), (0, d, .55), dict(focale=62 if at else 90), .8))[vue]
A.camera(p, but, **k)
for f in range(int(a[3]), int(a[4]) + 1, int(a[5])): S.frame_set(f); r.location = (0, -C.avance(f / 60) if at else 0, 0); A.rendre(f'{pre}_{f:03d}.png', w, int(w * h), 8, True)
