"""ajout.py -- <clips, comma separated> : writes these clips again in travail/anime.blend, and leaves the others as they are."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); t0 = time.time()
import bpy, modele as M, fer, rig as G, clips as C
noms = sys.argv[sys.argv.index('--') + 1].split(','); f = os.path.join(M.TR, 'anime.blend'); bpy.ops.wm.open_mainfile(filepath=f); fer.construire(); G.squelette(); r = bpy.data.objects[M.NOM].parent; bpy.context.scene.render.fps = 60; r.animation_data.action = None
[bpy.data.actions.remove(a) for a in list(bpy.data.actions) if a.name in noms]; bpy.data.actions['Repos'].name = 'garde'; C.ecrire_clips(r, noms); r.animation_data.action = None; bpy.data.actions.remove(bpy.data.actions['Repos']); bpy.data.actions['garde'].name = 'Repos'; r.animation_data.action = bpy.data.actions['Repos']
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f); print('AJOUT', sorted(a.name for a in bpy.data.actions), '%.0f s' % (time.time() - t0))
