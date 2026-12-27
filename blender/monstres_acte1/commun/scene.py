"""scene.py -- <monster folder> <shot> <clip> <output prefix> <first> <last> <step> [width] [samples; 0: EEVEE] : the final .blend beside the orc, under the moon and in the mist of the game (decor.py of the Ecorce).
Shots: jeu (camera of the player: behind the orc, 16 degrees down, 9 m), suivi (three quarters, follows it), profil (side, follows it), contre (against the moon). `jeu` places the creature as clips.PLACE says {clip: (x, y, angle)}, metres in front of the orc and degrees away from facing him."""
import bpy, sys, os, math
ICI = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index('--') + 1:]; D = os.path.join(ICI, '..', a[0]); BL = os.path.join(ICI, '..', '..'); sys.path[:0] = [ICI, os.path.join(D, 'scripts'), os.path.join(BL, 'ecorce_concept', 'v2', 'scripts')]
from mathutils import Vector as V, Matrix
import modele as M, clips as C, apercu, decor
plan, nom, pre, f0, f1, pas = a[1], a[2], a[3], *map(int, a[4:7]); w = int(a[7]) if len(a) > 7 else 640; spp = int(a[8]) if len(a) > 8 else 0
apercu.neuf(); S = bpy.context.scene; S.render.fps = 60; decor.monde(.55 if plan == 'contre' else .16 if plan == 'jeu' else .30, rond=True); [bpy.data.objects.remove(x) for x in list(S.objects) if x.type == 'LIGHT' and x.data.type != 'SPOT']      # the moon only: the lamps of the Ecorce's studio stay at one place
for p, c, e in (((-1, 1.2, 1.1), (.55, .70, 1), .55), ((1, -.6, .7), (.70, .80, 1), .30)): l = apercu.lampe('SUN', p, (0, 0, 0), e, c, .6); l.data.use_shadow = False
def charger(f, noms, actions):
    with bpy.data.libraries.load(f) as (s, d): d.objects = [n for n in s.objects if n in noms]; d.actions = [n for n in s.actions if n in actions]
    [S.collection.objects.link(o) for o in d.objects]; return {o.name: o for o in d.objects}
O = charger(os.path.join(D, M.NOM + '.blend'), (M.NOM + '_Corps', M.NOM + '_Os'), list(C.CLIPS)); r = O[M.NOM + '_Os']; o = O[M.NOM + '_Corps']; r.animation_data.action = bpy.data.actions[nom]; _, duree, boucle, v, *_ = C.CLIPS[nom]; fin = round(duree * 60); h = max(x[2] for x in o.bound_box)
l = bpy.data.lights.new('coeur', 'POINT'); l.color = (.10, .95, .78); l.shadow_soft_size = .05; l.use_shadow = False; l.specular_factor = getattr(M, 'LUEUR', 1)       # it sits inside the closed heart, which would swallow it
coeur = bpy.data.objects.new('coeur', l); S.collection.objects.link(coeur)
x, y, cap = C.PLACE[nom] if plan == 'jeu' else (0, 0, dict(suivi=75, profil=-60).get(plan, 0)); depart = V((x, y, 0)); sens = Matrix.Rotation(math.radians(cap + (180 if plan == 'jeu' else 0)), 3, 'Z')       # the orc looks towards -Y: the creature in front of him looks towards +Y
if plan == 'jeu':
    charger(os.path.join(BL, 'orc_blademaster_opus_unity', 'travail', 'orc_uv.blend'), ('Orc_Tenue', 'Orc_Corps', 'Orc_Sabre', 'ARM_Orc'), ('AN_Orc_Attack_Combo',)); q = bpy.data.objects['ARM_Orc']; q.animation_data.action = bpy.data.actions['AN_Orc_Attack_Combo']; S.frame_set(0); garde = [b.matrix_basis.copy() for b in q.pose.bones]; q.animation_data_clear(); [setattr(b, 'matrix_basis', m) for b, m in zip(q.pose.bones, garde)]      # he only gives the scale: stands in his guard
S.view_settings.exposure = dict(jeu=.75, suivi=.35).get(plan, .2)
if spp: decor.cycles(spp, w, w * 9 // 16)
else: S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 24; S.eevee.volumetric_end = 40; S.eevee.volumetric_tile_size = '4'; S.eevee.volumetric_samples = 96; S.eevee.use_volumetric_shadows = True; S.render.resolution_x, S.render.resolution_y = w, w * 9 // 16
def camera(p, but, champ): c = decor.camera(p, but, 50); c.data.sensor_fit = 'VERTICAL'; c.data.angle = math.radians(champ); return c
cam = camera(V((.45, 9 * math.cos(math.radians(16)), 1.25 + 9 * math.sin(math.radians(16)))), V((.45, 0, 1.25)), 50) if plan == 'jeu' else camera((0, -1, 1), (0, 0, 1), 30); vue = dict(suivi=V((2.3, -2.9, .75)), profil=V((4.2, 0, .25)), contre=V((-1.5, -3.6, .35))).get(plan)
for i in range(f0, f1 + 1, pas):
    f = i % fin if boucle else min(i, fin)
    if not boucle and i >= fin: r.animation_data.action = bpy.data.actions['Repos']; f = i - fin       # what the game plays next: no held picture
    S.frame_set(f); av = v * i / 60 + (C.avance(i / 60) if nom == 'Attaque' else 0); r.rotation_euler = sens.to_euler(); r.location = depart + sens @ V((0, -av, 0)); bpy.context.view_layer.update(); b = r.pose.bones['coeur']; coeur.location = r.matrix_world @ b.head; g = 1 + 7 * (b.scale.y - 1); l.energy = 1.6 * h * h * g * g * getattr(M, 'LUEUR', 1)
    if vue: c = r.location + V((0, .15, h * .52)); cam.location = c + sens @ vue * h * (1.2 if nom == 'Attaque' else .92); cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    S.render.filepath = f'{pre}_{i:04d}.png'; bpy.ops.render.render(write_still=True)
