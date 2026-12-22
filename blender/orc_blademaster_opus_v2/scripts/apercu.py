"""apercu.py -- out steps views [clay] : builds some parts in an empty file and renders them. steps: module.function,... or 'tout'; views: names of look.PERSP / look.ORTHO."""
import bpy, sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import look, body, gear, hair, sword
a = sys.argv[sys.argv.index('--')+1:]; out, steps, views = a[0], a[1], a[2].split(','); clay = 'clay' in a[3:]; sc = float(next((x for x in a[3:] if x[0].isdigit()), .5))
TOUT = 'body.build_body,body.build_face,body.build_hands,gear.build_pants,gear.build_legs,gear.build_waist,gear.build_cloth,gear.build_chest,gear.build_pauldron,gear.build_bracers,gear.build_beads,hair.build_hair,hair.build_face_hair,sword.build_sword'
if not bpy.data.filepath:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
look.materials(); look.studio(); t0 = time.time()
for s in ([] if steps == '-' else (TOUT if steps == 'tout' else steps).split(',')):
    m, f = s.split('.'); getattr(globals()[m], f)(); print('ETAPE %s %.1fs' % (s, time.time()-t0), flush=True)
os.makedirs(out, exist_ok=True)
if steps != '-' and 'garder' in a: bpy.ops.wm.save_as_mainfile(filepath=out+'/apercu.blend')
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]
bpy.context.scene.render.film_transparent = False
for v in views: look.render(v, f'{out}/{v}.png', samples=20, scale=sc, clay=clay); print('VUE %s %.1fs' % (v, time.time()-t0), flush=True)
print('TRIS', look.tris())
